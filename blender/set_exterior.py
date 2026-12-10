"""M4, the tower outside and its valley, fitted to the approved cover (shots 3, 4 and the other exterior key frames).

  blender -b --python blender/set_exterior.py -- plate [key=F] [res=1440x1440]         the built set lit plainly, from the cover's camera or the move's at frame F
  blender -b --python blender/set_exterior.py -- <still|anim> paint=<cover> clean=<clean plate> [frames=..] [q=1] [lens=37] [seen=F0,F1]
                                                                                       shots 3 and 4: the move into the cover
  ... -- still paint=<cover> clean=<..> strokes=0 frames=<F> res=1440x1440 lens=35 [hide=tower]
                                                                                       the source of a later key frame (and of its clean plate)
  ... -- <still|anim> key=<F> paint=<repaint of that source> clean=<the hide=tower source> seen=F0,F1 [frames=..]
                                                                                       the move from key frame F on
  ... -- plate shot=6 [res=1536x864]                                                   shot 6's plain key frame (the tower from below)
  ... -- <still|anim> shot=6 paint=<repaint of that plate> [clouds=7]                  shot 6: clouds from assets/gen/cutouts/cloud_*.png
  ... -- plate shot=21 door=<0|1> [res=1536x864]                                       shot 21's plain key frames: the door shut, the door open
  ... -- <still|anim> shot=21 paint=<repaint, door open> leaf=<repaint, door shut>     shot 21: the door bursts open (89 frames)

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


# ---- the tower: a battered shaft, a cornice, an arcade of posts round a lit core, a six-sided roof with a flared skirt ----
def mat(name, rgb):
    return wc.flat_mat(name, rgb)


STONE, ROOF, WOOD, PAGE, GLASS, GRASS = mat("stone", (0.85, 0.72, 0.42)), mat("roof", (0.55, 0.16, 0.10)), mat("wood", (0.35, 0.16, 0.07)), mat("page", (0.9, 0.85, 0.65)), mat("glass", (0.8, 0.6, 0.3)), mat("grass", (0.3, 0.42, 0.12))
Z_DECK, Z_EAVE, Z_BREAK, Z_APEX = 14.75, 17.45, 21.4, 27.65
SHOT = KV.get("shot", "34")
# The door (shot 21) is on the side of the tower that neither the cover's camera nor shot 6's sees.
DOOR_A, DOOR_W, DOOR_SPRING, DOOR_ARC, R_FOOT, R_ROOM = math.radians(120), 1.3, 1.6, 1.0, 4.07, 2.2
DOOR_U, DOOR_T = Vector((math.cos(DOOR_A), math.sin(DOOR_A), 0)), Vector((-math.sin(DOOR_A), math.cos(DOOR_A), 0))


def door_top(s, grow=0.0):
    """Height of the doorway's pointed arch s metres from its middle (grow: the same arch that much larger all round)."""
    return DOOR_SPRING + math.sqrt(max((DOOR_ARC + grow) ** 2 - (abs(s) + DOOR_ARC - DOOR_W / 2) ** 2, 0.0))


def door_at(s, z, d):
    """World point s metres across the doorway, z up, d metres out from the wall's face at the foot."""
    return DOOR_U * (R_FOOT + d) + DOOR_T * s + Vector((0, 0, z))


shaft_low = [(4.07 - 0.13 * z / 14.2, z) for z in np.arange(0.08, 3.21, 0.08)] if SHOT == "21" else []
shaft_prof = [(4.07, -1.0), (4.07, 0.0)] + shaft_low + [(4.07 - 0.13 * j / 20, 14.2 * j / 20) for j in range(5 if shaft_low else 1, 20)]
shaft = wc.lathe("shaft", shaft_prof + [(3.94, 14.2), (4.13, 14.35), (4.13, Z_DECK), (3.9, Z_DECK), (3.9, 15.05), (3.7, 15.05), (2.4, 15.05), (2.4, 17.3), (3.9, 17.3)], n=360 if SHOT == "21" else 72, mat=STONE)
tower_parts = [shaft]
N_POST = 16
for i in range(N_POST):
    a = 2 * math.pi * (i + 0.5) / N_POST
    tower_parts.append(wc.lathe(f"post_{i}", [(0.15, 15.05), (0.13, 16.6), (0.2, 16.7)], n=8, centre=(3.72 * math.cos(a), 3.72 * math.sin(a)), mat=STONE))
