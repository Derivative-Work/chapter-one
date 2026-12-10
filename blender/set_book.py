"""M4, the book on the lectern, close: the open book seen from above the reader's side. Shots 5, 19, 20, 35, 40, 64,
76 and 77.

  blender -b --python blender/set_book.py -- plate [res=1536x864]            the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_book.py -- <still|anim> paint=<repaint> shot=<id> [n=<frames>] [frames=..]

Built (decisions 23): the library's lectern (the same sizes as blender/set_library.py) on a boarded floor, and on its
slanted top the book, open at chapter one: a thin read side on the left, the thick unread side on the right, a
ribbon in the gutter running out over the foot of the page. Every page is blank in the paint; the page's words are
laid over it from code (scripts/page.py, config/sleeve.json), as the slide's are.

What moves is paper theatre (brief: flat when it's an object): pages are stiff sheets that turn about the gutter, the
cover's left half swings shut the same way, a hand is a flat card lying on the page, a shadow is a dark sheet that
lets the paint through. Run under scripts/capped.sh.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

MODE, KV = wc.args()
PAINT, PLATE, SHOT = KV.get("paint"), MODE == "plate", KV.get("shot", "")
S = wc.start("m4_book", frames=int(KV.get("n", 96)), strokes=False)
N = S.frame_end
TILT = math.radians(24)
EX, EY, UP = Vector((1, 0, 0)), Vector((0, math.cos(TILT), math.sin(TILT))), Vector((0, -math.sin(TILT), math.cos(TILT)))
O = Vector((0, -0.03, 1.155))  # the middle of the book's boards, as in the library
T_R, T_L = 0.07, 0.016  # the unread side's thickness and the read side's
H_R, H_L = 0.01 + T_R, 0.01 + T_L  # the top of each side above the boards' middle
PW, PH = 0.37, 0.48  # a page


def P(x, y, h=0.0):
    """A point in the book's own frame: x across (right is the unread side), y up the page, h off the boards."""
    return O + EX * x + EY * y + UP * h


def frame_at(x, y, h):
    """The book's frame as a matrix with its origin at P(x, y, h): a thing given this matrix lies on the page."""
    m = Matrix.Identity(4)
    for i, v in enumerate((EX, EY, UP, P(x, y, h))):
        for j in range(3):
            m[j][i] = v[j]
    return m


wood, wood_d = wc.flat_mat("wood", (0.36, 0.18, 0.07)), wc.flat_mat("wood_dark", (0.16, 0.09, 0.05))
board, paper, silk = wc.flat_mat("board", (0.30, 0.06, 0.05)), wc.flat_mat("paper", (0.86, 0.77, 0.56)), wc.flat_mat("ribbon", (0.55, 0.05, 0.06))
floor_m = wc.flat_mat("floor", (0.42, 0.22, 0.09))

# ---- the floor and the lectern ----
STAND = [wc.box("floor", (7.0, 7.0, 0.02), (0, 0, -0.01), floor_m, cuts=6),
         wc.box("lectern_base", (0.62, 0.5, 0.08), (0, 0, 0.04), wood_d), wc.box("lectern_post", (0.34, 0.26, 0.98), (0, 0.02, 0.57), wood),
         wc.box("lectern_top", (0.92, 0.62, 0.05), (0, -0.02, 1.12), wood, rot=(TILT, 0, 0)), wc.box("lectern_lip", (0.92, 0.04, 0.06), (0, -0.30, 1.01), wood, rot=(TILT, 0, 0))]

# ---- the book: two boards, two blocks of pages, the ribbon ----
RIGHT = [wc.obox("board_r", P(0.2, 0, 0), EX, EY, UP, (0.40, 0.52, 0.02), board), wc.obox("pages_r", P(0.19, 0, 0.01 + T_R / 2), EX, EY, UP, (PW, PH, T_R), paper, cuts=3)]
LEFT = [wc.obox("board_l", P(-0.2, 0, 0), EX, EY, UP, (0.40, 0.52, 0.02), board), wc.obox("pages_l", P(-0.19, 0, 0.01 + T_L / 2), EX, EY, UP, (PW, PH, T_L), paper, cuts=3)]
# the ribbon: down the gutter between the two sides, over the foot of the boards, across the lectern's top and off its lip
# (it stays where it is when the book is shut on it: it marks chapter one)
path = [(0.0, 0.25, H_L + 0.004), (0.0, 0.0, H_L + 0.004), (0.001, -0.236, H_L + 0.004), (0.002, -0.246, H_L - 0.004), (0.003, -0.262, 0.013),
        (0.004, -0.268, -0.008), (0.006, -0.29, -0.0095), (0.008, -0.318, -0.0095), (0.009, -0.345, -0.03), (0.01, -0.35, -0.2)]
