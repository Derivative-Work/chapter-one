"""Contact sheets: one row per still item (or clip, from 5 frames), takes labelled with their seeds, the pick framed.
From Press Create's (after Effective Immediately's; same author, MIT): this project's folders and picks.
Usage: .venv/bin/python -I scripts/contact_sheet.py <out.jpg> [thumb_h=240] [ID ...]
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PICKS = json.load(open(ROOT / "config/picks.json"))["stills"] if (ROOT / "config/picks.json").exists() else {}
OUT, TH = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 240
ids = sys.argv[3:] or sorted(p.name for p in (ROOT / "assets/gen/stills").iterdir())
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(14, TH // 13))


def frames_of(mp4, n=5):
    d = ROOT / "scratch/sheet_frames" / mp4.stem
    d.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                               capture_output=True, text=True).stdout or 1)
    out = []
    for k in range(n):
        f = d / f"{k}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{dur * (k + 0.5) / n:.3f}", "-i", str(mp4), "-frames:v", "1", str(f)])
        out.append(f)
    return out


rows = []
for pid in ids:
    for base in ("stills", "clips"):
        d = ROOT / "assets/gen" / base / pid
        if not d.exists():
            continue
        cells = []
        for p in sorted(d.glob("*.png")) + sorted(d.glob("*.mp4")):
            ims = [Image.open(f).convert("RGB") for f in (frames_of(p) if p.suffix == ".mp4" else [p])]
            strip = Image.new("RGB", (sum(int(TH * i.width / i.height) for i in ims), TH))
            x = 0
            for i in ims:
                i = i.resize((int(TH * i.width / i.height), TH))
                strip.paste(i, (x, 0))
                x += i.width
            dr = ImageDraw.Draw(strip)
            picked = PICKS.get(pid) == p.stem
            dr.rectangle([0, 0, strip.width - 1, TH - 1], outline=(230, 40, 40) if picked else (60, 60, 60), width=6 if picked else 2)
            dr.text((8, 6), p.stem + ("  PICK" if picked else ""), fill=(255, 255, 0), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
            cells.append(strip)
        if cells:
            row = Image.new("RGB", (sum(c.width for c in cells) + 8 * len(cells), TH + 8), (20, 20, 20))
            x = 0
            for c in cells:
                row.paste(c, (x, 4))
                x += c.width + 8
            rows.append(row)
sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (20, 20, 20))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
OUT.parent.mkdir(parents=True, exist_ok=True)
sheet.save(OUT, quality=88)
print(OUT, sheet.size)