tower_parts.append(wc.lathe("lintel", [(3.55, 16.7), (3.9, 16.7), (3.95, 17.3), (3.55, 17.3)], n=72, mat=STONE))
# The roof is fitted to the painted one (scripts/fit_roof.py; human interventions 28, 29): six sides, a face toward the
# cover's camera that is narrower than the faces beside it, a quarter of a metre left of the shaft's axis.
RF = FIT["roof"]
HIPS = [math.radians(a) for a in RF["hips_deg"]]
Z_EAVE, Z_BREAK, Z_APEX = RF["z_eave"], RF["z_break"], RF["z_apex"]
rings = [(RF["r_eave"], Z_EAVE - RF["drop"]), (RF["r_eave"] + 0.05, Z_EAVE), (RF["r_mid"], RF["z_mid"]), (RF["r_break"], Z_BREAK), (RF["r_up"], RF["z_up"]), (0.12, Z_APEX)]
roof = wc.lathe("roof", rings, centre=(RF["cx"], 0.0), mat=ROOF, angles=HIPS)
tower_parts.append(roof)
far_parts = []
if SHOT == "34":
    # The cover shows sky under the eaves, to either side of the belfry: its painter left out the underside of the far
    # half of the roof, which a camera below the eaves sees there. Left unbuilt at first (decisions 27), it read as a
    # roof with its back missing once the camera came down (human interventions 31). The far half is built as its own
    # objects, kept out of the paint split (no key picture shows it), and takes the near half's paint turned half
    # way round the roof's axis: the roof's six sides pair off across it.
    import bmesh
    soffit = wc.lathe("roof_under", [(3.7, 17.25), (RF["r_eave"], Z_EAVE - RF["drop"])], centre=(RF["cx"], 0.0), mat=WOOD, angles=HIPS)
    tower_parts.append(soffit)  # the boards under the near eaves: the dark band with brackets the cover has above the belfry
    is_far = lambda c: (c.x - RF["cx"]) * (CAM.x - c.x) + c.y * (CAM.y - c.y) < 0 and (c.x - RF["cx"]) * (0 - c.x) + c.y * (-26.0 - c.y) < 0
    for part in (roof, soffit):
        back = part.copy()
        back.data = part.data.copy()
        back.name = part.name + "_far"
        bpy.context.scene.collection.objects.link(back)
        far_parts.append(back)
        for ob, drop_far in ((part, True), (back, False)):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if is_far(f.calc_center_median()) == drop_far], context="FACES")
            bm.to_mesh(ob.data)
            bm.free()
else:  # seen from below (shots 6, 21): the boards under the eaves, back to the lintel
    tower_parts.append(wc.lathe("roof_under", [(3.7, 17.25), (RF["r_eave"], Z_EAVE - RF["drop"])], centre=(RF["cx"], 0.0), mat=WOOD, angles=HIPS))
tower_parts.append(wc.lathe("finial", [(0.08, Z_APEX - 0.1), (0.08, Z_APEX + 0.8), (0.2, Z_APEX + 0.84), (0.33, Z_APEX + 1.05), (0.33, Z_APEX + 1.22), (0.2, Z_APEX + 1.42), (0.06, Z_APEX + 1.5), (0.02, Z_APEX + 2.0)],
                           n=12, centre=(RF["cx"], 0.0), mat=STONE))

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

def stroke_at(dist, wpx, lpx, k, across):
    """Density, length and width of strokes that are wpx by lpx pixels of a key frame `across` pixels wide, at this distance."""
    px = dist / (k * across)
    return 4.8 / (lpx * px) * Q, lpx * px, wpx * px


def look(pos, aim):
    return (aim - pos).to_track_quat("-Z", "Y").to_euler()


