"""The poses of one figure's walk, brought to one scale and one canvas so that flat cards can be swapped in place
(human interventions 32; decisions 32).

Each pose is a cut-out (scripts/cutouts.py) of a separate painting, so its figure comes at its own size and place. The
first cut-out, the figure's picked walking take, sets the size: poses 1 and 3 are the strides (both feet down, legs
apart) and are scaled to its height from hood to sole; poses 2 and 4 are the passing poses (one leg straight under the
body) and come out `rise` taller, as a walker stands taller between footfalls. All four are set on one canvas with the
soles on one line and the hood's centre on the canvas's centre line, which is where the card's centre goes.
Writes assets/gen/cutouts/<name>_walk<1..n>.png, <name>_walk.json (the files and the card's height relative to the
first cut-out's) and a sheet review/m4/<name>_walk.jpg: the poses side by side, then laid over each other.
Usage: .venv/bin/python -I scripts/walk_cycle.py <name> <cutout> <cutout> ... [rise=0.03] [scale=1,1,1,1] [natural=1] [like=<cutout>] [hole=250]
       scale: a correction to each pose's size, for a take whose figure is painted stockier or slighter than the first
       natural=1: the poses are already at one scale (scripts/walk_collage.py: one body, the legs repainted) and are
       only set on one canvas, soles on one line; a pose standing on a straight leg is then taller by its own drawing
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

name = sys.argv[1]
files = [a for a in sys.argv[2:] if "=" not in a]
kv = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
RISE, PAD = float(kv.get("rise", 0.03)), 24
SCALE = [float(v) for v in kv["scale"].split(",")] if "scale" in kv else [1.0] * len(files)
NATURAL, HOLE = kv.get("natural") == "1", int(kv.get("hole", 250))


def measure(im):
    al = np.asarray(im)[..., 3] > 127
    ys, xs = np.where(al)
    top, bot = ys.min(), ys.max() + 1
    head = al[top:top + int(0.15 * (bot - top))]
    hx = np.where(head)[1]
    return top, bot, xs.min(), xs.max() + 1, float(hx.mean()), int(hx.max() - hx.min())


def punch(im):
    """The pale ground shut in between two legs (the cut-out keeps what the flood from the edges cannot reach): pale,
    unsaturated patches of some size lying wholly in the lowest three tenths of the figure are made transparent."""
    a = np.asarray(im).copy()
    ys = np.where(a[..., 3] > 127)[0]
    line = int(ys.min() + 0.7 * (ys.max() - ys.min()))
    rgb = a[..., :3].astype(int)
    pale = (rgb.min(-1) > 170) & (rgb.max(-1) - rgb.min(-1) < 30) & (a[..., 3] > 127)
    lab, n = ndimage.label(pale)
    for k in range(1, n + 1):
        yy = np.where(lab == k)[0]
        if yy.min() > line and yy.size > HOLE:
            hole = ndimage.binary_dilation(lab == k, iterations=3)
            a[..., 3] = np.where(hole, 0, a[..., 3])
    a[..., 3] = (ndimage.gaussian_filter(a[..., 3].astype(np.float32), 0.8)).astype(np.uint8) * (a[..., 3] > 0)
    return Image.fromarray(a, "RGBA")


poses, first_h = [], None
for i, f in enumerate(files):
    im = punch(Image.open(f).convert("RGBA"))
    top, bot, left, right, hx, hood = measure(im)
    if first_h is None:
        first_h, first_canvas = bot - top, im.size[1]
    want = (bot - top if NATURAL else first_h * (1 + RISE * (i % 2))) * SCALE[i]
    s = want / (bot - top)
    pm = np.asarray(im).astype(np.float32) / 255  # resized premultiplied: no pale fringe from the cut-away ground
    pm[..., :3] *= pm[..., 3:]
    size = (round(im.size[0] * s), round(im.size[1] * s))
    big = np.stack([np.asarray(Image.fromarray(pm[..., c]).resize(size, Image.LANCZOS)) for c in range(4)], -1)
    big[..., :3] /= np.maximum(big[..., 3:], 1e-4)
    im = Image.fromarray((np.clip(big, 0, 1) * 255).round().astype(np.uint8), "RGBA")
    top, bot, left, right, hx, hood2 = measure(im)
    poses.append((im, top, bot, left, right, hx))
    print(f"pose {i + 1}: {Path(f).name}, x{s:.3f}, figure {bot - top} px tall, hood {hood2} px wide")

half = max(max(hx - left, right - hx) for _, _, _, left, right, hx in poses)
tall = max(bot - top for _, top, bot, *_ in poses)
W, H = int(2 * half) + 2 * PAD, tall + 2 * PAD
out = []
for i, (im, top, bot, left, right, hx) in enumerate(poses):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, (round(W / 2 - hx), H - PAD - bot))
    dest = Path("assets/gen/cutouts") / f"{name}_walk{i + 1}.png"
    canvas.save(dest)
    out.append(canvas)
    print(dest, canvas.size)
meta = {"_doc": "scripts/walk_cycle.py: the poses of one walk on one canvas. poses 1, 3: strides (shown on the pulse); "
                "2, 4: passing (between pulses). height_ratio: the canvas's height over the first cut-out's (or over `like`'s, "
                "a cut-out at the same scale), to multiply the card height that cut-out was given.",
        "poses": [f"assets/gen/cutouts/{name}_walk{i + 1}.png" for i in range(len(out))],
        "height_ratio": H / (Image.open(kv["like"]).size[1] if "like" in kv else first_canvas), "sources": files,
        "rise": RISE, "scale": SCALE}
Path(f"assets/gen/cutouts/{name}_walk.json").write_text(json.dumps(meta, indent=1) + "\n")

ground = (58, 44, 92)
sheet = Image.new("RGB", (W * (len(out) + 1), H), ground)
for i, c in enumerate(out):
    sheet.paste(c, (i * W, 0), c)
    ghost = c.copy()
    ghost.putalpha(Image.fromarray((np.asarray(c)[..., 3] * 0.45).astype(np.uint8)))
    sheet.paste(ghost, (len(out) * W, 0), ghost)
sheet.thumbnail((2400, 2400))
Path("review/m4").mkdir(parents=True, exist_ok=True)
sheet.save(f"review/m4/{name}_walk.jpg", quality=90)
print(f"review/m4/{name}_walk.jpg")
