"""The stair's climbers from other sides (human interventions 39: "more angles of the people themselves so that it makes
sense visually when they're walking up the stairs away from the camera").

scripts/walk_collage.py works out one climb (gait 'climb', WALK_N poses) and draws it in profile. Here the same climb,
pose for pose, is shown from behind (view `back`) and from three-quarters behind (view `back34`), each from a picked
take of the figure seen from that side standing straight (config/stills.json: <fig>_back, <fig>_back34):

  back     Seen from straight behind, a climb is the two lower legs going up and down below the hem: the knee comes up
           forward, away from the viewer, and the shin and boot rise with it. Each of the take's own legs is slid up
           under the hem by what that foot is nearer the hip than in a straight stand. No model: the paint is the
           take's own in every pose, so nothing flickers from pose to pose.
  back34   From three-quarters behind the legs also swing across the picture. The legs are drawn as plain flat shapes
           from the same joints, turned to this side (`collage`), the image model repaints them with the layout kept
           (config/stills.json stage notes7), and the take's own body is laid back over the picked repaint (`compose`),
           as walk_collage does in profile.

Every view's poses are in register on one canvas, with the numbers blender/world_common.walker needs, in the same
form as scripts/walk_cycle.py writes them: assets/gen/cutouts/<fig>_<view>_<gait><k>.png and
assets/gen/cutouts/<fig>_<view>_<gait>.json, with a check sheet review/m4/<fig>_<view>_<gait>.jpg.

Usage: WALK_N=16 .venv/bin/python -I scripts/climb_views.py measure <fig> <view>      -> review/m4/climb_view_fit_<fig>_<view>.jpg (the take with its legs, hem and ground marked)
       WALK_N=16 .venv/bin/python -I scripts/climb_views.py back <fig> [gait name=climbx]
       WALK_N=16 .venv/bin/python -I scripts/climb_views.py collage <fig>             -> assets/gen/poses/<fig>_back34_<gait><k>.png, _legs.png, review/m4/climb_collages_<fig>_back34.jpg
       WALK_N=16 .venv/bin/python -I scripts/climb_views.py compose <fig> [gait name] -> the cards and their numbers, from the picked repaints
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("WALK_N", "16")
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy import ndimage  # noqa: E402

import walk_collage as wcg  # noqa: E402

N = wcg.N
PICKS = json.load(open("config/picks.json"))["stills"]
CUT, POSES, PAD = Path("assets/gen/cutouts"), Path("assets/gen/poses"), 24
# Fitted by eye to each picked take (`measure` draws them): legs_from: no leg shows above this row; split: the column
# between the two legs; yaw: how far round from straight behind the take is seen (degrees; 90 is the profile).
# hip_w: the hips' width in metres. leg: which pixels of the figure below legs_from are leg, by colour.
VIEWS = {
    ("fig_engineer", "back"): dict(yaw=0, legs_from=1000, leg="dark"),
    ("fig_founder", "back"): dict(yaw=0, legs_from=1000, leg="dark"),
    ("fig_engineer", "back34"): dict(yaw=45, legs_from=1000, leg="dark"),
    ("fig_founder", "back34"): dict(yaw=60, legs_from=1000, leg="dark"),
}


def take_path(fig, view):
    item = f"{fig}_{view}"
    if f"{item}_legs" in PICKS:  # the take with its legs painted again (the Engineer's back view came with tall boots)
        item = f"{item}_legs"
    return Path(f"assets/gen/stills/{item}/{PICKS[item]}.png")


def cut_out(fig, view):
    """The take as a cut-out in its own frame (scripts/cutouts.py, soft, uncropped), its paper rim off (scripts/derim.py
    crops, so its rim test is applied here in place)."""
    name = f"{fig}_{view}_take"
    subprocess.run([sys.executable, "-I", "scripts/cutouts.py", str(take_path(fig, view)), name, "46", "soft=1", "crop=0"], check=True, capture_output=True)
    a = np.asarray(Image.open(CUT / f"{name}.png").convert("RGBA")).copy()
    rgb = a[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    out = ndimage.binary_dilation(a[..., 3] < 128, iterations=2)
    rim = (r - b > 20) & (g > 0.76 * r) & (r > 85)  # cream to tan: as scripts/walk_cycle.py's derim
    near = ndimage.distance_transform_edt(~out) <= 7
    gone = ndimage.binary_propagation(out, mask=out | (rim & near))
    keep = ndimage.binary_opening(~gone, iterations=2)
    lab, m = ndimage.label(keep)
    keep = lab == 1 + int(np.argmax(ndimage.sum(keep, lab, range(1, m + 1))))
    a[..., 3] = np.minimum(a[..., 3], (ndimage.gaussian_filter(ndimage.binary_erosion(keep).astype(np.float32), 0.9) * 255).astype(np.uint8))
    # the pale ground shut in by the figure (between an arm and the body, between the legs): of the ground's own
    # colour, which the cut-out's corners have, and in patches of some size
    src = np.asarray(Image.open(take_path(fig, view)).convert("RGB")).astype(int)
    ground = np.median(src[:40, :40].reshape(-1, 3), axis=0)
    like = ((np.abs(src - ground).max(-1) < 30) | (src.min(-1) > 165) & (src.max(-1) - src.min(-1) < 26)) & (a[..., 3] > 127)
    lab, m = ndimage.label(ndimage.binary_opening(like, iterations=2))
    for k in range(1, m + 1):
        if (lab == k).sum() > 150:
            a[..., 3] = np.where(ndimage.binary_dilation(lab == k, iterations=4), 0, a[..., 3])
    return a


def leg_mask(a, spec):
    """The legs in the cut-out: below legs_from, what is of the legs' colour (dark: trousers and boots, where the
    cloth above them is pale or gold), cleaned, and everything of the figure below the lowest row of other cloth."""
    fig = a[..., 3] > 127
    rgb = a[..., :3].astype(int)
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    dark = (rgb.sum(-1) < 300) & ~((rgb[..., 0] > rgb[..., 2] + 22) & (rgb[..., 0] > 55))
    legs = fig & (yy >= spec["legs_from"]) & dark
    legs = ndimage.binary_closing(ndimage.binary_opening(legs, iterations=2), iterations=3)
    cloth = fig & (yy >= spec["legs_from"]) & ~ndimage.binary_dilation(legs, iterations=4)
    rows = np.where(ndimage.binary_opening(cloth, iterations=3).any(1))[0]
    hem_low = int(rows.max()) if rows.size else spec["legs_from"]
    legs |= fig & (yy > hem_low + 2)
    legs = ndimage.binary_fill_holes(legs)
    lab, n = ndimage.label(legs)
    big = [k for k in range(1, n + 1) if (lab == k).sum() > 2000]
    return np.isin(lab, big), hem_low


def numbers(fig, view, a):
    """The take's scale and where its hip, legs and soles are."""
    spec = dict(VIEWS[(fig, view)])
    figm = a[..., 3] > 127
    ys, xs = np.where(figm)
    legs, hem_low = leg_mask(a, spec)
    cols = np.where(legs.any(0))[0]
    gap = np.where(~legs[hem_low + 20:].any(0))[0]
    gap = gap[(gap > cols.min()) & (gap < cols.max())]
    split = spec.get("split", int(np.median(gap)) if gap.size else int((cols.min() + cols.max()) / 2))
    pm = (ys.max() - ys.min()) / wcg.FIGS[fig]["card_m"]  # the standing figure is as tall as the profile's card
    s = pm / wcg.px_per_m(fig)  # this take's pixels to one of the profile take's
    prof = wcg.FIGS[fig]
    soles = [int(np.where(legs[:, :split].any(1))[0].max()), int(np.where(legs[:, split:].any(1))[0].max())]
    sole_y = float(np.mean(soles))
    hip_y = sole_y - (0.998 * (prof["thigh"] + prof["shin"]) + prof["sole"]) * s
    return dict(spec, legs=legs, hem_low=hem_low, split=split, pm=pm, s=s, sole_y=sole_y, hip_y=hip_y,
                cx=float((cols.min() + cols.max()) / 2), top=int(ys.min()), bottom=int(ys.max()), fig_h=int(ys.max() - ys.min()))


