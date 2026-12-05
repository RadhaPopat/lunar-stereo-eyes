import csv
import random
from collections import defaultdict
from pathlib import Path

QUALITY = Path("inventory/rectified_quality.csv")
LABELS = Path("labels")
OUT = Path("inventory/splits.csv")
SEED = 42
FRACTIONS = {"train": 0.6, "val": 0.2, "test": 0.2}


def group_key(pair_name):
    # The last filename field before the extension is the rover mobility ID (SIS Table 21).
    # Adjacent mobilities overlap on the same terrain, so group them in blocks of five.
    mob = int(pair_name.split("_")[7])
    start = (mob // 5) * 5
    return f"mob{start:03d}-{start + 4:03d}"

with open(QUALITY, newline="") as f:
    kept = [r["pair"] for r in csv.DictReader(f) if r["keep"] == "1"]

groups = defaultdict(list)
for name in kept:
    groups[group_key(name)].append(name)

keys = sorted(groups)
random.Random(SEED).shuffle(keys)

n = len(keys)
cut1 = round(n * FRACTIONS["train"])
cut2 = cut1 + round(n * FRACTIONS["val"])
assignment = {}
for i, key in enumerate(keys):
    split = "train" if i < cut1 else "val" if i < cut2 else "test"
    for name in groups[key]:
        assignment[name] = split

rows = []
for name in sorted(kept):
    has_label = (LABELS / f"{name}.png").exists()
    rows.append({
        "pair": name,
        "group": group_key(name),
        "split": assignment[name],
        "has_label": int(has_label),
    })

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"{len(kept)} kept pairs in {n} groups")
for s in ("train", "val", "test"):
    count = sum(1 for r in rows if r["split"] == s)
    labelled = sum(1 for r in rows if r["split"] == s and r["has_label"])
    print(f"  {s}: {count} pairs, {labelled} labelled")
print(f"written to {OUT}")