import csv
from pathlib import Path
import cv2
import numpy as np

RECT_L = Path("outputs/rectified/left")
RECT_R = Path("outputs/rectified/right")
OUT = Path("outputs/checks")
OUT.mkdir(parents=True, exist_ok=True)

with open("inventory/rectified_quality.csv", newline="") as f:
    rows = list(csv.DictReader(f))

sample = [r for r in rows if r["keep"] == "1"][:2] + [r for r in rows if r["keep"] == "0"][:2]

for r in sample:
    name = r["pair"]
    L = cv2.imread(str(RECT_L / f"{name}.png"), cv2.IMREAD_GRAYSCALE)
    R = cv2.imread(str(RECT_R / f"{name}.png"), cv2.IMREAD_GRAYSCALE)
    # Left image in red, right image in green and blue (OpenCV uses B, G, R order)
    ana = np.dstack([R, R, L])
    tag = "keep" if r["keep"] == "1" else "flag"
    cv2.imwrite(str(OUT / f"{tag}_{name[18:40]}.png"), ana)
    print(f"saved {tag}_{name[18:40]}.png")