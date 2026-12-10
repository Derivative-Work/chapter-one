"""The crystal apart from its plinth (shots 27 and 70: the Founder lifts it off and holds it high): the picked pop-up
cut-out `popup_crystal_tight` cut in two, so the orb can be a card of its own.
The orb is a circle, found from its widest row; it stands in front of the plinth's top edge, so the plinth gets the
part of its top that the orb's foot hid, each row filled from the stone on either side. The plinth keeps the columns
of its own base, which leaves out the painted cast shadow beside it.
Usage: .venv/bin/python -I scripts/orb.py   -> assets/gen/cutouts/popup_orb.png, popup_plinth.png, review/m4/orb_split.jpg
"""
import numpy as np
from PIL import Image

src = Image.open("assets/gen/cutouts/popup_crystal_tight.png").convert("RGBA")
a = np.asarray(src).copy()
solid = a[..., 3] > 128
wide = solid.sum(1)
rows = np.where(wide > 0)[0]
cy = rows[0] + int(np.argmax(wide[rows[0]:rows[0] + (rows[-1] - rows[0]) // 2]))  # the orb's widest row
xs = np.where(solid[cy])[0]
cx, r = (xs[0] + xs[-1]) / 2, (xs[-1] - xs[0] + 1) / 2
Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
d = np.hypot(X - cx, Y - cy)
orb = a.copy()
orb[..., 3] = np.where(d <= r, a[..., 3], 0)
Image.fromarray(orb).crop((int(cx - r) - 8, int(cy - r) - 8, int(cx + r) + 9, int(cy + r) + 9)).save("assets/gen/cutouts/popup_orb.png")
pl = a.copy()
blk = np.where(solid[int(cy + r) + 40])[0]  # the plinth's block, a little below the orb
top = next(y for y in range(int(cy), a.shape[0]) if all(solid[y, x] and d[y, x] > r + 12 for x in (blk[0] + 4, blk[-1] - 4)))  # its top edge: the first row with stone at both of the block's sides, clear of the orb
for y in range(top, int(cy + r) + 16):  # under the orb's foot and its soft rim: the stone it hid, each row from the stone on either side
    gap = np.where(d[y] <= r + 12)[0]
    if not len(gap):
        break
    lf, rt = pl[y, gap[0] - 8:gap[0] - 2, :3].mean(0), pl[y, gap[-1] + 3:gap[-1] + 9, :3].mean(0)
    t = np.linspace(0, 1, len(gap))[:, None]
    pl[y, gap, :3], pl[y, gap, 3] = lf * (1 - t) + rt * t, 255
pl[:top, :, 3] = 0
foot = np.where(solid[:, int(cx)])[0][-1]
step = np.where(solid[foot - 14])[0]
lo = step[0]
hi = int(2 * cx - lo)  # the base is as wide to the right of the middle as to the left: the shadow beyond is left out
pl[:, hi + 1:, 3] = 0
Image.fromarray(pl).crop((lo - 8, top, hi + 9, foot + 9)).save("assets/gen/cutouts/popup_plinth.png")
sheet = Image.new("RGB", (src.size[0] * 2 + 60, src.size[1] + 40), (40, 30, 90))
o, p = Image.open("assets/gen/cutouts/popup_orb.png"), Image.open("assets/gen/cutouts/popup_plinth.png")
sheet.paste(src, (20, 20), src)
sheet.paste(o, (src.size[0] + 40, 20), o)
sheet.paste(p, (src.size[0] + 40, 60 + o.size[1]), p)
sheet.save("review/m4/orb_split.jpg", quality=90)
print("orb centre", cx, cy, "radius", r, "plinth top row", top, "orb", o.size, "plinth", p.size)
