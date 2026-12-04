import csv
from collections import Counter

TOLERANCE = 60.0
PRODUCTS = "inventory/products.csv"
PAIRS = "inventory/pairs.csv"

with open(PRODUCTS, newline="") as f:
    products = list(csv.DictReader(f))
with open(PAIRS, newline="") as f:
    pairs = list(csv.DictReader(f))

known = {row["file"] for row in products}
problems = []

if len(products) != 112:
    problems.append(f"products.csv has {len(products)} rows, expected 112")
if len(pairs) != 56:
    problems.append(f"pairs.csv has {len(pairs)} rows, expected 56")

for side in ("left_file", "right_file"):
    counts = Counter(p[side] for p in pairs)
    for name, n in counts.items():
        if n > 1:
            problems.append(f"{name} used in {n} pairs")

for p in pairs:
    if p["left_file"] not in known or p["right_file"] not in known:
        problems.append(f"missing from products.csv: {p['left_file']} / {p['right_file']}")
    if "ncl" not in p["left_file"] or "ncr" not in p["right_file"]:
        problems.append(f"wrong side order: {p['left_file']} / {p['right_file']}")
    if float(p["gap_seconds"]) > TOLERANCE:
        problems.append(f"gap over tolerance: {p['left_file']} ({p['gap_seconds']} s)")

gaps = [float(p["gap_seconds"]) for p in pairs]
print(f"pairs: {len(pairs)}")
print(f"gap range: {min(gaps):.2f} to {max(gaps):.2f} seconds")

multi = Counter(p["group"] for p in pairs)
repeated = {g: n for g, n in multi.items() if n > 1}
print(f"groups with more than one pair: {len(repeated)}")
for g, n in sorted(repeated.items()):
    print(f"  {g}: {n} pairs")

if problems:
    print("\nPROBLEMS:")
    for item in problems:
        print("  -", item)
else:
    print("\nAll checks passed.")