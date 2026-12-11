"""Give a repainted key frame the broad colour of the render it was repainted from, keeping the repaint's detail, so a
dissolve between the two phases of a move shows no shift of colour: out = repaint + blur(source - repaint), nowhere the source is blank.
With a fifth and sixth argument the same shift is also given to a second picture of the same key frame (its clean plate).
Usage: .venv/bin/python -I scripts/match_plate.py <repaint.png> <source render.png> <out.png> [radius=40 [<clean.png> <clean out.png>]]"""
import sys

import numpy as np
from PIL import Image, ImageFilter

rep, src, out = sys.argv[1:4]
radius = float(sys.argv[4]) if len(sys.argv) > 4 else 40
R = Image.open(rep).convert("RGB")
S = Image.open(src).convert("RGB").resize(R.size, Image.LANCZOS)
blur = lambda a: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
r, s = np.asarray(R).astype(np.float32), np.asarray(S).astype(np.float32)
known = (s.min(-1) < 250).astype(np.float32)  # blank white in the source is where the earlier key frame had no paint: no shift there
w = blur(known * 255) / 255
shift = (blur(s * known[..., None]) - blur(r * known[..., None])) / np.maximum(w, 0.05)[..., None] * np.clip(w * 2 - 0.6, 0, 1)[..., None]
Image.fromarray(np.clip(r + shift, 0, 255).astype(np.uint8)).save(out)
if len(sys.argv) > 6:
    c = np.asarray(Image.open(sys.argv[5]).convert("RGB").resize(R.size, Image.LANCZOS)).astype(np.float32)
    Image.fromarray(np.clip(c + shift, 0, 255).astype(np.uint8)).save(sys.argv[6])
print(out, "mean shift", np.round(shift.mean((0, 1)), 1))
