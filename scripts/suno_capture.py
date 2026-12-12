"""The capture of the Suno page, cut for the edit (shots 78b, 78c; config/capture.json; human interventions 47).
Nothing is redrawn: the recording's own pixels, cropped to the page, at the recording's own speed.
  remotion/public/gen/capture/suno_78b.mp4   the seconds up to `ends_s`, as long as shot 78b, 24 fps, every frame a key frame
  remotion/public/gen/capture/suno_78c.png   the frame at `ends_s`, which shot 78c holds
  review/m5/capture.jpg                      that frame with each view outlined and each phrase's boxes drawn
Usage: .venv/bin/python -I scripts/suno_capture.py
"""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "config/capture.json").read_text())
TM = json.loads((ROOT / "timing/map.json").read_text())
n = next(s["frames"] for s in TM["shots"] if str(s["id"]) == "78b")
x, y, w, h = C["page"]
out = ROOT / "remotion/public/gen/capture"
out.mkdir(parents=True, exist_ok=True)
t0 = C["ends_s"] - n / 24
vf = f"fps=24,crop={w}:{h}:{x}:{y}"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ROOT / C["source"]), "-ss", f"{t0:.4f}", "-vf", vf, "-frames:v", str(n), "-an",
                "-c:v", "libx264", "-g", "1", "-crf", "12", "-pix_fmt", "yuv420p", str(out / "suno_78b.mp4")], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ROOT / C["source"]), "-ss", f"{C['ends_s']:.4f}", "-vf", vf, "-frames:v", "1", "-update", "1",
                str(out / "suno_78c.png")], check=True)
im = Image.open(out / "suno_78c.png").convert("RGB")
assert im.size == (w, h), im.size
d = ImageDraw.Draw(im)
for name, (vx, vy, vw) in C["views"].items():
    d.rectangle((vx + 3, vy + 3, vx + vw - 3, vy + vw * 9 / 16 - 3), outline=(90, 200, 255), width=6)
    d.text((vx + 16, vy + 12), name, fill=(90, 200, 255))
for p in C["phrases"]:
    for bx, by, bw, bh in p["boxes"]:
        d.rectangle((bx - 6, by - 4, bx + bw + 6, by + bh + 4), outline=(255, 226, 74), width=3)
(ROOT / "review/m5").mkdir(parents=True, exist_ok=True)
im.resize((w // 2, h // 2), Image.LANCZOS).save(ROOT / "review/m5/capture.jpg", quality=90)
print(f"suno_78b.mp4: {n} frames from {t0:.2f} s; suno_78c.png at {C['ends_s']} s; page {w}x{h} at ({x}, {y})")
