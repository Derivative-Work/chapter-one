"""M2 look test: the lectern with one pop-up, in the tower library, painted with Brushstroke Tools.

The brief's method on one small set: a scripted blockout (a round room, a lectern, an open book), a generated painting
projected onto the room from a projector camera (UV Project, applied), brushstrokes on top (Blender Studio's
Brushstroke Tools 1.2.3, surface fill, colour from the projected painting or one colour per part), and a pop-up: the
crystal on its plinth as a flat cut-paper card that unfolds off the page on a scripted fold, with a paper fan behind
it. No hand-built geometry-node trees; no figure in this test. Seeds from config/seeds.json (m2_lectern).

Usage: blender -b --python blender/m2_lectern.py -- <mode> [key=value ...]
  mode: build   save renders/m2/lectern.blend only
        still   render frames=1,64,127 (comma list) to renders/m2/lectern/<tag>_f####.png
        anim    render every step-th frame to renders/m2/lectern/<tag>/####.png
  keys: res=1920x1080 spp=96 tag=final strokes=1 frames=… step=1 engine=CYCLES device=GPU
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brush_flow  # noqa: E402  (flow lines from a painting's edges)

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:]
MODE = ARGS[0]
KV = dict(a.split("=", 1) for a in ARGS[1:])
W, H = (int(v) for v in KV.get("res", "1920x1080").split("x"))
SPP, TAG, STROKES = int(KV.get("spp", 96)), KV.get("tag", "final"), KV.get("strokes", "1") == "1"
SEED = json.load(open(ROOT / "config/seeds.json"))["m2_lectern"]
PAINTING = ROOT / "assets/gen/stills/set_library/set_library_s1110.png"  # proposed take, in the cover's style
CARD = ROOT / "assets/gen/cutouts/popup_crystal_tight.png"  # popup_crystal_s1109, cut out, edge pulled in 3 px
FPS, N_FRAMES = 24, 127  # shot 10 is 5.29 s
FOLD = (20, 96)  # the pop-up unfolds over one bar (3.2 s)
HW_ROOM, Y_BACK, Y_FRONT, H_ROOM = 3.05, 2.2, -6.0, 5.5  # a square room sized to the painting's perspective

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.brushstroke_tools")
S = bpy.context.scene
S.render.fps, S.frame_start, S.frame_end = FPS, 1, N_FRAMES


def activate(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def flat_mat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def image_mat(name, img, alpha=False, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    return m


def box(name, size, loc, mat, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=3)
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


CULL = []  # stroke layers to cull to the shot camera, once it exists


def strokes(ob, colour=None, image=None, density=20.0, length=0.3, width=0.05, seed=0, flow=None, smooth=10, cull=False):
    """Surface fill on ob: colour from an image through ob's UVs, or one colour. flow: polylines in world space the
    strokes run along (an artist's strokes follow the form and the drawn lines; without flow they scatter)."""
    if not STROKES:
        return None
    activate(ob)
    assert bpy.ops.brushstroke_tools.new_brushstrokes(method="SURFACE_FILL") == {"FINISHED"}, ob.name
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bs = bpy.data.objects[f"{ob.name} - Brushstrokes"]
    i = bs.modifiers["Brushstrokes"].properties.inputs
    i.Socket_7.value, i.Socket_11.value, i.Socket_13.value = density, length, width
    i.Socket_9.value = SEED + seed
    if image:
        i.Socket_59.value = "Texture"
        i.Socket_57.value = image
    else:
        i.Socket_59.value = "Single"
        i.Socket_58.value = (*colour, 1)
    if flow:
        fl = bpy.data.objects[f"{ob.name} - Brushstrokes-FLOW"]
        inv_f = fl.matrix_world.inverted()
        brush_flow.add_to_flow_object(fl, [[tuple(inv_f @ Vector(p)) for p in line] for line in flow])
        i.Socket_4.value = smooth
    if cull:
        CULL.append(i)
    return bs


def grain(ob, axis, n=5):
    """Straight flow lines along one local axis on every face of a box that contains it: wood grain, lines of a page."""
    bb = [Vector(c) for c in ob.bound_box]
    lo, hi = Vector(map(min, zip(*bb))), Vector(map(max, zip(*bb)))
    a = "xyz".index(axis)
    lines = []
    for b in range(3):
        if b == a:
            continue
        c = 3 - a - b
        for side in (lo[c], hi[c]):
            for k in range(n):
                t = lo[b] + (hi[b] - lo[b]) * (k + 0.5) / n
                pts = []
                for j in range(6):
                    v = Vector((0, 0, 0))
                    v[a], v[b], v[c] = lo[a] + (hi[a] - lo[a]) * j / 5, t, side
                    pts.append(tuple(ob.matrix_world @ v))
                lines.append(pts)
    return lines


# ---- the room: a blockout the painting is projected onto ----
img = bpy.data.images.load(str(PAINTING))
room_mat = image_mat("room_painting", img, emit=0.0)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, (Y_BACK + Y_FRONT) / 2, H_ROOM / 2))
room = bpy.context.object
room.name = "room"
room.scale = (2 * HW_ROOM, Y_BACK - Y_FRONT, H_ROOM)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.flip_normals()
bpy.ops.mesh.subdivide(number_cuts=24)
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode="OBJECT")
room.data.materials.append(room_mat)
for l in list(room.data.uv_layers):
    room.data.uv_layers.remove(l)
