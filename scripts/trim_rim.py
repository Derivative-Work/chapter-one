"""Take a narrow pale rim off a figure cut-out without moving the figure (human interventions 64).

`scripts/derim.py` follows the rim's colour inwards from the ground, which is right for a wide painted paper border
and wrong for a hand: pale skin is of the rim's colour and is bitten into. A cut-out whose rim is the two to four
pixels of old ground left by the cutting (measured: `scripts/cutout_edges.py`, and the table this script prints)
loses that many pixels all round instead, the same everywhere, and its edge is feathered again. The canvas is kept,
so a card made from the result stands exactly where the old one stood.

Usage: .venv/bin/python -I scripts/trim_rim.py <cutout.png> <out name> [trim=3] [white=<px>] [keep=x0,y0,x1,y1] [seat=<derimmed.png>]
       trim: pixels taken off the outline all round
       white: a patch of white or pale grey of at least <px> pixels shut in by the figure (the old ground between
              two fingers) is taken out too, except inside the box `keep` (white that is the picture's own)
       seat: no trimming: a picture that derim.py made from this cut-out (and cropped) is set back on this cut-out's
             canvas, where it fits best, so that it too stands where the old card stood
The source cut-out is left as it is.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, name = Path(sys.argv[1]), sys.argv[2]
kv = dict(a.split("=", 1) for a in sys.argv[3:])
im = Image.open(src).convert("RGBA")
a = np.asarray(im).astype(int)
al = a[..., 3]
dest = Path("assets/gen/cutouts") / f"{name}.png"


def table(rgba, label):
    """How much of the band at 1 to 8 pixels in from the outline is pale grey (the old ground)."""
    solid = rgba[..., 3] > 128
    d = ndimage.distance_transform_edt(solid)
    mn = rgba[..., :3].min(2)
    pale = (mn > 110) & (rgba[..., :3].max(2) - mn < 40)
    print(f"{label:>8}: pale grey at 1..8 px in from the outline: " + " ".join(f"{100 * pale[(d > k - 1) & (d <= k)].mean():3.0f}%" for k in range(1, 9)))


table(a, "before")
if "seat" in kv:
    b = np.asarray(Image.open(kv["seat"]).convert("RGBA")).astype(int)
    h, w = b.shape[:2]
    core = b[..., 3] > 250
    best = None
    for dy in range(a.shape[0] - h + 1):
        for dx in range(a.shape[1] - w + 1):
            e = np.abs(a[dy:dy + h, dx:dx + w, :3][core][::37] - b[..., :3][core][::37]).mean()
            if best is None or e < best[0]:
                best = (e, dx, dy)
    e, dx, dy = best
    assert e < 0.5, f"the picture does not fit this cut-out anywhere (least difference {e:.2f})"
    out = np.zeros_like(a)
    out[dy:dy + h, dx:dx + w] = b
    print(f"seated at x {dx}, y {dy} (difference {e:.3f})")
    holes, n = ndimage.label(out[..., 3] <= 128)  # pin-holes derim left inside the figure: the cut-out's own pixels again
    size = ndimage.sum(out[..., 3] <= 128, holes, range(1, n + 1))
    for i in np.where(size < 60)[0]:
        ys, xs = np.where(holes == i + 1)
        print(f"hole of {int(size[i])} px at x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} filled from the cut-out")
        m_ = ndimage.binary_dilation(holes == i + 1, iterations=2)
        out[m_] = a[m_]
else:
    solid = al > 128
    if "white" in kv:
        mn = a[..., :3].min(2)
        near_white = solid & (mn > 150) & (a[..., :3].max(2) - mn < 45)  # the ground and its shade; skin is redder than this
        if "keep" in kv:  # white that is the picture's own (a bulb's hot middle)
            x0, y0, x1, y1 = (int(v) for v in kv["keep"].split(","))
            near_white[y0:y1, x0:x1] = False
        lab, n = ndimage.label(near_white)
        size = ndimage.sum(near_white, lab, range(1, n + 1))
        for i in np.where(size >= int(kv["white"]))[0]:
            ys, xs = np.where(lab == i + 1)
            print(f"shut-in white patch of {int(size[i])} px at x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} taken out")
            solid &= ~ndimage.binary_dilation(lab == i + 1, iterations=2)  # and the grey between it and the figure
    t = int(kv.get("trim", 3))
    yy, xx = np.ogrid[-t:t + 1, -t:t + 1]
    kept = ndimage.binary_erosion(solid, structure=xx * xx + yy * yy <= t * t, border_value=1)  # a figure cut by the picture's edge stays cut there
    m = np.asarray(Image.fromarray((kept * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8)))
    out = a.copy()
    out[..., 3] = np.minimum(m, al)  # never more solid than the source
lab, n = ndimage.label(out[..., 3] > 128)  # flecks left standing clear of the figure
size = ndimage.sum(out[..., 3] > 128, lab, range(1, n + 1))
for i in np.where(size < 0.0005 * size.sum())[0]:
    ys, xs = np.where(lab == i + 1)
    print(f"fleck of {int(size[i])} px at x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} taken out")
    out[..., 3][ndimage.binary_dilation(lab == i + 1, iterations=3)] = 0
table(out, "after")
Image.fromarray(out.astype("uint8"), "RGBA").save(dest)
print(dest, im.size, f"{100 * ((al > 128) & (out[..., 3] <= 128)).sum() / max((al > 128).sum(), 1):.1f}% of the cut-out taken off")
