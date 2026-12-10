"""The order in which a standing cut-out is built up, as a grey picture for a reveal (decisions 36): each part shows
when the building reaches it along the object itself from its foot, so what hangs (a crane's load on its rope) comes
after what it hangs from. A plain foot-to-head ramp showed the load in the air before the jib it hangs on.
Usage: .venv/bin/python -I scripts/grow_order.py <cutout.png> <name> [foot=0.03]
  -> assets/gen/code/<name>.png (grey, the cut-out's size: black is laid first), review/m4/<name>.jpg
"""
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

src, name = Path(sys.argv[1]), sys.argv[2]
kv = dict(a.split("=", 1) for a in sys.argv[3:])
im = Image.open(src).convert("RGBA")
al = np.asarray(im)[..., 3]
S = max(1, round(al.shape[0] / 420))  # worked out small: a rope stays joined when the largest of each block is kept
h, w = al.shape[0] // S, al.shape[1] // S
solid = al[:h * S, :w * S].reshape(h, S, w, S).max((1, 3)) > 40
solid = ndimage.binary_dilation(solid, iterations=1)
dist = np.full((h, w), np.inf)
rows = np.nonzero(solid.any(1))[0]
foot = rows.max() - max(1, round(float(kv.get("foot", 0.03)) * (rows.max() - rows.min())))
q = deque()
for y, x in zip(*np.nonzero(solid & (np.arange(h)[:, None] >= foot))):
    dist[y, x] = 0
    q.append((y, x))
while q:  # the way along the object from its foot, by steps to the eight neighbours
    y, x = q.popleft()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and solid[yy, xx] and dist[yy, xx] > dist[y, x] + 1:
                dist[yy, xx] = dist[y, x] + (1.414 if dy and dx else 1)
                q.append((yy, xx))
reached = np.isfinite(dist)
far = dist[reached].max()
_, (iy, ix) = ndimage.distance_transform_edt(~reached, return_indices=True)  # the rest takes its nearest neighbour's turn
order = np.clip(dist[iy, ix] / far * 0.97, 0, 1)
order = ndimage.gaussian_filter(order, 1.0)
out = Image.fromarray((order * 255).round().astype(np.uint8)).resize(im.size, Image.BILINEAR)
dest = Path("assets/gen/code") / f"{name}.png"
out.save(dest)
# check sheet: the order, and the cut-out as it stands at a quarter, a half and three quarters of the way
o = np.asarray(out).astype(float) / 255
tiles = [out.convert("RGB")]
for t in (0.25, 0.5, 0.75, 1.0):
    a = np.asarray(im).copy()
    a[..., 3] = np.where(o < t, a[..., 3], 0)
    bg = Image.new("RGBA", im.size, (60, 50, 120, 255))
    bg.alpha_composite(Image.fromarray(a))
    tiles.append(bg.convert("RGB"))
sw = 420
tiles = [t.resize((sw, round(sw * t.size[1] / t.size[0]))) for t in tiles]
sheet = Image.new("RGB", (sw * len(tiles), tiles[0].size[1]))
for k, t in enumerate(tiles):
    sheet.paste(t, (sw * k, 0))
sheet.save(f"review/m4/{name}.jpg", quality=88)
print(dest, out.size, f"reached {100 * reached.sum() / max(solid.sum(), 1):.0f} % of the object from its foot; the longest way {far * S:.0f} px")
