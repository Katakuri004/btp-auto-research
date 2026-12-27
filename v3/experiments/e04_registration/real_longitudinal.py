"""Task 4: Real longitudinal ExtraDrey pairs + missing-mate stress test (CT017_1, CT018_1, CT019_1).

Compares:
  1. Unmasked full frames (raw_full, WITH burned-in blue 100 µm scale bar & annotation banner!)
  2. Cropped + interior foreground masked (baseline clean masking: excludes bar & black background!)
Evaluates:
  - Baseline geometry-only selector (exactly 1 supported link)
  - Baseline texture 2x selector (unique winner, inliers >= 12, span >= [600,200], >=2x runner-up)
  - Principled multi-cue confidence/rejection gate combining:
      * n_inliers >= tau_inliers
      * inlier_ratio >= tau_ratio
      * margin_ratio (winner/runner_up) >= tau_margin
      * spatial coverage (span_x >= 600, span_y >= 200, quadrant_count >= 3, hull_area_frac >= 0.08)
      * physical sanity (|rot| <= 5 deg, scale within calibrated bar ratio ±5%)
      * median reprojection error <= 1.5 px
  - Full missing-mate pool across ALL 3 edges (CT017_1 + CT018_1 + CT019_1) AND exact
    CT018_1 + CT019_1 42-triplet subset for direct comparison against baseline 4/42!
  - ROC / acceptance-vs-false-accept sweep over (tau_inliers, tau_margin).

Important: Never claim image similarity alone proves metrological alignment; reports
negative results honestly.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    RESULTS_DIR,
    extract_features,
    filter_interior_keypoints,
    fit_from_features,
    load_frames_from_tar,
    setup_determinism,
    to_gray,
)

# Archive scored interior ranges matching baseline + CT017_1
EDGE_RANGES = {
    "CT017_1": (0, 420),
    "CT018_1": (30, 270),
    "CT019_1": (90, 600),
}
EXPECTED_SCALE = 2.0 / 3.0  # Nominal 150× -> 100×


def extract_edge_features(frames: dict, times: list, mode: str) -> tuple[dict, dict]:
    """Extract SIFT features in either raw_full (WITH bar!) or cropped_interior mode."""
    ff_feats, ffl_feats = {}, {}
    for t in times:
        for tag, store in (("FF", ff_feats), ("FFL", ffl_feats)):
            if (t, tag) not in frames:
                continue
            im = frames[(t, tag)]
            if mode == "raw_full":
                g = to_gray(im, crop=False)
                p, d, _ = extract_features(g, "sift", nfeatures=6000, sift_contrast=0.025)
                store[t] = (p, d)
            elif mode == "cropped_interior":
                g = to_gray(im, crop=True)
                p, d, s = extract_features(g, "sift", nfeatures=6000, sift_contrast=0.025)
                store[t] = filter_interior_keypoints(p, d, s, g)
            else:
                raise ValueError(mode)
    return ff_feats, ffl_feats


def link_geometry_ok(link: dict, expected_scale: float = EXPECTED_SCALE) -> bool:
    return bool(
        link["supported"]
        and link["rotation_deg"] is not None
        and abs(link["rotation_deg"]) <= 5.0
        and link["scale"] is not None
        and abs(link["scale"] / expected_scale - 1.0) <= 0.05
    )


def select_baseline(triplet_links: list[dict]) -> tuple[int | None, int | None]:
    """Returns (texture_2x_idx, geometry_only_idx)."""
    scores = [m["inliers"] for m in triplet_links]
    s_sorted = sorted(scores, reverse=True)
    first, second = s_sorted[0], s_sorted[1]
    supported = [i for i, m in enumerate(triplet_links) if link_geometry_ok(m)]
    geo_idx = supported[0] if len(supported) == 1 else None
    winner = scores.index(first)
    tex_idx = winner if (first > second and first >= 2.0 * max(second, 1e-9) and winner in supported) else None
    # Note: match baseline when second == 0 -> first >= 2*0 holds if first > 0
    if second == 0 and first > 0 and winner in supported:
        tex_idx = winner
    return tex_idx, geo_idx


def select_multicue(
    triplet_links: list[dict],
    tau_inliers: int = 250,
    tau_ratio: float = 0.25,
    tau_margin: float = 2.0,
    min_quadrants: int = 3,
    min_hull_frac: float = 0.08,
    max_med_reproj: float = 1.5,
) -> int | None:
    """Principled multi-cue confidence/rejection gate. Abstains when ANY cue fails."""
    scores = [m["inliers"] for m in triplet_links]
    order = np.argsort(scores)[::-1]
    w_idx, r_idx = int(order[0]), int(order[1])
    w = triplet_links[w_idx]
    first, second = scores[w_idx], scores[r_idx]
    if first <= second:
        return None
    if not link_geometry_ok(w):
        return None
    if first < tau_inliers:
        return None
    if w["inlier_ratio"] < tau_ratio:
        return None
    if second > 0 and (first / second) < tau_margin:
        return None
    if w["quadrant_count"] < min_quadrants:
        return None
    if w["hull_area_frac"] < min_hull_frac:
        return None
    if w["median_reproj_px"] is None or w["median_reproj_px"] > max_med_reproj:
        return None
    return w_idx


def evaluate_edge_triplets(edge: str, ff_feats: dict, ffl_feats: dict, start: int, end: int) -> dict:
    present_records = []
    absent_records = []
    for t in range(start + 30, end, 30):
        if t not in ffl_feats:
            continue
        links = {}
        for delta in (-60, -30, 0, 30, 60):
            s = t + delta
            if s in ff_feats:
                res = fit_from_features(ff_feats[s], ffl_feats[t], model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
                # Strip heavy coordinate arrays before storing
                res.pop("inlier_src_xy", None)
                res.pop("inlier_dst_xy", None)
                res.pop("matrix", None)
                res["geo_ok"] = link_geometry_ok(res)
                res["offset_s"] = delta
                links[delta] = res

        # Present triplet (-30, 0, +30)
        if all(k in links for k in (-30, 0, 30)):
            trip = [links[-30], links[0], links[30]]
            tex_i, geo_i = select_baseline(trip)
            scores = sorted([x["inliers"] for x in trip], reverse=True)
            present_records.append({
                "edge": edge, "target_s": t,
                "links": trip,
                "winner_is_true": (trip[int(np.argmax([x["inliers"] for x in trip]))]["offset_s"] == 0),
                "winner_inliers": scores[0],
                "runner_up_inliers": scores[1],
                "margin": round(scores[0] / max(scores[1], 1), 3),
                "winner_bar_frac": trip[int(np.argmax([x["inliers"] for x in trip]))].get("bar_inlier_frac", 0.0),
                "base_tex_verdict": "abstain" if tex_i is None else ("correct" if trip[tex_i]["offset_s"] == 0 else "wrong"),
                "base_geo_verdict": "abstain" if geo_i is None else ("correct" if trip[geo_i]["offset_s"] == 0 else "wrong"),
            })

        # Absent triplets (-30, +30, k) for k in (-60, +60)
        for k in (-60, 60):
            if all(o in links for o in (-30, 30, k)):
                trip = [links[-30], links[30], links[k]]
                tex_i, geo_i = select_baseline(trip)
                scores = sorted([x["inliers"] for x in trip], reverse=True)
                w_pos = int(np.argmax([x["inliers"] for x in trip]))
                absent_records.append({
                    "edge": edge, "target_s": t, "replacement_s": k,
                    "links": trip,
                    "winner_offset_s": trip[w_pos]["offset_s"],
                    "winner_inliers": scores[0],
                    "runner_up_inliers": scores[1],
                    "margin": round(scores[0] / max(scores[1], 1), 3),
                    "winner_inlier_ratio": round(trip[w_pos]["inlier_ratio"], 4),
                    "winner_quads": trip[w_pos]["quadrant_count"],
                    "winner_hull_frac": trip[w_pos]["hull_area_frac"],
                    "winner_bar_frac": trip[w_pos].get("bar_inlier_frac", 0.0),
                    "base_tex_verdict": "abstain" if tex_i is None else "wrong",
                    "base_geo_verdict": "abstain" if geo_i is None else "wrong",
                })
    return {"present": present_records, "absent": absent_records}


def score_gate(present: list, absent: list, **gate_kwargs) -> dict:
    p_corr = p_wrong = p_abs = 0
    for rec in present:
        idx = select_multicue(rec["links"], **gate_kwargs)
        if idx is None:
            p_abs += 1
        elif rec["links"][idx]["offset_s"] == 0:
            p_corr += 1
        else:
            p_wrong += 1
    a_false = a_abs = 0
    for rec in absent:
        idx = select_multicue(rec["links"], **gate_kwargs)
        if idx is None:
            a_abs += 1
        else:
            a_false += 1
    return {
        "gate": gate_kwargs,
        "present_n": len(present),
        "present_correct": p_corr,
        "present_wrong": p_wrong,
        "present_abstain": p_abs,
        "correct_accept_rate": round(p_corr / max(len(present), 1), 4),
        "correct_reject_rate": round(p_abs / max(len(present), 1), 4),
        "absent_n": len(absent),
        "absent_false_accept": a_false,
        "absent_abstain": a_abs,
        "false_accept_rate": round(a_false / max(len(absent), 1), 4),
        "abstention_rate_absent": round(a_abs / max(len(absent), 1), 4),
    }


def main() -> None:
    t0 = time.perf_counter()
    setup_determinism()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    all_frames = {
        edge: load_frames_from_tar(edge, times=list(range(start, end + 1, 30)))
        for edge, (start, end) in EDGE_RANGES.items()
    }

    mode_results = {}
    for mode in ("raw_full", "cropped_interior"):
        print(f"Evaluating real longitudinal missing-mate mode={mode}...")
        all_present, all_absent = [], []
        by_edge_summary = {}
        for edge, (start, end) in EDGE_RANGES.items():
            times = list(range(start, end + 1, 30))
            ff_f, ffl_f = extract_edge_features(all_frames[edge], times, mode=mode)
            ev = evaluate_edge_triplets(edge, ff_f, ffl_f, start, end)
            all_present.extend(ev["present"])
            all_absent.extend(ev["absent"])
            by_edge_summary[edge] = {
                "present_n": len(ev["present"]),
                "present_base_tex_correct": sum(r["base_tex_verdict"] == "correct" for r in ev["present"]),
                "absent_n": len(ev["absent"]),
                "absent_base_tex_false": sum(r["base_tex_verdict"] == "wrong" for r in ev["absent"]),
                "absent_base_geo_false": sum(r["base_geo_verdict"] == "wrong" for r in ev["absent"]),
                "present_winner_inliers_min": min(r["winner_inliers"] for r in ev["present"]),
                "absent_winner_inliers_max": max(r["winner_inliers"] for r in ev["absent"]),
                "present_mean_bar_inlier_frac": round(float(np.mean([r["winner_bar_frac"] for r in ev["present"]])), 4),
                "absent_mean_bar_inlier_frac": round(float(np.mean([r["winner_bar_frac"] for r in ev["absent"]])), 4),
            }

        # Baseline CT018+CT019 subset (the exact 42 triplets)
        p_1819 = [r for r in all_present if r["edge"] in ("CT018_1", "CT019_1")]
        a_1819 = [r for r in all_absent if r["edge"] in ("CT018_1", "CT019_1")]

        # ROC sweep over (tau_inliers, tau_margin) on full 3-edge pool AND 42-triplet subset
        roc_grid = []
        for tau_m in (1.5, 2.0, 2.5, 3.0, 4.0):
            for tau_i in (12, 100, 150, 200, 250, 300, 350, 400, 500):
                roc_grid.append(
                    score_gate(
                        all_present, all_absent,
                        tau_inliers=tau_i, tau_ratio=0.15, tau_margin=tau_m,
                        min_quadrants=3, min_hull_frac=0.08, max_med_reproj=1.5,
                    )
                )

        # Highlight key operating points (default strict multi-cue gate)
        strict_full = score_gate(all_present, all_absent, tau_inliers=250, tau_ratio=0.25, tau_margin=2.5, min_quadrants=3, min_hull_frac=0.08, max_med_reproj=1.5)
        strict_42 = score_gate(p_1819, a_1819, tau_inliers=250, tau_ratio=0.25, tau_margin=2.5, min_quadrants=3, min_hull_frac=0.08, max_med_reproj=1.5)
        ultra_full = score_gate(all_present, all_absent, tau_inliers=350, tau_ratio=0.25, tau_margin=2.5, min_quadrants=3, min_hull_frac=0.10, max_med_reproj=1.5)
        base_2x_full = {
            "present_n": len(all_present),
            "present_correct": sum(r["base_tex_verdict"] == "correct" for r in all_present),
            "present_wrong": sum(r["base_tex_verdict"] == "wrong" for r in all_present),
            "present_abstain": sum(r["base_tex_verdict"] == "abstain" for r in all_present),
            "absent_n": len(all_absent),
            "absent_false_accept": sum(r["base_tex_verdict"] == "wrong" for r in all_absent),
            "absent_abstain": sum(r["base_tex_verdict"] == "abstain" for r in all_absent),
            "false_accept_rate": round(sum(r["base_tex_verdict"] == "wrong" for r in all_absent) / len(all_absent), 4),
            "correct_accept_rate": round(sum(r["base_tex_verdict"] == "correct" for r in all_present) / len(all_present), 4),
        }
        base_2x_42 = {
            "present_n": len(p_1819),
            "present_correct": sum(r["base_tex_verdict"] == "correct" for r in p_1819),
            "absent_n": len(a_1819),
            "absent_false_accept": sum(r["base_tex_verdict"] == "wrong" for r in a_1819),
            "absent_geo_false": sum(r["base_geo_verdict"] == "wrong" for r in a_1819),
        }

        mode_results[mode] = {
            "by_edge": by_edge_summary,
            "baseline_2x_all3": base_2x_full,
            "baseline_2x_ct18_ct19_42": base_2x_42,
            "multicue_tau250_m2p5_all3": strict_full,
            "multicue_tau250_m2p5_42": strict_42,
            "multicue_tau350_m2p5_all3": ultra_full,
            "roc_grid": roc_grid,
            # Store compact per-triplet records for plotting
            "present_records": [
                {k: v for k, v in r.items() if k != "links"} for r in all_present
            ],
            "absent_records": [
                {k: v for k, v in r.items() if k != "links"} for r in all_absent
            ],
        }

    out = {
        "experiment": "e04_real_longitudinal",
        "opencv": cv.__version__,
        "numpy": np.__version__,
        "runtime_s": round(time.perf_counter() - t0, 3),
        "modes": mode_results,
    }
    out_path = RESULTS_DIR / "real_longitudinal.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['runtime_s']} s")
    for mode, md in mode_results.items():
        b = md["baseline_2x_all3"]
        b42 = md["baseline_2x_ct18_ct19_42"]
        s = md["multicue_tau250_m2p5_all3"]
        u = md["multicue_tau350_m2p5_all3"]
        print(f"\nMode [{mode}]:")
        print(f"  Baseline 2x (all 3): present {b['present_correct']}/{b['present_n']}, absent false {b['absent_false_accept']}/{b['absent_n']} (FAR={b['false_accept_rate']:.3f})")
        print(f"  Baseline 2x (18+19): present {b42['present_correct']}/{b42['present_n']}, absent false {b42['absent_false_accept']}/{b42['absent_n']}, geo false {b42['absent_geo_false']}/{b42['absent_n']}")
        print(f"  MultiCue (250, 2.5): present {s['present_correct']}/{s['present_n']} (CAR={s['correct_accept_rate']:.3f}), absent false {s['absent_false_accept']}/{s['absent_n']} (FAR={s['false_accept_rate']:.3f})")
        print(f"  MultiCue (350, 2.5): present {u['present_correct']}/{u['present_n']} (CAR={u['correct_accept_rate']:.3f}), absent false {u['absent_false_accept']}/{u['absent_n']} (FAR={u['false_accept_rate']:.3f})")


if __name__ == "__main__":
    main()
