"""Shared by the M4 set scripts: materials, Brushstroke Tools layers with flow, colour maps, render setup.

Method (decisions 22, 23): every surface is real geometry with its own flat-on painting; strokes sample that painting
through the surface's UVs and run along the painting's own lines (brush_flow) or along the form (grain lines).
Usage inside a set script:  from world_common import *  after parsing args with world_common.args().
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brush_flow  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PICKS = json.load(open(ROOT / "config/picks.json"))["stills"]
SEEDS = json.load(open(ROOT / "config/seeds.json"))
S = None
STROKES = True
SEED = SEEDS["main"]


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    return a[0], dict(x.split("=", 1) for x in a[1:])


def start(seed_name, fps=24, frames=120, strokes=True):
    global S, STROKES, SEED
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.brushstroke_tools")
    S = bpy.context.scene
    S.render.fps, S.frame_start, S.frame_end = fps, 1, frames
    STROKES, SEED = strokes, SEEDS[seed_name]
    return S


def still(item, stem=None):
    """Path of a generated painting: the picked take, or a named one."""
    return ROOT / "assets/gen/stills" / item / f"{stem or PICKS[item]}.png"


def load(path):
    return bpy.data.images.load(str(path))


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


def image_mat(name, img, alpha=False, emit=0.0, extension="EXTEND"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = img, extension
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    return m


def pixels(img):
    """H x W x 4 floats, row 0 at the top."""
    px = np.zeros(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)[::-1]


def tiled(name, img, nx=1, ny=1, mirror=True):
    """A new image: img repeated nx by ny, every other copy mirrored so the joins match. Strokes sample images with
    UVs in 0..1, so a repeat has to be baked into the picture."""
    p = pixels(img)[::2, ::2]
    rows = []
    for j in range(ny):
        r = [p[:, ::-1] if (mirror and i % 2) else p for i in range(nx)]
        row = np.concatenate(r, 1)
        rows.append(row[::-1] if (mirror and j % 2) else row)
    out = np.concatenate(rows, 0)
    im = bpy.data.images.new(name, out.shape[1], out.shape[0])
    im.pixels.foreach_set(np.ascontiguousarray(out[::-1]).ravel())
    im.pack()
    return im


def tex(name, rgb, vary=0.22, grain=0.0, seed=0, n=256):
    """A small colour map for single-colour things: soft blotches and streaks along u, like mixed paint."""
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
    warm = np.array([1.06, 1.0, 0.9]) ** v[..., None]
    px[..., :3] = np.clip(np.array(rgb) * f[..., None] * warm, 0, 1)
    im = bpy.data.images.new(name, n, n)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def strokes(ob, colour=None, image=None, density=60.0, length=0.11, width=0.024, seed=0, flow=None, smooth=3, hide_surface=False):
    """A Brushstroke Tools surface fill on ob. image: sampled through ob's active UVs. flow: world-space polylines."""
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
        i.Socket_59.value, i.Socket_57.value = "Texture", image
    else:
        i.Socket_59.value, i.Socket_58.value = "Single", (*colour, 1)
    if flow:
        fl = bpy.data.objects[f"{ob.name} - Brushstrokes-FLOW"]
        inv = fl.matrix_world.inverted()
        brush_flow.add_to_flow_object(fl, [[tuple(inv @ Vector(p)) for p in line] for line in flow])
        i.Socket_4.value = smooth
    if hide_surface:
        ob.hide_render = True
    return bs


def image_flow(img, to_world, spacing=12, sigma=3, half=True):
    """Flow lines along img's own edges, mapped to the surface by to_world(u, v) (u right, v up, 0..1)."""
    p = pixels(img)[..., :3]
    if half:
        p = p[::2, ::2]
    out = []
    for line in brush_flow.streamlines(p, spacing=spacing, sigma=sigma):
        pts = [to_world(u, v) for u, v in line]
        if all(q is not None for q in pts):
            out.append([tuple(q) for q in pts])
    return out


def grain(ob, axis, n=5):
    """Straight flow lines along one local axis on every side of ob's bounding box: wood grain, lines of a page."""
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


