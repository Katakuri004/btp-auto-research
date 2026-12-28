"""Optional rerun on public archives. Point the argument to a full project clone."""
import json
from pathlib import Path
import sys

if len(sys.argv) not in (2, 3):
    raise SystemExit("python recheck_images.py PATH_TO_PROJECT_CLONE [new_output.json]")
repo = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(repo / "v3/experiments/e04_registration"))
import common
import diagnosis
import cv2
import numpy

data = json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf8"))
common.setup_determinism()
print("Python", sys.version.split()[0], "OpenCV", cv2.__version__, "NumPy", numpy.__version__)
frames = {}
for edge in data["edges"]:
    common.verify_sha256(common.DATA_ROOT / (edge + ".tar"), common.EXPECTED_SHA256[edge])
    frames[edge] = common.load_frames_from_tar(edge)
print("Archives checked, images decoded:", sum(map(len,frames.values())), flush=True)
observed = diagnosis.measure_wear_decay_and_drift(frames)
out = dict(python=sys.version.split()[0], opencv=cv2.__version__, numpy=numpy.__version__, edges=observed)
for route in next(iter(observed.values())):
    pairs = [(a[route], data["edges"][e][route]) for e,a in observed.items()]
    disagreements = sum(x["supported"] != y["supported"] for new,old in pairs
                        for x,y in zip(new,old,strict=True))
    print(route, [sum(row["supported"] for row in new) for new,old in pairs],
          "support disagreements:", disagreements, flush=True)
    for edge, (new,old) in zip(observed,pairs,strict=True):
        for x,y in zip(new,old,strict=True):
            if x["supported"] != y["supported"]:
                print(edge, "rerun", x, "archive", y, flush=True)
wrong = diagnosis.diagnose_scale_bar_pollution(frames)["cross_edge_wrong_pairs"]
out["wrong"] = wrong
for row, old in zip(wrong, data["wrong"], strict=True):
    assert row["pair"] == old["pair"]
    print(row["pair"], row["raw_full"]["bar_inlier_frac"], row["raw_full"]["supported"], row["cropped_interior"]["supported"])
print("Cross-edge full-frame inliers:", [row["raw_full"]["inliers"] for row in wrong])
scales = diagnosis.calibrate_scale_bars(frames)
out["scales"] = {k:scales[k] for k in data["scales"]}
if len(sys.argv)==3:
    with Path(sys.argv[2]).open("x",encoding="utf8") as f:
        json.dump(out,f,indent=2)
        f.write("\n")
for key, v in data["scales"].items():
    print(key,scales[key]["um_per_px_fwhm_mean"])
    assert abs(scales[key]["um_per_px_fwhm_mean"]-v["um_per_px_fwhm_mean"]) < 0.00001
