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
for l_ in lines:
    d.text((cx - d.textlength(l_, font=f) / 2, ty), l_, font=f, fill=PALE + (255,), stroke_width=2, stroke_fill=PALE + (255,))
    ty += size * 1.16
title_px = size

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

dest = Path("assets/gen/code/slide_47.png")
dest.parent.mkdir(parents=True, exist_ok=True)
a_ = np.asarray(im, np.float32)
a_[..., :3] = 255 + (a_[..., :3] - 255) * a_[..., 3:] / 255  # each colour laid over white by its own cover: a half-covered pixel tints the cloth half as much
Image.fromarray(a_.astype(np.uint8), "RGBA").save(dest)
Path("review/m4").mkdir(parents=True, exist_ok=True)
check = Image.new("RGB", (W, H), (236, 226, 204))  # on a cloth-coloured ground, as the set shows it
check.paste(im, (0, 0), im)
check.save("review/m4/slide_47.jpg", quality=92)
print(dest, im.size, "words:", lines, "| title:", SLEEVE["album"], f"at {title_px} px")
