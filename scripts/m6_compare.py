"""M6: every full-size frame (renders/m6/<set>/s<shot>_NNNN.png) held against the animatic's frame of the same number
(renders/m4/...), the full-size one brought down to the animatic's size first. The two were rendered apart (64
samples and tiles against 16 or 24 samples), so they are never the same to the pixel; a frame that is far from its
neighbours' figure is a fault (a missing card, a black tile, a frame from another command).
Usage: .venv/bin/python -I scripts/m6_compare.py [every=1] [jobs=4] [worst=12]
  -> a line a shot (frames compared, the mean and the largest of the frames' mean differences, the share of pixels
     more than 40 apart in the worst frame), the frames furthest from their shot's median, and
     review/m6/compare.jpg: for each of those the animatic's frame, the full-size frame, the difference four times
     over. Results are kept in log/render_logs/m6_compare.json: a second run looks only at new frames.
"""
import glob
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

KV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
EVERY, JOBS, WORST = int(KV.get("every", 1)), int(KV.get("jobs", 4)), int(KV.get("worst", 12))
KEEP = Path("log/render_logs/m6_compare.json")
OLD = {"stair/s7": "stair/rpmove", "exterior/s34": "exterior/frames/s34", "exterior/s34a": "exterior/frames/s34a", "exterior/s34b": "exterior/frames/s34b",
       "exterior/s34c": "exterior/frames/s34c", "book/s29a": "book/frames/s29a", "book/s29b": "book/frames/s29b"}


def old_of(p):
    tag, fr = re.fullmatch(r"(s\w+)_(\d{4})", p.stem).groups()
    key = f"{p.parent.name}/{tag}"
    return Path("renders/m4") / (OLD.get(key, key) + f"_{fr}.png")


def pair(f):
    p = Path(f)
    old = old_of(p)
    if not old.exists():
        return f, None
    a = Image.open(old).convert("RGB")
    b = Image.open(p).convert("RGB").resize(a.size, Image.BOX)
    d = np.abs(np.asarray(a).astype(np.int16) - np.asarray(b).astype(np.int16))
    return f, (float(d.mean()), float((d.max(axis=2) > 40).mean()), float(np.asarray(b).mean()))


if __name__ == "__main__":
    kept = json.loads(KEEP.read_text()) if KEEP.exists() else {}
    files = sorted(glob.glob("renders/m6/*/s*_[0-9][0-9][0-9][0-9].png"))[::EVERY]
    new = [f for f in files if f not in kept or kept[f] is None]
    with Pool(JOBS) as pool:
        for f, r in pool.imap_unordered(pair, new, chunksize=8):
            kept[f] = r
    KEEP.write_text(json.dumps(kept, indent=0, sort_keys=True))
    shots = {}
    for f in files:
        p = Path(f)
        shots.setdefault(f"{p.parent.name}/{p.stem[:-5]}", []).append((f, kept[f]))
    far = []
    for s, rows in sorted(shots.items()):
        got = [(f, r) for f, r in rows if r]
        if not got:
            print(f"{s:22s} {len(rows):4d} frames, none in renders/m4 to hold them against")
            continue
        m = np.array([r[0] for _, r in got])
        w = int(m.argmax())
        dark = [Path(f).stem for f, r in got if r[2] < 2.0]
        print(f"{s:22s} {len(got):4d} of {len(rows):4d} frames  mean {m.mean():5.2f}  largest {m.max():5.2f} ({Path(got[w][0]).stem}, "
              f"{100 * got[w][1][1]:.1f} % over 40)" + (f"  BLACK: {dark[:6]}" if dark else ""))
        med = float(np.median(m))
        far += [(float(x - med), f, r) for x, (f, r) in zip(m, got)]
    far.sort(reverse=True)
    seen, pick = set(), []
    for d, f, r in far:  # the furthest frame of each shot, the worst shots first
        s = Path(f).stem[:-5]
        if s not in seen:
            seen.add(s)
            pick.append((d, f, r))
    pick = pick[:WORST]
    print("furthest from their shot's median:")
    for d, f, r in pick:
        print(f"  +{d:5.2f}  {f}  (mean {r[0]:.2f})")
    if pick:
        w, h = 640, 360
        sheet = Image.new("RGB", (3 * w, len(pick) * h))
        dr = ImageDraw.Draw(sheet)
        for i, (d, f, r) in enumerate(pick):
            a = Image.open(old_of(Path(f))).convert("RGB")
            b = Image.open(f).convert("RGB").resize(a.size, Image.BOX)
            dd = np.clip(np.abs(np.asarray(a).astype(np.int16) - np.asarray(b).astype(np.int16)) * 4, 0, 255).astype(np.uint8)
            for j, im in enumerate((a, b, Image.fromarray(dd))):
                sheet.paste(im.resize((w, h), Image.LANCZOS), (j * w, i * h))
            dr.text((6, i * h + 4), f"{Path(f).stem}: mean {r[0]:.2f}, +{d:.2f} over the shot's median", fill=(255, 255, 0))
        sheet.save("review/m6/compare.jpg", quality=85)
        print("review/m6/compare.jpg")
