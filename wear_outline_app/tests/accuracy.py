"""Write samples/accuracy.json from the JavaScript engine's own results (engine-photos.json and engine-odd.json).

Usage: .venv/Scripts/python wear_outline_app/tests/accuracy.py
"""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
P, O = [json.load(open(HERE / f)) for f in ("engine-photos.json", "engine-odd.json")]
E, new = P["worn"]["equal_weight"], [r for r in P["rows"] if r["t"] == 0]
U = O["counts"]["unrelated"]
n = sum(U.values())
worn = [r for r in P["rows"] if r["t"] > 0]
ins = ["CT002", "CT011", "CT012"]
r1 = lambda v: round(float(v), 1)
edge = r1(np.mean([np.median([r["edge_signed_um"] for r in worn if r["insert"] == p and r.get("edge_signed_um") is not None]) for p in ins]))
band = r1(np.mean([r["mean_um"] for r in new if r.get("mean_um") is not None]))
A = {"photographs": len(worn), "inserts": ins, "border_error_um": r1(E["border_mean_abs_um"]), "border_error_median_um": r1(E["border_median_abs_um"]),
     "mean_width_error_um": r1(E["mean_width_abs_um"]), "max_width_error_um": r1(E["max_width_abs_um"]), "edge_found_share": E["found_share"],
     "refused_unrelated_share": round(U.get("refused", 0) / n, 2), "doubtful_unrelated_share": round(U.get("doubtful", 0) / n, 2), "wrongly_good_unrelated_share": round(U.get("good", 0) / n, 2),
     "unrelated_pictures": n, "worn_status": {s: sum(r["status"] == s for r in worn) for s in ("good", "doubtful", "refused")},
     "unworn_photographs": len(new), "unworn_band_um": band, "edge_outside_tool_um": edge,
     "per_insert": {p: {"photographs": P["worn"][p]["photographs"], "border_error_um": r1(P["worn"][p]["border_mean_abs_um"]), "mean_width_error_um": r1(P["worn"][p]["mean_width_abs_um"]),
                        "max_width_error_um": r1(P["worn"][p]["max_width_abs_um"])} for p in ins},
     "note": f"Compared with the wear border marked by the dataset authors, only where they marked wear. Each insert counts equally. The model cannot recognise a new edge: "
             f"on {len(new)} photographs of unworn edges it still drew a band of about {band:.0f} \u00b5m. The drawn cutting edge lies about {edge:.0f} \u00b5m outside the edge in the authors' masks. The width errors here do not include this."}
(HERE.parent / "samples/accuracy.json").write_text(json.dumps(A, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(A, indent=1, ensure_ascii=False))
