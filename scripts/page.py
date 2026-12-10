"""The page the book opens to in shot 5, made by code (brief: "a page that reads CHAPTER ONE"; no painted text: every
word on screen comes from code).

The words are config/sleeve.json's `page_5`. A chapter's opening page: the heading a third of the way down, a short
rule with a lozenge under it, and nothing else. The picture is white wherever the page stays as painted:
blender/set_book.py lays it over the blank painted page as ink, so the paper's own brushwork shows through
(page=assets/gen/code/page_chapter_one.png). Font: the edit's own (remotion/public/fonts), the one on the slide's
book cover.
Usage: .venv/bin/python -I scripts/page.py   -> assets/gen/code/page_chapter_one.png, review/m4/page_chapter_one.jpg
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WORDS = json.load(open("config/sleeve.json"))["page_5"]
W, H = 1110, 1220  # the book's top page is 0.347 m by 0.381 m (blender/set_book.py, fitted to the picked repaint)
INK = (52, 34, 44)
font = ImageFont.truetype("remotion/public/fonts/UncialAntiqua-Regular.ttf", 98)  # the heading keeps inside the leaves that lie over it in shot 5
im = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(im)
tw = d.textlength(WORDS, font=font)
y = round(H * 0.27)
d.text(((W - tw) / 2, y), WORDS, font=font, fill=INK)
ry, half = y + 160, 130
d.line((W / 2 - half, ry, W / 2 - 22, ry), fill=INK, width=4)
d.line((W / 2 + 22, ry, W / 2 + half, ry), fill=INK, width=4)
d.polygon([(W / 2, ry - 13), (W / 2 + 13, ry), (W / 2, ry + 13), (W / 2 - 13, ry)], fill=INK)
Path("assets/gen/code").mkdir(parents=True, exist_ok=True)
im.save("assets/gen/code/page_chapter_one.png")
paper = Image.new("RGB", (W, H), (236, 222, 184))
Image.composite(paper, im, im.convert("L").point(lambda v: 255 if v > 250 else 0)).resize((W // 2, H // 2), Image.LANCZOS).save("review/m4/page_chapter_one.jpg", quality=92)
print("assets/gen/code/page_chapter_one.png", im.size, "text width", round(tw))
