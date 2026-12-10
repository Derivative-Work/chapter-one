"""The poses of one figure's walk as flat cards that can be swapped in place (human interventions 32, 33; decisions
32, 33).

Each pose is a cut-out (scripts/cutouts.py with crop=0) of scripts/walk_collage.py's composed picture: the take's own
body with its arms swung, over legs repainted in that pose. All of a gait's poses are in the take's own frame, so they
are in register as they come; here they are cleaned (the pale ground shut in between two legs taken out; with rim=1
the paper rim some takes paint round the figure taken off), cut to one box, and written with the numbers a set needs
to walk them: where in the card the ground under the hip is in each pose, and how far the hip goes forward and up to
a footfall. A card stood on that ground point and moved on by one n-th of two footfalls' advance at each change of
pose keeps its standing foot planted (world_common.walker).
Writes assets/gen/cutouts/<fig>_<gait><0..n-1>.png, <fig>_<gait>.json and review/m4/<fig>_<gait>.jpg: the poses side
by side with the ground line, and below them the poses as walked, each moved on by its share of a step, so that a
foot that slides or leaves the ground shows.
Usage: .venv/bin/python -I scripts/walk_cycle.py <fig> <gait> [rim=1] [hole=250]
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

fig, gait = sys.argv[1], sys.argv[2]
kv = dict(a.split("=", 1) for a in sys.argv[3:])
HOLE, RIM, PAD = int(kv.get("hole", 250)), kv.get("rim") == "1", 24
num = json.loads(subprocess.run([sys.executable, "-I", "scripts/walk_collage.py", "meta", fig, gait], capture_output=True, text=True, check=True).stdout)
n = num["poses"]


def punch(a):
    """The pale ground shut in between two legs (the cut-out keeps what the flood from the edges cannot reach): pale,
    unsaturated patches of some size lying wholly in the lowest four tenths of the figure are made transparent."""
    ys = np.where(a[..., 3] > 127)[0]
    line = int(ys.min() + 0.6 * (ys.max() - ys.min()))
    rgb = a[..., :3].astype(int)
    pale = (rgb.min(-1) > 170) & (rgb.max(-1) - rgb.min(-1) < 30) & (a[..., 3] > 127)
    lab, m = ndimage.label(pale)
    for k in range(1, m + 1):
        yy = np.where(lab == k)[0]
        if yy.min() > line and yy.size > HOLE:
            a[..., 3] = np.where(ndimage.binary_dilation(lab == k, iterations=3), 0, a[..., 3])
    return a


def derim(a, reach=7):
    """The rim of pale warm paper round the figure (the take paints it as a paper cut-out): from the transparent
    ground inwards, as far as `reach` pixels, what is of the rim's colour (cream to tan: warm, and green nearly as
    strong as red, which a hand's orange is not) is made transparent."""
    rgb = a[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    out = ndimage.binary_dilation(a[..., 3] < 128, iterations=2)
    rim = (r - b > 20) & (g > 0.76 * r) & (r > 85)
    near = ndimage.distance_transform_edt(~out) <= reach
    gone = ndimage.binary_propagation(out, mask=out | (rim & near))
    keep = ndimage.binary_opening(~gone, iterations=2)
    lab, m = ndimage.label(keep)
    keep = lab == 1 + int(np.argmax(ndimage.sum(keep, lab, range(1, m + 1))))
    a[..., 3] = np.minimum(a[..., 3], (ndimage.gaussian_filter(ndimage.binary_erosion(keep).astype(np.float32), 0.9) * 255).astype(np.uint8))
    return a


ims = []
for k in range(n):
    a = np.asarray(Image.open(f"assets/gen/cutouts/{fig}_{gait}{k}_cut.png").convert("RGBA")).copy()
    a = punch(a)
    if RIM:
        a = derim(a)
    ims.append(a)
alpha = np.max([a[..., 3] for a in ims], axis=0) > 8
ys, xs = np.where(alpha)
x0, y0 = max(0, xs.min() - PAD), max(0, ys.min() - PAD)
x1, y1 = min(alpha.shape[1], xs.max() + PAD), min(alpha.shape[0], max(ys.max(), int(max(num["ground_y"]))) + PAD)
W, H = x1 - x0, y1 - y0
cards = []
for k, a in enumerate(ims):
    im = Image.fromarray(a[y0:y1, x0:x1], "RGBA")
    dest = Path("assets/gen/cutouts") / f"{fig}_{gait}{k}.png"
    im.save(dest)
    cards.append(im)
    soles = np.where(a[..., 3] > 127)[0].max()
    print(dest, im.size, f"lowest sole {soles - num['ground_y'][k]:+.0f} px from the ground under the hip")
meta = {"_doc": "scripts/walk_cycle.py: the poses of one walk in register on one canvas; pose 0 is a footfall (the near foot "
                "landing), pose n/2 the other. origin_x, ground_y[k]: the ground under the hip in pose k, in the canvas's pixels "
                "from its left and top. advance_px, rise_px: what the hip gains to a footfall; plant_px: how far ahead of the hip "
                "the landing sole's middle is. height_ratio: the canvas's height over the take's own cut-out's, to multiply the "
                "card height that cut-out was given.",
        "poses": [f"assets/gen/cutouts/{fig}_{gait}{k}.png" for k in range(n)], "canvas": [int(W), int(H)],
        "origin_x": int(num["hip"][0] - x0), "ground_y": [g - int(y0) for g in num["ground_y"]],
        "advance_px": num["advance_px"], "rise_px": num["rise_px"], "plant_px": num["plant_px"],
        "height_ratio": H / Image.open(f"assets/gen/cutouts/{fig}.png").size[1]}
Path(f"assets/gen/cutouts/{fig}_{gait}.json").write_text(json.dumps(meta, indent=1) + "\n")

# the sheet: the poses in a row, then as walked
z = 0.42
cw, ch = int(W * z), int(H * z)
adv, rise = num["advance_px"] * 2 / n * z, num["rise_px"] * 2 / n * z
span = int(cw + adv * (2 * n)) + 40
top = int(rise * 2 * n) + 20
sheet = Image.new("RGB", (max(cw * n, span), ch + top + ch + 30), (58, 44, 92))
d = ImageDraw.Draw(sheet)
small = [c.resize((cw, ch), Image.LANCZOS) for c in cards]
for k, c in enumerate(small):
    sheet.paste(c, (k * cw, 0), c)
    gy = meta["ground_y"][k] * z
    d.line([(k * cw + 6, gy), ((k + 1) * cw - 6, gy)], fill=(255, 210, 120), width=1)
for i in range(2 * n + 1):  # two full rounds, each pose over the one before
    k = i % n
    x, y = 20 + adv * i, ch + 10 + top - rise * i
    c = small[k].copy()
    if i % (n // 2):  # the footfalls whole, the poses between them half through
        c.putalpha(Image.fromarray((np.asarray(c)[..., 3] * 0.35).astype(np.uint8)))
    sheet.paste(c, (int(x), int(y - (meta["ground_y"][k] * z - ch))), c)
Path("review/m4").mkdir(parents=True, exist_ok=True)
sheet.save(f"review/m4/{fig}_{gait}.jpg", quality=90)
print(f"review/m4/{fig}_{gait}.jpg")
