"""M4, the tower outside and its valley, fitted to the approved cover (shots 3, 4 and the other exterior key frames).

  blender -b --python blender/set_exterior.py -- plate [res=1440x1440]                 the built set lit plainly, from the cover's camera
  blender -b --python blender/set_exterior.py -- <still|anim> paint=<cover> clean=<clean plate> [frames=..] [q=1] [lens=37] [seen=F0,F1]
                                                                                       shots 3 and 4: the move into the cover
  ... -- still paint=<cover> clean=<..> strokes=0 frames=<F> res=1440x1440 lens=35 [hide=tower]
                                                                                       the source of a later key frame (and of its clean plate)
  ... -- <still|anim> key=<F> paint=<repaint of that source> clean=<the hide=tower source> seen=F0,F1 [frames=..]
                                                                                       the move from key frame F on
  ... -- plate shot=6 [res=1536x864]                                                   shot 6's plain key frame (the tower from below)
  ... -- <still|anim> shot=6 paint=<repaint of that plate> [clouds=7]                  shot 6: clouds from assets/gen/cutouts/cloud_*.png

The cover is this set's first key frame, so nothing is repainted for it: the set is built to the cover's camera
(scripts/fit_cover.py -> config/exterior_fit.json) and the cover itself is projected (decisions 24). The land is one
height field (the camera's hilltop, a dip full of trees, the tower's knoll, the valley floor); each key camera gets a
relief of what it sees of it (world_common.relief), cut into bands by distance so strokes can grow with distance.
Run under scripts/capped.sh.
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
S = wc.start("m4_exterior", frames=int(KV.get("n", 588)), strokes=False)
FIT = json.load(open(ROOT / "config/exterior_fit.json"))
CAM = Vector(FIT["cam"])
K = FIT["lens"] / FIT["sensor"]
HILL_Z = FIT["block"]["top"] - FIT["block"]["height"]  # the grass the stone block stands on
VALLEY = -8.0  # the river: a shallow valley hides little from the cover's camera, so little is laid bare as the camera moves in


# ---- the land: one height field, the tower's foot at the origin ----
def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ground(x, y):
    r = np.hypot(x, y)
    lawn = 0.3 * np.clip(x - 4, 0, 40)  # the lawn round the tower rises to its right, into upland that carries on behind it
    west = smooth((12 - x) / 16)  # only left of the tower does the ground fall away to the valley; ahead it falls to the dip everywhere
    falls = np.clip(r - 9, 0, None) * np.where(y < 0, np.maximum(west, smooth(-y / 12)), west)
    knoll = np.maximum(lawn - 0.3 * falls, VALLEY)
    rc = np.hypot(x - CAM.x, y - CAM.y)
    hill = np.where(rc < 3, HILL_Z, np.where(rc < 4.8, HILL_Z - 0.25 * (rc - 3) ** 2, HILL_Z - 0.81 - 0.9 * (rc - 4.8)))  # the hilltop under the camera, with a brow
    return np.maximum(knoll, hill)


def land(x, y):
    g = ground(x, y)
    belt = smooth((-2.2 - g) / 1.0) * smooth((g - VALLEY) / 1.5)  # trees stand on the slopes under the lawn, down to the river
    lumps = 0.7 * np.sin(x * 0.45 + 1.3) * np.cos(y * 0.4) + 0.5 * np.sin(x * 0.21 - y * 0.27 + 0.7)
    return g + belt * (3.5 + lumps)


# ---- the tower: a battered shaft, a cornice, an arcade of posts round a lit core, an eight-sided roof with a flared skirt ----
def mat(name, rgb):
    return wc.flat_mat(name, rgb)


STONE, ROOF, WOOD, PAGE, GLASS, GRASS = mat("stone", (0.85, 0.72, 0.42)), mat("roof", (0.55, 0.16, 0.10)), mat("wood", (0.35, 0.16, 0.07)), mat("page", (0.9, 0.85, 0.65)), mat("glass", (0.8, 0.6, 0.3)), mat("grass", (0.3, 0.42, 0.12))
Z_DECK, Z_EAVE, Z_BREAK, Z_APEX = 14.75, 17.45, 21.4, 27.65
tower_parts = [wc.lathe("shaft", [(4.07, -1.0), (4.07, 0.0)] + [(4.07 - 0.13 * j / 20, 14.2 * j / 20) for j in range(1, 20)] + [(3.94, 14.2), (4.13, 14.35), (4.13, Z_DECK), (3.9, Z_DECK), (3.9, 15.05), (3.7, 15.05), (2.4, 15.05), (2.4, 17.3), (3.9, 17.3)], n=72, mat=STONE)]
N_POST = 16
for i in range(N_POST):
    a = 2 * math.pi * (i + 0.5) / N_POST
    tower_parts.append(wc.lathe(f"post_{i}", [(0.15, 15.05), (0.13, 16.6), (0.2, 16.7)], n=8, centre=(3.72 * math.cos(a), 3.72 * math.sin(a)), mat=STONE))
tower_parts.append(wc.lathe("lintel", [(3.55, 16.7), (3.9, 16.7), (3.95, 17.3), (3.55, 17.3)], n=72, mat=STONE))
ROOF_A = math.radians(float(KV.get("roof_a", -105)))  # a hip of the roof faces the camera, a little to the left
rings = [(3.95, 17.25), (8.5, 17.2), (8.55, Z_EAVE), (5.5, 19.2), (3.7, Z_BREAK), (1.9, 24.5), (0.12, Z_APEX)]
tower_parts.append(wc.lathe("roof", rings, n=8, mat=ROOF, a0=ROOF_A))
tower_parts.append(wc.lathe("finial", [(0.12, Z_APEX), (0.12, 28.45), (0.32, 28.6), (0.45, 28.9), (0.32, 29.2), (0.08, 29.35), (0.02, 29.9)], n=12, mat=STONE))

# ---- the lectern with its open book, the stone block and the orb, where the cover's camera sees them ----
B = FIT["board"]
yaw, tilt = math.radians(B["yaw_deg"]), math.radians(B["tilt_deg"])
ax = Vector((math.cos(yaw), math.sin(yaw), 0))
back = Vector((-math.sin(yaw) * math.cos(tilt), math.cos(yaw) * math.cos(tilt), math.sin(tilt)))
nrm = ax.cross(back)
fm = Vector(B["front_mid"])
bc = fm + back * B["d"] / 2
fg_parts = [wc.obox("lectern_board", bc - nrm * 0.03, ax, back, nrm, (B["w"], B["d"], 0.06), WOOD)]
for sgn in (-1, 1):  # the open book: two blocks of pages on a cover
    fg_parts.append(wc.obox(f"book_pages_{sgn}", bc + ax * sgn * 0.215 + back * 0.01 + nrm * 0.035, ax, back, nrm, (0.42, B["d"] - 0.1, 0.07), PAGE))
flat_back = Vector((-math.sin(yaw), math.cos(yaw), 0))
body_c = fm + flat_back * (B["d"] * math.cos(tilt) / 2)
bw, bd = B["w"] * 0.86, B["d"] * math.cos(tilt) * 0.8
verts = []
for top in (0, 1):
    for sy in (-1, 1):
        for sx in (-1, 1):
            p = body_c + ax * sx * bw / 2 + flat_back * sy * bd / 2
            # the top follows the board's underside
            z = fm.z + (p - fm).dot(flat_back) * math.tan(tilt) - 0.06 if top else HILL_Z - 0.4
            verts.append((p.x, p.y, z))
fg_parts.append(wc.solid("lectern_body", verts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], WOOD, cuts=3))
BL = FIT["block"]
by = math.radians(BL["yaw_deg"])
fg_parts.append(wc.obox("block", (BL["centre"][0], BL["centre"][1], BL["top"] - (BL["height"] + 0.3) / 2), (math.cos(by), math.sin(by), 0), (-math.sin(by), math.cos(by), 0), (0, 0, 1),
                        (BL["sides"][0], BL["sides"][1], BL["height"] + 0.3), STONE))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=FIT["orb"]["r"], location=FIT["orb"]["centre"])
orb = bpy.context.object
orb.name = "orb"
orb.data.materials.append(GLASS)

# ---- the cover's camera ----
bpy.ops.object.camera_add(location=CAM, rotation=(math.radians(90 + FIT["pitch_deg"]), 0, 0))
cam = bpy.context.object
cam.name = "cam"
cam.data.lens, cam.data.sensor_width, cam.data.sensor_fit = FIT["lens"], FIT["sensor"], "HORIZONTAL"
cam.data.clip_start, cam.data.clip_end = 0.05, 2000
S.camera = cam
bpy.context.view_layer.update()
PM = cam.matrix_world.copy()

SHOT = KV.get("shot", "34")


def stroke_at(dist, wpx, lpx, k, across):
    """Density, length and width of strokes that are wpx by lpx pixels of a key frame `across` pixels wide, at this distance."""
    px = dist / (k * across)
    return 4.8 / (lpx * px) * Q, lpx * px, wpx * px


def look(pos, aim):
    return (aim - pos).to_track_quat("-Z", "Y").to_euler()


if SHOT == "6":
    # ---- shot 6: the tower from below, painted clouds racing through the sky (76 frames) ----
    # The key camera stands on the lawn and looks up the shaft on a 14 mm lens; the shot is 18 mm and creeps toward the
    # tower's foot, inside the key frame. The clouds are cut-out cards between the tower and the far sky, each stroked,
    # crossing at their own distances.
    S.frame_end = N6 = int(KV.get("n", 76))
    for o in fg_parts + [orb]:
        bpy.data.objects.remove(o)
    KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = Vector((-10.0, -22.0, 0.6)), Vector((0.0, 0, 13.5)), 16, 20  # 24 m out, among the treetops under the lawn: far enough for the roof's point to clear its eaves
    END_POS = KEY_POS.lerp(Vector((0, 0, 3.0)), 0.07)
    cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, look(KEY_POS, KEY_AIM), KEY_LENS
    PM6, K6, ASP = wc.cam_matrices(cam, [1])[0], KEY_LENS / cam.data.sensor_width, 16 / 9
    if PLATE:
        gx, gy = np.meshgrid(np.linspace(-70, 70, 201), np.linspace(-80, 60, 201))
        gz = land(gx, gy)
        wc.solid("land_plain", np.stack([gx, gy, gz], -1).reshape(-1, 3).tolist(), [(j * 201 + i, j * 201 + i + 1, (j + 1) * 201 + i + 1, (j + 1) * 201 + i) for j in range(200) for i in range(200)], GRASS)
        bpy.ops.object.light_add(type="SUN", rotation=(math.radians(72), 0, math.radians(-100)))  # a low sun from the west, as on the cover
        bpy.context.object.data.energy, bpy.context.object.data.color = 4.0, (1.0, 0.72, 0.42)
        S.world = bpy.data.worlds.new("sky")
        S.world.use_nodes = True
        S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.22, 0.2, 0.6, 1)
        wc.render_setup(KV, 1536, 864)
        wc.render("still", KV, ROOT / "renders/m4/exterior", KV.get("tag", "plate6"))
        sys.exit(0)
    cam.data.lens = SHOT_LENS
    for f in (1, N6):
        cam.location = KEY_POS.lerp(END_POS, (f - 1) / (N6 - 1))
        cam.keyframe_insert("location", frame=f)
    cams = [PM6] + wc.cam_matrices(cam, (1, N6))
    wc.STROKES = KV.get("strokes", "1") == "1"
    paint = wc.load(ROOT / PAINT)
    tower = wc.joined("tower", tower_parts, cuts=2)
    lands = wc.relief("land", land, PM6, K6, ASP, n=int(KV.get("grid", 360)))
    plate = wc.room_plate(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower], PM6, K6, ROOT / "assets/gen/cutouts/ext_shot6_land_plate.png", seamless=True)
    wc.project_paint(tower, paint, PM6, K6, cams, *stroke_at(27.0, 3.0, 14.0, K6, 1536), 60, facing=True)
    for n_, (key, dist) in enumerate({"0": 6.0, "1": 26.0, "2": 61.0, "3": 250.0, "skirt": 0}.items()):
        if key in lands:
            wc.project_paint(lands[key], plate, PM6, K6, cams, *(stroke_at(dist, 5.2, 23.5, K6, 1536) if dist else (0, 0, 0)), 61 + n_)
    # the clouds: each card faces the key camera and slides across the picture, the near ones faster
    import random
    rng = random.Random(wc.SEED + 6)
    sprites = sorted((ROOT / "assets/gen/cutouts").glob("cloud_*.png"))
    right, up, fwd = (PM6.to_3x3() @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    for i in range(int(KV.get("clouds", 7)) if sprites else 0):
        img = wc.load(sprites[i % len(sprites)])
        dist = 110 + 22 * i + rng.uniform(-8, 8)
        width = dist * rng.uniform(0.9, 1.5)
        card, height = wc.cutout_card(f"cloud_{i}", img, width, wc.image_mat(f"cloud_{i}", img), n=90)
        if i % 2:
            card.scale.x = -1
        card.rotation_euler = PM6.to_euler()
        v = rng.uniform(-0.42, 0.42)  # where it crosses: a fraction of the key frame's height from its middle
        span = dist / K6  # the key frame's width at this distance
        centre = PM6.translation + fwd * dist + up * (v * span / ASP - height / 2)
        phase, travel = rng.uniform(-0.3, 0.3), 0.75 * (170 / dist)  # the fraction of the picture's width it crosses in the shot
        for f, t in ((1 - 3 * N6, -3.5), (4 * N6, 3.5)):  # keys far outside the shot: the speed inside it is even
            card.location = centre + right * span * (phase + travel * t)
            card.keyframe_insert("location", frame=f)
        wc.strokes(card, image=img, density=stroke_at(dist, 6, 28, K6, 1536)[0], length=stroke_at(dist, 6, 28, K6, 1536)[1], width=stroke_at(dist, 6, 28, K6, 1536)[2],
                   seed=70 + i, flow=wc.grain(card, "x", n=7), hide_surface=True)
    wc.paint_light()
    wc.render_setup(KV)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/exterior_shot6.blend"))
    wc.render(MODE, KV, ROOT / "renders/m4/exterior", KV.get("tag", "s6"))
    sys.exit(0)

if PLATE:
    land_obs = wc.relief("land", land, PM, K, 1.0, n=int(KV.get("grid", 240)), mat=GRASS)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-60)))
    bpy.context.object.data.energy = 3.0
    S.world = bpy.data.worlds.new("sky")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.55, 0.8, 1)
    wc.render_setup(KV, 1440, 1440)
    wc.render("still", KV, ROOT / "renders/m4/exterior", KV.get("tag", "plate"))
    sys.exit(0)

# ---- shots 3 and 4: the move into the cover (decisions 24: the cover is the key frame) ----
N = S.frame_end
END, PITCH_END = Vector((0.0, -26.0, 13.3)), 7.5  # in front of the tower, a little higher, looking up at the belfry
cam.data.lens = float(KV.get("lens", 37))  # tighter than the cover's 35 mm: the cover's worn border stays out of frame
for f in sorted(set(range(1, N + 1, 4)) | {N}):
    t = (f - 1) / (N - 1)
    e = t * t * (3 - 2 * t)
    cam.location = CAM.lerp(END, e)
    cam.rotation_euler = (math.radians(90 + FIT["pitch_deg"] + (PITCH_END - FIT["pitch_deg"]) * float(smooth((t - 0.35) / 0.65))), 0, 0)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
F0, F1 = (int(v) for v in KV.get("seen", f"1,{N}").split(","))
# The key frame: 0 is the cover itself; any other is a frame of this move, repainted from a square 35 mm render made
# there (decisions 26). The land is the relief that key camera sees; the paint is projected from it.
KEYF = int(KV.get("key", 0))
PMK = wc.cam_matrices(cam, [KEYF])[0] if KEYF else PM
cams = [PMK] + wc.cam_matrices(cam, sorted({F0, (F0 + F1) // 2, F1}))
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
tower = wc.joined("tower", tower_parts, cuts=2)
fg = wc.joined("fg", fg_parts + [orb], cuts=1)
if KEYF:  # the lectern and the orb are behind every later key camera
    bpy.data.objects.remove(fg)
    fg = None
lands = wc.relief("land", land, PMK, K, 1.0, n=int(KV.get("grid", 360)))
plate = wc.room_plate(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower] + ([fg] if fg else []), PMK, K,
                      ROOT / f"assets/gen/cutouts/ext_key{KEYF}_land_plate.png", seamless=True)


def stroke(dist, wpx, lpx):
    """Density, length and width of strokes that are wpx by lpx pixels of the 1440 px key frame at this distance."""
    px = dist / (K * 1440)
    return 4.8 / (lpx * px) * Q, lpx * px, wpx * px


HIDE = KV.get("hide", "").split(",")
if fg:
    wc.project_paint(fg, paint, PMK, K, cams, 120 * Q, 0.04, 0.009, 80, facing=True)
wc.project_paint(tower, paint, PMK, K, cams, *stroke((PMK.translation - Vector((0, 0, 14))).length, *((2.2, 10.5) if KEYF else (1.6, 7.5))), 81, facing=True)  # finer on the cover, where the courses of stone are a few pixels apart
# strokes grow with distance: each band's are about 5 by 24 pixels of the key frame at its own distance
for n_, (key, dist) in enumerate({"0": 3.2, "1": 26.0, "2": 61.0, "3": 222.0, "skirt": 0}.items()):
    if key in lands:
        wc.project_paint(lands[key], plate, PMK, K, cams, *(stroke(dist, 5.2, 23.5) if dist else (0, 0, 0)), 82 + n_)
for o in bpy.data.objects:
    if o.name.split("_")[0].split(" ")[0] in HIDE:
        o.hide_render = True
wc.paint_light()
if KV.get("debug"):  # each layer in its own flat colour, to see which geometry a fault sits on
    for o, c in [(tower, (1, 1, 0))] + ([(fg, (1, 0, 1))] if fg else []) + [(lands[k_], c_) for k_, c_ in {"0": (0, 1, 0), "1": (0, 0.6, 0.2), "2": (0, 0.6, 1), "3": (0.1, 0.1, 0.5), "skirt": (1, 0, 0)}.items() if k_ in lands]:
        m = bpy.data.materials.new("dbg")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        e, g = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeNewGeometry")
        mx = nt.nodes.new("ShaderNodeMixRGB")
        mx.inputs[0].default_value, mx.inputs[1].default_value, mx.blend_type = 0.5, (*c, 1), "MULTIPLY"
        nt.links.new(g.outputs["Normal"], mx.inputs[2])
        nt.links.new(mx.outputs[0], e.inputs["Color"])
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        o.data.materials.clear()
        o.data.materials.append(m)
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/exterior_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/exterior", KV.get("tag", "p"))
