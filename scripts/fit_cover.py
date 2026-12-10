"""Fit the cover's foreground objects to its camera: where the lectern's board and the orb's stone block stand, from
their corners measured on the approved cover (1440 px, y down). Writes config/exterior_fit.json for blender/set_exterior.py.
The camera is an assumption that the tower fixes: a 35 mm lens on a 36 mm square frame, the horizon on row 668, the
tower (4 m radius) 123 px half-wide with its axis on column 851 and the front of its foot on row 1010.
Usage: .venv/bin/python -I scripts/fit_cover.py
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
W, F = 1440, 1440 * 35 / 36
PITCH = -math.atan((720 - 668) / F)  # the horizon is above the centre: the camera looks down
YAW_T = math.atan((851 - 720) / F)  # the tower is right of centre
R_T = 4.0
D_T = R_T / math.sin(math.atan(123 / F) * math.cos(YAW_T))
CAM_Z = (D_T - R_T) * math.tan(math.atan((1010 - 720) / F) - PITCH)
CAM = np.array([-D_T * math.sin(YAW_T), -D_T * math.cos(YAW_T), CAM_Z])  # the tower's foot is the origin; the camera looks along +y


def project(p):
    """World point -> pixel (x right, y down)."""
    d = np.asarray(p, float) - CAM
    c, s = math.cos(PITCH), math.sin(PITCH)
    right, fwd, up = d[0], d[1] * c + d[2] * s, -d[1] * s + d[2] * c
    return np.array([720 + F * right / fwd, 720 - F * up / fwd])


def rect(m, yaw, tilt, w, d):
    """Corners of a board: front edge centred on m, w wide, d deep, rising to the back by tilt. Order: front-left,
    front-right, back-right, back-left as its reader sees it."""
    ax = np.array([math.cos(yaw), math.sin(yaw), 0])
    back = np.array([-math.sin(yaw) * math.cos(tilt), math.cos(yaw) * math.cos(tilt), math.sin(tilt)])
    m = np.asarray(m)
    return [m - ax * w / 2, m + ax * w / 2, m + ax * w / 2 + back * d, m - ax * w / 2 + back * d]


# the lectern's board: front-left (near corner), front-right, back-right (hidden by the book: an estimate, half weight), back-left
BOARD_PX = np.array([[425, 1340], [890, 1180], [598, 885], [128, 1018]], float)
BW, BD = 0.92, 0.62  # the M2 lectern's board: the width fixes the scale, the depth is fitted


def board_res(q):
    c = rect(q[:3], q[3], q[4], BW, q[5])
    r = np.concatenate([project(c[i]) - BOARD_PX[i] for i in range(4)])
    r[4:6] *= 0.5
    return r


b = least_squares(board_res, [CAM[0] - 0.1, CAM[1] + 1.6, CAM_Z - 0.7, math.radians(20), math.radians(24), BD])

# the stone block: top-left, top-front, top-right, foot-left, foot-front, foot-right
BLOCK_PX = np.array([[915, 1165], [1150, 1195], [1300, 1160], [918, 1340], [1148, 1390], [1300, 1360]], float)


EYE = 1.6  # the camera's height over the grass: fixes the scale
c_, s_ = math.cos(PITCH), math.sin(PITCH)
ray = np.array([(1110 - 720) / F, c_ - s_ * (720 - 1055) / F, s_ + c_ * (720 - 1055) / F])  # through the orb's painted centre


def block_of(q):
    """The orb sits on the block's middle, a little sunk; the block stands on the grass."""
    t, s1, s2, yaw = q
    orb_c = CAM + ray * t
    orb_r = 125 / F * t
    top = orb_c[2] - 0.9 * orb_r
    return orb_c, orb_r, top, top - (CAM_Z - EYE)


def block_pts(q):
    t, s1, s2, yaw = q
    orb_c, orb_r, top, h = block_of(q)
    c, sn = math.cos(yaw), math.sin(yaw)
    corner = lambda i, j, z: np.array([orb_c[0] + i * c * s1 / 2 - j * sn * s2 / 2, orb_c[1] + i * sn * s1 / 2 + j * c * s2 / 2, z])
    return [corner(-1, -1, top), corner(1, -1, top), corner(1, 1, top), corner(-1, -1, top - h), corner(1, -1, top - h), corner(1, 1, top - h)]


def block_res(q):
    return np.concatenate([project(p) - BLOCK_PX[i] for i, p in enumerate(block_pts(q))])


k = least_squares(block_res, [3.3, 0.6, 0.6, math.radians(-40)])
orb_c, orb_r, top, h = block_of(k.x)
x, y, yaw = orb_c[0], orb_c[1], k.x[3]
out = {
    "_doc": "scripts/fit_cover.py: the cover's camera and foreground objects, in metres, the tower's foot at the origin",
    "lens": 35, "sensor": 36, "cam": CAM.round(3).tolist(), "pitch_deg": round(math.degrees(PITCH), 3), "tower_r": R_T,
    "board": {"front_mid": b.x[:3].round(3).tolist(), "yaw_deg": round(math.degrees(b.x[3]), 2), "tilt_deg": round(math.degrees(b.x[4]), 2),
              "w": BW, "d": round(float(b.x[5]), 3), "rms_px": round(float(np.sqrt((b.fun ** 2).mean())), 1)},
    "block": {"centre": [round(x, 3), round(y, 3)], "top": round(top, 3), "sides": [round(float(k.x[1]), 3), round(float(k.x[2]), 3)], "yaw_deg": round(math.degrees(yaw), 2),
              "height": round(h, 3), "rms_px": round(float(np.sqrt((k.fun ** 2).mean())), 1)},
    "orb": {"centre": orb_c.round(3).tolist(), "r": round(orb_r, 3), "px": [1110, 1055, 125]},
}
json.dump(out, open(ROOT / "config/exterior_fit.json", "w"), indent=1)
print(json.dumps(out, indent=1))
print("orb centre lands on", project(out["orb"]["centre"]).round(0))
