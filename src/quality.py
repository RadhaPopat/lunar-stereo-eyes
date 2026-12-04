import csv
from pathlib import Path
import cv2
import numpy as np

RECT_L = Path("outputs/rectified/left")
RECT_R = Path("outputs/rectified/right")
SIZE = 1024
MARGIN = 100
DMAX = 6
BANDS = {
    "top": (60, SIZE // 3),
    "mid": (SIZE // 3, 2 * SIZE // 3),
    "bot": (2 * SIZE // 3, SIZE - 60),
}


def ncc(a, b):
    a = (a - a.mean()) / (a.std() + 1e-6)
    b = (b - b.mean()) / (b.std() + 1e-6)
    return float((a * b).mean())


def band_best(L, R, r0, r1):
    best = (-2.0, 0)
    for dy in range(-DMAX, DMAX + 1):
        if r0 + dy < 0 or r1 + dy > SIZE:
            continue
        s = ncc(L[r0:r1, MARGIN:SIZE - MARGIN], R[r0 + dy:r1 + dy, MARGIN:SIZE - MARGIN])
        if s > best[0]:
            best = (s, dy)
    return best[1], best[0]


with open("inventory/eligible_pairs.csv", newline="") as f:
    pairs = list(csv.DictReader(f))

rows = []
for p in pairs:
    name = Path(p["left_file"]).stem
    L = cv2.imread(str(RECT_L / f"{name}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    R = cv2.imread(str(RECT_R / f"{name}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    row = {"pair": name}
    for key, (r0, r1) in BANDS.items():
        dy, s = band_best(L, R, r0, r1)
        row[f"{key}_dy"] = dy
        row[f"{key}_corr"] = round(s, 3)
    # Rule fixed in advance: far field must align at offset 0 or +/-1 with corr >= 0.8
    row["keep"] = int(row["top_corr"] >= 0.8 and abs(row["top_dy"]) <= 1)
    rows.append(row)

Path("inventory").mkdir(exist_ok=True)
with open("inventory/rectified_quality.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

kept = sum(r["keep"] for r in rows)
print(f"{len(rows)} pairs scored, {kept} kept, {len(rows) - kept} flagged")
print("full table in inventory/rectified_quality.csv")