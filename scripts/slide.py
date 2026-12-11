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
       .venv/bin/python -I scripts/slide.py seq=108,113,117,122 n=128   -> assets/gen/code/slide_47seq/slide_0001.png on,
       review/m4/slide_47seq.jpg: a picture for each frame of shot 47, the strike drawn pass by pass (the first from
       frame 108 to 113, the second from 117 to 122: each on a pulse after "Inspired by a classic."; human
       interventions 40: "animate crossing out the 'don't' here"); the last frames are slide_48's picture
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
SEQ = next((a_.split("=", 1)[1] for a_ in sys.argv[1:] if a_.startswith("seq=")), None)
SEQ_N = int(next((a_.split("=", 1)[1] for a_ in sys.argv[1:] if a_.startswith("n=")), 128))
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
title_px, title_lines = size, lines

def strike(im, prog=(1.0, 1.0)):
    """The title's first word struck out by hand (human interventions 37: "visibly cross out the 'don't'"): two passes
    of a loaded brush in vermilion, wider than the word, thin enough that the word still reads under them. The
    passes' wobble comes from config/seeds.json slide_strike. prog: how far along each pass the brush has come."""
    rng = np.random.default_rng(json.load(open("config/seeds.json"))["slide_strike"])
    assert title_lines[0].lower().startswith("don"), title_lines
    x0_, y0_, x1_, y1_ = first_box
    SS = 3
    ink = Image.new("L", (W * SS, H * SS), 0)
    di = ImageDraw.Draw(ink)
    hgt = y1_ - y0_
    for (tilt, thick, dy), pr in zip(((-0.07, 0.2, 0.17), (0.06, 0.13, 0.13)), prog):  # through the middle of the small letters: the box's top is the capital's flourish
        xa, xb = x0_ - 0.13 * (x1_ - x0_), x1_ + 0.13 * (x1_ - x0_)
        ym = (y0_ + y1_) / 2 + dy * hgt
        n = 60
        xs = np.linspace(xa, xb, n)
        wob = np.cumsum(rng.normal(0, 1, n)); wob = (wob - np.linspace(wob[0], wob[-1], n)) * hgt * 0.006
        mid = ym + tilt * (xs - (xa + xb) / 2) + wob
        u = np.linspace(0, 1, n)
        half = hgt * thick / 2 * (0.55 + 0.45 * np.sin(np.pi * u) ** 0.5) * (1 + 0.12 * rng.normal(0, 1, n).cumsum() / np.sqrt(n))
        m = n if pr >= 1 else int(round(pr * n))  # the points the brush has passed
        xe = xs[m - 1] if m else xa
        if m >= 2:
            pts = [(x * SS, (m_ - h_) * SS) for x, m_, h_ in zip(xs[:m], mid[:m], half[:m])] + [(x * SS, (m_ + h_) * SS) for x, m_, h_ in zip(xs[:m][::-1], mid[:m][::-1], half[:m][::-1])]
            di.polygon(pts, fill=255)
        for _ in range(4):  # the bristles' dry streaks at the stroke's tail
            sy = rng.uniform(-0.8, 0.8)
            xs0 = xa + (xb - xa) * rng.uniform(0.62, 0.8)
            if m >= 2 and xe > xs0:
                xt = xb + 6 if m == n else xe
                di.line([(xs0 * SS, (ym + tilt * (xs0 - (xa + xb) / 2) + sy * hgt * thick / 2) * SS), (xt * SS, (ym + tilt * (min(xt, xb) - (xa + xb) / 2) + sy * hgt * thick / 2) * SS)], fill=0, width=max(2, int(hgt * 0.012 * SS)))
    ink = ink.filter(ImageFilter.GaussianBlur(SS * 0.8)).resize((W, H), Image.LANCZOS)
    dark = Image.new("L", (W, H), 0)
    dark.paste(ink, (4, 5))
    im.paste((40, 6, 6, 255), (0, 0), Image.eval(dark.filter(ImageFilter.GaussianBlur(3)), lambda v: int(v * 0.55)))  # its shadow edge on the cover
    im.paste((232, 78, 30, 255), (0, 0), ink)


base = im.copy()  # the cover and its title, before any strike
if STRIKE:
    strike(im)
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
words_at, words, words_font = ty, lines, f


def finish(im):
    """The words laid on, and each colour laid over white by its own cover: a half-covered pixel tints the cloth half as much."""
    d_, y = ImageDraw.Draw(im), words_at
    for l_ in words:
        d_.text((x0, y), l_, font=words_font, fill=INDIGO + (255,))
        y += size * 1.08
    a_ = np.asarray(im, np.float32)
    a_[..., :3] = 255 + (a_[..., :3] - 255) * a_[..., 3:] / 255
    return Image.fromarray(a_.astype(np.uint8), "RGBA")


def on_cloth(im):  # on a cloth-coloured ground, as the set shows it
    check = Image.new("RGB", (W, H), (236, 226, 204))
    check.paste(im, (0, 0), im)
    return check


Path("review/m4").mkdir(parents=True, exist_ok=True)
if SEQ:
    a1, b1, a2, b2 = (int(v) for v in SEQ.split(","))
    ease = lambda t: min(max(t, 0.0), 1.0) ** 2 * (3 - 2 * min(max(t, 0.0), 1.0))
    out = Path("assets/gen/code/slide_47seq")
    out.mkdir(parents=True, exist_ok=True)
    shown, last = [], None
    for fr in range(1, SEQ_N + 1):
        pr = (ease((fr - a1 + 1) / (b1 - a1 + 1)), ease((fr - a2 + 1) / (b2 - a2 + 1)))
        if pr != last:  # a new picture only where the strike has moved on
            im_f = base.copy()
            if max(pr) > 0:
                strike(im_f, pr)
            pic, last = finish(im_f), pr
        pic.save(out / f"slide_{fr:04d}.png")
        if fr in (a1 - 1, (a1 + b1) // 2, b1, (a2 + b2) // 2, b2, SEQ_N):
            shown.append(on_cloth(im_f).resize((W // 2, H // 2)))
    sheet = Image.new("RGB", (W // 2 * 3, H // 2 * 2))
    for k, c in enumerate(shown):
        sheet.paste(c, (W // 2 * (k % 3), H // 2 * (k // 3)))
    sheet.save("review/m4/slide_47seq.jpg", quality=90)
    print(out, SEQ_N, "pictures; the strike from frame", a1, "to", b1, "and from", a2, "to", b2)
else:
    dest = Path(f"assets/gen/code/{NAME}.png")
    dest.parent.mkdir(parents=True, exist_ok=True)
    finish(im).save(dest)
    on_cloth(im).save(f"review/m4/{NAME}.jpg", quality=92)
    print(dest, im.size, "words:", lines, "| title:", SLEEVE["album"], f"at {title_px} px")
