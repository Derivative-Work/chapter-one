"""M4, the book on the lectern, close: the open book seen from above the reader's side. Shots 5, 19, 20, 35, 40, 64,
76, 77 and the insert 77a.

  blender -b --python blender/set_book.py -- plate [res=1536x864]            the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_book.py -- <still|anim> paint=<repaint> shot=<id> [n=<frames>] [frames=..]
      [page=<heading.png>] [page2=<underdrawing.png>]   the words and the drawing, from code (scripts/page.py, underdrawing.py)

Built (decisions 23): the library's lectern (the same sizes as blender/set_library.py) on a boarded floor, and on its
slanted top the book, open at chapter one: two sides of pages fanning out to the boards (sizes read off the picked
repaint), a ribbon in the gutter running out over the foot of the page and over the lectern's lip. Every page is blank in the paint; the page's words are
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
# The book's sizes are read off the picked repaint (repaint_book_s1109), each painted edge cast back from the key
# camera onto the page's plane (CLAUDE.md: geometry is fitted to the picked picture, not to the words of its prompt;
# production log 64). The painting has both sides of the book equally thick, their pages fanning out to the boards.
H_R = H_L = 0.05  # the top of each side above the boards' middle
BOARD = (0.41, -0.211, 0.26)  # the boards: half the width; the foot and the head, up the page from the lectern's middle line
FOOT, HEAD = (-0.185, -0.133), (0.257, 0.248)  # the pages' foot and head: at the boards, at the top sheet
OUT_R, OUT_L = (0.396, 0.353), (0.375, 0.321)  # the pages' outer edge on each side: at the boards, at the top sheet
PW, PH, PY = OUT_R[1] - 0.006, HEAD[1] - FOOT[1], (HEAD[1] + FOOT[1]) / 2  # the top page: its width, its length, its middle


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
BY, BL = (BOARD[1] + BOARD[2]) / 2, BOARD[2] - BOARD[1]


def block(name, side, out):
    """One side's pages: a stack that fans out from the top sheet down to the boards, so its edges show. It has no top
    face: its top is the page sheet lying on it, which carries no brushstrokes (strokes on the stack's top stood over
    the page, however high it was lifted, and blotted its words out, as they did the slide's small title)."""
    lo = [(0.006, FOOT[0]), (out[0], FOOT[0]), (out[0], HEAD[0]), (0.006, HEAD[0])]
    hi = [(0.006, FOOT[1]), (out[1], FOOT[1]), (out[1], HEAD[1]), (0.006, HEAD[1])]
    verts = [P(side * x, y, 0.01) for x, y in lo] + [P(side * x, y, H_R) for x, y in hi]
    return wc.solid(name, verts, [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], paper, cuts=3)


RIGHT = [wc.obox("board_r", P(BOARD[0] / 2, BY, 0), EX, EY, UP, (BOARD[0], BL, 0.02), board), block("pages_r", 1, OUT_R)]
LEFT = [wc.obox("board_l", P(-BOARD[0] / 2, BY, 0), EX, EY, UP, (BOARD[0], BL, 0.02), board), block("pages_l", -1, OUT_L)]
# the ribbon: down the gutter between the two sides and over the foot of the pages and the boards. Its tail, across
# the lectern's top and off its lip, is not built: it stays in the lectern's own paint, as the painter laid it (built
# 2 mm above the wood it lay under the wood's brushstrokes, and the painted-out wood showed in its place). It stays
# where it is when the book is shut on it: it marks chapter one
path = [(0.0, HEAD[1], 0.034), (0.0, 0.05, 0.03), (0.0, FOOT[1], 0.034), (0.001, FOOT[0], 0.014), (0.001, BOARD[1], 0.012), (0.002, BOARD[1] - 0.012, -0.0095)]
rv = [P(x + s * 0.008, y, h) for x, y, h in path for s in (-1, 1)]
ribbon = wc.solid("ribbon", rv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)], silk, cuts=1)


def sheet(name, side, h, nx=20, ny=14, pw=PW):
    """One page as a stiff sheet that turns about the gutter: its own frame is the book's, its origin on the gutter."""
    verts = [(side * (0.006 + pw * ix / nx), PY + PH * (iy / ny - 0.5), 0.0) for iy in range(ny + 1) for ix in range(nx + 1)]
    faces = [(iy * (nx + 1) + ix, iy * (nx + 1) + ix + 1, (iy + 1) * (nx + 1) + ix + 1, (iy + 1) * (nx + 1) + ix) for iy in range(ny) for ix in range(nx)]
    ob = wc.solid(name, verts, faces, paper)
    ob.matrix_world = frame_at(0, 0, h)
    return ob


