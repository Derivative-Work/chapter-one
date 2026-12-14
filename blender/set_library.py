"""M4, the tower library: a round room built as real shapes, each surface with its own flat-on painting.

  blender -b --python blender/set_library.py -- <still|orbit> [res=WxH] [spp=N] [tag=T] [q=0.6] [strokes=1] [frames=..]

The wall is a cylinder; the floor and ceiling are discs; a skirting ring marks where wall meets floor; every bookcase
is a box with depth standing against the wall, with the bookcase painting on its front; the window is a panel in the
wall; the lamp hangs from the ceiling as a card that turns to the camera. Strokes sample each surface's painting and
run along its lines (decisions 22, 23). q scales every stroke density: the whole room at full density does not fit in
RAM, so the orbit uses a lower q and each shot will stroke only what its camera sees. Run under scripts/capped.sh.
"""
import bisect
import json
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
lamp_img = wc.load(ROOT / f"assets/gen/cutouts/{KV.get('lamp_pic', 'surf_lamp')}.png")  # surf_lamp_s1108; lamp_pic=surf_lamp_bare: its rim trimmed (scripts/trim_rim.py), with lamp_n=735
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
BOOK_O, BOOK_UP = o.copy(), up.copy()  # the open book's middle on the slant, and the slant's normal
lect += [("book_cover", (0.80, 0.52, 0.02), tuple(o), (0.30, 0.06, 0.05), (TILT, 0, 0), "x"),
         ("book_pages_l", (0.37, 0.48, 0.045), tuple(o + Vector((-0.19, 0, 0)) + up * 0.032), (0.86, 0.77, 0.56), (TILT, 0, 0), "x"),
         ("book_pages_r", (0.37, 0.48, 0.045), tuple(o + Vector((0.19, 0, 0)) + up * 0.032), (0.86, 0.77, 0.56), (TILT, 0, 0), "x")]
for k, (name, size, loc, col, rot, ax) in enumerate(lect):
    t = wc.tex(f"paint_{name}", col, vary=0.12 if "pages" in name else 0.3, grain=0.0 if "pages" in name else 0.25, seed=60 + k)
    ob = wc.box(name, size, loc, wc.image_mat(name, t), rot=rot)
    if KV.get("page") and "pages" in name:
        # page=<picture>: the open book shows its page (human interventions 39: 'put the "chapter one" page on the
        # book'). Words from code lie on a bare sheet, never on a stroked surface (decisions 35): each stack loses its
        # top face, and with it the strokes there; a bare sheet of the stack's own paint lies in its place, and the
        # heading over the sheet on the reader's right (below, after the paint is thrown).
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.normal.z > 0.9], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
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
# lamp_n: the cells across its card. The card is cut to its outline (the room's paint is split by what each object's
# mesh covers, so a mesh wider than the lamp shows as a ring in the ceiling round it); seen large (shot 70) 200 cells
# across show as steps, and a cell to a pixel of the picture (735) does not
lamp_card, lamp_h = wc.cutout_card("lamp_card", lamp_img, 0.8, lamp_mat, n=int(KV.get("lamp_n", 200)))
wc.CARD_COVER = KV.get("cover", "0") == "1"  # cover=1: every figure's card keeps its picture's own soft edge (wc.cutout_card); the lamp's card, made above, is cut to its outline as it was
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
if KV.get("key_view") and not PAINT:
    # key_view=x,y,z,ax,ay,az,lens: the plain build from another key camera, to be repainted as a close shot's own key
    # frame (human interventions 35: a close shot on the wide key frame blew its paint up past any detail)
    kvw = [float(v) for v in KV["key_view"].split(",")]
    cam.animation_data_clear()
    cam.location, aim.location, cam.data.lens = kvw[:3], kvw[3:6], kvw[6]
S.camera = cam
TM = json.loads((ROOT / "timing/map.json").read_text())

