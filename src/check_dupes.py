import csv
from collections import Counter

with open("inventory/eligible_pairs.csv", newline="") as f:
    rows = list(csv.DictReader(f))

left_dupes = [k for k, v in Counter(r["left_file"] for r in rows).items() if v > 1]
right_dupes = [k for k, v in Counter(r["right_file"] for r in rows).items() if v > 1]

print(f"pairs: {len(rows)}")
print("left repeated:", left_dupes or "none")
print("right repeated:", right_dupes or "none")