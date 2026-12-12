"""The printed faces of the sleeves in the library's bin (shots 1, 2), made by code: every sleeve invented, no words.

  the album's own front: the approved cover as it is, with the sticker that carries the disclosure (the words are
    config/sleeve.json sticker.lines, human interventions 52; nothing else is lettered on the front)
  the other sleeves: the paint model's invented sleeves where there are any (assets/gen/stills/bin_sleeve_<n>/, stage
    props2) and plain printed designs drawn here (bands, rings, a sun, checks, a horizon) in faded inks
  every front gets ring wear (the record's edge rubbed through), scuffed corners and a blank call-number sticker
  one back for all: bare cream board, two empty ruled panels (no words)
Seed m4_objects. Usage: .venv/bin/python -I scripts/sleeve_art.py [count=24]
  -> assets/gen/code/sleeves/front_00.png ..., album_front.png, back.png, review/m4/sleeves.jpg
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KV = dict(a.split("=") for a in sys.argv[1:])
COUNT = int(KV.get("count", 24))
rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_objects"])
SLEEVE = json.load(open("config/sleeve.json"))
PICKS = json.load(open("config/picks.json"))["stills"]
S = 1024
OUT = Path("assets/gen/code/sleeves")
OUT.mkdir(parents=True, exist_ok=True)
INKS = [(196, 92, 44), (214, 168, 62), (64, 92, 120), (120, 46, 52), (62, 110, 92), (232, 222, 196), (48, 44, 70), (188, 120, 96), (150, 160, 120), (90, 70, 56)]
typed = lambda px: ImageFont.truetype("remotion/public/fonts/CourierPrime-Bold.ttf", px)


def design(k):
    a, b, c = (INKS[i] for i in rng.choice(len(INKS), 3, replace=False))
    im = Image.new("RGB", (S, S), a)
    d = ImageDraw.Draw(im)
    kind = k % 6
    if kind == 0:  # bands
        n = int(rng.integers(4, 9))
        for i in range(n):
            if i % 2:
                d.rectangle((0, S * i / n, S, S * (i + 1) / n), fill=b)
    elif kind == 1:  # rings
        cx, cy = S * rng.uniform(0.35, 0.65), S * rng.uniform(0.35, 0.65)
        for i, r in enumerate(range(int(S * 0.46), 20, -int(S * 0.07))):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(b, c, a)[i % 3])
    elif kind == 2:  # a sun over a horizon
        d.rectangle((0, S * 0.62, S, S), fill=c)
        r = S * rng.uniform(0.16, 0.26)
        d.ellipse((S / 2 - r, S * 0.62 - r, S / 2 + r, S * 0.62 + r), fill=b)
        d.rectangle((0, S * 0.62, S, S), fill=c)
    elif kind == 3:  # checks
        n = int(rng.integers(3, 6))
        for i in range(n):
            for j in range(n):
                if (i + j) % 2:
                    d.rectangle((S * i / n, S * j / n, S * (i + 1) / n, S * (j + 1) / n), fill=b)
    elif kind == 4:  # a slanted block
        t = S * rng.uniform(0.2, 0.5)
        d.polygon([(0, t), (S, t - S * 0.25), (S, t + S * 0.2), (0, t + S * 0.45)], fill=b)
        d.polygon([(0, t + S * 0.5), (S, t + S * 0.25), (S, t + S * 0.32), (0, t + S * 0.57)], fill=c)
    else:  # one plain colour with a small square
        q = S * 0.18
        x, y = S * rng.uniform(0.2, 0.6), S * rng.uniform(0.2, 0.6)
        d.rectangle((x, y, x + q, y + q), fill=b)
    return im


def worn(im, sticker=None, wear=1.0, label=(150, 118, 27, 33)):
    """Ring wear, scuffed corners and edges, a little fading, a sticker (blank, or typed lines; label: its width,
    height, type size and line step)."""
    im = im.convert("RGB").resize((S, S), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a = a * 0.9 + 255 * 0.06  # faded
    yy, xx = np.mgrid[:S, :S]
    r = np.hypot(xx - S / 2 + rng.uniform(-8, 8), yy - S / 2 + rng.uniform(-8, 8))
    noise = np.asarray(Image.fromarray((rng.random((S // 8, S // 8)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)).astype(np.float32) / 255
    ring = np.exp(-((r - S * 0.462) / (S * 0.012)) ** 2) * (0.25 + 0.75 * noise) * 0.5 * wear
    edge = np.minimum(np.minimum(xx, S - 1 - xx), np.minimum(yy, S - 1 - yy))
    corner = np.exp(-np.minimum(np.minimum(np.hypot(xx, yy), np.hypot(S - xx, yy)), np.minimum(np.hypot(xx, S - yy), np.hypot(S - xx, S - yy))) / 22.0)
    scuff = np.clip(np.exp(-edge / 5.0) * (0.3 + 0.7 * noise) * 0.7 + corner * 0.8, 0, 1) * wear
    rub = np.clip(ring + scuff, 0, 0.9)[..., None]
    a = a * (1 - rub) + np.array([236, 228, 208], np.float32) * rub
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if sticker is not None:
        w, h, fs, step = label
        x, y = S - w - 46, 46
        lab = Image.new("RGB", (w, h), (244, 240, 226))
        d = ImageDraw.Draw(lab)
        d.rectangle((0, 0, w - 1, h - 1), outline=(150, 140, 120))
        f = typed(fs)
        for i, line in enumerate(sticker):
            d.text(((w - d.textlength(line, font=f)) / 2, (h - step * len(sticker)) / 2 + 3 + i * step), line, font=f, fill=(40, 36, 34))
        lab = lab.rotate(float(rng.uniform(-2.5, 2.5)), expand=True, fillcolor=None, resample=Image.BICUBIC)
        mask = Image.new("L", (w, h), 255).rotate(0, expand=True)
        im.paste(lab, (x, y), lab.convert("L").point(lambda v: 255 if v > 8 else 0))
    return im


painted = sorted(Path("assets/gen/stills").glob("bin_sleeve_*/*.png"))
fronts = []
for k in range(COUNT):
    src = Image.open(painted[k // 3]) if k % 3 == 0 and k // 3 < len(painted) else design(k)  # a painted sleeve in every third place, as far as they go
    im = worn(src, sticker=[] if rng.random() < 0.8 else None, wear=float(rng.uniform(0.5, 1.2)))
    im.save(OUT / f"front_{k:02d}.png")
    fronts.append(im)
cover = Image.open(f"assets/gen/stills/concept_cover/{PICKS['concept_cover']}.png")
# the album's sticker carries the disclosure (human interventions 52), larger than a call-number sticker to hold it
album = worn(cover, sticker=SLEEVE["sticker"]["lines"], wear=0.55, label=(286, 132, 24, 36))
album.save(OUT / "album_front.png")
back = Image.new("RGB", (S, S), (226, 216, 192))
d = ImageDraw.Draw(back)
for x0, x1 in ((70, 480), (544, 954)):
    d.rectangle((x0, 90, x1, 934), outline=(170, 158, 132), width=3)
    for y in range(150, 900, 46):
        d.line((x0 + 26, y, x1 - 26, y), fill=(196, 186, 160), width=2)
back = worn(back, wear=0.8)
back.save(OUT / "back.png")
sheet = Image.new("RGB", (9 * 260 + 10, 3 * 260 + 10), (30, 30, 34))
for i, im in enumerate([album, back] + fronts[:25]):
    sheet.paste(im.resize((250, 250), Image.LANCZOS), (10 + (i % 9) * 260, 10 + (i // 9) * 260))
sheet.save("review/m4/sleeves.jpg", quality=90)
print(COUNT, "fronts,", len(painted), "painted on hand; album sticker", SLEEVE["sticker"]["lines"])