rv = [P(x + s * 0.008, y, h) for x, y, h in path for s in (-1, 1)]
ribbon = wc.solid("ribbon", rv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)], silk, cuts=1)


def sheet(name, side, h, nx=20, ny=14):
    """One page as a stiff sheet that turns about the gutter: its own frame is the book's, its origin on the gutter."""
    verts = [(side * (0.004 + PW * ix / nx), PH * (iy / ny - 0.5), 0.0) for iy in range(ny + 1) for ix in range(nx + 1)]
    faces = [(iy * (nx + 1) + ix, iy * (nx + 1) + ix + 1, (iy + 1) * (nx + 1) + ix + 1, (iy + 1) * (nx + 1) + ix) for iy in range(ny) for ix in range(nx)]
    ob = wc.solid(name, verts, faces, paper)
    ob.matrix_world = frame_at(0, 0, h)
    return ob


# the top page of the unread side (it lifts in shots 35, 64, 76, 77) and, for shot 5, three more on top of it that turn
top = sheet("page_top", 1, H_R + 0.0012)
LEAVES = [sheet(f"leaf_{i}", 1, H_R + 0.0024 + 0.0012 * i) for i in range(3)] if SHOT == "5" or PLATE else []
bpy.context.view_layer.update()

# ---- the key camera: above the reader's side of the lectern, looking down the page ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.sensor_width, cam.data.clip_start = 36, 0.02
S.camera = cam
KEY_POS, KEY_AIM, KEY_LENS = Vector((0.0, -0.85, 2.25)), P(0, 0.0, 0.03), 28
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

if PLATE:
    bpy.ops.object.light_add(type="AREA", location=(0.3, -0.2, 3.0))
    L = bpy.context.object
    L.data.energy, L.data.size, L.data.color = float(KV.get("lamp", 55)), 1.4, (1.0, 0.86, 0.62)  # the hanging lamp
    S.world = bpy.data.worlds.new("dim")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.2, 0.18, 0.36, 1)
    wc.render_setup(KV, 1536, 864)
    wc.render("still", KV, ROOT / "renders/m4/book", KV.get("tag", "plate"))
    sys.exit(0)

# ---- the painted set (decisions 24): the repaint thrown from the key camera ----
TM = json.loads((ROOT / "timing/map.json").read_text())
VIEWS = {  # each shot's move, inside the key frame: (start position, start aim, end position, end aim, lens)
    "5": (KEY_POS, KEY_AIM, Vector((0.12, -0.5, 1.86)), P(0.17, 0.06, H_R), 34),
    "19": (Vector((0.16, -0.62, 1.86)), P(0.19, 0.05, H_R), Vector((0.2, -0.78, 1.5)), P(0.16, -0.26, 0.03), 50),
    "20": (Vector((0.0, -0.6, 1.95)), P(0, 0.0, 0.03), Vector((0.0, -0.57, 1.92)), P(0, 0.0, 0.03), 34),
    "35": (Vector((0.14, -0.52, 1.84)), P(0.2, 0.0, H_R), Vector((0.16, -0.5, 1.8)), P(0.22, -0.02, H_R), 42),
    "40": (Vector((0.0, -0.62, 1.97)), P(0, 0.0, 0.03), Vector((0.0, -0.6, 1.95)), P(0, 0.0, 0.03), 32),
    "64": (Vector((0.14, -0.52, 1.84)), P(0.2, 0.0, H_R), Vector((0.16, -0.5, 1.8)), P(0.22, -0.02, H_R), 42),
    "76": (Vector((0.1, -0.56, 1.9)), P(0.16, 0.0, H_R), Vector((0.12, -0.54, 1.87)), P(0.18, 0.0, H_R), 38),
    "77": (Vector((0.12, -0.54, 1.87)), P(0.18, 0.0, H_R), Vector((0.14, -0.5, 1.82)), P(0.2, 0.0, H_R), 38),
}
A_POS, A_AIM, B_POS, B_AIM, LENS = VIEWS.get(SHOT, (KEY_POS, KEY_AIM, KEY_POS.lerp(KEY_AIM, 0.12), KEY_AIM, 32))
cam.data.lens = float(KV.get("lens", LENS))
cams = [PM] + wc.push_move(cam, A_POS, A_AIM, B_POS, B_AIM, N)
wc.STROKES = KV.get("strokes", "1") == "1"
Q = float(KV.get("q", 1.0))
CUT = ROOT / "assets/gen/cutouts"
book = wc.joined("book", RIGHT + [ribbon], cuts=0)
left = wc.joined("book_left", LEFT, cuts=0)
stand = wc.joined("stand", STAND, cuts=0)
# three layers, each with its own colours (decisions 27): the book's two halves, and the lectern and floor behind them
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [book, left, top] + LEAVES, PM, K, CUT / "repaint_book_stand_plate.png", seamless=True, inside=False)
wc.project_paint(stand, plate, PM, K, cams, *wc.px_stroke(1.4, K, 1536, q=Q), 90)
moving = SHOT in ("40",)  # the left half swings: it keeps its bare paint, as every sheet that turns does
wc.project_paint(book, front_paint, PM, K, cams, *wc.px_stroke(0.95, K, 1536, 4.0, 18.0, q=Q), 91, facing=True)
wc.project_paint(left, front_paint, PM, K, cams, *(wc.px_stroke(0.95, K, 1536, 4.0, 18.0, q=Q) if not moving else (0,)), 92, facing=True)
for ob in [top] + LEAVES:
    wc.project_paint(ob, front_paint, PM, K, cams, 0)


