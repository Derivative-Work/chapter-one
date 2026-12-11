"""The open box of shot 52 as the faces of a built box (human interventions 37: "watch for orbs clipping the box, and
also the box's geometry"): the box was the picked painting as one flat card, drawn from above its front while the
belt beside it is seen from the side, and the crystals went "in" by passing behind a second card.

From the picked open box (assets/gen/cutouts/prop_box_open.png) and its front wall (prop_box_open_front.png):
  box52_front.png   the front wall with its blank tag, squared up (the wall's own rows and columns of paint)
  box52_card.png    plain painted cardboard, from the front wall beside the tag: the side and back walls, the flaps
  box52_inside.png  the painting's own dark inside: the inner walls and the bottom
  box52_flap_back.png, _flap_left.png, _flap_right.png, _inwall.png   each flap's inner face and the far inner wall, squared up
  box52_side.png    the cardboard darker: the outer walls turned from the light
blender/set_towertop.py (box3d=1) builds the box from them.
Usage: .venv/bin/python -I scripts/box_parts.py  ->  assets/gen/cutouts/box52_*.png, review/m4/box52_parts.jpg
"""
import numpy as np
from PIL import Image

C = "assets/gen/cutouts/"
whole = Image.open(C + "prop_box_open.png").convert("RGBA")
front = Image.open(C + "prop_box_open_front.png").convert("RGBA")
a = np.asarray(front)[..., 3] > 200
rows = np.where(a.mean(1) > 0.5)[0]  # the wall's own rows: wider than the tag's string above it
cols = np.where(a[rows[0]:rows[-1]].mean(0) > 0.8)[0]
box = (int(cols[0]) + 3, int(rows[0]) + 3, int(cols[-1]) - 2, int(rows[-1]) - 2)
f = front.crop(box).convert("RGB")
f.save(C + "box52_front.png")
fw, fh = f.size
rgb = np.asarray(f).astype(int)
pale = (rgb.min(-1) > 170)  # the tag
tx = np.where(pale.any(0))[0]
card = f.crop((6, 6, max(int(tx[0]) - 8, 40), fh - 6))  # beside the tag
card = Image.fromarray(np.concatenate([np.asarray(card), np.asarray(card)[:, ::-1]], 1))  # and its mirror, so it repeats
card.save(C + "box52_card.png")
w = np.asarray(whole)
dark = (w[..., :3].astype(int).sum(-1) < 230) & (w[..., 3] > 200)
ys, xs = np.where(dark)
y0, y1, x0, x1 = np.percentile(ys, 12), np.percentile(ys, 88), np.percentile(xs, 32), np.percentile(xs, 90)  # clear of the left flap
inside = whole.crop((int(x0), int(y0), int(x1), int(y1))).convert("RGB")
inside.save(C + "box52_inside.png")
# Each flap's inner face and the inside's far wall, squared up from the painting (a face its own flat-on picture:
# decisions 23). The corners are read off the picked painting, in its pixels: upper left, lower left, lower right,
# upper right of the picture each becomes, as blender/set_towertop.py lays it on its wall (the hinge at the foot).
QUADS = {"flap_back": ((678, 34), (680, 160), (280, 160), (282, 34)),     # seen from inside: mirrored, as the wall's back face is
         "flap_left": ((152, 52), (266, 166), (182, 428), (38, 298)),     # from its far end to its near end
         "flap_right": ((882, 298), (740, 426), (692, 168), (808, 50)),   # from its near end to its far end
         "inwall": ((655, 176), (690, 410), (228, 410), (300, 176))}      # the dark inside, mirrored likewise
extra = []
for name, q in QUADS.items():
    w_ = int(max(abs(q[3][0] - q[0][0]), abs(q[2][0] - q[1][0]), abs(q[3][1] - q[0][1]), abs(q[2][1] - q[1][1])))
    h_ = int(max(np.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]), np.hypot(q[2][0] - q[3][0], q[2][1] - q[3][1])))
    im = whole.convert("RGB").transform((w_, h_), Image.QUAD, [c for pt in q for c in pt], Image.BICUBIC)
    im.save(C + f"box52_{name}.png")
    extra.append(im)
side = Image.fromarray((np.asarray(card).astype(np.float32) * 0.74).astype(np.uint8))  # the walls turned from the light
side.save(C + "box52_side.png")
extra.append(side)
sheet = Image.new("RGB", (fw + card.size[0] + inside.size[0] + sum(e.size[0] + 20 for e in extra) + 80, max([fh, inside.size[1]] + [e.size[1] for e in extra]) + 40), (60, 60, 80))
x = 20
for im in [f, card, inside] + extra:
    sheet.paste(im, (x, 20))
    x += im.size[0] + 20
sheet.save("review/m4/box52_parts.jpg", quality=90)
print("front", f.size, "card", card.size, "inside", inside.size, "wall", box, {n: e.size for n, e in zip(list(QUADS) + ["side"], extra)})
