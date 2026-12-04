from pathlib import Path
import csv

root = Path("data/source/nav/data/calibrated")  # adjust if your path differs
rows = []
for png in sorted(root.rglob("*.png")):
    parts = png.stem.split("_")
    side = parts[2]            # ncl or ncr
    rows.append({
        "file": str(png.relative_to(root)),
        "side": side,
        "timestamp": parts[3],
        "site": parts[6],
        "seq": parts[7],
    })

Path("inventory").mkdir(exist_ok=True)
with open("inventory/products.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(len(rows), "calibrated products written")