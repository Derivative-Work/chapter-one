"""The page of shot 77a (decisions 10): Chapter Two is there but unpainted, "pencil underdrawing on bare ground, the
valley and the tower in outline, no colour and no brushstrokes".

Made by code from the approved cover painting (config/picks.json `concept_cover`): the part of it with the tower, the
river and the hills, its main outlines found and drawn as graphite lines of uneven weight, with the ruled axis and
horizon a painter sets out first; the drawing thins out toward the page's foot, where the cover has its book and
crystal. No words. The picture is white wherever the page stays as painted: blender/set_book.py lays it over the
blank page as pencil (as it lays the heading of scripts/page.py).
Usage: .venv/bin/python -I scripts/underdrawing.py   -> assets/gen/code/page_chapter_two.png, review/m4/page_chapter_two.jpg
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W, H = 1110, 1220  # the book's page, as scripts/page.py
BOX = (440, 30, 1300, 975)  # the cover's tower, river and hills, in the page's proportions
GRAPHITE = np.array([72, 68, 80], np.float32)
rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_book"])
cover = Image.open("assets/gen/stills/concept_cover/concept_cover_v3_s1110.png").convert("RGB").crop(BOX).resize((W, H), Image.LANCZOS)
rgb = np.asarray(cover)
flat = cv2.bilateralFilter(cv2.bilateralFilter(rgb, 11, 60, 9), 11, 60, 9)  # the painting without its brushwork
grey = cv2.GaussianBlur(cv2.cvtColor(flat, cv2.COLOR_RGB2GRAY), (0, 0), 2.2)
strong = cv2.Canny(grey, 16, 44).astype(np.float32) / 255  # the outlines: tower, roof, hills, river, cloud bars
faint = cv2.Canny(cv2.GaussianBlur(grey, (0, 0), 1.2), 10, 26).astype(np.float32) / 255  # lighter marks inside them
n, lab, stats, _ = cv2.connectedComponentsWithStats((strong > 0).astype(np.uint8), connectivity=8)
strong = np.isin(lab, 1 + np.where(stats[1:, cv2.CC_STAT_AREA] >= 40)[0]).astype(np.float32)  # no specks
n, lab, stats, _ = cv2.connectedComponentsWithStats((faint > 0).astype(np.uint8), connectivity=8)
faint = np.isin(lab, 1 + np.where(stats[1:, cv2.CC_STAT_AREA] >= 70)[0]).astype(np.float32) * (1 - cv2.dilate(strong, np.ones((5, 5), np.uint8)))
line = cv2.GaussianBlur(cv2.dilate(strong, np.ones((2, 2), np.uint8)), (0, 0), 0.9) * 0.95 + cv2.GaussianBlur(faint, (0, 0), 0.8) * 0.4
# the ruled lines set out first: the tower's axis and the horizon, light and a little overrun
ys, xs = np.where(strong[:H // 2] > 0)
axis = int(np.median(xs[(ys > H * 0.05) & (ys < H * 0.12)]))  # under the roof's finial
rule = np.zeros((H, W), np.float32)
cv2.line(rule, (axis, int(H * 0.02)), (axis + 2, int(H * 0.9)), 1.0, 1, cv2.LINE_AA)
hz = int(np.argmax(np.abs(np.diff(grey[:, :W // 5].mean(1).astype(np.float32)))[int(H * 0.5):int(H * 0.8)]) + H * 0.5)  # where sky meets hills, at the left
cv2.line(rule, (int(W * 0.03), hz + 3), (int(W * 0.97), hz - 2), 1.0, 1, cv2.LINE_AA)
line = np.maximum(line, cv2.GaussianBlur(rule, (0, 0), 0.7) * 0.32)
# the shaft's two sides, ruled from under the gallery to the ground: the painting's evening sky is as light as the
# stone there, so half of one side has no outline to find
band = strong[int(H * 0.68):int(H * 0.88)].sum(0)
side = np.zeros((H, W), np.float32)
for lo_, hi_ in ((axis - int(W * 0.2), axis - int(W * 0.06)), (axis + int(W * 0.06), axis + int(W * 0.2))):
    x_ = lo_ + int(np.argmax(band[lo_:hi_]))
    cv2.line(side, (x_, int(H * 0.535)), (x_, int(H * 0.89)), 1.0, 1, cv2.LINE_AA)
line = np.maximum(line, cv2.GaussianBlur(side, (0, 0), 0.8) * 0.6)
# pencil on paper: the tooth of the ground breaks the line, the hand's pressure comes and goes
tooth = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 0.7)
tooth = np.clip((tooth - tooth.mean()) / tooth.std() * 0.22 + 0.82, 0.35, 1.0)
press = cv2.resize(rng.random((H // 90 + 2, W // 90 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
press = np.clip(0.62 + 0.55 * press, 0.5, 1.0)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
# margins, and the foot left undrawn. The margins are bare, not a fade from the sheet's edge (human interventions 37: "the
# drawing is leaking onto the next pages at the margins"): the sheet this picture lies on reaches the gutter and the
# outermost leaf's edge, and the painted top page ends short of both, so nothing is drawn in the first 8 % from the
# gutter nor in the last 21 % toward the fore-edge, and the lines trail off over the next 5 %.
edge = np.clip(np.minimum(np.minimum((xx - W * 0.08) / (W * 0.05), (W * 0.79 - xx) / (W * 0.05)), np.minimum((yy - H * 0.035) / (H * 0.04), (H * 0.9 - yy) / (H * 0.16))), 0, 1)
wob = cv2.resize(rng.random((H // 140 + 2, W // 140 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
edge = np.clip(edge * (0.75 + 0.6 * wob), 0, 1)
a = np.clip(line * tooth * press * edge, 0, 1)[..., None]
out = (255 * (1 - a) + GRAPHITE * a).astype(np.uint8)
Path("assets/gen/code").mkdir(parents=True, exist_ok=True)
Image.fromarray(out).save("assets/gen/code/page_chapter_two.png")
paper = np.array([236, 222, 184], np.float32)
Image.fromarray((out.astype(np.float32) / 255 * paper).astype(np.uint8)).save("review/m4/page_chapter_two.jpg", quality=92)
print("assets/gen/code/page_chapter_two.png", out.shape, f"axis x {axis}, horizon y {hz}, drawn {100 * (a > 0.15).mean():.1f} % of the page")