def ankles(fig, name, k):
    """Pose k: for the near (right) and the far (left) leg, where the ankle is from the hip in the profile take's
    pixels: forward, down; and the leg's angles."""
    out = []
    for leg_ in wcg.pose(fig, name, k):
        spec = dict(wcg.FIGS[fig], hip=(0.0, 0.0))
        knee, ankle, _foot = wcg.joints(spec, *leg_)
        out.append((ankle[0], ankle[1], knee, leg_))
    return out


def write_cards(fig, view, tag, cards, num, ground_y, g, name):
    """Cut the poses to one box and write them with their numbers (as scripts/walk_cycle.py) and a sheet."""
    alpha = np.max([c[..., 3] for c in cards], axis=0) > 8
    ys, xs = np.where(alpha)
    x0, y0 = max(0, xs.min() - PAD), max(0, ys.min() - PAD)
    x1, y1 = min(alpha.shape[1], xs.max() + PAD), min(alpha.shape[0], max(ys.max(), int(max(ground_y))) + PAD)
    W, H = int(x1 - x0), int(y1 - y0)
    ims = []
    for k, c in enumerate(cards):
        im = Image.fromarray(c[y0:y1, x0:x1], "RGBA")
        im.save(CUT / f"{fig}_{view}_{tag}{k}.png")
        ims.append(im)
    s = num["s"]
    meta = {"_doc": "scripts/climb_views.py: the poses of scripts/walk_collage.py's climb seen from another side, in register on one "
                    "canvas, with the numbers of scripts/walk_cycle.py's cards (see its _doc): the ground under the hip in each "
                    "pose, what the hip gains to a footfall, and how far ahead of the hip the landing sole's middle is, in this "
                    "canvas's pixels. yaw: how far round from straight behind the figure is seen.",
            "poses": [str(CUT / f"{fig}_{view}_{tag}{k}.png") for k in range(len(cards))], "canvas": [W, H],
            "origin_x": int(round(num["cx"] - x0)), "ground_y": [float(v - y0) for v in ground_y],
            "advance_px": g["advance"] * s, "rise_px": g["rise"] * s, "plant_px": g["plant"] * s,
            "height_ratio": H / num["fig_h"], "yaw": num["yaw"]}
    (CUT / f"{fig}_{view}_{tag}.json").write_text(json.dumps(meta, indent=1) + "\n")
    z = 0.3
    cw, ch = int(W * z), int(H * z)
    sheet = Image.new("RGB", (cw * len(ims), ch + 10), (58, 44, 92))
    d = ImageDraw.Draw(sheet)
    for k, im in enumerate(ims):
        sm = im.resize((cw, ch), Image.LANCZOS)
        sheet.paste(sm, (k * cw, 0), sm)
        gy = meta["ground_y"][k] * z
        d.line([(k * cw + 4, gy), ((k + 1) * cw - 4, gy)], fill=(255, 210, 120), width=1)
    sheet.save(f"review/m4/{fig}_{view}_{tag}.jpg", quality=90)
    print(f"{fig} {view}: {len(ims)} cards {W}x{H}, review/m4/{fig}_{view}_{tag}.jpg; hem {num['hem_low']}, legs split at {num['split']}, {num['pm']:.0f} px to a metre")