# the top page of the unread side (it lifts in shots 35, 64, 76, 77) and, for shot 5, three more on top of it that turn
# The two open pages are sheets lying LIFTED just above the stacks, in bare paint
LIFTED = 0.0015
top = sheet("page_top", 1, H_R + LIFTED)
top_l = sheet("page_top_l", -1, H_L + LIFTED, pw=OUT_L[1] - 0.006)
# (no wider than the read side's top sheet, where they land)
# under the top page, the next one: bare ground, and on it Chapter Two's pencil underdrawing (the insert 77a; decisions 10)
NEXT = [sheet("page_next", 1, H_R + 0.0003)] if SHOT == "77a" else []
LEAVES = [sheet(f"leaf_{i}", 1, H_R + LIFTED + 0.0012 * (i + 1), pw=OUT_L[1] - 0.008) for i in range(3)] if SHOT == "5" else []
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
def along(x, y, h, dist):
    """A camera looking at P(x, y, h) from `dist` away, on the key camera's own line of sight to that point: what it
    looks at, it sees from the side the key camera painted it from (a camera moved sideways or lower saw under the
    lectern's lip and past its edge, where the paint is the lip's own thrown on through)."""
    return P(x, y, h) + (KEY_POS - P(x, y, h)).normalized() * dist, P(x, y, h)


VIEWS = {  # each shot's move, inside the key frame: (start position, start aim, end position, end aim, lens)
    "5": (KEY_POS, KEY_AIM, Vector((0.12, -0.5, 1.86)), P(0.17, 0.06, H_R), 34),
    "19": (*along(0.17, 0.1, H_R, 1.0), *along(0.13, -0.17, 0.02, 0.92), 52),  # down the page to its foot, the stacked edges and the ribbon's tail
    "20": (Vector((0.0, -0.6, 1.95)), P(0, 0.0, 0.03), Vector((0.0, -0.57, 1.92)), P(0, 0.0, 0.03), 34),
    "35": (*along(0.2, 0.03, H_R, 0.9), *along(0.22, 0.03, H_R, 0.84), 38),
    "40": (Vector((0.0, -0.62, 1.97)), P(0, 0.0, 0.03), Vector((0.0, -0.6, 1.95)), P(0, 0.0, 0.03), 32),
    "64": (*along(0.18, 0.03, H_R, 0.98), *along(0.2, 0.03, H_R, 0.9), 38),
    "76": (*along(0.14, 0.03, H_R, 1.02), *along(0.16, 0.03, H_R, 0.98), 36),
    "77": (*along(0.16, 0.03, H_R, 0.98), *along(0.2, 0.05, H_R, 0.86), 36),
    "77a": (*along(0.2, 0.05, H_R, 0.86), *along(0.19, 0.05, H_R, 0.6), 36),  # from where 77 ends, a slow drift in on the drawing
}
A_POS, A_AIM, B_POS, B_AIM, LENS = VIEWS.get(SHOT, (KEY_POS, KEY_AIM, KEY_POS.lerp(KEY_AIM, 0.12), KEY_AIM, 32))
cam.data.lens = float(KV.get("lens", LENS))
for f in sorted(set(range(1, N + 1, 4)) | {N}):  # an eased move, as wc.push_move's, but the camera's right stays along the book's lines:
    e_ = (f - 1) / (N - 1)  # looking steeply down, a camera kept level with the floor turns the page in the frame whenever it looks aside
    e_ = e_ * e_ * (3 - 2 * e_)
    pos, fw = A_POS.lerp(B_POS, e_), (A_AIM.lerp(B_AIM, e_) - A_POS.lerp(B_POS, e_)).normalized()
    rt = (EX - fw * EX.dot(fw)).normalized()
    cam.location, cam.rotation_euler = pos, Matrix((rt, rt.cross(fw), -fw)).transposed().to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
