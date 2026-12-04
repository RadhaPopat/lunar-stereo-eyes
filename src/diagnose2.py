import csv
from pathlib import Path
import cv2
import numpy as np

ROOT = Path("data/source/nav/data/calibrated")
with open("inventory/eligible_pairs.csv", newline="") as f:
    pairs = list(csv.DictReader(f))[:5]

def ncc(a, b):
    a = (a - a.mean()) / (a.std() + 1e-6)
    b = (b - b.mean()) / (b.std() + 1e-6)
    return float((a * b).mean())

def best_dy(L, R, r0, r1, dmax=20, margin=100):
    w = L.shape[1]
    best = (-2.0, 0)
    for dy in range(-dmax, dmax + 1):
        if r0 + dy < 0 or r1 + dy > L.shape[0]:
            continue
        a = L[r0:r1, margin:w - margin]
        b = R[r0 + dy:r1 + dy, margin:w - margin]
        c = ncc(a, b)
        if c > best[0]:
            best = (c, dy)
    return best[1], best[0]

sgbm = cv2.StereoSGBM_create(minDisparity=0, numDisparities=96, blockSize=5,
                             P1=200, P2=800, uniquenessRatio=10,
                             speckleWindowSize=100, speckleRange=2,
                             mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)

for p in pairs:
    L = cv2.imread(str(ROOT / p["left_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    R = cv2.imread(str(ROOT / p["right_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    h, w = L.shape

    dy_full, corr_full = best_dy(L, R, 60, h - 60)
    dy_top, _ = best_dy(L, R, 60, h // 3)
    dy_mid, _ = best_dy(L, R, h // 3, 2 * h // 3)
    dy_bot, _ = best_dy(L, R, 2 * h // 3, h - 60)

    # Shift the right image so that R2[y] = R[y + dy_full] lines up with L[y]
    M = np.float32([[1, 0, 0], [0, 1, -dy_full]])
    R2 = cv2.warpAffine(R, M, (w, h))

    disp = sgbm.compute(L.astype(np.uint8), R2.astype(np.uint8)).astype(np.float32) / 16.0
    valid = disp[disp > 0]
    if valid.size:
        counts = np.bincount(np.round(valid).astype(int))
        mode_value = int(counts.argmax())
        mode_share = counts.max() / valid.size
        med = np.median(valid)
    else:
        mode_value, mode_share, med = -1, 0.0, 0.0

    print(f"{Path(p['left_file']).stem[:34]}  dy_full={dy_full:+d} (corr {corr_full:.2f})  "
          f"top={dy_top:+d} mid={dy_mid:+d} bot={dy_bot:+d}  "
          f"after_fix: median={med:.1f} mode={mode_value} mode_share={mode_share:.2f}")