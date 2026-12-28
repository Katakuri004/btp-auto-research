"""Train one fold. Usage: python hidden_boundary/train.py --fold 0 --steps 6000 [--no-along] [--tag main]"""
import argparse, copy, json, math, time
from pathlib import Path
import numpy as np, torch, torch.nn.functional as F
from data import Stream, folds, load, to_input, ROWS
from baselines import linear
from model import Net

OUT = Path(__file__).resolve().parents[1] / "data/public/extradrey-flank/runs"


NV = 192      # fixed simulated calibration crops for checkpoint choice


def loss_fn(a, v, y, ok, hid, vis_ok, w, sigma=2.0):
    """Cross-entropy to a narrow Gaussian around the boundary + CRPS in rows + visibility BCE."""
    r = torch.arange(ROWS, device=a.device, dtype=a.dtype)[None, :, None]
    lp = a.log_softmax(1)
    t = (-(r - y[:, None]) ** 2 / (2 * sigma ** 2)).softmax(1)
    ce = -(t * lp).sum(1)
    crps = ((lp.exp().cumsum(1) - (r >= y[:, None]).to(a.dtype)) ** 2).sum(1)
    m = ok.to(a.dtype) * (1 + 2 * hid.to(a.dtype)) * w[:, None]
    d = ((ce + .1 * crps) * m).sum() / m.sum().clamp(min=1)
    k = vis_ok.to(a.dtype) * w[:, None]
    b = (F.binary_cross_entropy_with_logits(v, 1 - hid.to(a.dtype), reduction="none") * k).sum() / k.sum().clamp(min=1)
    return d + .5 * b, d, b


def median_row(a):
    c = a.float().softmax(1).cumsum(1)
    return (c < .5).sum(1).float()


def two_pass(net, im, return_first=False):
    """First pass reads the visible boundary. Second pass starts from its interpolation across hidden columns."""
    o, v = net(to_input(im))
    y, vis = (median_row(o)).cpu().numpy(), (v > 0).cpu().numpy() & (im[:, 26].amax(-1) > 0).cpu().numpy()
    pr = np.full(y.shape, np.nan, np.float32)
    for j in range(len(y)):
        if vis[j].sum() > 20:
            g = ~vis[j]
            pr[j][g] = linear(y[j], vis[j])[g]
    o2, _ = net(to_input(im, torch.from_numpy(pr).to(im.device)))
    return (o2, v, o) if return_first else (o2, v)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fold", type=int, required=True)
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--lr", type=float, default=3e-4)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--no-along", action="store_true")
    p.add_argument("--no-silver", action="store_true")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--tag", default="main")
    a = p.parse_args()
    torch.manual_seed(a.seed)
    torch.backends.cudnn.benchmark = True
    R = load()
    tr, ca, te = folds(R, a.fold)                    # splits never depend on --no-silver
    use = [r for r in R if r["human"] or not a.no_silver]
    Rt, Rv = [r for r in use if r["parent"] in tr], [r for r in R if r["parent"] in ca and r["human"]]
    assert not {r["parent"] for r in Rt} & (ca | te)
    dl = iter(torch.utils.data.DataLoader(Stream(Rt, 1000 * a.seed + a.fold), a.batch, num_workers=a.workers,
                                          pin_memory=True, persistent_workers=True))
    vs = Stream(Rv, 99, 1.)
    rng = np.random.default_rng(99)
    V = [torch.stack(c) for c in zip(*[vs.sample(rng) for _ in range(NV)])]
    net = Net(along=not a.no_along).cuda()
    ema = copy.deepcopy(net).eval()
    best = (math.inf, 0, None)
    enc = [q for q in net.e.parameters()]
    ids = {id(q) for q in enc}
    opt = torch.optim.AdamW([{"params": enc, "lr": a.lr * .3}, {"params": [q for q in net.parameters() if id(q) not in ids]}],
                            lr=a.lr, weight_decay=1e-2)
    warm = 300
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1, (s + 1) / warm) * .5 * (1 + math.cos(math.pi * min(1, s / a.steps))))
    sc = torch.amp.GradScaler()
    log, t0, run = [], time.time(), []
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"{a.tag}-f{a.fold}-s{a.seed}"
    for s in range(1, a.steps + 1):
        x, pr, y, ok, hid, vo, w = [q.cuda(non_blocking=True) for q in next(dl)]
        with torch.autocast("cuda", torch.float16):
            o, v = net(to_input(x, pr, augment=True))
        l, d, b = loss_fn(o.float(), v.float(), y, ok, hid, vo, w)
        opt.zero_grad(set_to_none=True)
        sc.scale(l).backward()
        sc.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(net.parameters(), 5.)
        sc.step(opt), sc.update(), sch.step()
        run.append(l.detach())
        with torch.no_grad():                       # exponential moving average of the weights
            m = min(.998, s / (s + 50))
            for q, z in zip(ema.state_dict().values(), net.state_dict().values()):
                q.lerp_(z, 1 - m) if q.dtype.is_floating_point else q.copy_(z)
        if s % 500 == 0 or s == a.steps:
            with torch.inference_mode(), torch.autocast("cuda", torch.float16):
                q = [two_pass(ema, V[0][i:i + 16].cuda()) for i in range(0, NV, 16)]
            o, v = torch.cat([z[0] for z in q]).float(), torch.cat([z[1] for z in q]).float()
            vl = loss_fn(o, v, *[z.cuda() for z in V[2:]])[0].item()
            e = (median_row(o).cpu() - V[2]).abs() * 2
            log.append({"step": s, "train_loss": torch.stack(run).mean().item(), "val_loss": vl,
                        "val_hidden_mae_um": e[V[4]].mean().item(), "val_visible_mae_um": e[V[3] & ~V[4]].mean().item(),
                        "strips_per_s": s * a.batch / (time.time() - t0)})
            run = []
            if log[-1]["val_hidden_mae_um"] < best[0]:
                best = (log[-1]["val_hidden_mae_um"], s, {k: q.cpu().clone() for k, q in ema.state_dict().items()})
            print(json.dumps({k: round(z, 3) for k, z in log[-1].items()}), flush=True)
    torch.save({"model": best[2], "best_step": best[1], "along": not a.no_along, "args": vars(a), "log": log}, OUT / f"{name}.pt")
    (OUT / f"{name}.json").write_text(json.dumps({
        "args": vars(a), "train": sorted(tr), "calibration": sorted(ca), "test": sorted(te),
        "train_photos": {"human": sum(r["human"] for r in Rt), "machine": sum(not r["human"] for r in Rt)},
        "best_step": best[1], "seconds": time.time() - t0, "peak_vram_gb": torch.cuda.max_memory_allocated() / 1e9, "log": log}, indent=1))