room.data.uv_layers.new(name="proj")
bpy.ops.object.camera_add(location=(0, -4.2, 1.7), rotation=(math.radians(88), 0, 0))
proj = bpy.context.object
proj.name = "projector"
proj.data.lens, proj.data.sensor_width = 17, 36
# Projection by hand (the UV Project modifier's framing didn't match the camera): each face corner's UV is where the
# projector sees it. u, v = 0.5 + (x, y * aspect) / -z * lens / sensor width, in the projector's space.
inv, k, asp = proj.matrix_world.inverted(), proj.data.lens / proj.data.sensor_width, img.size[0] / img.size[1]
uv = room.data.uv_layers["proj"].data
for loop in room.data.loops:
    c = inv @ (room.matrix_world @ room.data.vertices[loop.vertex_index].co)
    z = min(c.z, -0.05)  # corners behind the projector are pushed in front of it; no shot looks back there
    uv[loop.index].uv = (0.5 + c.x / -z * k, 0.5 + c.y / -z * k * asp)
room.data.uv_layers.active = room.data.uv_layers["proj"]
room.data.uv_layers["proj"].active_render = True
# The strokes follow the painting's own lines: streamlines along its edges, cast from the projector onto the room.
bpy.context.view_layer.update()
import numpy as np  # noqa: E402
_px = np.zeros(img.size[0] * img.size[1] * 4, np.float32)
img.pixels.foreach_get(_px)
_rgb = _px.reshape(img.size[1], img.size[0], 4)[::-1, :, :3]
_small = _rgb[::2, ::2]  # half size is enough for the edge field
room_flow, r_inv, origin = [], room.matrix_world.inverted(), proj.matrix_world.translation
for line in brush_flow.streamlines(_small, spacing=10, sigma=3):
    pts = []
    for u, v in line:
        d = proj.matrix_world.to_3x3() @ Vector(((u - 0.5) / k, (v - 0.5) / (k * asp), -1.0))
        hit, loc, _n, _i = room.ray_cast(r_inv @ origin, (r_inv.to_3x3() @ d).normalized())
        if not hit:
            break
        pts.append(tuple(room.matrix_world @ loc))
    if len(pts) >= 4:
        room_flow.append(pts)
print("room flow lines", len(room_flow))
# Only the part of the room the shot can see carries strokes, on a finer copy of those faces (cells of about 6 cm, fine
# enough to carry the flow of a shelf edge). The whole room at this density does not fit in RAM.
CAM_PATH, AIM, LENS = ((1.15, -3.7, 1.9), (0.5, -2.2, 1.7)), Vector((0, 0, 1.36)), 32
half = math.atan(math.hypot(18, 18 * 9 / 16) / LENS) + math.radians(5)
bpy.ops.object.select_all(action="DESELECT")
activate(room)
bpy.ops.object.duplicate()
seen = bpy.context.object
seen.name = "room_seen"
import bmesh  # noqa: E402
bm = bmesh.new()
bm.from_mesh(seen.data)
drop = [f for f in bm.faces if not any((seen.matrix_world @ f.calc_center_median() - Vector(c)).angle(AIM - Vector(c)) < half for c in CAM_PATH)]
bmesh.ops.delete(bm, geom=drop, context="FACES")
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
bm.to_mesh(seen.data)
bm.free()
print("room_seen faces", len(seen.data.polygons))
room_bs = strokes(seen, image=img, density=float(KV.get("dens", 70)), length=0.11, width=0.024, seed=0, flow=room_flow, smooth=3)
seen.hide_render = True  # the room itself shows between strokes; this copy only carries them
# The room is closed, so the world's fill can't reach inside it. The painting carries its own light: the room and its
# strokes cast no shadows and are invisible to diffuse rays, so every surface sees the flat white world through them.
for o in (room, room_bs):
    if o:
        o.visible_shadow = o.visible_diffuse = False

