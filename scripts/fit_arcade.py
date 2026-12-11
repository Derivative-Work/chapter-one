"""Fit the tower-top's arcade and slide to the picked repaint (CLAUDE.md: geometry follows the picked picture).

The repaint keeps the plain render's layout only roughly: its arches are narrower and taller, turned a little round the
wall, and its slide hangs larger. The night sky is the one colour nothing else in the room has, so the painted
openings are read off as the blue pixels of the wall's band; the built openings are worked out per pixel from the key
camera (a ray is open if it passes through an opening at the wall's inner and outer face). The search is over the
arcade's turn, the opening's share of a bay, the sill, the springing and the arch's rise.

Usage: .venv/bin/python -I scripts/fit_arcade.py [repaint.png] [out.jpg]
Writes config/towertop_fit.json and a picture (cyan: painted openings' edge; yellow: fitted; red: as first built).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "review/m4/towertop_arcade_fit.jpg"
SEED = json.load(open(ROOT / "config/seeds.json"))["main"]

# as in blender/set_towertop.py
R_IN, R_OUT, Z_WALL, N_ARCH = 3.6, 3.9, 3.3, 18
BAY = 360 / N_ARCH
CAM, AIM, LENS = np.array([0.2, -3.2, 1.65]), np.array([0.5, 1.5, 1.7]), 14.0
SLIDE_Y = R_IN - 0.28
FIRST = dict(phase=0.0, half=0.36, z_sill=0.9, z_spring=2.3, rise=1.0)

im = Image.open(SRC).convert("RGB")
W, H = im.size
STEP = 3
a = np.asarray(im, np.float32)[::STEP, ::STEP] / 255
h, w = a.shape[:2]
K = LENS / 36
f = (AIM - CAM) / np.linalg.norm(AIM - CAM)
r = np.cross(f, [0, 0, 1.0])
r /= np.linalg.norm(r)
u = np.cross(r, f)
ys, xs = np.mgrid[0:h, 0:w]
px, py = (xs + 0.5) * STEP, (ys + 0.5) * STEP
d = f[None, None] + ((px - W / 2) / W / K)[..., None] * r - ((py - H / 2) / W / K)[..., None] * u


def hit(radius):
    """Where each pixel's ray leaves the cylinder of that radius: angle in degrees, height."""
    A = d[..., 0] ** 2 + d[..., 1] ** 2
    B = 2 * (CAM[0] * d[..., 0] + CAM[1] * d[..., 1])
    C = CAM[0] ** 2 + CAM[1] ** 2 - radius ** 2
    t = (-B + np.sqrt(B * B - 4 * A * C)) / (2 * A)
    p = CAM + t[..., None] * d
    return np.degrees(np.arctan2(p[..., 1], p[..., 0])) % 360, p[..., 2]


A_IN, Z_IN = hit(R_IN)
A_OUT, Z_OUT = hit(R_OUT)


def opening(ang, z, p):
    da = np.abs(((ang - p["phase"]) % BAY) - BAY / 2)
    half = BAY * p["half"]
    s = np.radians(da) * (R_IN + R_OUT) / 2
    r_arc = math.radians(half) * (R_IN + R_OUT) / 2
    return (da < half) & (z > p["z_sill"]) & ((z < p["z_spring"]) | ((s / r_arc) ** 2 + ((z - p["z_spring"]) / (r_arc * p["rise"])) ** 2 < 1))


def built(p):
    return opening(A_IN, Z_IN, p) & opening(A_OUT, Z_OUT, p)


# the painted night: far bluer than red, and not dark. The wall's band only, clear of the slide and of the stairwell's corner.
blue = (a[..., 2] > 1.7 * a[..., 0]) & (a[..., 2] > 1.15 * a[..., 1]) & (a[..., 2] > 0.15) & (a[..., 0] - a[..., 1] < 0.03)  # dark indigo at the arches' heads, pale blue at the sills; not the violet of shadowed stone (red above green)
blue = ndimage.binary_closing(ndimage.binary_opening(blue, iterations=1), iterations=2)  # the stars are holes in it
# The night is near black at the arches' heads, too dark to be "blue": taken with it where it joins the blue from above
# (first fitted without it, the built arches came out lower than the painted ones, and the wall carried a smear where
# the painting has sky: seen at the close key's size, production log 87). Shadowed stone is violet or brown, not this.
dark = (a.max(-1) < 0.3) & (a[..., 2] >= a[..., 0]) & (a[..., 2] >= a[..., 1])
grown = blue.copy()
for _ in range(14):
    grown |= ndimage.binary_dilation(grown, iterations=1) & dark
