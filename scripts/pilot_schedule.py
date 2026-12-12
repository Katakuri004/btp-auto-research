"""Prepare a private, randomized visit sheet. No machine commands or readings."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from secrets import token_hex


def assignments(edges, visits, seed, land):
    """Balance order every two visits, and each order's first land every four."""
    if edges < 1 or visits < 2 or visits % 2:
        raise ValueError("Require at least one edge and a positive even number of visits")
    if land not in ("either", "near", "far") or not seed:
        raise ValueError("Specify a land rule and a nonempty seed")

    def draw(label):
        return sha256(f"pilot-v1/{seed}/{label}".encode()).hexdigest()

    seen = set()
    for edge in range(1, edges + 1):
        for visit in range(visits):
            block = visit // 2
            # One independent pseudorandom order bit per adjacent pair.
            flip = int(draw(f"order/{edge}/{block}"), 16) % 2
            order = ("AB", "BA")[flip ^ (visit % 2)]
            first = land
            if land == "either":
                flip = int(draw(f"land/{edge}/{block // 2}/{order}"), 16) % 2
                first = ("near", "far")[flip ^ (block % 2)]
            key = f"E{edge:03d}-V{visit+1:03d}"
            ids = ["I" + draw(f"image/{key}/{phase}")[:20] for phase in ("pre", "post")]
            if len(set(ids)) != 2 or seen.intersection(ids):
                raise ValueError("Duplicate blind image ID")
            seen.update(ids)
            yield {
                "visit_id": key, "edge_slot": edge, "block": block + 1,
                "assigned_order": order, "assigned_first_land": first,
                "pre_image_id": ids[0], "reserved_post_image_id": ids[1],
                "actual_order": "", "actual_first_land": "", "pass_1_id": "", "pass_2_id": "",
                "clock_event_id": "", "pre_status": "", "post_status": "",
                "eligibility": "", "reason": "",
            }


def prepare(name, edges, visits, land, seed):
    if not name.isascii() or not name.replace("-", "").isalnum():
        raise ValueError("Use a new alphanumeric run ID, optionally with hyphens")
    rows = list(assignments(edges, visits, seed, land))
    folder = Path(__file__).resolve().parents[1] / "data" / "meta" / name
    folder.mkdir(parents=True, exist_ok=False)
    path = folder / "assigned.csv"
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    digest = sha256(path.read_bytes()).hexdigest()
    (folder / "allocation.txt").write_text(
        f"pilot-v1\nseed={seed}\nedges={edges}\nvisits={visits}\nland={land}\n"
        f"assigned.csv sha256={digest}\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run_id")
    cli.add_argument("--edges", type=int, required=True)
    cli.add_argument("--visits", type=int, required=True)
    cli.add_argument("--land", choices=("near", "far", "either"), required=True)
    args = cli.parse_args()
    print(prepare(args.run_id, args.edges, args.visits, args.land, token_hex(16)))
