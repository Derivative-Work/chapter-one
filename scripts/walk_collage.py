"""The poses of a figure's walk: its own painting with the arms swung, over plain legs for the image model to repaint
(human interventions 32, 33; decisions 32, 33).

Given a figure's picked walking take and words, or the take and a drawn mannequin, the model repainted the take's own
stride. So each pose is built into the picture it repaints, as the sets are (decisions 24): the take's own body above
the hem is kept where it is, its legs are painted out, and plain flat legs are drawn from the hip in the pose wanted,
in the trousers' and boots' colours. The model repaints that with the layout kept ('walk' stage of config/stills.json).
`compose` then lays the take's own upper body back over the picked repaint, so that nothing above the hem is the
model's, and only the legs are.

The walk is one cycle of N = 8 poses (WALK_N=16 for the finer climb, gait climbx), two steps, worked out rather than drawn by eye: a foot on the ground stays where
it is while the hip goes forward at an even pace (and, on a stair, up); the other foot swings through; the knee comes
from the two lengths of the leg. Pose 0 is a footfall, the near foot landing in front; pose 4 the other footfall.
A card that goes forward by the same amount at each change of pose then keeps its standing foot planted
(world_common.walker). Two gaits: 'stride' on level ground, 'climb' up the spiral stair of blender/set_stair.py, one
step of the stair to each footfall.

The arms are the take's own: each arm is cut out along a line fitted by eye (`armcheck`), turned about its shoulder,
and laid back, the far arm behind the body and the near arm in front of it; the body under the near arm is filled in
from the cloth beside it. The near arm swings back as the near foot lands and forward as the far foot does.

Usage: .venv/bin/python -I scripts/walk_collage.py armcheck          -> review/m4/walk_armfit.jpg (the cutting lines over the takes)
       .venv/bin/python -I scripts/walk_collage.py arms              -> assets/gen/poses/<fig>_arms<0..4>.png, review/m4/walk_arms.jpg
       .venv/bin/python -I scripts/walk_collage.py collage [gait ..] -> assets/gen/poses/<fig>_<gait><0..7>.png, _legs.png, review/m4/walk_collages_<gait>.jpg
       .venv/bin/python -I scripts/walk_collage.py compose <fig> <gait> <k> <repaint.png> -> assets/gen/poses/<fig>_<gait><k>_whole.png
       .venv/bin/python -I scripts/walk_collage.py meta <fig> <gait>  -> prints the numbers scripts/walk_cycle.py needs (json)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

PICKS = json.load(open("config/picks.json"))["stills"]
OUT = Path("assets/gen/poses")
import os

N = int(os.environ.get("WALK_N", 8))  # WALK_N=16 with gait 'climbx': the climb in sixteen poses (human interventions 37)
STRIDE_M = 0.48  # level ground: metres to a footfall, the same for every figure so that a file stays in step
STAIR = dict(rise=0.172, tread=2 * math.pi * 1.05 / 18)  # blender/set_stair.py: RISE; one step's arc at shot 22's r_fig
SWING = 16  # degrees either side of straight down
# Fitted to each picked take by eye on a grid: the hip under the tunic where the thighs' lines meet, lengths and
# widths in pixels of the 1024x1536 picture; hem: the legs are what the figure shows below this line. card_m: the
# height the sets give the card of the take's cut-out. arms: each arm's outline, its shoulder, and the angle it hangs
# at in the take (forward positive).
FIGS = {
    "fig_founder": dict(hip=(548, 880), thigh=300, shin=200, sole=72, foot=205, w=(150, 112, 104, 84), boot_top=0.12,
                        trousers=(27, 27, 62), boots=(20, 19, 24), card_m=1.92,
                        hem=[(0, 1060), (345, 1060), (388, 1040), (388, 978), (1024, 978)], dark=(330, 978, 392, 1064),
                        near=dict(pivot=(445, 480), own=-4, cape=(0, 0, 1024, 795), stub=((445, 480), (398, 600), 96),
                                  poly=[(350, 580), (357, 550), (385, 522), (420, 500), (450, 495), (447, 540), (442, 585), (444, 650), (440, 725), (446, 798), (466, 818),
                                        (468, 875), (452, 908), (420, 914), (388, 897), (380, 806), (368, 780), (351, 700),
                                        (348, 612)]),
                        far=dict(pivot=(470, 465), own=31, cape=(0, 0, 645, 1536),
                                 poly=[(613, 636), (632, 658), (682, 753), (702, 793), (740, 823), (745, 843), (702, 876),
                                       (675, 865), (672, 850), (643, 795), (604, 758)]),
                        top=(560, 620)),
    "fig_engineer": dict(hip=(527, 872), thigh=290, shin=215, sole=70, foot=200, w=(140, 108, 96, 82), boot_top=0.78,
                         trousers=(24, 25, 52), boots=(18, 17, 20), card_m=1.8,
                         hem=[(0, 1036), (240, 1036), (300, 1062), (450, 1066), (520, 1049), (645, 1004), (1024, 1004)],
                         near=dict(pivot=(405, 452), own=3, tint=True,
                                   poly=[(400, 414), (435, 423), (462, 450), (472, 490), (474, 540), (467, 580), (452, 600),
                                         (452, 640), (449, 700), (447, 750), (444, 800), (446, 830), (467, 843), (474, 900),
                                         (467, 952), (445, 960), (413, 950), (395, 927), (383, 855), (379, 834), (365, 790),
                                         (350, 740), (345, 690), (334, 650), (338, 600), (340, 550), (343, 500), (348, 450),
                                         (368, 423)]),
                         far=dict(pivot=(415, 450), own=31, tint=True,
                                  poly=[(554, 680), (577, 693), (604, 743), (634, 780), (652, 793), (684, 828), (703, 850),
                                        (700, 877), (666, 903), (644, 900), (635, 882), (600, 834), (570, 822), (568, 730),
                                        (555, 710)])),
}
GAITS = ("stride", "climb")


def take(fig):
    return Image.open(f"assets/gen/stills/{fig}/{PICKS[fig]}.png").convert("RGB")


def px_per_m(fig):
    return Image.open(f"assets/gen/cutouts/{fig}.png").size[1] / FIGS[fig]["card_m"]


def figure_mask(im):
    """The figure in the take, as scripts/cutouts.py finds it with soft=1: what a flood of the pale ground from the
    picture's edges does not reach, less the pale, smooth, unsaturated ground joined to that (shading, soft shadow)."""
    work, (w, h) = im.copy(), im.size
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)):
        ImageDraw.floodfill(work, xy, (255, 0, 255), thresh=46)
    a = np.asarray(work)
    mask = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    f = np.asarray(im).astype(float)
    grey = ndimage.gaussian_filter(f.mean(-1), 1.5)
    slope = np.hypot(ndimage.sobel(grey, 0), ndimage.sobel(grey, 1)) / 8
    pale = (f.min(-1) > 178) & (f.max(-1) - f.min(-1) < 26)
    ground = ndimage.binary_propagation(~mask, mask=~mask | (pale & (slope < 2.2)))
    mask = ~ndimage.binary_dilation(ground, iterations=5, mask=~mask | pale)
    lab, n = ndimage.label(mask)
    return ndimage.binary_fill_holes(lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1))))))


