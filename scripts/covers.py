"""The books of shots 29 and 30, made by code (brief: "each with its real title and author, and each about as thick
as a pamphlet. The Lord of the Rings is a single folded sheet"; guardrails: real titles in plain type on original
covers only; no painted text).

Titles and authors are config/sleeve.json's `books_29`. Each cover is a plain cloth of its own colour with a ruled
border, the title and the author's name in the edit's serif: no picture, no publisher's mark, nothing of any real
edition. The folded sheet is bare paper seen from its front, its fold at the left, the words in ink. The one page inside (shot 30) is
paper with the heading of `page_30`, set as the lectern book's page is (scripts/page.py). All are mottled like mixed
paint (seed m4_coins + 2) so they sit with the painted cards.
Usage: .venv/bin/python -I scripts/covers.py
  -> assets/gen/code/book_<n>.png (600x840, RGBA), book_page.png, book_blank.png, book_album.png, review/m4/books.jpg;
     pamphlet_<n>.png, pamphlet_<n>_in.png, pamphlet_leaf.png, pamphlet_leaf_back.png, pamphlet_album.png, handout_album.png,
     handout_leaf.png, spiral_album.png, review/m4/pamphlets.jpg (the paper-covered pamphlets: human interventions 37)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

SLEEVE = json.load(open("config/sleeve.json"))
rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_coins"] + 2)
FONTS = Path("remotion/public/fonts")
bold = lambda px: ImageFont.truetype(str(FONTS / "OldStandard-Bold.ttf"), px)
plain = lambda px: ImageFont.truetype(str(FONTS / "OldStandard-Regular.ttf"), px)
uncial = lambda px: ImageFont.truetype(str(FONTS / "UncialAntiqua-Regular.ttf"), px)
W, H = 600, 840
CLOTH = [(232, 220, 186), (36, 84, 62), (40, 44, 104), (132, 36, 30)]  # the sheet's paper; then green, indigo, red
GILT, INK = (226, 190, 110), (52, 34, 44)


def mottle(im, amount=0.1):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    m = ndimage.gaussian_filter(rng.normal(size=a.shape[:2]), 14) + 0.5 * ndimage.gaussian_filter(rng.normal(size=a.shape[:2]), 3)
    a *= (1 + amount * m / np.abs(m).max())[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lines(d, words, font, width):
    out, cur = [], ""
    for w in words.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def centred(d, text, font, y, fill, x0=0, x1=W):
    d.text(((x0 + x1 - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)


made = []
for n, b in enumerate(SLEEVE["books_29"]):
    sheet = b["form"] == "sheet"
    im = Image.new("RGB", (W, H), CLOTH[n])
    d = ImageDraw.Draw(im)
    col = INK if sheet else GILT
    if sheet:  # one sheet folded once, seen from its front: bare paper, its fold at the left, the other half showing a finger's width behind
        d.rectangle((0, 0, 10, H), fill=(196, 180, 144))
        d.rectangle((W - 14, 6, W, H), fill=(214, 200, 164))
        x0, x1, f1, f2 = 60, W - 60, bold(78), plain(54)  # the author larger than at first: read in a close pan (human interventions 35)
    else:
        d.rectangle((26, 26, W - 26, H - 26), outline=col, width=5)
        d.rectangle((40, 40, W - 40, H - 40), outline=col, width=2)
        x0, x1, f1, f2 = 60, W - 60, bold(78), plain(54)  # the author larger than at first: read in a close pan (human interventions 35)
    y = H * 0.2
    for ln in lines(d, b["title"], f1, x1 - x0):
        centred(d, ln, f1, y, col, x0, x1)
        y += f1.size * 1.15
    d.line(((x0 + x1) / 2 - 50, y + 22, (x0 + x1) / 2 + 50, y + 22), fill=col, width=3)
    centred(d, b["author"], f2, H * 0.76, col, x0, x1)
    im = mottle(im, 0.06 if sheet else 0.12).convert("RGBA")
    im.save(f"assets/gen/code/book_{n}.png")
    made.append(im)
# the one page inside: paper, and the heading
page = Image.new("RGB", (W, H), CLOTH[0])
d = ImageDraw.Draw(page)
f = uncial(64)
centred(d, SLEEVE["page_30"], f, H * 0.26, INK)
ry = H * 0.26 + 110
d.line((W / 2 - 90, ry, W / 2 - 16, ry), fill=INK, width=3)
d.line((W / 2 + 16, ry, W / 2 + 90, ry), fill=INK, width=3)
d.polygon([(W / 2, ry - 10), (W / 2 + 10, ry), (W / 2, ry + 10), (W / 2 - 10, ry)], fill=INK)
page = mottle(page, 0.05).convert("RGBA")
page.save("assets/gen/code/book_page.png")
mottle(Image.new("RGB", (W, H), CLOTH[0]), 0.05).convert("RGBA").save("assets/gen/code/book_blank.png")  # the inside of a cover
# the book itself (shot 72: copies of it rain on the valley): the lectern book's dark red with gilt rules, as on the
# slide of shot 47 (scripts/slide.py), its title config/sleeve.json's `album`
own = Image.new("RGB", (W, H), (84, 18, 16))
d = ImageDraw.Draw(own)
d.rectangle((26, 26, W - 26, H - 26), outline=GILT, width=5)
d.rectangle((40, 40, W - 40, H - 40), outline=GILT, width=2)
f, y = uncial(60), H * 0.22
for ln in lines(d, SLEEVE["album"], f, W - 120):
    centred(d, ln, f, y, GILT)
    y += f.size * 1.25
d.polygon([(W / 2, y + 30), (W / 2 + 14, y + 44), (W / 2, y + 58), (W / 2 - 14, y + 44)], fill=GILT)
own = mottle(own, 0.12).convert("RGBA")
own.save("assets/gen/code/book_album.png")
# its back board (shot 40: the book slammed shut lies face down): the same leather and rules without a word, at the
# lectern book's own proportions (blender/set_book.py BOARD: 0.41 across, 0.471 up); the same seen mirrored
BW, BH = 600, 690
bk = Image.new("RGB", (BW, BH), (84, 18, 16))
d = ImageDraw.Draw(bk)
d.rectangle((22, 22, BW - 22, BH - 22), outline=GILT, width=4)
d.rectangle((34, 34, BW - 34, BH - 34), outline=GILT, width=2)
d.rectangle((92, 92, BW - 92, BH - 92), outline=GILT, width=2)
for cx, cy in ((63, 63), (BW - 63, 63), (63, BH - 63), (BW - 63, BH - 63)):  # a small lozenge in each corner, a larger one in the middle
    d.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=GILT)
d.polygon([(BW / 2, BH / 2 - 44), (BW / 2 + 30, BH / 2), (BW / 2, BH / 2 + 44), (BW / 2 - 30, BH / 2)], outline=GILT, width=3)
d.polygon([(BW / 2, BH / 2 - 20), (BW / 2 + 14, BH / 2), (BW / 2, BH / 2 + 20), (BW / 2 - 14, BH / 2)], fill=GILT)
bk = mottle(bk, 0.12).convert("RGBA")
bk.save("assets/gen/code/book_album_back.png")
# ---- pamphlets (human interventions 37: "these are not clearly pamphlets"; "it's the hardcover look that's making
# these look like full-length books, try some other looks: very thin paperback, stapled sheets, spiral-bound handout") ----
# Paper covers, not boards: a pale tinted stock, the words in dark ink, no gilt and no rules; two wire staples in the
# fold. Under each title the one heading the pamphlet holds (config `page_30`). The sets build each as the few sheets
# it is (blender/world_common.py booklet).
TINT = [(232, 220, 186), (188, 212, 184), (184, 196, 228), (236, 190, 170)]  # the sheet's paper; then pale green, pale blue, pale red
DARK = [(52, 34, 44), (20, 58, 40), (26, 30, 86), (110, 24, 20)]
small = lambda px: ImageFont.truetype(str(FONTS / "OldStandard-Bold.ttf"), px)


def staples(d, x=9):
    for y in (H * 0.27, H * 0.73):
        d.line((x, y - 26, x, y + 26), fill=(70, 70, 78), width=5)
        d.line((x + 2, y - 24, x + 2, y + 24), fill=(170, 170, 180), width=1)


def bars(d, y0, y1, x0=70, x1=W - 70, gap=30, col=(150, 140, 120)):
    """Lines of text as plain grey strokes: no words (no painted text; nothing to read but what config gives)."""
    y, k = y0, 0
    while y < y1:
        d.line((x0 + (36 if k % 7 == 0 else 0), y, x1 - (rng.integers(40, 220) if k % 7 == 6 else rng.integers(0, 24)), y), fill=col, width=5)
        y += gap
        k += 1


pam = []
for n, b in enumerate(SLEEVE["books_29"]):
    if b["form"] == "sheet":
        pam.append(made[n])
        continue
    im = Image.new("RGB", (W, H), TINT[n])
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 16, H), fill=tuple(int(c * 0.9) for c in TINT[n]))  # the fold
    staples(d)
    f1, f2, f3 = bold(78), plain(54), small(34)
    y = H * 0.17
    for ln in lines(d, b["title"], f1, W - 120):
        centred(d, ln, f1, y, DARK[n], 60, W - 60)
        y += f1.size * 1.15
    d.line((W / 2 - 50, y + 22, W / 2 + 50, y + 22), fill=DARK[n], width=3)
    centred(d, SLEEVE["page_30"], f3, y + 52, DARK[n], 60, W - 60)
    centred(d, b["author"], f2, H * 0.78, DARK[n], 60, W - 60)
    im = mottle(im, 0.06).convert("RGBA")
    im.save(f"assets/gen/code/pamphlet_{n}.png")
    mottle(Image.new("RGB", (W, H), tuple(min(255, int(c * 1.04)) for c in TINT[n])), 0.05).convert("RGBA").save(f"assets/gen/code/pamphlet_{n}_in.png")
    pam.append(im)
# an inner leaf: the heading and grey lines for its text; and the same without a heading (a leaf's back)
for name, head in (("pamphlet_leaf", True), ("pamphlet_leaf_back", False)):
    im = Image.new("RGB", (W, H), CLOTH[0])
    d = ImageDraw.Draw(im)
    if head:
        centred(d, SLEEVE["page_30"], uncial(52), H * 0.1, INK)
    bars(d, H * (0.24 if head else 0.1), H * 0.92)
    mottle(im, 0.05).convert("RGBA").save(f"assets/gen/code/{name}.png")
# the suite's own book as a pamphlet (shot 72), in three looks
looks = []
# 1. a very thin paperback: a cream paper cover, the title in the book's red ink, stapled in the fold
im = Image.new("RGB", (W, H), (236, 224, 190))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 16, H), fill=(212, 200, 168))
staples(d)
f, y = uncial(62), H * 0.2
for ln in lines(d, SLEEVE["album"], f, W - 120):
    centred(d, ln, f, y, (120, 26, 22))
    y += f.size * 1.25
d.polygon([(W / 2, y + 26), (W / 2 + 12, y + 38), (W / 2, y + 50), (W / 2 - 12, y + 38)], fill=(120, 26, 22))
centred(d, SLEEVE["page_30"], small(38), y + 84, (120, 26, 22))
im = mottle(im, 0.06).convert("RGBA")
im.save("assets/gen/code/pamphlet_album.png")
looks.append(im)
mottle(Image.new("RGB", (W, H), (240, 230, 200)), 0.05).convert("RGBA").save("assets/gen/code/pamphlet_album_in.png")
# 2. stapled sheets: office paper, the title as a typed heading, one staple across the top corner
im = Image.new("RGB", (W, H), (244, 240, 228))
d = ImageDraw.Draw(im)
f, y = small(40), H * 0.09
for ln in lines(d, SLEEVE["album"], f, W - 200):
    d.text((80, y), ln, font=f, fill=(30, 28, 40))
    y += f.size * 1.2
d.text((80, y + 14), SLEEVE["page_30"], font=small(30), fill=(30, 28, 40))
d.line((80, y + 62, W - 70, y + 62), fill=(30, 28, 40), width=3)
bars(d, y + 100, H * 0.93, col=(128, 126, 132))
d.line((22, 62, 62, 22), fill=(60, 60, 70), width=7)
d.line((25, 63, 63, 25), fill=(180, 180, 190), width=1)
im = mottle(im, 0.035).convert("RGBA")
im.save("assets/gen/code/handout_album.png")
looks.append(im)
for name, y0 in (("handout_leaf", 0.08),):
    im = Image.new("RGB", (W, H), (244, 240, 228))
    d = ImageDraw.Draw(im)
    bars(d, H * y0, H * 0.93, col=(128, 126, 132))
    mottle(im, 0.035).convert("RGBA").save(f"assets/gen/code/{name}.png")
# 3. a spiral-bound handout: a pale blue card cover, punched down its bound edge for the coil (the set builds the wire)
im = Image.new("RGBA", (W, H), (190, 204, 226, 255))
d = ImageDraw.Draw(im)
f, y = small(52), H * 0.2
for ln in lines(d, SLEEVE["album"], f, W - 190):
    centred(d, ln, f, y, (26, 30, 86), 90, W - 40)
    y += f.size * 1.2
d.line(((90 + W - 40) / 2 - 60, y + 20, (90 + W - 40) / 2 + 60, y + 20), fill=(26, 30, 86), width=3)
centred(d, SLEEVE["page_30"], small(36), y + 46, (26, 30, 86), 90, W - 40)
rgb = np.asarray(mottle(im.convert("RGB"), 0.05))
alpha = Image.new("L", (W, H), 255)
da = ImageDraw.Draw(alpha)
for k in range(22):
    cy = H * (k + 0.5) / 22
    da.rounded_rectangle((14, cy - 8, 40, cy + 8), radius=6, fill=0)
im = Image.fromarray(np.dstack([rgb, np.asarray(alpha)]), "RGBA")
im.save("assets/gen/code/spiral_album.png")
looks.append(im)
ps = Image.new("RGB", ((W + 20) * (len(pam) + len(looks)) + 20, H + 40), (40, 30, 90))
for i, im in enumerate(pam + looks):
    ps.paste(im.convert("RGB"), (20 + i * (W + 20), 20), im)
ps.resize((ps.size[0] // 2, ps.size[1] // 2), Image.LANCZOS).save("review/m4/pamphlets.jpg", quality=90)
print(len(pam), "pamphlets of shot 29 and", len(looks), "looks of the suite's own -> review/m4/pamphlets.jpg")
sheet_ = Image.new("RGB", ((W + 20) * 7 + 20, H + 40), (40, 30, 90))
for i, im in enumerate(made + [page, own, bk.resize((W, H), Image.LANCZOS)]):
    sheet_.paste(im, (20 + i * (W + 20), 20))
sheet_.resize((sheet_.size[0] // 2, sheet_.size[1] // 2), Image.LANCZOS).save("review/m4/books.jpg", quality=90)
print(len(made), "covers and the page")
