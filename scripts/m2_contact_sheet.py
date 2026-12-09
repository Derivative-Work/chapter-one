"""M2: contact sheets of the review stills -> review/m2/k_components.jpg (every K shot) and review/m2/look.jpg (the
wrapper's states), each tile labelled with its file name. Usage: .venv/bin/python -I scripts/m2_contact_sheet.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "review/m2"
FONT = ImageFont.truetype(str(ROOT / "remotion/public/fonts/CourierPrime-Bold.ttf"), 20)


def sheet(names, out, cols, tw=640):
    th = tw * 9 // 16
    rows = -(-len(names) // cols)
    im = Image.new("RGB", (cols * tw, rows * (th + 28)), "#111")
    dr = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        t = Image.open(D / f"{n}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 28)
        im.paste(t, (x, y))
        dr.text((x + 6, y + th + 3), n, fill="#eee", font=FONT)
    im.save(D / out, quality=88)
    print(out, im.size)


jobs = [j["name"] for j in json.load(open(D / "stills.json"))]
sheet([n for n in jobs if n.startswith("k") or n.startswith("caption")], "k_components.jpg", 5)
sheet([n for n in jobs if n.startswith(("look", "w", "o"))], "look.jpg", 4)
