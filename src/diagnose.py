import csv
from pathlib import Path
import cv2
import numpy as np

ROOT = Path("data/source/nav/data/calibrated")
with open("inventory/eligible_pairs.csv", newline="") as f:
    pairs = list(csv.DictReader(f))[:10]

def best_dy(L, R, max_dy=6, margin=100):
    h, w = L.shape
    Lc = L[max_dy:h - max_dy, margin:w - margin]
    a = (Lc - Lc.mean()) / (Lc.std() + 1e-6)
    best = (-2.0, 0)
    for dy in range(-max_dy, max_dy + 1):
        Rc = R[max_dy + dy:h - max_dy + dy, margin:w - margin]
        b = (Rc - Rc.mean()) / (Rc.std() + 1e-6)
        c = float((a * b).mean())
        if c > best[0]:
            best = (c, dy)
    return best[1], best[0]

matcher = cv2.StereoSGBM_create(minDisparity=0, numDisparities=160, blockSize=5,
                                P1=200, P2=800, uniquenessRatio=10,
                                speckleWindowSize=100, speckleRange=2,
                                mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

for p in pairs:
    L = cv2.imread(str(ROOT / p["left_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    R = cv2.imread(str(ROOT / p["right_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    dy, corr = best_dy(L, R)
    disp = matcher.compute(L.astype(np.uint8), R.astype(np.uint8)).astype(np.float32) / 16.0
    valid = disp[disp > 0]
    at_limit = float((valid >= 150).mean()) if valid.size else 0.0
    print(f"{Path(p['left_file']).stem[:34]}  dy={dy:+d}  corr_dy={corr:.2f}  "
          f"median={np.median(valid):.1f}  share_near_limit={at_limit:.2f}")