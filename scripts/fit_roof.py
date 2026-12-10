"""Fit the tower's roof (and its finial) to the approved cover: scripts/fit_cover.py fixed the camera, the shaft, the
lectern and the orb; this fits the roof's rings to the roof as painted (human interventions 28: the built
roof stood wider than the painted one, so the sky's paint landed on it).

The painted roof's outline comes from the cover against its clean plate (the tower painted out): where the two differ,
the tower is painted. The roof is a stack of six-sided rings about the tower's axis; each trial is drawn from the
cover's camera and compared with the painted outline above the belfry's lintel. Minimised: the pixels where the two
disagree. Writes "roof" into config/exterior_fit.json and a picture of the fit.
Usage: .venv/bin/python -I scripts/fit_roof.py [out.jpg]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage, optimize

ROOT = Path(__file__).resolve().parents[1]
FIT = json.load(open(ROOT / "config/exterior_fit.json"))
N = 1440
cover = Image.open(ROOT / "assets/gen/stills/concept_cover/concept_cover_v3_s1110.png").convert("RGB").resize((N, N))
clean = Image.open(ROOT / "assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png").convert("RGB").resize((N, N))
a, b = (np.asarray(im.filter(ImageFilter.GaussianBlur(1.5))).astype(float) for im in (cover, clean))
diff = np.linalg.norm(a - b, axis=-1)
CAM, K, PITCH = np.array(FIT["cam"]), FIT["lens"] / FIT["sensor"], math.radians(FIT["pitch_deg"])
FWD, UP, RIGHT = np.array([0, math.cos(PITCH), math.sin(PITCH)]), np.array([0, -math.sin(PITCH), math.cos(PITCH)]), np.array([1.0, 0, 0])


def px(p):
    d = np.asarray(p, float) - CAM
    z = d @ FWD
    return (0.5 + (d @ RIGHT) / z * K) * N, (0.5 - (d @ UP) / z * K) * N


ROW_LINTEL = px((0, 0, 17.0))[1]  # everything above this row is roof, finial or sky
lab, n = ndimage.label(diff > 38)
tower = lab == lab[int(px((0, 0, 20.0))[1]), int(px((0, 0, 20.0))[0])]  # the piece the roof belongs to
src = np.asarray(cover).astype(int)
tower &= src[..., 0] > src[..., 2] + 8  # the roof is red and brown; the clean plate's clouds differ from the cover's too, and they are violet
lab, n = ndimage.label(ndimage.binary_closing(tower, iterations=3))
painted = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(ndimage.sum(tower, lab, range(1, n + 1))))))
painted[int(ROW_LINTEL):] = False
SIDES = int(sys.argv[2]) if len(sys.argv) > 2 else 6  # the cover's roof shows three faces, the middle one half its width: six sides (human interventions 29)
# The painted hips either side of the middle face, read off the cover (pixels of 1440): where each meets the upper
# break and the eaves. The outline alone hardly fixes how the roof is turned; the hips do.
HIPS = {"break": ((780, 335), (890, 328)), "eave": ((695, 398), (965, 390))}
# a0: where the middle face looks (six sides) or the first hip (other counts); phi: half the angle the middle face spans.
# In the camera's perspective a regular hexagon whose hips sit on the painted hips has eaves 27 px short of the painted
# tips: the painted middle face is narrower than a regular one's (painted nearly without perspective), so phi is free.
P0 = dict(cx=0.0, a0=-99.0 if SIDES == 6 else -105.0, phi=27.0, r_eave=8.6, z_eave=17.45, drop=0.25, r_mid=5.5, z_mid=19.2, r_break=3.7, z_break=21.4, r_up=1.9, z_up=24.5, z_apex=27.65)
KEYS = list(P0)


def angles(p):
    """The hips' directions, radians, counter-clockwise."""
    a, f = math.radians(p["a0"]), math.radians(p["phi"])
    if SIDES != 6:
        return [a + 2 * math.pi / SIDES * i for i in range(SIDES)]
    return [a - math.pi / 2, a - f, a + f, a + math.pi / 2, a + math.pi - f, a + math.pi + f]


def rings(p):
    return [(3.95, 17.25), (p["r_eave"], p["z_eave"] - p["drop"]), (p["r_eave"] + 0.05, p["z_eave"]), (p["r_mid"], p["z_mid"]), (p["r_break"], p["z_break"]), (p["r_up"], p["z_up"]), (0.12, p["z_apex"])]


def drawn(p):
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    rs, an = rings(p), angles(p)
    ring = [[px((p["cx"] * min(1.0, (z - 17.25) / 0.3) + r * math.cos(a), r * math.sin(a), z)) for a in an] for r, z in rs]  # cx: the painted roof sits a little off the shaft's axis
    for j in range(len(rs) - 1):
        for i in range(SIDES):
            d.polygon([ring[j][i], ring[j][(i + 1) % SIDES], ring[j + 1][(i + 1) % SIDES], ring[j + 1][i]], fill=255)
    m = np.asarray(im) > 0
    m[int(ROW_LINTEL):] = False
    return m


