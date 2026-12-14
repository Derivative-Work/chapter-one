"""Shared by the M4 set scripts: materials, Brushstroke Tools layers with flow, colour maps, render setup.

Method (decisions 22, 23): every surface is real geometry with its own flat-on painting; strokes sample that painting
through the surface's UVs and run along the painting's own lines (brush_flow) or along the form (grain lines).
Usage inside a set script:  from world_common import *  after parsing args with world_common.args().
"""
import json
import math
import types
import sys
from pathlib import Path

import bmesh
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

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


CARD_COVER = False  # set by a set whose camera comes close to its cards (see cutout_card)


def cutout_card(name, img, width, mat, n=56, z=0.0):
    """A flat mesh cut to img's alpha outline: x across (centred), y up from 0, UVs over the whole image.
    With CARD_COVER the mesh covers every cell the picture reaches into, and the picture's own soft alpha is the edge:
    cut cell by cell at the outline, a card seen from a metre away had an edge in steps (human interventions 35,
    shot 22's low angle)."""
    al = pixels(img)[::-1, :, 3]  # row 0 at the bottom
    if CARD_COVER:
        al = np.minimum(_dilate((al > 0.02).astype(np.float32), int(np.ceil(img.size[0] / n / 2)) + 1), 1.0)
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


def figure(name, path, height, foot, toward, n=180, strength=1.0, trim=0):
    """A figure as a flat card, like a theatre flat (brief: no rigs): the cut-out painting at `path`, `height` tall,
    standing on `foot` and turned about the vertical to face the point `toward`. Its paint is its light (emission, cut
    by the picture's own alpha), as on every projected surface. trim: pixels taken off the cut-out's edge all round
    (the pale rim of the ground it was cut from shows against a dark room)."""
    img = load(path)
    if trim:
        px = pixels(img).copy()
        px[..., 3] = _soft(1 - _dilate(1 - (px[..., 3] > 0.5).astype(np.float32), trim), 1, 1)
        img = bpy.data.images.new(f"{name}_trimmed", img.size[0], img.size[1], alpha=True)
        img.pixels.foreach_set(px[::-1].ravel())
    m = bpy.data.materials.new("fig_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e, tr, mix = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    t.image, t.extension = img, "CLIP"
    e.inputs["Strength"].default_value = strength
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(t.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    ob, _h = cutout_card(name, img, height * img.size[0] / img.size[1], m, n=n)
    d = Vector(toward) - Vector(foot)
    ob.location, ob.rotation_euler = foot, (math.radians(90), 0, math.atan2(d.x, -d.y))
    ob.visible_shadow = False
    return ob


def two_faced(name, front, back, strength=1.0):
    """A sheet's paint, its own light: one picture on its front and another on its back, each cut by its own alpha."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tf, tb, geo, col, alp, e, tr, mix = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeTexImage", "ShaderNodeNewGeometry", "ShaderNodeMix", "ShaderNodeMix",
                                                                   "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    tf.image, tb.image, tf.extension, tb.extension, col.data_type = front, back, "CLIP", "CLIP", "RGBA"
    e.inputs["Strength"].default_value = strength
    for node, key in ((col, "Color"), (alp, "Alpha")):
        a_, b_ = [i_ for i_ in node.inputs if i_.name == "A" and i_.type == ("RGBA" if node is col else "VALUE")][0], [i_ for i_ in node.inputs if i_.name == "B" and i_.type == ("RGBA" if node is col else "VALUE")][0]
        nt.links.new(geo.outputs["Backfacing"], node.inputs["Factor"])
        nt.links.new(tf.outputs[key], a_)
        nt.links.new(tb.outputs[key], b_)
    nt.links.new([o for o in col.outputs if o.type == "RGBA"][0], e.inputs["Color"])
    nt.links.new([o for o in alp.outputs if o.type == "VALUE"][0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def booklet(name, leaves, w, h, corner=False, droop=0.0, rings=0, ring_mat=None, nx=6, ny=4):
    """A pamphlet as the few sheets it is (human interventions 37: thin paper covers and leaves whose edges show, not
    a board): an empty with one sheet a leaf, front cover first. The empty stands as a figure's card does: x across
    (the spine at -w/2), y up from the foot, z toward whoever reads the cover. leaves: (material, angle, bend) each:
    the leaf is turned by `angle` radians about the spine toward the reader and curls a further `bend` x w at its
    fore-edge. corner=True: the sheets are held by one staple in the top corner at the spine instead, and `angle`
    fans a sheet about that corner, in the sheet's plane and out of it. droop: how far the head falls toward the
    reader (x h), as limp paper held by its foot does. rings: a wire coil of that many turns down the spine.
    Returns (empty, [leaf objects]); a leaf turns about the spine with its rotation_euler.y (negative: toward the reader)."""
    root = bpy.data.objects.new(name, None)
    S.collection.objects.link(root)
    obs = []
    for li, (mat, angle, bend) in enumerate(leaves):
        verts, faces, uvs = [], [], []
        for iy in range(ny + 1):
            for ix in range(nx + 1):
                u, v = ix / nx, iy / ny
                x, y, z = u * w, v * h, bend * u * u * w + droop * v * v * h * (0.35 + 0.65 * u)
                if corner:  # fanned about the top corner at the spine: turned in the sheet's plane and lifted off it
                    dx, dy = x, y - h
                    c_, s_ = math.cos(angle * 0.5), math.sin(angle * 0.5)
                    x, y, z = dx * c_ - dy * s_, h + dx * s_ + dy * c_, z + math.sin(angle) * 0.5 * math.hypot(dx, dy)
                verts.append((x, y, z))
        for iy in range(ny):
            for ix in range(nx):
                a_ = iy * (nx + 1) + ix
                faces.append((a_, a_ + 1, a_ + nx + 2, a_ + nx + 1))
                uvs += [(ix / nx, iy / ny), ((ix + 1) / nx, iy / ny), ((ix + 1) / nx, (iy + 1) / ny), (ix / nx, (iy + 1) / ny)]
        ob = mesh_object(f"{name}_leaf{li}", verts, faces, uvs, mat)
        ob.parent, ob.location, ob.visible_shadow = root, (-w / 2, 0, 0.0004 * (len(leaves) - li)), False
        if not corner:
            ob.rotation_euler = (0, -angle, 0)
        obs.append(ob)
    if rings:
        r, verts, faces = 0.028 * w, [], []
        for k in range(rings):
            y0 = h * (k + 0.5) / rings
            for j in range(12):
                a0, a1 = 2 * math.pi * j / 12, 2 * math.pi * (j + 1) / 12
                n_ = len(verts)
                verts += [(r * 0.6 + r * math.cos(a0), y0 - 0.004 * h, r * math.sin(a0)), (r * 0.6 + r * math.cos(a1), y0 - 0.004 * h, r * math.sin(a1)),
                          (r * 0.6 + r * math.cos(a1), y0 + 0.004 * h, r * math.sin(a1)), (r * 0.6 + r * math.cos(a0), y0 + 0.004 * h, r * math.sin(a0))]
                faces.append((n_, n_ + 1, n_ + 2, n_ + 3))
        coil = mesh_object(f"{name}_coil", verts, faces, [(0, 0)] * (4 * len(faces)), ring_mat)
        coil.parent, coil.location, coil.visible_shadow = root, (-w / 2, 0, 0), False
        obs.append(coil)
    return root, obs


def glow(name, at, radius, colour=(1.0, 0.72, 0.32), strength=0.5, toward=(0, -1, 0)):
    """A soft light with no edge, such as a candle's: a disc turned to the point `toward` that adds its colour to
    what is behind it, strongest at its centre and gone at `radius` (a cut-out's painted glow is a pale disk with a
    hard edge: production log 56)."""
    m = bpy.data.materials.new("glow_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc, gr, pw, mu, em, tr, add = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexGradient", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader"))
    gr.gradient_type, pw.operation, mu.operation = "SPHERICAL", "POWER", "MULTIPLY"
    pw.inputs[1].default_value, mu.inputs[1].default_value = 2.0, strength
    em.inputs["Color"].default_value = (*colour, 1)
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mu.inputs[0])
    nt.links.new(mu.outputs[0], em.inputs["Strength"])
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    ob = mesh_object(name, [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], m)
    d = Vector(toward) - Vector(at)
    ob.location, ob.scale, ob.rotation_euler = at, (radius, radius, radius), (math.radians(90), 0, math.atan2(d.x, -d.y))
    ob.visible_shadow = False
    return ob


def walker(name, stem, height, foot, toward, gait="stride", **kw):
    """A walking figure: the poses of one walk (scripts/walk_cycle.py: assets/gen/cutouts/<stem>_<gait>.json), one
    flat card each on one empty that stands, turns and moves as a single card does. `height` is the card height the
    figure's own cut-out was given. The empty is the ground under the figure's hip: each card hangs on it so that its
    standing sole is on that ground. Returns a record: root, cards, n, and in metres advance and rise (what the hip
    gains to a footfall) and plant (how far ahead of the hip the landing sole's middle is). `step` shows one card at a
    frame and says how far the figure has come."""
    meta = json.loads((ROOT / f"assets/gen/cutouts/{stem}_{gait}.json").read_text())
    root = bpy.data.objects.new(name, None)
    S.collection.objects.link(root)
    (W, H), tall = meta["canvas"], height * meta["height_ratio"]
    m = tall / H  # metres to a pixel
    cards = []
    for i, p in enumerate(meta["poses"]):
        c = figure(f"{name}_pose{i}", ROOT / p, tall, (0, 0, 0), (0, -1, 0), **kw)
        c.location, c.rotation_euler, c.parent = ((W / 2 - meta["origin_x"]) * m, -(H - meta["ground_y"][i]) * m, 0), (0, 0, 0), root
        cards.append(c)
    d = Vector(toward) - Vector(foot)
    root.location, root.rotation_euler = foot, (math.radians(90), 0, math.atan2(d.x, -d.y))
    return types.SimpleNamespace(root=root, cards=cards, n=len(cards), advance=meta["advance_px"] * m,
                                 rise=meta["rise_px"] * m, plant=meta["plant_px"] * m)


def step(walk, frame, steps):
    """Show the pose for `steps` footfalls walked (a fraction between footfalls): pose 0 on a footfall, half the
    poses to each step. Returns the footfalls the shown pose stands for (steps, in halves, quarters... of a step):
    a card moved on by that many advances, and not by `steps`, keeps its standing foot where it is on the ground
    while the pose holds (human interventions 33; decisions 33)."""
    k = int(math.floor(walk.n / 2 * steps + 0.5))
    for j, c in enumerate(walk.cards):
        c.hide_render = c.hide_viewport = j != k % walk.n
        c.keyframe_insert("hide_render", frame=frame)
    return k / (walk.n / 2)


def tint_sheet(name, img, verts, faces=((0, 1, 2, 3),), uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
    """A sheet that lets what is behind it through, darkened by a picture (ink on a page, a shadow on the grass): white
    where it leaves the paint as it is. Seen by the camera only (anything else between the strokes and the white world
    shades them: production log 69)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ti, tb = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeBsdfTransparent")
    ti.image, ti.extension = img, "EXTEND"
    nt.links.new(ti.outputs["Color"], tb.inputs["Color"])
    nt.links.new(tb.outputs["BSDF"], nt.nodes["Material Output"].inputs["Surface"])
    ob = mesh_object(name, [tuple(v) for v in verts], [tuple(f) for f in faces], list(uvs), m)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False
    return ob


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


def _push_pull(val, wt):
    """Fill val (h x w x c) where wt is 0 from where it is 1, coarse to fine."""
    h, w = wt.shape
    if min(h, w) <= 2:
        return np.broadcast_to(val.sum((0, 1)) / max(float(wt.sum()), 1e-6), val.shape).copy()
    h2, w2 = (h + 1) // 2, (w + 1) // 2
    pv, pw = np.zeros((h2 * 2, w2 * 2, val.shape[2]), np.float32), np.zeros((h2 * 2, w2 * 2), np.float32)
    pv[:h, :w], pw[:h, :w] = val, wt
    cw = pw.reshape(h2, 2, w2, 2).sum((1, 3))
    cv = pv.reshape(h2, 2, w2, 2, -1).sum((1, 3)) / np.maximum(cw, 1e-6)[..., None]
    known = np.minimum(cw, 1.0)
    up = _soft(np.repeat(np.repeat(_push_pull(cv * known[..., None], known), 2, 0), 2, 1)[:h, :w], 1)  # softened: no blocks in the fill
    return val + up * (1 - wt)[..., None]


def _dilate(m, r):
    """Grow a 0/1 mask by a square of half-width r (shrink it: 1 - _dilate(1 - m, r)). The picture's edge carries on."""
    if r <= 0:
        return m.copy()
    p = np.pad(m, r, mode="edge")
    for ax in (0, 1):
        acc = p.copy()
        for d in range(1, r + 1):
            acc = np.maximum(acc, np.maximum(np.roll(p, d, ax), np.roll(p, -d, ax)))
        p = acc
    return p[r:-r, r:-r]


def _soft(a, r=1, times=1):
    """Box blur of half-width r, the picture's edge carrying on."""
    for _ in range(times):
        for ax in (0, 1):
            pad = [(r, r) if i == ax else (0, 0) for i in range(a.ndim)]
            p = np.pad(a, pad, mode="edge")
            a = sum(np.take(p, range(d, d + a.shape[ax]), axis=ax) for d in range(2 * r + 1)) / (2 * r + 1)
    return a


def _from_edge(cand, seed, steps):
    """The part of cand joined to seed, within steps pixels of it."""
    cur = cand * seed
    for _ in range(steps):
        nxt = _dilate(cur, 1) * cand
        if nxt.sum() == cur.sum():
            break
        cur = nxt
    return cur


def key_mask(obs, pm, k, mw, mh, hiders=()):
    """Where obs cover the key camera's picture: mh x mw of 0 and 1, row 0 at the top. A pixel where one of hiders
    stands nearer than obs (a tower's foot behind the brow of a hill) does not count."""
    near, asp = np.full((mh, mw), np.inf, np.float32), mw / mh
    dirs = [[cam_ray(pm, k, asp, (x + 0.5) / mw, 1 - (y + 0.5) / mh).normalized() for x in range(mw)] for y in range(mh)]
    for ob in obs:
        inv = ob.matrix_world.inverted()
        o, r, sc = inv @ pm.translation, inv.to_3x3(), ob.matrix_world.to_scale().x
        for y in range(mh):
            for x in range(mw):
                hit, loc, _n, _i = ob.ray_cast(o, r @ dirs[y][x])
                if hit:
                    near[y, x] = min(near[y, x], (loc - o).length * sc)
    for ob in hiders:
        inv = ob.matrix_world.inverted()
        o, r, sc = inv @ pm.translation, inv.to_3x3(), ob.matrix_world.to_scale().x
        for y, x in zip(*np.nonzero(np.isfinite(near))):
            hit, loc, _n, _i = ob.ray_cast(o, r @ dirs[y][x])
            if hit and (loc - o).length * sc < near[y, x] - 0.02:
                near[y, x] = np.inf
    return np.isfinite(near).astype(np.float32)


def mirrored(ob, name):
    """A copy of ob mirrored in the floor (z = 0): what a glass floor reflects, built as the room it seems to show."""
    bpy.context.view_layer.update()
    me = ob.data.copy()
    c = bpy.data.objects.new(name, me)
    S.collection.objects.link(c)
    m = ob.matrix_world.copy()
    for v in me.vertices:
        w = m @ v.co
        v.co = (w.x, w.y, -w.z)
    me.flip_normals()
    me.update()
    bpy.context.view_layer.update()
    return c


def backdrop(img, pm, k, radius=1500.0):
    """A sphere round the key camera carrying its picture: wherever a move finds a gap in the set (past a relief's
    edge, between two of its bands), it shows the picture's own pixel there and not the blank world."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=radius)
    me = bpy.data.meshes.new("backdrop")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("backdrop", me)
    S.collection.objects.link(ob)
    ob.location = pm.translation
    bpy.context.view_layer.update()
    project_paint(ob, img, pm, k, [pm], 0)
    return ob


def _rows_mirror(arr, keep, wide=24):
    """own_plate's arithmetic: every pixel outside keep takes the paint of the nearest kept run in its row (one at
    least wide pixels long, if the row has one), mirrored about that run's edge; where kept paint is three times
    nearer straight above or below (the strip under a lintel), that paint instead; a row with nothing kept takes the
    nearest row that has."""
    hh, ww = arr.shape[:2]
    kp, out, have, xs = keep > 0.5, arr.copy(), np.zeros(hh, bool), np.arange(ww)
    dh = np.full((hh, ww), 1e9, np.float32)
    for y in range(hh):
        idx = np.where(kp[y])[0]
        if len(idx) < 8:
            continue
        br = np.where(np.diff(idx) > 1)[0]
        starts, ends = np.r_[idx[0], idx[br + 1]], np.r_[idx[br], idx[-1]]
        big = ends - starts + 1 >= min(wide, (ends - starts + 1).max())
        starts, ends = starts[big], ends[big]
        dist = np.maximum(np.maximum(starts[None] - xs[:, None], xs[:, None] - ends[None]), 0)
        near = dist.argmin(1)
        s_, e_ = starts[near], ends[near]
        wd = e_ - s_ + 1
        m = (np.where(xs < s_, s_ - xs, xs - e_) - 1) % (2 * wd)  # steps past the run's edge, folded back and forth across it
        m = np.where(m < wd, m, 2 * wd - 1 - m)
        out[y], have[y], dh[y] = arr[y, np.where(xs < s_, s_ + m, np.where(xs > e_, e_ - m, xs))], True, dist.min(1)
    rows = np.where(have)[0]
    if len(rows):
        out = out[rows[np.abs(rows[None] - np.arange(hh)[:, None]).argmin(1)]]
    Y = np.arange(hh)[:, None] * np.ones((1, ww), int)
    above = np.maximum.accumulate(np.where(kp, Y, -10 ** 6), 0)  # the nearest kept row at or above, and at or below
    below = np.minimum.accumulate(np.where(kp, Y, 10 ** 6)[::-1], 0)[::-1]
    src = np.where(Y - above <= below - Y, above, below)
    dv = np.abs(src - Y)
    far = np.clip(src + np.sign(src - Y) * np.minimum(dv - 1, 30), 0, hh - 1)  # mirrored about the kept edge, not carried straight (stripes)
    src = np.clip(src, 0, hh - 1)
    src = np.where(kp[far, xs[None]], far, src)
    vert = arr[src, xs[None]]
    vert = np.stack([_soft(vert[..., c], 3, 1) for c in range(3)], -1)
    out = np.where((3 * dv < dh)[..., None], vert, out)
    w = _soft(keep.astype(np.float32), 1, 1)[..., None]
    return arr * w + out * (1 - w)


def own_plate(img, keep, path, only=None):
    """A surface's own picture (decisions 29): the paint where the key camera saw that surface (keep, h x w of 0 and
    1), and elsewhere that surface's own paint carried on sideways, mirrored about the edge of what was seen. A heap
    behind a pillar then shows coins, the wall behind the same pillar shows wall, where a fill from the gap's rim gave
    both the same blur of the two. With only (h x w), the picture is changed there alone. Returns the image saved at
    path."""
    arr = pixels(img)[..., :3].copy()
    out = _rows_mirror(arr, keep)
    if only is not None:
        w = _soft(only.astype(np.float32), 1, 1)[..., None]
        out = out * w + arr * (1 - w)
    return _save(out, path)


def _openings_fill(arr, keep, head=60, least=0.002, inset=3, haze=False):
    """rows_fill's arithmetic: arr h x w x 3, keep h x w of 0 and 1; the filled picture.
    haze: under each opening, and under what stands beside it, its sky goes on with its own grain (its lowest
    stretch mirrored about its foot), evens out and further down becomes one haze for all the openings (human interventions 52: a camera that passes an arch looks
    down through it, under all the key frame saw: the sill's speckle carried straight down showed as pale stripes,
    and where one opening's fill met the next's, as a dark wedge)."""
    hh, ww = arr.shape[:2]
    hz, depth, hazes, kept_ = np.zeros((hh, ww), bool), np.zeros((hh, ww), np.float32), [], keep.astype(np.float32).copy()
    kp, parent, runs, prev = keep > 0.5, [], [], []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for y in range(hh):  # the kept patches, one per opening: runs of kept pixels joined row to row
        idx, cur = np.where(kp[y])[0], []
        if len(idx):
            br = np.where(np.diff(idx) > 1)[0]
            for s, e in zip(np.r_[idx[0], idx[br + 1]], np.r_[idx[br], idx[-1]]):
                i = len(parent)
                parent.append(i)
                for ps, pe, pi in prev:
                    if ps <= e and pe >= s:
                        parent[find(pi)] = find(i)
                cur.append((s, e, i))
                runs.append((y, s, e, i))
        prev = cur
    comps = {}
    for y, s, e, i in runs:
        comps.setdefault(find(i), []).append((y, s, e))
    X, Y = np.meshgrid(np.arange(ww), np.arange(hh))
    best, out, flat = np.full((hh, ww), 1e9, np.float32), arr.copy(), np.zeros((hh, ww), bool)
    fold = lambda k, n: np.where(k % (2 * n) < n, k % (2 * n), 2 * n - 1 - k % (2 * n))  # back and forth across n pixels
    for rs in comps.values():
        if sum(e - s + 1 for _y, s, e in rs) < least * hh * ww:  # a sliver is no opening
            continue
        m = np.zeros((hh, ww), bool)
        for y, s, e in rs:
            m[y, s:e + 1] = True
        ysel, xsel = np.where(m.any(1))[0], np.where(m.any(0))[0]
        t, b, x0, x1 = ysel[0], ysel[-1], xsel[0], xsel[-1]
        rs_, re_ = np.zeros(hh, int), -np.ones(hh, int)
        for y, s, e in rs:  # each row's longest run: an ear a capital leaves beside it is not the opening
            if e - s > re_[y] - rs_[y]:
                rs_[y], re_[y] = s, e
        thin = re_ - rs_ > 6 * inset
        rs_, re_ = np.where(thin, rs_ + inset, rs_), np.where(thin, re_ - inset, re_)  # and not its very rim, where the paint mixes with the jamb's
        wide = np.where((re_ - rs_)[t:b + 1] >= 0.7 * (re_ - rs_)[t:b + 1].max())[0] + t  # its rows of full width: not the arch's head
        d = np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0), np.maximum(np.maximum(t - Y, Y - b), 0))
        take = (d < best) & ~kp
        xa, xb = int(np.median(rs_[wide])), int(np.median(re_[wide]))  # its sides, without the ears a capital leaves
        inx = (X >= xa) & (X <= xb) & m.any(0)[None]
        # beside the opening: its own row, mirrored about its edge
        yb = max(wide[-1] - 2 * inset, wide[0])  # its lowest full row, clear of the sill's own line
        yy = np.clip(Y, wide[0], yb)
        s_, e_ = rs_[yy], re_[yy]
        sx = np.where(X < s_, s_ + fold(s_ - X - 1, e_ - s_ + 1), np.where(X > e_, e_ - fold(X - e_ - 1, e_ - s_ + 1), X))
        sy = yy
        # above and in its notches: its own column, the head's stars mirrored. Below: the haze of its lowest full row
        ms = np.where(m, Y, -1)
        above = np.maximum.accumulate(ms, 0)  # the nearest kept row at or above
        below = np.minimum.accumulate(np.where(m, Y, 10 ** 9)[::-1], 0)[::-1]  # and at or below
        ct, cb = np.where(m.any(0), m.argmax(0), 0), np.where(m.any(0), hh - 1 - m[::-1].argmax(0), 0)
        span = np.maximum(np.minimum(head, cb - ct + 1 - inset), 1)[None]
        col = np.where(above < 0, np.minimum(ct[None] + inset, cb[None]) + fold(ct[None] - Y - 1, span), np.where(Y - above <= below - Y, above, below))
        under = inx & (below > hh) & (above >= 0)
        sy = np.where(under, yb, np.where(inx, col, sy))
        sx = np.where(under, np.clip(X, rs_[yb], re_[yb]), np.where(inx, X, sx))
        out[take] = arr[sy[take], sx[take]]
        flat[take] = ((inx & (above >= 0)) | (~inx & (Y != yy)))[take]  # carried straight up or down: evened sideways below
        best[take] = d[take]
        if haze:
            # under the opening its own paint goes on, grain and all: each column's lowest stretch, mirrored about its
            # foot (a sill slants in the key frame, so the foot is each column's own), and beside it the same, mirrored
            Xm = np.where(X < xa, xa + fold(xa - X - 1, xb - xa + 1), np.where(X > xb, xb - fold(X - xb - 1, xb - xa + 1), X))
            foot = cb[Xm] - max(ww // 180, 4)  # clear of the sill's own dark line, which is painted over too
            low = (take | m) & (Y > foot)
            kept_[low] = 0.0
            span = np.maximum(np.minimum(ww // 40, foot - ct[Xm] - inset), 1)
            out[low] = arr[np.clip(foot - inset - fold(Y - foot - 1, span), 0, hh - 1)[low], Xm[low]]
            flat[low] = False
            hz[low] = True
            depth[low] = (Y - foot)[low]
            a_, b_ = int(rs_[yb]), int(re_[yb])
            hazes.append(arr[max(yb - 5, wide[0]):yb + 1, a_:b_ + 1].mean((0, 1)))
    even = np.stack([_soft(out[..., c], 6, 2) for c in range(3)], -1)
    out = np.where(flat[..., None], even, out)
    if haze and hz.any():
        r = max(ww // 60, 2)
        # further down they are one haze, the middle one of them all: a near arch, whose sill the painter left dark,
        # met its pale neighbours' fill along a slanting line
        w0 = np.clip(depth / (5.0 * r), 0, 1)
        w0 = ((w0 * w0 * (3 - 2 * w0)) * hz)[..., None]
        out = out * (1 - w0) + np.median(np.array(hazes), 0)[None, None] * w0
        den = np.maximum(_soft(hz.astype(np.float32), r, 2), 1e-6)
        one = np.stack([_soft(out[..., c] * hz, r, 2) / den for c in range(3)], -1)  # the hazes run into one another
        w_ = (np.clip(depth / (2.0 * r), 0, 1) * hz)[..., None]  # from an opening's own colour at its sill
        out = out * (1 - w_) + one * w_
    w = _soft(kept_, 2, 2)[..., None]
    return arr * w + out * (1 - w)


def rows_fill(img, keep, path, least=0.002, haze=False):
    """A far backdrop seen through openings (a sky through arches): what lies outside keep (h x w, 1 where the picture
    surely shows the backdrop) is filled opening by opening, each pixel from the kept patch nearest to it. Beside an
    opening: that opening's own row, mirrored about its edge, so its sky carries on, grain and all, behind what stood
    there. Above it: its own column's head, mirrored. Below it and in its notches: its own column, carried straight
    on. A fill from the rim, one colour per row, or each run's mean left a smooth patch behind every column as the
    camera moved (the painter shades and speckles each opening's sky on its own, pale at its own sill); runs fetched
    from far along a row left zigzags. Returns the image saved at path."""
    return _save(_openings_fill(pixels(img)[..., :3].copy(), keep, least=least, haze=haze), path)


def _save(arr, path):
    """Write h x w x 3 or 4 floats (row 0 at the top) as a PNG and return the image."""
    hh, ww = arr.shape[:2]
    px = np.ones((hh, ww, 4), np.float32)
    px[..., :arr.shape[2]] = np.clip(arr, 0, 1)
    im = bpy.data.images.new(Path(path).stem, ww, hh)
    im.pixels.foreach_set(np.ascontiguousarray(px[::-1]).ravel())
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    return im


def layers(paint, clean, occluders, pm, k, out_path, grow=5, seamless=False, band=28, hiders=(), inside=True, wide=(), wide_grow=16, sure=()):
    """Split a key frame's paint between the objects in front (occluders) and what stands behind them, so each gets
    its own colours (human interventions 28). Returns (front, plate).

    A repaint never follows the built outline exactly. Where the built object is larger than the painted one, the
    background's paint would land on the object; where it is smaller, the object's paint would land on the background.
    Within `band` pixels of the built outline, each pixel is compared with the object's colours carried out from well
    inside it and with the background's (the clean plate; without one, the paint carried in from well outside):
      front: the paint, with the object's own colours spread over background-coloured pixels inside its outline and
             past its outline, so its edge never samples the background;
      plate: the paint, with the clean plate (matched to the paint's colours; seamless: its difference at the rim
             carried across) wherever an occluder stood, grown by `grow`, and wherever the object's paint spilt past
             the outline. Without a clean plate the hole is filled from its rim.
    Prints what it moved and writes <out_path stem>_fit.png: magenta = background paint that was on the object, cyan =
    object paint that was on the background, white = the built outline.
    inside=False: nothing inside the built outline is taken for the background's. For objects of several colours that
    fit their painting (a lectern with a dark front edge, a lamp with its chain): the object's colours carried out
    from its middle do not describe its other parts, which were being taken off it and blurred.
    wide: occluders behind which the plate takes the clean plate `wide_grow` pixels past the built outline, not
    `grow`. For an object the camera leaves behind or that is hidden: what its painting has past the build (a
    corner's tip, a book's pale edge) is then seen lying on the land behind it.
    sure: objects in whose outline nothing is taken for the background's, as with inside=False but for that part of
    the picture only. For openwork (an arcade's posts with the sky between them): its painting shows the background
    through it, and taken for misplaced background the whole arcade's end was carried off and blurred (human
    interventions 35)."""
    A = pixels(load(paint)).copy()
    hh, ww = A.shape[:2]
    has_clean = clean is not None and Path(clean).resolve() != Path(paint).resolve()
    B = pixels(load(clean)).copy() if has_clean else A.copy()
    mh, mw = hh // 2, ww // 2
    half = lambda a: a[:mh * 2, :mw * 2].reshape(mh, 2, mw, 2, -1).mean((1, 3))
    full = lambda a: np.pad(np.repeat(np.repeat(a, 2, 0), 2, 1), [(0, hh - mh * 2), (0, ww - mw * 2)] + [(0, 0)] * (a.ndim - 2), mode="edge")
    mask = key_mask(occluders, pm, k, mw, mh, hiders)  # hiders: what may stand in front of the occluders (the land before a tower's foot)
    g, bh = max(1, round(grow / 2)), band // 2
    hole0 = _dilate(mask, g)
    if wide:
        hole0 = np.maximum(hole0, _dilate(key_mask(list(wide), pm, k, mw, mh, hiders), max(1, round(wide_grow / 2))))

    def match(hole):
        """The background behind `hole`, full size: the clean plate brought to the paint's colours, or a fill from the rim."""
        known = (hole < 0.01).astype(np.float32)
        if not has_clean:
            return full(_push_pull(half(A[..., :3]) * known[..., None], known))
        Bm, keep = B[..., :3].copy(), full(known) > 0.5
        for c in range(3):
            Bm[..., c] = (Bm[..., c] - Bm[..., c][keep].mean()) / (Bm[..., c][keep].std() + 1e-6) * A[..., c][keep].std() + A[..., c][keep].mean()
        if seamless:  # carry the paint's own colour across the hole: the difference at its rim, spread inward
            Bm += full(_soft(_push_pull((half(A[..., :3]) - half(Bm)) * known[..., None], known), 1, 3))
        return Bm

    Ph = half(A[..., :3])
    inner = 1 - _dilate(1 - mask, bh)
    zone = _dilate(mask, bh) * (1 - inner)
    wrong_in = wrong_out = np.zeros_like(mask)
    if inner.sum() > 50:
        far = (_dilate(mask, bh) < 0.5).astype(np.float32)
        if has_clean:
            # The clean plate as the background's colours: matched to the paint overall and in its broad tones only (from
            # well away from the object). match()'s seamless fill would copy the paint itself outside the hole, and
            # nothing painted past the outline could then be told from the background.
            away = (_dilate(mask, 3 * bh) < 0.5).astype(np.float32)
            Bm, keep = B[..., :3].copy(), full(away) > 0.5
            for c in range(3):
                Bm[..., c] = (Bm[..., c] - Bm[..., c][keep].mean()) / (Bm[..., c][keep].std() + 1e-6) * A[..., c][keep].std() + A[..., c][keep].mean()
            bg = half(Bm) + _soft(_push_pull((Ph - half(Bm)) * away[..., None], away), 8, 2)
        else:
            bg = _push_pull(Ph * far[..., None], far)
        ob_est = _push_pull(Ph * inner[..., None], inner)
        Pb = _soft(Ph, 1)
        d_ob, d_bg = np.linalg.norm(Pb - ob_est, axis=-1), np.linalg.norm(Pb - _soft(bg, 1), axis=-1)
        if has_clean:  # the clean plate says what the background looks like right here
            c_in = mask * zone * (d_bg < 0.14) * (d_ob > d_bg + 0.08)
            # further out too: what differs from the clean plate, joins the object and is nearer its colours than the
            # plate's is the object's (a bracket's end, a finial). Nearer its colours: a clean plate also differs where
            # it simply painted the background otherwise (the vault's heaps), and that is not the object's paint.
            c_out = (1 - mask) * _dilate(mask, 3 * bh) * (d_bg > 0.20) * (d_ob < d_bg)
        else:
            c_in = mask * zone * (d_bg < 0.12) * (d_ob > d_bg + 0.10)
            c_out = (1 - mask) * zone * (d_ob < 0.12) * (d_bg > d_ob + 0.10)
        wrong_in = _from_edge(c_in.astype(np.float32), _dilate(1 - mask, 2), bh + 2)
        wrong_out = reach = _from_edge(c_out.astype(np.float32), _dilate(mask, 2), 3 * bh + 2)
        # a pixel nearer the outline than a wrong one beside it is wrong too: no islands left between it and the edge
        deep_in = sum(1 - _dilate(1 - mask, r) for r in range(1, bh + 1)) + mask
        deep_out = sum(1 - _dilate(mask, r) for r in range(1, bh + 1)) + (1 - mask)
        wrong_in = mask * zone * (deep_in <= _dilate(deep_in * wrong_in, 4)) * (_dilate(wrong_in, 4) > 0)
        wrong_out = np.maximum(reach, (1 - mask) * zone * (deep_out <= _dilate(deep_out * wrong_out, 4)) * (_dilate(wrong_out, 4) > 0))
        # along the outline the misfit changes slowly: a little further along, whatever is as near the edge and does not
        # look like the object (the clean plate may differ from the paint there: other trees) is the background's too
        wrong_in = np.maximum(wrong_in, mask * zone * (deep_in <= _dilate(deep_in * wrong_in, 12)) * (_dilate(wrong_in, 12) > 0) * (d_ob > 0.18))
    if not inside:
        wrong_in = np.zeros_like(mask)
    if sure:
        wrong_in = wrong_in * (1 - _dilate(key_mask(list(sure), pm, k, mw, mh), 3))
    # the object's paint: its own pixels, carried over the rest
    own = full((1 - _dilate(1 - mask, 1)) * (1 - _dilate(wrong_in, 2)))  # not the dark line a painter leaves at an edge
    front = A.copy()
    front[..., :3] = _push_pull(A[..., :3] * own[..., None], own)
    stem = Path(out_path).with_suffix("")
    im_front = _save(front, f"{stem}_front.png")
    # what stands behind
    hole = np.maximum(hole0, _dilate(wrong_out, 2))
    m = _soft(full(_soft(hole, 1))[..., None], 1)
    plate = A.copy()
    plate[..., :3] = A[..., :3] * (1 - m) + match(hole) * m
    im_plate = _save(plate, out_path)
    fit = Ph * 0.55 + 0.25
    fit[wrong_in > 0.5], fit[wrong_out > 0.5] = (1, 0, 1), (0, 1, 1)
    fit[(_dilate(mask, 1) - mask) > 0.5] = (1, 1, 1)
    _save(fit, f"{stem}_fit.png")
    n_ob = max(float(mask.sum()), 1.0)
    print(f"paint fit {Path(out_path).stem}: background paint on the object {100 * wrong_in.sum() / n_ob:.2f} % of it, "
          f"object paint on the background {100 * wrong_out.sum() / n_ob:.2f} %; the object covers {100 * mask.mean():.1f} % of the picture"
          + ("" if inner.sum() > 50 else " (too thin to check)"), flush=True)
    return im_front, im_plate


def room_plate(paint, clean, occluders, pm, k, out_path, grow=5, seamless=False):
    """The plate half of layers()."""
    return layers(paint, clean, occluders, pm, k, out_path, grow, seamless)[1]


def project_paint(ob, img, pm, k, cams, dens=62.0, length=0.085, width=0.019, seed=0, spacing=10, margin=1.12, facing=False, alpha=None, rim=0.0, rim_where=None):
    """Project img onto ob from the key camera (matrix pm, lens/sensor k) as emission: the paint carries the light.
    Then stroke, along the paint's own lines, the faces any camera in cams (matrices along the move) can see.
    dens=0: no strokes (the bare projection shows). facing: for a solid, leave out the faces it hides from itself.
    alpha: a second picture, white where the surface stays and black where it is cut open (a mirror's frame, with
    its glass taken out); bare paint only.
    rim: the outline painted too (human interventions 52: "see about smoothing/3D painting the edges of the tower's
    roof"). The bare surface under the strokes ends at the mesh's own edge, a ruled line against the sky, and the
    strokes end with it. With rim (metres), the stroked copy alone gets a narrow flange along every edge that is the
    object's outline from the key camera (where rim_where(point) holds, if given), standing out from it across the
    line of sight, and carrying the paint that lies past the outline (wc.layers carries the object's own colours
    out there): the strokes on it end where each stroke ends, not along a ruled line."""
    mat = bpy.data.materials.new("paint_" + ob.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
    t.image, t.extension = img, "EXTEND"
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
    if alpha:
        tr, mix, ta = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeTexImage")
        ta.image, ta.extension = alpha, "EXTEND"
        ta.image.colorspace_settings.name = "Non-Color"
        nt.links.new(ta.outputs["Color"], mix.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(e.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    inv, asp = pm.inverted() @ ob.matrix_world, img.size[0] / img.size[1]
    if not ob.get("fixed_uv"):  # a relief's skirt brings its own
        for l in list(ob.data.uv_layers):
            ob.data.uv_layers.remove(l)
        uv = ob.data.uv_layers.new(name="proj").data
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

    eyes = [s_inv @ m.translation for m in cams]

    def seen_from(p):
        for ci, eye in zip(cinv, eyes):
            c = ci @ p
            if c.z < -0.05 and abs(c.x) < -c.z * th and abs(c.y) < -c.z * tv:
                if not facing:
                    return True
                q = s_inv @ p  # a solid hides its own far side: stroke a face only if a camera's ray reaches it first
                hit, loc, _n, _i = ob.ray_cast(eye, (q - eye).normalized())
                if not hit or (loc - eye).length > (q - eye).length * 0.995 - 0.01:
                    return True
        return False
    bpy.ops.object.select_all(action="DESELECT")
    activate(ob)
    bpy.ops.object.duplicate()
    seen = bpy.context.object
    seen.name = ob.name + "_seen"
    bm = bmesh.new()
    bm.from_mesh(seen.data)
    if os.environ.get("SEEN_DEBUG"):  # which faces the stroked copy keeps: centre, area, kept or not
        for f in bm.faces:
            c_ = seen.matrix_world @ f.calc_center_median()
            print(f"SEEN {seen.name} {c_.x:.3f} {c_.y:.3f} {c_.z:.3f} area {f.calc_area():.4f} {'kept' if seen_from(c_) else 'left out'}", flush=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen_from(seen.matrix_world @ f.calc_center_median())], context="FACES")
    if rim:
        uvl, mw, r3 = bm.loops.layers.uv.active, seen.matrix_world, pm.to_3x3()
        cam_inv, to_local = pm.inverted(), seen.matrix_world.inverted().to_3x3()
        proj = lambda c: Vector((c.x / -min(c.z, -0.05), c.y / -min(c.z, -0.05)))
        offs, edges = {}, []
        for e_ in bm.edges:
            if len(e_.link_faces) != 1:
                continue
            a_, b_ = (mw @ v.co for v in e_.verts)
            mid = (a_ + b_) / 2
            if rim_where and not rim_where(mid):
                continue
            pa, pb, pf = (proj(cam_inv @ q) for q in (a_, b_, mw @ e_.link_faces[0].calc_center_median()))
            d_ = pb - pa
            if d_.length < 1e-9:
                continue
            d_.normalize()
            perp = Vector((-d_.y, d_.x))
            if (pf - (pa + pb) / 2).dot(perp) > 0:
                perp = -perp
            out_ = (r3 @ Vector((perp.x, perp.y, 0))).normalized()
            q = s_inv @ (mid + out_ * rim * 1.5)  # a true outline: just outside it the key camera sees past the object
            blocked = ob.ray_cast(o_loc, (q - o_loc).normalized())[0]
            if os.environ.get("RIM_DEBUG"):
                pm_ = proj(cam_inv @ mid)
                print(f"RIM {0.5 + pm_.x * k:.3f} {0.5 + pm_.y * k * asp:.3f} z {mid.z:.2f} out {perp.x:+.2f} {perp.y:+.2f} {'blocked' if blocked else 'flange'}", flush=True)
            if blocked:
                continue
            edges.append(e_)
            for v in e_.verts:
                offs[v] = offs.get(v, Vector()) + out_
        new = {v: bm.verts.new(v.co + to_local @ (o_.normalized() * rim)) for v, o_ in offs.items()}
        for e_ in edges:
            v1, v2 = e_.verts
            f = bm.faces.new((v1, v2, new[v2], new[v1]))
            f.normal_update()
            if (mw.to_3x3() @ f.normal).dot(pm.translation - mw @ f.calc_center_median()) < 0:
                f.normal_flip()
            for l in f.loops:
                c = inv @ l.vert.co
                z = min(c.z, -0.05)
                l[uvl].uv = (0.5 + c.x / -z * k, 0.5 + c.y / -z * k * asp)
        print(seen.name, "rim: a flange of", rim, "m along", len(edges), "outline edges", flush=True)
    bm.to_mesh(seen.data)
    bm.free()
    print(seen.name, "faces", len(seen.data.polygons), "area", round(sum(p.area for p in seen.data.polygons), 1), "flow", len(flow), flush=True)
    if not seen.data.polygons:
        return None
    bs = strokes(seen, image=img, density=dens, length=length, width=width, seed=seed, flow=flow, smooth=3, hide_surface=True)
    bs.visible_shadow = bs.visible_diffuse = False
    return bs


# ---- exteriors: a landscape as a relief seen from the key camera, and simple solids ----
def relief(name, surf, pm, k, asp, n=320, far=300.0, bands=(12.0, 50.0, 120.0), mat=None, mirror=0.04):
    """The part of the height field surf(x, y) -> z (numpy) that the key camera sees, as meshes cut by distance:
    name_0 nearest ... name_<len(bands)>; everything past `far` sits on a sphere of that radius (far land and sky);
    name_skirt holds the faces that bridge a jump in depth (never stroked). Every vertex is one the key camera saw, so
    the projection covers the whole mesh."""
    o = np.array(pm.translation)
    r3 = np.array(pm.to_3x3())
    nv = max(2, round(n / asp))
    u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, nv + 1))
    d = np.stack([(u - 0.5) / k, (v - 0.5) / (k * asp), -np.ones_like(u)], -1) @ r3.T
    d /= np.linalg.norm(d, axis=-1, keepdims=True)

    def above(t):
        p = o + d * t[..., None]
        return p[..., 2] - surf(p[..., 0], p[..., 1])
    t0, hit, lo, hi = np.full(u.shape, 0.2), np.zeros(u.shape, bool), np.full(u.shape, far), np.full(u.shape, far)
    while t0.min() < far:
        t1 = np.minimum(t0 * 1.012 + 0.02, far)
        new = (~hit) & (above(t1) < 0) & (t0 < far)
        lo[new], hi[new] = t0[new], t1[new]
        hit |= new
        t0 = t1
    for _ in range(14):
        mid = (lo + hi) / 2
        a = above(mid) > 0
        lo, hi = np.where(hit & a, mid, lo), np.where(hit & ~a, mid, hi)
    t = np.where(hit, (lo + hi) / 2, far)
    # sky straight above a skyline starts at the skyline's own distance and eases out to the far sphere: no jump there
    top = np.where(hit.any(0), nv - np.argmax(hit[::-1], 0), 0)  # the first row above each column's highest hit
    rows = np.arange(nv + 1)[:, None]
    t_edge = t[np.clip(top - 1, 0, nv), np.arange(n + 1)]
    pad = np.pad(np.log(t_edge), 10, mode="edge")  # a few rows up, the sky's distance is evened out sideways: no jumps between columns of open sky
    t_even = np.exp(np.convolve(pad, np.ones(21) / 21, mode="valid"))
    up = np.clip((rows - top[None, :]) / 6, 0, 1)
    t_sky = t_edge[None, :] + (t_even - t_edge)[None, :] * up * up * (3 - 2 * up)
    ease = np.clip((rows - top[None, :]) / (0.25 * nv), 0, 1)
    t = np.where(rows >= top[None, :], t_sky + (far - t_sky) * ease * ease * (3 - 2 * ease), t)
    pts = o + d * t[..., None]
    out, edges = {}, list(bands) + [1e9]
    quads = {}
    for j in range(nv):
        for i in range(n):
            ts = (t[j, i], t[j, i + 1], t[j + 1, i + 1], t[j + 1, i])
            key = "skirt" if max(ts) > 1.35 * min(ts) + 0.3 else str(next(b for b, e in enumerate(edges) if sum(ts) / 4 < e))
            quads.setdefault(key, []).append(((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)))
    for key, qs in quads.items():
        if key == "skirt":
            continue
        idx, verts, faces = {}, [], []
        for q in qs:
            f = []
            for c in q:
                if c not in idx:
                    idx[c] = len(verts)
                    verts.append(tuple(pts[c]))
                f.append(idx[c])
            faces.append(tuple(f))
        out[key] = solid(f"{name}_{key}", verts, faces, mat)
    # A skirt cell bridges a near edge and the far land behind it. The far land is carried on under the near edge (the
    # cell's near corners drop to the far distance along their own rays: from the key camera nothing changes), and a
    # curtain hangs from the near edge down to it, edge-on to the key camera. A camera that has moved sees the curtain:
    # it shows the far paint mirrored about the edge (a strip `mirror` of the picture's width), not a stretch.
    if "skirt" in quads:
        cells, drop = [], {}
        for q in quads["skirt"]:
            ts = [t[c] for c in q]
            split = math.sqrt(min(ts) * max(ts))
            near = [ts[m] < split for m in range(4)]
            fars = [ts[m] for m in range(4) if not near[m]]
            for m, c in enumerate(q):
                if near[m]:
                    drop.setdefault(c, []).append(sum(fars) / len(fars))
            cells.append((q, near))
        low = {c: o + d[c] * (sum(ts_) / len(ts_)) for c, ts_ in drop.items()}
        verts, faces, uvs, done = [], [], [], set()
        for q, near in cells:
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            for m, c in enumerate(q):
                verts.append(tuple(low[c] if near[m] else pts[c]))
                uvs.append((u[c], v[c]))
            far_mid = np.mean([q[m] for m in range(4) if not near[m]], 0)
            for m in range(4):
                a_, b_ = q[m], q[(m + 1) % 4]
                if not (near[m] and near[(m + 1) % 4]) or frozenset((a_, b_)) in done:
                    continue
                done.add(frozenset((a_, b_)))
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                for c, top_ in ((a_, True), (b_, True), (b_, False), (a_, False)):
                    verts.append(tuple(pts[c] if top_ else low[c]))
                    to = far_mid - np.array(c, float)
                    to = to / (np.linalg.norm(to) + 1e-9) if top_ else to * 0
                    uvs.append((min(max(u[c] + to[1] * mirror, 0), 1), min(max(v[c] + to[0] * mirror * asp, 0), 1)))
        ob = solid(f"{name}_skirt", verts, faces, mat)
        layer = ob.data.uv_layers.new(name="proj").data
        for n_, uv_ in enumerate(uvs):
            layer[n_].uv = uv_
        ob["fixed_uv"] = 1
        out["skirt"] = ob
    print("relief", name, {k_: len(o_.data.polygons) for k_, o_ in out.items()}, "hit", round(float(hit.mean()) * 100), "%", flush=True)
    return out


def solid(name, verts, faces, mat=None, cuts=0):
    """A mesh from lists, with no UVs (projected paint makes its own)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    S.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if cuts:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bm.to_mesh(me)
        bm.free()
    return ob


def lathe(name, profile, n=64, centre=(0.0, 0.0), mat=None, a0=0.0, angles=None):
    """A surface of revolution about the vertical through centre: profile is (radius, z) pairs from the foot up.
    angles (radians, counter-clockwise): the corners of a many-sided one whose sides are not all alike."""
    angles = list(angles) if angles else [a0 + 2 * math.pi * i / n for i in range(n)]
    n = len(angles)
    verts = [(centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z) for r, z in profile for a in angles]
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(n)]
    return solid(name, verts, faces, mat)


def obox(name, centre, ax, ay, az, size, mat=None, cuts=2):
    """A box with its own axes (unit vectors ax, ay, az) and size along each."""
    c, a = Vector(centre), [Vector(ax) * size[0] / 2, Vector(ay) * size[1] / 2, Vector(az) * size[2] / 2]
    verts = [c + sx * a[0] + sy * a[1] + sz * a[2] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return solid(name, verts, faces, mat, cuts)


def push_move(cam, key_pos, key_aim, end_pos, end_aim, n):
    """Key an eased move from the key frame's pose to an end pose inside it; returns the camera at its start, middle and end."""
    for f in sorted(set(range(1, n + 1, 4)) | {n}):
        t = (f - 1) / (n - 1)
        e = t * t * (3 - 2 * t)
        pos, aim = key_pos.lerp(end_pos, e), key_aim.lerp(end_aim, e)
        cam.location, cam.rotation_euler = pos, (aim - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    return cam_matrices(cam, (1, n // 2, n))


def px_stroke(dist, k, across, wpx=5.0, lpx=22.0, q=1.0):
    """Density, length and width of strokes that are wpx by lpx pixels of a key frame `across` pixels wide, at this distance."""
    px = dist / (k * across)
    return 4.8 / (lpx * px) * q, lpx * px, wpx * px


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
    if "tile" in kv:  # tile=512: the frame is rendered in tiles of that size, which are kept on the disk until the frame is whole
        S.cycles.use_auto_tile, S.cycles.tile_size = True, int(kv["tile"])
    S.cycles.seed = SEED
    if kv.get("device") == "cpu":  # device=cpu: nothing of the frame on the graphics card, the denoiser included (another
        S.cycles.device = "CPU"    # project has the card: human interventions 69); slower, and not the same noise
        S.cycles.denoiser, S.cycles.denoising_use_gpu = "OPENIMAGEDENOISE", False
        print("rendering on the CPU", flush=True)
        return
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    S.cycles.device = "GPU"


def render(mode, kv, out_dir, tag):
    if kv.get("matte", "1") == "1":  # paint is matte: no sheen on the strokes (human interventions 23)
        for m in bpy.data.materials:
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.bl_idname == "ShaderNodeBsdfPrincipled":
                        n.inputs["Roughness"].default_value = 1.0
                        n.inputs["Specular IOR Level"].default_value = 0.0
    if "dest" in kv:  # dest=m6: the frames go to renders/m6/<set>/ and leave renders/m4, the animatic's, as it is (M6)
        out_dir = ROOT / "renders" / kv["dest"] / out_dir.name
    out_dir.mkdir(parents=True, exist_ok=True)
    n_bs = sum(1 for o in bpy.data.objects if o.name.endswith("Brushstrokes"))
    print(f"built: {len(bpy.data.objects)} objects, {n_bs} brushstroke layers", flush=True)
    if kv.get("bake") == "1" and n_bs:
        # The stroke layers are live modifiers and are worked out again on every frame (2.8 s a frame in the library,
        # the memory swinging between 18 and 22.5 GB: production log 62). Frozen into plain meshes once, they are not.
        S.frame_set(1)
        bpy.ops.object.select_all(action="DESELECT")
        for o in [o for o in bpy.data.objects if o.name.endswith("Brushstrokes")]:
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.select_all(action="DESELECT")
        print("strokes frozen into meshes", flush=True)
    if mode == "still":
        for f in (int(x) for x in kv.get("frames", "1").split(",")):
            S.frame_set(f)
            S.render.filepath = str(out_dir / f"{tag}_f{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("rendered", S.render.filepath, flush=True)
    elif mode == "anim":
        if "range" in kv:
            S.frame_start, S.frame_end = (int(v) for v in kv["range"].split(","))
        S.render.use_persistent_data = kv.get("persist", "1") == "1"  # only the camera moves: keep the scene loaded between frames
        S.frame_step = int(kv.get("step", 1))
        S.render.filepath = str(out_dir / f"{tag}_")
        if kv.get("resume") == "1":  # a stopped move is taken up where it stopped: frames that are there are kept
            S.render.use_overwrite = False
        bpy.ops.render.render(animation=True)
