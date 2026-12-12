"""A generated ink drawing made ready to be drawn on by code (human interventions 43: the margins' drawings "are all
turning out very plain -- see about generating images and using them as a guide for the drawings").

The drawing is the picked take's own lines; what code adds is the hand: the order in which a pen would lay them. The
lines are thinned to their middles, the middles cut into strokes at every crossing and end, and the strokes taken one
after another, each time the one that starts nearest to where the pen stopped; every bit of ink then shows when the
pen passes the nearest point of its stroke. Remotion shows the ink up to a moving point in that order
(remotion/src/components/Marginalia.tsx).
Usage: .venv/bin/python -I scripts/margin_trace.py <take.png> <name> [start=top|foot|left] [box=x0,y0,x1,y1] [blank=x0,y0,x1,y1;…] [lo=0.16] [hi=0.62]
  -> remotion/public/gen/margins/<name>.png (the ink, on nothing), <name>_order.png (grey: black is drawn first),
     review/m5/<name>.jpg (the take, the order, and the drawing a quarter, a half, three quarters and all done)
  box: the part of the take to keep, in fractions of its size; blank: parts wiped to bare paper (fractions too).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

src, name = Path(sys.argv[1]), sys.argv[2]
kv = dict(a.split("=", 1) for a in sys.argv[3:])
INK = tuple(int(json.load(open("config/look.json"))["palette"]["ink"][i:i + 2], 16) for i in (1, 3, 5))
im = Image.open(src).convert("RGB")
if "box" in kv:
    b = [float(v) for v in kv["box"].split(",")]
    im = im.crop((round(b[0] * im.width), round(b[1] * im.height), round(b[2] * im.width), round(b[3] * im.height)))
g = np.asarray(im.convert("L")).astype(np.float32) / 255
paper = float(np.percentile(g, 90))
dark = np.clip((paper - g) / max(paper - float(np.percentile(g, 0.5)), 1e-3), 0, 1)
for r in [r for r in kv.get("blank", "").split(";") if r]:
    x0, y0, x1, y1 = (float(v) for v in r.split(","))
    dark[round(y0 * g.shape[0]):round(y1 * g.shape[0]), round(x0 * g.shape[1]):round(x1 * g.shape[1])] = 0
lo, hi = float(kv.get("lo", 0.16)), float(kv.get("hi", 0.62))
alpha = np.clip((dark - lo) / (hi - lo), 0, 1)
alpha = alpha * alpha * (3 - 2 * alpha)
solid = dark > (lo + hi) / 2
lab, n = ndimage.label(solid, np.ones((3, 3)))
keep = np.zeros(n + 1, bool)
keep[1:] = ndimage.sum(solid, lab, np.arange(1, n + 1)) >= 6  # no specks
solid = keep[lab]
alpha *= ndimage.binary_dilation(solid, iterations=3)


def thin(a):
    """Zhang and Suen's thinning: the lines' middles, one pixel wide."""
    a = np.pad(a, 1).astype(np.uint8)
    while True:
        gone = 0
        for step in (0, 1):
            p2, p3, p4, p5 = a[:-2, 1:-1], a[:-2, 2:], a[1:-1, 2:], a[2:, 2:]
            p6, p7, p8, p9 = a[2:, 1:-1], a[2:, :-2], a[1:-1, :-2], a[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            cnt = sum(x.astype(np.int16) for x in nb)
            tr = sum(((nb[i] == 0) & (nb[(i + 1) % 8] == 1)).astype(np.int16) for i in range(8))
            m = (a[1:-1, 1:-1] == 1) & (cnt >= 2) & (cnt <= 6) & (tr == 1)
            m &= ((p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)) if step == 0 else ((p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0))
            gone += int(m.sum())
            a[1:-1, 1:-1][m] = 0
        if not gone:
            return a[1:-1, 1:-1].astype(bool)


sk = thin(solid)
H, W = sk.shape
ys, xs = np.nonzero(sk)
idx = -np.ones((H, W), np.int32)
idx[ys, xs] = np.arange(len(ys))
nbrs = [[] for _ in range(len(ys))]
for dy, dx in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
    yy, xx = ys + dy, xs + dx
    ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
    j = np.where(ok, idx[np.clip(yy, 0, H - 1), np.clip(xx, 0, W - 1)], -1)
    for i in np.nonzero(j >= 0)[0]:
        nbrs[i].append(int(j[i]))
deg = np.array([len(v) for v in nbrs])
node = deg != 2
used = set()
paths = []


def walk(a, b):
    """From node a through b along pixels of two neighbours to the next node."""
    p = [a, b]
    used.add((a, b)); used.add((b, a))
    while not node[p[-1]]:
        nx = [c for c in nbrs[p[-1]] if c != p[-2]]
        if not nx or (p[-1], nx[0]) in used:
            break
        used.add((p[-1], nx[0])); used.add((nx[0], p[-1]))
        p.append(nx[0])
    return p


for a in np.nonzero(node)[0]:
    for b in nbrs[a]:
        if (int(a), b) not in used:
            paths.append(walk(int(a), b))
seen = np.zeros(len(ys), bool)
for p in paths:
    seen[p] = True
for a in np.nonzero(~seen & ~node)[0]:  # closed rings, with no crossing or end
    if not seen[a]:
        p = walk(int(a), nbrs[a][0])
        seen[p] = True
        paths.append(p)
P = np.stack([xs, ys], 1).astype(np.float32)
ends = np.array([[p[0], p[-1]] for p in paths])
start = kv.get("start", "top")
pen = {"top": P[np.argmin(P[:, 1])], "foot": P[np.argmax(P[:, 1])], "left": P[np.argmin(P[:, 0])]}[start].copy()
alive = np.ones(len(paths), bool)
when = np.zeros(len(ys), np.float32)
t = 0.0
E = P[ends]  # paths x 2 ends x 2
for _ in range(len(paths)):
    d = ((E - pen) ** 2).sum(-1)
    d[~alive] = np.inf
    k, e = np.unravel_index(np.argmin(d), d.shape)
    p = paths[k] if e == 0 else paths[k][::-1]
    t += min(float(np.sqrt(d[k, e])), 40.0) * 0.5  # the pen in the air: quicker than on the paper, and never long
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P[p], axis=0).T))]
    when[p] = np.maximum(when[p], 0) + 0  # a crossing keeps the first pass
    first = when[p] == 0
    when[np.array(p)[first]] = t + seg[first] + 1e-3
    t += float(seg[-1])
    pen = P[p[-1]].copy()
    alive[k] = False
order = np.zeros((H, W), np.float32)
order[ys, xs] = when / t
_, (iy, ix) = ndimage.distance_transform_edt(~sk, return_indices=True)
order = np.clip(order[iy, ix] * 0.97, 0, 1)
out = Path("remotion/public/gen/margins"); out.mkdir(parents=True, exist_ok=True)
rgba = np.zeros((H, W, 4), np.uint8)
rgba[..., :3] = INK
rgba[..., 3] = (alpha * 255).round()
Image.fromarray(rgba).save(out / f"{name}.png")
Image.fromarray((order * 255).round().astype(np.uint8)).save(out / f"{name}_order.png")
print(f"{name}: {W}x{H}, {len(paths)} strokes, {t:.0f} px of line, ink on {100 * (alpha > 0.5).mean():.1f} % of the sheet")
# check sheet
tiles = [im, Image.fromarray((order * 255).astype(np.uint8)).convert("RGB")]
for q in (0.25, 0.5, 0.75, 1.0):
    a = rgba.copy()
    a[..., 3] = np.where(order <= q, a[..., 3], 0)
    bg = Image.new("RGBA", (W, H), (239, 226, 198, 255))
    bg.alpha_composite(Image.fromarray(a))
    tiles.append(bg.convert("RGB"))
sw = 360
tiles = [x.resize((sw, round(sw * H / W))) for x in tiles]
sheet = Image.new("RGB", (sw * len(tiles), tiles[0].height))
for k, x in enumerate(tiles):
    sheet.paste(x, (sw * k, 0))
Path("review/m5").mkdir(parents=True, exist_ok=True)
sheet.save(f"review/m5/{name}.jpg", quality=88)