cams = [PM] + wc.cam_matrices(cam, (1, N // 2, N))
wc.STROKES = KV.get("strokes", "1") == "1"
wc.CARD_COVER = KV.get("cover", "1") == "1"  # every card here is seen close: its picture's own soft edge (wc.cutout_card)
Q = float(KV.get("q", 1.0))
CUT = ROOT / "assets/gen/cutouts"
# what the key camera saw of the floor, of the lectern's top and of its lip, and what of them the book hid (before
# the parts are joined): behind the book each of them carries on with its own paint (decisions 29)
MW, MH = 768, 432
floor_ob, top_ob, lip_ob = STAND[0], STAND[3], STAND[4]
BOOKPARTS = RIGHT + LEFT + [ribbon, top, top_l] + LEAVES
seen_floor = wc.key_mask([floor_ob], PM, K, MW, MH, hiders=STAND[1:] + BOOKPARTS)
seen_top, full_top = wc.key_mask([top_ob], PM, K, MW, MH, hiders=BOOKPARTS + [lip_ob]), wc.key_mask([top_ob], PM, K, MW, MH, hiders=[lip_ob])
seen_lip = full_lip = wc.key_mask([lip_ob], PM, K, MW, MH)  # nothing lies on the lip but the ribbon's painted tail
# where that tail lies in the picture: a strip along its way, a little wider than the ribbon, only to mark its pixels
tp = [(0.001, BOARD[1] + 0.004, 0.012), (0.002, BOARD[1] - 0.012, -0.0095), (0.002, -0.27, -0.0095), (0.002, -0.284, 0.009), (0.002, -0.328, 0.009), (0.002, -0.334, -0.04), (0.002, -0.39, -0.13)]
tail = wc.solid("ribbon_tail", [P(x + s_ * 0.013, y, h) for x, y, h in tp for s_ in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(tp) - 1)], silk)
in_tail = wc.key_mask([tail], PM, K, MW, MH)
bpy.data.objects.remove(tail)
book = wc.joined("book", RIGHT + [ribbon], cuts=0)
left = wc.joined("book_left", LEFT, cuts=0)
stand = wc.joined("stand", STAND[1:], cuts=0)
# the layers, each with its own colours (decisions 27): the book's two halves, the lectern behind them, the floor behind that
front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [book, left, top, top_l] + LEAVES, PM, K, CUT / "repaint_book_stand_plate.png", seamless=True, inside=False)
pp = wc.pixels(plate)[..., :3].copy()
up = lambda m: np.repeat(np.repeat(m, 2, 0), 2, 1)[:pp.shape[0], :pp.shape[1]]
changed = (np.abs(pp - wc.pixels(wc.load(ROOT / PAINT))[..., :3]).max(-1) > 0.02).astype(np.float32)  # where layers() took the book's paint off the plate