def box(name, size, loc, mat, rot=(0, 0, 0), parent=None, cuts=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=cuts)
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.materials.append(mat)
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def mesh_object(name, verts, faces, uvs, mat):
    """A mesh from lists: uvs is one (u, v) per face corner, in face order."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name="UVMap")
    k = 0
    for f in faces:
        for _ in f:
            layer.data[k].uv = uvs[k]
            k += 1
    me.update()
    ob = bpy.data.objects.new(name, me)
    S.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def cutout_card(name, img, width, mat, n=56, z=0.0):
    """A flat mesh cut to img's alpha outline: x across (centred), y up from 0, UVs over the whole image."""
    al = pixels(img)[::-1, :, 3]  # row 0 at the bottom
    height = width * img.size[1] / img.size[0]
    ny = int(n * height / width)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new(((ix / n - 0.5) * width, iy / ny * height, z)) for ix in range(n + 1)] for iy in range(ny + 1)]
    for iy in range(ny):
        for ix in range(n):
            if al[int((iy + 0.5) / ny * img.size[1]), int((ix + 0.5) / n * img.size[0])] < 0.6:
                continue
            f = bm.faces.new((vs[iy][ix], vs[iy][ix + 1], vs[iy + 1][ix + 1], vs[iy + 1][ix]))
            for lp, (ux, uy) in zip(f.loops, ((ix, iy), (ix + 1, iy), (ix + 1, iy + 1), (ix, iy + 1))):
                lp[uvl].uv = (ux / n, uy / ny)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    S.collection.objects.link(ob)
    me.materials.append(mat)
    return ob, height


def grid_plane(name, w, h, nx, ny, mat):
    """A plane in local x (across, centred) and y (up from 0), UVs 0..1, subdivided so it can carry flow."""
    verts = [((ix / nx - 0.5) * w, iy / ny * h, 0.0) for iy in range(ny + 1) for ix in range(nx + 1)]
    faces, uvs = [], []
    for iy in range(ny):
        for ix in range(nx):
            a = iy * (nx + 1) + ix
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
            uvs += [(ix / nx, iy / ny), ((ix + 1) / nx, iy / ny), ((ix + 1) / nx, (iy + 1) / ny), (ix / nx, (iy + 1) / ny)]
    return mesh_object(name, verts, faces, uvs, mat)


