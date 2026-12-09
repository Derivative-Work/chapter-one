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

ROOT = Path(__file__).resolve().parents[1]
ARGS = sys.argv[sys.argv.index("--") + 1:]
MODE = ARGS[0]
KV = dict(a.split("=", 1) for a in ARGS[1:])
W, H = (int(v) for v in KV.get("res", "1920x1080").split("x"))
SPP, TAG, STROKES = int(KV.get("spp", 96)), KV.get("tag", "final"), KV.get("strokes", "1") == "1"
SEED = json.load(open(ROOT / "config/seeds.json"))["m2_lectern"]
PAINTING = ROOT / "assets/gen/stills/lt_library/lt_library_s1109.png"
CARD = ROOT / "assets/gen/cutouts/lt_popup_crystal.png"
FPS, N_FRAMES = 24, 127  # shot 10 is 5.29 s
FOLD = (20, 96)  # the pop-up unfolds over one bar (3.2 s)
R_ROOM, H_ROOM = 4.6, 5.2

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


def strokes(ob, colour=None, image=None, density=20.0, length=0.3, width=0.05, seed=0):
    """Surface fill on ob: colour from an image through ob's UVs, or one colour."""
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
    return bs


# ---- the room: a blockout the painting is projected onto ----
img = bpy.data.images.load(str(PAINTING))
room_mat = image_mat("room_painting", img, emit=0.0)
bpy.ops.mesh.primitive_cylinder_add(radius=R_ROOM, depth=H_ROOM, vertices=96, location=(0, 0, H_ROOM / 2), end_fill_type="NGON")
room = bpy.context.object
room.name = "room"
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.flip_normals()
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.mesh.subdivide(number_cuts=6)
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
room_bs = strokes(room, image=img, density=42.0, length=0.15, width=0.042, seed=0)
# The room is closed, so the world's fill can't reach inside it. The painting carries its own light: the room and its
# strokes cast no shadows and are invisible to diffuse rays, so every surface sees the flat white world through them.
for o in (room, room_bs):
    if o:
        o.visible_shadow = o.visible_diffuse = False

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
for k, (ob, col, d, ln, wd) in enumerate(((base, (0.17, 0.08, 0.04), 70, 0.10, 0.03), (post, (0.33, 0.17, 0.07), 70, 0.12, 0.03),
                                         (top, (0.19, 0.09, 0.045), 70, 0.10, 0.03), (lip, (0.33, 0.17, 0.07), 90, 0.07, 0.02),
                                         (pl, (0.82, 0.74, 0.56), 90, 0.08, 0.025), (pr, (0.82, 0.74, 0.56), 90, 0.08, 0.025))):
    strokes(ob, colour=col, density=d, length=ln, width=wd, seed=10 + k)

# ---- the pop-up: a fan of paper behind, the crystal card in front, both hinged on the page ----
card_img = bpy.data.images.load(str(CARD))
cw = 0.27
ch = cw * card_img.size[1] / card_img.size[0]


def hinged_card(name, width, height, y, mat, f0, f1, angle_up, round_top=False):
    """A card lying flat on the page (pointing up the page), hinged at its foot at book-local y; it rises to angle_up."""
    hinge = bpy.data.objects.new(name + "_hinge", None)
    S.collection.objects.link(hinge)
    hinge.parent = book
    hinge.location = (0, y, 0.058)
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
fan = hinged_card("popup_fan", 0.46, 0.24, 0.0, fan_mat, FOLD[0], FOLD[1] - 14, UP - math.radians(8), round_top=True)
strokes(fan, colour=(0.16, 0.13, 0.36), density=110, length=0.07, width=0.02, seed=30)
card_mat = image_mat("popup_card", card_img, alpha=True, emit=0.12)
card = hinged_card("popup_crystal", cw, ch, -0.12, card_mat, FOLD[0] + 10, FOLD[1], UP)
# the crystal's glow, switched on as the card stands up
bpy.ops.object.light_add(type="POINT", location=(0, 0, 0))
glow = bpy.context.object
glow.name = "crystal_glow"
glow.parent = card
glow.location = (0, ch * 0.62, 0.22)
glow.data.color, glow.data.shadow_soft_size = (1.0, 0.78, 0.42), 0.12
for f, e in ((1, 0.0), (FOLD[0] + 30, 0.0), (FOLD[1] + 6, 2.5)):
    glow.data.energy = e
    glow.data.keyframe_insert("energy", frame=f)

# ---- light: the painting carries its own; the world is a flat fill, the lamp warms the lectern ----
S.world = bpy.data.worlds.new("fill")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1.0, 0.96, 0.9, 1)
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.72
bpy.ops.object.light_add(type="AREA", location=(0.2, -0.6, 3.6))
lamp = bpy.context.object
lamp.data.energy, lamp.data.size, lamp.data.color = 14, 1.2, (1.0, 0.72, 0.36)
lamp.rotation_euler = (math.radians(8), 0, 0)

# ---- camera: a slow eased push toward the book ----
bpy.ops.object.empty_add(location=(0, 0, 1.36))
aim = bpy.context.object
aim.name = "aim"
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam_shot10"
cam.data.lens = 38
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
for f, loc in ((1, (0.75, -3.3, 1.82)), (N_FRAMES, (0.38, -1.95, 1.66))):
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