def wood_fill(px, full, seen, seed):
    """A plain board's own paint carried on where something lay on it: along each row, from the board's paint at one
    side of the gap to its paint at the other, with a little grain (a fill from the rim gave a dark blur of the
    book's shadow; rows mirrored from the narrow strips beside the book gave a pattern of stripes)."""
    keep = (1 - wc._dilate(1 - up(seen), 4)) * (1 - wc._dilate(changed, 3)) > 0.5
    gap = (wc._dilate(up(full), 2) > 0.5) & ~keep & ((up(full) > 0.5) | (wc._dilate(changed, 3) > 0.5))
    out, filled = px.copy(), keep.copy()
    for y in np.where(gap.any(1))[0]:
        xs = np.where(gap[y])[0]
        br = np.where(np.diff(xs) > 1)[0]
        for a_, b_ in zip(np.r_[xs[0], xs[br + 1]], np.r_[xs[br], xs[-1]]):
            lf, rt = np.arange(max(a_ - 16, 0), a_), np.arange(b_ + 1, min(b_ + 17, px.shape[1]))
            lf, rt = lf[keep[y, lf]], rt[keep[y, rt]]
            if not len(lf) and not len(rt):
                continue
            cl = px[y, lf].mean(0) if len(lf) else px[y, rt].mean(0)
            cr = px[y, rt].mean(0) if len(rt) else cl
            t = np.linspace(0, 1, b_ - a_ + 1)[:, None]
            out[y, a_:b_ + 1], filled[y, a_:b_ + 1] = cl * (1 - t) + cr * t, True
    rows = np.arange(px.shape[0])[:, None] * np.ones((1, px.shape[1]), int)
    above = np.maximum.accumulate(np.where(filled, rows, -1), 0)  # a gap with no board beside it takes the board above it
    todo = gap & ~filled & (above >= 0)
    out[todo] = out[above[todo], np.where(todo)[1]]
    soft = wc._soft(wc._soft(out, 4, 2), 4, 1)
    rng = np.random.default_rng(wc.SEED + seed)
    grain = wc._soft(np.repeat(rng.normal(0, 1, (px.shape[0] // 3 + 1, 1)), 3, 0)[:px.shape[0]] * np.ones((1, px.shape[1])) + rng.normal(0, 0.6, px.shape[:2]), 2, 1)
    w = wc._soft(gap.astype(np.float32), 1, 1)[..., None]
    return out * (1 - w) + np.clip(soft * (1 + 0.035 * grain[..., None]), 0, 1) * w, gap


pp, gap_top = wood_fill(pp, full_top, seen_top, 1)
pp, gap_lip = wood_fill(pp, full_lip, seen_lip, 2)
tw = wc._soft(wc._dilate(up(in_tail), 2), 1, 1)[..., None]  # the ribbon's tail stays as painted (layers() takes the paint next to the book's outline for the book's)
pp = pp * (1 - tw) + wc.pixels(wc.load(ROOT / PAINT))[..., :3] * tw
plate = wc._save(pp, CUT / "repaint_book_stand_own_plate.png")
keep_floor = (1 - wc._dilate(1 - up(seen_floor), 4)) * (1 - wc._dilate(changed, 3))
wc._save(np.stack([keep_floor, (gap_top | gap_lip).astype(np.float32), up(seen_top)], -1), CUT / "repaint_book_own_keep.png")  # a check picture: red the floor kept, green the gaps filled, blue the top seen
floor_plate = wc.own_plate(plate, keep_floor, CUT / "repaint_book_floor_plate.png")
wc.project_paint(floor_ob, floor_plate, PM, K, cams, *wc.px_stroke(2.4, K, 1536, q=Q), 93)
wc.project_paint(stand, plate, PM, K, cams, *wc.px_stroke(1.4, K, 1536, q=Q), 90)
moving = SHOT in ("40",)  # the left half swings: it keeps its bare paint, as every sheet that turns does
wc.project_paint(book, front_paint, PM, K, cams, *wc.px_stroke(0.95, K, 1536, 4.0, 18.0, q=Q), 91, facing=True)
wc.project_paint(left, front_paint, PM, K, cams, *(wc.px_stroke(0.95, K, 1536, 4.0, 18.0, q=Q) if not moving else (0,)), 92, facing=True)
for ob in [top, top_l] + LEAVES + NEXT:
    wc.project_paint(ob, front_paint, PM, K, cams, 0)


def tint_sheet(name, img, corners, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), fade=False):
    """A sheet that lets what is under it through, darkened by a picture (ink on a page, a shadow): as the slide's.
    fade: the darkening can be keyed, from none (0) to the picture's own (1), on the sheet's "fade" node."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ti, tb = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeBsdfTransparent")
    ti.image, ti.extension = img, "EXTEND"
    if fade:
        v, mx = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeMix")
        v.name, mx.data_type = "fade", "RGBA"
        mx.inputs["A"].default_value = (1, 1, 1, 1)
        nt.links.new(v.outputs[0], mx.inputs["Factor"])
        nt.links.new(ti.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], tb.inputs["Color"])
    else:
        nt.links.new(ti.outputs["Color"], tb.inputs["Color"])
    nt.links.new(tb.outputs["BSDF"], nt.nodes["Material Output"].inputs["Surface"])
    ob = wc.mesh_object(name, [tuple(c) for c in corners], [(0, 1, 2, 3)], list(uvs), m)
    ob.visible_shadow = False
    return ob


def lying(name, cutout, width, anchor=(0.5, 0.0), flip=False):
    """A cut-out as a flat card lying on the page, `width` across. put() lays its anchor (a point of the picture, as
    fractions from its left and its foot: a fingertip, a palm) where it is told. flip: the picture mirrored about its
    length, which makes a left hand a right one."""
    ob = wc.figure(name, CUT / f"{cutout}.png", 1.0, (0, 0, 0), (0, -1, 0), trim=2)
    img = ob.data.materials[0].node_tree.nodes["Image Texture"].image
    asp = img.size[0] / img.size[1]  # the card was made 1 m tall
    ob.rotation_euler = (0, 0, 0)
    SCALE[name] = Matrix.Diagonal((width / asp, (-1 if flip else 1) * width / asp, width / asp, 1)) @ Matrix.Translation((-(anchor[0] - 0.5) * asp, -anchor[1], 0))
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
    words = tint_sheet("page_words", wc.load(ROOT / KV["page"]), [P(0.006, FOOT[1], H_R + LIFTED + 0.0004), P(0.006 + PW, FOOT[1], H_R + LIFTED + 0.0004), P(0.006 + PW, HEAD[1], H_R + LIFTED + 0.0004), P(0.006, HEAD[1], H_R + LIFTED + 0.0004)])
RIDE = [top] + ([words] if words else [])
if SHOT in ("35", "64", "76", "77", "77a"):
    # The Author's hand: a right hand (the picked left hand, mirrored), reaching in from the reader's side of the
    # page's outer edge, its thumb toward the reader. Where the page lifts, the hand is under it: its fingers go in
    # under the outer edge, the page hides them, and page and hand rise together (human interventions 35: "use a right
    # hand from underneath the page"). In shot 76, where nothing lifts yet, it lies on the page.
    UNDER = KV.get("hand_at", "under") == "under"  # in shot 76 too: palm up, the fingers are already under the edge they will lift
    # hand_cut=<cut-out> thumb=<cut-out> hand_anchor=<x>,<y> hand_flip=0|1: the hand palm up (human interventions 37:
    # "face the hand the other way, as one would actually do while turning a page"): the fingers under the page's
    # outer edge, the palm's heel beside the book, and the thumb, a card of its own cut from the same picture
    # (scripts/hand_parts.py), lying over the page and going with it.
    # The defaults: the fingers alone go under the page, short of their roots; the palm and the thumb stay beside the
    # book (human interventions 42: "page is still cutting through the hand": with the web of the thumb on the page's
    # edge, hand_anchor=0.359,0.68, the edge ran straight across the palm with the thumb lying on the page, and the
    # page seemed to pass through the hand). Where the page stands over the fingers it shades them (hand_shade).
    # The earlier hand, its back up: hand_cut=fig_author_hand_bare thumb= hand_anchor=0.97,0.36 hand_flip=1 hand_w=0.56 hand=0.3,0,166.
    h_anchor = tuple(float(v) for v in KV.get("hand_anchor", "0.205,0.68").split(","))
    h_flip, h_w = KV.get("hand_flip", "0") == "1", float(KV.get("hand_w", 0.5))
    hand = lying("hand", KV.get("hand_cut", "fig_author_hand_up_bare"), h_w, anchor=h_anchor, flip=h_flip)
    hx, hy, ht = (float(v) for v in KV.get("hand", "0.345,-0.02,0").split(","))
    put(hand, None, hx, hy, H_R + LIFTED + (-0.0008 if UNDER else 0.005), ht)
    HAND = [hand]
    if KV.get("thumb", "fig_author_thumb_up"):
        thumb = lying("thumb", KV.get("thumb", "fig_author_thumb_up"), h_w, anchor=h_anchor, flip=h_flip)
        put(thumb, None, hx, hy, H_R + LIFTED + 0.004, ht)
        HAND.append(thumb)
    hand_fade = None
    if UNDER and float(KV.get("hand_shade", 0.9)) > 0:
        # the page's shade on the hand: a sheet the hand's own shape, just over it and under the page, that darkens the
        # hand beside the page's outer edge and lets go of it hand_shade_w further out. How far a point is from the
        # edge is read in the page's own frame, so the shade stays at the edge while the hand slides in under it.
        # The thumb lies beside the page, not under it: the shade leaves it out (its own cut-out's shape, a little wider).
        sh_w = float(KV.get("hand_shade_w", 0.06))
        hsh = hand.copy()
        hsh.data = hand.data.copy()
        hsh.name = "hand_shade"
        S.collection.objects.link(hsh)
        SCALE["hand_shade"] = SCALE["hand"]
        m = bpy.data.materials.new("hand_shade")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        ti, tb, tc = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeTexCoord")
        ti.image = hand.data.materials[0].node_tree.nodes["Image Texture"].image
        tc.object = top
        sx, mr, mu, mu2, v, mx = (nt.nodes.new(t) for t in ("ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeValue", "ShaderNodeMix"))
        mr.interpolation_type = "SMOOTHERSTEP"
        for k_, x in (("From Min", 0.006 + PW + 0.25 * sh_w), ("From Max", 0.006 + PW + sh_w), ("To Min", 1.0), ("To Max", 0.0)):
            mr.inputs[k_].default_value = x
        mu.operation = mu2.operation = "MULTIPLY"
        v.name, mx.data_type = "fade", "RGBA"
        v.outputs[0].default_value = float(KV.get("hand_shade", 0.9))
        mx.inputs["A"].default_value = (1, 1, 1, 1)
        mx.inputs["B"].default_value = (0.24, 0.14, 0.24, 1)  # the page's shade on skin: warmer than its shade on paper
        nt.links.new(tc.outputs["Object"], sx.inputs[0])
        nt.links.new(sx.outputs["X"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mu.inputs[0])
        if len(HAND) > 1:
            th_px = wc.pixels(wc.load(CUT / f"{KV.get('thumb', 'fig_author_thumb_up')}.png"))
            off = 1 - np.minimum(wc._dilate((th_px[..., 3] > 0.2).astype(np.float32), 4), 1.0)
            keep = wc.pixels(ti.image).copy()
            keep[..., 3] *= wc._soft(off, 2, 2)
            ti.image = bpy.data.images.new("hand_shade_shape", ti.image.size[0], ti.image.size[1], alpha=True)
            ti.image.pixels.foreach_set(keep[::-1].ravel())
        nt.links.new(ti.outputs["Alpha"], mu.inputs[1])
        nt.links.new(mu.outputs[0], mu2.inputs[0])
        nt.links.new(v.outputs[0], mu2.inputs[1])
        nt.links.new(mu2.outputs[0], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], tb.inputs["Color"])
        nt.links.new(tb.outputs["BSDF"], nt.nodes["Material Output"].inputs["Surface"])
        hsh.data.materials[0] = m
        hsh.visible_shadow = hsh.visible_diffuse = hsh.visible_glossy = hsh.visible_transmission = hsh.visible_volume_scatter = False
        put(hsh, None, hx, hy, H_R + LIFTED - 0.0004, ht)
        HAND.append(hsh)
        hand_fade = v.outputs[0]
    if SHOT != "77a":
        RIDE += HAND
top_h, top_q = hinge("hinge_top", RIDE, H_R + LIFTED)

if SHOT == "5":  # the book opens to the page: three leaves turn from the unread side to the read side, one after another
    for i, leaf in enumerate(reversed(LEAVES)):  # the top one first
        e, q0 = hinge(f"hinge_leaf_{i}", [leaf], H_R + LIFTED + 0.0012 * (3 - i))
        f0, f1 = 14 + i * 16, 14 + i * 16 + 30
        for f in range(1, N + 1):
            t = ease((f - f0) / (f1 - f0))
            turn(e, q0, f, 180 * t, (H_R + LIFTED + 0.0012 * (3 - i)) * (1 - t) + (H_L + LIFTED + 0.0012 * (i + 1)) * t)
if SHOT in ("35", "64", "76", "77", "77a"):  # the page lifts at its outer edge, the hand with it
    LIFT = {"77a": (1, 72, 34, 180),  # from where 77 leaves it, the page goes over
            "35": (8, 38, 0, 18), "64": (max(4, round(20 * N / 52)), N, 0, 12),  # 64 was 52 frames, and is 36 since 63 holds longer (human interventions 52)
             "76": (1, 65, 0, 0), "77": (6, 103, 0, 34)}[SHOT]  # frames from, to; degrees from, to
    # lift0=<degrees>: the page already stands that far off the stack at its outer edge, and the hand goes in under it
    # there (human interventions 39: "the page is cutting into the hand": lying level with the stack's top, the hand
    # was crossed by the brushstrokes of the stack's fore-edge, which stand some millimetres proud of it).
    HAND_IN, HAND_BY = float(KV.get("hand_in", 0.12)), max(LIFT[0] + 2, 4)  # how far out the hand starts, the frame it is in by
    if SHOT != "77a":
        L0 = float(KV.get("lift0", 3.0))
        LIFT = (LIFT[0], LIFT[1], max(LIFT[2], L0), max(LIFT[3], L0))
    if UNDER and SHOT in ("35", "64"):
        # the page starts up as the fingertips come under its edge, not after the hand has come to rest: the fingers lift it
        reach = (h_anchor[0] - 0.022) * h_w  # the fingers' length under the page when the hand is in
        touch = next(f for f in range(1, N + 1) if HAND_IN * (1 - ease((f - 1) / HAND_BY)) <= reach)
        LIFT = (min(LIFT[0], touch), LIFT[1], LIFT[2], LIFT[3])
        print(f"HAND the fingertips are under the page's edge from frame {touch}; the page lifts from frame {LIFT[0]}; {reach * 100:.1f} cm of the fingers under it")
    # under the lifting page the next one falls into its shade: a soft dark sheet on the stack, deepening as the page rises
    sh_px = np.ones((64, 64, 4), np.float32)
    edge = np.clip(np.minimum(np.arange(64), 63 - np.arange(64)) / 6.0, 0, 1)
    sh_px[..., :3] = 1 - (edge[:, None] * np.clip((63 - np.arange(64)) / 6.0, 0, 1)[None, :])[..., None] * (1 - np.array([0.52, 0.46, 0.60], np.float32))
    sh_img = bpy.data.images.new("page_shade", 64, 64, alpha=True)
    sh_img.pixels.foreach_set(sh_px.ravel())
    shade = tint_sheet("page_shade", sh_img, [P(0.006, FOOT[1] - 0.012, H_R + LIFTED - 0.001), P(PW + 0.03, FOOT[1] - 0.012, H_R + LIFTED - 0.001), P(PW + 0.03, HEAD[1] + 0.012, H_R + LIFTED - 0.001), P(0.006, HEAD[1] + 0.012, H_R + LIFTED - 0.001)], fade=True)
    fade = shade.data.materials[0].node_tree.nodes["fade"].outputs[0]
    for f in range(1, N + 1):
        a = LIFT[2] + (LIFT[3] - LIFT[2]) * ease((f - LIFT[0]) / max(LIFT[1] - LIFT[0], 1))
        over = min(max((a - 90) / 90, 0.0), 1.0)  # past upright it comes down on the read side
        turn(top_h, top_q, f, a, (H_R + LIFTED) * (1 - over) + (H_L + LIFTED + 0.0012) * over)
        fade.default_value = min(a / 8.0, 1.0) * (1 - min(max((a - 45) / 50, 0.0), 1.0))  # an upright page shades nothing under it
        fade.keyframe_insert("default_value", frame=f)
    if UNDER and SHOT in ("35", "64"):  # the hand comes in under the edge before the page lifts
        for h_ in HAND:
            rest = h_.location.copy()
            for f in range(1, N + 1):
                h_.location = rest + EX * (HAND_IN * (1 - ease((f - 1) / HAND_BY)))
                h_.keyframe_insert("location", frame=f)
if SHOT == "77a":
    # the drawing, pencil on the next page's bare ground: no colour, no brushstrokes
    tint_sheet("page_drawing", wc.load(ROOT / KV["page2"]), [P(0.006, FOOT[1], H_R + 0.0006), P(0.006 + PW, FOOT[1], H_R + 0.0006), P(0.006 + PW, HEAD[1], H_R + 0.0006), P(0.006, HEAD[1], H_R + 0.0006)])
    # the hand lets the page go: it follows the page up a little and draws back off its outer edge
    hand_h, hand_q = hinge("hinge_hand", HAND, H_R + LIFTED)
    rests = [h_.location.copy() for h_ in HAND]
    for f in range(1, N + 1):
        a = LIFT[2] + (LIFT[3] - LIFT[2]) * ease((f - LIFT[0]) / max(LIFT[1] - LIFT[0], 1))
        turn(hand_h, hand_q, f, min(a, 40.0), H_R + LIFTED)
        for h_, rest in zip(HAND, rests):
            h_.location = rest + EX * (0.75 * ease((f - 2) / 22))
            h_.keyframe_insert("location", frame=f)
        if hand_fade:  # the page leaves the hand, and its shade with it
            hand_fade.default_value = float(KV.get("hand_shade", 0.9)) * (1 - ease((f - 1) / 10))
            hand_fade.keyframe_insert("default_value", frame=f)
if SHOT == "20":  # the Founder's shadow falls across the page: his cut-out's shape as a dark sheet over the book
    a = wc.pixels(wc.load(CUT / "fig_founder_bust_bare.png"))[..., 3]  # his hooded head in profile, the one shape of him that reads as a shadow
    a = np.concatenate([a, np.repeat(a[-1:], a.shape[0], 0)], 0)  # and his shoulders carried on down, off the lectern
    a = wc._soft((a > 0.5).astype(np.float32), 8, 3)
    shade = np.array([0.30, 0.26, 0.46], np.float32)
    px = np.concatenate([1 - a[..., None] * (1 - shade), np.ones_like(a[..., None])], -1)
    img = bpy.data.images.new("founder_shadow", a.shape[1], a.shape[0], alpha=True)
    img.pixels.foreach_set(px[::-1].ravel())
    w_ = float(KV.get("shadow_w", 0.62))
    h_ = w_ * a.shape[0] / a.shape[1]
    sh = tint_sheet("shadow", img, [(-w_ / 2, 0, 0), (w_ / 2, 0, 0), (w_ / 2, h_, 0), (-w_ / 2, h_, 0)])
    ang = float(KV.get("shadow", -80))  # the way it lies on the page: the crown of his hood toward the unread side
    ux, uy = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    for f in range(1, N + 1):  # it slides in along its own length until his head lies on the page under the heading
        t = ease((f - 1) / (N - 7))
        back = 0.8 * (1 - t)
        put(sh, f, 0.31 - ux * (h_ + back), 0.02 - uy * (h_ + back), H_R + 0.012, ang)
if SHOT == "40":  # the Founder's hand slams the book shut: the read side swings over onto the unread side, the hand flat on it
    back = wc.obox("board_back", P(-BOARD[0] / 2, BY, -0.0104), EX, EY, UP, (BOARD[0], BL, 0.0006), None)  # the board's outside, unseen while the book lies open
    t_ = wc.tex("paint_board_back", (0.30, 0.06, 0.05), vary=0.3, grain=0.25, seed=71)
    back.data.materials.append(wc.image_mat("board_back", t_, emit=1.0))
    bpy.ops.object.select_all(action="DESELECT")
    wc.activate(back)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project()
    bpy.ops.object.mode_set(mode="OBJECT")
    if KV.get("back"):  # the book's own back board, code-made (scripts/covers.py): leather and gilt rules, no words; it reads the same mirrored
        back.data.materials.clear()
        back.data.materials.append(wc.image_mat("board_back", wc.load(ROOT / KV["back"]), emit=1.0))
        c0, uvl = P(-BOARD[0] / 2, BY, 0), back.data.uv_layers.active.data
        for lp in back.data.loops:  # the picture across the board, edge to edge (the mesh is built in world axes)
            d_ = back.data.vertices[lp.vertex_index].co - c0
            uvl[lp.index].uv = (0.5 + d_.dot(EX) / BOARD[0], 0.5 + d_.dot(EY) / BL)
    e, q0 = hinge("hinge_left", [left, back, top_l], 0.0)
    SLAM = int(KV.get("slam", 11))  # the frame the cover lands on: the shout's second word ("spoilers!", timing/map.json)
    for f in range(1, N + 1):
        t = min(max((f - 1) / (SLAM - 1), 0.0), 1.0) ** 2  # it falls faster and faster
        turn(e, q0, f, -180 * t, (H_R + H_L + 0.0015) * t)
    if KV.get("arm"):
        # The hand is what shuts the book (human interventions 35: it came down beside the cover, and the cover
        # seemed to close by itself). arm=<cut-out of the hand with its whole arm>: as the shot opens the arm lies
        # across the open book, the heel of the hand on the far edge of the read side, the fingers past it; the hand
        # goes over with that edge, up toward the lens and down, and lands flat on the shut book with the slam.
        # grip: how far from the gutter the heel of the hand rides (the board's edge); the anchor is that heel.
        ax, ay = (float(v) for v in KV.get("arm_anchor", "0.2,0.5").split(","))
        hand = lying("hand", KV["arm"], float(KV.get("hand_w", 1.3)), anchor=(ax, ay))
        _hx, hy, ht = (float(v) for v in KV.get("hand", "0,0.02,-6").split(","))
        GRIP = float(KV.get("grip", BOARD[0]))
        LAND = float(KV.get("land", 0.27))
        for f in range(1, N + 1):
            t = min(max((f - 1) / (SLAM - 1), 0.0), 1.0) ** 2
            a = math.pi * t
            press = 0.004 * math.sin(min(max((f - SLAM) / 6, 0.0), 1.0) * math.pi)  # it gives a little as it lands
            # the hand stays on the board it turns: at the board's own angle, sliding from its edge (grip=) toward the
            # spine as it goes over, to land on the shut book's middle (land=). Lower than the board's edge it passed
            # through the board.
            rr = GRIP + (LAND - GRIP) * t
            # Its height is the turning board's highest point, not the board's height under the heel (human
            # interventions 37: "watch for the book clipping through the hand"): riding nearer the spine than the
            # board's edge, at the board's height there, the flat card was cut by the part of the board beyond it.
            put(hand, f, -rr * math.cos(a), hy, (BOARD[0] + 0.012) * math.sin(a) + H_L + H_R * t + 0.02 - press, ht)
    else:
        # the hand comes down flat on the cover with it: its palm on the middle of the shut book, its arm off to the right
        hand = lying("hand", "fig_founder_hand_bare", float(KV.get("hand_w", 0.62)), anchor=(0.33, 0.52))
        hx, hy, ht = (float(v) for v in KV.get("hand", "0.2,0.02,18").split(","))
        for f in range(1, N + 1):
            t = min(max((f - 1) / (SLAM - 1), 0.0), 1.0) ** 2
            put(hand, f, hx + 0.3 * (1 - t), hy + 0.1 * (1 - t), H_R + H_L + 0.016 + 0.45 * (1 - t), ht)

wc.paint_light()
if "hand_shade" in bpy.data.objects:  # where the hand lies in the page's own frame, to hold against the shade's reach
    for f_ in (1, N):
        S.frame_set(f_)
        hs_, dg = bpy.data.objects["hand_shade"], bpy.context.evaluated_depsgraph_get()
        m_ = top.evaluated_get(dg).matrix_world.inverted() @ hs_.evaluated_get(dg).matrix_world
        xs_ = [(m_ @ v.co) for v in hs_.data.vertices]
        print(f"HAND frame {f_}: in the page's frame the hand's card runs from x {min(v.x for v in xs_):.3f} to {max(v.x for v in xs_):.3f} (the page's edge is at {0.006 + PW:.3f}), {min(v.z for v in xs_) * 1000:.1f} to {max(v.z for v in xs_) * 1000:.1f} mm off it")
    S.frame_set(1)
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/book_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/book", KV.get("tag", "p"))
