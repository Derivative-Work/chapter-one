"""Coins for the vault's moving gold (shots 28, 37, 71), cut from the picked vault painting's own: the loose coins it
paints lying on the path are found by colour (warm against the blue-grey flags), each one's upper face is taken,
and its oval is stood up into a circle (a coin lying flat seen from the key camera is squashed top to bottom).
The ones closest to a clean oval are kept. From them a strip of spilled coins is laid out by code for the pour's
surface: coins scattered over a dark gold ground, the strip repeating end to end so it can run (seed m4_coins).
Usage: .venv/bin/python -I scripts/coins.py
  -> assets/gen/cutouts/coin_<n>.png (RGBA, 160 px), assets/gen/code/coin_strip.png (1024x2048), review/m4/coins.jpg
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage

SEED = json.load(open("config/seeds.json"))["m4_coins"]
rng = np.random.default_rng(SEED)
src = Image.open("assets/gen/stills/repaint_vault/repaint_vault_s1108.png").convert("RGB")
a = np.asarray(src).astype(np.float32)
warm = (a[..., 0] - a[..., 2] > 70) & (a[..., 0] > 150)
warm[:int(a.shape[0] * 0.78)] = False  # the path's near end, where the coins lie apart
lab, n = ndimage.label(ndimage.binary_opening(warm, iterations=1))
found = []
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    m = lab[sl] == i
    if not (26 <= w <= 80 and 10 <= h <= 40) or sl[0].start < 2 or sl[0].stop > a.shape[0] - 2 or sl[1].start < 2 or sl[1].stop > a.shape[1] - 2:
        continue
    yy, xx = np.mgrid[:h, :w]
    oval = ((xx - (w - 1) / 2) / (w / 2)) ** 2 + ((yy - (h - 1) / 2) / (h / 2)) ** 2 <= 1
    fit = (m & oval).sum() / max((m | oval).sum(), 1)  # how nearly the piece is one clean oval
    found.append((fit, sl, m))
found.sort(key=lambda t: -t[0])
coins = []
for k, (fit, sl, m) in enumerate(found[:8]):
    if fit < 0.86:
        break
    # the coin's upper face: its oval less the edge it shows below (a fifth of its height), a pixel in from the flags
    face = h_ = sl[0].stop - sl[0].start
    box = (sl[1].start + 1, sl[0].start + 1, sl[1].stop - 1, sl[0].start + max(int(round(h_ * 0.8)), 6))
    c = src.crop(box).resize((160, 160), Image.BICUBIC).convert("RGBA")
    ca = np.asarray(c).astype(np.float32)
    yy, xx = np.mgrid[:160, :160]
    d = np.hypot(xx - 79.5, yy - 79.5)
    ca[..., :3] *= (1 - 0.3 * np.clip((d - 64) / 6, 0, 1))[..., None]  # its rim, a little darker, as the painting's coins have
    ca[..., 3] = 255 * np.clip((77 - d) / 1.5, 0, 1)  # round: the oval stood up
    c = Image.fromarray(ca.astype(np.uint8))
    c.save(f"assets/gen/cutouts/coin_{k}.png")
    coins.append(c)
    print(f"coin_{k}: fit {fit:.2f}, face {box[2] - box[0]}x{box[3] - box[1]} px at {box[:2]}")
# the strip: coins lying on one another over a dark gold ground, wrapped top to bottom
W, H = 1024, 2048
strip = Image.new("RGBA", (W, H), (176, 98, 22, 255))
for j in range(900):
    c = coins[rng.integers(len(coins))].rotate(float(rng.uniform(0, 360)), Image.BICUBIC)
    s = int(rng.uniform(84, 120))
    c = c.resize((s, int(s * rng.uniform(0.55, 1.0))), Image.LANCZOS)  # lying at every tilt
    shade = float(rng.uniform(0.95, 1.3))
    c = Image.merge("RGBA", (*[ch.point(lambda v, f=shade: min(int(v * f), 255)) for ch in c.split()[:3]], c.split()[3]))
    x, y = int(rng.uniform(-60, W - 40)), int(rng.uniform(0, H))
    for dy in (-H, 0, H):
        strip.alpha_composite(c, (max(x, 0), y + dy)) if 0 <= y + dy < H - c.size[1] and x >= 0 else None
        if x < 0 or not (0 <= y + dy < H - c.size[1]):
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            tmp.paste(c, (x, y + dy))
            strip.alpha_composite(tmp)
strip.convert("RGB").save("assets/gen/code/coin_strip.png")
sheet = Image.new("RGB", (len(coins) * 170 + 10 + 512, 1034), (40, 30, 90))
for k, c in enumerate(coins):
    sheet.paste(c, (10 + k * 170, 10), c)
sheet.paste(strip.convert("RGB").resize((512, 1024), Image.LANCZOS), (len(coins) * 170 + 5, 5))
sheet.save("review/m4/coins.jpg", quality=90)
print(len(coins), "coins;", n, "warm pieces looked at")