def poly_mask(poly, size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(m) > 0


def below_hem(spec, size):
    return poly_mask(spec["hem"] + [(size[0], size[1]), (0, size[1])], size)


def split(spec, im, fig_m):
    """The figure's legs and the rest of it. Below the hem line everything is leg; in `dark` (a box beside the line,
    where a thigh runs up behind a cape's corner) the dark blue pixels are too."""
    legs = fig_m & below_hem(spec, im.size)
    if "dark" in spec:
        x0, y0, x1, y1 = spec["dark"]
        a = np.asarray(im).astype(int)
        box = np.zeros_like(legs)
        box[y0:y1, x0:x1] = True
        legs |= fig_m & box & (a[..., 2] >= a[..., 0]) & (a.sum(-1) < 240)
    return legs, fig_m & ~legs


# ---- the arms ----

def orange(a):  # a cape's gold and its brown shade, a hand: warm, where tunic, sleeve and trousers are blue
    return (a[..., 0] > a[..., 2] + 22) & (a[..., 0] > 55)


def arm_mask(arm, a, fig_m):
    """The arm inside its outline: with `tint`, the outline's edge is moved to the sleeve's own (dark cloth or the
    hand's orange against paler cloth); inside the box `cape` a cape's orange is never arm."""
    m = poly_mask(arm["poly"], fig_m.shape[::-1])
    if arm.get("tint"):
        armish = (a.sum(-1) < 280) | (a[..., 0] > 1.3 * a[..., 2] + 40)
        m = ndimage.binary_dilation(m, iterations=6) & armish | ndimage.binary_erosion(m, iterations=7)
        m = ndimage.binary_fill_holes(ndimage.binary_opening(m, iterations=2))
        m = ndimage.gaussian_filter(m.astype(np.float32), 2.5) > 0.5  # the sleeve's edge without the paint's grain
    if "cape" in arm:
        x0, y0, x1, y1 = arm["cape"]
        box = np.zeros_like(m)
        box[y0:y1, x0:x1] = True
        m &= ~(orange(a) & box)
    return m & fig_m


def _mirror_rows(a, hole, src):
    """Each row of `hole` filled from the cloth beside it, mirrored about the hole's edge so that the paint carries on
    unbroken. Returns the fill and, for each pixel, how near the edge it was filled from is (0: no cloth beside)."""
    out, near, W = a.copy(), np.zeros(hole.shape, np.float32), a.shape[1]
    fold = lambda i, m: np.where((i // m) % 2 == 0, i % m, m - 1 - i % m)  # back and forth inside the source
    for y in np.where(hole.any(1))[0]:
        xs = np.where(hole[y])[0]
        for run in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1):
            x0, x1 = int(run[0]), int(run[-1])
            n, k = x1 - x0 + 1, np.arange(x1 - x0 + 1)
            nr = 0
            while x1 + 1 + nr < W and src[y, x1 + 1 + nr] and nr < 2 * n:
                nr += 1
            nl = 0
            while x0 - 1 - nl >= 0 and src[y, x0 - 1 - nl] and nl < 2 * n:
                nl += 1
            wr = (1.0 / (n - k)) * (nr > 3)  # the weight of each side falls off with the distance from its edge
            wl = (1.0 / (k + 1)) * (nl > 3)
            if nr > 3 or nl > 3:
                right = a[y, x1 + 1 + fold(n - 1 - k, max(nr, 1))] if nr > 3 else 0
                left = a[y, x0 - 1 - fold(k, max(nl, 1))] if nl > 3 else 0
                out[y, x0:x1 + 1] = (right * wr[:, None] + left * wl[:, None]) / (wr + wl)[:, None]
                near[y, x0:x1 + 1] = np.maximum(wr, wl)
    return out, near


def mirror_fill(a, hole, src):
    """Fill `hole` with the cloth round it (`src`: cloth of the same garment): mirrored in from the sides and from
    above and below, each by how near its edge is."""
    h, wh = _mirror_rows(a, hole, src)
    v, wv = _mirror_rows(a.transpose(1, 0, 2), hole.T, src.T)
    v, wv = v.transpose(1, 0, 2), wv.T
    wsum = (wh + wv)[..., None]
    out = np.where(wsum > 0, (h * wh[..., None] + v * wv[..., None]) / np.maximum(wsum, 1e-6), a)
    rest = hole & (wsum[..., 0] == 0)  # no cloth in its row or its column: the nearest filled pixel
    if rest.any():
        idx = ndimage.distance_transform_edt(rest | ~(hole | src), return_distances=False, return_indices=True)
        out[rest] = out[idx[0][rest], idx[1][rest]]
    soft = np.stack([ndimage.gaussian_filter(out[..., c], 1.3) for c in range(3)], -1)
    res = a.copy()
    res[hole] = soft[hole]
    return res


def turned(rgba, pivot, deg):
    """An RGBA layer (float, 0..1) turned about `pivot`, forward (to the right) positive; premultiplied, so that no
    fringe of the cut-away ground comes with it."""
    pm = rgba.copy()
    pm[..., :3] *= pm[..., 3:]
    chans = [np.asarray(Image.fromarray(pm[..., c]).rotate(deg, resample=Image.BICUBIC, center=pivot)) for c in range(4)]
    pm = np.clip(np.stack(chans, -1), 0, 1)
    pm[..., :3] /= np.maximum(pm[..., 3:], 1e-4)
    return np.clip(pm, 0, 1)


def over(base, layer):
    al = layer[..., 3:]
    base[..., :3] = layer[..., :3] * al + base[..., :3] * (1 - al)
    base[..., 3:] = al + base[..., 3:] * (1 - al)
    return base


_parts = {}


def parts(fig):
    """The take in layers: far arm, body (its legs still on, the cloth under the near arm filled in), near arm, and
    whatever lies over the near arm's shoulder (a cape)."""
    if fig in _parts:
        return _parts[fig]
    spec, im = FIGS[fig], take(fig)
    a = np.asarray(im).astype(np.float32)
    fig_m = figure_mask(im)
    near, far = arm_mask(spec["near"], a, fig_m), arm_mask(spec["far"], a, fig_m)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    top = np.zeros_like(fig_m)
    if "top" in spec:  # the cape on the near side: all the figure's orange but its hands and the cape's far edge
        top = fig_m & orange(a) & ~near & ~far & ~((xx > spec["top"][0]) & (yy > spec["top"][1]))
        top = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_opening(top, iterations=1), iterations=4)) & fig_m & ~near & ~far
    # with the far arm go the scraps of the figure that hung on it (its outline, a rim of paper)
    rest = fig_m & ~far
    far |= rest & ndimage.binary_dilation(far, iterations=24) & ~ndimage.binary_opening(rest, iterations=4)
    lab, n = ndimage.label(fig_m & ~far)
    far |= fig_m & ~far & (lab != 1 + int(np.argmax(ndimage.sum(fig_m & ~far, lab, range(1, n + 1)))))
    hole = ndimage.binary_dilation(near, iterations=3) & fig_m & ~top
    src = ndimage.binary_erosion(fig_m, iterations=5) & ~hole & ~top & ~ndimage.binary_dilation(far, iterations=3)
    if "top" in spec:
        src &= ~orange(a)
    body = mirror_fill(a, hole, src)
    soft = lambda m: ndimage.gaussian_filter(m.astype(np.float32), 0.8)
    layer = lambda rgb, m: np.dstack([rgb / 255, soft(m)])
    near_l = layer(a, near)
    if "stub" in spec["near"]:  # the sleeve carried on up under the cape to the shoulder, in the sleeve's own colour
        p0, p1, w = spec["near"]["stub"]
        m = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(m)
        d.line([p0, p1], fill=255, width=w)
        d.ellipse((p0[0] - w / 2, p0[1] - w / 2, p0[0] + w / 2, p0[1] + w / 2), fill=255)
        stub = (np.asarray(m) > 0) & ~near
        ys = np.where(near.any(1))[0]
        colour = np.median(a[near & (yy < ys.min() + 0.3 * (ys.max() - ys.min()))], axis=0)
        near_l = over(np.dstack([np.broadcast_to(colour / 255, a.shape), soft(stub)]).astype(np.float32), near_l)
    _parts[fig] = dict(im=im, a=a, fig=fig_m, near=near_l, far=layer(a, far), body=layer(body, fig_m & ~far),
                       top=layer(a, top), near_m=near, far_m=far, top_m=top)
    return _parts[fig]


