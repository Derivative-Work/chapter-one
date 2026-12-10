"""The vault's gold fitted to its picked repaint where it meets the pillars (human interventions 30).

The heaps were read off the repaint's gold line against the walls; against the pillars they stood higher than painted,
so the paint of each pillar's foot landed on the heap in front of it and moved with the gold as a stone-coloured mound.
For every pillar this reads, column by column down its two faces that the key camera sees, the row where the painted
stone gives way to painted gold, turns that row into a height on the face, and fits the difference from the built heap
as a plane round the pillar. blender/set_vault.py adds each plane to the heap, fading out with distance from its pillar.

Usage: .venv/bin/python -I scripts/fit_heap.py [repaint.png] [out.jpg]
Writes config/vault_fit.json and a picture of the painted and built lines (review/m4/vault_heap_fit.jpg).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PAINT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "assets/gen/stills/repaint_vault/repaint_vault_s1108.png"
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "review/m4/vault_heap_fit.jpg"

# the set's numbers (blender/set_vault.py): the key camera looks level down +y
CAM_Y, CAM_Z, LENS = -3.4, 1.5, 17
PILLARS = {"-1_0": (-3.40, 0.69, 0.47), "1_0": (3.40, 0.69, 0.47), "-1_1": (-2.97, 3.24, 0.38), "1_1": (3.22, 3.24, 0.38)}  # x, y, side
REACH = (0.45, 1.1)  # the plane holds within 0.45 m of the pillar's middle and fades out over the next 1.1 m


def heap0(x, y):
    """The heap as built before this fit (set_vault.heap without its pillar terms)."""
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    back = 1.25 * sm((ax - 1.2) / 1.7)
    toward = sm((y + 1.2) / 3.6)
    ripple = 0.04 * np.sin(x * 3.1 + y * 1.7) * np.cos(y * 2.3 - x * 0.9) * sm((ax - 1.2) / 1.0)
    return back * toward + 0.25 * sm((ax - 1.0) / 1.5) * (1 - toward) + ripple


im = Image.open(PAINT).convert("RGB")
a = np.asarray(im, np.float32) / 255
hh, ww = a.shape[:2]
f = LENS / 36 * ww
# lit gold has a fifth as much blue as red; stone under the lantern, warm as it is, half as much or more
gold = (a[..., 0] > 0.35) & (a[..., 2] < 0.36 * a[..., 0]) & (a[..., 1] < 0.95 * a[..., 0])
px = lambda x, y, z: (ww / 2 + f * x / (y - CAM_Y), hh / 2 - f * (z - CAM_Z) / (y - CAM_Y))

fit, draw = {}, ImageDraw.Draw(im)
for name, (xp, yp, PS) in PILLARS.items():
    sx = -1 if xp < 0 else 1
    xin, yf = xp - sx * PS / 2, yp - PS / 2  # the face toward the path; the face toward the camera
    targets = []
    u0, u1 = sorted((px(xp + sx * PS / 2, yf, 0)[0], px(xin, yp + PS / 2, 0)[0]))
    for u in range(int(u0) + 6, int(u1) - 5, 2):  # clear of the edges: the painted pillar is not the built one to the pixel
        x = (u + 0.5 - ww / 2) * (yf - CAM_Y) / f  # on the front face?
        if abs(x - xp) <= PS / 2:
            y = yf
        else:  # on the face toward the path
            x, y = xin, CAM_Y + f * xin / (u + 0.5 - ww / 2)
        d = y - CAM_Y
        v_mid, v_floor = int(hh / 2 + f * 0.2 / d), min(hh - 9, int(hh / 2 + f * CAM_Z / d))
        col = gold[:, u]
        vb = next((v for v in range(v_mid, v_floor) if col[v:v + 9].mean() >= 0.75), None)
        z = 0.0 if vb is None else CAM_Z - (vb - hh / 2) * d / f
        targets.append((x, y, z, u, v_floor if vb is None else vb))
    t = np.array(targets)
    diff = t[:, 2] - heap0(t[:, 0], t[:, 1])
    A = np.stack([np.ones(len(t)), t[:, 0] - xp, t[:, 1] - yp], 1)
    # the two faces give a line of points bent round one corner: enough for a plane, held gently toward level
    ok = np.ones(len(t), bool)
    for _ in range(4):  # drop the columns that read something else (an edge, a coin's highlight), and fit again
        coef = np.linalg.lstsq(np.vstack([A[ok], 0.15 * np.eye(3)[1:]]), np.r_[diff[ok], 0, 0], rcond=None)[0]
        res = diff - A @ coef
        ok = np.abs(res) < max(0.08, 2 * np.median(np.abs(res)))
    coef[1:] = np.clip(coef[1:], -1, 1)
    res = (diff - A @ coef)[ok]
    targets = [t_ for t_, k in zip(targets, ok) if k]
    t = t[ok]
    fit[name] = {"a": round(float(coef[0]), 3), "bx": round(float(coef[1]), 3), "by": round(float(coef[2]), 3)}
    print(f"pillar {name}: painted foot at {t[:, 2].min():.2f} to {t[:, 2].max():.2f} m, the built heap there {heap0(t[:, 0], t[:, 1]).min():.2f} to "
          f"{heap0(t[:, 0], t[:, 1]).max():.2f} m; plane {fit[name]}, {np.sqrt((res ** 2).mean()):.3f} m rms left")
    draw.line([(u, v) for _x, _y, _z, u, v in targets], fill=(0, 255, 255), width=2)  # the painted line
    draw.line([px(x, y, heap0(np.float64(x), np.float64(y))) for x, y, _z, _u, _v in targets], fill=(255, 0, 0), width=2)  # as built before
    draw.line([px(x, y, z - r) for (x, y, z, _u, _v), r in zip(targets, res)], fill=(255, 255, 0), width=2)  # fitted

json.dump({"_note": "scripts/fit_heap.py: per pillar, a plane added to the heap's height (a + bx (x - xp) + by (y - yp)), full within reach[0] m of the pillar and faded out over reach[1] m",
           "paint": str(PAINT.relative_to(ROOT)), "reach": REACH, "pillars": fit}, open(ROOT / "config/vault_fit.json", "w"), indent=1)
OUT.parent.mkdir(parents=True, exist_ok=True)
im.save(OUT, quality=90)
print("config/vault_fit.json;", OUT.relative_to(ROOT), "(cyan: the painted foot line; red: the heap as first built; yellow: fitted)")
