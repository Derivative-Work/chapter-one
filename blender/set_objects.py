"""M4, the outside objects (type O): rendered plainly in Eevee, no brushstrokes, so leaving the story reads as leaving it.

  blender -b --python blender/set_objects.py -- <still|anim> shot=1 [frames=..] [res=960x540] [spp=64]
      shot 1: a wide shot of the library's LP bins on a long table, every sleeve invented (scripts/sleeve_art.py)
  ... shot=2   the sleeves in the middle bin tip forward one by one, on the frames of the edit's sleeve flicks
               (timing/map.json sounds sleeve_flick_1..5), until the album stands clear and rises on its own
  ... shot=78  a turntable with no maker's mark: the needle comes down in the run-out groove and rides it in
  ... shot=78a a macro of the dead wax, the record turning slowly: the etching comes past, word, track and take
               (scripts/record_art.py; every word from config/sleeve.json)
  ... shot=79  the arm lifts on the click (timing/map.json sound tone_arm) and swings out
  ... shot=65  the gatefold opens on the table and the world stands up out of it as a pop-up, sheet behind sheet
               (scripts/gatefold_art.py), the figures last
  ... shot=67  the same pop-up from its near corner, where the Author stands small at the sleeve's edge
  ... shot=74 n=<frames>  the last part of shot 74: from square over the printed world (the frame the pull-back out
               of the world ends on) up and over the open sleeve and down on the due-date card as the edit frames it
  ... shot=75  the card, the light going down

Sizes are real ones: a sleeve is 315 mm square; a bin holds thirty, leaning back. Nothing carries a word but the
album's call-number sticker (config/sleeve.json). Seed m4_objects. Run under scripts/capped.sh.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
KV.setdefault("matte", "0")
SHOT = KV.get("shot", "1")
TM = json.loads((ROOT / "timing/map.json").read_text())
SHOT_MAP = {str(s["id"]): s for s in TM["shots"]}
S = wc.start("m4_objects", frames=int(KV.get("n", SHOT_MAP[SHOT]["frames"])), strokes=False)
rng = random.Random(wc.SEED)
ART = ROOT / "assets/gen/code/sleeves"
OUT = ROOT / "renders/m4/objects"


# ---- materials: plain, lit ----
def plain(name, rgb, rough=0.6, spec=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
    return m


def wood(name, dark, light, scale=9.0, rough=0.42, grain=(1.0, 16.0, 16.0)):
    """Wood: long streaks of grain along x (grain: how much finer the pattern is along each axis)."""
    m = plain(name, dark, rough, 0.4)
    nt = m.node_tree
    geo, mp, nz, ramp = (nt.nodes.new(t) for t in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    mp.inputs["Scale"].default_value = grain
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = scale, 7.0, 1.2
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.36, 0.7
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def brushed(name, rgb, rough=0.34, grain=(3.0, 420.0, 3.0), depth=0.12):
    """Brushed metal: fine straight scratches along x, as a turned or drawn sheet has."""
    m = plain(name, rgb, rough, 0.7)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.92
    geo, mp, nz, bump = (nt.nodes.new(t) for t in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
    mp.inputs["Scale"].default_value = grain
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 6.0, 3.0
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = depth, 0.0004
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    # the scratches show as streaks of lighter and darker metal too: a room with plain walls gives polished metal nothing to mirror
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.75
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*(v * 0.72 for v in rgb), 1), (*(min(v * 1.22, 1) for v in rgb), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.6
    return m


def printed(name, path, rough=0.5):
    m = plain(name, (1, 1, 1), rough, 0.35)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path), check_existing=True)
    m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def box(name, lo, hi, mat):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
    return wc.mesh_object(name, verts, faces, [(0, 0), (1, 0), (1, 1), (0, 1)] * 6, mat)


def eevee(w=1920, h=1080):
    W, H = (int(v) for v in KV.get("res", f"{w}x{h}").split("x"))
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    S.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
    S.view_settings.view_transform = "Standard"
    S.eevee.taa_render_samples = int(KV.get("spp", 64))
    for attr, val in (("use_raytracing", True), ("use_shadows", True)):
        if hasattr(S.eevee, attr):
            setattr(S.eevee, attr, val)
    S.world = bpy.data.worlds.new("room")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.56, 0.6, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = float(KV.get("ambient", 0.22))
    if SHOT == "75":  # the room's light goes down with the lamps
        st = S.world.node_tree.nodes["Background"].inputs["Strength"]
        for f, k_ in ((1, 1.0), (S.frame_end, float(KV.get("dim", 0.25)))):
            st.default_value = float(KV.get("ambient", 0.22)) * k_
            st.keyframe_insert("default_value", frame=f)


def area(name, loc, aim, size, power, rgb=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.name, L.data.size, L.data.energy, L.data.color = name, size, power, rgb
    L.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return L


def camera(pos, aim, lens):
    bpy.ops.object.camera_add(location=pos)
    c = bpy.context.object
    c.data.lens, c.data.sensor_width, c.data.clip_start = lens, 36, 0.02
    c.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    S.camera = c
    return c


def move(c, f, pos, aim):
    c.location = pos
    c.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c.keyframe_insert("location", frame=f)
    c.keyframe_insert("rotation_euler", frame=f)


if SHOT in ("1", "2"):
    # ---- the room: a floor, a wall, a long table ----
    TOP = 0.78
    WOOD, PLY, WALL, FLOOR, CREAM = plain("table", (0.30, 0.17, 0.09), 0.45), plain("ply", (0.62, 0.47, 0.30), 0.6), plain("wall", (0.50, 0.56, 0.50), 0.9, 0.1), plain("floor", (0.22, 0.17, 0.13), 0.5), plain("board", (0.84, 0.80, 0.68), 0.7)
    box("floor", (-6, -6, -0.02), (6, 1.3, 0), FLOOR)
    box("wall", (-6, 1.3, 0), (6, 1.4, 3.2), WALL)
    box("skirting", (-6, 1.27, 0), (6, 1.3, 0.12), WOOD)
    box("table_top", (-1.25, -0.08, TOP - 0.04), (1.25, 0.62, TOP), WOOD)
    for sx in (-1.17, 1.11):
        for sy in (-0.02, 0.5):
            box("leg", (sx, sy, 0), (sx + 0.06, sy + 0.06, TOP - 0.04), WOOD)
    box("rail", (-1.2, 0.0, TOP - 0.14), (1.2, 0.03, TOP - 0.04), WOOD)
    # a second table against the wall behind, its bins seen over the first: the room goes on
    box("table_top_b", (-1.6, 0.88, TOP - 0.04), (2.2, 1.27, TOP), WOOD)
    for sx in (-1.55, 2.1):
        box("leg_b", (sx, 0.9, 0), (sx + 0.06, 0.96, TOP - 0.04), WOOD)

    # ---- the bins and their sleeves ----
    SL, TH, N_SL, PITCH, LEAN = 0.315, 0.004, 30, 0.0105, math.radians(12)
    BW, BD, WALL_T, FRONT_H, BACK_H = 0.345, 0.46, 0.012, 0.15, 0.235
    fronts = sorted(ART.glob("front_*.png"))
    M_BACK, M_ALBUM = printed("sleeve_back", ART / "back.png"), printed("album_front", ART / "album_front.png")
    M_FRONT = [printed(p.stem, p) for p in fronts]
    ALBUM_AT = 5  # the album is the sixth sleeve of the middle bin
    sleeves = {}

    def sleeve(name, front, x, y, z, lean):
        w, h = SL / 2, SL
        verts = [(-w, 0, 0), (w, 0, 0), (w, 0, h), (-w, 0, h), (-w, TH, 0), (w, TH, 0), (w, TH, h), (-w, TH, h)]
        faces = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]
        ob = wc.mesh_object(name, verts, faces, [(0, 0), (1, 0), (1, 1), (0, 1)] * 6, front)
        ob.data.materials.append(M_BACK)
        ob.data.materials.append(CREAM)
        for pi, mi in enumerate((0, 1, 2, 2, 2, 2)):
            ob.data.polygons[pi].material_index = mi
        ob.location, ob.rotation_euler = (x, y, z), (-lean, 0, 0)
        return ob

    def bin_at(name, cx, y0, n=N_SL, album=False):
        z = TOP
        box(name + "_floor", (cx - BW / 2, y0, z), (cx + BW / 2, y0 + BD, z + WALL_T), PLY)
        box(name + "_front", (cx - BW / 2, y0, z), (cx + BW / 2, y0 + WALL_T, z + FRONT_H), PLY)
        box(name + "_back", (cx - BW / 2, y0 + BD - WALL_T, z), (cx + BW / 2, y0 + BD, z + BACK_H), PLY)
        for sgn in (-1, 1):  # the sides slope from the low front to the high back
            x_in, x_out = cx + sgn * (BW / 2 - WALL_T), cx + sgn * BW / 2
            verts = [(x_in, y0, z), (x_in, y0 + BD, z), (x_in, y0 + BD, z + BACK_H), (x_in, y0, z + FRONT_H),
                     (x_out, y0, z), (x_out, y0 + BD, z), (x_out, y0 + BD, z + BACK_H), (x_out, y0, z + FRONT_H)]
            faces = [(0, 1, 2, 3), (5, 4, 7, 6), (0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)]
            wc.mesh_object(f"{name}_side{sgn}", verts, faces, [(0, 0), (1, 0), (1, 1), (0, 1)] * 6, PLY)
        for i in range(n):
            y = y0 + 0.095 + i * PITCH
            mat = M_ALBUM if album and i == ALBUM_AT else M_FRONT[rng.randrange(len(M_FRONT))]
            ob = sleeve(f"{name}_sleeve_{i}", mat, cx + rng.uniform(-0.004, 0.004), y, z + WALL_T + (rng.uniform(0, 0.006) if rng.random() < 0.3 else 0), LEAN + math.radians(rng.uniform(-0.6, 0.6)))
            sleeves[(name, i)] = ob
            if i in (11, 21):  # a blank divider card, a little taller than the sleeves
                d = box(f"{name}_divider_{i}", (-SL / 2, 0, 0), (SL / 2, 0.0015, SL + 0.022), CREAM)
                d.location, d.rotation_euler = (cx, y + PITCH / 2, z + WALL_T), (-LEAN, 0, 0)

    XS = [(i - 2) * 0.47 for i in range(5)]
    for i, cx in enumerate(XS):
        bin_at(f"bin_{i}", cx, 0.0, album=i == 2)
    for i in range(7):
        bin_at(f"binb_{i}", -1.35 + i * 0.5, 0.86, n=22)

    area("key", (0.6, -1.6, 2.9), (0, 0.2, TOP), 2.2, float(KV.get("key", 80)), (1.0, 0.95, 0.86))
    area("window", (-3.2, -0.6, 2.0), (0, 0.2, 1.0), 1.6, float(KV.get("fill", 36)), (0.8, 0.88, 1.0))
    N = S.frame_end
    if SHOT == "1":
        cam = camera((0.95, -2.5, 1.62), (0.05, 0.3, 0.92), 32)
        move(cam, 1, (0.95, -2.5, 1.62), (0.05, 0.3, 0.92))
        move(cam, N, (0.72, -2.15, 1.56), (0.03, 0.3, 0.93))
    else:
        f0 = SHOT_MAP["2"]["start_frame"]
        flicks = sorted(s["frame"] - f0 + 1 for s in TM["sounds"] if s["id"].startswith("sleeve_flick"))
        print("flicks on frames", flicks, flush=True)
        y_wall = WALL_T + 0.002
        prev = None  # (hinge y, hinge z, angle) of the sleeve tipped before
        for k, f in enumerate(flicks[:ALBUM_AT]):
            ob = sleeves[("bin_2", k)]
            hy, hz = ob.location.y, ob.location.z
            if prev is None:  # the first comes to rest on the front wall
                rest = math.atan2(hy - y_wall, TOP + FRONT_H - hz)
            else:
                # each next one comes to rest on the one before: its face lies on that one's top back edge, a hair
                # clear. (Aimed at the wall's top instead, the sleeves crossed above it: human interventions 35.)
                py, pz, pa = prev
                ey, ez = py + TH * math.cos(pa) - SL * math.sin(pa), pz + TH * math.sin(pa) + SL * math.cos(pa)
                lo, hi = 0.0, math.radians(89)
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if (ey - hy) * math.cos(mid) + (ez - hz) * math.sin(mid) < -0.0008:
                        lo = mid
                    else:
                        hi = mid
                rest = lo
            prev = (hy, hz, rest)
            print(f"sleeve {k} rests at {math.degrees(rest):.1f} deg", flush=True)
            # it falls, lands, lifts a little and settles: never past its rest, where the one before lies
            for ff, a in ((f - 1, ob.rotation_euler.x), (f + 4, rest), (f + 6, rest - math.radians(1.6)), (f + 8, rest)):
                ob.rotation_euler.x = a
                ob.keyframe_insert("rotation_euler", frame=ff)
        album = sleeves[("bin_2", ALBUM_AT)]
        RISE0 = flicks[ALBUM_AT - 1] + 8
        z0 = album.location.z
        for ff, dz, a in ((RISE0, 0.0, album.rotation_euler.x), (RISE0 + 14, 0.09, math.radians(-9)), (N - 4, 0.25, math.radians(-5)), (N, 0.255, math.radians(-5))):
            album.location.z, album.rotation_euler.x = z0 + dz, a
            album.keyframe_insert("location", frame=ff)
            album.keyframe_insert("rotation_euler", frame=ff)
        cam = camera((0.1, -0.74, 1.47), (0.0, 0.1, 1.0), 35)
        move(cam, 1, (0.12, -0.74, 1.47), (0.0, 0.1, 1.0))
        move(cam, N, (0.06, -0.8, 1.5), (0.0, 0.13, 1.17))

if SHOT in ("78", "78a", "79"):
    # ---- the turntable: a plinth, a platter, the record, a tone arm; no maker's mark anywhere ----
    TOP = 0.78
    REC = ROOT / "assets/gen/code/record"
    WOOD, BLACK, METAL, RUBBER, WALLM = wood("table", (0.2, 0.105, 0.05), (0.36, 0.2, 0.1), 5.0, 0.45), plain("plinth", (0.03, 0.03, 0.035), 0.35, 0.5), plain("metal", (0.62, 0.62, 0.64), 0.28, 0.8), plain("rubber", (0.02, 0.02, 0.02), 0.85, 0.2), plain("wall", (0.72, 0.74, 0.7), 0.9, 0.1)
    METAL.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    box("table_top", (-0.9, -0.45, TOP - 0.04), (0.9, 0.5, TOP), WOOD)
    box("wall", (-4, 0.9, 0), (4, 1.0, 3.2), WALLM)
    # The player (human interventions 43: "record player is gray box -- add detail"): a walnut plinth on four feet
    # with a metal strip along its front, a brushed top plate, a platter with a stroboscope's dots round its rim and
    # the lamp that lights them, two speed buttons, a start switch with a pilot lamp, the arm on its own board with
    # its cueing lever, its anti-skating knob and a cradle to rest in, a spare centre for singles, and the lid's two
    # hinges at the back. No maker's mark, no word and no number anywhere.
    FEET = 0.012
    WALNUT, PLATE = wood("walnut", (0.1, 0.045, 0.02), (0.26, 0.13, 0.06), 11.0, 0.36), brushed("top_plate", (0.7, 0.69, 0.66))
    box("plinth", (-0.225, -0.18, TOP + FEET), (0.265, 0.18, TOP + FEET + 0.055), WALNUT)
    box("plinth_strip", (-0.2255, -0.1812, TOP + FEET + 0.047), (0.2655, -0.18, TOP + FEET + 0.055), brushed("strip", (0.6, 0.6, 0.62), 0.3))
    box("deck", (-0.22, -0.175, TOP + FEET + 0.055), (0.26, 0.175, TOP + FEET + 0.062), PLATE)
    Z_DECK = TOP + FEET + 0.062

    def cyl(name, r, z0, z1, mat, at=(0.0, 0.0), n=96):
        bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=z1 - z0, location=(at[0], at[1], (z0 + z1) / 2))
        o = bpy.context.object
        o.name = name
        o.data.materials.append(mat)
        if n >= 48:
            bpy.ops.object.shade_auto_smooth()
        return o

    def ring(name, r0, r1, z, mat, n=180, unrolled=False):
        verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r in (r0, r1)]
        faces = [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)]
        uvs = [((verts[k][0] / 0.0625 + 1) / 2, (verts[k][1] / 0.0625 + 1) / 2) for f_ in faces for k in f_]  # the etching's picture is 125 mm across
        if unrolled:  # the grooves' maps: across them once round the record from +X, up them from r0 to r1 (scripts/record_grooves.py)
            uvs = [uv for i in range(n) for uv in ((i / n, 0), (i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0))]
        return wc.mesh_object(name, verts, faces, uvs, mat)

    for k_, (fx, fy) in enumerate(((-0.19, -0.145), (0.23, -0.145), (-0.19, 0.145), (0.23, 0.145))):
        cyl(f"foot_{k_}", 0.024, TOP, TOP + FEET, RUBBER, at=(fx, fy), n=48)
        cyl(f"foot_ring_{k_}", 0.027, TOP + FEET - 0.003, TOP + FEET, METAL, at=(fx, fy), n=48)

    def band(name, r, z0, z1, mat, n=180):
        """The upright side of a cylinder, its picture wrapped once round it."""
        verts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n) for z in (z0, z1)]
        faces = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]
        uvs = [uv for i in range(n) for uv in ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))]
        return wc.mesh_object(name, verts, faces, uvs, mat)

    # the stroboscope's dots: four rows round the platter's rim, each row its own count, dark on the metal
    import numpy as np
    dots = np.ones((96, 4096), np.float32) * 0.62
    for row, count in enumerate((180, 176, 150, 146)):
        xs = (np.arange(4096) * count / 4096) % 1.0
        dots[10 + row * 20:24 + row * 20, xs < 0.5] = 0.05
    d_img = bpy.data.images.new("strobe_dots", 4096, 96)
    px_ = np.repeat(dots[..., None], 4, -1)
    px_[..., 3] = 1
    d_img.pixels.foreach_set(px_.ravel())
    d_img.pack()
    STROBE = plain("strobe", (0.62, 0.62, 0.64), 0.3, 0.8)
    STROBE.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    t_ = STROBE.node_tree.nodes.new("ShaderNodeTexImage")
    t_.image = d_img
    STROBE.node_tree.links.new(t_.outputs["Color"], STROBE.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    platter = bpy.data.objects.new("platter_turn", None)  # what turns with the record
    S.collection.objects.link(platter)
    cyl("platter", 0.152, Z_DECK + 0.004, Z_DECK + 0.024, METAL).parent = platter
    band("platter_rim", 0.1523, Z_DECK + 0.005, Z_DECK + 0.023, STROBE).parent = platter
    cyl("platter_skirt", 0.158, Z_DECK, Z_DECK + 0.004, BLACK)
    # the lamp that lights the dots, at the front left of the platter; its window glows
    GLOW = plain("lamp_glow", (1.0, 0.25, 0.05), 0.4)
    GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.1, 0.015, 1)
    GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1
    box("strobe_lamp", (-0.143, -0.154, Z_DECK), (-0.121, -0.138, Z_DECK + 0.015), BLACK)
    box("strobe_cap", (-0.1435, -0.1545, Z_DECK + 0.015), (-0.1205, -0.1375, Z_DECK + 0.0165), METAL)
    box("strobe_window", (-0.139, -0.1382, Z_DECK + 0.004), (-0.125, -0.1375, Z_DECK + 0.013), GLOW)
    # two speed buttons and the start switch, along the front
    for k_, bx in enumerate((-0.198, -0.172)):
        cyl(f"speed_seat_{k_}", 0.0125, Z_DECK, Z_DECK + 0.0015, BLACK, at=(bx, -0.152), n=48)
        cyl(f"speed_button_{k_}", 0.0098, Z_DECK + 0.0015, Z_DECK + (0.0045 if k_ == 0 else 0.007), METAL, at=(bx, -0.152), n=48)
    box("start_seat", (0.168, -0.163, Z_DECK), (0.214, -0.139, Z_DECK + 0.0015), BLACK)
    box("start_switch", (0.172, -0.16, Z_DECK + 0.0015), (0.198, -0.142, Z_DECK + 0.006), plain("switch", (0.07, 0.07, 0.075), 0.3, 0.6))
    cyl("pilot_lamp", 0.0026, Z_DECK + 0.0015, Z_DECK + 0.0042, GLOW, at=(0.2065, -0.151), n=24)
    # a spare centre for singles in its seat at the back left, and the lid's hinges
    cyl("single_centre", 0.019, Z_DECK, Z_DECK + 0.009, METAL, at=(-0.183, 0.138), n=64)
    cyl("single_centre_hole", 0.0037, Z_DECK + 0.0085, Z_DECK + 0.0092, BLACK, at=(-0.183, 0.138), n=24)
    for k_, hx in enumerate((-0.14, 0.18)):
        box(f"hinge_{k_}", (hx - 0.017, 0.166, Z_DECK - 0.004), (hx + 0.017, 0.181, Z_DECK + 0.012), METAL)
    cyl("mat", 0.148, Z_DECK + 0.024, Z_DECK + 0.027, RUBBER).parent = platter
    Z_REC = Z_DECK + 0.0285
    cyl("spindle", 0.0036, Z_REC, Z_REC + 0.012, METAL, n=24)
    import json as _json
    GROOVES = _json.loads((REC / "grooves.json").read_text())
    LIGHT_AZ = math.radians(float(KV.get("glint", 62)))  # where the light that rakes the grooves stands, round the spindle

    def vinyl(name, grooved, etch=None):
        """Black vinyl: the grooves throw two bright wedges, toward the light and away from it, that stay where
        they are while the record turns (they are worked out from where a point is in the room, not on the
        record); the dead wax is smooth, and what is scribed in it (a grey picture) catches the light.
        The grooves are the track's own (human interventions 44: "use the track's actual audio to make the
        displacement and reflection maps for the record"; scripts/record_grooves.py): the height map is the
        groove itself, cut from the master, and stands in the surface as its relief; the gloss map says how much
        each spot scatters the light, so the loud passages are the grey bands and the quiet ones stay black, and
        both turn with the record."""
        m = plain(name, (0.006, 0.006, 0.007), 0.22 if grooved else 0.12, 0.6)
        nt = m.node_tree
        geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])

        def math_(op, a_, b_=None, clamp=False):
            n_ = nt.nodes.new("ShaderNodeMath")
            n_.operation, n_.use_clamp = op, clamp
            for i_, v_ in enumerate((a_, b_)):
                if v_ is None:
                    continue
                if isinstance(v_, (int, float)):
                    n_.inputs[i_].default_value = v_
                else:
                    nt.links.new(v_, n_.inputs[i_])
            return n_.outputs[0]

        x, y = sep.outputs["X"], sep.outputs["Y"]
        r = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", y, y)))
        across = math_("DIVIDE", math_("SUBTRACT", math_("MULTIPLY", y, math.cos(LIGHT_AZ)), math_("MULTIPLY", x, math.sin(LIGHT_AZ))), r)
        wedge = math_("POWER", math_("SUBTRACT", 1.0, math_("MULTIPLY", across, across), clamp=True), 26.0 if grooved else 6.0)
        if grooved:  # the bands the record's music leaves, and the groove itself
            def tex(path):
                t_ = nt.nodes.new("ShaderNodeTexImage")
                t_.image = bpy.data.images.load(str(path), check_existing=True)
                t_.image.colorspace_settings.name = "Non-Color"
                return t_.outputs["Color"]

            gloss, height = tex(REC / "grooves_gloss.png"), tex(REC / "grooves_height.png")
            # The groove's two walls, each with its own channel (human interventions 53; scripts/record_grooves.py:
            # red the wall on the spindle's side, the left channel; green the wall on the edge's side, the right).
            # A wall faces away from its own side of the groove: on the half of the record toward the light the
            # spindle-side walls face it, on the far half the edge-side walls do. The wall that faces the light is
            # bright and warm, the other is in its shade and takes the window's blue; the land between is black.
            # From far off the two run together into the grey bands of the loud passages.
            wsep = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(tex(REC / "grooves_walls.png"), wsep.inputs[0])
            w_in, w_out = wsep.outputs["Red"], wsep.outputs["Green"]
            toward = math_("DIVIDE", math_("ADD", math_("MULTIPLY", x, math.cos(LIGHT_AZ)), math_("MULTIPLY", y, math.sin(LIGHT_AZ))), r)
            side_in = math_("ADD", math_("MULTIPLY", toward, 4.0), 0.5, clamp=True)
            lit = math_("ADD", math_("MULTIPLY", w_in, side_in), math_("MULTIPLY", w_out, math_("SUBTRACT", 1.0, side_in)))
            both = math_("ADD", w_in, w_out)
            SHADE, WK, LAND = float(KV.get("shade", 0.42)), float(KV.get("walls_k", 5.0)), float(KV.get("land", 0.12))
            seen = math_("ADD", math_("MULTIPLY", lit, 1 - SHADE), math_("MULTIPLY", both, SHADE))
            # from across the room a groove is finer than a pixel and the walls' glints run together into the grey
            # of the loud bands (the small gloss map); from close by the land between the walls is black
            far = nt.nodes.new("ShaderNodeMapRange")
            far.interpolation_type = "SMOOTHSTEP"
            far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 0.22, 0.6
            far.inputs["To Min"].default_value, far.inputs["To Max"].default_value = LAND, 1.0
            nt.links.new(nt.nodes.new("ShaderNodeCameraData").outputs["View Distance"], far.inputs["Value"])
            wedge = math_("MULTIPLY", wedge, math_("ADD", math_("MULTIPLY", seen, WK), math_("MULTIPLY", far.outputs["Result"], math_("ADD", math_("MULTIPLY", gloss, 1.25), 0.07))))
            strength = math_("ADD", math_("MULTIPLY", wedge, float(KV.get("sheen", 0.6))), math_("MULTIPLY", gloss, float(KV.get("haze", 0.014))))  # the loud bands are a little grey all the way round
            tint = nt.nodes.new("ShaderNodeMix")
            tint.data_type = "RGBA"
            tint.inputs["A"].default_value, tint.inputs["B"].default_value = (0.5, 0.63, 0.95, 1), (0.9, 0.86, 0.8, 1)
            nt.links.new(math_("DIVIDE", lit, math_("ADD", both, 0.001)), tint.inputs["Factor"])
            nt.links.new(tint.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
            nt.links.new(math_("ADD", math_("MULTIPLY", gloss, 0.34), 0.1), nt.nodes["Principled BSDF"].inputs["Roughness"])
            relief = nt.nodes.new("ShaderNodeBump")
            relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = float(KV.get("relief", 1.0)), GROOVES["depth_m"]
            nt.links.new(height, relief.inputs["Height"])
            nt.links.new(relief.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        else:
            strength = math_("MULTIPLY", wedge, 0.05)
        if etch:
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(etch), check_existing=True)
            t.image.colorspace_settings.name = "Non-Color"
            lit = math_("MULTIPLY", t.outputs["Color"], math_("ADD", math_("MULTIPLY", wedge, 0.9), 0.22))
            strength = math_("ADD", strength, lit)
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.6, 0.0002
            nt.links.new(t.outputs["Color"], bump.inputs["Height"])
            nt.links.new(bump.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        b = nt.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (0.78, 0.8, 0.86, 1)
        nt.links.new(strength, b.inputs["Emission Strength"])
        return m

    record = bpy.data.objects.new("record", None)
    S.collection.objects.link(record)
    platter.parent = record
    parts = [cyl("vinyl_body", 0.1508, Z_REC - 0.0012, Z_REC - 0.0001, BLACK, n=180),
             ring("vinyl_edge", 0.1463, 0.1508, Z_REC, vinyl("vinyl_lead", False)),
             ring("vinyl_grooves", GROOVES["r_in"], GROOVES["r_out"], Z_REC, vinyl("vinyl_grooves", True), n=360, unrolled=True),
             ring("dead_wax", 0.0498, 0.0603, Z_REC, vinyl("dead_wax", False, REC / "etch.png"))]
    lab = ring("label", 0.0036, 0.05, Z_REC + 0.00005, printed("record_label", REC / "label.png", 0.6))
    uv = lab.data.uv_layers[0].data
    for loop in lab.data.loops:  # the label's own picture is 100 mm across
        co = lab.data.vertices[loop.vertex_index].co
        uv[loop.index].uv = ((co.x / 0.05 + 1) / 2, (co.y / 0.05 + 1) / 2)
    for o in parts + [lab]:
        o.parent = record

    # the tone arm: a pillar at the back right, a tube to a headshell, a counterweight; it turns about the pillar and lifts
    PIV, ARM_L = Vector((0.205, 0.095, 0.0)), 0.23
    to_c = math.atan2(-PIV.y, -PIV.x)
    yaw_for = lambda rad: to_c + math.acos((PIV.length ** 2 + ARM_L ** 2 - rad ** 2) / (2 * PIV.length * ARM_L))  # the arm's heading with the needle `rad` from the spindle
    Z_ARM = Z_REC + 0.022
    cyl("arm_board", 0.05, Z_DECK, Z_DECK + 0.0025, BLACK, at=(PIV.x, PIV.y), n=64)
    cyl("arm_pillar", 0.016, Z_DECK, Z_ARM - 0.006, METAL, at=(PIV.x, PIV.y), n=48)
    cyl("arm_base", 0.03, Z_DECK + 0.0025, Z_DECK + 0.008, METAL, at=(PIV.x, PIV.y), n=48)
    cyl("arm_collar", 0.019, Z_DECK + 0.008, Z_DECK + 0.013, BLACK, at=(PIV.x, PIV.y), n=48)
    # the anti-skating knob behind the pillar, and the cueing lever in front of it
    cyl("antiskate", 0.009, Z_DECK + 0.0025, Z_DECK + 0.016, BLACK, at=(PIV.x + 0.03, PIV.y + 0.03), n=32)
    cyl("antiskate_cap", 0.0062, Z_DECK + 0.016, Z_DECK + 0.0175, METAL, at=(PIV.x + 0.03, PIV.y + 0.03), n=32)
    box("cue_seat", (PIV.x + 0.014, PIV.y - 0.118, Z_DECK), (PIV.x + 0.04, PIV.y - 0.09, Z_DECK + 0.01), BLACK)
    cue = cyl("cue_lever", 0.0022, 0.0, 0.034, METAL, n=16)
    cue.location, cue.rotation_euler = (PIV.x + 0.027, PIV.y - 0.111, Z_DECK + 0.022), (math.radians(38), 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0048, location=(PIV.x + 0.027, PIV.y - 0.1215, Z_DECK + 0.0355))
    bpy.context.object.name = "cue_knob"
    bpy.context.object.data.materials.append(BLACK)
    bpy.ops.object.shade_smooth()
    arm = bpy.data.objects.new("arm", None)
    S.collection.objects.link(arm)
    arm.location = (PIV.x, PIV.y, Z_ARM)
    # XYZ: the lift is about the arm's own cross axis, then the arm is turned about the pillar. It was ZYX, which
    # lifts about the world's Y after the turn: the arm points back toward the spindle, so "up" took the needle
    # down into the record (human interventions 48: "the tone arm is still clipping into the record").
    arm.rotation_mode = "XYZ"

    def along_x(name, r, x0, x1, mat, z=0.0):
        o = cyl(name, r, x0, x1, mat, n=32)
        o.rotation_euler, o.location = (0, math.radians(90), 0), ((x0 + x1) / 2, 0, z)
        o.parent = arm
        return o

    along_x("arm_tube", 0.0042, -0.03, 0.205, METAL)
    along_x("arm_weight", 0.016, -0.075, -0.035, BLACK)
    along_x("arm_weight_ring", 0.0164, -0.0395, -0.0365, METAL)
    along_x("arm_weight_stub", 0.006, -0.082, -0.075, METAL)
    along_x("arm_sleeve", 0.0058, 0.186, 0.203, BLACK)
    cyl("arm_gimbal", 0.012, -0.008, 0.008, BLACK, n=32).parent = arm
    for nm, lo, hi, mt in (("headshell", (0.2, -0.011, -0.003), (0.25, 0.011, 0.002), BLACK), ("cartridge", (0.212, -0.008, -0.017), (0.243, 0.008, -0.003), plain("cartridge", (0.5, 0.08, 0.06), 0.4)),
                           ("finger_lift", (0.235, 0.011, -0.001), (0.241, 0.03, 0.001), METAL)):
        box(nm, lo, hi, mt).parent = arm
    tip = cyl("stylus", 0.0006, -0.022, -0.017, METAL, n=12)
    tip.location, tip.parent = (ARM_L, 0, -0.0195), arm
    R_REST = 0.186  # where the needle hangs when the arm is on its rest, clear of the platter
    rest_at = PIV + Vector((math.cos(yaw_for(R_REST)), math.sin(yaw_for(R_REST)), 0)) * 0.15
    # The cradle the arm lies in when it is off the record: a post with two prongs, tall enough that the arm
    # lies in it REST degrees up, its needle well clear of the platter's edge (human interventions 43: "79: tone arm
    # falls onto the record more when it should be lifted off to be removed").
    LIFT, REST = math.radians(float(KV.get("lift", 5.5))), math.radians(3.6)  # the needle 22 mm clear of the record; lying in the cradle, 14 mm
    z_rest = Z_ARM - 0.0042 + 0.15 * math.sin(REST)
    cyl("arm_rest", 0.0045, Z_DECK, z_rest - 0.002, BLACK, at=(rest_at.x, rest_at.y), n=24)
    cyl("arm_rest_foot", 0.011, Z_DECK, Z_DECK + 0.003, BLACK, at=(rest_at.x, rest_at.y), n=32)
    side_ = Vector((-math.sin(yaw_for(R_REST)), math.cos(yaw_for(R_REST)), 0)) * 0.0075
    box("arm_rest_seat", (rest_at.x - 0.011, rest_at.y - 0.011, z_rest - 0.003), (rest_at.x + 0.011, rest_at.y + 0.011, z_rest), BLACK)
    # The prong on the record's side is a low lip, the far one a tall stop: the arm swings in over the lip at its
    # lifted height and is lowered behind it. Both were 11 mm tall, and the arm, which swings 10 mm over the seat,
    # went through the near one (human interventions 54: "the tone arm clips its holder on the way there").
    near_sg = -1 if yaw_for(R_REST) > yaw_for(0.1) else 1  # the side the arm comes from
    for k_, sg in enumerate((-1, 1)):
        tall = 0.0035 if sg == near_sg else 0.011
        cyl(f"arm_rest_prong_{k_}", 0.0022, z_rest, z_rest + tall, BLACK, at=(rest_at.x + sg * side_.x, rest_at.y + sg * side_.y), n=16)
    clear_ = (Z_ARM + 0.15 * math.sin(LIFT) - 0.0042) - (z_rest + 0.0035)
    print(f"ARM the lifted arm passes {clear_ * 1000:.1f} mm over the cradle's near lip (prong {near_sg})", flush=True)
    assert clear_ > 0.001, "the lifted arm would go through the cradle's lip"

    def arm_key(f, rad, up):
        arm.rotation_euler = (0, -LIFT * up, yaw_for(rad))
        arm.keyframe_insert("rotation_euler", frame=f)

    def spin(f, deg):
        record.rotation_euler = (0, 0, -math.radians(deg))  # clockwise from above
        record.keyframe_insert("rotation_euler", frame=f)

    area("key", (0.5, -0.9, 2.2), (0, 0, TOP), 1.2, float(KV.get("key", 70)), (1.0, 0.95, 0.86))
    area("window", (-2.2, 0.2, 1.7), (0, 0, TOP), 1.4, float(KV.get("fill", 40)), (0.8, 0.88, 1.0))
    N = S.frame_end
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    RPM = 100 / 3
    if SHOT == "78":
        # The needle comes down in the run-out groove and rides it in to the closed ring: the groove that is drawn
        # in the dead wax (scripts/record_art.py: two and a half turns from the last of the music's grooves in to
        # the ring), the needle on it at every frame as the record turns under it. The ring is a little off centre,
        # so once there the arm sways once a turn.
        tip_az = lambda rad: math.atan2(PIV.y + ARM_L * math.sin(yaw_for(rad)), PIV.x + ARM_L * math.cos(yaw_for(rad)))  # where the needle is, round the spindle
        R0, R1, WINDS = GROOVES["r_in"], 0.0535, 2.5
        LAND, U0 = 9, 0.05  # the frame the needle is down on, and how far along the run-out groove
        base = lambda f: (f - 1) / 24 * RPM * 6
        rad_land = R0 - (R0 - R1) * U0
        deg0 = U0 * WINDS * 360 - math.degrees(tip_az(rad_land)) - base(LAND)
        for f in range(1, N + 1):
            spin(f, deg0 + base(f))
            u, rad = U0, rad_land
            if f > LAND:
                for _ in range(3):
                    u = U0 + (base(f) - base(LAND) + math.degrees(tip_az(rad) - tip_az(rad_land))) / (360 * WINDS)
                    rad = R0 - (R0 - R1) * min(u, 1.0)
            if u >= 1:
                rad += 0.0005 * math.sin(2 * math.pi * (f - 1) / 24 * RPM / 60)
            arm_key(f, rad, max(1 - (f - 1) / (LAND - 1), 0) ** 2)
        print(f"the needle is down on frame {LAND}, {rad_land * 1000:.1f} mm from the spindle, and in the closed ring from frame {next((f for f in range(LAND, N + 1) if U0 + (base(f) - base(LAND)) / (360 * WINDS) >= 1), None)}", flush=True)
        cam = camera((0.30, -0.62, TOP + 0.42), (0.03, -0.01, Z_REC), 40)
        move(cam, 1, (0.30, -0.62, TOP + 0.42), (0.03, -0.01, Z_REC))
        move(cam, N, (0.25, -0.52, TOP + 0.36), (0.03, -0.02, Z_REC))
    elif SHOT == "78a":
        # A macro, the record turning slowly under it: the camera comes down on the dead wax at the front of the
        # record as the word arrives there, and the track and the take follow it through the frame.
        VIEW_AZ = math.radians(float(KV.get("view_az", 236)))  # where on the record the camera looks: front left, clear of the cartridge
        WORD_AT, HOLD = float(KV.get("word_at", 6.0)), int(KV.get("hold", 30))  # degrees into the etching that sit there on frame HOLD
        SLOW, FAST = float(KV.get("slow", 0.3)), float(KV.get("rate", 1.3))  # degrees a frame: while the word is read, then for the track and the take

        def turned(f):
            if f <= HOLD + 12:
                return (f - HOLD) * SLOW
            return 12 * SLOW + (f - HOLD - 12) * FAST

        for f in range(1, N + 1):
            spin(f, 270 + WORD_AT - math.degrees(VIEW_AZ) + turned(f))
            arm_key(f, 0.0535, 0)
        out_ = Vector((math.cos(VIEW_AZ), math.sin(VIEW_AZ), 0))
        spot = out_ * 0.0568 + Vector((0, 0, Z_REC))
        cam = camera((0, -1, 1), spot, 85)
        move(cam, 1, spot + out_ * 0.3 + Vector((0, 0, 0.24)), spot - out_ * 0.03)
        move(cam, HOLD, spot + out_ * 0.1 + Vector((0, 0, 0.105)), spot)
        move(cam, N, spot + out_ * 0.092 + Vector((0, 0, 0.1)), spot)
    else:
        # shot 79: the record still turning, the arm lifts clear on the click, swings out over the record's edge
        # and is laid in its cradle, where it stays up off the deck
        click = next(s_["frame"] for s_ in TM["sounds"] if s_["id"] == "tone_arm") - SHOT_MAP["79"]["start_frame"] + 1
        print("the arm lifts on frame", click, flush=True)
        ease = lambda v: v * v * (3 - 2 * v)
        for f in range(1, N + 1):
            spin(f, (f - 1) / 24 * RPM * 6)
            t = (f - 1) / 24
            up = ease(min(max((f - click) / 8, 0), 1))
            out = ease(min(max((f - click - 8) / 24, 0), 1))
            rad = (0.0535 + 0.0005 * math.sin(2 * math.pi * t * RPM / 60) * (1 - up)) * (1 - out) + R_REST * out
            down = ease(min(max((f - click - 32) / 7, 0), 1))  # laid in the cradle
            arm_key(f, rad, up * (1 - (1 - REST / LIFT) * down))
        cam = camera((0.34, -0.5, TOP + 0.3), (0.09, 0.0, Z_REC + 0.01), 45)
        move(cam, 1, (0.34, -0.5, TOP + 0.3), (0.09, 0.0, Z_REC + 0.01))
        move(cam, N, (0.36, -0.53, TOP + 0.31), (0.1, 0.0, Z_REC + 0.012))

if SHOT in ("65", "67", "74", "75"):
    # ---- the gatefold on the table, its gutter across the view: the near panel carries the library's pocket and
    # card, the far panel (the lid) the printed world; out of it the world stands up as a pop-up (shots 65, 67) ----
    TOP, P, TH = 0.78, 0.315, 0.003
    G = ROOT / "assets/gen/code/gatefold"
    LAY = json.loads((G / "layers.json").read_text())
    WOOD = plain("table", (0.30, 0.17, 0.09), 0.45)
    box("table_top", (-1.2, -0.9, TOP - 0.04), (1.2, 0.9, TOP), WOOD)
    box("floor", (-6, -6, -0.02), (6, 6, 0), plain("floor", (0.22, 0.17, 0.13), 0.5))
    box("wall", (-6, 2.2, 0), (6, 2.3, 3.2), plain("wall", (0.50, 0.56, 0.50), 0.9, 0.1))
    CREAM = plain("board", (0.84, 0.80, 0.68), 0.7)

    def panel(name, top_mat, bottom_mat, flip_bottom, z0=0.0):
        """A sleeve panel lying at y 0..P, its top face one print and its underside another."""
        w = P / 2
        verts = [(-w, 0, z0), (w, 0, z0), (w, P, z0), (-w, P, z0), (-w, 0, z0 + TH), (w, 0, z0 + TH), (w, P, z0 + TH), (-w, P, z0 + TH)]
        faces = [(4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
        under = [(0, 1), (0, 0), (1, 0), (1, 1)] if flip_bottom else [(0, 0), (0, 1), (1, 1), (1, 0)]
        ob = wc.mesh_object(name, verts, faces, [(0, 0), (1, 0), (1, 1), (0, 1)] + under + [(0, 0), (1, 0), (1, 1), (0, 1)] * 4, top_mat)
        ob.data.materials.append(bottom_mat)
        ob.data.materials.append(CREAM)
        for pi, mi in enumerate((0, 1, 2, 2, 2, 2)):
            ob.data.polygons[pi].material_index = mi
        return ob

    near = panel("panel_near", printed("inner_near", G / "inner_near.png", 0.75), CREAM, False)
    near.location = (0, -P, TOP)
    lid = panel("panel_lid", printed("inner_far", G / "inner_far.png", 0.6), printed("album_front", ART / "album_front.png", 0.5), True, z0=-TH)
    lid.location = (0, 0, TOP + TH)  # hinged along the near panel's top edge: shut, it lies on the near panel, its front up

    def lid_at(f, a):  # a: 0 shut on the near panel, 180 open and flat
        lid.rotation_euler = (math.radians(180 - a), 0, 0)
        lid.keyframe_insert("rotation_euler", frame=f)

    PS = 0.30  # the picture's width as the pop-up stands

    def sheet(name, path, x0, x1, top, bottom, y, parent=None, size=PS, x_shift=0.0, raise_=None):
        """A cut sheet of the pop-up: it lies flat on its panel, pointing away from the camera, and stands on its
        foot line. Its picture is its light, a little, so the print's colours hold in the room's light."""
        m = plain("sheet_" + name, (1, 1, 1), 0.8, 0.1)
        nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = bpy.data.images.load(str(path), check_existing=True), "CLIP"
        b = nt.nodes["Principled BSDF"]
        for sock in ("Base Color", "Emission Color"):
            nt.links.new(t.outputs["Color"], b.inputs[sock])
        b.inputs["Emission Strength"].default_value = float(KV.get("glow", 0.3))
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        w, h = (x1 - x0) * size, (bottom - top) * size
        ob = wc.grid_plane(name, w, h, 2, 2, m)
        up = (1 - bottom) * size if raise_ is None else raise_
        for v in ob.data.vertices:
            v.co.y += up
        ob.location = (((x0 + x1) / 2 - 0.5) * size + x_shift, y, 0.0004 if parent else TOP + TH + 0.0004)
        if parent:
            ob.parent = parent
        return ob

    def stand(ob, f0, f1, lean=90.0):
        """Up off the print between frames f0 and f1, a little past upright and back. Until it lifts it is part of
        the print under it, and not there as a sheet."""
        for f, hid in ((1, True), (f0, False)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)
        for f in range(f0, f1 + 1):
            u = min(max((f - f0 + 1) / (f1 - f0 + 1), 0), 1) - 1
            e = 1 + 2.70158 * u ** 3 + 1.70158 * u ** 2
            ob.rotation_euler = (math.radians(lean * e), 0, 0)
            ob.scale = (1, 0.25 + 0.75 * min(e, 1.0), 1)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)

    N = S.frame_end
    CUT = ROOT / "assets/gen/cutouts"
    if SHOT in ("65", "67"):
        L = LAY["layers"]
        # the world stands on the panel it is printed on (the lid), sheet behind sheet from the gutter back; the
        # near panel keeps the library's pocket and card in view, and the Author stands at its edge
        order = [("backdrop", 0.275), ("valley", 0.225), ("hill", 0.175), ("tower", 0.15), ("grass", 0.075), ("orb", 0.062), ("lectern", 0.05)]
        sheets = {n_: sheet(n_, G / f"{n_}.png", L[n_]["x0"], L[n_]["x1"], L[n_]["top"], L[n_]["bottom"], y_, parent=lid) for n_, y_ in order}
        figs = []
        cast = [("founder", "fig_founder_arms_bare", 0.085, 0.0, 0.03, lid)] + [(f"engineer_{k}", "fig_engineer_shout_bare", 0.07, x_k, 0.02, lid) for k, x_k in enumerate((-0.09, -0.048, 0.048, 0.09))]
        cast += [("author", KV.get("author", "fig_author_bare"), 0.06, -0.125, -0.05, None)]
        for nm, pic, tall, x_, y_, par in cast:
            img = bpy.data.images.load(str(CUT / f"{pic}.png"), check_existing=True)
            ob = sheet(nm, CUT / f"{pic}.png", 0, 1, 0, 1, y_, parent=par, size=tall, raise_=0.0)
            for v in ob.data.vertices:  # the sheet was made square to its height: give it the cut-out's own width
                v.co.x *= img.size[0] / img.size[1]
            ob.location.x = x_
            figs.append(ob)
        if SHOT == "65":
            def lid_angle(f):  # the lid swings up and over, lands, and lifts once more a little before it lies still
                u = min((f - 1) / 19, 1.0)
                return 180 * (1 - (1 - u) ** 3) - (abs(5.0 * math.sin((f - 20) / 4 * math.pi)) * max(1 - (f - 20) / 8, 0) if f > 20 else 0)

            for f in range(1, N + 1):
                lid_at(f, lid_angle(f))
            for k, (n_, _) in enumerate(order):
                stand(sheets[n_], 9 + 2 * k, 21 + 2 * k)
            for k, ob in enumerate(figs):
                stand(ob, 28 + 2 * k, 38 + 2 * k)
            cam = camera((0, -1, 1), (0, 0, TOP), 35)
            move(cam, 1, (0.03, -0.86, TOP + 0.36), (0.0, 0.02, TOP + 0.08))
            move(cam, N, (0.0, -0.58, TOP + 0.23), (0.0, 0.15, TOP + 0.085))
        else:
            lid_at(1, 180)
            for ob in list(sheets.values()) + figs:
                ob.rotation_euler = (math.radians(90), 0, 0)
            cam = camera((0, -1, 1), (0, 0, TOP), 60)
            move(cam, 1, (-0.36, -0.50, TOP + 0.10), (-0.10, -0.03, TOP + 0.05))
            move(cam, N, (-0.33, -0.46, TOP + 0.09), (-0.105, -0.035, TOP + 0.045))
        area("key", (0.5, -1.3, 2.3), (0, 0, TOP), 1.6, float(KV.get("key", 90)), (1.0, 0.95, 0.86))
        area("window", (-2.2, -0.4, 1.8), (0, 0, TOP), 1.4, float(KV.get("fill", 40)), (0.8, 0.88, 1.0))
    else:
        # shots 74 (its last part) and 75: the world is print again. The camera starts square over the printed
        # panel, on the very frame the pull-back out of the world ends on, lifts to show the sleeve lying open, and
        # comes down on the card as the edit frames it (layers.json card_frame); in 75 the light goes down.
        lid_at(1, 180)
        CF = LAY["card_frame"]
        LENS = 50.0
        over = lambda x, y, width: (Vector((x, y, TOP + TH + width * LENS / 36)), Vector((x, y, TOP + TH)))
        p0, a0 = over(0.0, P / 2, P * 35 / float(KV.get("world_lens", 37)))  # the move's frame is the cover's on a 37 mm lens
        p1, a1 = over(CF["centre_x_m"], -CF["centre_from_gutter_m"], CF["width_m"])
        key_l = area("key", (0.5, -1.3, 2.3), (0, 0, TOP), 1.6, float(KV.get("key", 90)), (1.0, 0.95, 0.86))
        fill_l = area("window", (-2.2, -0.4, 1.8), (0, 0, TOP), 1.4, float(KV.get("fill", 40)), (0.8, 0.88, 1.0))
        cam = camera(p0, a0, LENS)
        if SHOT == "74":
            LAND, STILL = N - int(KV.get("hold", 36)), int(KV.get("still", 16))  # still: frames held square over the print, for the dissolve out of the world (scripts/pullback.py)
            for f in range(1, N + 1):
                u = min(max((f - 1 - STILL) / (LAND - 1 - STILL), 0.0), 1.0)
                e = u * u * (3 - 2 * u)
                lift = math.sin(math.pi * e) ** 1.5  # up and back in the middle of the move, to see the sleeve as an object
                pos = p0.lerp(p1, e) + Vector((0.0, -0.42 * lift, 0.5 * lift))
                move(cam, f, pos, a0.lerp(a1, e) + Vector((0, 0.0005, 0)))
        else:
            move(cam, 1, p1, a1 + Vector((0, 0.0005, 0)))
            for f, k_ in ((1, 1.0), (N, float(KV.get("dim", 0.25)))):  # the edit's own grade takes it the rest of the way (config/look.json)
                for L_, base in ((key_l, float(KV.get("key", 90))), (fill_l, float(KV.get("fill", 40)))):
                    L_.data.energy = base * k_
                    L_.data.keyframe_insert("energy", frame=f)

eevee()
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / f"renders/m4/objects_shot{SHOT}.blend"))
wc.render(MODE, KV, OUT, KV.get("tag", f"s{SHOT}"))