blue = ndimage.binary_closing(grown, iterations=2)
cloth = ndimage.binary_closing((a.min(-1) > 0.5) & (a.max(-1) - a.min(-1) < 0.25), iterations=3)
box = (px > 560) & (px < 980) & (py > 250) & (py < 580)
lab, n = ndimage.label(cloth & box)
slide_px = lab == (1 + np.argmax(ndimage.sum(cloth & box, lab, range(1, n + 1))))
band = (Z_IN > 0.6) & (Z_IN < Z_WALL - 0.1) & ~ndimage.binary_dilation(slide_px, iterations=10) & ~((px < 700) & (py > 600))
# One regular arcade cannot fit: the repaint draws every arch about as wide on the picture, where the camera would see
# the side ones far wider. So each painted opening is fitted on its own: where it stands round the wall, how wide,
# where its arch springs and how high it rises. The sill is one height for all (the parapet is one ring).
A_MID, Z_MID = hit((R_IN + R_OUT) / 2)
lab, n = ndimage.label(blue & band)
sizes = ndimage.sum(blue & band, lab, range(1, n + 1))
comps = [i + 1 for i in range(n) if sizes[i] > 300]
z_sill = float(np.median([np.percentile(Z_OUT[lab == c], 2) for c in comps]))


def one(ang_in, z_in, ang_out, z_out, c, hw, spring, rise):
    def side(ang, z):
        da = np.abs((ang - c + 180) % 360 - 180)
        s_ = np.radians(da) * (R_IN + R_OUT) / 2
        r_arc = math.radians(hw) * (R_IN + R_OUT) / 2
        return (da < hw) & (z > z_sill) & ((z < spring) | ((s_ / r_arc) ** 2 + ((z - spring) / (r_arc * rise)) ** 2 < 1))
    return side(ang_in, z_in) & side(ang_out, z_out)


openings, total, wrong = [], 0, 0
for c_ in comps:
    m = lab == c_
    ang = A_MID[m]
    ref = ang[0]
    rel = (ang - ref + 180) % 360 - 180  # the wall's seam (0/360) may run through an opening
    lo, hi = np.percentile(rel, 1), np.percentile(rel, 99)
    near = ndimage.binary_dilation(m, iterations=6) & band
    v0 = [ref + (lo + hi) / 2, (hi - lo) / 2 + 0.4, float(np.percentile(Z_OUT[m], 99)) - math.radians((hi - lo) / 2) * 3.75, 1.0]
    cst = lambda v: float(((one(A_IN[near], Z_IN[near], A_OUT[near], Z_OUT[near], *v) ^ blue[near])).sum())
    res = optimize.minimize(cst, v0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=0.5, maxiter=600,
                            initial_simplex=[v0] + [list(np.array(v0) + np.eye(4)[i] * (0.8, 0.5, 0.15, 0.2)[i]) for i in range(4)]))
    total, wrong = total + int(m.sum()), wrong + int(res.fun)
    openings.append(dict(centre=round(float(res.x[0]) % 360, 3), half=round(float(res.x[1]), 3), spring=round(float(res.x[2]), 3), rise=round(float(res.x[3]), 3)))
openings.sort(key=lambda o: o["centre"])
first = float(((built(FIRST) ^ blue) & band).sum())
print(f"as first built: {int(first)} of {int((blue & band).sum())} painted-open pixels disagree (every {STEP}rd pixel); fitted, {len(openings)} openings: {wrong} of {total}; sill {z_sill:.3f}")
for o in openings:
    print("  ", o)
