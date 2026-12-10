"""The price tag of shot 25, lettered by code (no painted text): the picked box cut-out with its blank tag
(assets/gen/cutouts/prop_box.png) gets the price of config/sleeve.json `tag_25`, set in the face of the card's stamps
in the middle of the tag, the size fitted to the tag's width, in the ink of the code-made covers.
The tag is found in the cut-out by its colour: pale and warm, the largest such patch.
Usage: .venv/bin/python -I scripts/box_tag.py  -> assets/gen/cutouts/prop_box_tag.png, review/m4/box_tag.jpg
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PRICE = json.load(open("config/sleeve.json"))["tag_25"]["price"]
im = Image.open("assets/gen/cutouts/prop_box.png").convert("RGBA")
a = np.asarray(im).astype(int)
pale = (a[..., :3].min(-1) > 190) & (a[..., 0] - a[..., 2] > 8) & (a[..., 3] > 200)
lab, n = ndimage.label(ndimage.binary_opening(pale, iterations=3))
tag = lab == 1 + int(np.argmax(ndimage.sum(pale, lab, range(1, n + 1))))
ys, xs = np.nonzero(tag)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
cx, cy, tw = (x0 + x1) / 2, y0 + 0.56 * (y1 - y0), x1 - x0  # a little below the middle: the string's hole is at the top
FONT = Path("remotion/public/fonts/SpecialElite-Regular.ttf")  # the face of the card's stamps
size = 20
while ImageDraw.Draw(im).textlength(PRICE, font=ImageFont.truetype(str(FONT), size + 2)) < 0.72 * tw:
    size += 2
font = ImageFont.truetype(str(FONT), size)
layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
ImageDraw.Draw(layer).text((cx, cy), PRICE, font=font, fill=(52, 34, 44, 235), anchor="mm")
layer = layer.rotate(-2.0, resample=Image.BICUBIC, center=(cx, cy))
ink = np.asarray(layer).astype(np.float32)
rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_coins"] + 5)
blot = ndimage.gaussian_filter(rng.normal(size=ink.shape[:2]), 2.5)
ink[..., 3] *= np.clip(0.9 + 0.09 * blot / blot.std(), 0.7, 1.0) * tag  # uneven, as a hand stamp inks, and only on the tag
out = Image.alpha_composite(im, Image.fromarray(ink.clip(0, 255).astype(np.uint8)))
out.save("assets/gen/cutouts/prop_box_tag.png")
bg = Image.new("RGBA", out.size, (70, 60, 90, 255))
bg.alpha_composite(out)
bg.convert("RGB").save("review/m4/box_tag.jpg", quality=90)
print(f"tag x {x0}-{x1}, y {y0}-{y1}; '{PRICE}' in {FONT.name} at {size} px -> assets/gen/cutouts/prop_box_tag.png")
