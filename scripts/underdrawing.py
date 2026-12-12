"""The page of shot 77a (decisions 10): Chapter Two is there but unpainted, "pencil underdrawing on bare ground, the
valley and the tower in outline, no colour and no brushstrokes".

The drawing is a generated one (human interventions 43: the outlines found by code in the cover read as "early
Photoshop drawing filter", not hand drawing: "maybe generate a drawing based off of the tower"): the image model's
pencil underdrawing of the approved cover's scene (config/stills.json `page_two_drawing`, the pick in
config/picks.json), with the cover as its reference. Code only takes it off its paper (so that the book's own page
shows between the lines) and lays it on the page inside the margins: nothing in the first 8 % from the gutter nor in
the last 21 % toward the fore-edge (human interventions 37), and the foot of the page left bare. No words. The picture
is white wherever the page stays as painted: blender/set_book.py lays it over the blank page as pencil (page2=).
The earlier, code-drawn version: archive/m5/notes1_before/underdrawing_filter.py.
Usage: .venv/bin/python -I scripts/underdrawing.py   -> assets/gen/code/page_chapter_two.png, review/m4/page_chapter_two.jpg
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W, H = 1110, 1220  # the book's page, as scripts/page.py
GRAPHITE = np.array([72, 68, 80], np.float32)
rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_book"])
pick = json.load(open("config/picks.json"))["stills"]["page_two_drawing"]
src = Image.open(f"assets/gen/stills/page_two_drawing/{pick}.png").convert("L")
x0, x1, y0 = round(W * 0.085), round(W * 0.795), round(H * 0.04)
w = x1 - x0
h = round(w * src.height / src.width)
g = np.asarray(src.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
paper = cv2.GaussianBlur(cv2.dilate(g, np.ones((25, 25), np.uint8)), (0, 0), 20)  # the sheet's own tone, without the lines
dark = np.clip(1 - g / paper, 0, 1)
a_ = np.clip((dark - 0.035) * 1.9, 0, 1)
a = np.zeros((H, W), np.float32)
a[y0:y0 + h, x0:x0 + w] = a_[:H - y0]
yy, xx = np.mgrid[:H, :W].astype(np.float32)
edge = np.clip(np.minimum(np.minimum((xx - W * 0.08) / (W * 0.05), (W * 0.79 - xx) / (W * 0.05)), np.minimum((yy - H * 0.035) / (H * 0.04), (y0 + h - yy) / (H * 0.1))), 0, 1)
wob = cv2.resize(rng.random((H // 140 + 2, W // 140 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
a = np.clip(a * np.clip(edge * (0.75 + 0.6 * wob), 0, 1), 0, 1)[..., None]
out = (255 * (1 - a) + GRAPHITE * a).astype(np.uint8)
Path("assets/gen/code").mkdir(parents=True, exist_ok=True)
Image.fromarray(out).save("assets/gen/code/page_chapter_two.png")
ground = np.array([236, 222, 184], np.float32)
Image.fromarray((out.astype(np.float32) / 255 * ground).astype(np.uint8)).save("review/m4/page_chapter_two.jpg", quality=92)
print("assets/gen/code/page_chapter_two.png", out.shape, pick, f"drawn {100 * (a > 0.15).mean():.1f} % of the page, down to {100 * (y0 + h) / H:.0f} % of its height")
