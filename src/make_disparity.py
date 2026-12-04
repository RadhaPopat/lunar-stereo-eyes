import csv
from pathlib import Path
import cv2
import numpy as np

OUT = Path("outputs/disparity_rect")
OUT.mkdir(parents=True, exist_ok=True)

with open("inventory/rectified_quality.csv", newline="") as f:
    keep = {r["pair"] for r in csv.DictReader(f) if r["keep"] == "1"}

matcher = cv2.StereoSGBM_create(minDisparity=0, numDisparities=160, blockSize=5,
                                P1=200, P2=800, uniquenessRatio=10,
                                speckleWindowSize=100, speckleRange=2,
                                mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

for name in sorted(keep):
    left = cv2.imread(f"outputs/rectified/left/{name}.png", cv2.IMREAD_GRAYSCALE)
    right = cv2.imread(f"outputs/rectified/right/{name}.png", cv2.IMREAD_GRAYSCALE)
    disp = matcher.compute(left, right).astype(np.float32) / 16.0
    np.save(OUT / f"{name}.npy", disp)
    valid = disp[disp > 0]
    med = np.median(valid) if valid.size else 0.0
    print(f"{name[18:40]}: valid {valid.size}, median {med:.1f} px")

print(f"done: {len(keep)} disparity maps in {OUT}")