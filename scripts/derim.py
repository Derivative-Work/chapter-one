"""Take the painted paper rim (and any painted glow) off a figure cut-out (production log 56: some takes paint the
figure as a paper cut-out with a pale peach border, and the candle's light as a pale disk; both show as a hard pale
edge against a dark room).

From the transparent ground inwards, every pixel of the rim's colour (pale peach: bright red, middling green, less
blue) that is joined to the ground is made transparent; the grey, blue, brown and black of the figure are not of that colour and stop
it, and the cream of a candle and the orange of its flame are kept with `keep` pixels round them. The edge is then drawn in a pixel and feathered, and the picture
cropped. The source cut-out is left as it is.
Usage: .venv/bin/python -I scripts/derim.py <cutout.png> <out name> [reach=40] [keep=3] [grey=<spread>] [floor=150] [shut=<px>]
       reach: how far in from the ground, in pixels, the rim's colour is followed (a glow reaches farther than a rim)
       grey: the rim is a border of the pale ground itself, a little shaded (a painted paper edge or soft shadow), and
       not peach: pale pixels whose three colours lie within <spread> of each other are rim instead
       floor: with grey, how dark the rim may be (its least colour value; a shaded rim goes down to 120)
       shut: with grey, a patch of the rim's colour of at least <px> pixels shut in by the figure (the ground seen
       between a strap and a back) is taken out too
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, name = Path(sys.argv[1]), sys.argv[2]
kv = dict(a.split("=", 1) for a in sys.argv[3:])
REACH, KEEP = int(kv.get("reach", 40)), int(kv.get("keep", 3))
im = Image.open(src).convert("RGBA")
a = np.asarray(im).astype(int)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
out = ndimage.binary_dilation(al < (200 if "grey" in kv else 128), iterations=4)  # past the feathered edge, which has the old ground's grey
rim = (r > 205) & (g > 150) & (g < 236) & (b > 70) & (b < 200) & (r - b > 45)
rim |= (r > 215) & (b > 165) & (r - b < 80)  # the old ground shut in between the figure and its rim, tinted by a glow
if "grey" in kv:
    rim = (np.minimum(np.minimum(r, g), b) > int(kv.get("floor", 150))) & (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < int(kv["grey"]))
light = ndimage.binary_dilation((g > 236) & (r > 236) | (r > 215) & (b < 70), iterations=KEEP)  # wax and flame, and the glow right at them
near = ndimage.distance_transform_edt(~out) <= REACH
gone = ndimage.binary_propagation(out, mask=out | (rim & near)) & ~light  # through the glow, then the candle put back
if "shut" in kv:
    lab, n = ndimage.label(rim & ~gone & (al > 128))
    size = ndimage.sum(rim, lab, range(1, n + 1))
    for i in np.where(size >= int(kv["shut"]))[0]:
        ys, xs = np.where(lab == i + 1)
        print(f"shut-in patch of {int(size[i])} px at x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} taken out")
        gone |= lab == i + 1
keep = ndimage.binary_opening(~gone, iterations=2)  # threads of rim left between two bites
lab, n = ndimage.label(keep)
size = ndimage.sum(keep, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.where(size > 120)[0])  # the figure, and a flame standing clear of it
m = Image.fromarray((keep * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
res = im.copy()
res.putalpha(Image.fromarray(np.minimum(np.asarray(m), al).astype("uint8")))  # never more solid than the source
ys, xs = np.where(np.array(m) > 8)
res = res.crop((max(0, xs.min() - 24), max(0, ys.min() - 24), min(im.size[0], xs.max() + 24), min(im.size[1], ys.max() + 24)))
dest = Path("assets/gen/cutouts") / f"{name}.png"
res.save(dest)
print(dest, res.size, f"{100 * (gone & ~out).sum() / max((~out).sum(), 1):.1f}% of the cut-out taken off")
