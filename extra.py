import numpy as np

def parse_cahv(path):
    vals = {}
    for line in open(path):
        if "=" in line and line.split("=")[0].strip() in ("C", "A", "H", "V"):
            key, rest = line.split("=", 1)
            vals[key.strip()] = np.array([float(x) for x in rest.split()])
    return vals

L = parse_cahv("docs/inav/nav/nav/calibration/ch3_nav_left_cahv.txt")
R = parse_cahv("docs/inav/nav/nav/calibration/ch3_nav_right_cahv.txt")

baseline = np.linalg.norm(L["C"] - R["C"])
f_left = np.linalg.norm(np.cross(L["A"], L["H"]))
f_right = np.linalg.norm(np.cross(R["A"], R["H"]))

H_unit = L["H"] / np.linalg.norm(L["H"])
V_unit = L["V"] / np.linalg.norm(L["V"])
B = L["C"] - R["C"]
print(f"baseline:          {baseline:.2f} units")
print(f"focal length (L):  {f_left:.1f} px")
print(f"focal length (R):  {f_right:.1f} px")
print(f"baseline along image x: {abs(B @ H_unit):.2f}")
print(f"baseline along image y: {abs(B @ V_unit):.2f}")