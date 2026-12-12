"""The vault's poured gold, painted (shots 28, 71; human interventions 52: "the flowing gold still looks CG --
something about the texture lacking detail and harshness of the edge between the flow and the rest of the scene").

The pour carried a stipple made by code from the heaps' colours (scripts/gold_strip.py), enlarged: soft dabs with
nothing in them. The image model paints a heap of coins seen from above in the vault painting's hand
(config/stills.json surf_pour_gold); here its light is evened (broad patches of light and dark would show as a
pattern when it repeats) and its colours are brought to the old strip's, which are the painted heaps' own, so the
pour is neither brighter nor redder than the gold beside it. It lies on the pour from above and repeats mirrored
(blender/set_vault.py), so it needs no seam of its own.
Usage: .venv/bin/python -I scripts/pour_paint.py <take.png> [crop=x0,y0,x1,y1 in fractions: half as wide as tall]
  -> assets/gen/code/pour_paint.png (1024x2048), review/m4/pour_paint.jpg (the take, the strip, the old strip, and
     the strip as it repeats)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

src = Path(sys.argv[1])
kv = dict(v.split("=", 1) for v in sys.argv[2:])
im = Image.open(src).convert("RGB")
x0, y0, x1, y1 = (float(v) for v in kv.get("crop", "0,0,1,1").split(","))  # the part that is all coins, half as wide as tall
im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
assert abs(im.height / im.width - 2) < 0.05, f"the crop must be half as wide as it is tall, not {im.size}"
a = np.asarray(im.resize((1024, 2048), Image.LANCZOS), np.float32) / 255
old = np.asarray(Image.open("assets/gen/code/gold_strip.png").convert("RGB"), np.float32) / 255
# the light and the colour evened, each channel by itself, over more than a coin (the take goes from pale yellow
# under its light to red and violet in its shade; over less than a coin the coins themselves would be flattened);
# what is left is each coin's own face, rim and the shadow under it. Then the heaps' own colours: the old strip's
# mean is the painted heaps', and a coin's face is a little above the strip's mean, its shadow well under it
for c in range(3):
    broad = ndimage.gaussian_filter(a[..., c], 260, mode="reflect")
    a[..., c] = a[..., c] / np.maximum(broad, 0.02) * old[..., c].mean() * 0.93
a = np.clip(a, 0, 1)
out = Path("assets/gen/code/pour_paint.png")
Image.fromarray((a * 255).round().astype(np.uint8)).save(out)
print(f"{src.name} -> {out}: mean {a.mean((0, 1)).round(3)}, the old strip {old.mean((0, 1)).round(3)}")
t = Image.fromarray((a * 255).round().astype(np.uint8))
sheet = Image.new("RGB", (4 * 310 + 10, 620), (24, 22, 20))
sheet.paste(Image.open(src).convert("RGB").resize((300, 600)), (10, 10))
sheet.paste(t.resize((300, 600)), (320, 10))
sheet.paste(Image.open("assets/gen/code/gold_strip.png").convert("RGB").resize((300, 600)), (630, 10))
q = t.resize((150, 300))
for i in range(2):
    for j in range(2):
        m = q
        if i:
            m = m.transpose(Image.FLIP_LEFT_RIGHT)
        if j:
            m = m.transpose(Image.FLIP_TOP_BOTTOM)
        sheet.paste(m, (940 + i * 150, 10 + j * 300))
sheet.save("review/m4/pour_paint.jpg", quality=90)
