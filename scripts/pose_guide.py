"""Pose guides for the walking figures (human interventions 32; decisions 32): a plain grey jointed mannequin in side
profile facing right, drawn by code in each of the four poses of one walk, at the size and place the figures' picked
takes stand in their 1024x1536 pictures. Each is the second reference of a 'walk' item in config/stills.json: the image
model, given only the picked take and words, repainted the take's own pose.

Poses: 1 stride, near leg forward (the picked takes' pose; drawn for the sheet only); 2 passing, standing on the near
leg; 3 stride, far leg forward; 4 passing, standing on the far leg with the near knee coming through. The near limbs
are dark grey, the far ones pale. Angles are from straight down, forward positive.
Writes assets/gen/poses/walk<1..4>.png and review/m4/walk_guides.jpg.
Usage: .venv/bin/python -I scripts/pose_guide.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

W, H, SS = 1024, 1536, 2
TOP, SOLE, CX = 95, 1450, 500  # the crown of the head and the soles, as the picked takes stand
STAT = SOLE - TOP  # stature standing straight
HEAD, SHOULDER, HIP = 0.13 * STAT, 0.19 * STAT, 0.50 * STAT
THIGH, SHIN, ANKLE, FOOT = 0.24 * STAT, 0.22 * STAT, 0.04 * STAT, 0.13 * STAT
UPPER, FORE = 0.17 * STAT, 0.19 * STAT
GROUND, NEAR, BODY, FAR = (226, 226, 222), (96, 96, 100), (132, 132, 136), (176, 176, 180)

# name: (near leg (thigh, shin, foot pitch), far leg, near arm (upper, forearm), far arm)
POSES = {
    1: ((24, 18, 14), (-20, -38, -30), (-24, -10), (22, 42)),
    2: ((0, 0, 0), (12, -48, -40), (-4, 6), (4, 14)),
    3: ((-20, -38, -30), (24, 18, 14), (22, 42), (-24, -10)),
    4: ((34, -30, -18), (0, 0, 0), (4, 14), (-4, 6)),
}


def leg(hip, thigh, shin, pitch):
    knee = (hip[0] + THIGH * math.sin(math.radians(thigh)), hip[1] + THIGH * math.cos(math.radians(thigh)))
    ankle = (knee[0] + SHIN * math.sin(math.radians(shin)), knee[1] + SHIN * math.cos(math.radians(shin)))
    heel = (ankle[0] - 0.25 * FOOT * math.cos(math.radians(pitch)) + ANKLE * math.sin(math.radians(pitch)) * 0,
            ankle[1] + ANKLE * 0.6)
    toe = (heel[0] + FOOT * math.cos(math.radians(pitch)), heel[1] - FOOT * math.sin(math.radians(pitch)))
    return knee, ankle, heel, toe


def lowest(pose):
    return max(max(p[1] for p in leg((0, 0), *l)[2:]) for l in pose[:2])


def limb(d, pts, width, fill):
    pts = [(x * SS, y * SS) for x, y in pts]
    d.line(pts, fill=fill, width=int(width * SS), joint="curve")
    for x, y in pts:
        r = width * SS / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def draw(n):
    near_leg, far_leg, near_arm, far_arm = POSES[n]
    im = Image.new("RGB", (W * SS, H * SS), GROUND)
    d = ImageDraw.Draw(im)
    hip = (CX, SOLE - 0.02 * STAT - lowest(POSES[n]))  # the lower foot stands on the ground: a stride sits lower
    sh = (CX + 0.012 * STAT, hip[1] - (HIP - SHOULDER))

    def arm(upper, fore):
        el = (sh[0] + UPPER * math.sin(math.radians(upper)), sh[1] + UPPER * math.cos(math.radians(upper)))
        return [sh, el, (el[0] + FORE * math.sin(math.radians(fore)), el[1] + FORE * math.cos(math.radians(fore)))]

    def whole_leg(l, fill):
        knee, ankle, heel, toe = leg(hip, *l)
        limb(d, [hip, knee], 0.085 * STAT, fill)
        limb(d, [knee, ankle], 0.065 * STAT, fill)
        limb(d, [heel, toe], 0.045 * STAT, fill)
        limb(d, [ankle, heel], 0.05 * STAT, fill)

    limb(d, arm(*far_arm), 0.05 * STAT, FAR)
    whole_leg(far_leg, FAR)
    limb(d, [(sh[0], sh[1] + 0.03 * STAT), (hip[0], hip[1] - 0.02 * STAT)], 0.15 * STAT, BODY)
    hc = (sh[0] + 0.01 * STAT, sh[1] - 0.045 * STAT - HEAD / 2)
    limb(d, [sh, hc], 0.05 * STAT, BODY)
    d.ellipse([(hc[0] - HEAD / 2) * SS, (hc[1] - HEAD / 2) * SS, (hc[0] + HEAD / 2) * SS, (hc[1] + HEAD / 2) * SS], fill=BODY)
    d.polygon([((hc[0] + HEAD * 0.42) * SS, (hc[1] - HEAD * 0.12) * SS), ((hc[0] + HEAD * 0.68) * SS, (hc[1] + HEAD * 0.1) * SS),
               ((hc[0] + HEAD * 0.4) * SS, (hc[1] + HEAD * 0.2) * SS)], fill=BODY)  # a nose: which way it faces
    whole_leg(near_leg, NEAR)
    limb(d, arm(*near_arm), 0.05 * STAT, NEAR)
    return im.resize((W, H), Image.LANCZOS)


out = Path("assets/gen/poses")
out.mkdir(parents=True, exist_ok=True)
sheet = Image.new("RGB", (W * 4 // 2, H // 2), GROUND)
for n in POSES:
    im = draw(n)
    im.save(out / f"walk{n}.png")
    sheet.paste(im.resize((W // 2, H // 2), Image.LANCZOS), ((n - 1) * W // 2, 0))
Path("review/m4").mkdir(parents=True, exist_ok=True)
sheet.save("review/m4/walk_guides.jpg", quality=90)
print("assets/gen/poses/walk1..4.png", "review/m4/walk_guides.jpg")
