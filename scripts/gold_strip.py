"""The vault's poured gold as paint (shots 28, 71; human interventions 37: "the gold coming out of the vault looks CG").

The pour's surface carried a strip of crisp coins laid out by code (scripts/coins.py): even, hard-edged, outlined and
darker than the heaps beside it, which the painting stipples in soft glowing dabs. This strip is stippled the same
way: a warm ground, and over it soft round dabs, each in a colour taken from the picked vault repaint's own heap
(a patch of its left heap's lit face), small dark ones first and larger light ones last, as the painter laid them.
The dabs are round because the strip lies on the pour from above (blender/set_vault.py: 1.1 m across and 2.2 m along
to a repeat) and the low camera flattens them into the ovals the painting has. It repeats without a seam: every dab
that crosses an edge is drawn again at the opposite one. Seed: config/seeds.json m4_coins + 5.
Usage: .venv/bin/python -I scripts/gold_strip.py  ->  assets/gen/code/gold_strip.png (1024x2048), review/m4/gold_strip.jpg
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage

rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_coins"] + 5)
src = Image.open("assets/gen/stills/repaint_vault/repaint_vault_s1108.png").convert("RGB")
PATCH = (410, 552, 536, 640)  # the left heap's lit face, where it is stippled
W, H = 1024, 2048
pal = np.asarray(src.crop(PATCH)).astype(np.float32).reshape(-1, 3)
lum = pal @ np.array([0.3, 0.6, 0.1])
order = np.argsort(lum)
dark, mid, light = pal[order[: len(pal) // 5]], pal[order[len(pal) // 5: 4 * len(pal) // 5]], pal[order[-len(pal) // 12:]]
a = np.empty((H, W, 3), np.float32)
a[:] = np.median(pal, 0) * 0.96
yy, xx = np.mgrid[:H, :W].astype(np.float32)


def dabs(count, r0, r1, colours, strength):
    for _ in range(count):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(r0, r1)
        col = colours[rng.integers(len(colours))]
        ex = rng.uniform(0.8, 1.25)
        for ox in (-W, 0, W):
            for oy in (-H, 0, H):
                x0, x1, y0, y1 = int(cx + ox - 2 * r), int(cx + ox + 2 * r) + 1, int(cy + oy - 2 * r), int(cy + oy + 2 * r) + 1
                x0, x1, y0, y1 = max(x0, 0), min(x1, W), max(y0, 0), min(y1, H)
                if x0 >= x1 or y0 >= y1:
                    continue
                d = np.hypot((xx[y0:y1, x0:x1] - cx - ox) / ex, (yy[y0:y1, x0:x1] - cy - oy) * ex) / r
                m = strength * np.clip(1.25 - d, 0, 1) ** 0.6 * (d < 1.25)  # a loaded brush: full in the middle, a soft edge
                a[y0:y1, x0:x1] += (col - a[y0:y1, x0:x1]) * m[..., None]


dabs(2200, 12, 26, dark, 0.5)
dabs(4200, 9, 20, mid, 0.6)
dabs(950, 10, 19, light, 0.75)
dabs(260, 4, 8, np.clip(light * 1.1, 0, 255), 0.9)  # the glints
grain = ndimage.gaussian_filter(rng.normal(size=(H, W)), 1.2, mode="wrap")
a *= (1 + 0.05 * grain / np.abs(grain).max())[..., None]
im = Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8))
im.save("assets/gen/code/gold_strip.png")
check = Image.new("RGB", (W + 40 + 720, 1100), (30, 26, 60))
check.paste(im.resize((W // 2, H // 2), Image.LANCZOS), (20, 20))
check.paste(src.crop(PATCH).resize((720, round(720 * (PATCH[3] - PATCH[1]) / (PATCH[2] - PATCH[0]))), Image.LANCZOS), (W // 2 + 40, 20))
seen = im.resize((720, round(720 * 2 * 0.3)), Image.LANCZOS)  # about as the low camera sees it lying on the pour
check.paste(seen, (W // 2 + 40, 340))
check.save("review/m4/gold_strip.jpg", quality=90)
print("assets/gen/code/gold_strip.png", im.size)