def tex(name, rgb, vary=0.22, grain=0.0, seed=0, n=256):
    """A small colour map for the strokes to sample: the colour with soft blotches (vary) and streaks along u (grain),
    so neighbouring strokes differ the way mixed paint does."""
    import numpy as np
    rng = np.random.default_rng(SEED + 100 + seed)
    def blur(a, k):
        for ax in (0, 1):
            a = sum(np.roll(a, d, ax) for d in range(-k, k + 1)) / (2 * k + 1)
        return a
    v = blur(rng.standard_normal((n, n)), 10)
    v = v / (abs(v).max() + 1e-9)
    g = blur(np.repeat(rng.standard_normal((n, 1)), n, 1), 1)
    g = g / (abs(g).max() + 1e-9)
    f = 1 + vary * v + grain * g
    px = np.ones((n, n, 4), np.float32)
    warm = np.array([1.06, 1.0, 0.9]) ** v[..., None]  # lighter blotches lean warm, darker ones cool
    px[..., :3] = np.clip(np.array(rgb) * f[..., None] * warm, 0, 1)
    im = bpy.data.images.new(name, n, n)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


# ---- the lectern and the book ----
wood, wood_dark = flat_mat("wood", (0.33, 0.17, 0.07)), flat_mat("wood_dark", (0.17, 0.08, 0.04))
page, cover, ribbon = flat_mat("page", (0.82, 0.74, 0.56)), flat_mat("cover", (0.30, 0.06, 0.05)), flat_mat("ribbon", (0.62, 0.05, 0.04))
TILT = math.radians(24)
lectern = bpy.data.objects.new("lectern", None)
S.collection.objects.link(lectern)
base = box("lectern_base", (0.62, 0.5, 0.08), (0, 0, 0.04), wood_dark, parent=lectern)
post = box("lectern_post", (0.34, 0.26, 0.98), (0, 0.02, 0.57), wood, parent=lectern)
top = box("lectern_top", (0.92, 0.62, 0.05), (0, -0.02, 1.12), wood_dark, rot=(TILT, 0, 0), parent=lectern)
lip = box("lectern_lip", (0.92, 0.04, 0.06), (0, -0.30, 1.01), wood, rot=(TILT, 0, 0), parent=lectern)
# the book lies on the slanted top: a frame tilted with it, origin on the spine at the book's lower edge
book = bpy.data.objects.new("book", None)
S.collection.objects.link(book)
book.location, book.rotation_euler = (0, -0.03, 1.155), (TILT, 0, 0)
bpy.context.view_layer.update()
box("book_cover", (0.80, 0.52, 0.02), book.matrix_world @ Vector((0, 0, 0.0)), cover, rot=(TILT, 0, 0), parent=book)
pl = box("book_pages_l", (0.37, 0.48, 0.045), book.matrix_world @ Vector((-0.19, 0, 0.032)), page, rot=(TILT, 0, 0), parent=book)
pr = box("book_pages_r", (0.37, 0.48, 0.045), book.matrix_world @ Vector((0.19, 0, 0.032)), page, rot=(TILT, 0, 0), parent=book)
rb = box("book_ribbon", (0.03, 0.30, 0.004), book.matrix_world @ Vector((0.02, -0.33, 0.045)), ribbon, rot=(TILT, 0, 0), parent=book)
for k, (ob, col, d, ln, wd, gr) in enumerate(((base, (0.17, 0.08, 0.04), 80, 0.10, 0.028, 0.25), (post, (0.36, 0.18, 0.07), 80, 0.13, 0.028, 0.3),
                                             (top, (0.22, 0.10, 0.045), 80, 0.10, 0.028, 0.25), (lip, (0.36, 0.18, 0.07), 100, 0.07, 0.02, 0.2),
                                             (pl, (0.86, 0.77, 0.56), 110, 0.07, 0.022, 0.0), (pr, (0.86, 0.77, 0.56), 110, 0.07, 0.022, 0.0))):
    strokes(ob, image=tex(f"paint_{ob.name}", col, vary=0.12 if gr == 0 else 0.3, grain=gr, seed=k), density=d, length=ln, width=wd, seed=10 + k,
            flow=grain(ob, "z" if ob is post else "x"), smooth=4)

# ---- the pop-up: a fan of paper behind, the crystal card in front, both hinged on the page ----
card_img = bpy.data.images.load(str(CARD))
cw = 0.27
ch = cw * card_img.size[1] / card_img.size[0]


