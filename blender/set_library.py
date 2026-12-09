"""M4, the tower library: a round room built as real shapes, each surface with its own flat-on painting.

  blender -b --python blender/set_library.py -- <still|orbit> [res=WxH] [spp=N] [tag=T] [q=0.6] [strokes=1] [frames=..]

The wall is a cylinder; the floor and ceiling are discs; a skirting ring marks where wall meets floor; every bookcase
is a box with depth standing against the wall, with the bookcase painting on its front; the window is a panel in the
wall; the lamp hangs from the ceiling as a card that turns to the camera. Strokes sample each surface's painting and
run along its lines (decisions 22, 23). q scales every stroke density: the whole room at full density does not fit in
RAM, so the orbit uses a lower q and each shot will stroke only what its camera sees. Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 0.6))
PAINT = KV.get("paint")  # a repaint of this set's render, projected back from the camera it was rendered from (decisions 24)
S = wc.start("m4_library", frames=144, strokes=KV.get("strokes", "1") == "1" and not PAINT)
R, HC = 3.3, 3.6
# The agent's picks of the surface paintings (production log 34). The bookcase is cropped to its frame and the lamp cut out.
SURF = {"surf_stone_wall": 1109, "surf_floor": 1109, "surf_ceiling": 1109, "surf_window": 1109}
SURF.update({k: int(v) for k, v in (x.split(":") for x in KV.get("surf", "").split(",") if x)})
img = {k: wc.load(wc.still(k, f"{k}_s{s}")) for k, s in SURF.items()}
img["surf_bookcase"] = wc.load(ROOT / "assets/gen/cutouts/surf_bookcase_crop.png")  # surf_bookcase_s1109
lamp_img = wc.load(ROOT / "assets/gen/cutouts/surf_lamp.png")  # surf_lamp_s1108
BAY_W, BAY_H, BAY_D = 1.3, 2.35, 0.38  # the painted bookcase's proportions
OPENINGS = [(0.15, 0.265), (0.305, 0.425), (0.47, 0.59), (0.635, 0.755), (0.79, 0.905)]  # the painted rows of books, from the top
SHELF_D, RIM_D = 0.11, 0.14  # how far the books sit back; how far the frame stands off the body
BAYS = [-60 + 23.5 * i for i in range(7)] + [157 + 23.5 * i for i in range(4)]  # degrees; the door is at -90
WIN_A, WIN_W, WIN_H, WIN_Z = 119.0, 1.4, 2.1, 0.95  # the window: angle, size, sill height


def polar(a_deg, r, z):
    a = math.radians(a_deg)
    return Vector((r * math.cos(a), r * math.sin(a), z))


# ---- wall: inner face of a cylinder, the stone painting four times round (mirrored, so the joins match) ----
wall_img = wc.tiled("wall_tiled", img["surf_stone_wall"], nx=4, ny=1)
NA, NZ = 240, 44
behind = lambda a: any(abs((a - b + 180) % 360 - 180) < math.degrees(BAY_W / 2 / R) - 0.8 for b in BAYS)  # noqa: E731
verts = [tuple(polar(360 * i / NA, R, HC * j / NZ)) for j in range(NZ + 1) for i in range(NA)]
faces, uvs = [], []
for j in range(NZ):
    for i in range(NA):
        if behind(360 * (i + 0.5) / NA) and HC * (j + 1) / NZ < BAY_H - 0.05:
            continue  # hidden behind a bookcase: no wall, no strokes
        a, b = j * NA + i, j * NA + (i + 1) % NA
        faces.append((b, a, a + NA, b + NA))  # facing inward
        uvs += [((i + 1) / NA, j / NZ), (i / NA, j / NZ), (i / NA, (j + 1) / NZ), ((i + 1) / NA, (j + 1) / NZ)]
wall = wc.mesh_object("wall", verts, faces, uvs, wc.image_mat("wall", wall_img))
wc.strokes(wall, image=wall_img, density=46 * Q, length=0.16, width=0.036, seed=1,
           flow=wc.image_flow(wall_img, lambda u, v: polar(360 * u, R - 0.004, HC * v), spacing=14, half=False))

# ---- floor and ceiling: discs with planar paintings ----
def disc(name, z, image, up, seed, dens):
    n = 72
    verts = [((ix / n - 0.5) * 2 * R, (iy / n - 0.5) * 2 * R, z) for iy in range(n + 1) for ix in range(n + 1)]
    faces, uvs = [], []
    for iy in range(n):
        for ix in range(n):
            cx, cy = ((ix + 0.5) / n - 0.5) * 2 * R, ((iy + 0.5) / n - 0.5) * 2 * R
            if math.hypot(cx, cy) > R + 0.06:
                continue
            a = iy * (n + 1) + ix
            f = (a, a + 1, a + n + 2, a + n + 1)
            uv = [(ix / n, iy / n), ((ix + 1) / n, iy / n), ((ix + 1) / n, (iy + 1) / n), (ix / n, (iy + 1) / n)]
            faces.append(f if up else f[::-1])
            uvs += uv if up else uv[::-1]
    ob = wc.mesh_object(name, verts, faces, uvs, wc.image_mat(name, image))
    wc.strokes(ob, image=image, density=dens * Q, length=0.2, width=0.045, seed=seed,
               flow=wc.image_flow(image, lambda u, v: ((u - 0.5) * 2 * R, (v - 0.5) * 2 * R, z), spacing=16))
    return ob


floor = disc("floor", 0.0, img["surf_floor"], True, 2, 40)
ceiling = disc("ceiling", HC, img["surf_ceiling"], False, 3, 30)

# ---- skirting: a dark wooden band where the wall meets the floor ----
wood_dark = (0.16, 0.08, 0.04)
NS = 120
verts = [tuple(polar(360 * i / NS, R - 0.035, z)) for z in (0.0, 0.14) for i in range(NS)]
faces = [((i + 1) % NS, i, i + NS, (i + 1) % NS + NS) for i in range(NS)]
uvs = [uv for i in range(NS) for uv in (((i + 1) / NS, 0), (i / NS, 0), (i / NS, 1), ((i + 1) / NS, 1))]
skirt_tex = wc.tex("paint_skirting", wood_dark, vary=0.3, grain=0.2, seed=4)
skirt = wc.mesh_object("skirting", verts, faces, uvs, wc.image_mat("skirting", skirt_tex))
wc.strokes(skirt, image=skirt_tex, density=60 * Q, length=0.14, width=0.03, seed=4,
           flow=[[tuple(polar(360 * (i + k / 4) / 24, R - 0.04, 0.07)) for k in range(5)] for i in range(24)])

# ---- bookcases: boxes with depth against the wall, the painting on the front ----
case_tex = wc.tex("paint_case", wood_dark, vary=0.3, grain=0.3, seed=5)
case_mat, front_mat = wc.image_mat("case_wood", case_tex), wc.image_mat("case_front", img["surf_bookcase"])
rc = math.sqrt(R * R - (BAY_W / 2) ** 2)  # the back corners touch the wall
for k, a in enumerate(BAYS):
    rot = (0, 0, math.radians(a + 90))  # local x along the wall, local -y toward the room's centre
    body = wc.box(f"case_{k}", (BAY_W, BAY_D, BAY_H), tuple(polar(a, rc - BAY_D / 2, BAY_H / 2)), case_mat, rot=rot)
    wc.strokes(body, image=case_tex, density=50 * Q, length=0.14, width=0.03, seed=20 + k, flow=wc.grain(body, "z"))
    front = wc.grid_plane(f"case_front_{k}", BAY_W, BAY_H, 32, 70, front_mat)
    for v in front.data.vertices:  # shelves with depth: the books sit back from the frame, the rim folds back to the body
        u, t = v.co.x / BAY_W + 0.5, 1 - v.co.y / BAY_H  # t from the top, as OPENINGS
        if 0.125 < u < 0.875 and any(lo < t < hi for lo, hi in OPENINGS):
            v.co.z = -SHELF_D
        if min(u, 1 - u) < 0.5 / 32 or min(t, 1 - t) < 0.5 / 70:
            v.co.z = -RIM_D
    front.location = polar(a, rc - BAY_D - RIM_D, 0.0)
    front.rotation_euler = (math.radians(90), 0, math.radians(a - 90))  # up is z, facing the centre, reading left to right from inside
    bpy.context.view_layer.update()
    mw = front.matrix_world.copy()
    wc.strokes(front, image=img["surf_bookcase"], density=130 * Q, length=0.06, width=0.013, seed=40 + k,
               flow=wc.image_flow(img["surf_bookcase"], lambda u, v, mw=mw: mw @ Vector(((u - 0.5) * BAY_W, v * BAY_H, 0.0)), spacing=12))

# ---- window: a panel in the wall, lit from behind as dusk ----
wrc = math.sqrt(R * R - (WIN_W / 2) ** 2) - 0.012
win = wc.grid_plane("window", WIN_W, WIN_H, 26, 40, wc.image_mat("window", img["surf_window"], emit=0.06))
win.location, win.rotation_euler = polar(WIN_A, wrc, WIN_Z), (math.radians(90), 0, math.radians(WIN_A - 90))
bpy.context.view_layer.update()
mw = win.matrix_world.copy()
wc.strokes(win, image=img["surf_window"], density=80 * Q, length=0.09, width=0.02, seed=6,
           flow=wc.image_flow(img["surf_window"], lambda u, v: mw @ Vector(((u - 0.5) * WIN_W, v * WIN_H, 0.0)), spacing=10))
# no separate sill: the window painting has its own stone surround and sill

# ---- lectern and book (as approved in M2), in the middle of the room ----
TILT = math.radians(24)
wood = (0.36, 0.18, 0.07)
lect = [("lectern_base", (0.62, 0.5, 0.08), (0, 0, 0.04), wood_dark, (0, 0, 0), "x"), ("lectern_post", (0.34, 0.26, 0.98), (0, 0.02, 0.57), wood, (0, 0, 0), "z"),
        ("lectern_top", (0.92, 0.62, 0.05), (0, -0.02, 1.12), (0.22, 0.10, 0.045), (TILT, 0, 0), "x"), ("lectern_lip", (0.92, 0.04, 0.06), (0, -0.30, 1.01), wood, (TILT, 0, 0), "x")]
up = Vector((0, -math.sin(TILT), math.cos(TILT)))  # the slanted top's normal
o = Vector((0, -0.03, 1.155))
lect += [("book_cover", (0.80, 0.52, 0.02), tuple(o), (0.30, 0.06, 0.05), (TILT, 0, 0), "x"),
         ("book_pages_l", (0.37, 0.48, 0.045), tuple(o + Vector((-0.19, 0, 0)) + up * 0.032), (0.86, 0.77, 0.56), (TILT, 0, 0), "x"),
         ("book_pages_r", (0.37, 0.48, 0.045), tuple(o + Vector((0.19, 0, 0)) + up * 0.032), (0.86, 0.77, 0.56), (TILT, 0, 0), "x")]
for k, (name, size, loc, col, rot, ax) in enumerate(lect):
    t = wc.tex(f"paint_{name}", col, vary=0.12 if "pages" in name else 0.3, grain=0.0 if "pages" in name else 0.25, seed=60 + k)
    ob = wc.box(name, size, loc, wc.image_mat(name, t), rot=rot)
    wc.strokes(ob, image=t, density=(110 if "pages" in name else 80) * Q, length=0.08 if "pages" in name else 0.11, width=0.024, seed=60 + k, flow=wc.grain(ob, ax), smooth=4)

# ---- light: a warm lamp over the middle, dusk from the window, a low even fill ----
S.world = bpy.data.worlds.new("fill")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.30, 0.34, 0.75, 1)  # indigo: what the lamp does not reach goes blue
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = float(KV.get("world", 0.35))
for o_ in (ceiling, wall):  # the room is closed: let the fill in through the shell
    o_.visible_shadow = o_.visible_diffuse = False
for o_ in bpy.data.objects:
    if o_.name in ("ceiling - Brushstrokes", "wall - Brushstrokes"):
        o_.visible_shadow = o_.visible_diffuse = False
bpy.ops.object.light_add(type="SPOT", location=(0, 0, 3.3))  # under a shade: a pool below, shadow above
lamp = bpy.context.object
lamp.name = "lamp_light"
lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = float(KV.get("lamp", 800)), (1.0, 0.72, 0.38), 0.25
lamp.data.spot_size, lamp.data.spot_blend = math.radians(150), 0.9
bpy.ops.object.light_add(type="AREA", location=tuple(polar(WIN_A, wrc - 0.3, WIN_Z + WIN_H / 2)), rotation=(math.radians(90), 0, math.radians(WIN_A + 90)))
dusk = bpy.context.object
dusk.name = "dusk"
dusk.data.energy, dusk.data.size, dusk.data.color = 120, 1.0, (0.36, 0.42, 1.0)

# ---- cameras ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"

# ---- the lamp: a cut-out card hanging from the ceiling, turning on its chain to face the camera ----
lamp_mat = wc.image_mat("lamp_card", lamp_img, alpha=True, emit=1.2)
lamp_card, lamp_h = wc.cutout_card("lamp_card", lamp_img, 0.8, lamp_mat)
lamp_card.location, lamp_card.rotation_euler = (0, 0, HC - lamp_h), (math.radians(90), 0, 0)
lt = lamp_card.constraints.new("LOCKED_TRACK")
lt.target, lt.track_axis, lt.lock_axis = cam, "TRACK_Z", "LOCK_Y"
lamp.location = (0, 0, HC - lamp_h - 0.15)

bpy.ops.object.empty_add(location=(0, 0, 2.0))
aim = bpy.context.object
aim.name = "aim"
cam.data.lens = 18
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
if MODE == "orbit" or ("frames" in KV and not PAINT):  # a full turn just inside the wall, looking across the room
    for f in range(1, S.frame_end + 2, 8):
        cam.location = tuple(polar(-90 + 360 * (f - 1) / S.frame_end, 2.5, 1.75))
        cam.keyframe_insert("location", frame=f)
else:
    cam.location = tuple(polar(float(KV.get("cam_a", -90)), float(KV.get("cam_r", 2.6)), 1.75))
S.camera = cam

if PAINT:
    # Two layers (decisions 24): the room takes the clean plate (the repaint with the lectern and lamp painted out), so
    # nothing in front leaves its picture on what is behind it; the lectern, book and lamp take the repaint itself.
    import bmesh
    CLEAN = KV.get("clean", PAINT)
    KEY = (polar(-90, 2.5, 1.75), Vector((0, 0, 2.0)))  # the camera of the render that was repainted (orbit frame 1)
    END = (Vector((0.4, -1.7, 1.75)), Vector((0, 0.2, 1.9)))  # a push toward the lectern that stays inside what the key frame saw
    S.frame_end = int(KV.get("n", 96))
    cam.animation_data_clear()
    for f in range(1, S.frame_end + 1, 4):
        t = (f - 1) / (S.frame_end - 1)
        e = t * t * (3 - 2 * t)
        cam.location, aim.location = KEY[0].lerp(END[0], e), KEY[1].lerp(END[1], e)
        cam.keyframe_insert("location", frame=f)
        aim.keyframe_insert("location", frame=f)
    mats = []
    for f in (1, S.frame_end):
        S.frame_set(f)
        bpy.context.view_layer.update()
        mats.append(cam.matrix_world.copy())
    S.frame_set(1)
    bpy.context.view_layer.update()
    pm = mats[0]
    k = cam.data.lens / cam.data.sensor_width
    th, tv = 18 / cam.data.lens * 1.12, 18 / cam.data.lens * 9 / 16 * 1.12
    cinv = [m.inverted() for m in mats]
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    wc.activate(lamp_card)
    bpy.ops.object.visual_transform_apply()
    lamp_card.constraints.clear()

    def joined(name, obs):
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        ob = obs[0]
        ob.name = name
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)  # finer faces: less stretch
        bm.to_mesh(ob.data)
        bm.free()
        return ob

    def seen_from(p):
        for ci in cinv:
            c = ci @ p
            if c.z < -0.05 and abs(c.x) < -c.z * th and abs(c.y) < -c.z * tv:
                return True
        return False

    def projected(ob, path, dens, length, width, seed):
        """Project the painting at path onto ob from the key camera; stroke what the move sees, along its lines."""
        pimg = wc.load(ROOT / path) if isinstance(path, (str, Path)) else path
        pmat = bpy.data.materials.new("paint_" + ob.name)
        pmat.use_nodes = True
        nt = pmat.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        t_, e_ = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
        t_.image, t_.extension = pimg, "EXTEND"
        nt.links.new(t_.outputs["Color"], e_.inputs["Color"])
        nt.links.new(e_.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
        ob.data.materials.clear()
        ob.data.materials.append(pmat)
        ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
        for l in list(ob.data.uv_layers):
            ob.data.uv_layers.remove(l)
        uv = ob.data.uv_layers.new(name="proj").data
        inv, asp = pm.inverted() @ ob.matrix_world, pimg.size[0] / pimg.size[1]
        vc = [inv @ v.co for v in ob.data.vertices]
        for loop in ob.data.loops:
            c = vc[loop.vertex_index]
            z = min(c.z, -0.05)
            uv[loop.index].uv = (0.5 + c.x / -z * k, 0.5 + c.y / -z * k * asp)
        bpy.context.view_layer.update()
        rgb = wc.pixels(pimg)[::2, ::2, :3]
        s_inv, flow = ob.matrix_world.inverted(), []
        o_loc = s_inv @ pm.translation
        for line in wc.brush_flow.streamlines(rgb, spacing=10, sigma=3):
            pts = []
            for u, v in line:
                d = pm.to_3x3() @ Vector(((u - 0.5) / k, (v - 0.5) / (k * asp), -1.0))
                hit, loc, _n, _i = ob.ray_cast(o_loc, (s_inv.to_3x3() @ d).normalized())
                if not hit:
                    if len(pts) >= 4:
                        flow.append(pts)
                    pts = []
                    continue
                pts.append(tuple(ob.matrix_world @ loc))
            if len(pts) >= 4:
                flow.append(pts)
        bpy.ops.object.select_all(action="DESELECT")
        wc.activate(ob)
        bpy.ops.object.duplicate()
        seen = bpy.context.object
        seen.name = ob.name + "_seen"
        bm = bmesh.new()
        bm.from_mesh(seen.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen_from(seen.matrix_world @ f.calc_center_median())], context="FACES")
        bm.to_mesh(seen.data)
        bm.free()
        print(seen.name, "faces", len(seen.data.polygons), "area", round(sum(p.area for p in seen.data.polygons), 1), "flow", len(flow), flush=True)
        bs = wc.strokes(seen, image=pimg, density=dens, length=length, width=width, seed=seed, flow=flow, smooth=3, hide_surface=True)
        for o in (ob, bs):
            if o:
                o.visible_shadow = o.visible_diffuse = False

    wc.STROKES = KV.get("strokes", "1") == "1"
    FRONT = [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith(("lectern_", "book_")) or o.name == "lamp_card")]
    BACK = [o for o in bpy.data.objects if o.type == "MESH" and o not in FRONT]
    BACK.sort(key=lambda o: o.name != "wall")
    front, back = joined("front", FRONT), joined("room", BACK)
    # The room's plate: the repaint itself wherever the key camera saw the room, and the clean plate (matched to the
    # repaint's colours) only where the lectern, book or lamp stood in front of it.
    import numpy as np
    A, B = wc.pixels(wc.load(ROOT / PAINT)).copy(), wc.pixels(wc.load(ROOT / CLEAN)).copy()
    hh, ww = A.shape[:2]
    mh, mw = hh // 4, ww // 4
    f_inv = front.matrix_world.inverted()
    f_o, asp_ = f_inv @ pm.translation, ww / hh
    mask = np.zeros((mh, mw), np.float32)
    for y in range(mh):
        for x in range(mw):
            d = pm.to_3x3() @ Vector((((x + 0.5) / mw - 0.5) / k, (0.5 - (y + 0.5) / mh) / (k * asp_), -1.0))
            if front.ray_cast(f_o, (f_inv.to_3x3() @ d).normalized())[0]:
                mask[y, x] = 1
    grown = mask.copy()
    for dy in range(-5, 6):  # the painted lectern is a little larger than the built one: grow the mask 20 px
        for dx in range(-5, 6):
            grown = np.maximum(grown, np.roll(np.roll(mask, dy, 0), dx, 1))
    for ax in (0, 1):  # and feather it
        grown = sum(np.roll(grown, d, ax) for d in range(-2, 3)) / 5
    m = np.repeat(np.repeat(grown, 4, 0), 4, 1)[:hh, :ww, None]
    keep = m[..., 0] < 0.01
    for c in range(3):
        B[..., c] = (B[..., c] - B[..., c][keep].mean()) / (B[..., c][keep].std() + 1e-6) * A[..., c][keep].std() + A[..., c][keep].mean()
    mixed = np.clip(A * (1 - m) + B * m, 0, 1)
    mixed[..., 3] = 1
    mim = bpy.data.images.new("room_plate", ww, hh)
    mim.pixels.foreach_set(np.ascontiguousarray(mixed[::-1]).ravel())
    mim.filepath_raw, mim.file_format = str(ROOT / "assets/gen/cutouts/repaint_library_room_plate.png"), "PNG"
    mim.save()
    print("room plate: clean plate used on", round(float(m.mean()) * 100, 1), "% of the picture", flush=True)
    projected(back, mim, float(KV.get("dens", 62)), 0.085, 0.019, 90)
    projected(front, PAINT, float(KV.get("dens_front", 120)), 0.06, 0.014, 91)
    # the paint carries the light: a flat white world that every surface sees through the set
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / ("renders/m4/library_repaint.blend" if PAINT else "renders/m4/library.blend")))
wc.render("anim" if MODE in ("orbit", "anim") else "still", KV, ROOT / "renders/m4/library", KV.get("tag", "p"))
