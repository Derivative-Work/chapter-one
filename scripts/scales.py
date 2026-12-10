"""Shot 37's coil ("a coil of scales moves beneath the gold"; the dragon is coils under gold, never a head): a strip
of scales made by code, laid in offset rows like roof tiles, each a rounded shield, dark blue with a lit rim
toward the lantern and a little of the gold's warmth caught on it. It repeats in both directions, so it can wrap a
tube and run along it. Mottled like mixed paint (seed m4_coins + 1).
Usage: .venv/bin/python -I scripts/scales.py  -> assets/gen/code/scales.png (1024x512), review/m4/scales.jpg
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage

rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_coins"] + 1)
W, H, NX, NY = 1024, 512, 8, 8  # scales along the body (x) and round it (y)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
out = np.zeros((H, W, 3), np.float32)
depth = np.full((H, W), -1.0, np.float32)
sw, sh = W / NX, H / NY
tones = rng.uniform(0.8, 1.2, (NX, NY))
for i in range(NX + 1, -3, -1):  # painted from the far end back, each row's round tips over the roots of the row before
    for j in range(-1, NY + 1):
        cx, cy = (i + 0.5) * sw, (j + 0.5 + 0.5 * (i % 2)) * sh
        u, v = (xx - cx) / (sw * 1.05), (yy - cy) / (sh * 0.56)  # a scale is longer than its row is deep, so rows overlap
        inside = (np.clip(u, 0, None) ** 2 + v ** 2 <= 1) & (u > -0.75) & (np.abs(v) <= 1)  # a shield: square at its root, round at its tip
        tone = float(tones[i % NX, j % NY])
        base = np.array([0.07, 0.16, 0.34]) * tone
        rim = np.clip((np.clip(u, 0, None) ** 2 + v ** 2 - 0.6) / 0.4, 0, 1)  # lighter toward its free edge
        ridge = np.exp(-(v / 0.12) ** 2) * 0.25  # a keel down its middle
        col = base[None, None] * (1 + 1.2 * rim[..., None] + ridge[..., None]) + np.array([0.9, 0.5, 0.1])[None, None] * (rim ** 3)[..., None] * 0.7
        col *= (0.55 + 0.45 * np.clip(u + 0.75, 0, 1))[..., None]  # dark where the scale in front covers its root
        out[inside] = col[inside]
        depth[inside] = i * 100 + j
edge = ndimage.sobel(depth, 0) ** 2 + ndimage.sobel(depth, 1) ** 2 > 0
out[edge] *= 0.5
mott = ndimage.gaussian_filter(rng.normal(size=(H, W)), 9, mode="wrap")
out *= (1 + 0.25 * mott / np.abs(mott).max())[..., None]
out = ndimage.gaussian_filter(out, (1.1, 1.1, 0), mode="wrap")
im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
im.save("assets/gen/code/scales.png")
sheet = Image.new("RGB", (W * 2, H * 2))
for a in (0, 1):
    for b in (0, 1):
        sheet.paste(im, (a * W, b * H))
sheet.resize((W, H), Image.LANCZOS).save("review/m4/scales.jpg", quality=90)
print("scales", im.size)
