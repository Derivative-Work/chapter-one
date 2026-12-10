"""The gatefold's printed faces and the pop-up world that unfolds out of it (shots 65, 67, 74, 75), cut by code from
pictures the project already has: nothing new is painted and no word is typed here.

  inner_far.png   the world as printed inside the sleeve: the cover rendered from the world's own camera
                  (renders/m4/exterior/cover_f0001.png), the frame shot 74's pull-back ends on
  inner_near.png  the facing panel: bare board with the library's pocket and due-date card glued in. The card is the
                  edit's own (a still of its CardFull composition, every stamp landed):
                    npx remotion still remotion/src/index.ts CardFull assets/gen/code/gatefold/card_full.png
  layers          the cover cut into the sheets of a pop-up: the sky and far valley as a backdrop, the valley, the
                  near hill and the grass each cut along a ridge, and the tower, the lectern and the crystal on its
                  block cut out where the cover differs from its clean plate (assets/gen/cutouts/ext_cover_land_plate.png)
  layers.json     where each sheet sits in the picture (fractions), and where the edit's card frame lies on the panel
Usage: .venv/bin/python -I scripts/gatefold_art.py   -> assets/gen/code/gatefold/, review/m4/gatefold_art.jpg
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

OUT = Path("assets/gen/code/gatefold")
OUT.mkdir(parents=True, exist_ok=True)
PICKS = json.load(open("config/picks.json"))["stills"]
cover = Image.open(f"assets/gen/stills/concept_cover/{PICKS['concept_cover']}.png").convert("RGB")
clean = Image.open("assets/gen/cutouts/ext_cover_land_plate.png").convert("RGB")
W = cover.size[0]
a, b = np.asarray(cover).astype(np.float32), np.asarray(clean).astype(np.float32)
info = {"layers": {}}

# ---- the printed panels ----
T = 2048
far = Image.open("renders/m4/exterior/cover_f0001.png").convert("RGB").resize((T, T), Image.LANCZOS)
far.save(OUT / "inner_far.png")
still = Image.open(OUT / "card_full.png").convert("RGB")
s_ = np.asarray(still).astype(np.float32)
board = np.median(s_[400:700, 1500:1800].reshape(-1, 3), 0)
yy, xx = np.mgrid[:T, :T]
tooth = np.asarray(Image.fromarray((np.random.default_rng(1122).random((T // 4, T // 4)) * 255).astype(np.uint8)).resize((T, T), Image.BICUBIC)).astype(np.float32) / 255
near = Image.fromarray((board[None, None] * (0.94 + 0.1 * tooth[..., None])).clip(0, 255).astype(np.uint8))
PX_M = T / 0.315
scale = 0.105 * PX_M / 766  # the pocket is 105 mm across; it is 766 px across in the still
fw, fh = 1920 * scale, 1080 * scale
fx, fy = (T - fw) / 2, 330.0  # the still's frame on the panel
card = still.crop((578, 36, 1344, 1080))
card = card.resize((round(card.size[0] * scale), round(card.size[1] * scale)), Image.LANCZOS)
near.paste(card, (round(fx + 578 * scale), round(fy + 36 * scale)))
foot = still.crop((578, 1000, 1344, 1076)).resize((round(766 * scale), round(0.03 * PX_M)), Image.LANCZOS)  # the pocket runs on below the still's frame
near.paste(foot, (round(fx + 578 * scale), round(fy + 1080 * scale) - 2))
near.save(OUT / "inner_near.png")
info["card_frame"] = {"centre_x_m": 0.0, "centre_from_gutter_m": (fy + fh / 2) / PX_M, "width_m": fw / PX_M, "_doc": "the edit's card frame (1920x1080) as it lies on the near panel: its centre across the panel, its distance from the gutter, its width"}

# ---- the pop-up's sheets ----
diff = np.abs(a - b).max(-1)


FY, FX = np.mgrid[:W, :W] / W  # each pixel's place in the picture, as fractions
SHAFT = (FX > 0.495) & (FX < 0.678)  # the tower's foot stands between the lectern's far corner and the crystal


def cut_out(name, x0, x1, y0, y1, keep, thr=30):
    box = (FX >= x0) & (FX < x1) & (FY >= y0) & (FY < y1) & keep
    m = ndimage.binary_closing((diff > thr) & box, iterations=4)
    m = ndimage.binary_fill_holes(m)
    lab, n = ndimage.label(m)
    m = lab == (1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))))
    m = ndimage.binary_opening(m, iterations=3)
    ys, xs = np.nonzero(m)
    bx = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im = cover.copy()
    im.putalpha(alpha)
    im.crop(bx).save(OUT / f"{name}.png")
    info["layers"][name] = {"x0": bx[0] / W, "x1": bx[2] / W, "top": bx[1] / W, "bottom": bx[3] / W}
    return m


m_tower = cut_out("tower", 0.38, 0.80, 0.03, 0.705, (FY < 0.64) | SHAFT)
m_lect = cut_out("lectern", 0.06, 0.63, 0.62, 1.0, (FY > 0.71) | (FX < 0.495))
m_orb = cut_out("orb", 0.62, 0.93, 0.63, 0.97, (FY > 0.71) | (FX > 0.678))
# the land in sheets, each the clean plate below a ridge: the horizon found from the sky's own colour, the two nearer
# ridges drawn as gentle lines (any line will do: every sheet shows the same picture, and they line up from the front)
warm = ndimage.uniform_filter(b[..., 0] - b[..., 2], 9)
horizon = np.array([next((y for y in range(int(0.40 * W), int(0.6 * W)) if warm[y, x] < 45), int(0.45 * W)) for x in range(W)])
horizon[:int(0.04 * W)], horizon[-int(0.04 * W):] = horizon[int(0.04 * W)], horizon[-int(0.04 * W) - 1]  # the print's worn border is not sky
horizon = ndimage.median_filter(horizon, 121, mode="nearest")
xs = np.arange(W)
ridges = {"backdrop": np.zeros(W), "valley": horizon - 4, "hill": 0.60 * W + 0.035 * W * np.sin(xs / W * 5.2 + 0.6), "grass": 0.80 * W + 0.02 * W * np.sin(xs / W * 9.0 + 2.0)}
for name, top in ridges.items():
    alpha = (np.arange(W)[:, None] >= top[None, :]) * 255
    im = clean.copy()
    im.putalpha(Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)))
    y0 = int(max(top.min() - 2, 0))
    im.crop((0, y0, W, W)).save(OUT / f"{name}.png")
    info["layers"][name] = {"x0": 0.0, "x1": 1.0, "top": y0 / W, "bottom": 1.0}
json.dump(info, open(OUT / "layers.json", "w"), indent=1)
# check sheet
names = ["backdrop", "valley", "hill", "grass", "tower", "lectern", "orb"]
sheet = Image.new("RGB", (360 * 9, 360), (255, 0, 255))
for i, im in enumerate([far, near]):
    sheet.paste(im.resize((350, 350), Image.LANCZOS), (i * 360 + 5, 5))
for i, n_ in enumerate(names):
    im = Image.open(OUT / f"{n_}.png")
    im.thumbnail((350, 350), Image.LANCZOS)
    sheet.paste(im, ((i + 2) * 360 + 5, 5), im)
sheet.save("review/m4/gatefold_art.jpg", quality=90)
print({k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in info["layers"].items()})
print("card frame", {k: round(v, 4) for k, v in info["card_frame"].items() if k != "_doc"})
