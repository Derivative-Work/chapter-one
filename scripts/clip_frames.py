"""A clip of an ink drawing (scripts/clips.py) as frames for the edit, and a sheet to pick a take by.

  .venv/bin/python -I scripts/clip_frames.py sheet <clip id>            -> review/m5/clip_<id>.jpg: every take, twelve frames each
  .venv/bin/python -I scripts/clip_frames.py frames <clip id> <seed>    -> remotion/public/gen/margins/<id>/f_0000.jpg ...,
                                                                         and config/clips.json's clip gets "pick" and "edit_frames"

frames: the video model greys the paper and softens the ink a little from frame to frame. Each frame is brought back
to the drawing's own two tones: its paper to white (the frame's own bright level), its ink to the still's ink colour,
so that it lies on the page as the still does (multiplied onto the paper: remotion/src/components/Marginalia.tsx).
It also prints how far the picture as a whole wanders from the first frame (the camera is asked to stand still).
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CFG_PATH = ROOT / "config/clips.json"
CFG = json.load(open(CFG_PATH))
mode, cid = sys.argv[1], sys.argv[2]
C = CFG["clips"][cid]
takes = sorted((ROOT / "assets/gen/clips" / cid).glob(f"{cid}_s*.mp4"))


def read(path):
    cap, out = cv2.VideoCapture(str(path)), []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        out.append(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    return out


if mode == "sheet":
    rows = []
    for t in takes:
        fr = read(t)
        idx = np.linspace(0, len(fr) - 1, 12).round().astype(int)
        tiles = [cv2.resize(fr[i], (208, 312), interpolation=cv2.INTER_AREA) for i in idx]
        for i, tl in zip(idx, tiles):
            cv2.putText(tl, f"{t.stem.split('_s')[-1]} f{i}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 0, 0), 1)
        rows.append(np.concatenate(tiles, 1))
        print(f"{t.name}: {len(fr)} frames")
    dest = ROOT / f"review/m5/clip_{cid}.jpg"
    Image.fromarray(np.concatenate(rows, 0)).save(dest, quality=88)
    print(dest.relative_to(ROOT))
    sys.exit(0)

seed = sys.argv[3]
src = ROOT / "assets/gen/clips" / cid / f"{cid}_s{seed}.mp4"
fr = read(src)
still = np.asarray(Image.open(ROOT / C["image"]).convert("RGBA")).astype(np.float32)
ink = (still[..., :3] * still[..., 3:]).sum((0, 1)) / still[..., 3].sum()  # the still's ink colour
out = ROOT / "remotion/public/gen/margins" / cid
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("f_*.jpg"):
    old.unlink()
g0 = cv2.resize(cv2.cvtColor(fr[0], cv2.COLOR_RGB2GRAY), None, fx=0.5, fy=0.5).astype(np.float32)
win = cv2.createHanningWindow(g0.shape[::-1], cv2.CV_32F)
drift = []
for i, f in enumerate(fr):
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
    paper, dark = np.percentile(g, 90), np.percentile(g, 0.5)
    L = np.clip((g - dark) / max(paper - dark, 1) , 0, 1) ** 1.15  # 0 the ink, 1 the paper
    rgb = ink[None, None] + (255 - ink[None, None]) * L[..., None]
    Image.fromarray(rgb.round().clip(0, 255).astype(np.uint8)).save(out / f"f_{i:04d}.jpg", quality=93)
    (dx, dy), _ = cv2.phaseCorrelate(g0, cv2.resize(g, None, fx=0.5, fy=0.5), win)
    drift.append(2 * np.hypot(dx, dy))
print(f"{src.name}: {len(fr)} frames -> {out.relative_to(ROOT)}; the picture wanders at most {max(drift):.1f} px from the first frame (at frame {int(np.argmax(drift))}), {drift[-1]:.1f} px at the end")
C["pick"], C["edit_frames"] = int(seed), len(fr)
CFG_PATH.write_text(json.dumps(CFG, indent=1, ensure_ascii=False) + "\n")
