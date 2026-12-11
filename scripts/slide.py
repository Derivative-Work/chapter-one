"""The slide of shot 47, made by code: the book's cover and the words beside it (brief: "a giant slide of the book's
cover reading INSPIRED BY A CLASSIC"; no painted text: every word on screen comes from code).

The words are config/sleeve.json's `slide_47`; the book's title is its `album` (the suite is "based on" the book of
that name). The cover is the lectern book's own plain dark red (blender/set_library.py) with a gilt rule, drawn here
flat. There is no field: the picture is ink alone on a clear ground (alpha), so the painted cloth is the slide's
field and no rectangle shows on it, whatever the cloth's own outline (human interventions 35: a warm field showed as
a rectangle out of line with the cloth). The title is large and pale on the dark cover, to read from the back of the
room. Fonts: the edit's own (remotion/public/fonts). The set lays the ink over the painted cloth
(blender/set_towertop.py slide=).
Usage: .venv/bin/python -I scripts/slide.py   -> assets/gen/code/slide_47.png, review/m4/slide_47.jpg
       .venv/bin/python -I scripts/slide.py strike   -> assets/gen/code/slide_48.png, review/m4/slide_48.jpg: the same with the
       title's first word struck out in vermilion paint (human interventions 37), for shots 48, 49 and 54
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SLEEVE = json.load(open("config/sleeve.json"))
FIT = json.load(open("config/towertop_fit.json"))["slide"]
W = 1600
H = round(W * FIT["h"] / FIT["w"])
FONTS = Path("remotion/public/fonts")
uncial = lambda px: ImageFont.truetype(str(FONTS / "UncialAntiqua-Regular.ttf"), px)
serif = lambda px: ImageFont.truetype(str(FONTS / "OldStandard-Bold.ttf"), px)
INDIGO, GILT, RED, PALE = (30, 26, 70), (214, 176, 92), (84, 18, 16), (250, 236, 196)
import sys

STRIKE = "strike" in sys.argv[1:]  # the title's first word struck out: assets/gen/code/slide_48.png (shots 48, 49, 54)
NAME = "slide_48" if STRIKE else "slide_47"
SAFE = 0.07  # the cloth's edges are not straight: nothing is drawn nearer the picture's edge than this part of its width


def wrap(words, font, width, d):
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=font) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


im = Image.new("RGBA", (W, H), (255, 255, 255, 0))

# the book's cover
bh = round(H * 0.8)
bw = round(bh / 1.36)
bx, by = round(W * SAFE), (H - bh) // 2
shadow = Image.new("L", (W, H), 0)
ImageDraw.Draw(shadow).rectangle((bx + 14, by + 18, bx + bw + 14, by + bh + 18), fill=120)
im.paste((60, 36, 20, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))
im.putalpha(shadow.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(im)
d.rectangle((bx, by, bx + bw, by + bh), fill=RED + (255,))
d.rectangle((bx, by, bx + round(bw * 0.06), by + bh), fill=tuple(int(c * 0.72) for c in RED) + (255,))  # the spine's side
inset = round(bw * 0.09)
d.rectangle((bx + inset, by + round(inset * 0.8), bx + bw - round(inset * 0.6), by + bh - round(inset * 0.8)), outline=GILT + (255,), width=5)
tw = bw - inset - round(inset * 0.6) - 56
size = 200
while True:  # the title as large as its longest word allows, a word or two to a line
    f = uncial(size)
    lines = wrap(SLEEVE["album"].split(), f, tw, d)
    if max(d.textlength(l_, font=f) for l_ in lines) <= tw and len(lines) * size * 1.16 < bh * 0.78:
        break
    size -= 2
cx = bx + inset + (bw - inset - round(inset * 0.6)) / 2
ty = by + (bh - len(lines) * size * 1.16) / 2 - size * 0.1
first_box = None
for l_ in lines:
    d.text((cx - d.textlength(l_, font=f) / 2, ty), l_, font=f, fill=PALE + (255,), stroke_width=2, stroke_fill=PALE + (255,))
    if first_box is None:
        first_box = d.textbbox((cx - d.textlength(l_, font=f) / 2, ty), l_, font=f)
    ty += size * 1.16
title_px = size

if STRIKE:
    # The title's first word struck out by hand (human interventions 37: "visibly cross out the 'don't'"): two passes
    # of a loaded brush in vermilion, wider than the word, thin enough that the word still reads under them. The
    # passes' wobble comes from config/seeds.json slide_strike.
    rng = np.random.default_rng(json.load(open("config/seeds.json"))["slide_strike"])
    assert lines[0].lower().startswith("don"), lines
    x0_, y0_, x1_, y1_ = first_box
    SS = 3
    ink = Image.new("L", (W * SS, H * SS), 0)
    di = ImageDraw.Draw(ink)
    hgt = y1_ - y0_
    for tilt, thick, dy in ((-0.07, 0.2, 0.17), (0.06, 0.13, 0.13)):  # through the middle of the small letters: the box's top is the capital's flourish
        xa, xb = x0_ - 0.13 * (x1_ - x0_), x1_ + 0.13 * (x1_ - x0_)
        ym = (y0_ + y1_) / 2 + dy * hgt
        n = 60
        xs = np.linspace(xa, xb, n)
        wob = np.cumsum(rng.normal(0, 1, n)); wob = (wob - np.linspace(wob[0], wob[-1], n)) * hgt * 0.006
        mid = ym + tilt * (xs - (xa + xb) / 2) + wob
        u = np.linspace(0, 1, n)
        half = hgt * thick / 2 * (0.55 + 0.45 * np.sin(np.pi * u) ** 0.5) * (1 + 0.12 * rng.normal(0, 1, n).cumsum() / np.sqrt(n))
        pts = [(x * SS, (m - h_) * SS) for x, m, h_ in zip(xs, mid, half)] + [(x * SS, (m + h_) * SS) for x, m, h_ in zip(xs[::-1], mid[::-1], half[::-1])]
        di.polygon(pts, fill=255)
        for _ in range(4):  # the bristles' dry streaks at the stroke's tail
            sy = rng.uniform(-0.8, 0.8)
            xs0 = xa + (xb - xa) * rng.uniform(0.62, 0.8)
            di.line([(xs0 * SS, (ym + tilt * (xs0 - (xa + xb) / 2) + sy * hgt * thick / 2) * SS), ((xb + 6) * SS, (ym + tilt * (xb - (xa + xb) / 2) + sy * hgt * thick / 2) * SS)], fill=0, width=max(2, int(hgt * 0.012 * SS)))
    ink = ink.filter(ImageFilter.GaussianBlur(SS * 0.8)).resize((W, H), Image.LANCZOS)
    dark = Image.new("L", (W, H), 0)
    dark.paste(ink, (4, 5))
    im.paste((40, 6, 6, 255), (0, 0), Image.eval(dark.filter(ImageFilter.GaussianBlur(3)), lambda v: int(v * 0.55)))  # its shadow edge on the cover
    im.paste((232, 78, 30, 255), (0, 0), ink)
    d = ImageDraw.Draw(im)

# the words
x0 = bx + bw + round(W * 0.06)
room = W - x0 - round(W * SAFE)
size = 190
while True:
    f = serif(size)
    lines = wrap(SLEEVE["slide_47"].split(), f, room, d)
    if max(d.textlength(l_, font=f) for l_ in lines) <= room and len(lines) * size * 1.08 < H * 0.72:
        break
    size -= 4
ty = (H - len(lines) * size * 1.08) / 2 - size * 0.12
for l_ in lines:
    d.text((x0, ty), l_, font=f, fill=INDIGO + (255,))
    ty += size * 1.08

dest = Path(f"assets/gen/code/{NAME}.png")
dest.parent.mkdir(parents=True, exist_ok=True)
a_ = np.asarray(im, np.float32)
a_[..., :3] = 255 + (a_[..., :3] - 255) * a_[..., 3:] / 255  # each colour laid over white by its own cover: a half-covered pixel tints the cloth half as much
Image.fromarray(a_.astype(np.uint8), "RGBA").save(dest)
Path("review/m4").mkdir(parents=True, exist_ok=True)
check = Image.new("RGB", (W, H), (236, 226, 204))  # on a cloth-coloured ground, as the set shows it
check.paste(im, (0, 0), im)
check.save(f"review/m4/{NAME}.jpg", quality=92)
print(dest, im.size, "words:", lines, "| title:", SLEEVE["album"], f"at {title_px} px")
