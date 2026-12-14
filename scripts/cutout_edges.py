"""Check every cut-out's edge (human interventions 64: "a few of them have a white part from the background under
them, and even worse, the cutout is pixelated"): for each picture with a transparency in assets/gen/cutouts, how
light and how grey its rim is beside the paint just inside it (a rim left from the white paper it was cut from), and
how hard its edge is (an edge with no half-clear pixels is a staircase when the card is shown larger than it is).
Usage: .venv/bin/python -I scripts/cutout_edges.py [name part ...] -> a table, worst first; review/m6/cutout_edges.jpg
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path("assets/gen/cutouts")
want = sys.argv[1:]
rows = []
for p in sorted(D.glob("*.png")):
    if want and not any(w in p.name for w in want):
        continue
    im = Image.open(p)
    if im.mode != "RGBA":
        continue
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3] / 255
    if al.min() > 0.02 or al.max() < 0.5:
        continue
    solid = al > 0.5
    dist = ndimage.distance_transform_edt(solid)
    rim = solid & (dist <= 2.5)
    inner = solid & (dist > 6) & (dist <= 14)
    if rim.sum() < 200 or inner.sum() < 200:
        continue
    rgb = a[..., :3]
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    sat = (rgb.max(-1) - rgb.min(-1)) / (rgb.max(-1) + 1)
    # each rim pixel against the paint nearest to it 6 to 14 px inside: lighter by 40 levels and greyer
    idx = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    near_l, near_s = luma[idx[0], idx[1]], sat[idx[0], idx[1]]
    white = rim & (luma > near_l + 40) & (sat < near_s * 0.7 + 0.03) & (luma > 150)
    edge = (al > 0.02) & (al < 0.98)
    band = ndimage.binary_dilation(solid, iterations=2) & ~ndimage.binary_erosion(solid, iterations=2)
    rows.append((white.sum() / rim.sum(), p.name, im.size, float((luma[rim] - near_l[rim]).mean()), edge.sum() / max(1, band.sum()), white))
rows.sort(key=lambda r: -r[0])
print(f"{'cut-out':44s} {'size':>11s}  light rim  rim-inside  half-clear edge")
for share, name, size, dl, soft, _ in rows:
    print(f"{name:44s} {size[0]:5d}x{size[1]:<5d}  {share * 100:6.1f}%   {dl:+7.1f}    {soft * 100:5.1f}%")
