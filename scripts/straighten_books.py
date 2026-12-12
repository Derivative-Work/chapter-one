"""Shot 30's bookcase: rows of books that the close key painted in two pieces, set straight (human interventions 43:
"books in bookcase are torn, likely repainting geometry error"). The close key's reference was the wide painting seen
from the close camera: on the low shelves of the left bookcase the wide camera had looked down on the books' tops, so
from the close camera each book's top stood a step to the left of its spine, and the repaint kept the step. Each
scanline of such a row is slid along the shelf until its run of colours lies over the run just above the shelf.

Usage: .venv/bin/python -I scripts/straighten_books.py <paint.png> <out.png> <x0,y0,x1,y1> [...]   (one box a row: the
books between two uprights, from the dark above them to just above the shelf they stand on)
Check sheet: review/m4/library_s30_straight.jpg
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
REACH = 26  # the furthest a scanline is slid, in pixels


def straighten(im, box):
    x0, y0, x1, y1 = box
    row = im[y0:y1, x0:x1].astype(np.float32)
    h, w = row.shape[:2]
    prof = row - ndimage.uniform_filter1d(row, 61, axis=1)  # the run of colours along the shelf, without the broad light
    ref = np.median(prof[h - 22:h - 4], axis=0)
    shifts, sure = np.zeros(h), np.zeros(h, bool)
    for y in range(h):
        best, at = -1e9, 0
        for s in range(-REACH, REACH + 1):
            a = prof[y, max(0, -s):w - max(0, s)]
            b = ref[max(0, s):w - max(0, -s)]
            c = float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
            if c > best:
                best, at = c, s
        shifts[y], sure[y] = at, best > 0.35
    # a scanline with no books on it (the dark above them) goes with the nearest one that has
    idx = ndimage.distance_transform_edt(~sure, return_distances=False, return_indices=True)[0]
    shifts = ndimage.median_filter(shifts[idx], 5)
    shifts[:6] *= np.linspace(0, 1, 6)  # and the row's top edge stays where it is
    out = row.copy()
    xs = np.arange(w, dtype=np.float32)
    for y in range(h):
        for c in range(3):
            out[y, :, c] = np.interp(xs - shifts[y], xs, row[y, :, c])
    edge = np.minimum(1, np.minimum(xs, w - 1 - xs) / 8)[None, :, None]  # nothing moves at the uprights
    res = im.copy()
    res[y0:y1, x0:x1] = row * (1 - edge) + out * edge
    return res, shifts


if __name__ == "__main__":
    src, dst = ROOT / sys.argv[1], ROOT / sys.argv[2]
    boxes = [tuple(int(v) for v in b.split(",")) for b in sys.argv[3:]]
    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    res = im
    for b in boxes:
        res, sh = straighten(res, b)
        print(f"row {b}: scanlines slid by {sh.min():.0f} to {sh.max():.0f} px; from the top: {' '.join(str(int(v)) for v in sh[::8])}")
    Image.fromarray(res.round().clip(0, 255).astype(np.uint8)).save(dst)
    X0, Y0 = min(b[0] for b in boxes) - 30, min(b[1] for b in boxes) - 30
    X1, Y1 = max(b[2] for b in boxes) + 30, max(b[3] for b in boxes) + 40
    tiles = [Image.fromarray(a[max(Y0, 0):Y1, max(X0, 0):X1].round().clip(0, 255).astype(np.uint8)) for a in (im, res)]
    tiles = [t.resize((t.width * 2, t.height * 2), Image.LANCZOS) for t in tiles]
    s = Image.new("RGB", (tiles[0].width * 2, tiles[0].height))
    s.paste(tiles[0], (0, 0))
    s.paste(tiles[1], (tiles[0].width, 0))
    s.save(ROOT / "review/m4/library_s30_straight.jpg", quality=88)
