"""The letters of the chant's last word for the stair (shot 46; human interventions 43: "see about putting this on
the actual staircase instead"): each letter a card of its own, gilt uncials as in shots 43 to 45
(remotion/src/components/Lettering.tsx), the first an initial in a bordered square. The word is the sung line of the
timing map (config/sleeve.json chant_lines[3]), never typed here. blender/set_stair.py stands one on each step.
Usage: .venv/bin/python -I scripts/chant_letters.py  -> assets/gen/code/chant/letter_<i>.png, letter_<i>_wall.png (with a shade under it, for the column), letters.json, review/m5/chant_letters.jpg
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SLEEVE = json.load(open("config/sleeve.json"))
TM = json.load(open("timing/map.json"))
line = next(l for l in TM["lines"] if l["key"] == SLEEVE["chant_lines"][3])
word = "".join(c for c in line["text"] if c.isalpha()).upper()
PAL = json.load(open("config/look.json"))["palette"]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
FONT = "remotion/public/fonts/UncialAntiqua-Regular.ttf"
OUT = Path("assets/gen/code/chant")
OUT.mkdir(parents=True, exist_ok=True)
S = 640


def gilt(mask):
    """Gold leaf through a mask: light at the head, deep in the middle, a glint at the foot; a dark edge round it."""
    m = np.asarray(mask).astype(np.float32) / 255
    y = np.linspace(0, 1, S)[:, None]
    stops = [(0.0, rgb("#fff1b8")), (0.38, rgb(PAL["gold"])), (0.62, rgb("#b9822a")), (1.0, rgb("#f6d77a"))]
    g = np.zeros((S, 1, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        t = np.clip((y - a) / (b - a), 0, 1)[..., None]
        g = np.where((y >= a)[..., None], ca + (cb - ca) * t, g)
    edge = np.asarray(mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    out = np.zeros((S, S, 4), np.float32)
    out[..., :3] = rgb("#3b2208") * (1 - m[..., None]) + np.broadcast_to(g, (S, S, 3)) * m[..., None]
    out[..., 3] = np.maximum(edge, m) * 255
    return out


cards, walls = [], []
for i, ch in enumerate(word):
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    size = int(S * (0.6 if i == 0 else 0.8))
    d.text((S / 2, S / 2), ch, font=ImageFont.truetype(FONT, size), fill=255, anchor="mm")
    card = gilt(mask)
    if i == 0:  # the initial: a crimson square with a gold border and a ruled inner line
        sq = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sq)
        ds.rectangle((30, 30, S - 30, S - 30), fill=(91, 22, 32, 255), outline=tuple(int(v) for v in rgb(PAL["gold"])) + (255,), width=16)
        ds.rectangle((62, 62, S - 62, S - 62), outline=(233, 200, 115, 255), width=4)
        for cx, cy in ((84, 84), (S - 84, 84), (84, S - 84), (S - 84, S - 84)):
            ds.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(233, 200, 115, 255))
        base = np.asarray(sq).astype(np.float32)
        a = card[..., 3:4] / 255
        base[..., :3] = base[..., :3] * (1 - a) + card[..., :3] * a
        card = base
    Image.fromarray(card.clip(0, 255).astype(np.uint8)).save(OUT / f"letter_{i}.png")
    cards.append(card)
    # The same letter for the stair's column (human interventions 48), where gold lies on honey-coloured stone: a
    # soft shade under it, as of a raised letter lit from the upper right, so that it stands off the stone.
    al = Image.fromarray(card[..., 3].clip(0, 255).astype(np.uint8))
    cast = np.asarray(ImageChops.offset(al.filter(ImageFilter.MaxFilter(5)), -11, 13).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255 * 0.62
    halo = np.asarray(al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255 * 0.4
    sh = np.maximum(cast, halo)
    a = card[..., 3] / 255
    wall = np.zeros_like(card)
    wall[..., 3] = (a + sh * (1 - a)) * 255
    wall[..., :3] = (card[..., :3] * a[..., None] + rgb("#2a1a3c") * (sh * (1 - a))[..., None]) / np.maximum(wall[..., 3:4] / 255, 1e-6)
    Image.fromarray(wall.clip(0, 255).astype(np.uint8)).save(OUT / f"letter_{i}_wall.png")
    walls.append(wall)
json.dump({"word": word, "line": line["key"], "start_frame": line["start_frame"], "cards": [f"letter_{i}.png" for i in range(len(word))],
           "wall_cards": [f"letter_{i}_wall.png" for i in range(len(word))]}, open(OUT / "letters.json", "w"), indent=1)
sheet = Image.new("RGB", (S // 2 * len(word), S), (40, 34, 90))
sheet.paste((214, 178, 112), (0, S // 2, sheet.width, S))  # the column's stone under the second row
for j, row in enumerate((cards, walls)):
    for i, c in enumerate(row):
        im = Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((S // 2, S // 2), Image.LANCZOS)
        sheet.paste(im, (S // 2 * i, S // 2 * j), im)
Path("review/m5").mkdir(parents=True, exist_ok=True)
sheet.save("review/m5/chant_letters.jpg", quality=90)
print(word, line["key"], line["start_frame"], OUT)
