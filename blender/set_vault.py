"""M4, the vault: a low stone undercroft, square pillars carrying lintels, a round iron door in the back wall, heaps of
gold to either side of a flagged path, one hanging lantern. Shots 28, 37 and 71. After the picked painting set_vault.

  blender -b --python blender/set_vault.py -- plate [res=1536x864]                     the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_vault.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]
      [shot=28|37|71] [n=<frames>] [view=x,y,z,ax,ay,az/x,y,z,ax,ay,az] [lens=..]

shot=28, 71: the door swings open on a passage built behind it, and gold comes through: a tongue of coins running
down the path (its picture a strip of the painting's own coins, scripts/coins.py, moving with the flow) and loose
coins thrown ahead of it. shot=37: a coil of scales (scripts/scales.py) arches up through a heap and turns, the heap
swelling over it and coins sliding off. Moving things carry bare paint (no strokes): strokes cannot move with them.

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
SHOT, N = KV.get("shot", ""), S.frame_end
OPEN = SHOT in ("28", "71")  # the door stands open and the gold comes through
rng = np.random.default_rng(json.load(open(ROOT / "config/seeds.json"))["m4_coins"] + int(SHOT or 0))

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

if OPEN:  # the wall is open behind the leaf and a passage runs on behind it: what the open door shows is built (decisions 29)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=DOOR_R, depth=1.0, location=(0, D / 2, DOOR_Z), rotation=(math.radians(90), 0, 0))
    cut, wb = bpy.context.object, parts["room"][2]
    mod = wb.modifiers.new("hole", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cut, "DIFFERENCE", "EXACT"
    wc.activate(wb)
    bpy.ops.object.modifier_apply(modifier="hole")
    bpy.data.objects.remove(cut)
    _n = 48
    _ring = lambda y, r: [(math.cos(2 * math.pi * i / _n) * r, y, DOOR_Z + math.sin(2 * math.pi * i / _n) * r) for i in range(_n)]
    passage = wc.solid("passage", _ring(D / 2, DOOR_R) + _ring(D / 2 + 3.0, DOOR_R) + _ring(D / 2 + 3.0, 0.001),
                       [(j * _n + i, j * _n + (i + 1) % _n, (j + 1) * _n + (i + 1) % _n, (j + 1) * _n + i) for j in range(2) for i in range(_n)], wc.flat_mat("passage", (0.05, 0.06, 0.16)))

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
START_POS, START_AIM, END_POS, END_AIM = KEY_POS, KEY_AIM, Vector((0.0, -1.6, 1.5)), Vector((0, 4, 1.5))
if KV.get("view"):  # a shot's own move, inside what the key frame saw
    _a, _b = ([float(t) for t in v.split(",")] for v in KV["view"].split("/"))
    START_POS, START_AIM, END_POS, END_AIM = Vector(_a[:3]), Vector(_a[3:]), Vector(_b[:3]), Vector(_b[3:])
cam.data.lens = float(KV.get("lens", SHOT_LENS))
cams = [PM] + wc.push_move(cam, START_POS, START_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
front = wc.joined("pillars", parts["pillars"] + parts["lamp"], cuts=1)
gold_ob = wc.joined("gold", parts["gold"], cuts=0)
room = wc.joined("room", parts["room"] + (parts["door"][:1] if OPEN else parts["door"]), cuts=0)
door_ob = wc.joined("door", parts["door"][1:], cuts=0) if OPEN else None  # the leaf with its straps, bar and boss: it swings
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


# ---- the moving gold (shots 28, 37, 71) ----
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def lit(name, img, repeat=False, vector=None):
    """Paint that is its own light, cut by the picture's alpha: returns the material, its picture node and its light."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e, tr, mix = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    t.image, t.extension = img, "REPEAT" if repeat else "CLIP"
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(t.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, t, e


def loose_coins(count, size=0.11):
    """Coins of the painting's own (scripts/coins.py), each a small flat card."""
    mats = [lit(f"coin_{k}", wc.load(ROOT / f"assets/gen/cutouts/coin_{k}.png"))[0] for k in range(8)]
    out = []
    for i in range(count):
        r = size / 2 * float(rng.uniform(0.85, 1.2))
        me = bpy.data.meshes.new(f"loose_{i}")
        me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="uv").data
        for l, c in zip(uv, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l.uv = c
        me.materials.append(mats[i % 8])
        ob = bpy.data.objects.new(f"loose_{i}", me)
        S.collection.objects.link(ob)
        ob.visible_shadow = False
        out.append(ob)
    return out


def place(ob, f, loc, rot):
    ob.location, ob.rotation_euler = loc, rot
    ob.keyframe_insert("location", frame=f)
    ob.keyframe_insert("rotation_euler", frame=f)


if OPEN:
    wc.project_paint(door_ob, plate_room, PM, K, cams, dens=0)
    hinge = bpy.data.objects.new("door_hinge", None)  # the straps run to the leaf's right edge: it turns there, its free edge coming into the room
    S.collection.objects.link(hinge)
    hinge.location = (DOOR_R, YD - 0.1, DOOR_Z)
    bpy.context.view_layer.update()
    door_ob.parent, door_ob.matrix_parent_inverse = hinge, hinge.matrix_world.inverted()
    for f in range(1, N + 1):
        u = min(max((f - 1) / 16, 0.0), 1.0) - 1
        hinge.rotation_euler.z = math.radians(64 if SHOT == "71" else 10 + 54 * (1 + 2.2 * u ** 3 + 1.2 * u ** 2))  # thrown open: a little past, and back
        hinge.keyframe_insert("rotation_euler", frame=f)
    BIG = 1.0 if SHOT == "71" else 0.0
    YB = YD + 2.8  # the pour's far end, up the passage
    F0, F1 = (-0.3, -5.4) if SHOT == "71" else (YD - 0.3, -0.6)  # where its nose is at the shot's start and end
    nose = lambda f: F0 + (F1 - F0) * min(max((f - 2) / (N - 2), 0.0), 1.0) ** 0.85

    LUMP = float(KV.get("lump", 0.14))

    def pour(x, y, F):
        """The poured gold's height at (x, y) when its nose has reached y = F, and its half-width there."""
        s, out = y - F, sm((YD - y) / 2.2)  # how far behind the nose; how far out of the door
        # a heap, not a moulded tongue: its edge wanders and its back is lumpy, and the lumps go with the flow
        w = (1.2 + (0.9 + 0.7 * BIG) * out) * np.sqrt(np.clip(s / 1.0, 0, 1)) * (1 + LUMP * 0.6 * np.sin(2.9 * s + 0.4) * out)
        h0 = (1.05 - (0.6 - 0.3 * BIG) * out) * np.sqrt(np.clip(s / 1.4, 0, 1))
        lump = 0.55 * np.sin(3.1 * x + 1.3) * np.sin(2.3 * s + 0.7) + 0.45 * np.sin(5.3 * x - 2.0 * s + 2.1)
        h = h0 * (1 - np.clip(np.abs(x) / np.maximum(w, 1e-3), 0, 1) ** 2) ** 0.8 * (1 + LUMP * lump)
        # and it is coins, not a skin: its back is knobbly at a coin's size, so its outline against the room is too
        # (human interventions 52: "harshness of the edge between the flow and the rest of the scene")
        knob = 0.5 * (np.sin(83.0 * x + 1.1) * np.sin(71.0 * s + 0.3) + np.sin(57.0 * x - 49.0 * s + 2.0) * np.sin(64.0 * x + 38.0 * s))
        return h + KNOB * knob * np.clip(h / 0.06, 0, 1), w

    KNOB = float(KV.get("knob", 0.009))
    NU, NV = (241, 420) if KNOB else (29, 72)  # fine enough to carry the knobs
    gu, gv = np.meshgrid(np.linspace(-1, 1, NU), np.linspace(0, 1, NV) ** 1.5)  # finer toward the nose

    def pour_coords(F):
        y = F + (YB - F) * gv
        _h, w = pour(0 * y, y, F)
        x = gu * w
        return np.stack([x, y, pour(x, y, F)[0] + 0.012], -1).reshape(-1, 3)

    tongue = wc.solid("pour", pour_coords(F0).tolist(), [(j * NU + i, j * NU + i + 1, (j + 1) * NU + i + 1, (j + 1) * NU + i) for j in range(NV - 1) for i in range(NU - 1)])
    for pl in tongue.data.polygons:
        pl.use_smooth = True
    # its picture lies on it from above and runs with it: a metre of the strip is a metre of floor, whatever the nose does
    # Painted as the heaps are (human interventions 37: "the gold coming out of the vault looks CG": it carried a
    # strip of crisp outlined coins, scripts/coins.py): the strip is the heaps' own stipple (scripts/gold_strip.py),
    # the pour is lit as the painting lights a heap, bright gold along its crest and a deep orange where it meets the
    # floor, and its rim is ragged, dabs of gold thinning out over the flags, not a clean line.
    POUR = KV.get("pour_strip", "assets/gen/code/pour_paint.png")  # painted by the image model (scripts/pour_paint.py); before, the stipple made by code: assets/gen/code/gold_strip.png
    pm_, pt, pe = lit("pour", wc.load(ROOT / POUR), repeat=True)
    if "pour_paint" in POUR:
        pt.extension = "MIRROR"  # it repeats mirrored: no seam
    nt = pm_.node_tree
    geo, mp, sep, mul = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange"))
    # the painted strip is seven coins across: 0.77 m of floor, a coin of 11 cm, as the painting's own coins are at
    # the pour's distance (the stipple: 2.4). It repeats mirrored, and the mirror's line is kept off the pour's crest
    PSC = float(KV.get("pour_scale", 0.7 if "pour_paint" in POUR else 2.4))
    mp.inputs["Location"].default_value[0] = 0.31 if "pour_paint" in POUR else 0.0
    mp.inputs["Scale"].default_value = (1 / (1.1 * PSC), 1 / (2.2 * PSC), 1)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], pt.inputs["Vector"])
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mul.interpolation_type = "SMOOTHSTEP"  # by its height: 0 on the floor, 1 from half a metre up
    mul.inputs["From Min"].default_value, mul.inputs["From Max"].default_value = 0.0, 0.5
    nt.links.new(sep.outputs["Z"], mul.inputs["Value"])
    tint, shade = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
    tint.data_type = shade.data_type = "RGBA"
    tint.blend_type, shade.blend_type = "MULTIPLY", "MIX"
    rgba = lambda node, name: [i_ for i_ in node.inputs if i_.name == name and i_.type == "RGBA"][0]
    tint.inputs["Factor"].default_value = 1.0
    nt.links.new(pt.outputs["Color"], rgba(tint, "A"))
    rgba(tint, "B").default_value = (0.78, 0.36, 0.13, 1)  # the heaps' shadow: a deep orange, not grey
    nt.links.new(mul.outputs[0], shade.inputs["Factor"])
    nt.links.new([o for o in tint.outputs if o.type == "RGBA"][0], rgba(shade, "A"))
    nt.links.new(pt.outputs["Color"], rgba(shade, "B"))
    # and by its slope, as the painting shades a heap: its flanks and the hollows between its lumps go to the heaps'
    # red-brown, in broad patches, so that it is not one even stipple from crest to rim
    slope, slm, patch, pm2, add, dark = (nt.nodes.new(k) for k in ("ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix"))
    nt.links.new(geo.outputs["Normal"], slope.inputs[0])
    slm.inputs["From Min"].default_value, slm.inputs["From Max"].default_value = 0.985, 0.8
    slm.inputs["To Min"].default_value, slm.inputs["To Max"].default_value = 0.0, float(KV.get("pour_shade", 0.7))
    nt.links.new(slope.outputs["Z"], slm.inputs["Value"])
    patch.inputs["Scale"].default_value, patch.inputs["Detail"].default_value = 2.2, 2.0
    nt.links.new(mp.outputs["Vector"], patch.inputs["Vector"])  # the patches go with the flow, as the stipple does
    pm2.inputs["From Min"].default_value, pm2.inputs["From Max"].default_value = 0.52, 0.7
    pm2.inputs["To Min"].default_value, pm2.inputs["To Max"].default_value = 0.0, 0.35
    nt.links.new(patch.outputs[0], pm2.inputs["Value"])
    add.operation, add.use_clamp = "ADD", True
    nt.links.new(slm.outputs[0], add.inputs[0])
    nt.links.new(pm2.outputs[0], add.inputs[1])
    dark.data_type, dark.blend_type = "RGBA", "MULTIPLY"
    nt.links.new(add.outputs[0], dark.inputs["Factor"])
    nt.links.new([o for o in shade.outputs if o.type == "RGBA"][0], rgba(dark, "A"))
    rgba(dark, "B").default_value = (0.6, 0.22, 0.09, 1)
    nt.links.new([o for o in dark.outputs if o.type == "RGBA"][0], pe.inputs["Color"])
    lift = nt.nodes.new("ShaderNodeMath")
    lift.operation = "MULTIPLY_ADD"
    nt.links.new(mul.outputs[0], lift.inputs[0])
    lift.inputs[1].default_value, lift.inputs[2].default_value = 0.22, 0.95
    nt.links.new(lift.outputs[0], pe.inputs["Strength"])
    # the ragged rim: `rim` is 0 along the pour's middle and 1 at its edge; gold shows where a coin-sized noise is over it
    rim_uv = tongue.data.uv_layers.new(name="rim")
    for lp in tongue.data.loops:
        rim_uv.data[lp.index].uv = (abs(float(gu.ravel()[lp.vertex_index])), float(gv.ravel()[lp.vertex_index]))
    ru, rs, noise, edge, mixs = (nt.nodes.new(k) for k in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMath"))
    ru.uv_map = "rim"
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 26.0, 1.0
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(ru.outputs["UV"], rs.inputs[0])
    edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = 0.78, 1.0  # the rim's last fifth
    edge.inputs["To Min"].default_value, edge.inputs["To Max"].default_value = 0.25, 0.72
    nt.links.new(rs.outputs["X"], edge.inputs["Value"])
    mixs.operation = "GREATER_THAN"
    nt.links.new(noise.outputs[0], mixs.inputs[0])
    nt.links.new(edge.outputs[0], mixs.inputs[1])
    shader_mix = next(n_ for n_ in nt.nodes if n_.type == "MIX_SHADER")
    for l_ in list(shader_mix.inputs[0].links):
        nt.links.remove(l_)
    nt.links.new(mixs.outputs[0], shader_mix.inputs[0])
    mp2 = None
    if KV.get("dabs", "1") == "1":
        # The join with the room (human interventions 52): the pour met the floor and the heaps along a clean line.
        # Now it thins out into single coins wherever it comes down to what it lies on: `clear` is each point's
        # height over the floor or the heap under it (set every frame with the mesh), and where that is small, or at
        # the rim, the gold shows only as round dabs a coin across, fewer and fewer; they travel with the flow.
        tongue.data.attributes.new("clear", "FLOAT", "POINT")
        COIN = float(KV.get("coin", 0.085))
        at, cl, mx, mp2, vo, sc, thr, dth, a1, a2, both = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMapping", "ShaderNodeTexVoronoi", "ShaderNodeSeparateColor", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
        at.attribute_name = "clear"
        cl.inputs["From Min"].default_value, cl.inputs["From Max"].default_value = 0.0, float(KV.get("clear", 0.16))
        cl.inputs["To Min"].default_value, cl.inputs["To Max"].default_value = 1.0, 0.0
        nt.links.new(at.outputs["Fac"], cl.inputs["Value"])
        edge.inputs["To Min"].default_value, edge.inputs["To Max"].default_value = 0.0, 1.0
        mx.operation = "MAXIMUM"  # how near its edge: 1 on the ground or at the rim
        nt.links.new(cl.outputs[0], mx.inputs[0])
        nt.links.new(edge.outputs[0], mx.inputs[1])
        mp2.inputs["Scale"].default_value = (1 / COIN, 1 / COIN, 1 / COIN)
        nt.links.new(geo.outputs["Position"], mp2.inputs["Vector"])
        vo.feature, vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = "F1", 1.0, 1.0
        nt.links.new(mp2.outputs["Vector"], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Color"], sc.inputs[0])
        thr.inputs["From Min"].default_value, thr.inputs["From Max"].default_value = 0.2, 1.0
        thr.inputs["To Min"].default_value, thr.inputs["To Max"].default_value = 0.0, 0.93
        dth.inputs["From Min"].default_value, dth.inputs["From Max"].default_value = 0.0, 0.45
        dth.inputs["To Min"].default_value, dth.inputs["To Max"].default_value = 1.6, 0.42
        for n_ in (thr, dth):
            nt.links.new(mx.outputs[0], n_.inputs["Value"])
        a1.operation = a2.operation = "GREATER_THAN"
        nt.links.new(sc.outputs[0], a1.inputs[0])  # this coin is there
        nt.links.new(thr.outputs[0], a1.inputs[1])
        nt.links.new(dth.outputs[0], a2.inputs[0])  # and round: within the coin's own radius
        nt.links.new(vo.outputs["Distance"], a2.inputs[1])
        both.operation = "MULTIPLY"
        nt.links.new(a1.outputs[0], both.inputs[0])
        nt.links.new(a2.outputs[0], both.inputs[1])
        for l_ in list(shader_mix.inputs[0].links):
            nt.links.remove(l_)
        nt.links.new(both.outputs[0], shader_mix.inputs[0])
    tongue.data.materials.append(pm_)
    tongue.visible_shadow = False
    for f in range(1, N + 1):
        mp.inputs["Location"].default_value[1] = (nose(1) - nose(f)) / (2.2 * PSC)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        if mp2:
            mp2.inputs["Location"].default_value[1] = (nose(1) - nose(f)) / COIN
            mp2.inputs["Location"].keyframe_insert("default_value", frame=f)

    # Under its edge the pour throws a soft warm shade on what it lies on: a sheet a little wider than the pour and
    # ahead of its nose, lying on the floor and the heaps, seen by the camera only (wc.tint_sheet's kind)
    WIDE, AHEAD = 1.22, 0.3
    ground = lambda x, y: np.maximum(heap(x, y), 0.0)
    shade_ob = None
    if KV.get("pour_shadow", "1") == "1":
        SU, SV = 61, 140
        su, sv = np.meshgrid(np.linspace(-1, 1, SU), np.linspace(0, 1, SV) ** 1.5)

        def shade_coords(F):
            y = (F - AHEAD) + (YB - F + AHEAD) * sv
            _h, w = pour(0 * y, np.maximum(y, F + 0.02), F)
            x = su * (w * WIDE + 0.12)
            return np.stack([x, y, ground(x, y) + 0.006], -1).reshape(-1, 3)

        sm_ = bpy.data.materials.new("pour_shade")
        sm_.use_nodes = True
        snt = sm_.node_tree
        snt.nodes.remove(snt.nodes["Principled BSDF"])
        su_, ss, sr, smix, stb = (snt.nodes.new(k) for k in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix", "ShaderNodeBsdfTransparent"))
        su_.uv_map = "edge"
        snt.links.new(su_.outputs["UV"], ss.inputs[0])
        sr.interpolation_type = "SMOOTHSTEP"
        sr.inputs["From Min"].default_value, sr.inputs["From Max"].default_value = 1.0, 0.72  # nothing at the sheet's edge, full under the pour's
        sr.inputs["To Min"].default_value, sr.inputs["To Max"].default_value = 0.0, float(KV.get("pour_shadow_k", 0.6))
        snt.links.new(ss.outputs["X"], sr.inputs["Value"])
        smix.data_type = "RGBA"
        snt.links.new(sr.outputs[0], smix.inputs["Factor"])
        [i_ for i_ in smix.inputs if i_.name == "A" and i_.type == "RGBA"][0].default_value = (1, 1, 1, 1)
        [i_ for i_ in smix.inputs if i_.name == "B" and i_.type == "RGBA"][0].default_value = (0.42, 0.2, 0.2, 1)  # the painting's shadow on gold and stone: a deep red-brown
        snt.links.new([o for o in smix.outputs if o.type == "RGBA"][0], stb.inputs["Color"])
        snt.links.new(stb.outputs[0], snt.nodes["Material Output"].inputs["Surface"])
        shade_ob = wc.solid("pour_shade", shade_coords(F0).tolist(), [(j * SU + i, j * SU + i + 1, (j + 1) * SU + i + 1, (j + 1) * SU + i) for j in range(SV - 1) for i in range(SU - 1)])
        e_uv = shade_ob.data.uv_layers.new(name="edge")
        for lp in shade_ob.data.loops:  # x: 0 along its middle, 1 at its edge, and 1 at its far-ahead end too
            e_uv.data[lp.index].uv = (max(abs(float(su.ravel()[lp.vertex_index])), 1.0 - float(sv.ravel()[lp.vertex_index]) * 9.0), 0.0)
        shade_ob.data.materials.clear()
        shade_ob.data.materials.append(sm_)
        shade_ob.visible_shadow = shade_ob.visible_diffuse = shade_ob.visible_glossy = shade_ob.visible_transmission = shade_ob.visible_volume_scatter = False

    def on_frame(scene, *_):
        F = nose(scene.frame_current)
        co = pour_coords(F)
        tongue.data.vertices.foreach_set("co", co.ravel())
        if "clear" in tongue.data.attributes:
            tongue.data.attributes["clear"].data.foreach_set("value", (co[:, 2] - ground(co[:, 0], co[:, 1])).astype(np.float32))
        tongue.data.update()
        if shade_ob:
            shade_ob.data.vertices.foreach_set("co", shade_coords(F).ravel())
            shade_ob.data.update()

    bpy.app.handlers.frame_change_pre.append(on_frame)
    # loose coins thrown out ahead of it: each flies from the doorway, lands on the pour or the flags and is carried on
    # fewer and smaller than at first, and gone into the gold once they land: lying on it as crisp discs they read as CG too
    for ob in loose_coins(int(KV.get("loose", 110 if SHOT == "71" else 60)), size=0.075):
        f0 = int(rng.uniform(-30 if SHOT == "71" else 2, N - 6))
        p = np.array([rng.uniform(-0.9, 0.9), YD - 0.3, rng.uniform(0.7, 1.6)])
        v = np.array([rng.normal(0, 1.2), -rng.uniform(3.0, 7.5) * (1.3 if SHOT == "71" else 1.0), rng.uniform(0.5, 3.8)])
        spin, ph, yaw, down = rng.uniform(-14, 14, 3), rng.uniform(0, 6.28, 3), float(rng.uniform(0, 6.28)), False
        place(ob, 1, (p[0], YD + 1.5, 0.3), (0, 0, yaw))  # until its turn it lies under the gold in the passage
        for f in range(max(f0, 1), N + 1):
            t = (f - f0) / 24
            if not down:
                q = p + v * t + np.array([0, 0, -4.9 * t * t])
                g = float(pour(q[0], q[1], nose(f))[0]) + 0.03
                down = q[2] <= g and t > 0
                rot = tuple(ph + spin * t)
            if down:
                q[1] -= (nose(f - 1) - nose(f)) * 0.85 if q[1] - nose(f) > 0.3 else 0.0  # the flow carries it; ahead of the nose it lies still
                q[2], rot = float(pour(q[0], q[1], nose(f))[0]) + 0.03, (0, 0, yaw)
            if f == max(f0, 1) and f > 1:
                place(ob, f - 1, (p[0], YD + 1.5, 0.3), (0, 0, yaw))
            place(ob, f, tuple(q), rot)
            if down:  # it has landed: it sinks into the gold
                place(ob, f + 1, (q[0], q[1], q[2] - 0.2), rot)
                break

if SHOT == "37":
    # The hide (human interventions 52: "the dragon needs repainting so it doesn't look CG either"): painted by the
    # image model in the vault painting's hand and made to repeat (scripts/coil_paint.py; scales=<the old strip made
    # by code>), one tile from the ridge of the back down to the belly on either flank. It was one flat strip of
    # scales twice round a perfect tube, evenly lit, cut off clean where it went into the gold. Now the body is lit
    # as the room lights a thing: warm from the lantern on what faces up, dark with the gold's glow on what faces
    # down; it is a little uneven in girth; and where it goes into the gold, coins lie against it (`clear`, as on
    # the pour: round gaps a coin across, through which the gold behind shows, more of them the nearer the gold).
    SC_PAINT = KV.get("scales", "assets/gen/code/scales_paint.png")
    PAINTED = "scales_paint" in SC_PAINT
    sc_m, sc_t, sc_e = lit("scales", wc.load(ROOT / SC_PAINT), repeat=True)
    sc_e.inputs["Strength"].default_value = 1.2
    if PAINTED:
        nt = sc_m.node_tree
        geo, sep, lit_, low_, mul, add, at, cl, mp2, vo, scol, thr, dth, a1, a2, both = (nt.nodes.new(k) for k in (
            "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMix", "ShaderNodeMix", "ShaderNodeAttribute", "ShaderNodeMapRange",
            "ShaderNodeMapping", "ShaderNodeTexVoronoi", "ShaderNodeSeparateColor", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
        rgba = lambda node, name: [i_ for i_ in node.inputs if i_.name == name and i_.type == "RGBA"][0]
        rout = lambda node: [o for o in node.outputs if o.type == "RGBA"][0]
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        for n_, (f0, f1, t0, t1) in ((lit_, (-0.35, 0.9, 0.0, 1.0)), (low_, (-0.1, -0.9, 0.0, 1.0))):
            n_.interpolation_type = "SMOOTHSTEP"
            n_.inputs["From Min"].default_value, n_.inputs["From Max"].default_value, n_.inputs["To Min"].default_value, n_.inputs["To Max"].default_value = f0, f1, t0, t1
            nt.links.new(sep.outputs["Z"], n_.inputs["Value"])
        mul.data_type = add.data_type = "RGBA"
        mul.blend_type, add.blend_type = "MULTIPLY", "ADD"
        mul.inputs["Factor"].default_value = 1.0
        shade = nt.nodes.new("ShaderNodeMix")  # what faces down is in violet shadow, what faces up takes the lantern
        shade.data_type = "RGBA"
        nt.links.new(lit_.outputs[0], shade.inputs["Factor"])
        rgba(shade, "A").default_value = (0.5, 0.45, 0.7, 1)
        rgba(shade, "B").default_value = (1.05, 1.0, 0.94, 1)
        nt.links.new(sc_t.outputs["Color"], rgba(mul, "A"))
        nt.links.new(rout(shade), rgba(mul, "B"))
        nt.links.new(low_.outputs[0], add.inputs["Factor"])  # and the gold's glow from below
        nt.links.new(rout(mul), rgba(add, "A"))
        rgba(add, "B").default_value = (0.1, 0.04, 0.0, 1)  # faint: at (0.5, 0.2, 0.03) the flank's shadow side went orange and was lost against the gold
        nt.links.new(rout(add), sc_e.inputs["Color"])
        at.attribute_name = "clear"
        cl.inputs["From Min"].default_value, cl.inputs["From Max"].default_value, cl.inputs["To Min"].default_value, cl.inputs["To Max"].default_value = 0.0, float(KV.get("clear", 0.07)), 1.0, 0.0
        nt.links.new(at.outputs["Fac"], cl.inputs["Value"])
        COIN = float(KV.get("coin", 0.085))
        mp2.inputs["Scale"].default_value = (1 / COIN, 1 / COIN, 1 / COIN)
        nt.links.new(geo.outputs["Position"], mp2.inputs["Vector"])  # in the room, not on the body: the coins lie still and the body slides by
        vo.feature, vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = "F1", 1.0, 1.0
        vo.voronoi_dimensions = "3D"
        nt.links.new(mp2.outputs["Vector"], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Color"], scol.inputs[0])
        thr.inputs["From Min"].default_value, thr.inputs["From Max"].default_value, thr.inputs["To Min"].default_value, thr.inputs["To Max"].default_value = 0.1, 1.0, 0.0, 0.97
        dth.inputs["From Min"].default_value, dth.inputs["From Max"].default_value, dth.inputs["To Min"].default_value, dth.inputs["To Max"].default_value = 0.0, 0.5, 1.6, 0.3
        for n_ in (thr, dth):
            nt.links.new(cl.outputs[0], n_.inputs["Value"])
        a1.operation = a2.operation = "GREATER_THAN"
        nt.links.new(scol.outputs[0], a1.inputs[0])
        nt.links.new(thr.outputs[0], a1.inputs[1])
        nt.links.new(dth.outputs[0], a2.inputs[0])
        nt.links.new(vo.outputs["Distance"], a2.inputs[1])
        both.operation = "MULTIPLY"
        nt.links.new(a1.outputs[0], both.inputs[0])
        nt.links.new(a2.outputs[0], both.inputs[1])
        shader_mix = next(n_ for n_ in nt.nodes if n_.type == "MIX_SHADER")
        if KV.get("coil_dabs", "1") == "1":
            for l_ in list(shader_mix.inputs[0].links):
                nt.links.remove(l_)
            nt.links.new(both.outputs[0], shader_mix.inputs[0])
    if KV.get("coil_flat") == "1":  # a test: the body in one flat colour, to see its outline
        for l_ in list(sc_e.inputs["Color"].links):
            sc_m.node_tree.links.remove(l_)
        sc_e.inputs["Color"].default_value = (1, 0, 1, 1)
    coils = []
    slide = loose_coins(90)
    # each coil: where it arches (x, y), which way its arch faces, when it comes up, how big round and how thick
    for ci, (cx, cy, face, late, R, r) in enumerate(((3.3, 2.5, -29, 0, 1.3, 0.42), (3.1, 3.9, -20, 36, 0.9, 0.32))):  # in the right heap's deep gold, each broadside to the camera; the second passes behind the far pillar
        hz = float(heap(np.array(cx), np.array(cy)))
        MU, MV = (192, 28) if PAINTED else (96, 18)
        girth = (lambda i: 1 + 0.06 * math.sin(3 * 2 * math.pi * i / MU + 1.0 + ci) + 0.035 * math.sin(7 * 2 * math.pi * i / MU + 0.4)) if PAINTED else (lambda i: 1.0)
        tv = [((R + r * girth(i) * math.cos(2 * math.pi * j / MV)) * math.cos(2 * math.pi * i / MU), r * girth(i) * math.sin(2 * math.pi * j / MV), (R + r * girth(i) * math.cos(2 * math.pi * j / MV)) * math.sin(2 * math.pi * i / MU))
              for i in range(MU) for j in range(MV)]
        tf = [(i * MV + j, ((i + 1) % MU) * MV + j, ((i + 1) % MU) * MV + (j + 1) % MV, i * MV + (j + 1) % MV) for i in range(MU) for j in range(MV)]
        coil = wc.solid(f"coil_{ci}", tv, tf)
        uv = coil.data.uv_layers.new(name="uv").data
        for pl, (i, j) in zip(coil.data.polygons, ((i, j) for i in range(MU) for j in range(MV))):
            for li, (di, dj) in zip(pl.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
                if PAINTED:  # the tile twice round the ring; across it, the ridge of the back (the ring's outside) at the tile's top, the belly at its foot, the same on either flank
                    uv[li].uv = ((i + di) / MU * 2, 0.8 * (1 - 2 * min((j + dj) / MV, 1 - (j + dj) / MV)))  # not the tile's top row and a half: the painter lit them pale, and only the ridge shows
                else:
                    uv[li].uv = ((i + di) / MU * 6, (j + dj) / MV * 2)
            pl.use_smooth = True
        coil.data.materials.append(sc_m)
        coil.visible_shadow = False
        up = lambda f, late=late: sm((f - late - 18) / 44) * (1 - sm((f - late - 96) / 44))  # it comes up, turns, and goes under again
        where = lambda f, ci=ci, cx=cx, cy=cy, hz=hz, R=R, r=r, up=up, face=face: ((cx, cy, hz - R - r - 0.12 + (0.67 if ci == 0 else 0.5) * up(f)), (0, -(f - 1) / 24 * 0.3, math.radians(face)))
        for f in range(1, N + 1):
            coil.location, coil.rotation_euler = where(f)  # under: the tube's back a hand below the gold; up: a foot of it clear. It turns about its own ring: the scales run along the arch
            coil.keyframe_insert("location", frame=f)
            coil.keyframe_insert("rotation_euler", frame=f)
        if PAINTED:
            coil.data.attributes.new("clear", "FLOAT", "POINT")
            coils.append((coil, np.array(tv), where, lambda f, up=up: 0.1 * up(f)))
        # the heap swells over it: a soft rise in the gold's own mesh, its paint riding up with it
        mark = bpy.data.objects.new(f"swell_{ci}", None)
        S.collection.objects.link(mark)
        mark.location, mark.scale = (cx, cy, hz), (1.5, 1.5, 1.5)
        tx = bpy.data.textures.new(f"swell_{ci}", "BLEND")
        tx.progression = "SPHERICAL"
        dm = gold_ob.modifiers.new(f"swell_{ci}", "DISPLACE")
        dm.texture, dm.texture_coords, dm.texture_coords_object, dm.direction, dm.mid_level = tx, "OBJECT", mark, "Z", 0.0
        for f in range(1, N + 1):
            dm.strength = 0.12 * up(f)
            dm.keyframe_insert("strength", frame=f)
        # and coins slide off it
        for ob in slide[ci::2]:
            a, d0 = float(rng.uniform(3.4, 6.0)), float(rng.uniform(0.3, 0.9))  # on the side of the arch the camera sees
            go, far, yaw = int(late + rng.uniform(22, 70)), float(rng.uniform(0.35, 1.0)), float(rng.uniform(0, 6.28))
            spin = rng.uniform(-9, 9, 3)
            for f in range(1, N + 1):
                u = sm((f - go) / 16)
                d = d0 + far * u
                x, y = cx + d * math.cos(a), cy + d * math.sin(a)
                z = float(heap(np.array(x), np.array(y))) + 0.12 * up(f) * max(1 - d / 1.5, 0) + 0.03 + 0.12 * math.sin(math.pi * u)
                place(ob, f, (x, y, z), tuple(spin * u * (1 - u)) [:2] + (yaw + spin[2] * u * 0.3,))
    if coils:
        from mathutils import Euler

        def coil_frame(scene, *_):  # each point's height over the gold it stands in, for the coins that lie against it
            for ob_, loc_, where_, swell_ in coils:
                (lx, ly, lz), rot = where_(scene.frame_current)
                w_ = loc_ @ np.array(Euler(rot, "XYZ").to_matrix()).T + np.array((lx, ly, lz))
                ob_.data.attributes["clear"].data.foreach_set("value", (w_[:, 2] - heap(w_[:, 0], w_[:, 1]) - swell_(scene.frame_current)).astype(np.float32))
                if KV.get("coil_debug"):
                    from mathutils import Vector as V_
                    gi = gold_ob.matrix_world.inverted()
                    for dx, dy in ((0, 0), (-0.8, 0), (-1.2, 0), (0, -0.5), (-0.8, -0.5), (-1.2, -0.5), (0.8, 0)):
                        hit, loc, _n, _i = gold_ob.ray_cast(gi @ V_((lx + dx, ly + dy, 5.0)), V_((0, 0, -1)))
                        print("GOLD", ob_.name, dx, dy, "mesh", round((gold_ob.matrix_world @ loc).z, 3) if hit else None, "heap", round(float(heap(np.array(lx + dx), np.array(ly + dy))), 3), flush=True)
                    mw_ = np.array(ob_.matrix_world)
                    t_ = loc_ @ mw_[:3, :3].T + mw_[:3, 3]
                    c_ = w_[:, 2] - heap(w_[:, 0], w_[:, 1]) - swell_(scene.frame_current)
                    print("COIL", scene.frame_current, ob_.name, "where", np.round(np.array((lx, ly, lz)), 3), "matrix", np.round(mw_[:3, 3], 3), "diff", float(np.abs(t_ - w_).max()), "clear", float(c_.min()), float(np.percentile(c_, 50)), float(c_.max()), "z", float(w_[:, 2].min()), float(w_[:, 2].max()), "heap", float(heap(w_[:, 0], w_[:, 1]).min()), float(heap(w_[:, 0], w_[:, 1]).max()), flush=True)
                ob_.data.update()

        bpy.app.handlers.frame_change_pre.append(coil_frame)

wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/vault_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/vault", KV.get("tag", "p"))
