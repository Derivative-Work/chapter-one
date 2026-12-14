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
  ... -- <still|anim> shot=6 paint=<..> extra=<stars|books|gold|banners|build>         other shots on shot 6's key frame: the constellations (42), the rain of
                                                                                       books (72), the gold light (69), banners let down the shaft with the
                                                                                       Founder in the belfry (33), scaffolding and cranes growing (53)
  ... -- <still|anim> paint=<cover> clean=<..> sub=A,B,count [queue=<n>] [hide=fg]      a shot of its own from frames A to B of the move (50: the queue)
  ... grow_fg=<px>: the land takes the clean plate this far past the lectern's and the crystal's built outlines (16;
      without it 5, as round the tower): the lectern's painted corner lay on the trees behind it as an orange stain,
      seen once the camera had passed (frames 60 to 130) and wherever hide=fg
  ... mirror=<part of the picture's width>: how far from a ridge the curtain behind it takes its paint (0.04; 0.006
      on the cover's key frame, where the curtain behind the near bank showed as a dashed line of sunlit water
      across the dark water); under=<r,g,b>: a dark plane far under the land, seen through any gap in the relief
  ... -- <still|anim> key=370 paint=<..> clean=<..> sub=A,B,count lens=<mm> bell=<cut-out>   shot 73: the bell swings in the belfry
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
wc.CARD_COVER = KV.get("cover", "0") == "1"  # cover=1: every card keeps its picture's own soft edge (wc.cutout_card; human interventions 64: an outline cut cell by cell shows in steps at full size)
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
    # rim=: the roof's outline against the sky is painted too, not the mesh's ruled edge (human interventions 52)
    wc.project_paint(tower, front, PM6, K6, cams, *stroke_at(27.0, 3.0, 14.0, K6, 1536), 60, facing=True, rim=float(KV.get("rim", 0.12)), rim_where=lambda q: q.z > Z_EAVE - 1.0)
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
    # ---- other shots from this key frame: extra=stars (42), books (72), gold (69) ----
    EXTRA = KV.get("extra", "")
    cam_at = lambda f: KEY_POS.lerp(END_POS, (f - 1) / (N6 - 1))
    KS = SHOT_LENS / cam.data.sensor_width
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"  # what is keyed below moves evenly

    def lit_card(name, img, order=None):
        """A picture that is its own light, see-through where it is clear; with `order` (a grey picture of when
        each part is laid), only what is laid by the keyed threshold shows, the newest part with a soft edge."""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        t, em, tr, mix = (nt.nodes.new(k_) for k_ in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
        t.image = img
        nt.links.new(t.outputs["Color"], em.inputs["Color"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        thr = None
        if order:
            o, sub, mul, both = (nt.nodes.new(k_) for k_ in ("ShaderNodeTexImage", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
            o.image = order
            o.image.colorspace_settings.name = "Non-Color"
            sub.operation, mul.operation, both.operation, mul.use_clamp = "SUBTRACT", "MULTIPLY", "MULTIPLY", True
            mul.inputs[1].default_value = 40.0
            nt.links.new(o.outputs["Color"], sub.inputs[1])
            nt.links.new(sub.outputs[0], mul.inputs[0])
            nt.links.new(mul.outputs[0], both.inputs[0])
            nt.links.new(t.outputs["Alpha"], both.inputs[1])
            nt.links.new(both.outputs[0], mix.inputs[0])
            thr = sub.inputs[0]
        else:
            nt.links.new(t.outputs["Alpha"], mix.inputs[0])
        return m, em, thr

    if EXTRA == "stars":
        # Shot 42: the keynote constellations draw themselves over the tower (scripts/constellations.py): one sheet
        # across the shot's frame, behind the tower and before the sky (which begins 300 m out), each line laid in its turn.
        m_, em, thr = lit_card("constellations", wc.load(ROOT / "assets/gen/code/constellations.png"), wc.load(ROOT / "assets/gen/code/constellations_order.png"))
        em.inputs["Strength"].default_value = 1.25
        dist = float(KV.get("star_dist", 100.0))
        sheet = wc.grid_plane("constellations", dist / KS * 1.02, dist / KS * 1.02 * 9 / 16, 2, 2, m_)
        sheet.rotation_euler = PM6.to_euler()
        sheet.location = cam_at(N6 / 2) + fwd * dist - up * (dist / KS * 1.02 * 9 / 32)
        sheet.visible_shadow = False
        for f, v in ((1, -0.02), (int(KV.get("drawn", N6 - 6)), 1.03)):
            thr.default_value = v
            thr.keyframe_insert("default_value", frame=f)
    if EXTRA == "books":
        # Shot 72: copies of the book rain on the valley, each a pamphlet ("just chapter one"; human interventions 35:
        # as boxes they read as full-length books): a paper cover folded once round two leaves, fallen open, the book's
        # own cover on its front (scripts/covers.py), bare paper inside. They flutter down, before the tower and behind
        # it, none through it.
        # look=paperback|stapled|spiral (human interventions 37: "it's the hardcover look that's making these look like
        # full-length books"): each copy is a few sheets of paper (wc.booklet, scripts/covers.py): a very thin
        # paperback (a cream paper cover stapled in the fold round three leaves), stapled sheets (four sheets of
        # office paper held by one staple in the corner, fanning as they fall) or a spiral-bound handout (a card
        # cover and leaves on a wire coil). No boards, no dark leather.
        LOOK = KV.get("look", "paperback")
        code = lambda n_: wc.load(ROOT / f"assets/gen/code/{n_}.png")
        if LOOK == "stapled":
            first, rest_m = wc.two_faced("handout_first", code("handout_album"), code("handout_leaf")), wc.two_faced("handout_leaf", code("handout_leaf"), code("handout_leaf"))
        elif LOOK == "spiral":
            first, rest_m = wc.two_faced("spiral_cover", code("spiral_album"), code("spiral_album")), wc.two_faced("spiral_leaf", code("pamphlet_leaf"), code("pamphlet_leaf_back"))
            back_m, wire = wc.two_faced("spiral_back", code("pamphlet_leaf_back"), code("spiral_album")), wc.flat_mat("coil", (0.03, 0.03, 0.04))
            b_ = wire.node_tree.nodes.get("Principled BSDF")
            b_.inputs["Emission Color"].default_value, b_.inputs["Emission Strength"].default_value = (0.05, 0.05, 0.07, 1), 1.0
        else:
            first, rest_m = wc.two_faced("pamphlet_cover", code("pamphlet_album"), code("pamphlet_album_in")), wc.two_faced("pamphlet_leaf", code("pamphlet_leaf"), code("pamphlet_leaf_back"))
            back_m = wc.two_faced("pamphlet_back", code("pamphlet_album_in"), code("pamphlet_album_in"))
        BW, BH = 0.6, 0.84
        n_books, fall = int(KV.get("books", 90)), float(KV.get("fall", 4.2))
        for i in range(n_books):
            for _try in range(40):
                d = rng.uniform(7.0, 46.0)
                u, v = rng.uniform(-0.62, 0.62), rng.uniform(-0.45, 0.45)
                p0 = KEY_POS + fwd * d + right * u * d / KS + up * v * d / KS * 9 / 16
                if math.hypot(p0.x - RF["cx"], p0.y) > 10.5 and math.hypot(p0.x - 0.6, p0.y) > 10.5:
                    break
            size = rng.uniform(0.75, 1.15)
            w, h = BW * size, BH * size
            gape = math.radians(rng.uniform(25, 150))  # how far it has fallen open
            curl = lambda: rng.uniform(-0.12, 0.2)  # limp paper: each leaf curls its own way
            if LOOK == "stapled":
                fan = math.radians(rng.uniform(8, 34))
                leaves = [(first if k_ == 0 else rest_m, fan * k_ / 3, curl()) for k_ in range(4)]
                ob, _l = wc.booklet(f"rain_book_{i}", leaves, w, h, corner=True, droop=rng.uniform(-0.1, 0.25))
            elif LOOK == "spiral":
                leaves = [(first, gape, curl())] + [(rest_m, gape * (0.6 - 0.2 * k_), curl()) for k_ in range(3)] + [(back_m, 0.0, curl() * 0.5)]
                ob, _l = wc.booklet(f"rain_book_{i}", leaves, w, h, rings=22, ring_mat=wire)
            else:
                leaves = [(first, gape, curl())] + [(rest_m, gape * (0.7 - 0.22 * k_), curl()) for k_ in range(3)] + [(back_m, 0.0, curl() * 0.5)]
                ob, _l = wc.booklet(f"rain_book_{i}", leaves, w, h)
            if LOOK != "stapled" and KV.get("flap", "1") == "1":
                # The leaves flap as it falls (human interventions 43: "make the pages flap a bit, they're all way
                # too static"): each copy opens and closes in its own time, the cover widest, each leaf a little
                # behind the one before it, the back cover the other way.
                rf = random.Random(wc.SEED + 7200 + i)  # its own draw: the rain falls where it fell before
                beat, ph0, deep = rf.uniform(1.3, 2.8), rf.uniform(0, 6.28), rf.uniform(0.3, 0.55)
                for li, lf in enumerate(o_ for o_ in _l if "_leaf" in o_.name):
                    base = -lf.rotation_euler.y
                    for f in range(1, N6 + 1, 2):
                        sw = math.sin(2 * math.pi * beat * (f - 1) / 24 + ph0 - 0.55 * li)
                        ang = base * (1 + deep * sw) if base > 0.01 else -math.radians(14) * (0.5 + 0.5 * sw) * deep * 2
                        lf.rotation_euler = (0, -ang, 0)
                        lf.keyframe_insert("rotation_euler", frame=f)
            drift = Vector((rng.uniform(-1.1, 1.1), rng.uniform(-0.5, 0.5), 0))
            speed = fall * rng.uniform(0.8, 1.2)
            phase = rng.uniform(0, 1)  # where in its fall it is as the shot opens: the rain is already falling
            span = 34.0 * d / 22 + 8
            r0 = [rng.uniform(0, 6.28) for _ in range(3)]
            rv = [rng.uniform(-2.0, 2.0) for _ in range(3)]
            for f in (1, N6):
                tt = (f - 1) / 24
                z = (phase * span - speed * tt) % span - span * 0.35
                ob.location = p0 + Vector((0, 0, z)) + drift * tt
                ob.rotation_euler = [r0[k_] + rv[k_] * tt for k_ in range(3)]
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
    if EXTRA == "gold":
        # Shot 69: the world's light turns gold on the downbeat: a sheet of gold glass before the lens, clear at the
        # cut and gold a third of a second on, and a gold light swelling in the belfry.
        m_ = bpy.data.materials.new("gold_light")
        m_.use_nodes = True
        nt = m_.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        tr, em, add = (nt.nodes.new(k_) for k_ in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAddShader"))
        em.inputs["Color"].default_value = (1.0, 0.62, 0.12, 1)
        nt.links.new(tr.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        T0, T1 = (int(v) for v in KV.get("turn", "2,11").split(","))
        for f, c, e in ((T0, (1, 1, 1, 1), 0.0), (T1, (1.0, 0.84, 0.5, 1), 0.0)):
            tr.inputs["Color"].default_value, em.inputs["Strength"].default_value = c, e
            tr.inputs["Color"].keyframe_insert("default_value", frame=f)
            em.inputs["Strength"].keyframe_insert("default_value", frame=f)
        # close to the lens: a metre out, the treetops under the camera came through it
        pane = wc.mesh_object("gold_pane", [(-0.1, -0.1, -0.1), (0.1, -0.1, -0.1), (0.1, 0.1, -0.1), (-0.1, 0.1, -0.1)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], m_)
        pane.parent, pane.visible_shadow = cam, False
        # the light is a second sheet at the lens, centred where the belfry is seen: standing in the tower it lit
        # only what lay behind it, and before the tower the near treetops came through it
        bpy.context.view_layer.update()
        loc = cam.matrix_world.inverted() @ Vector((RF["cx"], 0.0, 16.0))
        g = wc.glow("belfry", (0, 0, 0), 30.0 * 0.1 / -loc.z, colour=(1.0, 0.6, 0.12), strength=0.0)
        g.parent, g.rotation_euler, g.location = cam, (0, 0, 0), loc * (0.1 / -loc.z) + Vector((0, 0, 0.002))
        mu = next(n_ for n_ in g.active_material.node_tree.nodes if n_.bl_idname == "ShaderNodeMath" and n_.operation == "MULTIPLY")
        for f, v in ((T0, 0.0), (T1 + 6, 0.75), (N6, 0.62)):
            mu.inputs[1].default_value = v
            mu.inputs[1].keyframe_insert("default_value", frame=f)

    def wrap(name, m_, az, width, z_top, height, r, nx=10):
        """A sheet bent round the tower: `width` across at radius r, its middle at azimuth az, hanging from z_top."""
        verts = [(r * math.cos(az + (ix / nx - 0.5) * width / r), r * math.sin(az + (ix / nx - 0.5) * width / r), z_top - height * (1 - iy)) for iy in (0, 1) for ix in range(nx + 1)]
        faces = [(ix, ix + 1, ix + nx + 2, ix + nx + 1) for ix in range(nx)]
        uvs = [uv for ix in range(nx) for uv in ((ix / nx, 0), ((ix + 1) / nx, 0), ((ix + 1) / nx, 1), (ix / nx, 1))]
        ob = wc.mesh_object(name, verts, faces, uvs, m_)
        ob.visible_shadow = False
        return ob

    def ramp(name, up):
        """A grey picture for lit_card's order: laid from the foot up, or from the head down."""
        im = bpy.data.images.new(name, 8, 256)
        px = np.ones((256, 8, 4), np.float32)
        px[..., :3] = (np.linspace(0, 1, 256) if up else np.linspace(1, 0, 256))[:, None, None]  # row 0 is the picture's foot
        im.pixels.foreach_set(px.ravel())
        im.filepath_raw, im.file_format = str(ROOT / f"assets/gen/code/{name}.png"), "PNG"
        im.save()  # a picture that exists only in memory reaches the renderer black
        return wc.load(ROOT / f"assets/gen/code/{name}.png")

    AZ_CAM = math.atan2(KEY_POS.y, KEY_POS.x)
    CUTS = ROOT / "assets/gen/cutouts"
    if EXTRA == "banners":
        # Shot 33: banners unfurl down the tower, and the Founder looks out over the valley from the belfry. Three
        # cloths bent round the shaft under the cornice, each let down from its rod in its turn (bare paint: they
        # move); the Founder a card in the arch that faces the camera.
        img = wc.load(CUTS / f"{KV.get('banner', 'prop_banner')}.png")
        BW = float(KV.get("banner_w", 2.7))
        BL = BW * img.size[1] / img.size[0]
        down = ramp("banner_order", False)
        for j, (da, f0) in enumerate(zip((0.0, -48.0, 48.0), (int(v) for v in KV.get("unfurl", "5,17,29").split(",")))):
            m_, em, thr = lit_card(f"banner_{j}", img, down)
            wrap(f"banner_{j}", m_, AZ_CAM + math.radians(da), BW, 14.2, BL, 4.14)
            for f, v in ((1, -0.02), (f0, 0.06), (f0 + int(KV.get("unfurl_frames", 26)), 1.03)):  # the rod is there from the first frame
                thr.default_value = v
                thr.keyframe_insert("default_value", frame=f)
        az_f = math.radians(247.5)  # the arch nearest the camera's line
        wc.figure("founder", CUTS / f"{KV.get('fig', 'fig_founder')}.png", float(KV.get("fig_h", 1.45)), (3.3 * math.cos(az_f), 3.3 * math.sin(az_f), 15.05), tuple(KEY_POS), n=60)
    if EXTRA == "build":
        # Shot 53: scaffolding and cranes grow round the tower in a time-lapse. One painted bay, bent round the
        # shaft, twelve to a ring and ring on ring from the lawn to the cornice, each bay there from its own frame
        # on, the ring begun on the camera's side; two cranes as cards that are laid from the foot up.
        img = wc.load(CUTS / f"{KV.get('bay', 'prop_scaffold')}.png")
        m_, em, _ = lit_card("scaffold", img)
        RING, LEVELS, R_S = 12, int(KV.get("levels", 6)), float(KV.get("build_r", 4.8))
        PX, PZ, RAIL = (float(v) for v in KV.get("bay_fit", "0.717,0.61,0.82").split(","))  # in the picture: post to post across, rail to deck up, the lower rail's place from the top
        BAY = 2 * math.pi * R_S / RING / PX  # the card is wider than a bay: its posts are its neighbours' posts
        BAY_H = BAY * img.size[1] / img.size[0]
        Z0 = float(KV.get("build_z0", 0.0))
        F0B, F1B = (int(v) for v in KV.get("build", f"6,{N6 - 24}").split(","))
        k_ = 0
        for lv in range(LEVELS):
            for j in sorted(range(RING), key=lambda j_: min(j_, RING - j_)):
                bay = wrap(f"bay_{lv}_{j}", m_, AZ_CAM + j * 2 * math.pi / RING, BAY, Z0 + (lv * PZ + RAIL) * BAY_H, BAY_H, R_S + 0.02 * (j % 2) + 0.04 * (lv % 2), nx=6)
                at = round(F0B + (F1B - F0B) * k_ / (RING * LEVELS - 1))
                for f, hid in ((1, at > 1), (at, False)):
                    bay.hide_render = hid
                    bay.keyframe_insert("hide_render", frame=f)
                k_ += 1
        cimg = wc.load(CUTS / f"{KV.get('crane', 'prop_crane')}.png")
        # crane_order=<grey picture>: the order the crane is built in (scripts/grow_order.py: along the crane from its
        # foot, the load last); without it a plain ramp from the foot up, which shows the load before its jib
        up_ = wc.load(ROOT / KV["crane_order"]) if "crane_order" in KV else ramp("crane_order", True)
        f_ = Vector((-KEY_POS.x, -KEY_POS.y, 0)).normalized()
        r_ = Vector((f_.y, -f_.x, 0))
        for j, (across, along, tall, c0, c1, flip) in enumerate(((11.0, 3.0, 10.5, 4, N6 - 50, True), (-11.0, 6.0, 9.0, 30, N6 - 20, False))):  # their jibs toward the tower
            m_c, em_c, thr = lit_card(f"crane_{j}", cimg, up_)
            at_ = r_ * across + f_ * along
            card = wc.grid_plane(f"crane_{j}", tall * cimg.size[0] / cimg.size[1], tall, 2, 2, m_c)
            card.location = (at_.x, at_.y, float(ground(at_.x, at_.y)) - 0.3)
            d = Vector((KEY_POS.x - at_.x, KEY_POS.y - at_.y, 0)).normalized()
            card.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y))
            card.scale.x = -1 if flip else 1
            card.visible_shadow = False
            for f, v in ((1, -0.02), (c0, -0.02), (c1, 1.03)):
                thr.default_value = v
                thr.keyframe_insert("default_value", frame=f)
    wc.paint_light()
    wc.render_setup(KV)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / f"renders/m4/exterior_shot6{EXTRA}.blend"))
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
# sub=A,B,count: a shot of its own from a stretch of this move, frames A to B of it taken in `count` frames (shot 50)
SUB = [float(v) for v in KV["sub"].split(",")] if KV.get("sub") else None
N_FULL = int(KV.get("n", 588))


def key_move(n, sub=None):
    for f in sorted(set(range(1, n + 1, 4)) | {n}):
        t = (f - 1) / (n - 1)
        if sub:
            t = (sub[0] + (sub[1] - sub[0]) * t - 1) / (N_FULL - 1)
        e = t * t * (3 - 2 * t)
        cam.location = CAM.lerp(END, e)
        cam.rotation_euler = (math.radians(90 + FIT["pitch_deg"] + (PITCH_END - FIT["pitch_deg"]) * float(smooth((t - 0.35) / 0.65))), 0, 0)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


PMK_SUB = None
if SUB:
    if int(KV.get("key", 0)):  # a stretch of the move under a later key frame (shot 73): the key camera is the whole move's
        key_move(N_FULL)
        PMK_SUB = wc.cam_matrices(cam, [int(KV["key"])])[0]
        cam.animation_data_clear()
    S.frame_end = N = int(SUB[2])
key_move(N, SUB)
if KV.get("lens_to"):
    # lens_to=<mm>,<from frame>,<to frame>: the lens opens out, eased (shot 73 ends as the pull-back of shot 74
    # begins, at the move's last frame and its own lens: human interventions 37, "73-74: smooth this transition")
    l1, fa, fb = (float(v) for v in KV["lens_to"].split(","))
    l0 = cam.data.lens
    for f in range(1, N + 1):
        u = min(max((f - fa) / max(fb - fa, 1), 0.0), 1.0)
        cam.data.lens = l0 + (l1 - l0) * u * u * (3 - 2 * u)
        cam.data.keyframe_insert("lens", frame=f)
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
PMK = PMK_SUB if PMK_SUB is not None else wc.cam_matrices(cam, [KEYF])[0] if KEYF else PM
cams = [PMK] + wc.cam_matrices(cam, sorted({F0, (F0 + F1) // 2, F1}))
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
tower = wc.joined("tower", tower_parts, cuts=2)
fg = wc.joined("fg", fg_parts + [orb], cuts=1)
if KEYF:  # the lectern and the orb are behind every later key camera
    bpy.data.objects.remove(fg)
    fg = None
lands = wc.relief("land", land, PMK, K, 1.0, n=int(KV.get("grid", 360)), mirror=float(KV.get("mirror", 0.04)))
if KV.get("under"):
    # a gap in the relief shows dark land, not the white world. Seen by the camera only: a plane that also stood
    # between the strokes and the white world's light from below left them lit from above, and their relief showed
    under = wc.grid_plane("under", 4000, 4000, 2, 2, wc.flat_mat("under", tuple(float(v) for v in KV["under"].split(",")), emit=1.0))
    under.location = (0, -2000, VALLEY - 40)
    under.visible_shadow = under.visible_diffuse = under.visible_glossy = under.visible_transmission = under.visible_volume_scatter = False
# the arcade is openwork: nothing painted in its band is taken off the tower (wc.layers sure=; sure=0 for the old split)
band = wc.lathe("arcade_band", [(3.95, 14.9), (3.95, 17.4)], n=48) if KV.get("sure", "1") == "1" else None
front, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [tower] + ([fg] if fg else []), PMK, K,
                         ROOT / f"assets/gen/cutouts/ext_key{KEYF}_land_plate.png", seamless=True, hiders=[lands[k_] for k_ in ("0", "1") if k_ in lands],
                         wide=[fg] if fg and "grow_fg" in KV else (), wide_grow=int(KV.get("grow_fg", 16)), sure=[band] if band else ())
if band:
    bpy.data.objects.remove(band)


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
if KV.get("bell"):
    # Shot 73: the tower's bells swing with the tubular bells. Cut-outs on cards, hung in the gallery between the
    # arcade's posts and the belfry's core, in the two openings where the key picture has its bells, and swung about
    # their headstocks, one way in two pulses of the music and against each other; bare paint, as moving things
    # are. The painted bells are taken out of the key picture first (scripts/unbell.py), so none hangs beside them.
    import json
    tm = json.loads((ROOT / "timing/map.json").read_text())
    f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == KV.get("bell_shot", "73"))["start_frame"]
    pulses = [p * 24 - f0 + 1 for p in tm["grid"]["pulses_edit_s"]]
    BR, BH, BTOP = float(KV.get("bell_r", 3.05)), float(KV.get("bell_h", 1.4)), float(KV.get("bell_top", 16.66))
    SW = math.radians(float(KV.get("bell_swing", 24)))
    wall_png = ROOT / "assets/gen/cutouts/repaint_ext_c_archwall.png"
    if SW and KEYF == 370 and wall_png.exists() and KV.get("arch_wall", "1") == "1":
        # The arcade in front of the bells, built (human interventions 37: "the bells are clipping through the
        # tower"): the picture's pillars and arch heads are wider than the built posts and lay on the core, behind
        # the cards, so a swinging bell crossed them. A wall on the posts' inner line, round the two arches the
        # bells hang in, cut open where the picture has those two openings (scripts/unbell.py's mask), and painted
        # and stroked as the tower is: the bells swing behind it and are seen through the openings alone.
        wm = wc.pixels(wc.load(wall_png))[..., 0]
        inv_k, asp_k = PMK.inverted(), wm.shape[1] / wm.shape[0]
        RW, NA, NZ = 3.45, 300, 110
        az0, az1, z0_, z1_ = math.radians(-150), math.radians(-52), 14.95, 16.95
        wv, wf, idx = [], [], {}
        for iz in range(NZ):
            for ia in range(NA):
                am, zm = az0 + (az1 - az0) * (ia + 0.5) / NA, z0_ + (z1_ - z0_) * (iz + 0.5) / NZ
                c = inv_k @ Vector((RW * math.cos(am), RW * math.sin(am), zm))
                u_, v_ = 0.5 + c.x / -c.z * K, 0.5 + c.y / -c.z * K * asp_k
                if not (0 < u_ < 1 and 0 < v_ < 1) or wm[int((1 - v_) * wm.shape[0]), int(u_ * wm.shape[1])] < 0.5:
                    continue
                quad = []
                for da, dz in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    key_ = (ia + da, iz + dz)
                    if key_ not in idx:
                        aa, zz = az0 + (az1 - az0) * key_[0] / NA, z0_ + (z1_ - z0_) * key_[1] / NZ
                        idx[key_] = len(wv)
                        wv.append((RW * math.cos(aa), RW * math.sin(aa), zz))
                    quad.append(idx[key_])
                wf.append(tuple(quad))
        print("arch wall: faces", len(wf), flush=True)
        if wf:
            arch_wall = wc.mesh_object("arch_wall", wv, wf, [(0, 0)] * (4 * len(wf)), STONE)
            wc.project_paint(arch_wall, front, PMK, K, cams, *stroke((PMK.translation - Vector((0, 0, 14))).length, 2.2, 10.5), 87)
    eye = Vector((cam.matrix_world.translation.x, cam.matrix_world.translation.y, BTOP - BH))
    for j, az in enumerate(math.radians(float(v)) for v in KV.get("bell_az", "-90,-112.5").split(",")):
        at = Vector((BR * math.cos(az), BR * math.sin(az), BTOP - BH))
        # The bar the bell hangs from stays still (human interventions 48: "the bells' mounting bars should not be
        # moving with the bells"): the cut-out is two cards (scripts/bell_parts.py), the bar and its straps on one,
        # hung a little nearer the camera, the bell on the other, swung about the bar's underside.
        parts_json = ROOT / f"assets/gen/cutouts/{KV['bell']}_parts.json"
        two = parts_json.exists() and KV.get("bell_bar", "1") == "1"
        bell = wc.figure(f"bell_{j}", ROOT / f"assets/gen/cutouts/{KV['bell']}{'_body' if two else ''}.png", BH, tuple(at), eye, n=120)
        pivot = json.loads(parts_json.read_text())["pivot"] if two else 0.12  # as one card: about the headstock's axle
        if two:
            near_ = (eye - at).normalized() * 0.03
            wc.figure(f"bell_bar_{j}", ROOT / f"assets/gen/cutouts/{KV['bell']}_bar.png", BH, tuple(at + near_), eye + near_, n=60)
        bell_yaw = bell.rotation_euler.z
        hang = bpy.data.objects.new(f"bell_hang_{j}", None)
        bpy.context.scene.collection.objects.link(hang)
        hang.location, hang.rotation_euler = (at.x, at.y, BTOP - pivot * BH), (0, 0, bell.rotation_euler.z)  # square to the card: the bell swings in its own plane
        bpy.context.view_layer.update()
        bell.parent = hang
        bell.matrix_parent_inverse = hang.matrix_world.inverted()
        for f in range(1, N + 1):
            i = min(max(k_ for k_, p in enumerate(pulses) if p <= f or k_ == 0), len(pulses) - 2)
            ph = i + (f - pulses[i]) / (pulses[i + 1] - pulses[i])
            still_ = float(KV.get("bell_rest", 0))  # bell_rest=<frames>: the swing dies away over the shot's last frames, and the bells hang still at its end
            env = min(max((N - 1 - f) / still_, 0.0), 1.0) ** 1.5 if still_ else 1.0
            hang.rotation_euler = (0, (-1) ** j * SW * env * math.cos(math.pi * ph / float(KV.get("bell_per", 2))), bell_yaw)
            hang.keyframe_insert("rotation_euler", frame=f)
if KV.get("queue"):
    # Shot 50: a queue of tiny figures winding down the lawn (brief: "queues of tiny figures winding down the valley").
    # Flat cards, all of one cut-out, standing on the ground along one line: over the upland to the tower's right in
    # bends, down the lawn, round the tower's foot and out of sight toward its door. On each pulse of the music the
    # whole queue shuffles one place forward.
    import json
    import random
    tm = json.loads((ROOT / "timing/map.json").read_text())
    R0 = 1 if SUB else int(KV.get("range", "1,1").split(",")[0])
    f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == KV.get("queue_shot", "50"))["start_frame"]
    beats = [p_ * tm["fps"] - f0 + R0 for p_ in tm["grid"]["pulses_edit_s"]]  # in this move's frames
    rq = random.Random(wc.SEEDS["m4_queue"] + 50)
    GAPQ, RQ = float(KV.get("gap", 1.05)), R_FOOT + 1.3
    A0, A1 = math.radians(float(KV.get("arc0", 100))), math.radians(float(KV.get("arc1", -35)))
    pts = [Vector((RQ * math.cos(a_), RQ * math.sin(a_), 0)) for a_ in np.linspace(A0, A1, 40)]  # round the foot, from behind the tower to its front
    HEAD = math.radians(float(KV.get("heading", 15)))  # then away over the lawn, which rises into upland to the right
    along_q, across_q = Vector((math.cos(HEAD), math.sin(HEAD), 0)), Vector((-math.sin(HEAD), math.cos(HEAD), 0))
    SWING, BENDS, RUN = float(KV.get("swing", 3.0)), float(KV.get("bends", 3.0)), float(KV.get("run", 30.0))
    for u_ in np.linspace(0, 1, 120)[1:]:
        pts.append(pts[39] + along_q * RUN * u_ + across_q * SWING * math.sin(u_ * BENDS * math.pi) * min(u_ * 4, 1.0))
    seg = np.cumsum([0.0] + [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)])

    def at_q(dist):
        dist = min(max(dist, 0.0), float(seg[-1]) - 1e-3)
        i = int(np.searchsorted(seg, dist, side="right")) - 1
        q = pts[i].lerp(pts[i + 1], (dist - seg[i]) / (seg[i + 1] - seg[i]))
        q.z = float(ground(np.array(q.x), np.array(q.y)))
        return q

    def shuffled(f):  # places gone forward by frame f: one on each pulse, taken in the first third of it
        n_ = int(np.searchsorted(beats, f, side="right")) - 1
        u_ = min((f - beats[n_]) / (beats[n_ + 1] - beats[n_]) * 3, 1.0)
        return n_ + u_ * u_ * (3 - 2 * u_)

    SF0, SF1 = (1, N) if SUB else (int(v) for v in KV.get("range", f"{F0},{F1}").split(","))
    toward_q = wc.cam_matrices(cam, [(SF0 + SF1) // 2])[0].translation
    count = int(KV["queue"])
    STEP = float(KV.get("step_m", 0.75))  # a place, in metres: longer than at first, now that the head moves on six pulses in ten
    # A queue of people, not a belt (human interventions 37: "the queue looks robotic": every figure was the same
    # height at the same gap, and all took the same step in the same frames). Now each keeps its own distance from
    # the one ahead (close behind a friend, or hanging back), stands a little off the line, is its own height and
    # build and its shirt its own shade; the head moves up on some pulses of the music and not on others, and the
    # step runs back down the line, each one moving up a moment after the one ahead, each in its own time and at
    # its own pace, and now and then someone misses a turn and takes two at the next; a few have turned to the one behind.
    TINTS = [(1, 1, 1), (0.9, 0.94, 1.06), (1.06, 0.97, 0.86), (0.88, 0.88, 0.9), (1.02, 0.9, 0.9), (0.95, 1.02, 0.9)]
    base, lag = 0.0, 0.0
    moves = [n_ for n_ in range(len(beats)) if rq.random() < 0.62]  # the pulses on which the head of the queue moves up
    # Each figure's shadow on the grass (human interventions 39: "this needs shadows"): the cut-out's own shape, soft,
    # laid along the ground away from the sun. Where the sun is (human interventions 43: "it looks like the sun is
    # implied to be off-camera to the left", and of the bearing tried after human interventions 41, straight behind
    # the tower, "I got the shadow direction wrong, you had it right before"): the cover lights its tower from the
    # left and paints the tower's own shade at its foot to the right and a little toward the viewer, so the sun
    # stands off the picture's left edge, beyond the tower's left shoulder: 50 degrees left of the cover camera's
    # line of sight (+Y), high enough that a figure's shadow is about one and a half times its height. Every shadow
    # added to the tower's scene runs from that one bearing, in every shot (printed below as SUN for the shot's first
    # and last frame: where the horizon under the sun lies across the picture; under 0, off its left edge). A sheet
    # that darkens what is behind it, seen by the camera only, hung a little toward the camera from the ground so
    # that it stands before the lawn's strokes.
    # shadows=0: none. shadow=<length in figure heights>,<the sun's bearing, degrees right of +Y>,<how dark>,<metres toward the camera>
    SH_LEN, SH_AZ, SH_DARK, SH_LIFT = (float(v) for v in KV.get("shadow", "1.4,-50,0.6,0.35").split(","))
    SUN = Vector((math.sin(math.radians(SH_AZ)), math.cos(math.radians(SH_AZ)), 0))
    sh_img = None
    if KV.get("shadows", "1") == "1":
        qa = wc.pixels(wc.load(ROOT / f"assets/gen/cutouts/{KV.get('queue_fig', 'fig_hire_bare')}.png"))[..., 3]
        st = max(qa.shape[0] // 160, 1)
        qa = np.pad(qa[::st, ::st], ((6, 6), (12, 12)))
        qa = wc._soft((qa > 0.5).astype(np.float32), 1, 2)
        fall = np.linspace(0.6, 1.0, qa.shape[0])[:, None]  # top row first: the head's end of the shadow is the paler
        # the legs are a few pixels wide and seen from far off: a soft patch where the feet stand holds the shadow to them
        yy_, xx_ = np.mgrid[0:qa.shape[0], 0:qa.shape[1]]
        feet = np.clip(1.25 - np.hypot((xx_ - qa.shape[1] / 2) / (0.2 * qa.shape[0]), (yy_ - (qa.shape[0] - 7)) / (0.2 * qa.shape[0])), 0, 1)
        qa = np.maximum(qa * fall, feet)
        tint = 1 - qa[..., None] * SH_DARK * np.array([1.0, 0.94, 0.8], np.float32)  # the grass's shade is a little blue
        sh_px = np.concatenate([tint, np.ones_like(qa[..., None])], -1).astype(np.float32)
        sh_img = bpy.data.images.new("queue_shadow", qa.shape[1], qa.shape[0], alpha=True)
        sh_img.pixels.foreach_set(sh_px[::-1].ravel())
        for f_, cm_ in zip((SF0, SF1), wc.cam_matrices(cam, [SF0, SF1])):
            l_ = cm_.inverted() @ (cm_.translation + SUN * 1e5)
            k_ = cam.data.lens / cam.data.sensor_width
            print(f"SUN frame {f_}: the horizon under the sun is at {0.5 + l_.x / -l_.z * k_:.3f} of the picture's width, "
                  f"{0.5 - l_.y / -l_.z * k_ * S.render.resolution_x / S.render.resolution_y:.3f} of its height from the top"
                  + ("" if l_.z < 0 else " (behind the camera)"))
        SH_W = qa.shape[1] / qa.shape[0]  # the sheet's width over the figure's height
        if KV.get("tower_shadow", "1") == "1":
            # The tower's own shadow (human interventions 48: "50: the tower needs the shadow too"): its outline as
            # the sun sees it (the shaft, the eaves, the roof's break and point: config/exterior_fit.json), laid along
            # the ground from its foot by the same sun and the same rule as the figures' (a height's shadow is SH_LEN
            # times as long), draped over the land's height field and hung toward the camera as theirs are.
            prof = [(0.0, R_FOOT), (RF["z_eave"] - RF["drop"] - 0.01, R_FOOT), (RF["z_eave"] - RF["drop"], RF["r_eave"]), (RF["z_mid"], RF["r_mid"]),
                    (RF["z_break"], RF["r_break"]), (RF["z_up"], RF["r_up"]), (RF["z_apex"], 0.0)]
            PX, TS_L, TS_W = 12, RF["z_apex"] * SH_LEN + 2.0, RF["r_eave"] + 1.5
            ss, ww_ = np.mgrid[0:int(TS_L * PX), 0:int(2 * TS_W * PX)]
            rad = np.interp(ss / PX / SH_LEN, [z_ for z_, _r in prof], [r_ for _z, r_ in prof])
            ta = (np.abs(ww_ / PX - TS_W) < rad).astype(np.float32)
            far_ = np.clip(ss / PX / TS_L, 0, 1)
            ta = wc._soft(ta, 2, 2) * (1 - far_) + wc._soft(ta, 6, 3) * far_  # softer the farther it falls
            tint = 1 - (ta * (1.0 - 0.35 * far_))[..., None] * SH_DARK * np.array([1.0, 0.94, 0.8], np.float32)
            t_img = bpy.data.images.new("tower_shadow", ta.shape[1], ta.shape[0], alpha=True)
            t_img.pixels.foreach_set(np.concatenate([tint, np.ones_like(ta[..., None])], -1).astype(np.float32).ravel())  # row 0 is the foot
            sd_, NS_, NW_ = -SUN, 80, 20
            pd_ = Vector((sd_.y, -sd_.x, 0))
            tv, tf, tuv = [], [], []
            for j in range(NS_ + 1):
                for i in range(NW_ + 1):
                    q_ = sd_ * (TS_L * j / NS_) + pd_ * (TS_W * (2 * i / NW_ - 1))
                    q_.z = float(ground(np.array(q_.x), np.array(q_.y)))
                    tv.append(q_ + (toward_q - q_).normalized() * SH_LIFT)
            for j in range(NS_):
                for i in range(NW_):
                    n_ = j * (NW_ + 1) + i
                    tf.append((n_, n_ + 1, n_ + NW_ + 2, n_ + NW_ + 1))
                    tuv += [(i / NW_, j / NS_), ((i + 1) / NW_, j / NS_), ((i + 1) / NW_, (j + 1) / NS_), (i / NW_, (j + 1) / NS_)]
            wc.tint_sheet("tower_shadow", t_img, tv, tf, tuv)
            print(f"TOWER SHADOW: {TS_L:.1f} m long from the foot, toward ({sd_.x:.2f}, {sd_.y:.2f})")
    for i in range(count):
        base += GAPQ * (rq.choice((0.62, 0.7, 0.8)) if rq.random() < 0.3 else rq.uniform(0.85, 1.5))
        tall = rq.uniform(1.5, 1.9)
        ob = wc.figure(f"queue_{i}", ROOT / f"assets/gen/cutouts/{KV.get('queue_fig', 'fig_hire_bare')}.png", tall, (0, 0, 0), toward_q, n=60)
        ob.scale.x = rq.uniform(0.9, 1.14)
        nt_ = ob.data.materials[0].node_tree
        tex_, em_ = nt_.nodes["Image Texture"], next(n_ for n_ in nt_.nodes if n_.type == "EMISSION")
        mul_ = nt_.nodes.new("ShaderNodeMixRGB")
        mul_.blend_type, mul_.inputs[0].default_value, mul_.inputs[2].default_value = "MULTIPLY", 1.0, (*rq.choice(TINTS), 1)
        nt_.links.new(tex_.outputs["Color"], mul_.inputs[1])
        nt_.links.new(mul_.outputs[0], em_.inputs["Color"])
        off_line = rq.uniform(-0.28, 0.28)
        lag += rq.uniform(0.8, 4.2)  # frames behind the one ahead
        pace = rq.uniform(1.4, 2.6)  # how quickly the step is taken
        skips = {n_ for n_ in moves if rq.random() < 0.14}
        # queue_sway=1: standing, each rocks a little in its own time. Off: a figure moves only when the story moves it (human interventions 43)
        sway_t, sway_p, sway_a = rq.uniform(38, 70), rq.uniform(0, 6.28), math.radians(rq.uniform(0.8, 2.6)) * float(KV.get("queue_sway", 0))
        back = rq.random() < 0.1
        yaw0 = ob.rotation_euler.z

        def gone(f):  # places this one has moved up by frame f
            tot, owed = 0.0, 1.0
            for n_ in moves:
                b_ = beats[n_]
                if b_ + lag > f:
                    break
                if n_ in skips:
                    owed += 1.0
                    continue
                u_ = min(max((f - b_ - lag) / (beats[min(n_ + 1, len(beats) - 1)] - b_ + 1e-6) * pace / owed ** 0.5, 0.0), 1.0)
                tot += owed * u_ * u_ * (3 - 2 * u_)
                owed = 1.0
            return tot

        sh = None
        if sh_img:
            sw_, sl_ = tall * SH_W * 1.4, tall * SH_LEN
            sh = wc.tint_sheet(f"queue_shadow_{i}", sh_img, [(-sw_ / 2, 0, 0), (sw_ / 2, 0, 0), (sw_ / 2, sl_, 0), (-sw_ / 2, sl_, 0)])
        g0 = gone(SF0)
        for f in range(SF0, SF1 + 1):
            d_ = base - STEP * (gone(f) - g0)  # the queue's head is out of sight behind the tower
            q = at_q(d_)
            ahead = at_q(d_ - 0.5)
            side_q = Vector((-(ahead - q).y, (ahead - q).x, 0)).normalized() * off_line
            gz = float(ground(np.array(q.x + side_q.x), np.array(q.y + side_q.y)))
            ob.location = (q.x + side_q.x, q.y + side_q.y, gz) if 0 < d_ < float(seg[-1]) - 0.1 else (q.x, q.y, -200.0)
            ob.rotation_euler = (math.radians(90), sway_a * math.sin(2 * math.pi * f / sway_t + sway_p), yaw0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            if sh:
                p_ = Vector(ob.location)
                if p_.z < -100:
                    sh.location = p_
                else:
                    sd = -SUN
                    tip = p_ + sd * sl_
                    tip.z = float(ground(np.array(tip.x), np.array(tip.y)))
                    yv = (tip - p_).normalized()
                    zv = Vector((sd.y, -sd.x, 0)).cross(yv).normalized()
                    xv = yv.cross(zv)
                    m_ = wc.Matrix((xv, yv, zv)).transposed().to_4x4()
                    m_.translation = p_ + (toward_q - p_).normalized() * SH_LIFT
                    sh.matrix_world = m_
                sh.keyframe_insert("location", frame=f)
                sh.keyframe_insert("rotation_euler", frame=f)
            if f == SF0:
                right_q = wc.cam_matrices(cam, [SF0])[0].to_3x3() @ Vector((1, 0, 0))
                if ((ahead - q).dot(right_q) > 0) != back:  # the cut-out faces left: turned over where the queue runs to the right (and for the few who have turned round)
                    ob.scale.x *= -1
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
