"""Shot 73: the bell's cut-out in two cards (human interventions 48: "the bells' mounting bars should not be moving
with the bells"). The picked cut-out is a bell under its wooden bar with iron straps; swung as one card, the bar
swung too. Here the picture is cut across at the bar's underside, where the straps meet the bell's crown: the bar and
straps on one card, which hangs still, the bell on another, which swings about that line (blender/set_exterior.py
bell=). Both keep the picture's own size, so each lies where it lay.

Usage: .venv/bin/python -I scripts/bell_parts.py [<cut-out stem>]
  -> assets/gen/cutouts/<stem>_bar.png, <stem>_body.png, <stem>_parts.json; check sheet review/m4/bell_parts.jpg
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STEM = sys.argv[1] if len(sys.argv) > 1 else "prop_bell"
CUT = 0.298  # of the picture's height from its top: the bar's underside, where the straps end on the crown
LAP = 0.008  # each card runs this far past the cut, so no gap opens between them
CROWN = (0.36, 0.65)  # of the picture's width: the crown's columns. Beside them the bar's ends hang lower than the cut
ENDS = 0.33  # and the cut is here, under the bar's ends and above the bell's shoulder

im = np.asarray(Image.open(ROOT / f"assets/gen/cutouts/{STEM}.png").convert("RGBA")).astype(np.float32)
h, w = im.shape[:2]
y = (np.arange(h) + 0.5)[:, None] / h
x = (np.arange(w) + 0.5)[None, :] / w
mid = (x > CROWN[0]) & (x < CROWN[1])
soft = lambda edge: np.clip((edge - y) * h / 3 + 0.5, 0, 1)  # 1 above the edge, over three pixels
bar, body = im.copy(), im.copy()
bar[..., 3] *= np.where(mid, soft(CUT + LAP), soft(ENDS))
body[..., 3] *= 1 - np.where(mid, soft(CUT - LAP), soft(ENDS))
for name, a in (("bar", bar), ("body", body)):
    Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).save(ROOT / f"assets/gen/cutouts/{STEM}_{name}.png")
json.dump({"_doc": "scripts/bell_parts.py: where the bell's cut-out is cut in two, as a part of its height from the top", "pivot": CUT},
          open(ROOT / f"assets/gen/cutouts/{STEM}_parts.json", "w"), indent=1)

# the check sheet: the picture, the two cards, and the two put together with the bell swung 24 degrees each way
def on_grey(a):
    al = a[..., 3:] / 255
    return a[..., :3] * al + 150 * (1 - al)


def swung(deg):
    b = Image.fromarray(body.round().clip(0, 255).astype(np.uint8)).rotate(deg, resample=Image.BICUBIC, center=(w / 2, CUT * h))
    out = Image.new("RGBA", (w, h), (150, 150, 150, 255))
    out.alpha_composite(b)
    out.alpha_composite(Image.fromarray(bar.round().clip(0, 255).astype(np.uint8)))
    return np.asarray(out.convert("RGB")).astype(np.float32)


tiles = [on_grey(im), on_grey(bar), on_grey(body), swung(24), swung(-24)]
sheet = np.concatenate(tiles, 1)
Image.fromarray(sheet.round().clip(0, 255).astype(np.uint8)).resize((sheet.shape[1] // 2, sheet.shape[0] // 2), Image.LANCZOS).save(ROOT / "review/m4/bell_parts.jpg", quality=88)
print(f"{STEM}: cut at {CUT * h:.0f} of {h} rows")
