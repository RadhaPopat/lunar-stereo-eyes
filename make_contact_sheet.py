import csv
from pathlib import Path
from PIL import Image, ImageDraw

CAL_ROOT = Path("data/source/nav/data/calibrated")
PAIRS = Path("inventory/pairs.csv")
OUT = Path("inventory/checks/contact_sheet.png")
N_PAIRS = 6          # how many pairs to show
THUMB_WIDTH = 500    # width of each image in pixels

with open(PAIRS, newline="") as f:
    pairs = list(csv.DictReader(f))[:N_PAIRS]

rows = []
for p in pairs:
    left = Image.open(CAL_ROOT / p["left_file"]).convert("RGB")
    right = Image.open(CAL_ROOT / p["right_file"]).convert("RGB")

    scale = THUMB_WIDTH / left.width
    left = left.resize((THUMB_WIDTH, int(left.height * scale)))
    right = right.resize((THUMB_WIDTH, int(right.height * scale)))

    row = Image.new("RGB", (THUMB_WIDTH * 2 + 10, max(left.height, right.height) + 25), "white")
    row.paste(left, (0, 25))
    row.paste(right, (THUMB_WIDTH + 10, 25))
    draw = ImageDraw.Draw(row)
    draw.text((5, 5), f"LEFT  {Path(p['left_file']).name}", fill="black")
    draw.text((THUMB_WIDTH + 15, 5), f"RIGHT  gap {p['gap_seconds']} s", fill="black")
    rows.append(row)

sheet_height = sum(r.height for r in rows) + 10 * len(rows)
sheet = Image.new("RGB", (rows[0].width, sheet_height), "white")
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 10

OUT.parent.mkdir(parents=True, exist_ok=True)
sheet.save(OUT)
print(f"saved {OUT} with {len(rows)} pairs")