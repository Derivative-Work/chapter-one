"""The poses of a figure's walk as rough collages for the image model to repaint (human interventions 32; decisions 32).

Given a figure's picked walking take and words, or the take and a drawn mannequin, the model repainted the take's own
stride. So the pose is built into the picture it repaints, as the sets are (decisions 24): the take's own body above
the hem is kept where it is, its legs are painted out, and plain flat legs are drawn from the hip in the pose wanted,
in the trousers' and boots' colours. The model repaints that with the layout kept ('walk' stage of config/stills.json).
`compose` then lays the take's own upper body back over the picked repaint, so that nothing above the hem changes
from pose to pose, and only the legs are the repaint's.

Poses, angles from straight down, forward (right) positive: 1 the take's own stride; 2 passing, standing on the near
leg, the far shin trailing; 3 the stride with the legs changed over; 4 passing, standing on the far leg, the near knee
coming through. Pose 1 is repainted like the others, so that all four pairs of legs are of one length, one blue and
one pair of boots (the take's own legs are longer behind than in front, and darker); `check` draws it over the take to
fit the hip and the lengths to the painting.
Usage: .venv/bin/python -I scripts/walk_collage.py collage            -> assets/gen/poses/<fig>_walk<1..4>.png, review/m4/walk_collages.jpg
       .venv/bin/python -I scripts/walk_collage.py check              -> review/m4/walk_fit.jpg (pose 1's legs over the takes)
       .venv/bin/python -I scripts/walk_collage.py compose <fig> <n> <repaint.png>  -> assets/gen/poses/<fig>_walk<n>_whole.png
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

PICKS = json.load(open("config/picks.json"))["stills"]
OUT = Path("assets/gen/poses")
# Fitted to each picked take by eye on a grid (check): the hip under the tunic where the thighs' lines meet, lengths
# and widths in pixels of the 1024x1536 picture; hem: the legs are what the figure shows below this line.
FIGS = {
    "fig_founder": dict(hip=(548, 880), thigh=300, shin=200, sole=72, foot=205, w=(150, 112, 104, 84), boot_top=0.12,
                        trousers=(27, 27, 62), boots=(20, 19, 24),
                        hem=[(0, 1060), (345, 1060), (388, 1040), (388, 978), (1024, 978)], dark=(330, 978, 392, 1064)),
    "fig_engineer": dict(hip=(527, 872), thigh=290, shin=215, sole=70, foot=200, w=(140, 108, 96, 82), boot_top=0.78,
                         trousers=(24, 25, 52), boots=(18, 17, 20),
                         hem=[(0, 1036), (240, 1036), (300, 1062), (450, 1066), (520, 1049), (645, 1004), (1024, 1004)]),
}
# (near leg, far leg), each (thigh, shin, foot pitch: toe up positive)
POSES = {
    1: ((10, 12, 18), (-38, -24, -10)),
    2: ((0, 0, 0), (10, -50, -42)),
    3: ((-38, -24, -10), (10, 12, 18)),
    4: ((22, -22, -12), (0, 0, 0)),  # a higher knee (34) stood out beside the skirt as a box cut off at the hem
}


def take(fig):
    return Image.open(f"assets/gen/stills/{fig}/{PICKS[fig]}.png").convert("RGB")


def figure_mask(im):
    """The figure in the take, as scripts/cutouts.py finds it with soft=1: what a flood of the pale ground from the
    picture's edges does not reach, less the pale, smooth, unsaturated ground joined to that (shading, soft shadow)."""
    work, (w, h) = im.copy(), im.size
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)):
        ImageDraw.floodfill(work, xy, (255, 0, 255), thresh=46)
    a = np.asarray(work)
    mask = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    f = np.asarray(im).astype(float)
    grey = ndimage.gaussian_filter(f.mean(-1), 1.5)
    slope = np.hypot(ndimage.sobel(grey, 0), ndimage.sobel(grey, 1)) / 8
    pale = (f.min(-1) > 178) & (f.max(-1) - f.min(-1) < 26)
    ground = ndimage.binary_propagation(~mask, mask=~mask | (pale & (slope < 2.2)))
    mask = ~ndimage.binary_dilation(ground, iterations=5, mask=~mask | pale)
    lab, n = ndimage.label(mask)
    return ndimage.binary_fill_holes(lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1))))))


