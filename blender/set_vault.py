"""M4, the vault: a low stone undercroft, square pillars carrying lintels, a round iron door in the back wall, heaps of
gold to either side of a flagged path, one hanging lantern. Shots 28, 37 and 71. After the picked painting set_vault.

  blender -b --python blender/set_vault.py -- plate [res=1536x864]                     the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_vault.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]

Built (decisions 23): floor, walls and ceiling as their own surfaces, six pillars with caps, lintels along and across,
the door as a disc proud of the wall in a stone ring with a bar and hinges, the gold as two mounds (the coins are
paint; the mounds are meshes fine enough to move for shot 37), the lantern as a small solid on a chain. The door is
unmarked: no emblem, no lettering (guardrails). Run under scripts/capped.sh.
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
# Fitted to the picked repaint (repaint_vault_s1108), not to the first build (CLAUDE.md: geometry follows the picture):
# its pillars are slimmer and stand farther from the camera, the far pair a little closer together than the near pair,
# so each long lintel runs slightly inward. Read off the repaint's pillar edges and cap heights from the key camera.
PS = 0.47  # a pillar's side
# The far pair measured again on the repaint's own edges (human interventions 30): each is painted 60 px wide where the
# first fit built 76, the left one 14 px and the right one 11 px to the right of where they stood.
PILLARS = {(-1, 0): (-3.40, 0.69), (1, 0): (3.40, 0.69), (-1, 1): (-2.97, 3.24), (1, 1): (3.22, 3.24)}
PS_ROW = {0: PS, 1: 0.38}  # the far pair is painted slimmer
for (sx, iy), (x, y) in PILLARS.items():
    ps = PS_ROW[iy]
    parts["pillars"].append(wc.obox(f"pillar_{sx}{iy}", (x, y, (H - 0.5) / 2), X, Y, Z, (ps, ps, H - 0.5), stone, cuts=3))
    parts["pillars"].append(wc.obox(f"cap_{sx}{iy}", (x, y, H - 0.58), X, Y, Z, (ps + 0.22, ps + 0.22, 0.16), stone, cuts=1))
for sx in (-1, 1):
    near, far = Vector((*PILLARS[(sx, 0)], H - 0.25)), Vector((*PILLARS[(sx, 1)], H - 0.25))
    along = (far - near).normalized()
    parts["pillars"].append(wc.obox(f"lintel_long_{sx}", (near + far) / 2, along.cross(Z), along, Z, (PS, (far - near).length + 1.6, 0.5), stone, cuts=3))
for iy in (0, 1):
    parts["pillars"].append(wc.obox(f"lintel_cross_{iy}", (0, PILLARS[(1, iy)][1], H - 0.22), X, Y, Z, (W, 0.5, 0.44), stone, cuts=3))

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
_fit = json.load(open(ROOT / "config/vault_fit.json")) if KV.get("fit", "1") == "1" and (ROOT / "config/vault_fit.json").exists() else {}
HEAP_FIT, REACH = _fit.get("pillars", {}), _fit.get("reach", (0.45, 1.1))


def heap(x, y):
    """The gold's height. Read off the picked repaint's gold line from the key camera: against the back wall it stands
    0.6 m high 1.9 m from the path's middle, 0.85 m at 2.3 m and about 1.25 m from 2.9 m out to the corners and along
    the side walls; half a metre at the near pillars' feet; a low spread of coins nearer still."""
    ax = np.abs(x)
    sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    back = 1.25 * sm((ax - 1.2) / 1.7)
    toward = sm((y + 1.2) / 3.6)
    ripple = 0.04 * np.sin(x * 3.1 + y * 1.7) * np.cos(y * 2.3 - x * 0.9) * sm((ax - 1.2) / 1.0)
    h = back * toward + 0.25 * sm((ax - 1.0) / 1.5) * (1 - toward) + ripple
    # Against each pillar the heap stands where the repaint paints the pillar's foot (scripts/fit_heap.py; human
    # interventions 30): built higher than painted, the heap in front of a pillar took the paint of its foot.
    for (sx, iy), (xp, yp) in PILLARS.items():
        c = HEAP_FIT.get(f"{sx}_{iy}")
        if c:
            w = 1 - sm((np.hypot(x - xp, y - yp) - REACH[0]) / REACH[1])
            h = h + w * (c["a"] + c["bx"] * (x - xp) + c["by"] * (y - yp))
    return np.maximum(h, 0.0)


