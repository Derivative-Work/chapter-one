"""Fit check: a plain render over the painting it must match, side by side with a half-and-half blend and the render's
edges drawn on the painting. Usage: .venv/bin/python -I scripts/overlay.py <render.png> <painting.png> <out.jpg> [width=900]"""
import sys

import numpy as np
from PIL import Image, ImageFilter

r, p, out = sys.argv[1:4]
w = int(sys.argv[4]) if len(sys.argv) > 4 else 900
P = Image.open(p).convert("RGB")
h = round(w * P.size[1] / P.size[0])
P = P.resize((w, h))
R = Image.open(r).convert("RGB").resize((w, h))
e = np.asarray(R.convert("L").filter(ImageFilter.FIND_EDGES)).astype(float)
a = np.asarray(P).astype(float)
a[e > 40] = (0, 255, 255)
sheet = Image.new("RGB", (w * 3, h))
sheet.paste(R, (0, 0))
sheet.paste(Image.blend(P, R, 0.5), (w, 0))
sheet.paste(Image.fromarray(a.astype(np.uint8)), (2 * w, 0))
sheet.save(out, quality=88)
