"""The shouting Engineer's fist goes up on the shout (production log 56's fault: the row's cards did not move).

The cut-out `fig_engineer_shout_bare` is made a paper puppet of three poses on one canvas: the raised arm is cut
along outlines fitted by eye into an upper arm, which turns about the shoulder, and a forearm with its fist, which
goes with the elbow and leans a little toward the head as it comes down. The body lies over both, and the sleeve's
own paint stays at the shoulder so no gap opens there. Pose 0 is the arm down, pose 2 the take's own pose, the fist
up. Also takes off what the rim remover left: the paper shut in beside the other arm and a stray line by the fist.
Usage: .venv/bin/python -I scripts/pump.py [check]
  → assets/gen/cutouts/fig_engineer_shout_pump0..2.png, review/m4/shout_pump.jpg
  check → review/m4/shout_pump_fit.jpg, the outlines over the take
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/gen/cutouts/fig_engineer_shout_bare.png"
PAD = 90  # the elbow swings out to the left of the take's frame
SHOULDER, ELBOW = (178, 430), (70, 290)
DOWN, LEAN = 26.0, 10.0  # degrees: the upper arm's drop, the forearm's lean toward the head, both at pose 0
FORE = [(15, 10), (160, 10), (160, 112), (120, 200), (130, 250), (144, 300), (128, 334), (30, 334), (15, 300)]
UPPER = [(18, 226), (128, 236), (150, 305), (183, 348), (202, 352), (197, 400), (183, 450), (169, 500), (161, 548),
         (140, 548), (18, 335)]
PAPER = (440, 615, 552, 935)  # the box beside the other arm in which pale paint is paper


def poly(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m) > 0


def turned(a, pivot, deg):
    """The picture turned about `pivot` (anticlockwise on screen for a positive angle), colours kept clean."""
    f = a.astype(np.float32)
    f[..., :3] *= f[..., 3:] / 255
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), "RGBa").rotate(deg, Image.BICUBIC, center=pivot)
    return np.asarray(im.convert("RGBA")).copy()


def shifted(a, dx, dy):
    return np.asarray(Image.fromarray(a, "RGBA").transform((a.shape[1], a.shape[0]), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)).copy()


def over(base, top):
    return np.asarray(Image.alpha_composite(Image.fromarray(base, "RGBA"), Image.fromarray(top, "RGBA"))).copy()


def clean(a):
    rgb, (x0, y0, x1, y1) = a[..., :3].astype(int), PAPER
    box = np.zeros(a.shape[:2], bool)
    box[y0:y1, x0:x1] = True
    paper = ndimage.binary_dilation(box & (rgb.min(-1) > 150), iterations=2) & box & (rgb[..., 2] > 90)
    a[..., 3] = np.where(paper, 0, a[..., 3])
    lab, n = ndimage.label(a[..., 3] > 40)
    if n > 1:  # scraps not joined to the figure
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        a[..., 3] = np.where((lab != big) & (lab > 0), 0, a[..., 3])
    return a


def parts():
    a = clean(np.asarray(Image.open(SRC).convert("RGBA")).copy())
    a = np.pad(a, ((0, 0), (PAD, 0), (0, 0)))
    size = (a.shape[1], a.shape[0])
    off = lambda pts: [(x + PAD, y) for x, y in pts]
    fore, upper = poly(size, off(FORE)), poly(size, off(UPPER))
    rgb = a[..., :3].astype(int)
    tabard = (rgb.min(-1) > 95) & (rgb[..., 0] - rgb[..., 2] < 25)  # the pale grey-blue cloth is never the arm
    upper &= ~ndimage.binary_opening(tabard, iterations=3)
    cut = lambda m: np.dstack([a[..., :3], np.where(m, a[..., 3], 0)]).astype(np.uint8)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    joint = (xx - ELBOW[0] - PAD) ** 2 + (yy - ELBOW[1]) ** 2 < 60 ** 2  # both pieces end in a round at the elbow
    upper &= joint | (yy > ELBOW[1] + 12)
    fore &= joint | (yy < ELBOW[1] - 12)
    near = (xx - SHOULDER[0] - PAD) ** 2 + (yy - SHOULDER[1]) ** 2 < 85 ** 2
    body = cut(~(fore | upper) | (upper & near))
    return a, body, cut(upper), cut(fore), off([SHOULDER, ELBOW])


def pose(s):
    """s: 0 the arm down, 1 the take's own pose."""
    a, body, upper, fore, (sh, el) = parts()
    d = (1 - s) * DOWN
    c, n = math.cos(math.radians(d)), math.sin(math.radians(d))
    ex, ey = el[0] - sh[0], el[1] - sh[1]
    el2 = (sh[0] + ex * c + ey * n, sh[1] - ex * n + ey * c)  # the elbow, turned anticlockwise on screen: out and down
    f = turned(shifted(fore, el2[0] - el[0], el2[1] - el[1]), el2, -(1 - s) * LEAN)
    p = over(over(turned(upper, sh, d), f), body)
    lab, n = ndimage.label(p[..., 3] > 40)
    if n > 1:  # specks the cut left beside the arm
        big = 1 + int(np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))))
        p[..., 3] = np.where(lab == big, p[..., 3], 0)
    return p


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        a = parts()[0]
        im = Image.new("RGB", (a.shape[1], a.shape[0]), (0, 150, 0))
        im.paste(Image.fromarray(a, "RGBA"), (0, 0), Image.fromarray(a[..., 3]))
        d = ImageDraw.Draw(im)
        for pts, col in ((FORE, (255, 0, 255)), (UPPER, (255, 255, 0))):
            d.polygon([(x + PAD, y) for x, y in pts], outline=col)
        for x, y in (SHOULDER, ELBOW):
            d.ellipse((x + PAD - 6, y - 6, x + PAD + 6, y + 6), outline=(255, 255, 255), width=2)
        im.crop((0, 0, im.width, 640)).save(ROOT / "review/m4/shout_pump_fit.jpg", quality=92)
        sys.exit()
    ims = []
    for k, s in enumerate((0.0, 0.5, 1.0)):
        p = Image.fromarray(pose(s), "RGBA")
        p.save(ROOT / f"assets/gen/cutouts/fig_engineer_shout_pump{k}.png")
        ims.append(p)
    w, h = ims[0].size
    sheet = Image.new("RGB", (3 * w + 40, h), (58, 44, 96))
    for k, p in enumerate(ims):
        sheet.paste(p, (k * (w + 20), 0), p)
    sheet.save(ROOT / "review/m4/shout_pump.jpg", quality=92)
    print("assets/gen/cutouts/fig_engineer_shout_pump0..2.png", ims[0].size)