def below_hem(spec, size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(spec["hem"] + [(size[0], size[1]), (0, size[1])], fill=255)
    return np.asarray(m) > 0


def split(spec, im, fig_m):
    """The figure's legs and the rest of it. Below the hem line everything is leg; in `dark` (a box beside the line,
    where a thigh runs up behind a cape's corner) the dark blue pixels are too."""
    legs = fig_m & below_hem(spec, im.size)
    if "dark" in spec:
        x0, y0, x1, y1 = spec["dark"]
        a = np.asarray(im).astype(int)
        box = np.zeros_like(legs)
        box[y0:y1, x0:x1] = True
        legs |= fig_m & box & (a[..., 2] >= a[..., 0]) & (a.sum(-1) < 240)
    return legs, fig_m & ~legs


def joints(spec, thigh, shin, pitch):
    hx, hy = spec["hip"]
    knee = (hx + spec["thigh"] * math.sin(math.radians(thigh)), hy + spec["thigh"] * math.cos(math.radians(thigh)))
    ankle = (knee[0] + spec["shin"] * math.sin(math.radians(shin)), knee[1] + spec["shin"] * math.cos(math.radians(shin)))
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    rot = lambda x, y: (ankle[0] + x * c + y * s, ankle[1] - x * s + y * c)  # about the ankle
    f, d = spec["foot"], spec["sole"]
    foot = [rot(-0.24 * f, d * 0.15), rot(-0.26 * f, d), rot(0.74 * f, d), rot(0.78 * f, d * 0.62), rot(0.3 * f, d * 0.12)]
    return knee, ankle, foot


def lowest(spec, pose):
    return max(max(y for _, y in joints(spec, *leg)[2]) for leg in POSES[pose])


def taper(d, a, b, wa, wb, fill):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(a[0] + ca * wa / 2, a[1] + sa * wa / 2), (b[0] + ca * wb / 2, b[1] + sa * wb / 2),
               (b[0] - ca * wb / 2, b[1] - sa * wb / 2), (a[0] - ca * wa / 2, a[1] - sa * wa / 2)], fill=fill)
    for (x, y), w in ((a, wa), (b, wb)):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=fill)


def draw_leg(d, spec, leg, shade=1.0):
    knee, ankle, foot = joints(spec, *leg)
    wt, wk, wb, wa = spec["w"]
    tr, bo = (tuple(int(c * shade) for c in spec[k]) for k in ("trousers", "boots"))
    taper(d, spec["hip"], knee, wt, wk, tr)
    taper(d, knee, ankle, wk, wa, tr)
    t = spec["boot_top"]  # how far down the shin the boot's top is
    top = (knee[0] + (ankle[0] - knee[0]) * t, knee[1] + (ankle[1] - knee[1]) * t)
    taper(d, top, ankle, wb, wa, bo)
    d.polygon(foot, fill=bo)