def arm_angles(j):
    """What the near and the far arm are turned by in arm state j (0: near arm back, as the near foot lands; N/2: near
    arm forward), from where they hang in the take. Pose k of the walk shows state min(k, N - k)."""
    c = math.cos(2 * math.pi * j / N)
    return -SWING * c, SWING * c


def posed(fig, j):
    """The whole figure (RGBA, float) with its arms in state j."""
    spec, p = FIGS[fig], parts(fig)
    near_to, far_to = arm_angles(j)
    out = np.zeros_like(p["body"])
    out = over(out, turned(p["far"], spec["far"]["pivot"], min(0.0, far_to - SWING)))  # the take's far arm is the forward end of its swing
    out = over(out, p["body"])
    out = over(out, turned(p["near"], spec["near"]["pivot"], near_to - spec["near"]["own"]))
    return over(out, p["top"])


# ---- the legs ----

def ik(spec, x, y):
    """Thigh and shin angles (from straight down, forward positive) that put the ankle at (x, y) from the hip, knee
    forward."""
    a, b = spec["thigh"], spec["shin"]
    d = min(math.hypot(x, y), (a + b) * 0.999)
    th = math.atan2(x, y) + math.acos((a * a + d * d - b * b) / (2 * a * d))
    kx, ky = a * math.sin(th), a * math.cos(th)
    s = d / math.hypot(x, y)
    return math.degrees(th), math.degrees(math.atan2(x * s - kx, y * s - ky))


