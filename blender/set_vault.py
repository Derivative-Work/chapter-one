"""M4, the vault: a low stone undercroft, square pillars carrying lintels, a round iron door in the back wall, heaps of
gold to either side of a flagged path, one hanging lantern. Shots 28, 37 and 71. After the picked painting set_vault.

  blender -b --python blender/set_vault.py -- plate [res=1536x864]                     the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_vault.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]

Built (decisions 23): floor, walls and ceiling as their own surfaces, six pillars with caps, lintels along and across,
the door as a disc proud of the wall in a stone ring with a bar and hinges, the gold as two mounds (the coins are
paint; the mounds are meshes fine enough to move for shot 37), the lantern as a small solid on a chain. The door is
unmarked: no emblem, no lettering (guardrails). Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 1.0))
PAINT, PLATE = KV.get("paint"), MODE == "plate"
S = wc.start("m4_vault", frames=int(KV.get("n", 120)), strokes=False)
W, D, H = 11.0, 9.0, 3.4  # the room: x across, y from the camera's end (-D/2) to the door's wall (+D/2)
DOOR_R, DOOR_Z = 1.5, 1.52
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

stone, stone_d = wc.flat_mat("stone", (0.42, 0.40, 0.42)), wc.flat_mat("stone_dark", (0.2, 0.2, 0.3))
flag, iron, gold = wc.flat_mat("flag", (0.5, 0.42, 0.3)), wc.flat_mat("iron", (0.25, 0.25, 0.28)), wc.flat_mat("gold", (0.95, 0.6, 0.1))
brass = wc.flat_mat("brass", (0.7, 0.5, 0.15))
parts = {"room": [], "pillars": [], "door": [], "gold": [], "lamp": []}


def wall(name, origin, du, dv, nu, nv, mat):
    """A flat surface from origin spanning du and dv, cut nu by nv."""
    o, du, dv = Vector(origin), Vector(du), Vector(dv)
    verts = [o + du * (i / nu) + dv * (j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return wc.solid(name, verts, faces, mat)


parts["room"] += [wall("floor", (-W / 2, -D / 2 - 2, 0), (W, 0, 0), (0, D + 2, 0), 44, 56, flag),
                  wall("ceiling", (-W / 2, -D / 2 - 2, H), (W, 0, 0), (0, D + 2, 0), 22, 28, stone_d),
                  wall("wall_back", (-W / 2, D / 2, 0), (W, 0, 0), (0, 0, H), 44, 14, stone),
                  wall("wall_left", (-W / 2, -D / 2 - 2, 0), (0, D + 2, 0), (0, 0, H), 56, 14, stone_d),
                  wall("wall_right", (W / 2, -D / 2 - 2, 0), (0, D + 2, 0), (0, 0, H), 56, 14, stone_d)]

# ---- pillars with caps, and the lintels they carry ----
PX, PY = (-3.0, 3.0), (-0.2, 2.5)
for ix, x in enumerate(PX):
    for iy, y in enumerate(PY):
        parts["pillars"].append(wc.obox(f"pillar_{ix}{iy}", (x, y, (H - 0.5) / 2), X, Y, Z, (0.62, 0.62, H - 0.5), stone, cuts=3))
        parts["pillars"].append(wc.obox(f"cap_{ix}{iy}", (x, y, H - 0.58), X, Y, Z, (0.84, 0.84, 0.16), stone, cuts=1))
    parts["pillars"].append(wc.obox(f"lintel_long_{ix}", (x, (PY[0] + PY[-1]) / 2, H - 0.25), X, Y, Z, (0.6, PY[-1] - PY[0] + 1.6, 0.5), stone, cuts=3))
for iy, y in enumerate(PY):
    parts["pillars"].append(wc.obox(f"lintel_cross_{iy}", (0, y, H - 0.22), X, Y, Z, (W, 0.5, 0.44), stone, cuts=3))

# ---- the door: a round iron leaf proud of the wall, in a ring of stones, with two hinge straps and a bar ----
YD = D / 2
parts["door"].append(wc.solid("door_ring", *(lambda n=48: (
    [(math.cos(2 * math.pi * i / n) * r, YD - d, DOOR_Z + math.sin(2 * math.pi * i / n) * r) for (r, d) in ((DOOR_R + 0.32, 0.0), (DOOR_R + 0.3, 0.14), (DOOR_R + 0.02, 0.14), (DOOR_R, 0.0)) for i in range(n)],
    [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]))(), stone))
leaf_v, leaf_f, n = [], [], 48
for (r, d) in ((0.001, 0.22), (DOOR_R * 0.45, 0.22), (DOOR_R * 0.9, 0.2), (DOOR_R, 0.16), (DOOR_R, 0.0)):
    leaf_v += [(math.cos(2 * math.pi * i / n) * r, YD - d, DOOR_Z + math.sin(2 * math.pi * i / n) * r) for i in range(n)]
leaf_f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)]
leaf = wc.solid("door_leaf", leaf_v, leaf_f, iron)
parts["door"].append(leaf)
for k, z in enumerate((DOOR_Z + 0.5, DOOR_Z - 0.5)):
    parts["door"].append(wc.obox(f"hinge_{k}", (0.25, YD - 0.25, z), X, Y, Z, (DOOR_R * 1.7, 0.05, 0.12), iron, cuts=1))
parts["door"].append(wc.obox("bar", (-0.55, YD - 0.29, DOOR_Z), X, Y, Z, (0.9, 0.07, 0.1), iron, cuts=1))
parts["door"].append(wc.lathe("boss", [(0.0, 0), (0.12, 0), (0.12, 0.08), (0.0, 0.08)], n=16, centre=(0, 0), mat=iron))
b = parts["door"][-1]
b.rotation_euler, b.location = (math.radians(90), 0, 0), (0, YD - 0.24, DOOR_Z)

# ---- the gold: two mounds either side of the path, higher toward the side walls ----
def heap(x, y):
    side = np.clip((np.abs(x) - 0.9) / 3.2, 0, 1)  # nothing on the path; rising toward the walls
    lumps = 0.55 * np.exp(-((np.abs(x) - 3.6) ** 2 + (y + 0.2) ** 2) / 3.0) + 0.6 * np.exp(-((np.abs(x) - 2.4) ** 2 + (y - 3.4) ** 2) / 2.0) + 0.35 * np.exp(-((np.abs(x) - 4.4) ** 2 + (y + 3.0) ** 2) / 4.0)
    ripple = 0.05 * np.sin(x * 3.1 + y * 1.7) * np.cos(y * 2.3 - x * 0.9)
    return (side ** 1.4) * (0.75 + lumps + 0.12 * np.sin(y * 0.8 + np.sign(x))) + ripple * side


for sgn, nm in ((-1, "left"), (1, "right")):
    gx, gy = np.meshgrid(np.linspace(0.75, W / 2, 61) * sgn, np.linspace(-D / 2 - 2, D / 2, 141))
    gz = heap(gx, gy) - 0.02
    parts["gold"].append(wc.solid(f"gold_{nm}", np.stack([gx, gy, gz], -1).reshape(-1, 3).tolist(),
                                  [(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(140) for i in range(60)], gold))

# ---- the lantern on its chain ----
LAMP = Vector((0.0, 0.6, H - 0.6))
parts["lamp"] += [wc.lathe("lantern", [(0.02, -0.26), (0.13, -0.22), (0.15, 0.1), (0.1, 0.2), (0.03, 0.27)], n=8, centre=(LAMP.x, LAMP.y), mat=brass),
                  wc.obox("chain", (LAMP.x, LAMP.y, H - 0.22), X, Y, Z, (0.025, 0.025, 0.44), iron, cuts=1)]
parts["lamp"][0].location.z = LAMP.z

# ---- camera: the painting's view down the path to the door (shot 28), from a little above eye height ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.sensor_width, cam.data.clip_start = 36, 0.05
S.camera = cam
KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = Vector((0.0, -3.4, 1.5)), Vector((0, 4, 1.5)), 17, 22
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

if PLATE:
    bpy.ops.object.light_add(type="POINT", location=LAMP - Vector((0, 0, 0.1)))
    L = bpy.context.object
    L.data.energy, L.data.color, L.data.shadow_soft_size = 900, (1.0, 0.72, 0.35), 0.1
    bpy.ops.object.light_add(type="POINT", location=(0, -2.6, 2.4))
    bpy.context.object.data.energy, bpy.context.object.data.color = 250, (1.0, 0.75, 0.45)
    S.world = bpy.data.worlds.new("dark")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.07, 0.3, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    for group in KV.get("hide", "").split(","):  # hide=pillars,lamp: the room behind them, the source of its clean plate
        for o in parts.get(group, []):
            o.hide_render = True
    wc.render_setup(KV, 1536, 864)
    wc.render("still", KV, ROOT / "renders/m4/vault", KV.get("tag", "plate"))
    sys.exit(0)


# ---- the painted set (decisions 24): the repaint projected from the key camera; the move is a push down the path to the door ----
END_POS, END_AIM = Vector((0.0, -1.6, 1.5)), Vector((0, 4, 1.5))
cam.data.lens = SHOT_LENS
cams = [PM] + wc.push_move(cam, KEY_POS, KEY_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
front = wc.joined("pillars", parts["pillars"] + parts["lamp"], cuts=1)
gold_ob = wc.joined("gold", parts["gold"], cuts=0)
room = wc.joined("room", parts["room"] + parts["door"], cuts=0)
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [front], PM, K, ROOT / "assets/gen/cutouts/repaint_vault_room_plate.png", seamless=True)
wc.project_paint(room, plate, PM, K, cams, *wc.px_stroke(6.0, K, 1536, q=Q), 90)
wc.project_paint(gold_ob, plate, PM, K, cams, *wc.px_stroke(4.5, K, 1536, 4.5, 14.0, q=Q), 92)  # short strokes: coins, not streaks
wc.project_paint(front, front_paint, PM, K, cams, *wc.px_stroke(4.0, K, 1536, q=Q), 91, facing=True)
wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/vault_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/vault", KV.get("tag", "p"))
