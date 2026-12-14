"""The louder thumbnail options (human interventions 69), beside scripts/thumbnail.sh's bare frame: frames of the
edit with loud type, a rubber stamp, a ring or an arrow set over them by code. config/thumbnails.json says which
frame, the crop and every word; no word is painted, and no frame of 78a, 78b or 78c is ever taken.

The frames are clean stills of the edit at full size, without the sung line's pad:
  PROPS='{"captions":false,"audio":false}' SCALE=1 TMPDIR="$PWD/scratch/tmp" \
    node scripts/m5_stills.mjs frames Edit <frame,...> tb        -> scratch/m5/tb_<frame>.png
(the shots staged at full size: scripts/m6_stage.py). `frames` prints that list.

A 'still' is a frame of a shot rendered again for the thumbnail alone. G1 to G4 are shot 47 (the Founder beside the
slide) with the slide's strike already drawn (its last picture, as slide= in place of slide_seq=), so that the struck
word, the book's cover, the slide's line and the Founder are in view together, which no frame of the shot has; at
3840x2160, so that a tight crop still has the thumbnail's pixels; the Founder nearer the slide with each (fig_x=).
On the CPU, as another project had the card (device=cpu, blender/world_common.py), four minutes each:
  c=assets/gen/cutouts; for x in 60 35 20 05; do scripts/capped.sh 22 blender -b --python blender/set_towertop.py -- \
    still frames=100 paint=$c/repaint_towertop_even.png clean=$c/repaint_towertop_even_clean.png \
    plate_name=repaint_towertop_even q=0.85 res=3840x2160 dest=thumbnails tile=512 spp=64 n=128 push=0.5 \
    fig=fig_founder_stage_bare fig_h=1.95 fig_x=0.$x slide=assets/gen/code/slide_47seq/slide_0128.png \
    tag=t47x$x cover=1 device=cpu; done
    -> renders/thumbnails/towertop/t47x<x>_f0100.png   (log/render_logs/thumb_t47_x<x>.log, thumb_t47_close.log)
then each under the look shot 47 has at that frame (composition LookStill; SCALE=2 keeps the still's size):
  cp renders/thumbnails/towertop/t47x20_f0100.png remotion/public/gen/thumb/
  PROPS='{"src":"gen/thumb/t47x20_f0100.png","shot":"47","local":99}' SCALE=2 TMPDIR="$PWD/scratch/tmp" \
    node scripts/m5_stills.mjs frames LookStill 0 tbx && cp scratch/m5/tbx_00000.png scratch/m5/tb_t47x20_f0100.png

Usage: .venv/bin/python -I scripts/thumbnail_bait.py [frames] [--only B,C --board <name>.jpg] [--stills scratch/m5]
  -> renders/thumbnails/chapter-one_thumbnail_<X>_<name>.png (1920x1080) and .jpg (1280x720),
     review/m6/thumbnail_options.jpg (every option, A included, and each at the size of a phone's feed)
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/thumbnails.json").read_text())
LOOK = json.loads((ROOT / "config/look.json").read_text())
SEEDS = json.loads((ROOT / "config/seeds.json").read_text())
MAP = json.loads((ROOT / "timing/map.json").read_text())
FONTS = ROOT / "remotion/public/fonts"
W, H, SS = 1920, 1080, 2          # the thumbnail's own pixels, and the supersampling it is drawn at
COL = CFG["colours"]


def look_colour(name):
    def find(d):
        for k, v in d.items():
            if k == name:
                return v
            if isinstance(v, dict):
                r = find(v)
                if r:
                    return r
    return find(LOOK)


def shot_of(frame):
    for s in MAP["shots"]:
        if s["start_frame"] <= frame < s["start_frame"] + s["frames"]:
            return str(s["id"])
    raise SystemExit(f"frame {frame} is in no shot")


def loud(size):
    f = ImageFont.truetype(str(FONTS / "Inter-VF.ttf"), int(size * SS))
    f.set_variation_by_axes([32, 900])  # optical size for display, weight Black
    return f


def rotate_onto(base, layer, cx, cy, rot):
    """Turn a layer about (cx, cy) and lay it on the picture."""
    if rot:
        layer = layer.rotate(rot, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    base.alpha_composite(layer)


def mark_type(base, m):
    sizes = m["size"] if isinstance(m["size"], list) else [m["size"]]
    sizes = (sizes * len(m["lines"]))[: len(m["lines"])] if len(sizes) == 1 else sizes
    lead = m.get("lead", 0.9)
    rows = []
    for runs, size in zip(m["lines"], sizes):
        f = loud(size)
        w = sum(f.getlength(t) for t, _ in runs)
        rows.append((runs, f, w, size * SS))
    total = sum(r[3] * lead for r in rows)
    cx, cy = m["x"] * SS, m["y"] * SS
    ink = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    y = cy - total / 2
    for runs, f, w, px in rows:
        x = {"center": cx - w / 2, "left": cx, "right": cx - w}[m.get("align", "center")]
        for t, c in runs:
            d.text((x, y + px * lead / 2), t, font=f, fill=COL[c], anchor="lm",
                   stroke_width=int(px * 0.035), stroke_fill=COL["dark"])
            x += f.getlength(t)
        y += px * lead
    # a hard offset shadow and a soft one under it, so the type holds on gold as on night
    a = ink.getchannel("A")
    dark = Image.new("RGBA", ink.size, COL["dark"])
    hard = Image.new("RGBA", ink.size, (0, 0, 0, 0))
    off = int(max(r[3] for r in rows) * 0.05)
    hard.paste(dark, (off, off), a)
    soft = Image.new("RGBA", ink.size, (0, 0, 0, 0))
    soft.paste(dark, (off, off), a.filter(ImageFilter.GaussianBlur(14 * SS)).point(lambda v: int(v * 0.75)))
    layer = Image.alpha_composite(Image.alpha_composite(soft, hard), ink)
    rotate_onto(base, layer, m["x"], m["y"], m.get("rot", 0))


def worn(mask, seed):
    """A rubber stamp's uneven ink: blotches where it did not take, and a fine grain."""
    rng = np.random.RandomState(seed)
    w, h = mask.size
    coarse = Image.fromarray((rng.rand(h // 24 + 2, w // 24 + 2) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    fine = Image.fromarray((rng.rand(h // 3 + 2, w // 3 + 2) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    c, f, a = (np.asarray(x, np.float32) / 255 for x in (coarse, fine, mask))
    keep = np.clip((c - 0.1) * 6, 0.62, 1) * np.clip((f - 0.06) * 8, 0.55, 1)  # worn, but read in a phone's feed
    return Image.fromarray((a * keep * 255).astype(np.uint8))


def mark_stamp(base, m, seed):
    size = m["size"] * SS
    f = ImageFont.truetype(str(FONTS / "SpecialElite-Regular.ttf"), int(size))
    track = size * 0.06
    widths = [sum(f.getlength(ch) + track for ch in line) - track for line in m["lines"]]
    lh = size * 1.02
    tw, th = max(widths), lh * len(m["lines"])
    pad = size * 0.34
    bw, bh = tw + 2 * pad, th + 2 * pad * 0.8
    cx, cy = m["x"] * SS, m["y"] * SS
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    if m.get("paper"):  # the slip it is stamped on, a margin wider than the stamp's rule
        pw, ph = bw + size * 0.5, bh + size * 0.5
        box = [cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2]
        sh = Image.new("L", layer.size, 0)
        ImageDraw.Draw(sh).rectangle([box[0] + 10 * SS, box[1] + 14 * SS, box[2] + 10 * SS, box[3] + 14 * SS], fill=150)
        layer.paste(Image.new("RGBA", layer.size, COL["dark"]), (0, 0), sh.filter(ImageFilter.GaussianBlur(12 * SS)))
        ImageDraw.Draw(layer).rectangle(box, fill=COL["paper"])
    mask = Image.new("L", layer.size, 0)
    d = ImageDraw.Draw(mask)
    t = max(3, int(size * 0.075))
    d.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], outline=255, width=t)
    g = t * 1.9
    d.rectangle([cx - bw / 2 + g, cy - bh / 2 + g, cx + bw / 2 - g, cy + bh / 2 - g], outline=255, width=max(2, t // 3))
    y = cy - th / 2
    for line, w in zip(m["lines"], widths):
        x = cx - w / 2
        for ch in line:
            d.text((x, y + lh / 2 + size * 0.06), ch, font=f, fill=255, anchor="lm", stroke_width=int(size * 0.034))
            x += f.getlength(ch) + track
        y += lh
    ink = Image.new("RGBA", layer.size, look_colour(m["ink"]))
    ink.putalpha(worn(mask, seed))
    layer = Image.alpha_composite(layer, ink)
    rotate_onto(base, layer, m["x"], m["y"], m.get("rot", 0))


def stroke(layer, pts, width):
    """A red line with a pale edge, as a marker over a print."""
    d = ImageDraw.Draw(layer)
    for colour, w in ((COL["white"], width + 14 * SS), (COL["red"], width)):
        d.line(pts, fill=colour, width=int(w), joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=colour)


def mark_ring(base, m):
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    cx, cy, rx, ry = (m[k] * SS for k in ("x", "y", "rx", "ry"))
    # one and a bit turns, drawn by hand: the end runs past the start, a little wide of it
    pts = []
    for i in range(141):
        a = -2.3 + (i / 140) * (2 * math.pi + 0.7)
        k = 1 + 0.07 * (i / 140)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    stroke(layer, pts, 17 * SS)
    rotate_onto(base, layer, m["x"], m["y"], m.get("rot", 0))


def mark_arrow(base, m):
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    (x0, y0), (x1, y1) = ([v * SS for v in m[k]] for k in ("from", "to"))
    dx, dy = x1 - x0, y1 - y0
    mx, my = (x0 + x1) / 2 - dy * m.get("bend", 0.2), (y0 + y1) / 2 + dx * m.get("bend", 0.2)
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
           for t in (i / 40 for i in range(41))]
    a = math.atan2(y1 - pts[-4][1], x1 - pts[-4][0])
    head = 62 * SS
    wings = [(x1 - head * math.cos(a + s), y1 - head * math.sin(a + s)) for s in (0.5, -0.5)]
    stroke(layer, pts, 20 * SS)
    stroke(layer, [wings[0], (x1, y1), wings[1]], 20 * SS)
    d = ImageDraw.Draw(layer)                      # the red once more, over the pale edges where the strokes cross
    d.line(pts, fill=COL["red"], width=20 * SS, joint="curve")
    d.line([wings[0], (x1, y1), wings[1]], fill=COL["red"], width=20 * SS, joint="curve")
    base.alpha_composite(layer)


def build(key, t, stills):
    reshot = "still" in t
    shot = t["shot"] if reshot else shot_of(t["frame"])
    assert shot not in ("78a", "78b", "78c"), "the etching and the capture are never a thumbnail"
    src = stills / (f"tb_{t['still']}.png" if reshot else f"tb_{t['frame']:05d}.png")
    if not src.exists():
        raise SystemExit(f"{src} is missing: see `frames`")
    im = Image.open(src).convert("RGB")
    k = im.width / W   # a reshot still may be larger than the frame (3840x2160, for a tight crop); the crop is in the frame's pixels
    assert im.size == (round(W * k), round(H * k)) and k >= 1, f"{src} is {im.size}: the stills are 16:9, SCALE=1 or more"
    cx, cy, z = t["crop"]
    w, h = W / z, H / z
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= W and box[3] <= H, f"{key}: the crop leaves the frame: {box}"
    if w * k < CFG["jpg_size"][0]:
        print(f"{key}: the crop is {w * k:.0f} px of the still across, less than the thumbnail's {CFG['jpg_size'][0]}")
    im = im.resize((W * SS, H * SS), Image.LANCZOS, box=[v * k for v in box])
    b, c, s = t.get("grade", [1, 1, 1])
    for enh, v in ((ImageEnhance.Brightness, b), (ImageEnhance.Contrast, c), (ImageEnhance.Color, s)):
        im = enh(im).enhance(v)
    base = im.convert("RGBA")
    for i, m in enumerate(t["marks"]):
        if m["kind"] == "type":
            mark_type(base, m)
        elif m["kind"] == "stamp":
            mark_stamp(base, m, SEEDS["thumbnails"] + i)
        elif m["kind"] == "ring":
            mark_ring(base, m)
        elif m["kind"] == "arrow":
            mark_arrow(base, m)
        else:
            raise SystemExit(f"{key}: no mark called {m['kind']}")
    out = base.convert("RGB").resize((W, H), Image.LANCZOS)
    dest = ROOT / "renders/thumbnails"
    dest.mkdir(parents=True, exist_ok=True)
    stem = dest / f"chapter-one_thumbnail_{key}_{t['name']}"
    out.save(f"{stem}.png")
    small = out.resize(tuple(CFG["jpg_size"]), Image.LANCZOS)
    small.save(f"{stem}.jpg", quality=92)
    where = f"frame {t['frame_in_shot']} of the shot, rendered again" if reshot else f"frame {t['frame']} of the edit"
    print(f"{key}  shot {shot}, {where}  -> {stem.relative_to(ROOT)}.jpg")
    return small


def board(made, name, with_a):
    """Every option at a size to judge, and under it each as small as a phone's feed shows it."""
    a = Image.open(ROOT / "renders/thumbnails/chapter-one_thumbnail_A_slam.jpg").convert("RGB")   # the bare frame: scripts/thumbnail.sh bare
    items = ([("A (the bare frame)", a)] if with_a else []) + [(k, im) for k, im in made]
    cw, ch, gap, cols = 960, 540, 28, 2
    rows = math.ceil(len(items) / cols)
    sw, sh = 246, 138
    per = (cols * cw + (cols - 1) * gap + 20) // (sw + 20)       # small ones to a row
    strip = 44 + math.ceil(len(items) / per) * (sh + 50)
    small_lab = ImageFont.truetype(str(FONTS / "Inter-VF.ttf"), 24)
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * gap, rows * (ch + 62) + strip + 2 * gap), "#1b1a1d")
    d = ImageDraw.Draw(sheet)
    lab = ImageFont.truetype(str(FONTS / "Inter-VF.ttf"), 34)
    for i, (k, im) in enumerate(items):
        x, y = gap + (i % cols) * (cw + gap), gap + (i // cols) * (ch + 62)
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x, y + ch + 8), k, font=lab, fill="#e8e4da")
    y = gap + rows * (ch + 62) + 14
    d.text((gap, y), "as small as a phone shows them:", font=ImageFont.truetype(str(FONTS / "Inter-VF.ttf"), 26), fill="#a8a49a")
    for i, (k, im) in enumerate(items):
        x, yy = gap + (i % per) * (sw + 20), y + 40 + (i // per) * (sh + 50)
        sheet.paste(im.resize((sw, sh), Image.LANCZOS), (x, yy))
        d.text((x, yy + sh + 4), k.split(" ")[0], font=small_lab, fill="#e8e4da")
    out = ROOT / "review/m6" / name
    sheet.save(out, quality=90)
    print(f"-> {out.relative_to(ROOT)}  {sheet.size}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="?", default="build", choices=["build", "frames"])
    ap.add_argument("--only")
    ap.add_argument("--stills", default="scratch/m5")
    ap.add_argument("--board", default="thumbnail_options.jpg", help="the sheet's name in review/m6; with --only, give it a name of its own")
    a = ap.parse_args()
    thumbs = CFG["thumbs"]
    if a.what == "frames":
        print(",".join(str(f) for f in sorted({t["frame"] for t in thumbs.values() if "frame" in t})))
        return
    keys = a.only.split(",") if a.only else list(thumbs)
    made = [(k, build(k, thumbs[k], ROOT / a.stills)) for k in keys]
    board(made, a.board, with_a=not a.only)


if __name__ == "__main__":
    sys.exit(main())