def gait(fig, name):
    """The numbers of one gait for one figure, in the take's pixels: how far the hip goes forward and up to a
    footfall, where the landing ankle is from the hip, and how the hip rides over the standing leg (`hip`: its height
    at time t of a step over where an even pace would have it)."""
    spec, pm = FIGS[fig], px_per_m(fig)
    L, f, sole = spec["thigh"] + spec["shin"], spec["foot"], spec["sole"]
    Ls = 0.998 * L  # a straight leg
    if name == "stride":
        S = STRIDE_M * pm
        x0 = 0.26 * S
        heel = lambda t: 12 * max(0.0, 1 - t / 0.2)  # landing on the heel, toe up: the foot's pitch
        up = lambda t: 0.26 * f * math.sin(math.radians(heel(t))) - sole * (1 - math.cos(math.radians(heel(t))))  # and how far that lifts the ankle
        h0 = math.sqrt(Ls ** 2 - x0 ** 2) + up(0)
        # the hip vaults over the standing leg, which stays straight, and is level for the rest of the step
        hip = lambda t: max(math.sqrt(max(Ls ** 2 - (x0 - S * (t % 1)) ** 2, 0.0)) + up(t % 1), h0)
        g = dict(advance=S, rise=0.0, x0=x0, clear=0.11 * L, hip=hip, heel=heel, up=up, Ls=Ls)
        g["ground"] = lambda t: hip(t) + sole
    else:
        T, R = STAIR["tread"] * pm, STAIR["rise"] * pm
        x1 = -0.36 * L  # the standing leg at the end of its step: straight, the body gone on ahead of it
        y1 = math.sqrt(Ls ** 2 - x1 ** 2)
        bob = lambda t: 0.1 * L * math.sin(math.pi * (t % 1))  # the body is lifted early in the step, not at an even pace
        g = dict(advance=T, rise=R, x0=x1 + T, y0=y1 - R, x1=x1, y1=y1, clear=0.07 * L, hip=bob, Ls=Ls)
        # the line through the middles of the treads, under the hip: the standing sole's middle lies on it
        g["ground"] = lambda t: g["y0"] + sole + R / T * (g["x0"] + 0.26 * f) + bob(t)
    g["plant"] = g["x0"] + 0.26 * f  # the landing sole's middle, ahead of the hip
    return g


