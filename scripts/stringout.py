"""M4's review aid: every shot of the timing map in order, at edit time, with the edit's sound: the rendered moves of
the W and O shots (review/m4/*_move.mp4) and a plain slate for each K and R shot, which are made at M5. Not the
animatic: no look, no captions, no stamps, no capture (the Suno screen appears nowhere: shot 78b is a slate).
Usage: .venv/bin/python -I scripts/stringout.py  ->  review/m4/stringout.mp4, review/m4/stringout.txt (what each shot shows)
       .venv/bin/python -I scripts/stringout.py ids  ->  review/m4/stringout_ids.mp4: the same with a strip under the
       picture (960x576) naming the shot, the frame within the shot, the edit time and the render it comes from, so a
       note can say "shot 25, frame 37" (human interventions 34)
"""
import glob
import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TM = json.loads((ROOT / "timing/map.json").read_text())
TMP = ROOT / "scratch/stringout"
TMP.mkdir(parents=True, exist_ok=True)
FONT = next(iter(sorted(glob.glob(str(ROOT / "remotion/public/fonts/*.ttf")) + glob.glob("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))))
W, H, FPS = 960, 540, 24
IDS = "ids" in sys.argv[1:]
MONO = str(ROOT / "remotion/public/fonts/CourierPrime-Regular.ttf")


def strip(s, name):
    """The filter that adds the strip: shot, frame of the shot (from 1), edit time m:ss, source."""
    if not IDS:
        return ""
    t = TMP / f"label_{s['id']}.txt"
    f0 = s["start_frame"]
    t.write_text(f"SHOT {s['id']}   frame %{{eif:n+1:d:3}} of {s['frames']}   %{{eif:(n+{f0})/{FPS * 60}:d}}m%{{eif:mod((n+{f0})/{FPS},60):d:2}}s   {name}")
    return f",pad={W}:{H + 36}:0:0:color=0x14131a,drawtext=fontfile={MONO}:textfile={t}:x=14:y={H + 7}:fontsize=22:fontcolor=0xf0e8d0"


def run(*a):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)


def clip(src, first, n, out, label=""):
    """n frames of src from frame `first`, the last frame held if src is short."""
    run("-i", str(src), "-vf", f"trim=start_frame={first},setpts=PTS-STARTPTS,scale={W}:{H},tpad=stop_mode=clone:stop=-1,fps={FPS}{label}",
        "-frames:v", str(n), "-an", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(out))


def slate(s, out):
    im = Image.new("RGB", (W, H), (38, 36, 44))
    d = ImageDraw.Draw(im)
    d.text((60, 150), f"shot {s['id']}", font=ImageFont.truetype(FONT, 64), fill=(230, 222, 200))
    kind = {"K": "made in code at M5", "R": "the capture, placed at M5"}[s["type"]]
    d.text((60, 240), f"type {s['type']}: {kind}", font=ImageFont.truetype(FONT, 26), fill=(170, 165, 150))
    for k, line in enumerate(textwrap.wrap(s["shot"], 62)[:5]):
        d.text((60, 300 + 34 * k), line, font=ImageFont.truetype(FONT, 24), fill=(200, 195, 180))
    png = out.with_suffix(".png")
    im.save(png)
    run("-loop", "1", "-framerate", str(FPS), "-i", str(png), "-vf", "null" + strip(s, "slate"), "-frames:v", str(s["frames"]), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(out))


parts, notes = [], []
for s in TM["shots"]:
    i, out = str(s["id"]), TMP / f"{s['start_frame']:05d}_{s['id']}{'_ids' if IDS else ''}.mp4"
    if s["type"] in ("W", "O"):
        if i in ("3", "4"):
            src, first = ROOT / "review/m4/ext_s34_move.mp4", 0 if i == "3" else next(x for x in TM["shots"] if str(x["id"]) == "3")["frames"]
        elif i == "7":
            src, first = ROOT / "review/m4/stair_repaint_move.mp4", 0
        else:
            fs = [f for f in glob.glob(str(ROOT / f"review/m4/*_s{i}_move.mp4")) if not (i == "34" and "/ext_" in f)]
            assert len(fs) == 1, (i, fs)
            src, first = Path(fs[0]), 0
        clip(src, first, s["frames"], out, strip(s, src.stem.replace("_move", "") + (f" from frame {first + 1}" if first else "")))
        notes.append(f"{s['start']:8.3f} s  shot {i:>3}  {s['type']}  {src.name}")
    else:
        slate(s, out)
        notes.append(f"{s['start']:8.3f} s  shot {i:>3}  {s['type']}  slate")
    parts.append(out)
(TMP / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
run("-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-i", str(ROOT / "remotion/public/gen/edit.wav"),
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(ROOT / f"review/m4/stringout{'_ids' if IDS else ''}.mp4"))
(ROOT / "review/m4/stringout.txt").write_text("\n".join(notes) + "\n")
print(f"review/m4/stringout{'_ids' if IDS else ''}.mp4:", len(parts), "shots,", sum(s["frames"] for s in TM["shots"]), "frames")
