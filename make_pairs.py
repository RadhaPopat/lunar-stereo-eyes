import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

TOLERANCE = 60.0  # seconds, our chosen limit (see pairing_rule.md)
PRODUCTS = Path("inventory/products.csv")
PAIRS = Path("inventory/pairs.csv")
FLAGGED = Path("inventory/flagged.csv")


def parse(file_rel):
    """Split a filename into its pairing key, side, and time in seconds."""
    parts = Path(file_rel).stem.split("_")
    # parts: ch3, nav, <phase><type><side>, <timestamp>, d, img, site, seq
    code = parts[2]
    ts = parts[3]
    seconds = datetime.strptime(ts[:15], "%Y%m%dT%H%M%S").timestamp()
    seconds += float("0." + ts[15:]) if len(ts) > 15 else 0.0
    return {
        "file": file_rel,
        "side": code[-1],                       # 'l' or 'r'
        "key": (code[:-1], parts[4], parts[5], parts[6], parts[7]),
        "time": seconds,
        "timestamp": ts,
    }


def main():
    with open(PRODUCTS, newline="") as f:
        products = list(csv.DictReader(f))

    groups = defaultdict(lambda: {"l": [], "r": []})
    for row in products:
        info = parse(row["file"])
        groups[info["key"]][info["side"]].append(info)

    pairs, flagged = [], []
    for key, sides in sorted(groups.items()):
        candidates = []
        for left in sides["l"]:
            for right in sides["r"]:
                gap = abs(left["time"] - right["time"])
                candidates.append((gap, left, right))
        candidates.sort(key=lambda c: c[0])

        used_left, used_right = set(), set()
        for gap, left, right in candidates:
            if gap > TOLERANCE:
                break
            if left["file"] in used_left or right["file"] in used_right:
                continue
            used_left.add(left["file"])
            used_right.add(right["file"])
            pairs.append({
                "group": "|".join(key),
                "left_file": left["file"],
                "right_file": right["file"],
                "gap_seconds": round(gap, 4),
                "status": "paired",
            })

        note = "multiple exposures in group" if len(sides["l"]) > 1 else ""
        for side_name, items in (("left", sides["l"]), ("right", sides["r"])):
            used = used_left if side_name == "left" else used_right
            for item in items:
                if item["file"] not in used:
                    flagged.append({
                        "group": "|".join(key),
                        "side": side_name,
                        "file": item["file"],
                        "reason": "no partner within tolerance",
                        "note": note,
                    })

    PAIRS.parent.mkdir(exist_ok=True)
    with open(PAIRS, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["group", "left_file", "right_file", "gap_seconds", "status"])
        writer.writeheader()
        writer.writerows(pairs)

    with open(FLAGGED, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["group", "side", "file", "reason", "note"])
        writer.writeheader()
        writer.writerows(flagged)

    gaps = [p["gap_seconds"] for p in pairs]
    print(f"{len(pairs)} pairs written to {PAIRS}")
    print(f"{len(flagged)} unpaired images written to {FLAGGED}")
    if gaps:
        print(f"gap range: {min(gaps)} to {max(gaps)} seconds")


if __name__ == "__main__":
    main()