def leg(fig, name, t):
    """(thigh, shin, foot pitch) of one leg at time t of its cycle: 0..1 on the ground (0: landing), 1..2 swinging."""
    spec, g = FIGS[fig], gait(fig, name)
    L, f = spec["thigh"] + spec["shin"], spec["foot"]
    S, R, x0, Ls, hip = g["advance"], g["rise"], g["x0"], g["Ls"], g["hip"]
    reach = lambda x, y: min(y, math.sqrt(max(Ls ** 2 - x * x, 1.0)))  # the heel comes up once the leg is at full stretch
    tip = lambda lift: -math.degrees(math.asin(min(1.0, max(0.0, lift) / (0.62 * f))))  # the foot's pitch with its toe left on the ground
    if name == "stride":
        xe = x0 - S
        lift_e = hip(1) - reach(xe, hip(1))
        if t < 1:
            x = x0 - S * t
            y = reach(x, hip(t) - g["up"](t))
            pitch = g["heel"](t) if t < 0.2 else tip(hip(t) - y)
        else:
            u = t - 1
            x = xe + S * (0.5 - 0.5 * math.cos(math.pi * u))
            y = hip(u) - (lift_e * (1 - u) + g["up"](0) * u + g["clear"] * math.sin(math.pi * u))
            pitch = tip(lift_e) + (g["heel"](0) - tip(lift_e)) * u * u
    else:
        x1, y1, y0 = g["x1"], g["y1"], g["y0"]
        if t < 1:
            x, flat = x0 - S * t, y0 + R * t + hip(t)
            y = reach(x, flat)
            pitch = tip(flat - y)
        else:  # up first, then forward over the next step's edge
            u = t - 1
            x = x1 + S * (0.5 - 0.5 * math.cos(math.pi * u))
            y = y1 - (y1 - y0) * (1 - (1 - u) ** 2) - g["clear"] * math.sin(math.pi * u) + hip(u)
            pitch = -24 * math.sin(math.pi * u) * (1 - u)
    return (*ik(spec, x, y), pitch)


