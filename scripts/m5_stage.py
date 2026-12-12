"""M5: the pictures of the W and O shots, staged for the animatic (remotion/src/Edit.tsx): each shot's M4 move
(review/m4/*_move.mp4, 960x540) as remotion/public/gen/shots/s<id>.mp4, every frame a key frame so Remotion can take
any frame, without sound. A picture that a stamp lands beside (config/edl.json has no say here: the split layout,
decisions 45) holds its last frame through the stamp's shot, so it is staged that much longer.
The sources are the ones scripts/stringout.py shows: shots 3 and 4 are two parts of one move, shot 7 the stair's trial.
Shot 42's last frame is kept as a still too (remotion/public/gen/plates/s42_last.png): the sky the chant's words lie on.
Usage: .venv/bin/python -I scripts/m5_stage.py [shot id …]   (no ids: every W and O shot; a staged file newer than
its source is kept)  ->  remotion/public/gen/shots/, timing/m5_sources.json (what each shot shows)
"""
import glob
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = json.loads((ROOT / "timing/map.json").read_text())
SHOTS = TM["shots"]
OUT = ROOT / "remotion/public/gen/shots"
OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS = 960, 540, 24
HOLD = 12  # frames past the shot's end that stay staged (the last frame held): a dissolve or a slide can run over the cut
SPLIT = json.loads((ROOT / "config/split.json").read_text())


def source(s):
    i = str(s["id"])
    if i in ("3", "4"):
        return ROOT / "review/m4/ext_s34_move.mp4", 0 if i == "3" else next(x for x in SHOTS if str(x["id"]) == "3")["frames"]
    if i == "7":
        return ROOT / "review/m4/stair_repaint_move.mp4", 0
    fs = [f for f in glob.glob(str(ROOT / f"review/m4/*_s{i}_move.mp4")) if not (i == "34" and "/ext_" in f)]
    assert len(fs) == 1, (i, fs)
    return Path(fs[0]), 0


def frames_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return int(r.stdout.strip().strip(","))


beside = {p: k for run in SPLIT["runs"] for p, k in run["pictures"] if k}  # picture -> the stamp shot that lands beside it
by_id = {str(s["id"]): s for s in SHOTS}
want = set(sys.argv[1:])
index = {}
for s in SHOTS:
    i = str(s["id"])
    if s["type"] not in ("W", "O"):
        continue
    src, first = source(s)
    n = s["frames"] + (by_id[beside[i]]["frames"] if i in beside else 0) + HOLD
    out = OUT / f"s{i}.mp4"
    index[i] = {"source": str(src.relative_to(ROOT)), "from_frame": first + 1, "frames": s["frames"], "staged": n}
    if want and i not in want:
        continue
    if not want and out.exists() and out.stat().st_mtime > src.stat().st_mtime and frames_of(out) == n:
        continue
    have = frames_of(src) - first
    assert have >= s["frames"], f"shot {i}: {src.name} has {have} frames from {first + 1}, the shot needs {s['frames']}"
    # the shot's own frames and no more (shot 3's file runs on into shot 4), then its last frame held
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf",
                    f"trim=start_frame={first}:end_frame={first + s['frames']},setpts=PTS-STARTPTS,scale={W}:{H},tpad=stop_mode=clone:stop={n - s['frames']},fps={FPS}",
                    "-frames:v", str(n), "-an", "-c:v", "libx264", "-g", "1", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], check=True)
    assert frames_of(out) == n, (i, frames_of(out), n)
    print(f"s{i}.mp4  {s['frames']} frames of {src.name}" + (f" from frame {first + 1}" if first else "") + f", held to {n}")
# The painted sky under the chant's words (shots 43-45; human interventions 43): shot 42's last frame, held.
PLATES = ROOT / "remotion/public/gen/plates"
PLATES.mkdir(parents=True, exist_ok=True)
src42, _ = source(by_id["42"])
if not want or "42" in want or not (PLATES / "s42_last.png").exists():
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src42), "-vf", f"select=eq(n\\,{by_id['42']['frames'] - 1}),scale={W}:{H}",
                    "-frames:v", "1", "-update", "1", str(PLATES / "s42_last.png")], check=True)
    print(f"plates/s42_last.png  frame {by_id['42']['frames']} of {src42.name}")
missing = [i for i in index if not (OUT / f"s{i}.mp4").exists()]
assert not missing, f"not staged: {missing}"
(ROOT / "timing/m5_sources.json").write_text(json.dumps({"_doc": "M5: what each W and O shot of the animatic shows (scripts/m5_stage.py). staged: frames in remotion/public/gen/shots/s<id>.mp4, the last frame held past the shot's own.", "shots": index}, indent=1) + "\n")
print(f"{len(index)} shots staged in {OUT.relative_to(ROOT)}")