def back(fig, tag):
    view, name = "back", "climb"
    a = cut_out(fig, view)
    num = numbers(fig, view, a)
    g, s = wcg.gait(fig, name), num["s"]
    legs = ndimage.gaussian_filter(num["legs"].astype(np.float32), 0.8)
    f = a.astype(np.float32) / 255
    xx = np.mgrid[0:a.shape[0], 0:a.shape[1]][1]
    side = {"far": xx < num["split"], "near": xx >= num["split"]}  # seen from behind, the right leg (the profile's near one) is on the right
    upper = f.copy()
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    upper[..., 3] *= 1 - ndimage.gaussian_filter((ndimage.binary_dilation(num["legs"], iterations=5) | (yy > num["hem_low"] + 3)).astype(np.float32), 0.8)  # the legs with their outline
    straight = 0.998 * (wcg.FIGS[fig]["thigh"] + wcg.FIGS[fig]["shin"])
    cards, ground_y = [], []
    for k in range(N):
        (nx, ny, *_), (fx, fy, *_) = ankles(fig, name, k)
        out = np.zeros_like(f)
        # the leg whose foot is farther forward is farther from the viewer: it goes under the other
        for which, ax, ay in sorted((("near", nx, ny), ("far", fx, fy)), key=lambda t: -t[1]):
            lift = int(round((straight - ay) * s))
            piece = f.copy()
            piece[..., 3] *= legs * side[which]
            piece = np.roll(piece, -lift, axis=0)
            if lift > 0:
                piece[-lift:] = 0
            out = wcg.over(out, piece)
        out = wcg.over(out, upper)
        cards.append((np.clip(out, 0, 1) * 255).round().astype(np.uint8))
        ground_y.append(num["hip_y"] + g["ground"](2 * k / N) * s)
    write_cards(fig, view, tag, cards, num, ground_y, g, name)