def pose(fig, name, k):
    """(near leg, far leg) of pose k."""
    t = 2 * k / N
    return leg(fig, name, t % 2), leg(fig, name, (t + 1) % 2)


def joints(spec, thigh, shin, pitch):
    hx, hy = spec["hip"]
    knee = (hx + spec["thigh"] * math.sin(math.radians(thigh)), hy + spec["thigh"] * math.cos(math.radians(thigh)))
    ankle = (knee[0] + spec["shin"] * math.sin(math.radians(shin)), knee[1] + spec["shin"] * math.cos(math.radians(shin)))
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    rot = lambda x, y: (ankle[0] + x * c + y * s, ankle[1] - x * s + y * c)  # about the ankle
    f, d = spec["foot"], spec["sole"]
    foot = [rot(-0.24 * f, d * 0.15), rot(-0.26 * f, d), rot(0.74 * f, d), rot(0.78 * f, d * 0.62), rot(0.3 * f, d * 0.12)]
    return knee, ankle, foot


def taper(d, a, b, wa, wb, fill):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(a[0] + ca * wa / 2, a[1] + sa * wa / 2), (b[0] + ca * wb / 2, b[1] + sa * wb / 2),
               (b[0] - ca * wb / 2, b[1] - sa * wb / 2), (a[0] - ca * wa / 2, a[1] - sa * wa / 2)], fill=fill)
    for (x, y), w in ((a, wa), (b, wb)):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=fill)


def draw_leg(d, spec, leg_, shade=1.0):
    knee, ankle, foot = joints(spec, *leg_)
    wt, wk, wb, wa = spec["w"]
    tr, bo = (tuple(int(c * shade) for c in spec[k]) for k in ("trousers", "boots"))
    taper(d, spec["hip"], knee, wt, wk, tr)
    taper(d, knee, ankle, wk, wa, tr)
    t = spec["boot_top"]  # how far down the shin the boot's top is
    top = (knee[0] + (ankle[0] - knee[0]) * t, knee[1] + (ankle[1] - knee[1]) * t)
    taper(d, top, ankle, wb, wa, bo)
    d.polygon(foot, fill=bo)


_ground = {}