for sgn, nm in ((-1, "left"), (1, "right")):
    gx, gy = np.meshgrid(np.linspace(0.75, W / 2, 61) * sgn, np.linspace(-D / 2 - 2, D / 2, 141))
    gz = heap(gx, gy) - 0.02
    parts["gold"].append(wc.solid(f"gold_{nm}", np.stack([gx, gy, gz], -1).reshape(-1, 3).tolist(),
                                  [(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(140) for i in range(60)], gold))

# ---- the lantern on its chain ----
LAMP = Vector((0.05, -0.2, 2.85))  # where the repaint hangs it: nearer the camera than the near cross lintel, close under the ceiling
parts["lamp"] += [wc.lathe("lantern", [(0.02, -0.26), (0.13, -0.22), (0.15, 0.1), (0.1, 0.2), (0.03, 0.27)], n=8, centre=(LAMP.x, LAMP.y), mat=brass),
                  wc.obox("chain", (LAMP.x, LAMP.y, (H + LAMP.z + 0.27) / 2), X, Y, Z, (0.025, 0.025, H - LAMP.z - 0.27), iron, cuts=1)]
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
# No clean plate by default: the one made (repaint_vault_clean) paints lower heaps than the repaint, so heap geometry in
# front of a pillar's foot took its wall colour. The gaps behind the pillars are filled from their rims in the repaint.
END_POS, END_AIM = Vector((0.0, -1.6, 1.5)), Vector((0, 4, 1.5))
cam.data.lens = SHOT_LENS
cams = [PM] + wc.push_move(cam, KEY_POS, KEY_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
front = wc.joined("pillars", parts["pillars"] + parts["lamp"], cuts=1)
gold_ob = wc.joined("gold", parts["gold"], cuts=0)
room = wc.joined("room", parts["room"] + parts["door"], cuts=0)
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [front], PM, K, ROOT / "assets/gen/cutouts/repaint_vault_room_plate.png", seamless=True,
                                    hiders=[gold_ob])  # the heaps bury the pillars' feet: the coins painted there are the heaps', not a hole to fill
# Behind the pillars the room and the gold each take their own paint (human interventions 30; decisions 29): what the
# key camera saw of each beside the gap, carried on sideways into it. One fill from the gap's rim put a blur of wall
# and gold behind every pillar, and it read as the pillar's foot melting into the heap. Outside the gaps the plate
# is left as it is, so the coins spread over the floor still run across the heaps' edges unbroken.
pp = wc.pixels(plate)
mh, mw = pp.shape[0] // 2, pp.shape[1] // 2
up = lambda m: np.repeat(np.repeat(m, 2, 0), 2, 1)[:pp.shape[0], :pp.shape[1]]
seen_front = up(wc.key_mask([front], PM, K, mw, mh, hiders=[gold_ob]))
seen_gold = up(wc.key_mask([gold_ob], PM, K, mw, mh, hiders=[front]))
# the gaps: where the pillars stood, and wherever layers() took pillar-coloured paint off the plate beside them
gap = wc._dilate(np.maximum(seen_front, (np.abs(pp[..., :3] - wc.pixels(paint)[..., :3]).max(-1) > 0.02).astype(np.float32)), 5)
shrink = lambda m: 1 - wc._dilate(1 - m, 2)
keep_gold, keep_room = shrink(seen_gold) * (1 - gap), shrink((1 - seen_gold) * (1 - seen_front)) * (1 - gap)
wc._save(np.stack([keep_gold, gap, keep_room], -1), ROOT / "assets/gen/cutouts/repaint_vault_own_keep.png")  # a check picture: red the gold kept, green the gaps, blue the room kept
plate_gold = wc.own_plate(plate, keep_gold, ROOT / "assets/gen/cutouts/repaint_vault_gold_plate.png", only=gap)
plate_room = wc.own_plate(plate, keep_room, ROOT / "assets/gen/cutouts/repaint_vault_room_own_plate.png", only=gap)
wc.project_paint(room, plate_room, PM, K, cams, *wc.px_stroke(6.0, K, 1536, q=Q), 90)
wc.project_paint(gold_ob, plate_gold, PM, K, cams, *wc.px_stroke(4.5, K, 1536, 4.5, 14.0, q=Q), 92)  # short strokes: coins, not streaks
wc.project_paint(front, front_paint, PM, K, cams, *wc.px_stroke(4.0, K, 1536, q=Q), 91, facing=True)
wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/vault_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/vault", KV.get("tag", "p"))
