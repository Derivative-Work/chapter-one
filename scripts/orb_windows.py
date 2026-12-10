"""Shot 36: "the crystal fills with hundreds of tiny lit windows, each with someone looking out". The windows are made
by code and laid over the picked orb (`popup_orb`, scripts/orb.py): rows of small lit panes set out on the ball's near
half by latitude and longitude, the ball tipped a little toward the eye so the rows bow, so they crowd and narrow
toward its rim as things on a ball do, each with a plain dark head and shoulders at its sill. No faces, no words. A second picture gives every window the moment it lights (grey,
0 first, 1 last; seed m4_windows), so the set can light them one at a time.
Usage: .venv/bin/python -I scripts/orb_windows.py
  -> assets/gen/cutouts/popup_orb_windows.png (RGBA), popup_orb_windows_order.png (grey), review/m4/orb_windows.jpg
"""
import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SEED = json.load(open("config/seeds.json"))["m4_windows"]
rng = np.random.default_rng(SEED)
C = "assets/gen/cutouts/"
orb = Image.open(C + "popup_orb.png").convert("RGBA")
K = 4  # drawn four times the size and brought down, for clean small edges
W, H = orb.size[0] * 2 * K, orb.size[1] * 2 * K
alpha = np.asarray(orb)[..., 3] > 128
ys, xs = np.where(alpha)
cx, cy = (xs.min() + xs.max() + 1) / 2 * 2 * K, (ys.min() + ys.max() + 1) / 2 * 2 * K
R = (xs.max() - xs.min() + 1) / 2 * 2 * K * 0.955  # inside the glass's rim
pic = Image.new("RGBA", (W, H), (0, 0, 0, 0))
order = Image.new("L", (W, H), 255)
d, do = ImageDraw.Draw(pic), ImageDraw.Draw(order)
ROWS, n, TIP = 17, 0, math.radians(16)
for r in range(ROWS):
    lat = math.radians(-76 + 152 * r / (ROWS - 1))
    cols = max(int(round(26 * math.cos(lat))), 3)
    off = rng.uniform(-0.5, 0.5)
    for c in range(cols):
        lon = math.radians(-78 + 156 * (c + 0.5 + 0.3 * off) / cols)
        hw, hh = math.radians(156 / cols) * 0.3, math.radians(152 / (ROWS - 1)) * 0.36  # half a window, in angle
        def at(u, v, depth=False):  # a point of the window on the ball, the ball tipped toward the eye
            la, lo = lat + v * hh, lon + u * hw
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            y, z = y * math.cos(TIP) - z * math.sin(TIP), y * math.sin(TIP) + z * math.cos(TIP)
            return z if depth else (cx + R * x, cy - R * y)
        if at(0, 0, True) < 0.2:  # round the back, or edge-on at the rim
            continue
        warm = rng.uniform(0.75, 1.0)
        col = (255, int(190 + 50 * warm), int(90 + 110 * warm * rng.uniform(0.5, 1.0)), 255)
        quad = [at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)]
        d.polygon(quad, fill=col)
        d.line(quad + quad[:1], fill=(120, 62, 30, 255), width=K + 1)  # its frame
        # someone looking out: a head and shoulders, dark against the light
        lean = rng.uniform(-0.35, 0.35)
        d.polygon([at(lean - 0.8, -1), at(lean + 0.8, -1), at(lean + 0.72, -0.62), at(lean + 0.3, -0.4), at(lean - 0.3, -0.4), at(lean - 0.72, -0.62)], fill=(52, 34, 60, 255))
        hx, hy = at(lean, -0.12)
        hr = math.dist(at(0, 0.34), at(0, 0))
        hwid = math.dist(at(0.36, 0), at(0, 0))
        d.ellipse([hx - hwid, hy - hr, hx + hwid, hy + hr], fill=(52, 34, 60, 255))
        big = [at(-1.25, -1.25), at(1.25, -1.25), at(1.25, 1.25), at(-1.25, 1.25)]
        do.polygon(big, fill=int(4 + 246 * rng.uniform(0, 1) ** 0.8))
        n += 1
pic = pic.resize((W // K, H // K), Image.LANCZOS)
order = order.resize((W // K, H // K), Image.NEAREST)
pic.save(C + "popup_orb_windows.png")
order.save(C + "popup_orb_windows_order.png")
big = orb.resize(pic.size, Image.LANCZOS)
sheet = Image.new("RGB", (pic.size[0] * 3 + 80, pic.size[1] + 40), (40, 30, 90))
for i, t in enumerate((0.25, 0.6, 1.0)):
    lit = np.asarray(pic).copy()
    lit[..., 3] = lit[..., 3] * (np.asarray(order) <= 255 * t)
    both = Image.alpha_composite(big, Image.fromarray(lit))
    sheet.paste(both, (20 + i * (pic.size[0] + 20), 20), both)
sheet.save("review/m4/orb_windows.jpg", quality=90)
print(n, "windows;", pic.size)