def ground_of(fig):
    """The take's pale ground carried in over the figure: a wide blur of the ground alone."""
    if fig not in _ground:
        p = parts(fig)
        known = (~ndimage.binary_dilation(p["fig"], iterations=40)).astype(np.float32)
        num = np.stack([ndimage.gaussian_filter(p["a"][..., c] * known, 60) for c in range(3)], -1)
        wt = ndimage.gaussian_filter(known, 60)[..., None]
        _ground[fig] = np.where(wt > 0.02, num / np.maximum(wt, 1e-4), np.median(p["a"][known > 0], axis=0))
    return _ground[fig]


def upper_of(fig, k):
    """Pose k's figure above the hem (RGBA float): the arms in their state, the take's own legs taken off."""
    spec, p = FIGS[fig], parts(fig)
    legs, _ = split(spec, p["im"], p["fig"])
    up = posed(fig, min(k, N - k))
    gone = legs | ndimage.binary_dilation(legs, iterations=6) & ~(p["fig"] & ~legs)  # the legs and their outline
    up[..., 3] *= 1 - ndimage.gaussian_filter((gone & ~ndimage.binary_dilation(p["near_m"] | p["far_m"], iterations=2)).astype(np.float32), 0.8)
    return up


def collage(fig, name, k):
    spec, p = FIGS[fig], parts(fig)
    im = p["im"]
    ss = 2
    layer = Image.new("RGBA", (im.size[0] * ss, im.size[1] * ss), (0, 0, 0, 0))
    big = dict(spec, hip=tuple(v * ss for v in spec["hip"]), w=tuple(v * ss for v in spec["w"]),
               **{q: spec[q] * ss for q in ("thigh", "shin", "sole", "foot")})
    d = ImageDraw.Draw(layer)
    near, far = pose(fig, name, k)
    draw_leg(d, big, far, 0.8)
    draw_leg(d, big, near)
    layer = np.asarray(layer.resize(im.size, Image.LANCZOS)).astype(np.float32) / 255
    # no thigh showing above the hem beside the skirt; in front of it, a knee lifted to a stair may
    show = below_hem(spec, im.size) | (np.arange(im.size[0])[None, :] > spec["hip"][0] + 40) & name.startswith("climb")
    layer[..., 3] *= ndimage.gaussian_filter(show.astype(np.float32), 0.8)
    out = np.dstack([ground_of(fig) / 255, np.ones(im.size[::-1], np.float32)])
    out = over(out, layer)
    out = over(out, upper_of(fig, k))
    return Image.fromarray((out[..., :3] * 255).round().astype(np.uint8)), layer[..., 3] > 0.5


