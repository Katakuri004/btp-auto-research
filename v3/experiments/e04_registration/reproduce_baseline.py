"""Task 1: Exact reproduction of repository baseline registration failures.

Reproduces:
1. CT017_1 flank silhouette alignment (0/11 passing pairs) — knowledge/reviews/ct017_flank_alignment.py
2. CT017_1 datum transfer (0/11 same-time & earlier routes) — knowledge/reviews/ct017_datum_transfer.py
3. CT018_1 + CT019_1 missing-mate triplets (4/42 texture false selections: 0/12 + 4/30;
   1/42 geometry false selection; 23/23 present controls correct) — knowledge/reviews/extradrey_missing_mate.py

Cross-checks every reproduced metric directly against the saved JSON artifacts in
experiments/morphology-and-wear-label/runs/.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

# Allow importing existing frozen baseline modules directly (read-only!)
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
sys.path.insert(0, str(REPO_ROOT / "knowledge" / "reviews"))
sys.path.insert(0, str(HERE))

import ct017_flank_alignment as base_align  # noqa: E402
import ct017_datum_transfer as base_transfer  # noqa: E402
import extradrey_pairing as base_pairing  # noqa: E402
import extradrey_missing_mate as base_missing  # noqa: E402

from common import (  # noqa: E402
    DATA_ROOT,
    EXPECTED_SHA256,
    RESULTS_DIR,
    load_frames_from_tar,
    verify_sha256,
)


def reproduce_flank_alignment(frames_17: dict, saved_json: dict) -> dict:
    """Re-run exact baseline ct017_flank_alignment.compare logic on 11 CT017_1 pairs."""
    t0 = time.perf_counter()
    setup = [frames_17[(0, "FF")], frames_17[(0, "FFL")]]
    rows = {}
    mismatches = []
    for t in base_align.TIMES:
        pair = [frames_17[(t, "FF")], frames_17[(t, "FFL")]]
        r = base_align.compare(pair, setup)
        rows[str(t)] = r
        ref = saved_json["pairs"][str(t)]
        if r["pass"] != ref["pass"] or r["texture"].get("inliers") != ref["texture"].get("inliers"):
            mismatches.append((t, r["texture"].get("inliers"), ref["texture"].get("inliers")))
    passing = sum(r["pass"] for r in rows.values())
    cov_both = sum(all(s["count"] >= 11 for s in r["strips"].values()) for r in rows.values() if "strips" in r)
    p90_both = sum(all(s.get("fit_p90_px", 999) <= 8 for s in r["strips"].values()) for r in rows.values() if "strips" in r)
    med_55 = float(np.median([r["strips"]["55"]["fit_p90_px"] for r in rows.values() if "strips" in r]))
    med_90 = float(np.median([r["strips"]["90"]["fit_p90_px"] for r in rows.values() if "strips" in r]))
    med_55_c = float(np.median([r["strips"]["55"]["center_p90_px"] for r in rows.values() if "strips" in r]))
    med_90_c = float(np.median([r["strips"]["90"]["center_p90_px"] for r in rows.values() if "strips" in r]))
    return {
        "scored_pairs": len(rows),
        "passing_pairs": passing,
        "coverage_both_levels": cov_both,
        "p90_within_limit_both_levels": p90_both,
        "median_fitted_p90_level55_px": round(med_55, 4),
        "median_centered_p90_level55_px": round(med_55_c, 4),
        "median_fitted_p90_level90_px": round(med_90, 4),
        "median_centered_p90_level90_px": round(med_90_c, 4),
        "saved_passing_pairs": saved_json["passing_pairs"],
        "exact_parity_with_saved": len(mismatches) == 0,
        "mismatches": mismatches,
        "runtime_s": round(time.perf_counter() - t0, 3),
        "pairs": {
            t: {
                "pass": r["pass"],
                "inliers": r["texture"].get("inliers"),
                "scale": round(r["texture"].get("scale", 0.0), 5),
                "rotation_deg": round(r["texture"].get("rotation_deg", 0.0), 4),
                "count_55": r["strips"]["55"]["count"],
                "fit_p90_55": round(r["strips"]["55"]["fit_p90_px"], 4),
                "center_p90_55": round(r["strips"]["55"]["center_p90_px"], 4),
                "count_90": r["strips"]["90"]["count"],
                "fit_p90_90": round(r["strips"]["90"]["fit_p90_px"], 4),
                "center_p90_90": round(r["strips"]["90"]["center_p90_px"], 4),
                "bar_ff_span_px": r["bars"]["FF"]["span_px"],
                "bar_ffl_span_px": r["bars"]["FFL"]["span_px"],
            }
            for t, r in rows.items()
        },
    }


def reproduce_datum_transfer(frames_17: dict, saved_json: dict) -> dict:
    """Re-run exact baseline ct017_datum_transfer logic on CT017_1."""
    t0 = time.perf_counter()
    setup = [frames_17[(0, "FF")], frames_17[(0, "FFL")]]
    initial = base_align.grey(setup[0])
    y = np.mean([base_align.silhouette(initial, t)[base_align.STATIONS] for t in (55, 90)], axis=0)
    points = np.column_stack((base_align.STATIONS, y))
    h0, l0 = (base_align.texture(base_align.grey(im)) for im in setup)
    links = {"H0-L0": base_transfer.connection(h0, l0, 2 / 3)}
    bars = {0: [base_align.bar(im, im) for im in setup]}
    visits = {}
    prev = None
    for t in [30, *base_align.TIMES]:
        pair = [frames_17[(t, "FF")], frames_17[(t, "FFL")]]
        bars[t] = [base_align.bar(im, ref) for im, ref in zip(pair, setup)]
        h = base_align.texture(base_align.grey(pair[0]))
        links[f"H0-H{t}"] = base_transfer.connection(h0, h, 1)
        if t in base_align.TIMES:
            low = base_align.texture(base_align.grey(pair[1]))
            links[f"L0-L{t}"] = base_transfer.connection(l0, low, 1)
            low_route = ["H0-L0", f"L0-L{t}"]
            visits[str(t)] = {}
            for name, s, desc in (("same", t, h), ("earlier", t - 30, prev)):
                cross = f"H{s}-L{t}"
                links[cross] = base_transfer.connection(desc, low, 2 / 3)
                bars_ok = all(b["usable"] for b in (*bars[0], bars[s][0], bars[t][1]))
                visits[str(t)][name] = base_transfer.compare(
                    points, links, [f"H0-H{s}", cross], low_route, bars_ok
                )
        prev = h

    same_pass = sum(visits[str(t)]["same"]["pass"] for t in base_align.TIMES)
    earlier_pass = sum(visits[str(t)]["earlier"]["pass"] for t in base_align.TIMES)
    usable_h0_ht = sum(links[f"H0-H{t}"]["usable"] for t in base_align.TIMES)
    usable_l0_lt = sum(links[f"L0-L{t}"]["usable"] for t in base_align.TIMES)
    usable_ht_lt = sum(links[f"H{t}-L{t}"]["usable"] for t in base_align.TIMES)
    usable_prev_lt = sum(links[f"H{t-30}-L{t}"]["usable"] for t in base_align.TIMES)

    link_mismatches = []
    for k, v in links.items():
        ref = saved_json["links"].get(k)
        if ref is None or v.get("inliers", 0) != ref.get("inliers", 0) or v["usable"] != ref["usable"]:
            link_mismatches.append((k, v.get("inliers", 0), None if ref is None else ref.get("inliers", 0)))

    return {
        "scored_visits": len(base_align.TIMES),
        "same_time_passes": same_pass,
        "earlier_route_passes": earlier_pass,
        "total_links": len(links),
        "usable_links": sum(v["usable"] for v in links.values()),
        "usable_H0_L0": int(links["H0-L0"]["usable"]),
        "usable_H0_H30": int(links["H0-H30"]["usable"]),
        "usable_H0_Ht": usable_h0_ht,
        "usable_L0_Lt": usable_l0_lt,
        "usable_Ht_Lt": usable_ht_lt,
        "usable_Hprev_Lt": usable_prev_lt,
        "ht_lt_inlier_range": [
            min(links[f"H{t}-L{t}"].get("inliers", 0) for t in base_align.TIMES),
            max(links[f"H{t}-L{t}"].get("inliers", 0) for t in base_align.TIMES),
        ],
        "hprev_lt_inlier_range": [
            min(links[f"H{t-30}-L{t}"].get("inliers", 0) for t in base_align.TIMES),
            max(links[f"H{t-30}-L{t}"].get("inliers", 0) for t in base_align.TIMES),
        ],
        "exact_parity_with_saved": len(link_mismatches) == 0,
        "mismatches": link_mismatches,
        "runtime_s": round(time.perf_counter() - t0, 3),
        "h0_ht_inliers": {str(t): links[f"H0-H{t}"].get("inliers", 0) for t in [30, *base_align.TIMES]},
        "l0_lt_inliers": {str(t): links[f"L0-L{t}"].get("inliers", 0) for t in base_align.TIMES},
        "h0_l0_inliers": links["H0-L0"].get("inliers", 0),
    }


def reproduce_missing_mate(frames_by_edge: dict, saved_json: dict) -> dict:
    """Re-run exact baseline extradrey_missing_mate logic on CT018_1 and CT019_1."""
    t0 = time.perf_counter()
    summary = {}
    all_mismatches = []
    tot_absent = 0
    tot_tex_false = 0
    tot_tex_abstain = 0
    tot_geo_false = 0
    tot_present_ok = 0
    tot_present = 0
    false_cases = []

    for edge in ("CT018_1", "CT019_1"):
        _, _, start, end = base_pairing.ARCHIVES[edge]
        high = {
            s: base_align.texture(base_align.grey(frames_by_edge[edge][(s, "FF")]))
            for s in range(start, end + 1, 30)
        }
        e_absent = 0
        e_tex_false = 0
        e_tex_abstain = 0
        e_geo_false = 0
        e_present_ok = 0
        e_present = 0

        for t in range(start + 30, end, 30):
            low = base_align.texture(base_align.grey(frames_by_edge[edge][(t, "FFL")]))
            links = {
                delta: base_transfer.connection(high[t + delta], low, 2 / 3)
                for delta in (-60, -30, 0, 30, 60)
                if (t + delta) in high
            }
            present = base_missing.select(links, (-30, 0, 30))
            e_present += 1
            if present["selected"] == 0:
                e_present_ok += 1

            ref_obs = saved_json[edge][str(t)]
            for delta, link in links.items():
                if link.get("inliers", 0) != ref_obs["inliers"][str(delta)]:
                    all_mismatches.append((edge, t, delta, link.get("inliers", 0), ref_obs["inliers"][str(delta)]))

            for k in (-60, 60):
                if k not in links:
                    continue
                sel = base_missing.select(links, (-30, 30, k))
                e_absent += 1
                if sel["selected"] is not None:
                    e_tex_false += 1
                    false_cases.append(
                        {
                            "edge": edge,
                            "target_s": t,
                            "replacement_s": k,
                            "selected_offset_s": sel["selected"],
                            "geometry_offset_s": sel["geometry"],
                            "inliers": {str(o): links[o].get("inliers", 0) for o in (-30, 30, k)},
                        }
                    )
                else:
                    e_tex_abstain += 1
                if sel["geometry"] is not None:
                    e_geo_false += 1

        summary[edge] = {
            "present_targets": e_present,
            "present_correct": e_present_ok,
            "absent_triplets": e_absent,
            "texture_false_selections": e_tex_false,
            "texture_abstentions": e_tex_abstain,
            "geometry_false_selections": e_geo_false,
        }
        tot_present += e_present
        tot_present_ok += e_present_ok
        tot_absent += e_absent
        tot_tex_false += e_tex_false
        tot_tex_abstain += e_tex_abstain
        tot_geo_false += e_geo_false

    return {
        "present_targets": tot_present,
        "present_correct": tot_present_ok,
        "absent_triplets": tot_absent,
        "texture_false_selections": tot_tex_false,
        "texture_abstentions": tot_tex_abstain,
        "geometry_false_selections": tot_geo_false,
        "by_edge": summary,
        "false_selection_cases": false_cases,
        "exact_parity_with_saved": len(all_mismatches) == 0,
        "mismatches": all_mismatches,
        "runtime_s": round(time.perf_counter() - t0, 3),
    }


def main() -> None:
    t_start = time.perf_counter()
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Verify archive checksums once
    hashes = {edge: verify_sha256(DATA_ROOT / f"{edge}.tar", sha) for edge, sha in EXPECTED_SHA256.items()}

    # Load only required timestamps per archive (selective tar read, no disk extraction)
    frames_17 = load_frames_from_tar("CT017_1", times=list(range(0, 361, 30)))
    frames_18 = load_frames_from_tar("CT018_1", times=list(range(30, 271, 30)))
    frames_19 = load_frames_from_tar("CT019_1", times=list(range(90, 601, 30)))

    runs_dir = REPO_ROOT / "experiments" / "morphology-and-wear-label" / "runs"
    saved_align = json.loads((runs_dir / "2026-12-12-02-flank-alignment" / "alignment.json").read_text())
    saved_transfer = json.loads((runs_dir / "2026-12-12-03-datum-transfer" / "transfer.json").read_text())
    saved_missing = json.loads((runs_dir / "2026-12-12-05-missing-mate" / "missing.json").read_text())

    r_align = reproduce_flank_alignment(frames_17, saved_align)
    r_transfer = reproduce_datum_transfer(frames_17, saved_transfer)
    r_missing = reproduce_missing_mate({"CT018_1": frames_18, "CT019_1": frames_19}, saved_missing)

    out = {
        "experiment": "e04_baseline_reproduction",
        "opencv": cv.__version__,
        "numpy": np.__version__,
        "sha256_verified": hashes,
        "total_runtime_s": round(time.perf_counter() - t_start, 3),
        "flank_alignment_ct017": r_align,
        "datum_transfer_ct017": r_transfer,
        "missing_mate_ct018_ct019": r_missing,
    }
    out_path = RESULTS_DIR / "baseline_reproduction.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path}")
    print(f"  CT017_1 flank alignment: {r_align['passing_pairs']}/{r_align['scored_pairs']} (parity={r_align['exact_parity_with_saved']})")
    print(f"  CT017_1 datum transfer:  same={r_transfer['same_time_passes']}/11, earlier={r_transfer['earlier_route_passes']}/11 (parity={r_transfer['exact_parity_with_saved']})")
    print(
        f"  Missing-mate: texture {r_missing['texture_false_selections']}/{r_missing['absent_triplets']} "
        f"(CT018={r_missing['by_edge']['CT018_1']['texture_false_selections']}/{r_missing['by_edge']['CT018_1']['absent_triplets']}, "
        f"CT019={r_missing['by_edge']['CT019_1']['texture_false_selections']}/{r_missing['by_edge']['CT019_1']['absent_triplets']}), "
        f"geometry={r_missing['geometry_false_selections']}/{r_missing['absent_triplets']}, "
        f"present={r_missing['present_correct']}/{r_missing['present_targets']} (parity={r_missing['exact_parity_with_saved']})"
    )


if __name__ == "__main__":
    main()
