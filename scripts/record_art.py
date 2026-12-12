"""The record's printed label and the etching in its dead wax (shots 78, 78a, 79), made by code: every word from
config/sleeve.json (band, album, back_cover.side_one, etching_78a). No brand, no catalogue number, no logo.

  label.png   the paper label, 100 mm across: the band, the album, the side and its one track with its time
  etch.png    a grey picture of the record's middle (125 mm across): the run-out groove's last turn and its closed
              ring, and the etching, scribed along the dead wax as a cutting engineer's is, its letters' heads toward
              the spindle so they read from the front of the turntable and come past in reading order as the record
              turns clockwise: the word, then the track, then the take
Seed m4_objects + 1. Usage: .venv/bin/python -I scripts/record_art.py
  -> assets/gen/code/record/label.png, etch.png, review/m4/record.jpg
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

rng = np.random.default_rng(json.load(open("config/seeds.json"))["m4_objects"] + 1)
SLEEVE = json.load(open("config/sleeve.json"))
FONTS = Path("remotion/public/fonts")
OUT = Path("assets/gen/code/record")
OUT.mkdir(parents=True, exist_ok=True)
uncial = lambda px: ImageFont.truetype(str(FONTS / "UncialAntiqua-Regular.ttf"), px)
serif = lambda px, bold=False: ImageFont.truetype(str(FONTS / ("OldStandard-Bold.ttf" if bold else "OldStandard-Regular.ttf")), px)

# ---- the label ----
L = 1024
INDIGO, GILT, PAPER = (30, 28, 78), (214, 176, 92), (236, 226, 200)
lab = Image.new("RGB", (L, L), INDIGO)
d = ImageDraw.Draw(lab)
d.ellipse((6, 6, L - 6, L - 6), fill=INDIGO, outline=GILT, width=6)
d.ellipse((30, 30, L - 30, L - 30), outline=GILT, width=2)
centre = lambda text, font, y, fill: d.text(((L - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)
centre(SLEEVE["band"].upper(), uncial(84), 150, GILT)
f = serif(46, True)
words, lines, cur = SLEEVE["album"].split(), [], ""
for w in words:
    t = (cur + " " + w).strip()
    if cur and d.textlength(t, font=f) > L * 0.62:
        lines.append(cur)
        cur = w
    else:
        cur = t
lines.append(cur)
y = 270
for ln in lines:
    centre(ln, f, y, PAPER)
    y += 56
centre(SLEEVE["album_subtitle"], serif(34), y + 6, PAPER)
side = SLEEVE["back_cover"]["side_one"]
d.text((120, L / 2 - 26), side["label"].upper(), font=serif(40, True), fill=GILT)
track = side["tracks"][0]
centre(f"{track['title']}   {track['time']}", serif(50, True), 690, PAPER)
d.line((L * 0.3, 670, L * 0.7, 670), fill=GILT, width=2)
d.ellipse((L / 2 - 37, L / 2 - 37, L / 2 + 37, L / 2 + 37), fill=(8, 8, 8))  # the spindle hole
mask = Image.new("L", (L, L), 0)
ImageDraw.Draw(mask).ellipse((2, 2, L - 2, L - 2), fill=255)
out = Image.new("RGB", (L, L), (10, 10, 10))
out.paste(lab, (0, 0), mask)
out.save(OUT / "label.png")

# ---- the dead wax ----
E, SPAN = 4096, 0.125  # pixels, metres across
PPM = E / SPAN
etch = Image.new("L", (E, E), 0)
de = ImageDraw.Draw(etch)
c = E / 2
ring = lambda r, v, w: de.ellipse((c - r * PPM, c - r * PPM, c + r * PPM, c + r * PPM), outline=v, width=w)
ring(0.0535, 120, 3)  # the closed groove the needle ends in
pts = [(c + (0.0603 - (0.0603 - 0.0535) * t) * PPM * math.cos(t * 2.5 * 2 * math.pi), c - (0.0603 - (0.0603 - 0.0535) * t) * PPM * math.sin(t * 2.5 * 2 * math.pi)) for t in np.linspace(0, 1, 1200)]
de.line(pts, fill=90, width=3)  # the run-out groove winding in to it: anticlockwise on the record, as the needle goes round it, from +X at the edge of the dead wax, where the last of the music's grooves ends (scripts/record_grooves.py)
R_TEXT = 0.0572


def scribe(text, size, s0):
    """Lay `text` along the dead wax from arc length s0 (metres, left to right as read); returns where it ends."""
    font = ImageFont.truetype(str(FONTS / "Inter-VF.ttf"), size)
    try:
        font.set_variation_by_axes([300])
    except Exception:
        pass
    s = s0
    for ch in text:
        adv = font.getlength(ch) + size * 0.06
        if ch != " ":
            patch = Image.new("L", (size * 2, size * 2), 0)
            ImageDraw.Draw(patch).text((size, size), ch, font=font, fill=255, anchor="mm")
            phi = math.radians(270) + (s + adv / 2 / PPM) / R_TEXT
            patch = patch.rotate(math.degrees(phi) - 270 + float(rng.uniform(-3, 3)), resample=Image.BICUBIC)  # a hand's scribe: no two letters quite square
            r = R_TEXT + float(rng.uniform(-0.00012, 0.00012))
            x, y_ = c + r * PPM * math.cos(phi), c - r * PPM * math.sin(phi)
            etch.paste(255, (int(x - size), int(y_ - size)), patch)
        s += adv / PPM
    return s


et = SLEEVE["etching_78a"]
total = scribe(et["word"], 118, 0) + 0.006
total = scribe(et["track"], 78, total) + 0.006
end = scribe(et["take"], 78, total)
arc = math.degrees(end / R_TEXT)
etch = etch.filter(ImageFilter.GaussianBlur(0.8))
etch.save(OUT / "etch.png")
# check sheet: the label, and the stretch of dead wax with the etching, the right way up
rot = etch.rotate(-arc / 2, resample=Image.BICUBIC)  # the middle of the etching to the front
crop = rot.crop((int(c - 0.05 * PPM), int(c + 0.035 * PPM), int(c + 0.05 * PPM), int(c + 0.0625 * PPM)))
sheet = Image.new("RGB", (1024 + crop.size[0] // 2 + 30, 1024), (20, 20, 24))
sheet.paste(out, (0, 0))
sheet.paste(crop.resize((crop.size[0] // 2, crop.size[1] // 2), Image.LANCZOS).convert("RGB"), (1034, 300))
sheet.save("review/m4/record.jpg", quality=90)
print("label", out.size, "| etching", repr(et["word"]), repr(et["track"]), repr(et["take"]), f"over {arc:.0f} degrees of the dead wax")