def tint_sheet(name, img, corners, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
    """A sheet that lets what is under it through, darkened by a picture (ink on a page, a shadow): as the slide's."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ti, tb = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeBsdfTransparent")
    ti.image, ti.extension = img, "EXTEND"
    nt.links.new(ti.outputs["Color"], tb.inputs["Color"])
    nt.links.new(tb.outputs["BSDF"], nt.nodes["Material Output"].inputs["Surface"])
    ob = wc.mesh_object(name, [tuple(c) for c in corners], [(0, 1, 2, 3)], list(uvs), m)
    ob.visible_shadow = False
    return ob


def lying(name, cutout, width, x, y, h, turn=0.0, mirror=False):
    """A cut-out as a flat card lying on the page: its picture's foot at (x, y), turned `turn` degrees on the page."""
    ob = wc.figure(name, CUT / f"{cutout}.png", 1.0, (0, 0, 0), (0, -1, 0))
    img = ob.data.materials[0].node_tree.nodes["Image Texture"].image
    s = width / (img.size[0] / img.size[1])  # the card was made 1 m tall
    ob.rotation_euler = (0, 0, 0)
    SCALE[name] = Matrix.Diagonal((-s if mirror else s, s, s, 1))
    put(ob, None, x, y, h, turn)
    return ob


SCALE = {}


def put(ob, f, x, y, h, turn=0.0):
    """Lay a card at (x, y, h) on the page, turned `turn` degrees; keyed at frame f if one is given."""
    ob.matrix_world = frame_at(x, y, h) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ SCALE.get(ob.name, Matrix.Identity(4))
    if f:
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def key(ob, f, **kw):
    for k_, v in kw.items():
        setattr(ob, k_, v)
        ob.keyframe_insert(k_, frame=f)


def hinge(name, obs, h):
    """An empty on the gutter at height h; what hangs from it turns about the gutter when its y angle changes."""
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.rotation_mode = "QUATERNION"
    e.matrix_world = frame_at(0, 0, h)
    bpy.context.view_layer.update()
    for ob in obs:
        mw = ob.matrix_world.copy()
        ob.parent = e
        ob.matrix_parent_inverse = e.matrix_world.inverted()
        ob.matrix_world = mw
    return e, e.rotation_quaternion.copy()


def turn(e, base, f, angle, h):
    """Set the hinge at frame f: turned by `angle` degrees about the gutter (positive lifts the right-hand side), at height h."""
    e.rotation_quaternion = base @ Matrix.Rotation(math.radians(-angle), 4, "Y").to_quaternion()
    e.location = P(0, 0, h)
    e.keyframe_insert("rotation_quaternion", frame=f)
    e.keyframe_insert("location", frame=f)


# the page's words, from code: over the top page of the unread side, and turning with it
words = None
if KV.get("page"):
    words = tint_sheet("page_words", wc.load(ROOT / KV["page"]), [P(0.004, -PH / 2, H_R + 0.0016), P(0.004 + PW, -PH / 2, H_R + 0.0016), P(0.004 + PW, PH / 2, H_R + 0.0016), P(0.004, PH / 2, H_R + 0.0016)])
top_h, top_q = hinge("hinge_top", [top] + ([words] if words else []), H_R + 0.0012)

if SHOT == "5":  # the book opens to the page: three leaves turn from the unread side to the read side, one after another
    for i, leaf in enumerate(reversed(LEAVES)):  # the top one first
        e, q0 = hinge(f"hinge_leaf_{i}", [leaf], H_R + 0.0024 + 0.0012 * (2 - i))
        f0, f1 = 14 + i * 16, 14 + i * 16 + 30
        for f in range(1, N + 1):
            t = ease((f - f0) / (f1 - f0))
            turn(e, q0, f, 180 * t, (H_R + 0.0024 + 0.0012 * (2 - i)) * (1 - t) + (H_L + 0.0012 * (i + 1)) * t)
if SHOT in ("35", "64", "76", "77"):  # the Author's hand on the page; the page lifts at its outer edge
    LIFT = {"35": (10, 38, 0, 16), "64": (20, 52, 0, 12), "76": (1, 65, 0, 0), "77": (8, 103, 0, 34)}[SHOT]  # frames from, to; degrees from, to
    for f in range(1, N + 1):
        turn(top_h, top_q, f, LIFT[2] + (LIFT[3] - LIFT[2]) * ease((f - LIFT[0]) / max(LIFT[1] - LIFT[0], 1)), H_R + 0.0012)
    # the hand comes down the page from its head, where the Author stands; its fingers rest at the page's outer edge
    hand = lying("hand", "fig_author_hand", 0.42, 0.33, 0.33, H_R + 0.03, turn=-112)
    hx = {"35": (0.33, 0.37), "64": (0.31, 0.33), "76": (0.30, 0.30), "77": (0.30, 0.34)}[SHOT]
    for f in range(1, N + 1):
        t = ease((f - 1) / max(LIFT[1] - 1, 1))
        lift = LIFT[2] + (LIFT[3] - LIFT[2]) * ease((f - LIFT[0]) / max(LIFT[1] - LIFT[0], 1))
        put(hand, f, hx[0] + (hx[1] - hx[0]) * t, 0.36, H_R + 0.03 + 0.33 * math.sin(math.radians(lift)) * 0.6, -112)
if SHOT == "20":  # the Founder's shadow falls across the page: his cut-out's shape as a dark sheet over the book
    a = wc.pixels(wc.load(CUT / "fig_founder.png"))[..., 3]
    a = wc._soft((a > 0.5).astype(np.float32), 6, 3)
    shade = np.array([0.30, 0.26, 0.46], np.float32)
    px = np.concatenate([1 - a[..., None] * (1 - shade), np.ones_like(a[..., None])], -1)
    img = bpy.data.images.new("founder_shadow", a.shape[1], a.shape[0], alpha=True)
    img.pixels.foreach_set(px[::-1].ravel())
    w_, h_ = 0.62, 0.62 * a.shape[0] / a.shape[1]
    sh = tint_sheet("shadow", img, [(-w_ / 2, 0, 0), (w_ / 2, 0, 0), (w_ / 2, h_, 0), (-w_ / 2, h_, 0)])
    for f in range(1, N + 1):  # it slides in from the left, long and slanted, as from a figure in the doorway
        t = ease((f - 1) / (N - 1) * 1.25)
        put(sh, f, -0.95 + 0.9 * t, -0.42, H_R + 0.012, -58)
if SHOT == "40":  # the Founder's hand slams the book shut: the read side swings over onto the unread side, the hand flat on it
    back = wc.obox("board_back", P(-0.2, 0, -0.0104), EX, EY, UP, (0.40, 0.52, 0.0006), None)  # the board's outside, unseen while the book lies open
    t_ = wc.tex("paint_board_back", (0.30, 0.06, 0.05), vary=0.3, grain=0.25, seed=71)
    back.data.materials.append(wc.image_mat("board_back", t_, emit=1.0))
    bpy.ops.object.select_all(action="DESELECT")
    wc.activate(back)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    e, q0 = hinge("hinge_left", [left, back], 0.0)
    SLAM = int(KV.get("slam", 9))  # the frame the cover lands on (the shout)
    for f in range(1, N + 1):
        t = min(max((f - 1) / (SLAM - 1), 0.0), 1.0) ** 2  # it falls faster and faster
        turn(e, q0, f, -180 * t, (H_R + H_L + 0.0015) * t)
    hand = lying("hand", "fig_founder_hand", 0.5, 0.0, 0.0, 0.0, turn=18)
    for f in range(1, N + 1):
        t = min(max((f - 1) / (SLAM - 1), 0.0), 1.0) ** 2
        put(hand, f, 0.62 - 0.36 * t, -0.07, H_R + H_L + 0.03 + 0.45 * (1 - t), 18)

wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/book_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/book", KV.get("tag", "p"))