def hinged_card(name, width, height, y, mat, f0, f1, angle_up, round_top=False, lift=0.0):
    """A card lying flat on the page (pointing up the page), hinged at its foot at book-local y; it rises to angle_up."""
    hinge = bpy.data.objects.new(name + "_hinge", None)
    S.collection.objects.link(hinge)
    hinge.parent = book
    hinge.location = (0, y, 0.058 + lift)
    if round_top:  # a half disc standing on its straight edge
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=width / 2, fill_type="TRIFAN")
        c = bpy.context.object
        for v in c.data.vertices:
            v.co.y = max(v.co.y, 0.0) * (height / (width / 2))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.smart_project()
        bpy.ops.object.mode_set(mode="OBJECT")
    else:
        bpy.ops.mesh.primitive_plane_add(size=1)
        c = bpy.context.object
        c.data.vertices[0].co, c.data.vertices[1].co = (-width / 2, 0, 0), (width / 2, 0, 0)
        c.data.vertices[2].co, c.data.vertices[3].co = (-width / 2, height, 0), (width / 2, height, 0)
    c.name = name
    c.data.materials.append(mat)
    c.parent = hinge
    for f, a in ((1, 0.0), (f0, 0.0), (f1, angle_up)):
        hinge.rotation_euler = (a, 0, 0)
        hinge.keyframe_insert("rotation_euler", frame=f)
    for fc in hinge.animation_data.action.layers[0].strips[0].channelbag(hinge.animation_data.action_slot).fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = "BACK", "EASE_OUT"
            kp.back = 1.2
    return c


UP = math.radians(90) - TILT  # upright in the world: the page is tilted by TILT
fan_mat = flat_mat("fan_paper", (0.16, 0.13, 0.36))
# The crystal stands up first and the fan follows behind it. The crystal's hinge is in front of the fan's and its
# angle is always the steeper of the two, so the cards never pass through each other; folded, the crystal lies on top.
fan = hinged_card("popup_fan", 0.46, 0.24, 0.0, fan_mat, FOLD[0] + 24, FOLD[1], UP - math.radians(8), round_top=True)
strokes(fan, image=tex("paint_fan", (0.18, 0.15, 0.42), vary=0.35, grain=0.35, seed=30), density=130, length=0.06, width=0.018, seed=30,
        flow=[[tuple(fan.matrix_world @ Vector((0.23 * r / 5 * math.cos(a), 0.24 * r / 5 * math.sin(a), 0))) for r in range(1, 6)]
              for a in [math.radians(8 + 164 * j / 11) for j in range(12)]], smooth=4)  # pleats: strokes run out from the hinge
card_mat = image_mat("popup_card", card_img, alpha=True, emit=0.3)
card = hinged_card("popup_crystal", cw, ch, -0.12, card_mat, FOLD[0], FOLD[0] + 46, UP, lift=0.014)
# The card's own strokes: a mesh cut to the illustration's outline carries them, coloured from the illustration (pushed
# toward gold, since the lights bleach it) and flowing along its drawn edges: round the orb's rim, along the plinth.
if STROKES:
    cpx = np.zeros(card_img.size[0] * card_img.size[1] * 4, np.float32)
    card_img.pixels.foreach_get(cpx)
    cpx = cpx.reshape(card_img.size[1], card_img.size[0], 4)  # row 0 at the bottom
    rgb, al = cpx[..., :3], cpx[..., 3]
    mean = rgb.mean(-1, keepdims=True)
    gold = np.clip((mean + (rgb - mean) * 1.9) * np.array([1.0, 0.84, 0.52]) * 0.92, 0, 1)
    orb = np.clip((np.linspace(0, 1, rgb.shape[0])[:, None, None] - 0.36) / 0.06, 0, 1)  # the orb is the card's upper part
    gold = gold * orb + np.clip(rgb * 0.82, 0, 1) * (1 - orb)  # the plinth stays stone
    gpx = np.concatenate([gold, np.ones_like(al)[..., None]], -1).astype(np.float32)
    gimg = bpy.data.images.new("crystal_paint", card_img.size[0], card_img.size[1])
    gimg.pixels.foreach_set(gpx.ravel())
    gimg.pack()
    nx = 56
    ny = int(nx * ch / cw)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new(((ix / nx - 0.5) * cw, iy / ny * ch, 0.0015)) for ix in range(nx + 1)] for iy in range(ny + 1)]
    for iy in range(ny):
        for ix in range(nx):
            ax, ay = int((ix + 0.5) / nx * card_img.size[0]), int((iy + 0.5) / ny * card_img.size[1])
            if al[ay, ax] < 0.6:
                continue
            f = bm.faces.new((vs[iy][ix], vs[iy][ix + 1], vs[iy + 1][ix + 1], vs[iy + 1][ix]))
            for lp, (ux, uy) in zip(f.loops, ((ix, iy), (ix + 1, iy), (ix + 1, iy + 1), (ix, iy + 1))):
                lp[uvl].uv = (ux / nx, uy / ny)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    cme = bpy.data.meshes.new("popup_crystal_paint")
    bm.to_mesh(cme)
    bm.free()
    cpaint = bpy.data.objects.new("popup_crystal_paint", cme)
    S.collection.objects.link(cpaint)
    cpaint.parent = card.parent
    cme.materials.append(card_mat)
    bpy.context.view_layer.update()
    comp = gold * al[..., None] + 0.5 * (1 - al[..., None])  # on mid grey, so the outline is an edge too
    cflow = [[tuple(cpaint.matrix_world @ Vector(((u - 0.5) * cw, v * ch, 0.0015))) for u, v in line]
             for line in brush_flow.streamlines(comp[::-1][::2, ::2], spacing=8, sigma=3)]
    print("crystal flow lines", len(cflow))
    strokes(cpaint, image=gimg, density=420, length=0.028, width=0.007, seed=31, flow=cflow, smooth=3)
    cpaint.hide_render = True
