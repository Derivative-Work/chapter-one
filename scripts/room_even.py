"""The tower top's parapet and floor beside the stairwell, in the room's own paint (human interventions 43: "the
stairwell is bleeding onto the floor around it"). The repaint carried the well's violet stone over the parapet and the
floor on the well's side of the room. The room is round: each such point of the parapet and of the floor takes the
paint of the point that mirrors it across the room's middle (the plane x = 0), read through the key camera, so each
surface carries on with its own paint (decisions 29). The masks and the camera come from
`blender/set_towertop.py -- still floor_mask=assets/gen/cutouts/towertop_floor_mask.png`.

Usage: .venv/bin/python -I scripts/room_even.py <paint.png> <out.png> [<clean.png> <clean out.png>]
Check sheet: review/m4/towertop_even.jpg (before, after, what was changed).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
MASK = ROOT / "assets/gen/cutouts/towertop_floor_mask.png"
J = json.load(open(str(MASK) + ".json"))
PM, K = np.array(J["pm"]), J["k"]
INV, CAM, R3 = np.linalg.inv(PM), PM[:3, 3], PM[:3, :3]
A_FROM, A_FULL = 94.0, 112.0  # degrees round the room: the change comes in between them, on the far side of the well's low end


def plan(w, h):
    """For every pixel: where to read the paint from (x, y), and how much of it to take."""
    m = np.asarray(Image.open(MASK).convert("RGB").resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
    floor, para = m[..., 0] > 0.5, m[..., 1] > 0.5
    asp = w / h
    u, v = (np.arange(w) + 0.5) / w, 1 - (np.arange(h) + 0.5) / h
    d = np.stack(np.broadcast_arrays(((u - 0.5) / K)[None, :], ((v - 0.5) / (K * asp))[:, None], -1.0), -1) @ R3.T  # each pixel's ray
    with np.errstate(divide="ignore", invalid="ignore"):
        tf = -CAM[2] / d[..., 2]  # the floor
        a_, b_, c_ = d[..., 0] ** 2 + d[..., 1] ** 2, 2 * (CAM[0] * d[..., 0] + CAM[1] * d[..., 1]), CAM[0] ** 2 + CAM[1] ** 2 - J["r_in"] ** 2
        tw = (-b_ + np.sqrt(b_ * b_ - 4 * a_ * c_)) / (2 * a_)  # the wall's inner face, from inside it
        ts = (J["z_sill"] - CAM[2]) / d[..., 2]  # the sill's top
    tp = np.where(CAM[2] + tw * d[..., 2] <= J["z_sill"], tw, ts)
    t = np.where(floor, tf, tp)
    P = CAM + t[..., None] * d
    ang = np.degrees(np.arctan2(P[..., 1], P[..., 0])) % 360
    rad = np.hypot(P[..., 0], P[..., 1])
    region = (para | (floor & (rad > J["r_kerb"]))) & (ang > A_FROM) & (ang < 270)
    Q = P * np.array([-1.0, 1.0, 1.0])  # the point that mirrors it
    L = (Q - CAM) @ INV[:3, :3].T
    with np.errstate(divide="ignore", invalid="ignore"):
        sx = (0.5 + K * L[..., 0] / -L[..., 2]) * w - 0.5
        sy = (1 - (0.5 + K * asp * L[..., 1] / -L[..., 2])) * h - 0.5
    ok = region & np.isfinite(sx) & np.isfinite(sy) & (sx >= 0) & (sx <= w - 1) & (sy >= 0) & (sy <= h - 1)
    ix, iy = np.clip(np.nan_to_num(sx), 0, w - 1).round().astype(int), np.clip(np.nan_to_num(sy), 0, h - 1).round().astype(int)
    ok &= np.where(floor, floor[iy, ix], para[iy, ix])  # and it is the same surface there, in plain sight
    # a point whose mirror is hidden or out of the picture reads where its nearest neighbour with a mirror reads
    idx = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True)
    sx, sy = np.where(ok, sx, sx[idx[0], idx[1]]), np.where(ok, sy, sy[idx[0], idx[1]])
    wt = region * np.clip((ang - A_FROM) / (A_FULL - A_FROM), 0, 1)
    wt = np.minimum(ndimage.gaussian_filter(wt.astype(np.float32), 1.5), ndimage.binary_dilation(region, iterations=2))
    return sx, sy, wt.astype(np.float32), region, ok


def even(src, out, sheet=None):
    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    h, w = im.shape[:2]
    sx, sy, wt, region, ok = plan(w, h)
    got = np.stack([ndimage.map_coordinates(im[..., c], [sy, sx], order=1, mode="nearest") for c in range(3)], -1)
    res = im * (1 - wt[..., None]) + got * wt[..., None]
    Image.fromarray(res.round().clip(0, 255).astype(np.uint8)).save(out)
    print(f"{Path(out).name}: {region.mean() * 100:.1f} % of the picture changed; {100 * (region & ~ok).sum() / max(region.sum(), 1):.1f} % of that read from a neighbour's mirror")
    if sheet:
        show = im.copy()
        show[region] = show[region] * 0.5 + np.array([0, 255, 0]) * 0.5
        show[region & ~ok] = show[region & ~ok] * 0.5 + np.array([255, 0, 0]) * 0.5
        tiles = [Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).resize((1200, round(1200 * h / w)), Image.LANCZOS) for a in (im, res, show)]
        s = Image.new("RGB", (1200, sum(t.height for t in tiles)))
        y = 0
        for t in tiles:
            s.paste(t, (0, y))
            y += t.height
        s.save(sheet, quality=88)


if __name__ == "__main__":
    a = sys.argv[1:]
    even(ROOT / a[0], ROOT / a[1], ROOT / "review/m4/towertop_even.jpg")
    if len(a) > 3:
        even(ROOT / a[2], ROOT / a[3])
