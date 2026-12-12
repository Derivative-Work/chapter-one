"""Shot 37's coil, its hide painted (human interventions 52: "the dragon needs repainting so it doesn't look CG
either"; the dragon is coils under gold, never a head). The image model paints a flat-on stretch of scales in the
vault painting's hand (config/stills.json surf_coil_scales); code makes it a tile that repeats along the body: the
stretch is cut where it best matches itself one tile further on (the least difference between two strips a scale
wide), and the join is crossed over that strip. Round the body the tile does not repeat: its top is the ridge of the
back, its foot the belly, the same on either flank (blender/set_vault.py). The light is evened first along the body
(each column brought to the mean brightness), so that the repeat does not show as a band of light going round.
Usage: .venv/bin/python -I scripts/coil_paint.py <take.png> [crop=x0,y0,x1,y1 in fractions]
  -> assets/gen/code/scales_paint.png, review/m4/scales_paint.jpg (the take, the tile, the tile three times over
     with its joins marked at the foot)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

src = Path(sys.argv[1])
kv = dict(a.split("=", 1) for a in sys.argv[2:])
im = Image.open(src).convert("RGB")
x0, y0, x1, y1 = (float(v) for v in kv.get("crop", "0.02,0.04,0.98,0.96").split(","))
im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
a = np.asarray(im, np.float32) / 255
h, w = a.shape[:2]
# the light evened along the body
lum = a.mean(2)
col = ndimage.gaussian_filter1d(lum.mean(0), w / 12, mode="reflect")
a = np.clip(a * (col.mean() / col)[None, :, None], 0, 1)
B = int(kv.get("blend", round(w / 22)))  # about one scale
g = ndimage.gaussian_filter(a.mean(2), 1.5)
best = None
for L in range(int(w * 0.55), w - B - 1):
    d = float(((g[:, :B] - g[:, L:L + B]) ** 2).mean())
    if best is None or d < best[0]:
        best = (d, L)
d, L = best
t = np.linspace(0, 1, B)
t = (t * t * (3 - 2 * t))[None, :, None]
tile = a[:, :L].copy()
tile[:, :B] = a[:, :B] * t + a[:, L:L + B] * (1 - t)  # the tile's first strip starts as what follows its last
out = Path("assets/gen/code/scales_paint.png")
Image.fromarray((tile * 255).round().astype(np.uint8)).save(out)
print(f"{src.name}: {w}x{h} after the crop; the tile is {L} px long (difference {d:.5f}), crossed over {B} px -> {out}")
sheet = Image.new("RGB", (1800, 60 + 3 * 330), (24, 22, 20))
sheet.paste(Image.open(src).convert("RGB").resize((int(300 * Image.open(src).width / Image.open(src).height), 300)), (10, 10))
ti = Image.fromarray((tile * 255).round().astype(np.uint8))
th = 300
tw = int(th * L / h)
ti = ti.resize((tw, th), Image.LANCZOS)
sheet.paste(ti, (10, 340))
for k in range(1800 // tw + 1):
    sheet.paste(ti, (10 + k * tw, 670))
    for yy in range(970, 980):
        for xx in range(-1, 2):
            if 0 <= 10 + k * tw + xx < 1800:
                sheet.putpixel((10 + k * tw + xx, yy), (255, 60, 60))
sheet.save("review/m4/scales_paint.jpg", quality=90)