# the crystal's glow, switched on as the card stands up
bpy.ops.object.light_add(type="POINT", location=(0, 0, 0))
glow = bpy.context.object
glow.name = "crystal_glow"
glow.parent = card
glow.location = (0, ch * 0.62, 0.22)
glow.data.color, glow.data.shadow_soft_size = (1.0, 0.78, 0.42), 0.12
for f, e in ((1, 0.0), (FOLD[0] + 20, 0.0), (FOLD[0] + 56, 7.0)):
    glow.data.energy = e
    glow.data.keyframe_insert("energy", frame=f)

# ---- light: the painting carries its own; the world is a flat fill, the lamp warms the lectern ----
S.world = bpy.data.worlds.new("fill")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1.0, 0.96, 0.9, 1)
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
bpy.ops.object.light_add(type="SPOT", location=(0.15, 0.3, 4.0))  # where the painted lamp hangs
lamp = bpy.context.object
lamp.data.energy, lamp.data.spot_size, lamp.data.color = 900, math.radians(50), (1.0, 0.70, 0.34)
lamp.data.spot_blend, lamp.data.shadow_soft_size = 0.6, 0.25
lamp.rotation_euler = (math.radians(4), 0, 0)
bpy.ops.object.light_add(type="AREA", location=(-2.7, 1.2, 2.9))  # dusk from the painted window, on the lectern's left
dusk = bpy.context.object
dusk.name = "dusk"
dusk.data.energy, dusk.data.size, dusk.data.color = 45, 1.4, (0.36, 0.42, 1.0)
tk = dusk.constraints.new("TRACK_TO")

# ---- camera: a slow eased push toward the book ----
bpy.ops.object.empty_add(location=(0, 0, 1.36))
aim = bpy.context.object
aim.name = "aim"
tk.target, tk.track_axis, tk.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam_shot10"
cam.data.lens = LENS
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
for f, loc in ((1, CAM_PATH[0]), (N_FRAMES, CAM_PATH[1])):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)
S.camera = cam

# ---- render ----
S.render.engine = KV.get("engine", "CYCLES")
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.view_settings.view_transform = "Standard"
if S.render.engine == "CYCLES":
    S.cycles.samples, S.cycles.use_denoising = SPP, True
    S.cycles.transparent_max_bounces = 64  # the strokes are alpha cards (the add-on's render setup suggests 256)
    S.cycles.max_bounces = 4
    if KV.get("device", "GPU") == "GPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        S.cycles.device = "GPU"
S.cycles.seed = SEED
out = ROOT / "renders/m2/lectern"
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m2/lectern.blend"))
n_bs = sum(1 for o in bpy.data.objects if o.name.endswith("Brushstrokes"))
print(f"built: {len(bpy.data.objects)} objects, {n_bs} brushstroke layers")
if MODE == "still":
    for f in (int(x) for x in KV.get("frames", f"1,64,{N_FRAMES}").split(",")):
        S.frame_set(f)
        S.render.filepath = str(out / f"{TAG}_f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", S.render.filepath)
elif MODE == "anim":
    S.frame_step = int(KV.get("step", 1))
    S.render.filepath = str(out / TAG / "")
    bpy.ops.render.render(animation=True)