top = int(px((0, 0, P0["z_apex"] + 0.3))[1])  # the finial above this row is fitted by eye afterwards


def hips(p):
    """Squared pixel distance of the two hips nearest the camera from the painted ones, at the break and at the eaves."""
    an, tot = angles(p), 0.0
    for key, (r, z) in (("break", (p["r_break"], p["z_break"])), ("eave", (p["r_eave"] + 0.05, p["z_eave"]))):
        corners = [np.array([p["cx"] + r * math.cos(a), r * math.sin(a), z]) for a in an]
        near = sorted(sorted(corners, key=lambda c: np.linalg.norm(c - CAM))[:2], key=lambda c: px(c)[0])
        tot += sum((px(c)[0] - h[0]) ** 2 + (px(c)[1] - h[1]) ** 2 for c, h in zip(near, HIPS[key]))
    return tot


def cost(v):
    p = dict(zip(KEYS, v))
    return float((drawn(p)[top:] ^ painted[top:]).sum()) + 4.0 * hips(p)


v0 = np.array([P0[k] for k in KEYS])
print("before:", int((drawn(P0)[top:] ^ painted[top:]).sum()), "pixels disagree of", int(painted[top:].sum()), "painted; hips off by", round(math.sqrt(hips(P0) / 4), 1), "px rms")
# a search over the whole plausible range first (the simplex alone stops in a hollow: eaves too short, fascia too deep)
BOUNDS = dict(cx=(-0.6, 0.4), a0=(-110, -85) if SIDES == 6 else (-125, -85), phi=(18, 34), r_eave=(7.0, 9.5), z_eave=(17.0, 18.3), drop=(0.05, 0.6), r_mid=(4.5, 7.0), z_mid=(18.3, 20.2),
              r_break=(3.0, 4.5), z_break=(20.0, 22.0), r_up=(1.2, 2.5), z_up=(23.5, 25.5), z_apex=(27.2, 28.3))
de = optimize.differential_evolution(cost, [BOUNDS[k] for k in KEYS], seed=1108, popsize=12, maxiter=160, tol=1e-4, polish=False)
v0 = de.x
simplex = lambda v, k: np.vstack([v] + [v + np.eye(len(v))[i] * k * (4.0 if KEYS[i] in ("a0", "phi") else 0.3) for i in range(len(v))])
for step in (1.0, 0.5, 0.25):  # restarted twice from where it stopped: a simplex of eleven settles early
    res = optimize.minimize(cost, v0, method="Nelder-Mead", options=dict(xatol=0.005, fatol=5, maxiter=4000, initial_simplex=simplex(v0, step)))
    v0 = res.x
best = dict(zip(KEYS, (round(float(x), 3) for x in res.x)))
best["sides"] = SIDES
best["hips_deg"] = [round(math.degrees(a), 3) for a in angles(dict(zip(KEYS, res.x)))]
bp = dict(zip(KEYS, res.x))
print("after:", int((drawn(bp)[top:] ^ painted[top:]).sum()), "pixels disagree; hips off by", round(math.sqrt(hips(bp) / 4), 1), "px rms;", best)
# the finial: the painted column of roof-coloured pixels above the apex
col = int(px((0, 0, 28))[0])
above = np.where(ndimage.binary_closing(tower, iterations=2)[:top + 2, col - 30:col + 30].any(1))[0]
best["finial_top_row"] = int(above.min()) if len(above) else None
FIT["roof"] = best
json.dump(FIT, open(ROOT / "config/exterior_fit.json", "w"), indent=1)
out = np.asarray(cover).copy()
edge = lambda m: m ^ ndimage.binary_erosion(m, iterations=2)
out[edge(painted)] = (0, 255, 255)
out[edge(drawn(best))] = (255, 255, 0)
im_o = Image.fromarray(out)
dr = ImageDraw.Draw(im_o)
rs_b = rings(best)
for a in sorted(angles(best), key=lambda a: math.hypot(best["r_eave"] * math.cos(a) - CAM[0], best["r_eave"] * math.sin(a) - CAM[1]))[:4]:  # the fitted hips on the camera's side
    dr.line([px((best["cx"] * min(1.0, (z - 17.25) / 0.3) + r * math.cos(a), r * math.sin(a), z)) for r, z in rs_b[1:]], fill=(255, 255, 0), width=1)
for pts in HIPS.values():
    for x, y in pts:
        dr.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(0, 255, 0))
out = np.asarray(im_o)
box = (int(px((-10, 0, 20))[0]) - 20, max(top - 120, 0), int(px((10, 0, 20))[0]) + 20, int(ROW_LINTEL) + 30)
Image.fromarray(out).crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else ROOT / "review/m4/ext_roof_fit.jpg", quality=90)