if SHOT == "6":
    # ---- shot 6: the tower from below, painted clouds racing through the sky (76 frames) ----
    # The key camera stands on the lawn and looks up the shaft on a 14 mm lens; the shot is 18 mm and creeps toward the
    # tower's foot, inside the key frame. The clouds are painted cards between the tower and the far sky, crossing at
    # their own distances.
    S.frame_end = N6 = int(KV.get("n", 76))
    for o in fg_parts + [orb]:
        bpy.data.objects.remove(o)
    KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = Vector((-10.0, -22.0, 0.6)), Vector((0.0, 0, 13.5)), 16, 21  # 24 m out, among the treetops under the lawn: far enough for the roof's point to clear its eaves
    END_POS = KEY_POS.lerp(Vector((0, 0, 3.0)), 0.05)  # a short creep on a 21 mm lens: farther or wider, the treetops under the camera slid in from beyond the key frame's corner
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
    front, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower], PM6, K6, ROOT / "assets/gen/cutouts/ext_shot6_land_plate.png", seamless=True, hiders=[lands[k_] for k_ in ("0", "1") if k_ in lands])
    wc.project_paint(tower, front, PM6, K6, cams, *stroke_at(27.0, 3.0, 14.0, K6, 1536), 60, facing=True)
    # the nearest ground is left unstroked: as the camera creeps forward its corner slides in from beyond the key
    # frame's edge, where strokes find no paint and came out white
    for n_, (key, dist) in enumerate({"0": 0, "1": 26.0, "2": 61.0, "3": 250.0, "skirt": 0}.items()):
        if key in lands:
            wc.project_paint(lands[key], plate, PM6, K6, cams, *(stroke_at(dist, 5.2, 23.5, K6, 1536) if dist else (0, 0, 0)), 61 + n_)
    wc.backdrop(plate, PM6, K6)  # behind everything: the relief has gaps past its near treetops, and the creep looked through one
    # the clouds: each card faces the key camera and slides across the picture, the near ones faster
    import random
    rng = random.Random(wc.SEED + 6)
    sprites = sorted((ROOT / "assets/gen/cutouts").glob("cloud_*.png"))
    right, up, fwd = (PM6.to_3x3() @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    for i in range(int(KV.get("clouds", 7)) if sprites else 0):
        img = wc.load(sprites[i % len(sprites)])
        dist = 110 + 22 * i + rng.uniform(-8, 8)
        width = dist * rng.uniform(0.7, 1.1)
        height = width * img.size[1] / img.size[0]
        # A whole card with the painting's own soft edge (its alpha), unstroked: strokes on a cut card broke the
        # clouds into flecks and took black from the transparent pixels round them (production log 50).
        mat = wc.image_mat(f"cloud_{i}", img, alpha=True, emit=1.0)
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        mat.node_tree.links.remove(bsdf.inputs["Base Color"].links[0])
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        card = wc.grid_plane(f"cloud_{i}", width, height, 2, 2, mat)
        if i % 2:
            card.scale.x = -1
        card.rotation_euler = PM6.to_euler()
        span = dist / K6  # the key frame's width at this distance
        v = rng.uniform(0.06, 0.40)  # where it crosses, as a fraction of the key frame's height above its middle: in the sky, clear of the trees and the hill
        centre = PM6.translation + fwd * dist + up * (v * span / ASP - height / 2)
        phase, travel = rng.uniform(-0.3, 0.3), 0.75 * (170 / dist)  # the fraction of the picture's width it crosses in the shot
        for f, t in ((1 - 3 * N6, -3.5), (4 * N6, 3.5)):  # keys far outside the shot: the speed inside it is even
            card.location = centre + right * span * (phase + travel * t)
            card.keyframe_insert("location", frame=f)
    wc.paint_light()
    wc.render_setup(KV)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/exterior_shot6.blend"))
    wc.render(MODE, KV, ROOT / "renders/m4/exterior", KV.get("tag", "s6"))
    sys.exit(0)

if SHOT == "21":
    # ---- shot 21: the tower door bursts open (89 frames) ----
    # The doorway is cut through the shaft: a stone surround, a passage through the wall, and beyond it the foot of the
    # stair (the room, the column, the first steps). The leaf is hinged on the left and swings in against the passage.
    # Two key frames from one camera: the door shut (the leaf's paint) and the door open (everything else).
    import bmesh
    S.frame_end = N21 = int(KV.get("n", 89))
    for o in fg_parts + [orb]:
        bpy.data.objects.remove(o)
    bm = bmesh.new()
    bm.from_mesh(shaft.data)
    gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        sc = Vector((c.x, c.y, 0)).dot(DOOR_T)
        if Vector((c.x, c.y, 0)).dot(DOOR_U) > 0 and abs(sc) < DOOR_W / 2 + 0.06 and 0 < c.z < door_top(max(abs(sc) - 0.06, 0), 0.06):
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(shaft.data)
    bm.free()
    # the surround: a band of stone round the opening, proud of the wall, and the passage behind it
    BAND, PROUD, DEEP = 0.3, 0.14, -(R_FOOT - R_ROOM) - 0.05
    hw = DOOR_W / 2

    def outline(grow):
        pts = [(-(hw + grow), z) for z in np.linspace(-0.3 if grow else 0.0, DOOR_SPRING, 7)]
        c, r = DOOR_ARC - hw, DOOR_ARC + grow  # the left arc turns about a point right of the middle
        a_end = math.acos(-c / r)
        pts += [(c + r * math.cos(a), DOOR_SPRING + r * math.sin(a)) for a in np.linspace(math.pi, a_end, 13)[1:]]
        return pts + [(-x, z) for x, z in reversed(pts[:-1])]

    inner, outer = outline(0.0), outline(BAND)
    n_o = len(inner)
    verts = [door_at(x, z, PROUD) for x, z in inner] + [door_at(x, z, PROUD) for x, z in outer] + [door_at(x, z, -0.6) for x, z in outer] + [door_at(x, z, DEEP) for x, z in inner]
    faces = []
    for i in range(n_o - 1):
        faces += [(i, i + 1, n_o + i + 1, n_o + i), (n_o + i, n_o + i + 1, 2 * n_o + i + 1, 2 * n_o + i), (3 * n_o + i, 3 * n_o + i + 1, i + 1, i)]
    k0 = len(verts)
    verts += [door_at(-hw, 0.03, PROUD), door_at(hw, 0.03, PROUD), door_at(hw, 0.03, DEEP), door_at(-hw, 0.03, DEEP)]
    faces.append((k0, k0 + 1, k0 + 2, k0 + 3))  # the threshold
    surround = wc.solid("surround", verts, faces, STONE, cuts=1)
    # the leaf: built flat from its hinge, x across, z up; it turns about the hinge
    LEAF_D = -0.32
    cols = np.linspace(0, DOOR_W, 27)
    lv = [(x, 0.0, (door_top(x - hw) - 0.03) * j / 14 + 0.03) for x in cols for j in range(15)]
    lf = [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(26) for j in range(14)]
    leaf = wc.solid("leaf", lv, lf, WOOD)
    leaf.location = door_at(-hw, 0, LEAF_D)
    SHUT = DOOR_A + math.pi / 2

    def swing(deg):
        leaf.rotation_euler = (0, 0, SHUT + math.radians(deg))

    # the foot of the stair, seen through the doorway
    ins = []
    gap = math.radians(24)
    arc = np.linspace(DOOR_A + gap, DOOR_A + 2 * math.pi - gap, 60)
    wv = [(R_ROOM * math.cos(a), R_ROOM * math.sin(a), z) for a in arc for z in (0.0, 1.7, 3.4)]
    ins.append(wc.solid("room_wall", wv, [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(59) for j in range(2)], STONE))
    ins.append(wc.lathe("room_floor", [(0.0, 0.03), (R_ROOM + 0.05, 0.03)], n=48, mat=STONE))
    ins.append(wc.lathe("room_ceiling", [(0.0, 3.4), (R_ROOM + 0.05, 3.4)], n=48, mat=STONE))
    ins.append(wc.lathe("column", [(0.45, 0.0), (0.45, 3.4)], n=24, mat=STONE))
    for i in range(9):  # the first steps wind up to the right of the doorway and away behind the column
        a0, a1, top = DOOR_A - math.radians(40 + 20 * i), DOOR_A - math.radians(60 + 20 * i), 0.172 * (i + 1)
        sv = [(r * math.cos(a), r * math.sin(a), z) for z in (0.0, top) for a in (a0, a1) for r in (0.45, R_ROOM)]
        ins.append(wc.solid(f"step_{i}", sv, [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], STONE, cuts=1))
    D0 = door_at(0, 0, 0)
    KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = D0 + DOOR_U * 4.3 + DOOR_T * 2.0 + Vector((0, 0, 1.0)), D0 + Vector((0, 0, 1.75)), 16, 20
    END_POS = KEY_POS.lerp(D0 + Vector((0, 0, 1.4)), 0.14)
    cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, look(KEY_POS, KEY_AIM), KEY_LENS
    PM21, K21, ASP = wc.cam_matrices(cam, [1])[0], KEY_LENS / cam.data.sensor_width, 16 / 9
    OPEN = 84
    if PLATE:
        swing(OPEN if KV.get("door", "0") == "1" else 0)
        gx, gy = np.meshgrid(np.linspace(-70, 70, 201), np.linspace(-80, 60, 201))
        gz = land(gx, gy)
        wc.solid("land_plain", np.stack([gx, gy, gz], -1).reshape(-1, 3).tolist(), [(j * 201 + i, j * 201 + i + 1, (j + 1) * 201 + i + 1, (j + 1) * 201 + i) for j in range(200) for i in range(200)], GRASS)
        bpy.ops.object.light_add(type="SUN", rotation=(math.radians(72), 0, math.radians(-100)))  # the cover's low sun from the west
        bpy.context.object.data.energy, bpy.context.object.data.color = 4.0, (1.0, 0.72, 0.42)
        bpy.ops.object.light_add(type="POINT", location=(DOOR_U * 1.3 + Vector((0, 0, 2.6))))  # lamplight at the stair's foot
        bpy.context.object.data.energy, bpy.context.object.data.color, bpy.context.object.data.shadow_soft_size = 90, (1.0, 0.6, 0.25), 0.3
        S.world = bpy.data.worlds.new("sky")
        S.world.use_nodes = True
        S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.22, 0.2, 0.6, 1)
        wc.render_setup(KV, 1536, 864)
        wc.render("still", KV, ROOT / "renders/m4/exterior", KV.get("tag", "plate21_open" if KV.get("door", "0") == "1" else "plate21_shut"))
        sys.exit(0)
    # the painted shot: everything from the open-door repaint, the leaf from the shut-door repaint
    cam.data.lens = SHOT_LENS
    for f in (1, N21):
        t = (f - 1) / (N21 - 1)
        cam.location = KEY_POS.lerp(END_POS, t)
        cam.keyframe_insert("location", frame=f)
    cams = [PM21] + wc.cam_matrices(cam, (1, N21))
    wc.STROKES = KV.get("strokes", "1") == "1"
    paint = wc.load(ROOT / PAINT)
    swing(0)
    bpy.context.view_layer.update()
    # the leaf's own colours all over it, also where the surround hid its edge from the key camera (decisions 27)
    leaf_front, _ = wc.layers(ROOT / KV.get("leaf", PAINT), None, [leaf], PM21, K21, ROOT / "assets/gen/cutouts/ext_shot21_leaf_plate.png")
    wc.project_paint(leaf, leaf_front, PM21, K21, cams, *stroke_at(6.0, 4.0, 16.0, K21, 1536), 73)
    # the leaf's strokes swing with it: their surface, the strokes and their flow lines are tied to the leaf while it
    # is shut (left free, they stayed in the doorway and the door never seemed to open)
    bpy.context.view_layer.update()
    for nm in (f"{leaf.name}_seen", f"{leaf.name}_seen - Brushstrokes", f"{leaf.name}_seen - Brushstrokes-FLOW"):
        o = bpy.data.objects.get(nm)
        if o and o.parent is None:
            o.parent, o.matrix_parent_inverse = leaf, leaf.matrix_world.inverted()
        print("leaf layer", nm, bool(o), o.parent.name if o and o.parent else None, flush=True)
    for f, deg in ((1, 0), (3, 0), (8, 93), (11, 76), (14, OPEN)):  # shut for two frames, thrown open, a bounce off the wall
        swing(deg)
        leaf.keyframe_insert("rotation_euler", frame=f)
    tower = wc.joined("tower", tower_parts + [surround], cuts=0)
    inside = wc.joined("inside", ins, cuts=1)
    lands = wc.relief("land", land, PM21, K21, ASP, n=int(KV.get("grid", 300)))
    front, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower, inside], PM21, K21, ROOT / "assets/gen/cutouts/ext_shot21_land_plate.png", seamless=True, hiders=[lands[k_] for k_ in ("0", "1") if k_ in lands])
    wc.project_paint(tower, front, PM21, K21, cams, *stroke_at(8.0, 4.5, 20.0, K21, 1536), 70, facing=True)
    wc.project_paint(inside, front, PM21, K21, cams, *stroke_at(9.0, 4.5, 20.0, K21, 1536), 71)
    for n_, (key, dist) in enumerate({"0": 5.0, "1": 26.0, "2": 61.0, "3": 250.0, "skirt": 0}.items()):
        if key in lands:
            wc.project_paint(lands[key], plate, PM21, K21, cams, *(stroke_at(dist, 5.2, 23.5, K21, 1536) if dist else (0, 0, 0)), 74 + n_)
    if KV.get("march", "1") == "1":
        # The Founder and the Engineers march in: flat cards in file (brief: theatre flats, no rigs), along the wall's
        # foot from the left, round into the doorway and down the passage. One step to each pulse of the music
        # (timing/map.json). Each figure is eight cards, the poses of one walk (human interventions 32, 33; decisions
        # 32, 33): a footfall on every pulse; the card goes forward with each change of pose, by as much as the hip
        # does in the drawing, so that the standing foot stays where it is on the ground (poses=1: one card, as
        # first sent, sliding).
        import json
        tm = json.loads((ROOT / "timing/map.json").read_text())
        f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == "21")["start_frame"]
        beats = [p_ * tm["fps"] - f0 + 1 for p_ in tm["grid"]["pulses_edit_s"]]  # in this shot's frames
        STRIDE, GAP, LEAD = float(KV.get("stride", 0.48)), float(KV.get("gap", 1.2)), float(KV.get("lead", 2.6))  # the walk's own stride (scripts/walk_collage.py)
        out = float(KV.get("out", 1.5))  # how far out from the wall the file walks
        bez = lambda t_: (D0 + DOOR_U * out - DOOR_T * 1.1) * (1 - t_) ** 2 + (D0 + DOOR_U * out) * 2 * t_ * (1 - t_) + (D0 + DOOR_U * 0.3) * t_ ** 2
        path = [D0 + DOOR_U * out - DOOR_T * 14.0] + [bez(t_) for t_ in np.linspace(0, 1, 24)] + [D0 - DOOR_U * 4.0]
        seg = np.cumsum([0.0] + [(path[i + 1] - path[i]).length for i in range(len(path) - 1)])
        s_door = float(seg[-2])  # the distance along the path at which a card is in the doorway

        def at(dist):
            dist = min(max(dist, 0.0), float(seg[-1]) - 1e-3)
            i = int(np.searchsorted(seg, dist, side="right")) - 1
            q = path[i].lerp(path[i + 1], (dist - seg[i]) / (seg[i + 1] - seg[i]))
            r_ = math.hypot(q.x, q.y)
            q.z = 0.03 if r_ < R_FOOT + 0.15 else max(float(land(np.array(q.x), np.array(q.y))), 0.0)
            return q

        def walked(f):  # footfalls by frame f: one on each pulse
            n_ = int(np.searchsorted(beats, f, side="right")) - 1
            return n_ + (f - beats[n_]) / (beats[n_ + 1] - beats[n_])

        ENTER = float(KV.get("enter", 40))  # the frame at which the Founder is in the doorway
        cards = [("founder", "fig_founder", 1.92)] + [(f"engineer_{i}", "fig_engineer", 1.8) for i in range(int(KV.get("engineers", 4)))]
        for n_, (nm, pic, tall) in enumerate(cards):
            walk = None
            if KV.get("poses", "8") != "1":
                walk = wc.walker(nm, pic, tall, D0 + DOOR_U * out, KEY_POS)  # all parallel, as flats stand
                ob = walk.root
            else:
                ob = wc.figure(nm, ROOT / f"assets/gen/cutouts/{pic}.png", tall, D0 + DOOR_U * out, KEY_POS)
            for f in range(1, N21 + 1):
                steps = wc.step(walk, f, walked(f)) if walk else walked(f)
                q = at(s_door - STRIDE * (round(walked(ENTER) * 4) / 4 - steps) - n_ * GAP - (LEAD - GAP if n_ else 0.0))
                ob.location = (q.x, q.y, q.z)
                ob.keyframe_insert("location", frame=f)
    wc.paint_light()
    wc.render_setup(KV)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/exterior_shot21.blend"))
    wc.render(MODE, KV, ROOT / "renders/m4/exterior", KV.get("tag", "s21"))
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
if PLATE:  # plain and lit, from the cover's camera or (key=F) from the move's camera at frame F: what a repaint is laid over to check its lines
    KEYP = int(KV.get("key", 0))
    cam.data.lens = FIT["lens"]
    S.frame_set(KEYP or 1)  # frame 1 of the move is the cover's camera
    bpy.context.view_layer.update()
    land_obs = wc.relief("land", land, cam.matrix_world.copy(), K, 1.0, n=int(KV.get("grid", 240)), mat=GRASS)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-60)))
    bpy.context.object.data.energy = 3.0
    S.world = bpy.data.worlds.new("sky")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.55, 0.8, 1)
    wc.render_setup(KV, 1440, 1440)
    wc.render("still", {**KV, "frames": str(KEYP or 1)}, ROOT / "renders/m4/exterior", KV.get("tag", f"plate{KEYP}" if KEYP else "plate"))
    sys.exit(0)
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
front, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower] + ([fg] if fg else []), PMK, K,
                         ROOT / f"assets/gen/cutouts/ext_key{KEYF}_land_plate.png", seamless=True, hiders=[lands[k_] for k_ in ("0", "1") if k_ in lands])


