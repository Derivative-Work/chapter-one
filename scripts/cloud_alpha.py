"""Cut a painted cloud off its plain flat ground with a soft edge -> assets/gen/cutouts/<name>.png (RGBA).
The ground's colour is the median of the picture's border; a pixel's alpha grows with its distance from that colour,
and the ground is taken back out of half-transparent pixels so no grey rim is left. No model.
Usage: .venv/bin/python -I scripts/cloud_alpha.py <in.png> <name> [lo=14] [hi=60]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

src, name = sys.argv[1], sys.argv[2]
lo, hi = (float(sys.argv[3]) if len(sys.argv) > 3 else 14), (float(sys.argv[4]) if len(sys.argv) > 4 else 60)
a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
border = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
bg = np.median(border, 0)
dist = np.linalg.norm(a - bg, axis=-1)
al = np.clip((dist - lo) / (hi - lo), 0, 1)
al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
rgb = np.clip((a - bg * (1 - al[..., None])) / np.maximum(al[..., None], 0.15), 0, 255)
ys, xs = np.where(al > 0.1)
box = (max(0, xs.min() - 16), max(0, ys.min() - 16), min(a.shape[1], xs.max() + 16), min(a.shape[0], ys.max() + 16))
out = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA").crop(box)
dest = Path("assets/gen/cutouts") / f"{name}.png"
out.save(dest)
print(dest, out.size, "ground", bg.round(0), f"{100 * (al > 0.5).mean():.1f}% cloud")