# ---- repaint and project (decisions 24) ----
def joined(name, obs, cuts=1):
    """Join obs into one mesh and cut its faces finer, so a projection stretches less across each face."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    ob = obs[0]
    ob.name = name
    if cuts:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
    return ob


def cam_matrices(cam, frames):
    out = []
    for f in frames:
        S.frame_set(f)
        bpy.context.view_layer.update()
        out.append(cam.matrix_world.copy())
    S.frame_set(frames[0])
    bpy.context.view_layer.update()
    return out


def cam_ray(pm, k, asp, u, v):
    """World direction through picture point (u right, v up, 0..1) of a camera with matrix pm and lens/sensor k."""
    return pm.to_3x3() @ Vector(((u - 0.5) / k, (v - 0.5) / (k * asp), -1.0))


def room_plate(paint, clean, occluders, pm, k, out_path, grow=5):
    """The plate for what stands behind: paint everywhere, except where an occluder stood in front from the key camera,
    where clean (matched to paint's colours) fills in. The mask is ray-cast at quarter size, grown and feathered."""
    A, B = pixels(load(paint)).copy(), pixels(load(clean)).copy()
    hh, ww = A.shape[:2]
    mh, mw, asp = hh // 4, ww // 4, ww / hh
    mask = np.zeros((mh, mw), np.float32)
    for ob in occluders:
        inv = ob.matrix_world.inverted()
        o, r = inv @ pm.translation, inv.to_3x3()
        for y in range(mh):
            for x in range(mw):
                if not mask[y, x] and ob.ray_cast(o, (r @ cam_ray(pm, k, asp, (x + 0.5) / mw, 1 - (y + 0.5) / mh)).normalized())[0]:
                    mask[y, x] = 1
    grown = mask.copy()
    for dy in range(-grow, grow + 1):  # the painted object is a little larger than the built one
        for dx in range(-grow, grow + 1):
            grown = np.maximum(grown, np.roll(np.roll(mask, dy, 0), dx, 1))
    for ax in (0, 1):
        grown = sum(np.roll(grown, d, ax) for d in range(-2, 3)) / 5
    m = np.repeat(np.repeat(grown, 4, 0), 4, 1)[:hh, :ww, None]
    keep = m[..., 0] < 0.01
    for c in range(3):
        B[..., c] = (B[..., c] - B[..., c][keep].mean()) / (B[..., c][keep].std() + 1e-6) * A[..., c][keep].std() + A[..., c][keep].mean()
    mixed = np.clip(A * (1 - m) + B * m, 0, 1)
    mixed[..., 3] = 1
    im = bpy.data.images.new(Path(out_path).stem, ww, hh)
    im.pixels.foreach_set(np.ascontiguousarray(mixed[::-1]).ravel())
    im.filepath_raw, im.file_format = str(out_path), "PNG"
    im.save()
    print("room plate: clean plate on", round(float(m.mean()) * 100, 1), "% of the picture", flush=True)
    return im


def project_paint(ob, img, pm, k, cams, dens=62.0, length=0.085, width=0.019, seed=0, spacing=10, margin=1.12):
    """Project img onto ob from the key camera (matrix pm, lens/sensor k) as emission: the paint carries the light.
    Then stroke, along the paint's own lines, the faces any camera in cams (matrices along the move) can see.
    dens=0: no strokes (the bare projection shows)."""
    mat = bpy.data.materials.new("paint_" + ob.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
    t.image, t.extension = img, "EXTEND"
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    for l in list(ob.data.uv_layers):
        ob.data.uv_layers.remove(l)
    uv = ob.data.uv_layers.new(name="proj").data
    inv, asp = pm.inverted() @ ob.matrix_world, img.size[0] / img.size[1]
    vc = [inv @ v.co for v in ob.data.vertices]
    for loop in ob.data.loops:
        c = vc[loop.vertex_index]
        z = min(c.z, -0.05)
        uv[loop.index].uv = (0.5 + c.x / -z * k, 0.5 + c.y / -z * k * asp)
    ob.visible_shadow = ob.visible_diffuse = False
    bpy.context.view_layer.update()
    if not (dens and STROKES):
        return None
    s_inv, flow = ob.matrix_world.inverted(), []
    o_loc, r = s_inv @ pm.translation, s_inv.to_3x3()
    for line in brush_flow.streamlines(pixels(img)[::2, ::2, :3], spacing=spacing, sigma=3):
        pts = []
        for u, v in line:
            hit, loc, _n, _i = ob.ray_cast(o_loc, (r @ cam_ray(pm, k, asp, u, v)).normalized())
            if hit:
                pts.append(tuple(ob.matrix_world @ loc))
            else:
                if len(pts) >= 4:
                    flow.append(pts)
                pts = []
        if len(pts) >= 4:
            flow.append(pts)
    th, tv = 0.5 / k * margin, 0.5 / k / asp * margin
    cinv = [m.inverted() for m in cams]

    def seen_from(p):
        for ci in cinv:
            c = ci @ p
            if c.z < -0.05 and abs(c.x) < -c.z * th and abs(c.y) < -c.z * tv:
                return True
        return False
    bpy.ops.object.select_all(action="DESELECT")
    activate(ob)
    bpy.ops.object.duplicate()
    seen = bpy.context.object
    seen.name = ob.name + "_seen"
    bm = bmesh.new()
    bm.from_mesh(seen.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen_from(seen.matrix_world @ f.calc_center_median())], context="FACES")
    bm.to_mesh(seen.data)
    bm.free()
    print(seen.name, "faces", len(seen.data.polygons), "area", round(sum(p.area for p in seen.data.polygons), 1), "flow", len(flow), flush=True)
    if not seen.data.polygons:
        return None
    bs = strokes(seen, image=img, density=dens, length=length, width=width, seed=seed, flow=flow, smooth=3, hide_surface=True)
    bs.visible_shadow = bs.visible_diffuse = False
    return bs


def paint_light():
    """A flat white world and no lamps: every painted surface shows its paint as it is."""
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    if not S.world:
        S.world = bpy.data.worlds.new("fill")
        S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0


def render_setup(kv, w=1920, h=1080):
    W, H = (int(v) for v in kv.get("res", f"{w}x{h}").split("x"))
    S.render.engine = "CYCLES"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
    S.view_settings.view_transform = "Standard"
    S.cycles.samples, S.cycles.use_denoising = int(kv.get("spp", 64)), True
    S.cycles.transparent_max_bounces, S.cycles.max_bounces = 64, 4
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    S.cycles.device = "GPU"
    S.cycles.seed = SEED


def render(mode, kv, out_dir, tag):
    if kv.get("matte", "1") == "1":  # paint is matte: no sheen on the strokes (human interventions 23)
        for m in bpy.data.materials:
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.bl_idname == "ShaderNodeBsdfPrincipled":
                        n.inputs["Roughness"].default_value = 1.0
                        n.inputs["Specular IOR Level"].default_value = 0.0
    out_dir.mkdir(parents=True, exist_ok=True)
    n_bs = sum(1 for o in bpy.data.objects if o.name.endswith("Brushstrokes"))
    print(f"built: {len(bpy.data.objects)} objects, {n_bs} brushstroke layers", flush=True)
    if mode == "still":
        for f in (int(x) for x in kv.get("frames", "1").split(",")):
            S.frame_set(f)
            S.render.filepath = str(out_dir / f"{tag}_f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("rendered", S.render.filepath, flush=True)
    elif mode == "anim":
        S.frame_step = int(kv.get("step", 1))
        S.render.filepath = str(out_dir / f"{tag}_")
        bpy.ops.render.render(animation=True)
