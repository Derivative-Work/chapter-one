"""The tower top's synth brushed and unbrushed, side by side, for the human to choose (decisions 44): the last frame of
shot 49 from the two stroked stills, and the synth from each enlarged.
Usage: .venv/bin/python -I scripts/synth_compare.py  ->  review/m4/synth_compare.jpg
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
font = ImageFont.truetype(str(ROOT / "remotion/public/fonts/CourierPrime-Regular.ttf"), 24)
BOX = (380, 250, 560, 540)  # the synth in the last frame of shot 49 (960x540)
sheet = Image.new("RGB", (1920, 540 + 40 + 580 + 40), (20, 19, 26))
d = ImageDraw.Draw(sheet)
for k, (tag, name) in enumerate((("k49a", "A: brushed (in the cut)"), ("k49b", "B: unbrushed"))):
    im = Image.open(ROOT / f"renders/m4/towertop/{tag}_f0154.png").convert("RGB")
    sheet.paste(im, (960 * k, 40))
    d.text((960 * k + 12, 8), f"shot 49, frame 154   {name}", font=font, fill=(240, 232, 208))
    sheet.paste(im.crop(BOX).resize((360, 580), Image.LANCZOS), (960 * k + 300, 600))
sheet.save(ROOT / "review/m4/synth_compare.jpg", quality=92)
print("review/m4/synth_compare.jpg")