def sheet_of(ims, cols, path, cell=(384, 576), ground=(58, 44, 92)):
    rows = -(-len(ims) // cols)
    sheet = Image.new("RGB", (cell[0] * cols, cell[1] * rows), ground)
    for i, im in enumerate(ims):
        im = im.resize(cell, Image.LANCZOS)
        sheet.paste(im, ((i % cols) * cell[0], (i // cols) * cell[1]), im if im.mode == "RGBA" else None)
    sheet.save(path, quality=90)
    print(path)


if __name__ == "__main__":
    mode = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    Path("review/m4").mkdir(parents=True, exist_ok=True)
    as_im = lambda rgba: Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA")
    if mode == "armcheck":
        ims = []
        for fig, spec in FIGS.items():
            p = parts(fig)
            a = np.clip(p["a"] * 1.9 + 25, 0, 255).astype(np.uint8)  # lifted: a dark sleeve on a dark tunic
            for m, col in ((p["near_m"], (255, 0, 200)), (p["far_m"], (0, 230, 255)), (p["top_m"], (0, 255, 0))):
                edge = m & ~ndimage.binary_erosion(m, iterations=2)
                a[edge] = col
            im = Image.fromarray(a)
            d = ImageDraw.Draw(im)
            for arm, col in ((spec["near"], (255, 255, 0)), (spec["far"], (255, 255, 255))):
                x, y = arm["pivot"]
                d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=col, width=2)
            ims.append(im.crop((250, 330, 800, 1000)))
        sheet_of(ims, 2, "review/m4/walk_armfit.jpg", cell=(1100, 1340))
    elif mode == "arms":
        ims = []
        for fig in FIGS:
            for j in range(N // 2 + 1):
                im = as_im(posed(fig, j))
                im.save(OUT / f"{fig}_arms{j}.png")
                ims.append(im.crop((150, 0, 900, 1536)))
                print(OUT / f"{fig}_arms{j}.png", "near arm turned", round(arm_angles(j)[0] - FIGS[fig]["near"]["own"], 1))
        sheet_of(ims, N // 2 + 1, "review/m4/walk_arms.jpg", cell=(375, 768))
    elif mode == "collage":
        for name in (sys.argv[2:] or GAITS):
            ims = []
            for fig in FIGS:
                for k in range(N):
                    im, legs = collage(fig, name, k)
                    im.save(OUT / f"{fig}_{name}{k}.png")
                    Image.fromarray((legs * 255).astype(np.uint8)).save(OUT / f"{fig}_{name}{k}_legs.png")
                    ims.append(im)
                    print(OUT / f"{fig}_{name}{k}.png", [tuple(round(v) for v in l_) for l_ in pose(fig, name, k)])
            sheet_of(ims, N, f"review/m4/walk_collages_{name}.jpg", cell=(300, 450))
    elif mode == "meta":
        fig, name = sys.argv[2], sys.argv[3]
        g = gait(fig, name)
        print(json.dumps(dict(hip=FIGS[fig]["hip"], ground_y=[FIGS[fig]["hip"][1] + g["ground"](2 * k / N) for k in range(N)],
                              advance_px=g["advance"], rise_px=g["rise"], plant_px=g["plant"], px_per_m=px_per_m(fig), poses=N)))
    elif mode == "compose":
        fig, name, k, src = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
        spec, p = FIGS[fig], parts(fig)
        im, a = p["im"], p["a"]
        legs, _ = split(spec, im, p["fig"])
        r = np.asarray(Image.open(src).convert("RGB").resize(im.size, Image.LANCZOS)).astype(np.float32)
        drawn = np.asarray(Image.open(OUT / f"{fig}_{name}{k}_legs.png")) > 127
        # the trousers brought back to the take's own blue: with only the collage to go by, the model paints them brighter
        blue = lambda x: (x[..., 2] > x[..., 0] + 10) & (x[..., 2] > x[..., 1] + 6)
        own = a[legs & blue(a)]
        mine = (below_hem(spec, im.size) | ndimage.binary_dilation(drawn, iterations=6)) & blue(r) & (r.sum(-1) < 520)
        if own.size and mine.sum() > 500:
            gain = np.clip(own.mean(0) / r[mine].mean(0), 0.3, 1.5)
            soft = ndimage.gaussian_filter(mine.astype(np.float32), 1.5)[..., None]
            r = r * (1 - soft) + np.clip(r * gain, 0, 255) * soft
            print("trousers: gain", gain.round(2), "on", int(mine.sum()), "pixels")
        # the repaint where the legs are (below the hem, and round the drawn legs where a knee comes up in front of
        # the skirt); a clean ground everywhere else; then the take's own body, arms swung, over both
        use = ndimage.gaussian_filter((below_hem(spec, im.size) | ndimage.binary_dilation(drawn, iterations=14)).astype(np.float32), 1.0)[..., None]
        flat = np.broadcast_to(np.median(a[~ndimage.binary_dilation(p["fig"], iterations=40)], axis=0), a.shape)
        out = np.dstack([(r * use + flat * (1 - use)) / 255, np.ones(a.shape[:2], np.float32)])
        out = over(out, upper_of(fig, k))
        Image.fromarray((out[..., :3] * 255).round().astype(np.uint8)).save(OUT / f"{fig}_{name}{k}_whole.png")
        print(OUT / f"{fig}_{name}{k}_whole.png")
