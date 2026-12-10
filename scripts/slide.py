"""The slide of shot 47, made by code: the book's cover and the words beside it (brief: "a giant slide of the book's
cover reading INSPIRED BY A CLASSIC"; no painted text: every word on screen comes from code).

The words are config/sleeve.json's `slide_47`; the book's title is its `album` (the suite is "based on" the book of
that name). The cover is the lectern book's own plain dark red (blender/set_library.py) with a gilt rule, drawn here
flat; the field is a lantern slide's warm light, brightest in the middle. Fonts: the edit's own (remotion/public/fonts).
The set lays this over the painted cloth, so the cloth's folds and brushwork still show through it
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
INDIGO, GILT, RED = (38, 34, 84), (214, 176, 92), (84, 18, 16)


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


# the field: a lantern's light on the cloth
yy, xx = np.mgrid[:H, :W]
r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
fall = np.clip(1 - 0.34 * r ** 2.2, 0, 1)[..., None]
im = Image.fromarray((np.array([252, 238, 204]) * fall + np.array([150, 104, 52]) * (1 - fall)).astype(np.uint8))

# the book's cover
bw = round(W * 0.285)
bh = round(bw * 1.46)
bx, by = round(W * 0.085), (H - bh) // 2
shadow = Image.new("L", (W, H), 0)
ImageDraw.Draw(shadow).rectangle((bx + 16, by + 20, bx + bw + 16, by + bh + 20), fill=150)
im.paste((60, 36, 20), (0, 0), shadow.filter(ImageFilter.GaussianBlur(16)))
d = ImageDraw.Draw(im)
d.rectangle((bx, by, bx + bw, by + bh), fill=RED)
d.rectangle((bx, by, bx + round(bw * 0.07), by + bh), fill=tuple(int(c * 0.72) for c in RED))  # the spine's side
inset = round(bw * 0.12)
for k, wd in ((0, 5), (14, 2)):
    d.rectangle((bx + inset + k, by + round(inset * 0.8) + k, bx + bw - round(inset * 0.6) - k, by + bh - round(inset * 0.8) - k), outline=GILT, width=wd)
tw = bw - inset - round(inset * 0.6) - 70
size = 64
while True:  # the title as large as its longest word allows
    f = uncial(size)
    lines = wrap(SLEEVE["album"].split(), f, tw, d)
    if max(d.textlength(l_, font=f) for l_ in lines) <= tw and len(lines) * size * 1.2 < bh * 0.55:
        break
    size -= 2
cx = bx + inset + (bw - inset - round(inset * 0.6)) / 2
ty = by + bh * 0.2
for l_ in lines:
    d.text((cx - d.textlength(l_, font=f) / 2, ty), l_, font=f, fill=GILT)
    ty += size * 1.2
d.line((cx - tw * 0.3, ty + 26, cx + tw * 0.3, ty + 26), fill=GILT, width=3)

# the words
x0 = bx + bw + round(W * 0.07)
room = W - x0 - round(W * 0.06)
size = 190
while True:
    f = serif(size)
    lines = wrap(SLEEVE["slide_47"].split(), f, room, d)
    if max(d.textlength(l_, font=f) for l_ in lines) <= room and len(lines) * size * 1.08 < H * 0.72:
        break
    size -= 4
ty = (H - len(lines) * size * 1.08) / 2 - size * 0.12
for l_ in lines:
    d.text((x0, ty), l_, font=f, fill=INDIGO)
    ty += size * 1.08

dest = Path("assets/gen/code/slide_47.png")
dest.parent.mkdir(parents=True, exist_ok=True)
im.save(dest)
Path("review/m4").mkdir(parents=True, exist_ok=True)
im.save("review/m4/slide_47.jpg", quality=92)
print(dest, im.size, "words:", lines, "| title:", SLEEVE["album"])
