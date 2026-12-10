"""Shot 51: "a number climbing on a banner". The lantern slide of shot 47 changes to a number that climbs, and a
brushed line that climbs with it: one picture for each frame of the shot, made by code (no painted text). The number
runs from config/sleeve.json's `counter_51.from` to its `to`, multiplying evenly, and holds at the top for the last
frames; it has no label: the brief names none, and no word is invented for it.
The set lays these over the painted cloth as it does the slide (blender/set_towertop.py slide_seq=).
Usage: .venv/bin/python -I scripts/counter.py [frames=77]
  -> assets/gen/code/counter_51/counter_0001.png ..., review/m4/counter_51.jpg
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KV = dict(a.split("=") for a in sys.argv[1:])
N = int(KV.get("frames", 77))
SLEEVE = json.load(open("config/sleeve.json"))
C = SLEEVE["counter_51"]
FIT = json.load(open("config/towertop_fit.json"))["slide"]
W = 1600
H = round(W * FIT["h"] / FIT["w"])
serif = lambda px: ImageFont.truetype("remotion/public/fonts/OldStandard-Bold.ttf", px)
INDIGO, RED = (38, 34, 84), (132, 30, 22)
HOLD = 10  # frames the number stands at the top

yy, xx = np.mgrid[:H, :W]
r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
fall = np.clip(1 - 0.34 * r ** 2.2, 0, 1)[..., None]
FIELD = Image.fromarray((np.array([252, 238, 204]) * fall + np.array([150, 104, 52]) * (1 - fall)).astype(np.uint8))
X0, X1, Y0, Y1 = W * 0.1, W * 0.9, H * 0.86, H * 0.5  # the line's box: it starts low at the left and ends high at the right
curve = lambda u: (math.exp(3.4 * u) - 1) / (math.exp(3.4) - 1)
size = 250
d0 = ImageDraw.Draw(FIELD)
while d0.textlength(f"{C['to']:,}", font=serif(size)) > W * 0.84:
    size -= 6
FONT = serif(size)
out = Path("assets/gen/code/counter_51")
out.mkdir(parents=True, exist_ok=True)
picked = []
for f in range(1, N + 1):
    t = min((f - 1) / (N - 1 - HOLD), 1.0)
    value = round(C["from"] * (C["to"] / C["from"]) ** t)
    im = FIELD.copy()
    d = ImageDraw.Draw(im)
    d.line((X0, Y0 + 14, X1, Y0 + 14), fill=INDIGO, width=4)
    steps = int(900 * t)
    for i in range(steps + 1):  # the line, laid with a loaded brush that thins as it climbs
        u = i / 900
        x, y = X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * curve(u)
        rad = 9 - 3.5 * u + 1.5 * math.sin(u * 40)
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=RED)
    text = f"{value:,}"
    d.text(((W - d.textlength(text, font=FONT)) / 2, H * 0.1), text, font=FONT, fill=INDIGO)
    im.save(out / f"counter_{f:04d}.png")
    if f in (1, N // 3, 2 * N // 3, N):
        picked.append(im.resize((W // 2, H // 2), Image.LANCZOS))
sheet = Image.new("RGB", (W * 2, H // 2))
for i, im in enumerate(picked):
    sheet.paste(im, (i * W // 2, 0))
sheet.save("review/m4/counter_51.jpg", quality=90)
print(N, "frames ->", out, "| from", f"{C['from']:,}", "to", f"{C['to']:,}", "| type", size, "px")