# Two openings stand behind the slide: the repaint shows their sky as a strip under the cloth, parted by one column.
# Read off that strip (centre and half-width in degrees); their arches are hidden, so they take the others' middle values.
mid = lambda k: round(float(np.median([o[k] for o in openings])), 3)
hidden = [dict(centre=c, half=9.5, spring=mid("spring"), rise=1.0, hidden=True) for c in (67.7, 93.7)]
# Behind the camera the wall is never seen: evenly spaced openings of the middle size close the ring.
seen = sorted(openings + hidden, key=lambda o: o["centre"])
gaps = [((seen[(i + 1) % len(seen)]["centre"] - o["centre"]) % 360, o["centre"]) for i, o in enumerate(seen)]
span, start = max(gaps)
k = round(span / 18.5)
unseen = [dict(centre=round((start + span * j / k) % 360, 3), half=mid("half"), spring=mid("spring"), rise=1.0, unseen=True) for j in range(1, k)]
best = dict(z_sill=round(z_sill, 3), openings=sorted(seen + unseen, key=lambda o: o["centre"]))


def fitted():
    m = np.zeros(blue.shape, bool)
    for o in openings:
        m |= one(A_IN, Z_IN, A_OUT, Z_OUT, o["centre"], o["half"], o["spring"], o["rise"])
    return m


# the slide: its painted cloth's sides at mid-height and its top and foot at mid-width, carried onto the cloth's plane
rows, cols = np.where(slide_px)
x0, x1, y0, y1 = (np.percentile(cols, 2) + 0.5) * STEP, (np.percentile(cols, 98) + 0.5) * STEP, (np.percentile(rows, 2) + 0.5) * STEP, (np.percentile(rows, 98) + 0.5) * STEP


# The cloth hangs flat in front of the curved wall, square to the room's radius through its middle and SLIDE_D from the
# axis (as near the wall as its width allows). Its place round the wall is found by turning the plane until the
# painted cloth is centred on it.
SLIDE_D = 3.2
theta = math.atan2(SLIDE_Y, 0.0)
for _ in range(8):
    n_, t_ = np.array([math.cos(theta), math.sin(theta), 0.0]), np.array([-math.sin(theta), math.cos(theta), 0.0])

    def on_plane(x, y):
        dd = f + (x - W / 2) / W / K * r - (y - H / 2) / W / K * u
        return CAM + dd * (SLIDE_D - CAM @ n_) / (dd @ n_)

    left, right, top, foot = on_plane(x0, (y0 + y1) / 2), on_plane(x1, (y0 + y1) / 2), on_plane((x0 + x1) / 2, y0), on_plane((x0 + x1) / 2, y1)
    theta += math.atan2((left @ t_ + right @ t_) / 2, SLIDE_D)
best["slide"] = dict(angle=round(math.degrees(theta), 3), d=SLIDE_D, w=round(float(abs(right @ t_ - left @ t_)), 3), z=round(float(foot[2]), 3), h=round(float(top[2] - foot[2]), 3))
assert SLIDE_D ** 2 + (best["slide"]["w"] / 2) ** 2 < (R_IN - 0.05) ** 2, "the cloth would cut into the wall"
print("slide (first built: at 90 degrees, 3.32 m out, w 2.5, z 1.15, h 1.7):", best["slide"])
best["_doc"] = "The tower-top's arcade and slide as the picked repaint paints them (scripts/fit_arcade.py). openings: each one's centre and half-width in degrees round the wall, the height its arch springs at, and its rise as a share of a half-round arch. slide: the cloth's plane is square to the radius at angle (degrees), d metres from the axis; its width, foot height and height in metres."
best["source"] = str(SRC.relative_to(ROOT))
json.dump(best, open(ROOT / "config/towertop_fit.json", "w"), indent=1)

out = np.asarray(im.resize((w, h))).copy()
edge = lambda m: m ^ ndimage.binary_erosion(m)
out[edge(built(FIRST) & band)] = (255, 60, 60)
out[edge(blue & band)] = (0, 255, 255)
out[edge(fitted() & band)] = (255, 255, 0)
OUT.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(out).resize((w * 2, h * 2), Image.LANCZOS).save(OUT, quality=90)
