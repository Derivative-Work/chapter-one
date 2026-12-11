"""A close key painting set into its wide one (decisions 41; human interventions 38).

A key repainted at a close shot's size (scripts/crop_key.py: the middle of the wide painting, as a longer lens sees
it from where the key camera stood) covers only what that lens sees: a shot that moves looks past its edge, and the
projection smears there. So the wide painting is enlarged to the close one's scale and the close one laid over its
middle, its edge feathered: one picture for the wide key camera, fine where the shots look, the wide painting's own
(soft, but whole) in the margin a move uncovers.

Usage: .venv/bin/python -I scripts/key_inset.py <wide.png> <close.png> <key lens> <close lens> <out.png> [feather px]
"""
import sys

import numpy as np
from PIL import Image

wide, close = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
k_lens, c_lens, out = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
feather = int(sys.argv[6]) if len(sys.argv) > 6 else 64
cw, ch = close.size
W, H = round(cw * c_lens / k_lens / 2) * 2, round(ch * c_lens / k_lens / 2) * 2  # even: the split works at half size
big = wide.resize((W, H), Image.LANCZOS)
x0, y0 = (W - cw) // 2, (H - ch) // 2
ys, xs = np.mgrid[0:ch, 0:cw]
edge = np.minimum(np.minimum(xs, cw - 1 - xs), np.minimum(ys, ch - 1 - ys)).astype(np.float32)
t = np.clip(edge / feather, 0, 1)
alpha = t * t * (3 - 2 * t)
a = np.asarray(big, np.float32).copy()
a[y0:y0 + ch, x0:x0 + cw] = a[y0:y0 + ch, x0:x0 + cw] * (1 - alpha[..., None]) + np.asarray(close, np.float32) * alpha[..., None]
Image.fromarray(a.round().astype(np.uint8)).save(out)
print(f"{out}: {W}x{H}; the close painting {cw}x{ch} at {x0},{y0}, feathered over {feather} px")
