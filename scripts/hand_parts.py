"""The Author's palm-up hand in two cards (human interventions 37: "face the hand the other way, as one would
actually do while turning a page"): the hand, whose fingers go under the page's outer edge, and its thumb alone on
the same canvas, which lies over the page and goes with it (blender/set_book.py hand_cut= thumb=). The thumb is what
the picture has inside a hand-drawn outline, feathered where it joins the palm, so the two cards are one hand
wherever the page does not part them.
Usage: .venv/bin/python -I scripts/hand_parts.py  -> assets/gen/cutouts/fig_author_thumb_up.png, review/m4/hand_parts.jpg
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = "assets/gen/cutouts/fig_author_hand_up_bare.png", "assets/gen/cutouts/fig_author_thumb_up.png"
THUMB = [(255, 55), (335, 60), (470, 150), (480, 300), (440, 305), (410, 275), (380, 232), (345, 190), (295, 150), (262, 112)]  # in the cut-out's pixels: tip, back, wrist side, then back along the crease of its ball to the web
EDGE = 430  # where the page's outer edge crosses the hand: fingers and half the palm to its left go under the page
im = Image.open(SRC).convert("RGBA")
m = Image.new("L", im.size, 0)
ImageDraw.Draw(m).polygon(THUMB, fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
a = np.asarray(im).copy()
a[..., 3] = (a[..., 3] * np.clip(m * 1.6 - 0.3, 0, 1)).astype(np.uint8)
Image.fromarray(a, "RGBA").save(OUT)
# the check sheet: the hand, the thumb, and the two with a page between them
W, H = im.size
sheet = Image.new("RGB", (W * 3, H), (60, 40, 110))
sheet.paste(im, (0, 0), im)
th = Image.fromarray(a, "RGBA")
sheet.paste(th, (W, 0), th)
sheet.paste(im, (2 * W, 0), im)
page = Image.new("RGB", (EDGE, H), (236, 226, 196))
sheet.paste(page, (2 * W, 0))
sheet.paste(th, (2 * W, 0), th)
d = ImageDraw.Draw(sheet)
d.line([(W + x, y) for x, y in THUMB + THUMB[:1]], fill=(255, 255, 0), width=1)
sheet.save("review/m4/hand_parts.jpg", quality=90)
print(OUT, im.size, "page edge at", EDGE, "px:", round(EDGE / W, 3), "of the width")