def stroke(dist, wpx, lpx):
    """Density, length and width of strokes that are wpx by lpx pixels of the 1440 px key frame at this distance."""
    px = dist / (K * 1440)
    return 4.8 / (lpx * px) * Q, lpx * px, wpx * px


HIDE = KV.get("hide", "").split(",")
if fg:
    wc.project_paint(fg, front, PMK, K, cams, 120 * Q, 0.04, 0.009, 80, facing=True)
wc.project_paint(tower, front, PMK, K, cams, *stroke((PMK.translation - Vector((0, 0, 14))).length, *((2.2, 10.5) if KEYF else (1.6, 7.5))), 81, facing=True)  # finer on the cover, where the courses of stone are a few pixels apart
if far_parts and KV.get("far", "1") == "1":
    far = wc.joined("roof_far", far_parts, cuts=2)
    wc.project_paint(far, front, PMK, K, cams, 0)
    inv, asp, uv = PMK.inverted(), front.size[0] / front.size[1], far.data.uv_layers["proj"].data
    for loop in far.data.loops:  # each point takes the paint of the point half way round the roof from it
        w = far.matrix_world @ far.data.vertices[loop.vertex_index].co
        c = inv @ Vector((2 * RF["cx"] - w.x, -w.y, w.z))
        z = min(c.z, -0.05)
        uv[loop.index].uv = (0.5 + c.x / -z * K, 0.5 + c.y / -z * K * asp)
else:
    for o in far_parts:
        bpy.data.objects.remove(o)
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
