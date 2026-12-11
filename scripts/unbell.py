"""Shot 73: take the two painted bells out of the belfry in the Overture's last key picture, so that the bell cards
that swing (blender/set_exterior.py bell=) do not hang beside painted ones. Each of the two arches that hold them is
refilled, between its pillars, with the lit wall of the empty arch beside them: that arch's own colours row by row,
so the light still falls off down the wall. The pillars and mouldings (pale stone) are left as they are.
Also writes the stone round those two arches as a mask (repaint_ext_c_archwall.png), for the wall built before the bells.
Usage: .venv/bin/python -I scripts/unbell.py  -> assets/gen/cutouts/repaint_ext_c_nobell.png, repaint_ext_c_archwall.png, review/m4/unbell.jpg
"""
import cv2
import numpy as np
from scipy import ndimage

SRC, OUT = "assets/gen/cutouts/repaint_ext_c_matched.png", "assets/gen/cutouts/repaint_ext_c_nobell.png"
ARCHES = [(701, 517, 749, 623, 546), (768, 513, 823, 623, 546)]  # the two arches' insides, in the picture's pixels: left, apex, right, foot, and where the arch springs
EMPTY = (661, 526, 676, 623)  # the lit wall inside the arch to their left
a = cv2.imread(SRC)
f = a.astype(np.float32)
ex0, ey0, ex1, ey1 = EMPTY
rows = np.median(f[ey0:ey1, ex0:ex1], axis=1)  # one colour a row
rows = ndimage.uniform_filter1d(rows, 5, axis=0)
mask = np.zeros(a.shape[:2], np.float32)
fill = f.copy()
for x0, y0, x1, y1, spring in ARCHES:
    c = f[y0:y1, x0:x1]
    stone = ndimage.binary_opening((c[..., 0] > 122) & (c[..., 1] > 170), iterations=1)  # pale: pillars and mouldings
    lab, n = ndimage.label(stone)
    stone = np.isin(lab, np.flatnonzero(ndimage.sum(stone, lab, range(1, n + 1)) >= 60) + 1)  # not the bells' own highlights
    stone = ndimage.binary_dilation(stone, iterations=1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    under = (yy >= spring) | (((xx - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2 + ((yy - spring) / (spring - y0)) ** 2 <= 1)  # a round-headed opening
    mask[y0:y1, x0:x1] = under & ~stone
    fill[y0:y1, x0:x1] = rows[np.clip(np.arange(y0, y1), ey0 + 4, ey1 - 1) - ey0][:, None, :]
soft = cv2.GaussianBlur(mask, (0, 0), 1.2)[..., None]
out = (f * (1 - soft) + fill * soft).clip(0, 255).astype(np.uint8)
cv2.imwrite(OUT, out)
bx0, by0, bx1, by1 = 656, 486, 866, 664
sheet = np.concatenate([a[by0:by1, bx0:bx1], cv2.cvtColor((mask[by0:by1, bx0:bx1] * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR), out[by0:by1, bx0:bx1]], 1)
# The arcade in front of the bells (human interventions 37: "the bells are clipping through the tower": the cards
# swung across the painted pillars, which lie on the core behind them): white where the picture has stone round the
# two arches, as far to either side as a swinging bell reaches, black in the two openings and everywhere else.
# blender/set_exterior.py builds a wall with these two openings between the bells and the camera and paints it.
x_lo, x_hi = min(a_[0] for a_ in ARCHES) - 48, max(a_[2] for a_ in ARCHES) + 48
y_lo, y_hi = min(a_[1] for a_ in ARCHES) - 10, max(a_[3] for a_ in ARCHES) + 8
wall = np.zeros(a.shape[:2], np.uint8)
wall[y_lo:y_hi, x_lo:x_hi] = 255
wall[mask > 0] = 0
cv2.imwrite("assets/gen/cutouts/repaint_ext_c_archwall.png", wall)
cv2.imwrite("review/m4/unbell.jpg", cv2.resize(sheet, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(OUT, "refilled", int(mask.sum()), "px")
