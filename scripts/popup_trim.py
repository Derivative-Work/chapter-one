"""Take the painted cast shadow off two pop-up cut-outs (scripts/cutouts.py soft=1 leaves a shadow that touches the
object): the gold hall's lies under its base, the mirror's beside its right foot. Each is cut along the object's own
straight edge: the hall below the row where it is widest for the last time (its base), the mirror right of its
frame's right edge at mid-height. Overwrites nothing: writes <name>_bare.png.
Usage: .venv/bin/python -I scripts/popup_trim.py   -> assets/gen/cutouts/popup_gold_hall_bare.png, popup_mirror_bare.png
"""
import numpy as np
from PIL import Image

C = "assets/gen/cutouts/"
a = np.asarray(Image.open(C + "popup_gold_hall.png").convert("RGBA")).copy()
wide = (a[..., 3] > 128).sum(1)
base = np.where(wide >= 0.97 * wide.max())[0][-1]  # the hall's base: the last of its widest rows
a[base + 3:, :, 3] = 0
Image.fromarray(a[:base + 12]).save(C + "popup_gold_hall_bare.png")
print("gold hall: base at row", base, "of", a.shape[0])
a = np.asarray(Image.open(C + "popup_mirror.png").convert("RGBA")).copy()
solid = a[..., 3] > 128
mid = np.where(solid[a.shape[0] // 2])[0]
right = mid[-1]
a[:, right + 3:, 3] = 0
foot = np.where(solid[:, (mid[0] + right) // 2])[0][-1]
a[foot + 3:, :, 3] = 0
Image.fromarray(a[:foot + 12, :right + 12]).save(C + "popup_mirror_bare.png")
print("mirror: right edge at column", right, "foot at row", foot)