def collage(fig, pose, ghost=False):
    spec, im = FIGS[fig], take(fig)
    a = np.asarray(im).astype(np.float32)
    fig_m = figure_mask(im)
    legs, upper = split(spec, im, fig_m)
    if ghost:  # pose 1 drawn half through over the take: do the drawn legs lie on the painted ones?
        over = im.convert("RGBA")
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for leg, col in ((POSES[pose][1], (0, 220, 255, 120)), (POSES[pose][0], (255, 0, 200, 120))):
            sp = dict(spec, trousers=col[:3], boots=col[:3])
            tmp = Image.new("RGBA", im.size, (0, 0, 0, 0))
            draw_leg(ImageDraw.Draw(tmp), sp, leg)
            tmp.putalpha(Image.fromarray((np.asarray(tmp)[..., 3] > 0).astype(np.uint8) * 120))
            layer = Image.alpha_composite(layer, tmp)
        ImageDraw.Draw(layer).line([(x, y) for x, y in spec["hem"]], fill=(255, 255, 0, 255), width=3)
        return Image.alpha_composite(over, layer).convert("RGB")
    # the ground carried in over the legs (and the soft shadow at the feet): a wide blur of the ground alone
    wipe = ndimage.binary_dilation(legs, iterations=14) & ~upper | below_hem(spec, im.size) & ~upper & (ndimage.binary_dilation(fig_m, iterations=40))
    known = (~ndimage.binary_dilation(fig_m, iterations=40)).astype(np.float32)
    num = np.stack([ndimage.gaussian_filter(a[..., c] * known, 60) for c in range(3)], -1)
    wt = ndimage.gaussian_filter(known, 60)[..., None]
    ground = np.where(wt > 0.02, num / np.maximum(wt, 1e-4), np.median(a[known > 0], axis=0))
    soft = ndimage.gaussian_filter(wipe.astype(np.float32), 3)[..., None]
    base = Image.fromarray((a * (1 - soft) + ground * soft).round().astype(np.uint8))
    ss = 2
    layer = Image.new("RGBA", (im.size[0] * ss, im.size[1] * ss), (0, 0, 0, 0))
    big = dict(spec, hip=tuple(v * ss for v in spec["hip"]), w=tuple(v * ss for v in spec["w"]),
               **{k: spec[k] * ss for k in ("thigh", "shin", "sole", "foot")})
    d = ImageDraw.Draw(layer)
    near, far = POSES[pose]
    draw_leg(d, big, far, 0.8)
    draw_leg(d, big, near)
    layer = layer.resize(im.size, Image.LANCZOS)
    hide = Image.fromarray((below_hem(spec, im.size) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    layer.putalpha(Image.fromarray((np.asarray(layer)[..., 3] * (np.asarray(hide) / 255.0)).astype(np.uint8)))  # no thigh showing above the hem, beside the skirt
    base.paste(layer, (0, 0), layer)
    up = Image.fromarray((ndimage.gaussian_filter(upper.astype(np.float32), 0.8) * 255).astype(np.uint8))
    base.paste(im, (0, 0), up)
    return base


mode = sys.argv[1]
OUT.mkdir(parents=True, exist_ok=True)
Path("review/m4").mkdir(parents=True, exist_ok=True)
if mode == "check":
    ims = [collage(f, 1, ghost=True).crop((0, 700, 1024, 1536)) for f in FIGS]
    sheet = Image.new("RGB", (2048, 836))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * 1024, 0))
    sheet.save("review/m4/walk_fit.jpg", quality=90)
    print("review/m4/walk_fit.jpg")
elif mode == "collage":
    sheet = Image.new("RGB", (512 * 5, 768 * len(FIGS)), (40, 40, 40))
    for j, fig in enumerate(FIGS):
        sheet.paste(take(fig).resize((512, 768), Image.LANCZOS), (0, j * 768))
        for pose in (1, 2, 3, 4):
            im = collage(fig, pose)
            im.save(OUT / f"{fig}_walk{pose}.png")
            sheet.paste(im.resize((512, 768), Image.LANCZOS), (pose * 512, j * 768))
            print(OUT / f"{fig}_walk{pose}.png", "lowest sole at y", round(lowest(FIGS[fig], pose)))
    sheet.save("review/m4/walk_collages.jpg", quality=90)
    print("review/m4/walk_collages.jpg")
elif mode == "compose":
    fig, pose, src = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    spec, im = FIGS[fig], take(fig)
    legs, upper = split(spec, im, figure_mask(im))
    rep = Image.open(src).convert("RGB").resize(im.size, Image.LANCZOS)
    # the take's own body above the hem, and a clean ground round it in place of whatever the repaint put there
    a, r = np.asarray(im).astype(np.float32), np.asarray(rep).astype(np.float32)
    above = ~below_hem(spec, im.size)
    # the trousers brought back to the take's own blue: with only the collage to go by, the model paints them brighter
    blue = lambda x: (x[..., 2] > x[..., 0] + 10) & (x[..., 2] > x[..., 1] + 6)
    own = a[legs & blue(a)]
    mine = ~above & blue(r) & (r.sum(-1) < 520)
    if own.size and mine.sum() > 500:
        gain = np.clip(own.mean(0) / r[mine].mean(0), 0.3, 1.5)
        soft = ndimage.gaussian_filter(mine.astype(np.float32), 1.5)[..., None]
        r = r * (1 - soft) + np.clip(r * gain, 0, 255) * soft
        print("trousers: gain", gain.round(2), "on", int(mine.sum()), "pixels")
    keep = ndimage.gaussian_filter((upper | above & ~ndimage.binary_dilation(legs, iterations=3)).astype(np.float32), 0.8)[..., None]
    Image.fromarray((a * keep + r * (1 - keep)).round().astype(np.uint8)).save(OUT / f"{fig}_walk{pose}_whole.png")
    print(OUT / f"{fig}_walk{pose}_whole.png")
