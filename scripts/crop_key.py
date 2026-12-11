"""A key painting seen through a longer lens from where its key camera stood: the middle of the picture, enlarged.
The tower top's shots are taken at 18 mm from the 14 mm key camera's own place, so what they show at their widest is
the middle 14/18 of the key painting. This is the reference a close key painting is repainted from (stage notes5:
human interventions 38; decisions 41), and the same cut of the clean plate is what lies behind the newel there.
Usage: .venv/bin/python -I scripts/crop_key.py <picture> <key lens> <shot lens> <width> <height> <out.png>
"""
import sys
from PIL import Image

src, k0, k1, w, h, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
im = Image.open(src).convert("RGB")
W, H = im.size
cw, ch = W * k0 / k1, H * k0 / k1
im.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((w, h), Image.LANCZOS, box=None).save(out)
print(out, (w, h), f"from the middle {cw:.0f} x {ch:.0f} px of {src}")
