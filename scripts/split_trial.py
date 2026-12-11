"""The stamp shots tried side by side (human interventions 37: "let's try a version where the shot is pushed to the left
and the card goes on top to the right so that both are visible"): renders remotion/src/SplitTrial.tsx for each run of
stamps (a: shots 10 to 17 and the start of 18; b: shots 29 to 31 and the start of 32) from the shots' own moves, with
the edit's sound, at 960x540, and names each shot under the picture as scripts/stringout.py ids does.
Usage: .venv/bin/python -I scripts/split_trial.py [a] [b]  ->  review/m4/split_trial_<run>.mp4, .jpg
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = json.loads((ROOT / "timing/map.json").read_text())
SHOT = {str(s["id"]): s for s in TM["shots"]}
RUNS = {"a": (["10", "12", "14", "16", "18"], "10", "18"), "b": (["29", "30", "32"], "29", "32")}  # as in SplitTrial.tsx: the pictures, the first shot, the shot after
TAIL, FPS, W, H = 30, 24, 960, 540
MONO = str(ROOT / "remotion/public/fonts/CourierPrime-Regular.ttf")
pub = ROOT / "remotion/public/gen/trial"
pub.mkdir(parents=True, exist_ok=True)
tmp = ROOT / "scratch/split_trial"
tmp.mkdir(parents=True, exist_ok=True)
for run in (sys.argv[1:] or list(RUNS)):
    pics, first, after = RUNS[run]
    for p in pics:
        shutil.copyfile(ROOT / f"review/m4/library_s{p}_move.mp4", pub / f"s{p}.mp4")
    f0, f1 = SHOT[first]["start_frame"], SHOT[after]["start_frame"] + TAIL
    raw = tmp / f"{run}.mp4"
    subprocess.run(["npx", "remotion", "render", f"SplitTrial-{run}", str(raw), "--scale=0.5", "--crf=16", "--log=error"], check=True, cwd=ROOT)
    marks = []
    for s in TM["shots"]:
        a, b = max(s["start_frame"], f0), min(s["start_frame"] + s["frames"], f1)
        if a < b:
            t = tmp / f"label_{run}_{s['id']}.txt"
            t.write_text(f"SHOT {s['id']}   frame %{{eif:n+1-{s['start_frame'] - f0}:d:3}} of {s['frames']}   %{{eif:(n+{f0})/{FPS * 60}:d}}m%{{eif:mod((n+{f0})/{FPS},60):d:2}}s   split trial {run}")
            marks.append(f"drawtext=fontfile={MONO}:textfile={t}:x=14:y={H + 7}:fontsize=22:fontcolor=0xf0e8d0:enable='between(n,{a - f0},{b - f0 - 1})'")
    out = ROOT / f"review/m4/split_trial_{run}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-vf", f"pad={W}:{H + 36}:0:0:color=0x14131a," + ",".join(marks),
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    n = f1 - f0
    picks = [round(n * u) for u in (0.02, 0.2, 0.4, 0.6, 0.8, 0.97)]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out), "-vf", "select='" + "+".join(f"eq(n,{k})" for k in picks) + "',scale=640:-1,tile=3x2",
                    "-frames:v", "1", "-q:v", "3", str(out.with_suffix(".jpg"))], check=True)
    print(out, n, "frames")
