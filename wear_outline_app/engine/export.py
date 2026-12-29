"""Write the trained network as a small ONNX file for the browser.

Usage: python wear_outline_app/engine/export.py          (needs torch, plus the packages onnx and onnxruntime)
Large weights are stored as 8-bit integers, smaller ones as 16-bit integers, with one scale per output channel and
Cast and Mul nodes. The runtime multiplies them out once when it loads the file, so the network computes in 32-bit floats.
With 8 bits everywhere the border moved by 0.5 rows on average. The small layers cause most of that and cost little in 16 bits.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np, onnx, onnxruntime, torch
from onnx import TensorProto, helper, numpy_helper

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "hidden_boundary"))
from model import Net

CKPT = ROOT / "data/public/extradrey-flank/runs/main-f1-s0.pt"
OUT = HERE / "model/wear.onnx"
VENDOR = ["vendor/ort.wasm.min.js", "vendor/ort-wasm-simd-threaded.mjs", "vendor/ort-wasm-simd-threaded.wasm"]


def shrink(m, smallest=2048, large=300_000):
    """Replace float weights by integers and a scale per output channel."""
    keep, nodes = [], []
    for w in m.graph.initializer:
        a = numpy_helper.to_array(w)
        if a.dtype != np.float32 or a.ndim < 2 or a.size < smallest:
            keep.append(w)
            continue
        top, kind = (127, np.int8) if a.size >= large else (32767, np.int16)
        s = np.abs(a).reshape(len(a), -1).max(1).clip(1e-12) / top
        s = s.reshape(-1, *[1] * (a.ndim - 1)).astype(np.float32)
        keep += [numpy_helper.from_array(np.round(a / s).astype(kind), w.name + ".q"), numpy_helper.from_array(s, w.name + ".s")]
        nodes += [helper.make_node("Cast", [w.name + ".q"], [w.name + ".f"], to=TensorProto.FLOAT),
                  helper.make_node("Mul", [w.name + ".f", w.name + ".s"], [w.name])]
    del m.graph.initializer[:]
    m.graph.initializer.extend(keep)
    old = list(m.graph.node)
    del m.graph.node[:]
    m.graph.node.extend(nodes + old)
    return m


def main():
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    net = Net(along=ck["along"], pretrained=False)
    net.load_state_dict(ck["model"])
    net.eval()
    full = OUT.with_name("full.onnx")
    torch.onnx.export(net, torch.randn(1, 5, 256, 256), str(full), dynamo=False, opset_version=17, input_names=["x"],
                      output_names=["depth", "vis"], dynamic_axes={"x": {3: "w"}, "depth": {2: "w"}, "vis": {1: "w"}})
    m = shrink(onnx.load(str(full)))
    onnx.checker.check_model(m)
    onnx.save(m, str(OUT))

    # both files against the original network on noise
    x = torch.randn(1, 5, 256, 416)
    with torch.inference_mode():
        a = net(x)[0].numpy()
    for f in (full, OUT):
        b = onnxruntime.InferenceSession(str(f), providers=["CPUExecutionProvider"]).run(None, {"x": x.numpy()})[0]
        print(f.name, round(f.stat().st_size / 1e6, 2), "MB, largest logit difference on noise", float(np.abs(a - b).max()))
    full.unlink()

    files = [str(OUT.relative_to(HERE).as_posix())] + VENDOR
    info = {"checkpoint": CKPT.name, "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
            "files": [{"path": f, "bytes": (HERE / f).stat().st_size} for f in files]}
    (OUT.parent / "manifest.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
