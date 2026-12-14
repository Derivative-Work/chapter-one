"""M4, the top of the tower: a round arcaded room under a conical timber roof, with the spiral stair's arrival built in
(human interventions 19: the picked painting set_towertop_v3_s1109 has no stair). Shots 47, 49 and 54.

  blender -b --python blender/set_towertop.py -- plate [res=1536x864] [cam=wide|arms]     the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_towertop.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]
      [slide=<picture>] [slide_seq=<folder of one picture a frame>] [fig=<cut-out> fig_h= fig_x= fig_y=] [cast=48] [push=0.42]
      [belt=<crystal cut-out> box3d=1 shot=52]  (crystals ride the card in the pool, a belt, and drop into a built box; box=<cut-out>: the box as a card, as at first)

Built (decisions 23): a boarded floor with the stairwell cut out of it (the last six steps of the stair, its central
column rising through the floor as a newel, a low stone kerb round the well), a parapet, eighteen columns carrying
round arches in a wall with depth, a conical roof on rafters, and a blank cloth hung at the back for the slide (its
words come from code). Run under scripts/capped.sh.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
wc.CARD_COVER = KV.get("cover", "0") == "1" and not KV.get("fig_strokes")  # cover=1: every card keeps its picture's own soft edge (wc.cutout_card; human interventions 64: an outline cut cell by cell shows in steps at full size); not with a stroked card, whose strokes would lie on the clear cells too
Q = float(KV.get("q", 1.0))
PAINT, PLATE = KV.get("paint"), MODE == "plate"
S = wc.start("m4_towertop", frames=int(KV.get("n", 120)), strokes=False)
R_IN, R_OUT = 3.6, 3.9  # the wall's faces
# The arcade and the slide follow the picked repaint, not the first build (CLAUDE.md: geometry is fitted to the picked
# picture): scripts/fit_arcade.py reads each painted opening's place, width, springing and rise, and the cloth's size.
FIT = json.load(open(ROOT / "config/towertop_fit.json")) if (ROOT / "config/towertop_fit.json").exists() and KV.get("fit", "1") == "1" else None
Z_SILL, Z_SPRING, Z_WALL, Z_APEX = (FIT["z_sill"] if FIT else 0.9), 2.3, 3.3, 6.3
N_ARCH = 18
OPENINGS = FIT["openings"] if FIT else [dict(centre=360 / N_ARCH * (i + 0.5), half=360 / N_ARCH * 0.36, spring=Z_SPRING, rise=1.0) for i in range(N_ARCH)]
R_STAIR, R_COL, RISE, DA = 2.2, 0.45, 0.172, 20.0  # as in set_stair.py
WELL = (100.0, 220.0)  # the stairwell: six steps of 20 degrees; the top step is at 220 (front left), going down and away to the back


def polar(a_deg, r, z):
    a = math.radians(a_deg)
    return Vector((r * math.cos(a), r * math.sin(a), z))


stone, stone_d = wc.flat_mat("stone", (0.82, 0.66, 0.36)), wc.flat_mat("stone_dark", (0.5, 0.4, 0.25))
wood, wood_d = wc.flat_mat("wood", (0.36, 0.2, 0.1)), wc.flat_mat("wood_dark", (0.16, 0.09, 0.05))
cloth = wc.flat_mat("cloth", (0.85, 0.82, 0.74))
parts = []

# ---- floor: boards, with the stairwell cut out ----
NA, NR = 180, 14
verts, faces = [], []
for j in range(NR + 1):
    for i in range(NA):
        verts.append(polar(360 * i / NA, R_IN * j / NR if j else 0.001, 0.0))
for j in range(NR):
    for i in range(NA):
        a_mid, r_mid = 360 * (i + 0.5) / NA, R_IN * (j + 0.5) / NR
        if WELL[0] < a_mid < WELL[1] and r_mid < R_STAIR:
            continue
        faces.append((j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i))
parts.append(wc.solid("floor", verts, faces, wood))

# ---- the stair's arrival: six steps down, the well's wall, the newel, the kerb ----
verts, faces = [], []
n_steps = int((WELL[1] - WELL[0]) / DA)
for k in range(n_steps):
    a1 = WELL[1] - k * DA
    a0, z = a1 - DA, -(k + 1) * RISE
    for (ra, rb) in ((R_COL, (R_COL + R_STAIR) / 2), ((R_COL + R_STAIR) / 2, R_STAIR)):
        n = len(verts)
        verts += [polar(a0, ra, z), polar(a0, rb, z), polar(a1, rb, z), polar(a1, ra, z), polar(a1, ra, z + RISE), polar(a1, rb, z + RISE)]
        faces += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 5, n + 4)]
parts.append(wc.solid("steps", verts, faces, stone))
Z_PIT = -(n_steps + 1) * RISE
well = [wc.lathe("well_wall", [(R_STAIR, Z_PIT), (R_STAIR, 0.0)], n=120, mat=stone_d),
        # fitted to the painted newel (human interventions 35; decisions 28): a drum 0.42 m in radius under a flat top
        # of 0.48 m at 0.45 m, measured by laying the key camera's rings over the repaint; it had a wider cap and a cone
        wc.lathe("newel", [(R_COL, Z_PIT), (R_COL, 0.0), (0.42, 0.0), (0.42, 0.40), (0.48, 0.42), (0.48, 0.45), (0.0, 0.45)], n=32, mat=stone),
        wc.lathe("pit", [(0.01, Z_PIT), (R_STAIR, Z_PIT)], n=48, mat=wood_d)]
verts, faces = [], []
NK = 40
# Fitted to the painted kerb (human interventions 43: "the stairwell is bleeding onto the floor around it"): its
# top is 0.30 m wide in the repaint, measured by laying the key camera's rings over it; built 0.16 m wide, the
# outer half of the painted top lay on the floor and slid over it in every move.
KERB_W = float(KV.get("kerb_w", 0.30))
for (ri, ro, a_from, a_to) in ((R_STAIR, R_STAIR + KERB_W, WELL[0], WELL[1]),):  # the kerb along the well's outer arc
    for i in range(NK + 1):
        a = a_from + (a_to - a_from) * i / NK
        verts += [polar(a, ri, 0.0), polar(a, ri, 0.42), polar(a, ro, 0.42), polar(a, ro, 0.0)]
    for i in range(NK):
        b = i * 4
        faces += [(b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3)]
kerb = wc.solid("kerb", verts, faces, stone)
a_low = math.radians(WELL[0])  # and across the well's low end, where the steps go under the floor
kerb_end = wc.obox("kerb_end", polar(WELL[0], (R_COL + R_STAIR + KERB_W) / 2, 0.21), (math.cos(a_low), math.sin(a_low), 0), (-math.sin(a_low), math.cos(a_low), 0), (0, 0, 1),
                   (R_STAIR + KERB_W - R_COL, 0.16, 0.42), stone)
parts += well + [kerb, kerb_end]

# ---- parapet, columns and arches: one wall with depth, the openings cut out of it ----
parts.append(wc.lathe("parapet", [(R_IN, 0.0), (R_IN, Z_SILL - 0.06), (R_IN - 0.06, Z_SILL - 0.06), (R_IN - 0.06, Z_SILL), (R_OUT + 0.06, Z_SILL), (R_OUT + 0.06, Z_SILL - 0.06),
                                 (R_OUT, Z_SILL - 0.06), (R_OUT, -0.5)], n=144, mat=stone))
WRES = int(KV.get("wall_res", 2))  # the wall's cells: fine enough that an arch's edge is a curve at the close key's size, not steps
NAW, NZW = 1440 * WRES, 100 * WRES
BAY = 360 / N_ARCH


def in_opening(a, z):
    """Is this point of the wall (degrees round it, height) inside one of the openings?"""
    for o in OPENINGS:
        da = abs((a - o["centre"] + 180) % 360 - 180)
        if da < o["half"]:
            s = math.radians(da) * (R_IN + R_OUT) / 2
            r_arc = math.radians(o["half"]) * (R_IN + R_OUT) / 2  # the arch's half-width in metres along the wall
            return z < o["spring"] or (s / r_arc) ** 2 + ((z - o["spring"]) / (r_arc * o["rise"])) ** 2 < 1
    return False


verts, faces = [], []
for j in range(NZW + 1):
    for i in range(NAW):
        verts.append(polar(360 * i / NAW, R_IN, Z_SILL + (Z_WALL - Z_SILL) * j / NZW))
for j in range(NZW):
    for i in range(NAW):
        if not in_opening(360 * (i + 0.5) / NAW, Z_SILL + (Z_WALL - Z_SILL) * (j + 0.5) / NZW):
            faces.append((j * NAW + i, j * NAW + (i + 1) % NAW, (j + 1) * NAW + (i + 1) % NAW, (j + 1) * NAW + i))
arcade = wc.solid("arcade", verts, faces, stone)
sol = arcade.modifiers.new("depth", "SOLIDIFY")
sol.thickness, sol.offset = R_OUT - R_IN, 1.0
wc.activate(arcade)
bpy.ops.object.modifier_apply(modifier="depth")
parts.append(arcade)
# cap=<its middle above the springing (negative: below)>,<height>,<overhang>: for the columns the painting does not show
_cd = FIT.get("cap_default") if FIT else None
CAP_DZ, CAP_H, CAP_OVER = (float(v) for v in KV["cap"].split(",")) if KV.get("cap") else ((-_cd[0], _cd[1], _cd[2]) if _cd else (-0.06, 0.12, 0.06))
for i, o in enumerate(OPENINGS):  # a capital block on every column, where the arches either side of it spring
    nxt = OPENINGS[(i + 1) % len(OPENINGS)]
    lo, hi = o["centre"] + o["half"], o["centre"] + (nxt["centre"] - o["centre"]) % 360 - nxt["half"]
    mid_a, a = (lo + hi) / 2, math.radians((lo + hi) / 2)
    cz, ch, cov = o.get("cap") or ((o["spring"] + nxt["spring"]) / 2 + CAP_DZ, CAP_H, CAP_OVER)  # as the repaint paints this one (scripts/fit_capitals.py)
    parts.append(wc.obox(f"capital_{i}", polar(mid_a, (R_IN + R_OUT) / 2, cz), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1),
                         (R_OUT - R_IN + 2 * cov, math.radians(hi - lo) * R_IN + 2 * cov, ch), stone, cuts=0))

# ---- roof: a cone of boards on rafters, a ring beam on the wall ----
parts.append(wc.lathe("roof", [(R_OUT, Z_WALL)] + [(R_OUT * (1 - t / 8), Z_WALL + (Z_APEX - Z_WALL) * t / 8) for t in range(1, 8)] + [(0.02, Z_APEX)], n=72, mat=wood_d))
parts.append(wc.lathe("ring_beam", [(R_IN - 0.1, Z_WALL - 0.16), (R_IN - 0.1, Z_WALL), (R_OUT, Z_WALL)], n=72, mat=wood))
slope = math.atan2(Z_APEX - Z_WALL, R_OUT)
for i in range(N_ARCH if PLATE else 0):  # rafters for the plain render only: the repaint's rafters lie elsewhere, and flat on the boards they carry no fault
    a = math.radians(BAY * i)
    along = Vector((-math.cos(a) * math.cos(slope), -math.sin(a) * math.cos(slope), math.sin(slope)))
    side = Vector((-math.sin(a), math.cos(a), 0))
    mid = polar(BAY * i, R_OUT * 0.52, Z_WALL + (Z_APEX - Z_WALL) * 0.48 - 0.1)
    parts.append(wc.obox(f"rafter_{i}", mid, along, side, along.cross(side), (math.hypot(R_OUT, Z_APEX - Z_WALL) * 0.93, 0.12, 0.16), wood, cuts=2))

# ---- the slide: a blank cloth on a pole, hung in front of the back arches ----
SLIDE_W, SLIDE_H, SLIDE_Z, SLIDE_Y = 2.5, 1.7, 1.15, R_IN - 0.28
SLIDE_A = 90.0  # the cloth is square to the room's radius at this angle, SLIDE_Y from the axis
if FIT:
    SLIDE_A, SLIDE_Y, SLIDE_W, SLIDE_Z, SLIDE_H = (FIT["slide"][k_] for k_ in ("angle", "d", "w", "z", "h"))
S_OUT, S_ALONG = Vector((math.cos(math.radians(SLIDE_A)), math.sin(math.radians(SLIDE_A)), 0)), Vector((math.sin(math.radians(SLIDE_A)), -math.cos(math.radians(SLIDE_A)), 0))
verts, faces = [], []
NX, NY = 24, 16
for j in range(NY + 1):
    for i in range(NX + 1):
        x = (i / NX - 0.5) * SLIDE_W
        sag = 0.05 * math.sin(math.pi * i / NX) * (1 - j / NY)  # the cloth bellies a little toward the foot
        verts.append(S_ALONG * x + S_OUT * (SLIDE_Y - sag - 0.05 * (x / SLIDE_W) ** 2 * 4) + Vector((0, 0, SLIDE_Z + SLIDE_H * j / NY)))
for j in range(NY):
    for i in range(NX):
        b = j * (NX + 1) + i
        faces.append((b, b + 1, b + NX + 2, b + NX + 1))
slide = wc.solid("slide", verts, faces, cloth)
parts.append(slide)
SLIDE_GRID = [Vector(v) - S_OUT * 0.06 for v in verts], list(faces), [((b % (NX + 1)) / NX, (b // (NX + 1)) / NY) for f_ in faces for b in f_]
parts.append(wc.obox("slide_pole", S_OUT * SLIDE_Y + Vector((0, 0, SLIDE_Z + SLIDE_H + 0.03)), S_ALONG, S_OUT, (0, 0, 1), (SLIDE_W + 0.3, 0.05, 0.05), wood, cuts=1))
parts.append(wc.lathe("sky", [(30.0, -25.0), (30.0, 30.0)], n=48, mat=wc.flat_mat("night", (0.02, 0.03, 0.22), emit=1.0)))  # the night beyond the arches: it takes the repaint's sky
POOL = Vector((1.2, 1.2, 0.0))  # where the spotlight falls: in front of the slide, clear of the stairwell

# ---- cameras: the wide view from the front wall (shot 47), and the push toward the raised arms (shot 54) ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.sensor_width, cam.data.clip_start = 36, 0.05
S.camera = cam
VIEWS = {"wide": (Vector((0.2, -3.2, 1.65)), Vector((0.5, 1.5, 1.7)), 14, 18)}
KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = VIEWS[KV.get("cam", "wide")]
# key_lens=18 plate_name=<stem>: the paint is the close key painting's (human interventions 38: "the things placed
# in-scene are a little jarring detail-wise against the background"; decisions 41): painted at the shots' own lens
# from where the wide key camera stood, so the wall behind the cards is as finely painted as they are. The camera
# only zooms between the two keys: the set and its fit are the same. sl=, sw=: the strokes' length and width, as
# parts of what the key painting's size gives.
KEY_LENS = float(KV.get("key_lens", KEY_LENS))
PN = KV.get("plate_name", "repaint_towertop")
SL_, SW_ = float(KV.get("sl", 1.0)), float(KV.get("sw", 1.0))
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

if KV.get("floor_mask"):
    # Where the key camera sees the boarded floor, and the camera itself, for scripts/floor_fix.py (human
    # interventions 43: the repaint carried the well's stone over the boards beside it).
    floor_ = [o for o in parts if o.name == "floor"][0]
    para_ = [o for o in parts if o.name == "parapet"][0]
    fm = wc.key_mask([floor_], PM, K, 1317, 741, hiders=[o for o in parts if o.name not in ("floor", "sky")])
    pm_ = wc.key_mask([para_], PM, K, 1317, 741, hiders=[o for o in parts if o.name not in ("parapet", "sky")])
    # blue: the floor as it would be seen with the newel away (human interventions 48: what the newel hides is
    # uncovered when the camera goes in over it)
    fb = wc.key_mask([floor_], PM, K, 1317, 741, hiders=[o for o in parts if o.name not in ("floor", "sky", "newel")])
    wc._save(np.stack([fm, pm_, fb], -1), ROOT / KV["floor_mask"])  # red the floor, green the parapet
    if KV.get("parts_mask"):  # a check picture: each part of the well as the key camera would see it with the newel away
        for nm_ in KV["parts_mask"].split(","):
            o_ = [o for o in parts if o.name == nm_]
            wc._save(np.stack([wc.key_mask(o_, PM, K, 1317, 741, hiders=[o for o in parts if o.name not in (nm_, "sky", "newel")])] * 3, -1), ROOT / f"scratch/n6/part_{nm_}.png")
    json.dump(dict(pm=[list(r) for r in PM], k=K, well=WELL, r_kerb=R_STAIR + KERB_W, r_in=R_IN, r_out=R_OUT, z_sill=Z_SILL, pool=list(POOL)), open(str(ROOT / KV["floor_mask"]) + ".json", "w"))
    sys.exit(0)

if PLATE:
    bpy.ops.object.light_add(type="SPOT", location=POOL + Vector((0, -0.3, 4.0)))
    L = bpy.context.object
    L.rotation_euler = (math.radians(-4), 0, 0)
    L.data.energy, L.data.spot_size, L.data.spot_blend, L.data.color = 1500, math.radians(34), 0.2, (1.0, 0.93, 0.8)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 2.9))
    bpy.context.object.data.energy, bpy.context.object.data.color = 140, (1.0, 0.7, 0.4)
    S.world = bpy.data.worlds.new("night")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.03, 0.05, 0.35, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    wc.render_setup(KV, 1536, 864)
    wc.render("still", KV, ROOT / "renders/m4/towertop", KV.get("tag", "plate"))
    sys.exit(0)


# ---- the painted set (decisions 24): the repaint projected from the key camera; the move is shot 54's push toward the stage ----
END_POS, END_AIM = KEY_POS.lerp(Vector((POOL.x, POOL.y, 1.75)), float(KV.get("push", 0.42))), Vector((POOL.x, POOL.y + 0.4, 1.9))
cam.data.lens = SHOT_LENS
cams = [PM] + wc.push_move(cam, KEY_POS, KEY_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
# In front: the newel alone. The kerb stands on the well's wall and its paint runs on into it: split off, the hole
# behind it spread a blur over the wall under its foot (human interventions 35).
FRONT = [o for o in parts if o.name in (("newel",) if KV.get("front", "newel") == "newel" else ("newel", "kerb", "kerb_end"))]
sky = [o for o in parts if o.name == "sky"][0]
# The floor and the parapet take a picture of their own (human interventions 48, 49: "still seeing part of the
# staircase drawn onto the floor", "it's also behind the stairwell (by the projection screen)"). From the key camera
# the kerb hides the boards behind the well and the parapet's foot there, and the newel the boards behind it; projected
# straight through, the kerb's and the newel's paint lay on them, and shots 49 and 54 go in far enough to uncover it.
# Each surface carries on with its own paint behind what hides it (decisions 29): what the key camera sees of the
# floor and of the parapet is kept; a hidden point takes the paint of the point that mirrors it across the round
# room's middle (x = 0) where that one is in plain sight, and otherwise a fill from the same surface around it.
floor_, para_ = [o for o in parts if o.name == "floor"][0], [o for o in parts if o.name == "parapet"][0]
GROUND = KV.get("ground", "1") == "1"
if GROUND:
    gh, gw = paint.size[1] // 2, paint.size[0] // 2
    others = [o for o in parts if o not in (floor_, para_) and o is not sky]
    g_first = {"floor": wc.key_mask([floor_], PM, K, gw, gh, hiders=[para_]), "parapet": wc.key_mask([para_], PM, K, gw, gh, hiders=[floor_])}
    g_open = wc.key_mask([floor_, para_], PM, K, gw, gh, hiders=others)  # where nothing stands in front of them
REST = [o for o in parts if o not in FRONT and o is not sky and not (GROUND and o in (floor_, para_))]  # sorted before joining: joining removes the objects joined
front = wc.joined("front", FRONT, cuts=1)
room = wc.joined("room", REST, cuts=0)
ground = wc.joined("ground", [floor_, para_], cuts=0) if GROUND else None


def ground_paint(img, path):
    A = wc.pixels(img)[..., :3].copy()
    hh, ww = A.shape[:2]
    full = lambda a: np.pad(np.repeat(np.repeat(a, 2, 0), 2, 1), [(0, hh - gh * 2), (0, ww - gw * 2)], mode="edge") > 0.5
    R3, C = np.array(PM.to_3x3()), np.array(PM.translation)
    asp = ww / hh
    u, v = (np.arange(ww) + 0.5) / ww, 1 - (np.arange(hh) + 0.5) / hh
    d = np.stack(np.broadcast_arrays(((u - 0.5) / K)[None, :], ((v - 0.5) / (K * asp))[:, None], -1.0), -1) @ R3.T  # each pixel's ray
    with np.errstate(divide="ignore", invalid="ignore"):
        tf = -C[2] / d[..., 2]
        a_, b_, c_ = d[..., 0] ** 2 + d[..., 1] ** 2, 2 * (C[0] * d[..., 0] + C[1] * d[..., 1]), C[0] ** 2 + C[1] ** 2 - R_IN ** 2
        tw = (-b_ + np.sqrt(np.maximum(b_ * b_ - 4 * a_ * c_, 0))) / (2 * a_)  # the parapet's inner face, from inside it
        ts = (Z_SILL - C[2]) / d[..., 2]  # the sill's top
    out, show = A.copy(), A * 0.5
    for nm, t in (("floor", tf), ("parapet", np.where(C[2] + tw * d[..., 2] <= Z_SILL, tw, ts))):
        first = full(g_first[nm])
        seen = first & full(g_open)
        region = first & full(wc._dilate(g_first[nm] * (1 - g_open), 7))  # and a little past it: a painted edge is never just where the built one is
        Q = (C + t[..., None] * d) * np.array([-1.0, 1.0, 1.0])  # the point that mirrors it
        L = (Q - C) @ R3
        with np.errstate(divide="ignore", invalid="ignore"):
            sx = (0.5 + K * L[..., 0] / -L[..., 2]) * ww - 0.5
            sy = (1 - (0.5 + K * asp * L[..., 1] / -L[..., 2])) * hh - 0.5
        ok = region & np.isfinite(sx) & np.isfinite(sy) & (sx >= 0) & (sx <= ww - 1) & (sy >= 0) & (sy <= hh - 1)
        ix, iy = np.clip(np.nan_to_num(sx), 0, ww - 1).round().astype(int), np.clip(np.nan_to_num(sy), 0, hh - 1).round().astype(int)
        ok &= full(1 - wc._dilate(1 - g_first[nm] * g_open, 8))[iy, ix]  # the same surface there, in plain sight
        got = np.where(ok[..., None], A[iy, ix], A)
        known = ((seen & ~region) | ok).astype(np.float32)
        fill = wc._push_pull(got * known[..., None], known)
        w_ = wc._soft(region.astype(np.float32), 1, 1)[..., None]
        out = out * (1 - w_) + np.where(ok[..., None], got, fill) * w_
        show[region & ok], show[region & ~ok] = (0, 1, 0), (1, 0, 0)
        print(f"GROUND {nm}: {100 * region.mean():.1f} % of the picture hidden; {100 * (region & ~ok).sum() / max(region.sum(), 1):.0f} % of that filled from around it", flush=True)
    wc._save(show, str(path).replace(".png", "_from.png"))  # a check picture: green from the mirror, red filled
    return wc._save(out, path)


# three layers, each with its own colours (decisions 27): the newel and kerb, the room, the night beyond the arches
CUT = ROOT / "assets/gen/cutouts"
# inside=False: the newel's pale top is the colour of the lit floor beside it, and taken for floor it was blurred away
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [front], PM, K, CUT / f"{PN}_room_plate.png", seamless=True, inside=KV.get("front", "newel") != "newel")
room_paint, sky_plate = wc.layers(CUT / f"{PN}_room_plate.png", None, [room, ground] if GROUND else [room], PM, K, CUT / f"{PN}_sky_plate.png")
# The night beyond the arches: where the wall hid it, each opening's own sky carries on sideways (wc.rows_fill).
sp = wc.pixels(plate)  # read from the room's picture: in the sky plate the filled gaps are as blue as the sky
night = ((sp[..., 2] > 1.7 * sp[..., 0]) & (sp[..., 2] > 1.15 * sp[..., 1]) & (sp[..., 2] > 0.15) & (sp[..., 0] - sp[..., 1] < 0.03)).astype(np.float32)  # blue, not the violet of shadowed stone
night = 1 - wc._dilate(1 - wc._dilate(night, 3), 3)  # the stars are part of it
# and only where the built wall leaves the sky open: a column's shadowed side is as blue as the night
wall = np.repeat(np.repeat(wc.key_mask([room, front] + ([ground] if GROUND else []), PM, K, sp.shape[1] // 2, sp.shape[0] // 2), 2, 0), 2, 1)[:sp.shape[0], :sp.shape[1]]
sky_keep = (1 - wc._dilate(1 - night, 4)) * (1 - wc._dilate(wall, 5))
wc._save(np.stack([sky_keep, wall, night], -1), CUT / f"{PN}_sky_keep.png")  # a check picture: red the sky kept, green the built wall, blue the painted night
sky_plate = wc.rows_fill(sky_plate, sky_keep, CUT / f"{PN}_sky_plate.png", haze=True)
wc.project_paint(sky, sky_plate, PM, K, cams, 0)
ACROSS = paint.size[0]  # the strokes are sized in the key painting's own pixels: a finer painting takes finer strokes
ROOM_STROKE = wc.px_stroke(4.5, K, ACROSS, 5.0 * SW_, 22.0 * SL_, q=Q)
wc.project_paint(room, room_paint, PM, K, cams, *ROOM_STROKE, 90)
if GROUND:
    wc.project_paint(ground, ground_paint(room_paint, CUT / f"{PN}_ground.png"), PM, K, cams, *ROOM_STROKE, 92)
wc.project_paint(front, front_paint, PM, K, cams, *wc.px_stroke(2.6, K, ACROSS, 4.0 * SW_, 18.0 * SL_, q=Q), 91, facing=True)
if KV.get("slide") or KV.get("slide_seq"):
    # The slide's picture (scripts/slide.py: every word from code): a sheet just in front of the painted cloth. The
    # picture is ink on a clear ground: where it is clear the cloth shows as it is, so the slide has no edge of its own
    # and cannot stand out of line with the painted cloth (human interventions 35); where there is ink the sheet shows
    # the ink (ink= of it; the rest is the cloth tinted by it, so a fold still tells). flip=1 if it comes out mirrored.
    sm = bpy.data.materials.new("slide_picture")
    sm.use_nodes = True
    nt_ = sm.node_tree
    nt_.nodes.remove(nt_.nodes["Principled BSDF"])
    ti, tb = nt_.nodes.new("ShaderNodeTexImage"), nt_.nodes.new("ShaderNodeBsdfTransparent")
    if KV.get("slide_seq"):  # a picture for each frame (shot 51: scripts/counter.py), <dir>/<name>_0001.png on
        first = sorted((ROOT / KV["slide_seq"]).glob("*_0001.png"))[0]
        ti.image, ti.extension = bpy.data.images.load(str(first)), "EXTEND"
        ti.image.source = "SEQUENCE"
        ti.image_user.frame_duration, ti.image_user.frame_start, ti.image_user.frame_offset = len(list(first.parent.glob("*.png"))), 1, 0
        ti.image_user.use_auto_refresh = True
    else:
        ti.image, ti.extension = wc.load(ROOT / KV["slide"]), "EXTEND"
    ti.image.alpha_mode = "CHANNEL_PACKED"  # the colours as they are in the file, the cover beside them
    te, tm_, tk = nt_.nodes.new("ShaderNodeEmission"), nt_.nodes.new("ShaderNodeMixShader"), nt_.nodes.new("ShaderNodeMath")
    tk.operation, tk.inputs[1].default_value = "MULTIPLY", float(KV.get("ink", 0.85))
    nt_.links.new(ti.outputs["Color"], tb.inputs["Color"])
    nt_.links.new(ti.outputs["Color"], te.inputs["Color"])
    nt_.links.new(ti.outputs["Alpha"], tk.inputs[0])
    nt_.links.new(tk.outputs[0], tm_.inputs[0])
    nt_.links.new(tb.outputs["BSDF"], tm_.inputs[1])
    nt_.links.new(te.outputs["Emission"], tm_.inputs[2])
    nt_.links.new(tm_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
    sv, sf, suv = SLIDE_GRID
    if KV.get("flip", "0") == "1":
        suv = [(1 - u_, v_) for u_, v_ in suv]
    pic = wc.mesh_object("slide_picture", [tuple(v_) for v_ in sv], sf, suv, sm)
    pic.visible_shadow = False
if KV.get("fig"):  # a figure as a flat card in the spotlight's pool, facing the key camera (shots 47, 54)
    fig_ob = wc.figure("fig", ROOT / f"assets/gen/cutouts/{KV['fig']}.png", float(KV.get("fig_h", 2.3)), (POOL.x + float(KV.get("fig_x", 0.0)), POOL.y + float(KV.get("fig_y", 0.0)), 0.0), KEY_POS)
    if KV.get("fig_strokes"):
        # fig_strokes=<part of the room's stroke size>: a thing that stands still in the room (the synthesizer, shot
        # 49) is brushed as the room is, along its own picture's lines: strokes stay on surfaces at rest, and this
        # one is at rest (human interventions 38: "The synth looks particularly out-of-place").
        f_img = fig_ob.data.materials[0].node_tree.nodes["Image Texture"].image
        f_h = float(KV.get("fig_h", 2.3))
        f_w = f_h * f_img.size[0] / f_img.size[1]
        bpy.context.view_layer.update()
        f_mw = fig_ob.matrix_world.copy()
        fs_ = float(KV["fig_strokes"])
        dens_, len_, wid_ = ROOM_STROKE
        wc.strokes(fig_ob, image=f_img, density=dens_ / fs_, length=len_ * fs_, width=wid_ * fs_, seed=93,
                   flow=wc.image_flow(f_img, lambda u, v: f_mw @ Vector(((u - 0.5) * f_w, v * f_h, 0.003)), spacing=10))
if KV.get("belt"):
    # Shot 52: crystals come off a conveyor belt. The belt is the card in the pool (fig=<its cut-out>); the crystals
    # are cards of one cut-out that ride its top from left to right, one place on each pulse of the music, and drop
    # off its end into a box (box=<cut-out>), which stands in front of where they fall. Bare paint: they move.
    # belt=<crystal cut-out>; belt_top=<the belt's top, as a part of the card's height>; belt_x=<its ends, as parts
    # of the card's width>; orb_h=<a crystal's height>; places=<crystals on the belt at once>.
    import json
    tm = json.loads((ROOT / "timing/map.json").read_text())
    f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == KV.get("shot", "52"))["start_frame"]
    beats = [p_ * tm["fps"] - f0 + 1 for p_ in tm["grid"]["pulses_edit_s"]]
    bimg = wc.load(ROOT / f"assets/gen/cutouts/{KV['fig']}.png")
    BH = float(KV.get("fig_h", 2.3))
    BWID = BH * bimg.size[0] / bimg.size[1]
    foot = Vector((POOL.x + float(KV.get("fig_x", 0.0)), POOL.y + float(KV.get("fig_y", 0.0)), 0.0))
    d = Vector((KEY_POS.x - foot.x, KEY_POS.y - foot.y, 0)).normalized()
    right = Vector((-d.y, d.x, 0))
    X0, X1 = (float(v) for v in KV.get("belt_x", "0.14,0.92").split(","))
    T0, T1 = (BH * float(v) for v in KV.get("belt_top", "0.84,0.68").split(","))  # the belt's top at its two ends: the picked belt is seen a little from its right, so it runs down the picture
    OH, PLACES = float(KV.get("orb_h", 0.34)), int(KV.get("places", 4))
    GAP = (X1 - X0) * BWID / PLACES

    def place(f):  # how many places the belt has moved by frame f: it moves in the first part of each pulse, then rests
        n_ = int(np.searchsorted(beats, f, side="right")) - 1
        u = min((f - beats[n_]) / (beats[n_ + 1] - beats[n_]) / 0.55, 1.0)
        return n_ + u * u * (3 - 2 * u)

    P1 = place(1)
    count = int(place(S.frame_end) - P1) + PLACES + 2
    BOX_DX = float(KV.get("box_dx", 0.32))
    if KV.get("box"):
        # The box stands open under the belt's end (human interventions 35: it was shut). With box_front=<cut-out of
        # its front wall alone> the whole box hangs behind the falling crystals and the front wall before them: they
        # are seen going in through the open top and are gone behind the wall.
        xb = foot + right * ((X1 - 0.5) * BWID + BOX_DX)
        wc.figure("belt_box", ROOT / f"assets/gen/cutouts/{KV['box']}.png", float(KV.get("box_h", 0.62)), tuple(xb + d * (-0.04 if KV.get("box_front") else 0.12)), KEY_POS, n=60)
        if KV.get("box_front"):
            wc.figure("belt_box_front", ROOT / f"assets/gen/cutouts/{KV['box_front']}.png", float(KV.get("box_h", 0.62)), tuple(xb + d * 0.12), KEY_POS, n=60)
    BOX3D = KV.get("box3d") == "1"
    if BOX3D:
        # The box built (human interventions 37: "watch for orbs clipping the box, and also the box's geometry"): four
        # walls, a bottom and three flaps standing open, each face a piece of the picked box painting
        # (scripts/box_parts.py), bare paint. It stands past the belt card's end, its near wall with the tag toward
        # the camera; the crystals come off the belt's end, clear its rim and pile up inside it, hidden by its walls
        # as far as its walls hide them. box_size=<across>,<deep>,<high>.
        BXW, BXD, BXH = (float(v) for v in KV.get("box_size", "0.9,0.7,0.52").split(","))  # the painted front wall is 0.9 by 0.52
        bx0 = foot + right * (0.5 * BWID + 0.03) + d * (0.04 - BXD * 0.45)  # its back left corner on the floor: the crystals' own plane runs a little behind its middle
        cut = lambda n_: wc.load(ROOT / f"assets/gen/cutouts/box52_{n_}.png")
        two = lambda n_, f_, b_: wc.two_faced(f"box_{n_}", cut(f_), cut(b_))
        UPV = Vector((0, 0, 1))

        def wall(name, o, u, v, mat):  # a quad from o along u and v; its front is the side u x v points to
            ob_ = wc.mesh_object(name, [tuple(o), tuple(o + u), tuple(o + u + v), tuple(o + v)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
            ob_.visible_shadow = False
            return ob_

        # each wall's front is its outer face, its back its inner face
        wall("box_wall_front", bx0 + d * BXD, right * BXW, UPV * BXH, two("front", "front", "inside"))
        wall("box_wall_back", bx0 + right * BXW, -right * BXW, UPV * BXH, two("back", "side", "inwall"))
        wall("box_wall_left", bx0, d * BXD, UPV * BXH, two("left", "side", "inside"))
        wall("box_wall_right", bx0 + right * BXW + d * BXD, -d * BXD, UPV * BXH, two("right", "side", "inside"))
        wall("box_bottom", bx0 + Vector((0, 0, 0.004)) + d * BXD, right * BXW, -d * BXD, two("bottom", "inside", "inside"))
        FL = float(KV.get("box_flap", 0.3))  # the flaps: the back one stands up and leans away, the side ones lean out, as the painting has them
        lean = lambda out, deg: UPV * (FL * math.cos(math.radians(deg))) + out * (FL * math.sin(math.radians(deg)))
        wall("box_flap_back", bx0 + right * BXW + UPV * BXH, -right * BXW, lean(-d, 22), two("flap_b", "side", "flap_back"))
        wall("box_flap_right", bx0 + right * BXW + d * BXD + UPV * BXH, -d * BXD, lean(right, 48), two("flap_r", "side", "flap_right"))
        wall("box_flap_left", bx0 + UPV * BXH, d * BXD, lean(-right, 48), two("flap_l", "card", "flap_left"))
        # The box and its open flaps stand clear of the parapet (human interventions 39: "the box is clipping into the
        # tower": with the belt where it was, the box's far corner and two flaps were inside the wall).
        tips = [bx0, bx0 + right * BXW, bx0 + right * BXW + d * BXD, bx0 + d * BXD, bx0 + right * BXW - d * FL,
                bx0 + right * (BXW + FL), bx0 + right * (BXW + FL) + d * BXD, bx0 - right * FL, bx0 - right * FL + d * BXD]
        reach = max(math.hypot(p_.x, p_.y) for p_ in tips)
        print(f"the box reaches {reach:.2f} m from the tower's middle; the parapet's inner face is at {R_IN - 0.06:.2f}")
        assert reach < R_IN - 0.06 - 0.12, "the box stands in the wall: move the belt (fig_x=, fig_y=) or make it smaller (fig_h=)"
        # where each crystal comes to rest, in order: along the box from its left wall (a part of its width), toward
        # the camera from the crystals' plane (metres), and how high its foot lies (crystals' heights): three on the
        # bottom, three on those, two on top
        RESTS = [(0.72, -0.12, 0.0), (0.29, -0.1, 0.0), (0.5, 0.14, 0.02), (0.5, -0.14, 0.62), (0.74, 0.1, 0.7), (0.27, 0.08, 0.72), (0.4, -0.02, 1.3), (0.63, 0.04, 1.36)]
        landed = 0
    for i in range(count):
        orb = wc.figure(f"belt_orb_{i}", ROOT / f"assets/gen/cutouts/{KV['belt']}.png", OH, (0, 0, 0), KEY_POS, n=60)
        orb.location = foot
        bpy.context.view_layer.update()
        off = None  # the frame it leaves the belt's end
        for f in range(1, S.frame_end + 1):
            q = place(f) - P1 + (PLACES - 1) - i  # its place along the belt, in gaps from the belt's start
            if q > PLACES and off is None:
                off = f
            if off is None:
                at = foot + right * ((X0 - 0.5) * BWID + max(q, 0) * GAP) + Vector((0, 0, T0 + (T1 - T0) * max(q, 0) / PLACES)) + d * 0.04
                grow = min(max(q / 0.5, 0.0), 1.0)
            else:
                t = (f - off) / 24
                if BOX3D:
                    # off the belt's end and into the box: it keeps the belt's pace across and falls, over the rim
                    # before it is below it, and comes to rest on the bottom or on the ones already there
                    if f == off:
                        rx, rd, rz = RESTS[min(landed, len(RESTS) - 1)]
                        rest_i = bx0 + right * (rx * BXW) + d * (BXD * 0.45 + rd) + Vector((0, 0, 0.012 + rz * OH))
                        start_i = foot + right * ((X1 - 0.5) * BWID) + Vector((0, 0, T1)) + d * 0.04
                        fall_t = math.sqrt(max(2 * (T1 - rest_i.z), 0.02) / 9.8)
                        landed += 1
                    u = min(t / fall_t, 1.0)
                    at = start_i.lerp(rest_i, 1 - (1 - u) ** 2)  # across first, while it is still above the rim
                    at.z = start_i.z + (rest_i.z - start_i.z) * u * u + (0.035 * math.exp(-(t - fall_t) * 9) * abs(math.sin((t - fall_t) * 22)) if u >= 1 else 0.0)  # a small bounce
                elif KV.get("box_front"):  # it drops to the middle of the box and lies there, behind the front wall
                    at = foot + right * ((X1 - 0.5) * BWID + BOX_DX * min(t / 0.3, 1.0)) + Vector((0, 0, max(T1 - 4.9 * t * t, 0.03))) + d * 0.04
                else:
                    at = foot + right * ((X1 - 0.5) * BWID + 0.5 * t) + Vector((0, 0, T1 - 4.9 * t * t)) + d * 0.04
                grow = 1.0
            orb.location = at
            orb.scale = (grow,) * 3
            orb.hide_render = q < 0 or (at.z < 0.05 and not BOX3D)
            for path in ("location", "scale", "hide_render"):
                orb.keyframe_insert(path, frame=f)
if KV.get("cast") == "48":
    # Shot 48: the Engineers with candles, in a row along each side wall, turned to the pool (the brief's shot is the
    # rows alone: the Founder's raised arms are shot 54's). The cards are the candle cut-out with its painted paper rim
    # and painted glow taken off (scripts/derim.py); each candle's light is a soft disc of added light at its flame
    # (wc.glow). As they chant the cards rock a little from side to side about their feet, once to two pulses of
    # the music (timing/map.json), each a shade out of step with the others (human interventions 33).
    import json
    tm = json.loads((ROOT / "timing/map.json").read_text())
    f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == "48")["start_frame"]
    beats = [p_ * tm["fps"] - f0 + 1 for p_ in tm["grid"]["pulses_edit_s"]]

    def pulses(f):
        n_ = int(np.searchsorted(beats, f, side="right")) - 1
        return n_ + (f - beats[n_]) / (beats[n_ + 1] - beats[n_])
    SWAY = math.radians(float(KV.get("sway", 1.4)))
    pic = wc.load(ROOT / "assets/gen/cutouts/fig_engineer_candle_bare.png")
    TALL, FLAME = 1.8, (float(KV.get("flame_x", 0.335)), float(KV.get("flame_z", 0.761)))  # the flame, as fractions of the card from its centre line and its foot
    wide = TALL * pic.size[0] / pic.size[1]
    right = [(2.75, -0.1), (2.8, 0.75), (2.65, 1.55), (2.35, 2.2)]
    left = [(-2.75, 1.25), (-2.45, 1.95), (-1.95, 2.5)]
    for i, (x_, y_, flip) in enumerate([(*p_, True) for p_ in right] + [(*p_, False) for p_ in left]):
        ob = wc.figure(f"candle_{i}", ROOT / "assets/gen/cutouts/fig_engineer_candle_bare.png", TALL, (x_, y_, 0.0), KEY_POS)
        side = -1 if flip else 1  # the painting faces right; the right-hand row faces the pool, to the left
        ob.scale.x = side
        across = Vector((math.cos(ob.rotation_euler.z), math.sin(ob.rotation_euler.z), 0.0))
        at = Vector((x_, y_, TALL * FLAME[1])) + across * side * wide * FLAME[0] + (KEY_POS - Vector((x_, y_, KEY_POS.z))).normalized() * 0.05
        g = wc.glow(f"candle_glow_{i}", at, float(KV.get("glow_r", 0.42)), strength=float(KV.get("glow", 0.55)), toward=KEY_POS)
        rng = np.random.default_rng(wc.SEEDS["m4_towertop"] + 48 + i)  # each flame flickers on its own: the disc breathes by a tenth
        for f in range(1, S.frame_end + 3, 3):
            g.scale = (float(KV.get("glow_r", 0.42)) * (1 + 0.1 * float(rng.uniform(-1, 1))),) * 3
            g.keyframe_insert("scale", frame=f)
        bpy.context.view_layer.update()
        g.parent, g.matrix_parent_inverse = ob, ob.matrix_world.inverted()  # the flame's light goes with the card
        late = float(rng.uniform(-0.12, 0.12))
        for f in range(1, S.frame_end + 1):
            ob.rotation_euler.y = SWAY * math.sin(math.pi * (pulses(f) + late))  # in the card's own plane
            ob.keyframe_insert("rotation_euler", frame=f)
wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/towertop_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/towertop", KV.get("tag", "p"))
