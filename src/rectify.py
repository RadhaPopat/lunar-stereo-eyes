import csv
from pathlib import Path
import cv2
import numpy as np

CAL = Path("docs/inav/nav/nav/calibration")
ROOT = Path("data/source/nav/data/calibrated")
OUT_L = Path("outputs/rectified/left")
OUT_R = Path("outputs/rectified/right")
OUT_L.mkdir(parents=True, exist_ok=True)
OUT_R.mkdir(parents=True, exist_ok=True)
SIZE = 1024


def parse_cahv(path):
    vals = {}
    for line in open(path):
        if "=" in line:
            key, rest = line.split("=", 1)
            key = key.strip()
            if key in ("C", "A", "H", "V"):
                vals[key] = np.array([float(x) for x in rest.split()])
    return vals


def unit(v):
    return v / np.linalg.norm(v)


cam_l = parse_cahv(CAL / "ch3_nav_left_cahv.txt")
cam_r = parse_cahv(CAL / "ch3_nav_right_cahv.txt")

# Shared rectified frame: x runs from left camera to right camera,
# z is the mean viewing direction, y completes a right-handed frame.
x_r = unit(cam_r["C"] - cam_l["C"])
z_mean = unit(cam_l["A"] + cam_r["A"])
z_r = unit(z_mean - np.dot(z_mean, x_r) * x_r)
y_r = np.cross(z_r, x_r)
R = np.vstack([x_r, y_r, z_r])

f_l = np.linalg.norm(np.cross(cam_l["A"], cam_l["H"]))
f_r = np.linalg.norm(np.cross(cam_r["A"], cam_r["H"]))
f = 0.5 * (f_l + f_r)
c = (SIZE - 1) / 2

# Ray direction (in rover coordinates) for every pixel of the rectified image
u, v = np.meshgrid(np.arange(SIZE, dtype=np.float64),
                   np.arange(SIZE, dtype=np.float64))
rays = np.stack([(u - c) / f, (v - c) / f, np.ones_like(u)], axis=-1)
dirs = rays @ R


def make_maps(cam):
    """For each rectified pixel, find the matching pixel in the original CAHV image."""
    s = np.sign(np.dot(cam["A"], z_r))
    dA = dirs @ cam["A"]
    dH = dirs @ cam["H"]
    dV = dirs @ cam["V"]
    valid = (dA * s) > 1e-9
    safe = np.where(valid, dA, 1.0)
    mx = np.where(valid, dH / safe, -1.0)
    my = np.where(valid, dV / safe, -1.0)
    return mx.astype(np.float32), my.astype(np.float32)


map_l = make_maps(cam_l)
map_r = make_maps(cam_r)


def remap(img, m):
    return cv2.remap(img, m[0], m[1], cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def ncc(a, b):
    a = (a - a.mean()) / (a.std() + 1e-6)
    b = (b - b.mean()) / (b.std() + 1e-6)
    return float((a * b).mean())


def band_dy(L, R_img, r0, r1, dmax=6, margin=100):
    best = (-2.0, 0)
    for dy in range(-dmax, dmax + 1):
        if r0 + dy < 0 or r1 + dy > SIZE:
            continue
        a = L[r0:r1, margin:SIZE - margin]
        b = R_img[r0 + dy:r1 + dy, margin:SIZE - margin]
        score = ncc(a, b)
        if score > best[0]:
            best = (score, dy)
    return best[1], best[0]


with open("inventory/eligible_pairs.csv", newline="") as f:
    pairs = list(csv.DictReader(f))

bands = [(60, SIZE // 3), (SIZE // 3, 2 * SIZE // 3), (2 * SIZE // 3, SIZE - 60)]

for p in pairs:
    name = Path(p["left_file"]).stem
    left = cv2.imread(str(ROOT / p["left_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    right = cv2.imread(str(ROOT / p["right_file"]), cv2.IMREAD_GRAYSCALE).astype(np.float32)

    rl = remap(left, map_l)
    rr = remap(right, map_r)

    cv2.imwrite(str(OUT_L / f"{name}.png"), np.clip(rl, 0, 255).astype(np.uint8))
    cv2.imwrite(str(OUT_R / f"{name}.png"), np.clip(rr, 0, 255).astype(np.uint8))

    results = []
    for r0, r1 in bands:
        dy, score = band_dy(rl, rr, r0, r1)
        results.append(f"{dy:+d}({score:.2f})")
    print(f"{name[:34]}  top/mid/bottom dy: {'  '.join(results)}")

print(f"done: rectified pairs in outputs/rectified")