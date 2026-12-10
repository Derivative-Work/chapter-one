"""A sheet of named frames in a grid, each labelled. Usage: .venv/bin/python -I scripts/frames_sheet.py <out.jpg> <cols> <thumb_w> <png> [<png> ...]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in files]
th = max(round(tw * i.size[1] / i.size[0]) for i in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(12, tw // 40))
for n, (f, im) in enumerate(zip(files, ims)):
    x, y = (n % cols) * tw, (n // cols) * th
    sheet.paste(im.resize((tw, round(tw * im.size[1] / im.size[0]))), (x, y))
    ImageDraw.Draw(sheet).text((x + 6, y + 4), Path(f).stem, fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
sheet.save(out, quality=88)
