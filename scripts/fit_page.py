#!/usr/bin/env python3
"""The open book's two top pages, as the picked repaint draws them (human interventions 55: "make the geometry of
the page follow what is drawn (rather than just assuming it starts out as a flat rectangle)").

The painter drew neither page as a rectangle: head and foot are waves (the page rises from the gutter to a hump and
falls to its fore-edge), the fore-edge is a curve. This traces each page's outline in the picture: the cream of the
page as far as the pencil lines round it, on the gutter's side as far as the ribbon. It writes the four edges of
each page as picture points; blender/set_book.py builds its pages on them (cast from the key camera) and reads the
foot's wave as the page's cross-section.

  .venv/bin/python -I scripts/fit_page.py [paint=assets/gen/stills/repaint_book/repaint_book_s1109.png] [line=9]
  -> config/book_fit.json, review/m4/page_fit.jpg
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
KV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
PAINT = KV.get("paint", "assets/gen/stills/repaint_book/repaint_book_s1109.png")
LINE = float(KV.get("line", 9))  # how much darker than the paper round it a pencil line is
NH, NF = 49, 33  # points along the head and the foot; along the fore-edge and the gutter

im = np.asarray(Image.open(ROOT / PAINT).convert("RGB")).astype(np.float32)
H, W = im.shape[:2]
lum = im @ np.array((0.3, 0.59, 0.11), np.float32)
line = ndi.gaussian_filter(lum, 0.6) < ndi.maximum_filter(ndi.gaussian_filter(lum, 1.0), 9) - LINE
cream = (im[..., 0] > 200) & (im[..., 1] > 185) & (im[..., 2] > 120) & (im[..., 0] - im[..., 2] < 95)
lab, _ = ndi.label(cream & ~line)
red = (im[..., 0] > 170) & (im[..., 1] < 120) & (im[..., 2] < 150)  # the ribbon down the gutter
mid = slice(W // 2 - 40, W // 2 + 40)
rib_rows = np.where(red[:, mid].sum(1) >= 4)[0]
rib_l = np.array([mid.start + np.where(red[y, mid])[0].min() if red[y, mid].sum() >= 4 else -1 for y in range(H)], np.float32)
rib_r = np.array([mid.start + np.where(red[y, mid])[0].max() if red[y, mid].sum() >= 4 else -1 for y in range(H)], np.float32)
for a in (rib_l, rib_r):
    ok = a >= 0
    a[:] = np.interp(np.arange(H), np.where(ok)[0], ndi.median_filter(a[ok], 15))


def smooth(c, s=2.5):
    return ndi.gaussian_filter1d(np.asarray(c, np.float64), s, axis=0, mode="nearest")


def resample(c, n):
    c = np.asarray(c, np.float64)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])], 1)


out, masks = {"paint": PAINT, "size": [W, H], "line": LINE, "sides": {}}, {}
for name, side, seed in (("right", 1, (int(H * 0.44), int(W * 0.605))), ("left", -1, (int(H * 0.44), int(W * 0.395)))):
    m = ndi.binary_opening(ndi.binary_fill_holes(lab == lab[seed]), iterations=2)
    edge = rib_r + 1.5 if side > 0 else rib_l - 1.5  # the page's gutter edge: the ribbon's
    # the page reaches the ribbon at its head and at its foot; between them the paper is in the gutter's warm shade,
    # which the cream's test leaves out: every row between is the page's as far as the ribbon
    rows = [y for y in np.where(m.any(1))[0] if (np.where(m[y])[0].min() - edge[y] if side > 0 else edge[y] - np.where(m[y])[0].max()) < 14]
    y0, y1 = min(rows), max(rows)
    for y in range(y0, y1 + 1):
        xs = np.where(m[y])[0]
        if side > 0:
            m[y, int(round(edge[y])):xs.min() + 1] = True
        else:
            m[y, xs.max():int(round(edge[y])) + 1] = True
    m = ndi.binary_fill_holes(m)
    masks[name] = m
    ys, xs = np.nonzero(m & ~ndi.binary_erosion(m))
    ho = np.argmax(side * xs - ys)  # the outer corner at the head, the outer corner at the foot
    fo = np.argmax(side * xs + ys)
    cols = lambda u0, u1: range(int(round(u0)), int(round(u1)) + side, side)
    head = [(u, np.where(m[:, u])[0].min()) for u in cols(edge[y0], xs[ho]) if m[:, u].any()]
    foot = [(u, np.where(m[:, u])[0].max()) for u in cols(edge[y1], xs[fo]) if m[:, u].any()]
    fore = [((np.where(m[v])[0].max() if side > 0 else np.where(m[v])[0].min()), v) for v in range(ys[fo], ys[ho] - 1, -1)]
    gut = [(edge[v], v) for v in range(y1, y0 - 1, -1)]
    head, foot, fore, gut = (resample(smooth(c), n) for c, n in ((head, NH), (foot, NH), (fore, NF), (gut, NF)))
    # the four edges meet at four corners: each end is moved to the mean of the two ends that meet there, the move
    # dying away along the edge
    def meet(a, ia, b, ib):
        c = (a[ia] + b[ib]) / 2
        for e, i in ((a, ia), (b, ib)):
            w = np.linspace(1, 0, len(e))[:, None] ** 3 if i == 0 else np.linspace(0, 1, len(e))[:, None] ** 3
            e += w * (c - e[i])
    meet(foot, 0, gut, 0)
    meet(head, 0, gut, -1)
    meet(foot, -1, fore, 0)
    meet(head, -1, fore, -1)
    out["sides"][name] = {"head": head.round(2).tolist(), "foot": foot.round(2).tolist(), "fore": fore.round(2).tolist(), "gutter": gut.round(2).tolist()}
    wave = foot[-1, 1] - foot[:, 1]
    print(f"{name}: the page is {int(m.sum())} px; head {head[0].round(1)} to {head[-1].round(1)}, foot {foot[0].round(1)} to {foot[-1].round(1)}; "
          f"against its outer corner the foot is drawn from {wave.min():.1f} px lower (at the gutter) to {wave.max():.1f} px higher (the hump, {np.argmax(wave) / (NH - 1) * 100:.0f}% of the way out)")

(ROOT / "config/book_fit.json").write_text(json.dumps(out, indent=1) + "\n")
# the check sheet: the picture with the traced edges, each page's corners, and the foot's wave of each drawn large
x0, y0, x1, y1 = int(W * 0.24), int(H * 0.19), int(W * 0.76), int(H * 0.76)
Z = 3
sheet = Image.fromarray(im.astype(np.uint8)).crop((x0, y0, x1, y1)).resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.LANCZOS)
d = ImageDraw.Draw(sheet)
for name, s in out["sides"].items():
    for k, col in (("head", (0, 200, 255)), ("foot", (0, 230, 0)), ("fore", (255, 0, 255)), ("gutter", (255, 160, 0))):
        d.line([((u - x0) * Z, (v - y0) * Z) for u, v in s[k]], fill=col, width=2)
    for k in ("head", "foot"):
        for u, v in (s[k][0], s[k][-1]):
            d.ellipse(((u - x0) * Z - 6, (v - y0) * Z - 6, (u - x0) * Z + 6, (v - y0) * Z + 6), outline=(255, 255, 255), width=2)
d.text((12, 8), "the top pages as drawn: head (blue), foot (green), fore-edge (magenta), gutter (orange); scripts/fit_page.py", fill=(255, 255, 255))
(ROOT / "review/m4").mkdir(parents=True, exist_ok=True)
sheet.convert("RGB").save(ROOT / "review/m4/page_fit.jpg", quality=90)
print("config/book_fit.json, review/m4/page_fit.jpg")
