"""M6: the full-size frames of the W and O shots (scripts/m6_renders.sh -> renders/m6/<set>/s<shot>_NNNN.png,
1920x1080) staged for the edit (remotion/src/Edit.tsx) as remotion/public/gen/shots/s<id>.mp4, in place of the
animatic's (scripts/m5_stage.py, which puts those back): every frame a key frame, without sound, the shot's last frame
held as m5_stage.py holds it (12 frames past the cut; through the stamp's shot where a stamp lands beside the picture).
Straight from the frames, not from a review move: no second encode. Colour: 4:4:4, BT.709, tagged.
Shots 3 and 4 are two parts of one move (exterior/s34_NNNN); 29 and 74 are the joined frames. Shot 42's last frame is
kept as a still too (remotion/public/gen/plates/s42_last.png): the sky the chant's words lie on.
Usage: .venv/bin/python -I scripts/m6_stage.py [from=renders/m6] [shot id …]   (no ids: every W and O shot; a staged
file newer than its last frame is kept)  ->  remotion/public/gen/shots/, timing/m6_sources.json
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
SRC = ROOT / KV.get("from", "renders/m6")
TM = json.loads((ROOT / "timing/map.json").read_text())
SHOTS = TM["shots"]
OUT = ROOT / "remotion/public/gen/shots"
OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1920, 1080, 24
HOLD = 12
SPLIT = json.loads((ROOT / "config/split.json").read_text())
# the set each shot was rendered in: the animatic's list of sources names it (review/m4/<set>_s<id>_move.mp4)
M5 = json.loads((ROOT / "timing/m5_sources.json").read_text())["shots"]
SETS = {"ext": "exterior"}


def source(i):
    """(pattern of the frames, the first frame's number)"""
    if i in ("3", "4"):
        return SRC / "exterior/s34_%04d.png", 1 if i == "3" else next(x for x in SHOTS if str(x["id"]) == "3")["frames"] + 1
    name = Path(M5[i]["source"]).name.split("_")[0]
    return SRC / SETS.get(name, name) / f"s{i}_%04d.png", 1


def frames_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets,width,height", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    w, h, n = r.stdout.strip().strip(",").split(",")
    return int(n), int(w), int(h)


beside = {p: k for run in SPLIT["runs"] for p, k in run["pictures"] if k}
by_id = {str(s["id"]): s for s in SHOTS}
want = {a for a in sys.argv[1:] if "=" not in a}
index, not_there = {}, []
VF = f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv444p"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
for s in SHOTS:
    i = str(s["id"])
    if s["type"] not in ("W", "O") or (want and i not in want):
        continue
    pat, first = source(i)
    last = Path(str(pat) % (first + s["frames"] - 1))
    gone = [f for f in range(first, first + s["frames"]) if not Path(str(pat) % f).exists()]
    if gone:
        not_there.append(f"shot {i}: {len(gone)} of {s['frames']} frames of {pat.relative_to(ROOT)} are not there")
        continue
    n = s["frames"] + (by_id[beside[i]]["frames"] if i in beside else 0) + HOLD
    out = OUT / f"s{i}.mp4"
    index[i] = {"source": str(pat.relative_to(ROOT)), "from_frame": first, "frames": s["frames"], "staged": n}
    if not want and out.exists() and out.stat().st_mtime > last.stat().st_mtime and frames_of(out) == (n, W, H):
        continue
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", str(first), "-i", str(pat), "-frames:v", str(n), "-vf",
                    f"trim=end_frame={s['frames']},{VF},tpad=stop_mode=clone:stop={n - s['frames']}",
                    "-an", "-c:v", "libx264", "-g", "1", "-crf", "10", "-preset", "medium", *TAGS, str(out)], check=True)
    assert frames_of(out) == (n, W, H), (i, frames_of(out), n)
    print(f"s{i}.mp4  {s['frames']} frames of {pat.relative_to(ROOT)}" + (f" from frame {first}" if first > 1 else "") + f", held to {n}", flush=True)
PLATES = ROOT / "remotion/public/gen/plates"
PLATES.mkdir(parents=True, exist_ok=True)
if (not want or "42" in want) and "42" in index:
    pat, first = source("42")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(pat) % by_id["42"]["frames"], "-vf", f"scale={W}:{H}:flags=lanczos", "-frames:v", "1", "-update", "1",
                    str(PLATES / "s42_last.png")], check=True)
    print(f"plates/s42_last.png  frame {by_id['42']['frames']} of {pat.relative_to(ROOT)}")
for m in not_there:
    print(m)
if not want:
    (ROOT / "timing/m6_sources.json").write_text(json.dumps({"_doc": "M6: what each W and O shot of the full-size edit shows (scripts/m6_stage.py). staged: frames in remotion/public/gen/shots/s<id>.mp4, the last frame held past the shot's own.", "shots": index}, indent=1) + "\n")
print(f"{len(index)} shots staged at {W}x{H} in {OUT.relative_to(ROOT)}" + (f"; {len(not_there)} not there yet" if not_there else ""))
sys.exit(1 if not_there else 0)
