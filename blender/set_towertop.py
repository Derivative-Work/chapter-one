"""M4, the top of the tower: a round arcaded room under a conical timber roof, with the spiral stair's arrival built in
(human interventions 19: the picked painting set_towertop_v3_s1109 has no stair). Shots 47, 49 and 54.

  blender -b --python blender/set_towertop.py -- plate [res=1536x864] [cam=wide|arms]     the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_towertop.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]

Built (decisions 23): a boarded floor with the stairwell cut out of it (the last six steps of the stair, its central
column rising through the floor as a newel, a low stone kerb round the well), a parapet, eighteen columns carrying
round arches in a wall with depth, a conical roof on rafters, and a blank cloth hung at the back for the slide (its
words come from code). Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 1.0))
PAINT, PLATE = KV.get("paint"), MODE == "plate"
S = wc.start("m4_towertop", frames=int(KV.get("n", 120)), strokes=False)
R_IN, R_OUT = 3.6, 3.9  # the wall's faces
Z_SILL, Z_SPRING, Z_WALL, Z_APEX = 0.9, 2.3, 3.3, 6.3
N_ARCH = 18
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
        wc.lathe("newel", [(R_COL, Z_PIT), (R_COL, 0.36), (R_COL + 0.06, 0.38), (R_COL + 0.06, 0.45), (0.05, 0.5)], n=32, mat=stone),
        wc.lathe("pit", [(0.01, Z_PIT), (R_STAIR, Z_PIT)], n=48, mat=wood_d)]
verts, faces = [], []
NK = 40
for (ri, ro, a_from, a_to) in ((R_STAIR, R_STAIR + 0.16, WELL[0], WELL[1]),):  # the kerb along the well's outer arc
    for i in range(NK + 1):
        a = a_from + (a_to - a_from) * i / NK
        verts += [polar(a, ri, 0.0), polar(a, ri, 0.42), polar(a, ro, 0.42), polar(a, ro, 0.0)]
    for i in range(NK):
        b = i * 4
        faces += [(b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3)]
kerb = wc.solid("kerb", verts, faces, stone)
a_low = math.radians(WELL[0])  # and across the well's low end, where the steps go under the floor
kerb_end = wc.obox("kerb_end", polar(WELL[0], (R_COL + R_STAIR + 0.16) / 2, 0.21), (math.cos(a_low), math.sin(a_low), 0), (-math.sin(a_low), math.cos(a_low), 0), (0, 0, 1),
                   (R_STAIR + 0.16 - R_COL, 0.16, 0.42), stone)
parts += well + [kerb, kerb_end]

# ---- parapet, columns and arches: one wall with depth, the openings cut out of it ----
parts.append(wc.lathe("parapet", [(R_IN, 0.0), (R_IN, Z_SILL - 0.06), (R_IN - 0.06, Z_SILL - 0.06), (R_IN - 0.06, Z_SILL), (R_OUT + 0.06, Z_SILL), (R_OUT + 0.06, Z_SILL - 0.06),
                                 (R_OUT, Z_SILL - 0.06), (R_OUT, -0.5)], n=144, mat=stone))
NAW, NZW = 1440, 100
BAY = 360 / N_ARCH
HALF = BAY * 0.36  # half an opening, in degrees: the rest of the bay is the column
R_ARC = math.radians(HALF) * (R_IN + R_OUT) / 2  # the arch's radius in metres along the wall
verts, faces = [], []
for j in range(NZW + 1):
    for i in range(NAW):
        verts.append(polar(360 * i / NAW, R_IN, Z_SILL + (Z_WALL - Z_SILL) * j / NZW))
for j in range(NZW):
    for i in range(NAW):
        a, z = 360 * (i + 0.5) / NAW, Z_SILL + (Z_WALL - Z_SILL) * (j + 0.5) / NZW
        da = abs((a % BAY) - BAY / 2)  # degrees from the middle of this bay's opening
        s = math.radians(da) * (R_IN + R_OUT) / 2
        if da < HALF and (z < Z_SPRING or s * s + (z - Z_SPRING) ** 2 < R_ARC * R_ARC):
            continue
        faces.append((j * NAW + i, j * NAW + (i + 1) % NAW, (j + 1) * NAW + (i + 1) % NAW, (j + 1) * NAW + i))
arcade = wc.solid("arcade", verts, faces, stone)
sol = arcade.modifiers.new("depth", "SOLIDIFY")
sol.thickness, sol.offset = R_OUT - R_IN, 1.0
wc.activate(arcade)
bpy.ops.object.modifier_apply(modifier="depth")
parts.append(arcade)
for i in range(N_ARCH):  # a capital block on every column, where the arches spring
    a = math.radians(BAY * i)
    parts.append(wc.obox(f"capital_{i}", polar(BAY * i, (R_IN + R_OUT) / 2, Z_SPRING - 0.06), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1),
                         (R_OUT - R_IN + 0.14, math.radians(BAY - 2 * HALF) * R_IN + 0.12, 0.12), stone, cuts=0))

# ---- roof: a cone of boards on rafters, a ring beam on the wall ----
parts.append(wc.lathe("roof", [(R_OUT, Z_WALL)] + [(R_OUT * (1 - t / 8), Z_WALL + (Z_APEX - Z_WALL) * t / 8) for t in range(1, 8)] + [(0.02, Z_APEX)], n=72, mat=wood_d))
parts.append(wc.lathe("ring_beam", [(R_IN - 0.1, Z_WALL - 0.16), (R_IN - 0.1, Z_WALL), (R_OUT, Z_WALL)], n=72, mat=wood))
slope = math.atan2(Z_APEX - Z_WALL, R_OUT)
for i in range(N_ARCH):
    a = math.radians(BAY * i)
    along = Vector((-math.cos(a) * math.cos(slope), -math.sin(a) * math.cos(slope), math.sin(slope)))
    side = Vector((-math.sin(a), math.cos(a), 0))
    mid = polar(BAY * i, R_OUT * 0.52, Z_WALL + (Z_APEX - Z_WALL) * 0.48 - 0.1)
    parts.append(wc.obox(f"rafter_{i}", mid, along, side, along.cross(side), (math.hypot(R_OUT, Z_APEX - Z_WALL) * 0.93, 0.12, 0.16), wood, cuts=2))

# ---- the slide: a blank cloth on a pole, hung in front of the back arches ----
SLIDE_W, SLIDE_H, SLIDE_Z, SLIDE_Y = 2.5, 1.7, 1.15, R_IN - 0.28
verts, faces = [], []
NX, NY = 24, 16
for j in range(NY + 1):
    for i in range(NX + 1):
        x = (i / NX - 0.5) * SLIDE_W
        sag = 0.05 * math.sin(math.pi * i / NX) * (1 - j / NY)  # the cloth bellies a little toward the foot
        verts.append((x, SLIDE_Y - sag - 0.05 * (x / SLIDE_W) ** 2 * 4, SLIDE_Z + SLIDE_H * j / NY))
for j in range(NY):
    for i in range(NX):
        b = j * (NX + 1) + i
        faces.append((b, b + 1, b + NX + 2, b + NX + 1))
slide = wc.solid("slide", verts, faces, cloth)
parts.append(slide)
parts.append(wc.obox("slide_pole", (0, SLIDE_Y, SLIDE_Z + SLIDE_H + 0.03), (1, 0, 0), (0, 1, 0), (0, 0, 1), (SLIDE_W + 0.3, 0.05, 0.05), wood, cuts=1))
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
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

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
END_POS, END_AIM = KEY_POS.lerp(Vector((POOL.x, POOL.y, 1.75)), 0.42), Vector((POOL.x, POOL.y + 0.4, 1.9))
cam.data.lens = SHOT_LENS
cams = [PM] + wc.push_move(cam, KEY_POS, KEY_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
FRONT = [o for o in parts if o.name in ("newel", "kerb", "kerb_end")]
front = wc.joined("front", FRONT, cuts=1)
sky = [o for o in parts if o.name == "sky"][0]
room = wc.joined("room", [o for o in parts if o not in FRONT and o is not sky], cuts=0)
# three layers, each with its own colours (decisions 27): the newel and kerb, the room, the night beyond the arches
CUT = ROOT / "assets/gen/cutouts"
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [front], PM, K, CUT / "repaint_towertop_room_plate.png", seamless=True)
room_paint, sky_plate = wc.layers(CUT / "repaint_towertop_room_plate.png", None, [room], PM, K, CUT / "repaint_towertop_sky_plate.png")
wc.project_paint(sky, sky_plate, PM, K, cams, 0)
wc.project_paint(room, room_paint, PM, K, cams, *wc.px_stroke(4.5, K, 1536, q=Q), 90)
wc.project_paint(front, front_paint, PM, K, cams, *wc.px_stroke(2.6, K, 1536, 4.0, 18.0, q=Q), 91, facing=True)
wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/towertop_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/towertop", KV.get("tag", "p"))