HIP_W, FOOT_W = 0.19, 0.10  # metres: between the two hip joints, and a boot's width


def hull(pts):
    """The convex outline of some points (a boot seen from an angle)."""
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    cross = lambda o, a_, b_: (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])
    lo, up = [], []
    for q in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def drawn_legs(fig, name, k, num, ss=2):
    """Pose k's two legs as plain flat shapes, seen from num['yaw'] degrees round from straight behind: the joints
    of scripts/walk_collage.py's climb (forward and down from the hip), each leg set out from the middle by half the
    hips' width, turned about the vertical. Returns the layer (RGBA) at the take's size."""
    prof, s, th = wcg.FIGS[fig], num["s"], math.radians(num["yaw"])
    pmp = wcg.px_per_m(fig)
    size = (num["legs"].shape[1], num["legs"].shape[0])
    layer = Image.new("RGBA", (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    to = lambda x, y, lz: ((num["cx"] + (x * math.sin(th) + lz * math.cos(th)) * s) * ss, (num["hip_y"] + y * s) * ss)
    legs = []
    for leg_, lz in zip(wcg.pose(fig, name, k), (HIP_W / 2 * pmp, -HIP_W / 2 * pmp)):  # near: the right leg
        knee, ankle, foot = wcg.joints(dict(prof, hip=(0.0, 0.0)), *leg_)
        legs.append((ankle[0] * math.cos(th) - lz * math.sin(th), knee, ankle, foot, lz))
    for i, (_depth, knee, ankle, foot, lz) in enumerate(sorted(legs, key=lambda t: -t[0])):  # the farther leg first
        shade = 0.84 if i == 0 else 1.0
        tr, bo = (tuple(int(c * shade) for c in prof[q]) + (255,) for q in ("trousers", "boots"))
        wt, wk, wb, wa = (w * s * ss for w in prof["w"])
        hp, kn, an = to(0, 0, lz), to(*knee, lz), to(*ankle, lz)
        wcg.taper(d, hp, kn, wt, wk, tr)
        wcg.taper(d, kn, an, wk, wa, tr)
        t = prof["boot_top"]
        wcg.taper(d, (kn[0] + (an[0] - kn[0]) * t, kn[1] + (an[1] - kn[1]) * t), an, wb, wa, bo)
        fw = FOOT_W / 2 * pmp
        d.polygon(hull([to(x, y, lz + e) for x, y in foot for e in (-fw, fw)]), fill=bo)
    return layer.resize(size, Image.LANCZOS)


def upper_of(a, num):
    """The take above its hem: the legs and their outline taken off."""
    f = a.astype(np.float32) / 255
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    f[..., 3] *= 1 - ndimage.gaussian_filter((ndimage.binary_dilation(num["legs"], iterations=5) | (yy > num["hem_low"] + 3)).astype(np.float32), 0.8)
    return f


def ground_colour(fig, view):
    src = np.asarray(Image.open(take_path(fig, view)).convert("RGB")).astype(np.float32)
    return np.median(np.concatenate([src[:60, :60].reshape(-1, 3), src[:60, -60:].reshape(-1, 3)]), axis=0)


def collage(fig, name="climb"):
    view = "back34"
    a = cut_out(fig, view)
    num = numbers(fig, view, a)
    up, flat = upper_of(a, num), ground_colour(fig, view)
    ims = []
    for k in range(N):
        legs = np.asarray(drawn_legs(fig, name, k, num)).astype(np.float32) / 255
        out = np.dstack([np.broadcast_to(flat / 255, a.shape[:2] + (3,)), np.ones(a.shape[:2], np.float32)]).astype(np.float32)
        out = wcg.over(wcg.over(out, legs), up)
        im = Image.fromarray((out[..., :3] * 255).round().astype(np.uint8))
        im.save(POSES / f"{fig}_{view}_climbx{k}.png")
        Image.fromarray((legs[..., 3] * 255).astype(np.uint8)).save(POSES / f"{fig}_{view}_climbx{k}_legs.png")
        ims.append(im.resize((256, 384), Image.LANCZOS))
    sheet = Image.new("RGB", (256 * 8, 384 * math.ceil(N / 8)))
    for k, im in enumerate(ims):
        sheet.paste(im, (256 * (k % 8), 384 * (k // 8)))
    sheet.save(f"review/m4/climb_collages_{fig}_{view}.jpg", quality=88)
    print(f"review/m4/climb_collages_{fig}_{view}.jpg", N, "collages in", POSES)


def compose(fig, tag):
    """The cards of the three-quarter view: each pose's picked repaint where the legs are, the take's own body over it."""
    view, name = "back34", "climb"
    a = cut_out(fig, view)
    num = numbers(fig, view, a)
    g, s, up, flat = wcg.gait(fig, name), num["s"], upper_of(a, num), ground_colour(fig, view)
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    cards, ground_y = [], []
    for k in range(N):
        item = f"{fig}_{view}_climbx{k}"
        r = np.asarray(Image.open(f"assets/gen/stills/{item}/{PICKS[item]}.png").convert("RGB").resize((a.shape[1], a.shape[0]), Image.LANCZOS)).astype(np.float32)
        drawn = np.asarray(Image.open(POSES / f"{item}_legs.png")) > 127
        use = ndimage.gaussian_filter(((yy > num["hem_low"] - 4) | ndimage.binary_dilation(drawn, iterations=14)).astype(np.float32), 1.0)[..., None]
        whole = wcg.over(np.dstack([(r * use + flat * (1 - use)) / 255, np.ones(a.shape[:2], np.float32)]).astype(np.float32), up)
        tmp = POSES / f"{item}_whole.png"
        Image.fromarray((whole[..., :3] * 255).round().astype(np.uint8)).save(tmp)
        subprocess.run([sys.executable, "-I", "scripts/cutouts.py", str(tmp), f"{item}_cut", "46", "soft=1", "crop=0"], check=True, capture_output=True)
        c = np.asarray(Image.open(CUT / f"{item}_cut.png").convert("RGBA")).copy()
        # above the hem the take's own outline, rim off, and a thigh that comes up beside it
        own = np.maximum(a[..., 3], (ndimage.binary_dilation(drawn, iterations=8) * 255).astype(np.uint8))
        c[..., 3] = np.where(yy < num["hem_low"] - 8, np.minimum(c[..., 3], own), c[..., 3])
        # the pale ground shut in between the legs
        like = (np.abs(whole[..., :3] * 255 - flat).max(-1) < 26) & (c[..., 3] > 127) & (yy > num["hem_low"] - 8)
        lab, m = ndimage.label(ndimage.binary_opening(like, iterations=2))
        for j in range(1, m + 1):
            if (lab == j).sum() > 120:
                c[..., 3] = np.where(ndimage.binary_dilation(lab == j, iterations=4), 0, c[..., 3])
        cards.append(c)
        ground_y.append(num["hip_y"] + g["ground"](2 * k / N) * s)
    write_cards(fig, view, tag, cards, num, ground_y, g, name)


def measure(fig, view):
    a = cut_out(fig, view)
    num = numbers(fig, view, a)
    im = Image.fromarray(a, "RGBA")
    bg = Image.new("RGB", im.size, (58, 44, 92))
    bg.paste(im, (0, 0), im)
    tint = np.asarray(bg).copy()
    tint[num["legs"]] = (0.5 * tint[num["legs"]] + 0.5 * np.array([255, 60, 200])).astype(np.uint8)
    bg = Image.fromarray(tint)
    d = ImageDraw.Draw(bg)
    for y, c in ((num["hem_low"], (255, 255, 0)), (num["hip_y"], (0, 255, 255)), (num["sole_y"], (255, 160, 0))):
        d.line([(0, y), (im.size[0], y)], fill=c, width=2)
    d.line([(num["split"], num["hem_low"]), (num["split"], im.size[1])], fill=(255, 255, 255), width=2)
    d.line([(num["cx"], 0), (num["cx"], im.size[1])], fill=(120, 255, 120), width=1)
    bg.save(f"review/m4/climb_view_fit_{fig}_{view}.jpg", quality=90)
    print(f"review/m4/climb_view_fit_{fig}_{view}.jpg", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in num.items() if k != "legs"})


if __name__ == "__main__":
    mode, fig = sys.argv[1], sys.argv[2]
    if mode == "measure":
        measure(fig, sys.argv[3])
    elif mode == "back":
        back(fig, sys.argv[3] if len(sys.argv) > 3 else "climbx")
    elif mode == "collage":
        collage(fig)
    elif mode == "compose":
        compose(fig, sys.argv[3] if len(sys.argv) > 3 else "climbx")
