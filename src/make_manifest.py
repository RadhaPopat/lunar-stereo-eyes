import csv
from pathlib import Path

PAIRS = Path("inventory/pairs.csv")
EXCLUSIONS = Path("inventory/exclusions.csv")
ELIGIBLE = Path("inventory/eligible_pairs.csv")

with open(EXCLUSIONS, newline="") as f:
    excluded = {Path(r["file"]).stem: r["reason"] for r in csv.DictReader(f)}

with open(PAIRS, newline="") as f:
    pairs = list(csv.DictReader(f))

eligible = []
for p in pairs:
    left_id = Path(p["left_file"]).stem
    if left_id in excluded:
        continue
    eligible.append(p)

with open(ELIGIBLE, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=pairs[0].keys())
    writer.writeheader()
    writer.writerows(eligible)

print(f"{len(pairs)} pairs, {len(pairs) - len(eligible)} excluded, {len(eligible)} eligible")