if PAINT:
    # Decisions 24. The room takes a plate that is the repaint wherever the key camera saw the room and the clean plate
    # where the lectern, book or lamp stood in front of it; those three take the repaint itself. The bookcase fronts
    # are their own layer with finer strokes, so the spines stay spines.
    CLEAN = KV.get("clean", PAINT)
    KEY = (polar(-90, 2.5, 1.75), Vector((0, 0, 2.0)))  # the camera of the render that was repainted (orbit frame 1)
    END = (Vector((0.4, -1.7, 1.75)), Vector((0, 0.2, 1.9)))  # a push toward the lectern, inside what the key frame saw
    S.frame_end = int(KV.get("n", 96))
    cam.animation_data_clear()
    if KV.get("key_view"):  # the paint is another key frame's: thrown from its camera (see above)
        kvw = [float(v) for v in KV["key_view"].split(",")]
        KEY, cam.data.lens = (Vector(kvw[:3]), Vector(kvw[3:6])), kvw[6]
    cam.location, aim.location = KEY
    pm, k = wc.cam_matrices(cam, (1,))[0], cam.data.lens / cam.data.sensor_width  # the paint is thrown from the key camera
    START = KEY
    if KV.get("close"):  # shots 26, 41: the row from nearer, over the lectern, with a longer lens: a part of what the key frame saw
        az = float(KV.get("aim_z", 1.5))  # with a lens under 30 mm aim higher (1.72 at 24 mm), or the frame's foot passes the key frame's
        START = (Vector((0.1, -2.4, 1.75)), Vector((0, 1.3, az)))
        END = (Vector((0.25, -2.0, 1.75)), Vector((0, 1.3, az + 0.04)))
        cam.data.lens = float(KV.get("lens", 30))
    if KV.get("view"):  # any other framing inside the key frame: view=x,y,z,ax,ay,az[/x,y,z,ax,ay,az] lens=<mm>
        vs = [[float(v) for v in part.split(",")] for part in KV["view"].split("/")]
        START, END = (Vector(vs[0][:3]), Vector(vs[0][3:])), (Vector(vs[-1][:3]), Vector(vs[-1][3:]))
        cam.data.lens = float(KV.get("lens", 18))
    if KV.get("rev"):  # the move backwards: a pull back
        START, END = END, START
    PATH = None
    if KV.get("path"):
        # path=<frame>:x,y,z,ax,ay,az,lens/...: a move through several framings, eased from each to the next (shot 29:
        # wide while the books fly, then in on the row and along it, so each title and author can be read; human
        # interventions 35). Each framing lies inside what the key frame saw.
        PATH = sorted((int(t.split(":")[0]), [float(v) for v in t.split(":")[1].split(",")]) for t in KV["path"].split("/"))
        START = (Vector(PATH[0][1][:3]), Vector(PATH[0][1][3:6]))

        def path_at(f):
            for (fa, va), (fb, vb) in zip(PATH, PATH[1:]):
                if f <= fb:
                    t = min(max((f - fa) / max(fb - fa, 1), 0.0), 1.0)
                    e = t * t * (3 - 2 * t)
                    # the lens changes evenly in its logarithm: a zoom that looks even
                    return [a_ + (b_ - a_) * e for a_, b_ in zip(va[:6], vb[:6])] + [math.exp(math.log(va[6]) + (math.log(vb[6]) - math.log(va[6])) * e)]
            return PATH[-1][1]

        for f in range(1, S.frame_end + 1):
            v = path_at(f)
            cam.location, aim.location, cam.data.lens = v[:3], v[3:6], v[6]
            cam.keyframe_insert("location", frame=f)
            aim.keyframe_insert("location", frame=f)
            cam.data.keyframe_insert("lens", frame=f)
        marks = sorted({1, S.frame_end} | {f_ for f_, _v in PATH if 1 <= f_ <= S.frame_end} | {(a_[0] + b_[0]) // 2 for a_, b_ in zip(PATH, PATH[1:])})
        if "range" in KV:  # a phase of the move: stroke what its own frames see, not the whole move's (shot 29's close phase is a 95 mm view)
            ra, rb = (int(v) for v in KV["range"].split(","))
            marks = sorted({ra, rb, (ra + rb) // 2} | {m for m in marks if ra <= m <= rb})
        cams = wc.cam_matrices(cam, marks)
    else:
        for f in sorted({*range(1, S.frame_end + 1, 4), S.frame_end}):
            t = (f - 1) / (S.frame_end - 1)
            e = t * t * (3 - 2 * t)
            cam.location, aim.location = START[0].lerp(END[0], e), START[1].lerp(END[1], e)
            cam.keyframe_insert("location", frame=f)
            aim.keyframe_insert("location", frame=f)
        cams = wc.cam_matrices(cam, (1, S.frame_end // 2, S.frame_end))
    wc.activate(lamp_card)
    bpy.ops.object.visual_transform_apply()
    lamp_card.constraints.clear()
    wc.STROKES = KV.get("strokes", "1") == "1"
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    FRONT = [o for o in meshes if o.name.startswith(("lectern_", "book_"))]
    SHELVES = [o for o in meshes if o.name.startswith("case_front_")]
    ROOM = sorted([o for o in meshes if o not in FRONT and o not in SHELVES and o is not lamp_card], key=lambda o: o.name != "wall")
    front, shelves, room, lamp_ob = wc.joined("front", FRONT), wc.joined("shelves", SHELVES), wc.joined("room", ROOM), wc.joined("lamp", [lamp_card])
    paint = wc.load(ROOT / PAINT)
    front_paint, plate = wc.layers(ROOT / PAINT, ROOT / CLEAN, [front, lamp_ob], pm, k, ROOT / f"assets/gen/cutouts/{KV.get('plate_name', 'repaint_library_room_plate')}.png", inside=False)  # both fit their painting and are of several colours
    # sl=, sw=: the strokes' length and width, as parts of the usual: a close shot's own key frame is painted at a
    # finer scale than the wide one, and its strokes are as much smaller (human interventions 35: "the level of
    # detail between set/characters and foreground/background is a little jarring").
    SL_, SW_ = float(KV.get("sl", 1.0)), float(KV.get("sw", 1.0))
    # shorter strokes are laid closer, so they cover as before (the count along a metre times the length stays the same)
    wc.project_paint(room, plate, pm, k, cams, float(KV.get("dens", 46)) / SL_, 0.105 * SL_, 0.023 * SW_, 90)
    wc.project_paint(shelves, plate, pm, k, cams, float(KV.get("dens_shelves", 100)) / SL_, 0.055 * SL_, 0.012 * SW_, 92)
    wc.project_paint(front, front_paint, pm, k, cams, float(KV.get("dens_front", 120)) / SL_, 0.06 * SL_, 0.014 * SW_, 91)
    wc.project_paint(lamp_ob, front_paint, pm, k, cams, 0)  # the lamp is small and sharp-edged: the bare paint, no strokes
    if KV.get("page"):
        ey = Vector((0, math.cos(TILT), math.sin(TILT)))  # up the slant, from the page's foot to its head
        for side in (-1, 1):
            c0 = BOOK_O + Vector((side * 0.19, 0, 0)) + BOOK_UP * (0.032 + 0.0225 + 0.0008)  # just over where the stack's top was
            nx_, ny_ = 12, 16
            verts = [tuple(c0 + Vector((1, 0, 0)) * (0.37 * (ix / nx_ - 0.5)) + ey * (0.48 * (iy / ny_ - 0.5))) for iy in range(ny_ + 1) for ix in range(nx_ + 1)]
            faces = [(iy * (nx_ + 1) + ix, iy * (nx_ + 1) + ix + 1, (iy + 1) * (nx_ + 1) + ix + 1, (iy + 1) * (nx_ + 1) + ix) for iy in range(ny_) for ix in range(nx_)]
            sheet_ = wc.mesh_object(f"page_sheet_{'r' if side > 0 else 'l'}", verts, faces, [(0, 0)] * (4 * len(faces)), bpy.data.materials.new("page_sheet"))
            wc.project_paint(sheet_, front_paint, pm, k, cams, 0)
        # the heading reads from the camera's side, where the lectern's low edge and the book's foot are
        c1 = BOOK_O + Vector((0.19, 0, 0)) + BOOK_UP * (0.032 + 0.0225 + 0.0014)
        wc.tint_sheet("page_words", wc.load(ROOT / KV["page"]), [c1 + Vector((sx * 0.185, 0, 0)) + ey * (sy * 0.24) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    def sway(ob, deg):
        """Rock a card about its foot, once to two pulses of the music (a figure that sings or breathes)."""
        f0 = next(s_["start_frame"] for s_ in TM["shots"] if str(s_["id"]) == KV["shot"])
        beats = [p_ * TM["fps"] - f0 + 1 for p_ in TM["grid"]["pulses_edit_s"]]
        for f in range(1, S.frame_end + 1):
            n_ = bisect.bisect_right(beats, f) - 1
            # sway_in=<frames>: the rocking starts from rest (shot 9 carries on from shot 8's last frame, where the card stands still)
            ramp = min((f - 1) / float(KV["sway_in"]), 1.0) if KV.get("sway_in") else 1.0
            ob.rotation_euler.y = ramp * ramp * (3 - 2 * ramp) * math.radians(deg) * math.sin(math.pi * (n_ + (f - beats[n_]) / (beats[n_ + 1] - beats[n_])))
            ob.keyframe_insert("rotation_euler", frame=f)

    if KV.get("fig"):  # a figure as a flat card behind the lectern, facing the key camera (shots 8, 9, 18, 34)
        # turn=<cut-out>:<frame>,...: the figure turns by changing its card for another view of it from that frame on
        fy, fh = float(KV.get("fig_y", 0.62)), float(KV.get("fig_h", 1.86))
        views = [(KV["fig"], 1)] + [(t.split(":")[0], int(t.split(":")[1])) for t in KV.get("turn", "").split(",") if t]
        figs = [wc.figure(f"fig{j}", ROOT / f"assets/gen/cutouts/{nm}.png", fh, (float(KV.get("fig_x", 0.0)), fy, 0.0), KEY[0]) for j, (nm, _f) in enumerate(views)]
        for f in range(1, S.frame_end + 1) if len(figs) > 1 else ():
            now = max(j for j, (_n, f0) in enumerate(views) if f >= f0)
            for j, c in enumerate(figs):
                c.hide_render = c.hide_viewport = j != now
                c.keyframe_insert("hide_render", frame=f)
        if KV.get("fig_sway"):
            for c in figs:
                sway(c, float(KV["fig_sway"]))
    def rise(ob, dz, f0, f1):
        """Lift a card or a glow by dz metres between two frames, eased (a thing picked up and held high)."""
        z0 = ob.location.z
        for f in range(1, S.frame_end + 1):
            t = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
            ob.location.z = z0 + dz * t * t * (3 - 2 * t)
            ob.keyframe_insert("location", frame=f)

    CARDS = []
    for i, spec in enumerate(t for t in KV.get("cards", "").split("/") if t):  # more cards: <cut-out>,x,y,z,height[,sway degrees[,rise metres,from frame,to frame]]
        nm, *v = spec.split(",")
        ob = wc.figure(f"card_{i}", ROOT / f"assets/gen/cutouts/{nm}.png", float(v[3]), tuple(float(t) for t in v[:3]), START[0], n=int(KV.get("card_n", 180)))  # card_n: a finer outline for a close-up
        CARDS.append((ob, float(v[3]) * ob.data.materials[0].node_tree.nodes["Image Texture"].image.size[0] / ob.data.materials[0].node_tree.nodes["Image Texture"].image.size[1], float(v[3])))
        if len(v) > 4 and float(v[4]):
            sway(ob, float(v[4]))
        if len(v) > 7:
            rise(ob, float(v[5]), float(v[6]), float(v[7]))
        for t in KV.get("dim", "").split("/"):  # dim=<card>:<from frame>:<to frame>:<strength>/...: a card's own light goes down (or up) to that strength
            if t and int(t.split(":")[0]) == i:
                f0, f1, to = (float(x_) for x_ in t.split(":")[1:])
                em = next(n_ for n_ in ob.data.materials[0].node_tree.nodes if n_.type == "EMISSION")
                for f in range(1, S.frame_end + 1):
                    u = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
                    em.inputs["Strength"].default_value = 1 + (to - 1) * u * u * (3 - 2 * u)
                    em.inputs["Strength"].keyframe_insert("default_value", frame=f)
        for t in KV.get("fill", "").split("/"):  # fill=<card>:<from frame>:<to frame>/...: the card's picture comes in piece by piece, in the order its <cut-out>_order.png gives (grey: black first, white last)
            if t and int(t.split(":")[0]) == i:
                f0, f1 = (float(x_) for x_ in t.split(":")[1:])
                nt = ob.data.materials[0].node_tree
                mix = next(n_ for n_ in nt.nodes if n_.type == "MIX_SHADER")
                src = mix.inputs[0].links[0].from_socket
                when, less, mul = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeMath", "ShaderNodeMath"))
                when.image, when.extension, when.interpolation = wc.load(ROOT / f"assets/gen/cutouts/{nm}_order.png"), "CLIP", "Closest"
                when.image.colorspace_settings.name = "Non-Color"
                if src.node.inputs["Vector"].links:
                    nt.links.new(src.node.inputs["Vector"].links[0].from_socket, when.inputs["Vector"])
                less.operation, mul.operation = "LESS_THAN", "MULTIPLY"
                nt.links.new(when.outputs["Color"], less.inputs[0])
                nt.links.new(src, mul.inputs[0])
                nt.links.new(less.outputs[0], mul.inputs[1])
                nt.links.new(mul.outputs[0], mix.inputs[0])
                for f in range(1, S.frame_end + 1):
                    less.inputs[1].default_value = 1.01 * min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
                    less.inputs[1].keyframe_insert("default_value", frame=f)
        for t in KV.get("pop", "").split("/"):  # pop=<card>:<from frame>:<to frame>[:fold]/...: a pop-up card unfolds off the page, from lying on it to standing; with fold it folds back flat into the page
            if t and int(t.split(":")[0]) == i:
                f0, f1 = (int(x_) for x_ in t.split(":")[1:3])
                fold = t.split(":")[3:] == ["fold"]
                if KV.get("pop_hide", "0") == "1":  # pop_hide=1: a card lying flat is part of the page, and not there as a card (shot 25)
                    for f, hid in ((1, not fold), (f1 if fold else f0, fold)):
                        ob.hide_render = hid
                        ob.keyframe_insert("hide_render", frame=f)
                for f in range(1, S.frame_end + 1):
                    u = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0) - 1
                    e = 1 + 2.70158 * u ** 3 + 1.70158 * u ** 2  # it overshoots a little and settles, as stiff paper does
                    if fold:
                        e = 1 - (1 + u) ** 2  # down without a bounce, faster as it falls
                    ob.rotation_euler.x = math.radians(24 + 66 * e)
                    ob.scale.y = 0.3 + 0.7 * e  # folded on the page it is a third as long: it must not reach past the book's head
                    ob.keyframe_insert("rotation_euler", frame=f)
                    ob.keyframe_insert("scale", frame=f)
    for t in KV.get("slide", "").split("/"):  # slide=<card>:<metres across>:<from frame>:<to frame>/...: a card moves sideways, eased (shot 25: the boxes close up into a row)
        if t:
            ob, (dx, f0, f1) = CARDS[int(t.split(":")[0])][0], (float(x_) for x_ in t.split(":")[1:])
            x0 = ob.location.x
            for f in range(1, S.frame_end + 1):
                u = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
                ob.location.x = x0 + dx * u * u * (3 - 2 * u)
                ob.keyframe_insert("location", index=0, frame=f)
    # books=<n>,<card>,<from frame>,<to frame>/...: book n of scripts/covers.py flies to that card's hands (shots 29, 30);
    # hands=<across>,<up>: where a card's hands are, as parts of its picture's width and height.
    # open=<book>,<from frame>,<to frame>: that book's cover swings open on its fold, on the one page inside.
    # Each is a pamphlet built as the few sheets it is (wc.booklet; scripts/covers.py; human interventions 37: "these
    # are not clearly pamphlets -- make it so we can see the depth too"): a paper cover stapled round two leaves, or
    # for the first title one folded sheet; limp, its head falling forward, its leaves apart at the fore-edge, and
    # held turned a little (book_turn= degrees) so that its edge is seen with its cover. It flaps as it flies.
    BOOKS, BH = [], float(KV.get("book_h", 0.27))
    HX, HY = (float(t) for t in KV.get("hands", "0.12,0.69").split(","))
    TURN = math.radians(float(KV.get("book_turn", -28)))  # its fore-edge toward the camera: the leaves show behind the cover
    code = lambda n_: wc.load(ROOT / f"assets/gen/code/{n_}.png")
    forms = json.loads((ROOT / "config/sleeve.json").read_text())["books_29"]
    bpy.context.view_layer.update()
    for j, spec in enumerate(t for t in KV.get("books", "").split("/") if t):
        n, ci, f0, f1 = (int(t) for t in spec.split(","))
        holder, hw, hh = CARDS[ci]
        rest = holder.matrix_world @ Vector(((HX - 0.5) * hw, HY * hh - BH * 0.3, 0.035 + 0.002 * j))  # held a third of the way up its height, just this side of the hands
        bw = BH * 600 / 840
        if forms[n]["form"] == "sheet":  # one sheet folded once: its front half and its back half
            mats = [wc.two_faced(f"book{j}_front", code(f"book_{n}"), code("book_blank")), wc.two_faced(f"book{j}_back", code("book_blank"), code("book_blank"))]
            gapes, bends = [math.radians(16), 0.0], [0.05, 0.0]
        else:
            inner = [] if KV.get("open") and int(KV["open"].split(",")[0]) == j else [wc.two_faced(f"book{j}_leaf", code("pamphlet_leaf"), code("pamphlet_leaf_back"))]
            mats = [wc.two_faced(f"book{j}_cover", code(f"pamphlet_{n}"), code(f"pamphlet_{n}_in"))] + inner \
                + [wc.two_faced(f"book{j}_page", code("book_page"), code("pamphlet_leaf_back")), wc.two_faced(f"book{j}_backcover", code(f"pamphlet_{n}_in"), code(f"pamphlet_{n}_in"))]
            gapes = [math.radians(g_) for g_ in ((9, 3, 0) if len(mats) == 3 else (10, 6, 3, 0))]
            bends = [0.05, 0.03, 0.02, 0.0][:len(mats) - 1] + [0.0]
        gapes = [g_ * float(KV.get("book_gape", 1.0)) for g_ in gapes]  # how far its leaves stand apart at the fore-edge
        book, leaves = wc.booklet(f"book_{j}", [(m_, 0.0, b_) for m_, b_ in zip(mats, bends)], bw, BH, droop=float(KV.get("book_droop", 0.1)))
        d_ = Vector(START[0]) - rest
        yaw, src = math.atan2(d_.x, -d_.y) + TURN, Vector((-3.7, 1.0 - 0.3 * (j % 3), 1.7 + 0.3 * (j % 2)))  # from behind the left bookcase's face: off the shelves, unseen until it flies
        for f in range(1, S.frame_end + 1):
            t = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
            e = 1 - (1 - t) ** 2  # fast off the shelf, slowing into the hands
            book.location = src.lerp(rest, e) + Vector((0, 0, 0.45 * math.sin(math.pi * t)))
            book.rotation_euler = (math.radians(90) + 0.7 * (1 - e), 1.6 * (1 - e), yaw + 9.42 * (1 - e))  # it tumbles and comes to rest upright, its cover to the camera
            book.keyframe_insert("location", frame=f)
            book.keyframe_insert("rotation_euler", frame=f)
            flap = (1 - e) * abs(math.sin(math.pi * 3.5 * t)) + 0.5 * math.exp(-max(f - f1, 0) / 3.0) * math.cos(max(f - f1, 0) * 1.1) * (t >= 1)  # open and shut in the air; a last flutter as it is caught
            for leaf, g_ in zip(leaves, gapes):
                leaf.rotation_euler.y = -(g_ * (1 + 5.0 * flap) + math.radians(40) * flap * (g_ > 0))
                leaf.keyframe_insert("rotation_euler", frame=f)
        BOOKS.append((book, rest, yaw, leaves, gapes))
    if KV.get("open"):
        # open=<book>,<from frame>,<to frame>: its cover swings open on its fold and stays on it (human interventions
        # 37: "the cover is coming off the book as it opens": the old cover was a card whose inside was the page's
        # own paper, so the open cover read as more page). The cover's inside is its own tinted stock; inside is the
        # one page and the back cover behind it.
        j, f0, f1 = (int(t) for t in KV["open"].split(","))
        book, rest, yaw, leaves, gapes = BOOKS[j]
        wide = math.radians(float(KV.get("open_to", 142)))
        for f in range(1, S.frame_end + 1):
            if f < f0:
                continue
            t = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
            u = t - 1
            e = 1 + 2.2 * u ** 3 + 1.2 * u ** 2  # it goes a little past and settles, as a paper cover does
            leaves[0].rotation_euler.y = -(gapes[0] + (wide - gapes[0]) * e)
            leaves[0].keyframe_insert("rotation_euler", frame=f)
    if KV.get("glow"):  # a soft light: glow=x,y,z,radius,strength glow_rgb=r,g,b [glow_rise=metres,from,to] [glow_to=strength,from,to]
        gv = [float(t) for t in KV["glow"].split(",")]
        g_ob = wc.glow("glow", tuple(gv[:3]), gv[3], colour=tuple(float(t) for t in KV.get("glow_rgb", "1.0,0.9,0.62").split(",")), strength=gv[4], toward=START[0])
        if KV.get("glow_rise"):
            rise(g_ob, *(float(t) for t in KV["glow_rise"].split(",")))
        if KV.get("glow_to"):  # it brightens
            g1, f0, f1 = (float(t) for t in KV["glow_to"].split(","))
            mu = next(n_ for n_ in g_ob.data.materials[0].node_tree.nodes if n_.type == "MATH" and n_.operation == "MULTIPLY")
            for f in range(1, S.frame_end + 1):
                t = min(max((f - f0) / max(f1 - f0, 1), 0.0), 1.0)
                mu.inputs[1].default_value = gv[4] + (g1 - gv[4]) * t * t * (3 - 2 * t)
                mu.inputs[1].keyframe_insert("default_value", frame=f)
    if KV.get("window"):  # shot 8: the room seen through a dark arched opening 0.6 m before the key camera, which the camera goes up to
        cx, cy, cz, hw = KEY[0].x, KEY[0].y + 0.6, KEY[0].z + 0.06, 0.22
        hole = [(-hw, -0.27), (hw, -0.27), (hw, 0.05)] + [(hw * math.cos(math.radians(a_)), 0.05 + hw * math.sin(math.radians(a_))) for a_ in range(10, 180, 10)] + [(-hw, 0.05)]
        n_h = len(hole)
        verts = [(cx + x_, cy, cz + z_) for x_, z_ in hole] + [(cx + 14 * x_, cy, cz + 14 * z_) for x_, z_ in hole]
        faces = [(i, (i + 1) % n_h, n_h + (i + 1) % n_h, n_h + i) for i in range(n_h)]
        wm = bpy.data.materials.new("window_dark")
        wm.use_nodes = True
        wm.node_tree.nodes.remove(wm.node_tree.nodes["Principled BSDF"])
        we = wm.node_tree.nodes.new("ShaderNodeEmission")
        we.inputs["Color"].default_value = (0.012, 0.012, 0.035, 1)
        wm.node_tree.links.new(we.outputs[0], wm.node_tree.nodes["Material Output"].inputs["Surface"])
        wf = wc.mesh_object("window_frame", verts, faces, [(0, 0)] * (4 * len(faces)), wm)
        # seen by the camera only: dark and close before the room, it stood between the strokes and the white world and
        # greyed the open book's pages, which were then pale again at the cut to shot 9 (human interventions 37: "8-9:
        # smooth this transition"; CLAUDE.md, production log 69)
        wf.visible_shadow = wf.visible_diffuse = wf.visible_glossy = wf.visible_transmission = wf.visible_volume_scatter = False
    if KV.get("cast") == "24":  # shots 24, 26, 41, 66: a row of identical Engineers across the room behind the lectern
        # Each is three cards, the poses of scripts/pump.py, shown one at a time: the fist is down, and goes up on each
        # word of the shot's shout (timing/map.json) and stays up for a third of a second. All five move as one.
        first = next(s_["start_frame"] for s_ in TM["shots"] if str(s_["id"]) == KV["shot"])
        hits = sorted(w["frame"] - first + 1 for l in TM["lines"] if l["text"] in ("Chapter one!", "No spoilers!") for w in l["words"] if first <= w["frame"] < first + S.frame_end)
        print("the shout's words fall on frames", hits)

        def fist(f):
            return max((2 if 0 <= f - h < 8 else 1 if -2 <= f - h < 11 else 0) for h in hits) if hits else 2

        for i, x_ in enumerate((-1.9, -0.95, 0.0, 0.95, 1.9)):  # clear of the bookcases to either side
            cards = [wc.figure(f"shout_{i}_{j}", ROOT / f"assets/gen/cutouts/fig_engineer_shout_pump{j}.png", 2.05, (x_, float(KV.get("row_y", 1.3)), 0.0), (x_, -9.0, 0.0), trim=int(KV.get("trim", 1))) for j in range(3)]
            for f in range(1, S.frame_end + 1):
                for j, c in enumerate(cards):
                    c.hide_render = c.hide_viewport = j != fist(f)
                    c.keyframe_insert("hide_render", frame=f)
    if KV.get("cast") == "32":  # shot 32: the same row, saluting, hand on heart; they hold still
        for i, x_ in enumerate((-1.9, -0.95, 0.0, 0.95, 1.9)):
            wc.figure(f"salute_{i}", ROOT / "assets/gen/cutouts/fig_engineer_salute_bare.png", 1.84, (x_, float(KV.get("row_y", 1.3)), 0.0), (x_, -9.0, 0.0), trim=int(KV.get("trim", 1)))
    wc.paint_light()

wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / ("renders/m4/library_repaint.blend" if PAINT else "renders/m4/library.blend")))
wc.render("anim" if MODE in ("orbit", "anim") else "still", KV, ROOT / "renders/m4/library", KV.get("tag", "p"))
