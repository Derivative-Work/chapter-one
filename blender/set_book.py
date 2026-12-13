"""M4, the book on the lectern, close: the open book seen from above the reader's side. Shots 5, 19, 20, 35, 40, 64,
76, 77 and the insert 77a.

  blender -b --python blender/set_book.py -- plate [res=1536x864]            the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_book.py -- <still|anim> paint=<repaint> shot=<id> [n=<frames>] [frames=..]
      [page=<heading.png>] [page2=<underdrawing.png>]   the words and the drawing, from code (scripts/page.py, underdrawing.py)

Built (decisions 23): the library's lectern (the same sizes as blender/set_library.py) on a boarded floor, and on its
slanted top the book, open at chapter one: two sides of pages fanning out to the boards (sizes read off the picked
repaint), a ribbon in the gutter running out over the foot of the page and over the lectern's lip. Every page is blank in the paint; the page's words are
laid over it from code (scripts/page.py, config/sleeve.json), as the slide's are.

The pages are built as the picked repaint draws them (human interventions 55: "make the geometry of the page follow
what is drawn (rather than just assuming it starts out as a flat rectangle)"): scripts/fit_page.py traces each top
page's outline in the picture (a wave at head and foot, a curved fore-edge), and each page is a sheet whose outline
from the key camera is that outline, lying on the cross-section the painter gave it (the foot's wave: up from the
gutter over a hump and down to the fore-edge). The stacks under them end along the same lines.

A page that turns is paper, not a board ("make it look like it's turning the pages, and not a printout of a book at
an angle"): it bends along its width as it goes (bent()), its fore-edge leading while it is lifted and trailing as it
falls, a little twisted, and it lands as the other side's page is drawn; where it stands off the light it is in
shade, and it shades the page it leaves and the page it comes down on. The cover's left half swings shut stiff, as a
board does; a hand is a flat card lying on the page; a shadow is a dark sheet that lets the paint through.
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

# ---- the key camera: above the reader's side of the lectern, looking down the page ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.sensor_width, cam.data.clip_start = 36, 0.02
S.camera = cam
KEY_POS, KEY_AIM, KEY_LENS = Vector((0.0, -0.85, 2.25)), P(0, 0.0, 0.03), 28
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

# ---- the pages as drawn (scripts/fit_page.py; config/book_fit.json) ----
FIT = json.loads((ROOT / "config/book_fit.json").read_text())
NXG, NYG = 48, 32  # a page's grid: across from the gutter, up from the foot
ASP = FIT["size"][0] / FIT["size"][1]
B3 = np.array([list(EX), list(EY), list(UP)])  # the book's frame: rows x, y, h
O3 = np.array(O)


def world(g):
    """Points in the book's frame (x across, y up the page, h off the boards), any shape (.., 3), as world points."""
    return O3 + np.asarray(g) @ B3


def pic(p):
    """Where the key camera's picture has the world point p: (u, v) in pixels of the picked repaint, v down."""
    c = PM.inverted() @ Vector(p)
    return (0.5 + c.x / -c.z * K) * FIT["size"][0], (0.5 - c.y / -c.z * K * ASP) * FIT["size"][1]


def _smooth(a, n=2):
    for _ in range(n):
        a = np.convolve(np.r_[a[0], a, a[-1]], (0.25, 0.5, 0.25), "valid")
    return a


# what the painter drew as 4 cm of stacked pages at the foot: so many pixels of the picture
BAND = abs(pic(P(0.2, FOOT[0], 0.01))[1] - pic(P(0.2, FOOT[1], H_R))[1])


def fitted(side):
    """One side's top page at rest, (NYG + 1, NXG + 1, 3) in the book's frame. Its outline, seen from the key camera,
    is the outline traced in the picture. Its height: the wave the painter gave its foot and its head is its
    cross-section (the page comes up out of the gutter, over a hump, and down to the stack near the fore-edge),
    at the scale the painter drew the stack's own thickness; where the wave is lowest away from the gutter the page
    lies on the stack."""
    s_ = FIT["sides"][side]
    foot, head, gut, fore = (np.array(s_[k_]) for k_ in ("foot", "head", "gutter", "fore"))
    a_, b_ = np.linspace(0, 1, NXG + 1)[None, :, None], np.linspace(0, 1, NYG + 1)[:, None, None]
    px = ((1 - b_) * foot[None] + b_ * head[None] + (1 - a_) * gut[:, None] + a_ * fore[:, None]
          - ((1 - a_) * (1 - b_) * foot[0] + a_ * (1 - b_) * foot[-1] + (1 - a_) * b_ * head[0] + a_ * b_ * head[-1]))
    away = np.linspace(0, 1, NXG + 1) >= 0.4
    wave = _smooth(sum(c[away, 1].max() - c[:, 1] for c in (foot, head)) / 2)
    h = H_R + wave * (H_R - 0.01) / BAND * float(KV.get("relief", 1.0))
    o, g = np.array(PM.translation), np.zeros((NYG + 1, NXG + 1, 3))
    for j in range(NYG + 1):
        for i in range(NXG + 1):
            d = np.array(wc.cam_ray(PM, K, ASP, px[j, i, 0] / FIT["size"][0], 1 - px[j, i, 1] / FIT["size"][1]))
            p = o + d * ((h[i] - (o - O3) @ B3[2]) / (d @ B3[2]))
            g[j, i] = B3 @ (p - O3)
    print(f"PAGE {side}: across {abs(g[..., 0]).min() * 100:.1f} to {abs(g[..., 0]).max() * 100:.1f} cm from the gutter, foot {g[0, :, 1].min() * 100:.1f} to {g[0, :, 1].max() * 100:.1f}, "
          f"head {g[-1, :, 1].min() * 100:.1f} to {g[-1, :, 1].max() * 100:.1f} cm; its height {h.min() * 1000:.0f} mm at the gutter, {h.max() * 1000:.0f} mm on the hump "
          f"({np.argmax(h) / NXG * 100:.0f}% of the way out), {h[-1] * 1000:.0f} mm at the fore-edge (the stack's top {H_R * 1000:.0f} mm; {BAND:.0f} px of the picture to the stack's 40 mm)", flush=True)
    return g


RG, LG = fitted("right"), fitted("left")
FACES = [(j * (NXG + 1) + i, j * (NXG + 1) + i + 1, (j + 1) * (NXG + 1) + i + 1, (j + 1) * (NXG + 1) + i) for j in range(NYG) for i in range(NXG)]

# ---- the book: two boards, two blocks of pages, the ribbon ----
BY, BL = (BOARD[1] + BOARD[2]) / 2, BOARD[2] - BOARD[1]


def block(name, side, out, g):
    """One side's pages: a stack that fans out from the top sheet down to the boards, so its edges show; its upper
    edge runs along the top page's own outline (g). It has no top face: its top is the page sheet lying on it, which
    carries no brushstrokes (strokes on the stack's top stood over the page, however high it was lifted, and blotted
    its words out, as they did the slide's small title)."""
    xs, ys = 0.006 + (out[0] - 0.006) * np.linspace(0, 1, NXG + 1), FOOT[0] + (HEAD[0] - FOOT[0]) * np.linspace(0, 1, NYG + 1)
    edges = [  # (the line at the boards, the line along the top sheet), each run the way the plain block's face ran
        ([(side * x, FOOT[0], 0.01) for x in xs], [tuple(v) for v in g[0]]),
        ([(side * out[0], y, 0.01) for y in ys], [tuple(v) for v in g[:, -1]]),
        ([(side * x, HEAD[0], 0.01) for x in xs[::-1]], [tuple(v) for v in g[-1, ::-1]]),
        ([(side * 0.006, y, 0.01) for y in ys[::-1]], [tuple(v) for v in g[::-1, 0]])]
    verts, faces, RW = [P(side * 0.006, FOOT[0], 0.01), P(side * out[0], FOOT[0], 0.01), P(side * out[0], HEAD[0], 0.01), P(side * 0.006, HEAD[0], 0.01)], [(0, 1, 2, 3)], 4
    for lo, hi in edges:
        k0, n = len(verts), len(lo)
        for r in range(RW + 1):
            verts += [P(*(np.array(l_) * (1 - r / RW) + np.array(h_) * (r / RW))) for l_, h_ in zip(lo, hi)]
        faces += [(k0 + r * n + i, k0 + r * n + i + 1, k0 + (r + 1) * n + i + 1, k0 + (r + 1) * n + i) for r in range(RW) for i in range(n - 1)]
    return wc.solid(name, verts, faces, paper)


# the boards are cut fine (20 x 20): the stroked copy keeps a face whose middle a camera sees, and with nine faces to a
# side the middles of the outer ones lay under the stacks: the boards' rims had no strokes, and the lectern's lay over them
RIGHT = [wc.obox("board_r", P(BOARD[0] / 2, BY, 0), EX, EY, UP, (BOARD[0], BL, 0.02), board, cuts=19), block("pages_r", 1, OUT_R, RG)]
LEFT = [wc.obox("board_l", P(-BOARD[0] / 2, BY, 0), EX, EY, UP, (BOARD[0], BL, 0.02), board, cuts=19), block("pages_l", -1, OUT_L, LG)]
# the ribbon: down the gutter between the two sides and over the foot of the pages and the boards. Its tail, across
# the lectern's top and off its lip, is not built: it stays in the lectern's own paint, as the painter laid it (built
# 2 mm above the wood it lay under the wood's brushstrokes, and the painted-out wood showed in its place). It stays
# where it is when the book is shut on it: it marks chapter one
path = [(0.0, HEAD[1], 0.034), (0.0, 0.05, 0.03), (0.0, FOOT[1], 0.034), (0.001, FOOT[0], 0.014), (0.001, BOARD[1], 0.012), (0.002, BOARD[1] - 0.012, -0.0095)]
rv = [P(x + s * 0.008, y, h) for x, y, h in path for s in (-1, 1)]
ribbon = wc.solid("ribbon", rv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)], silk, cuts=1)


def lifted(g, dh):
    g = np.array(g)
    g[..., 2] += dh
    return g


def sheet(name, g):
    """One page: a sheet on the grid g (the book's frame). A page that turns is moved by bent(), a frame at a time."""
    return wc.solid(name, [tuple(v) for v in world(g).reshape(-1, 3)], FACES, paper)


# the top page of the unread side (it lifts in shots 35, 64, 76, 77) and, for shot 5, three more on top of it that turn
# The two open pages are sheets lying LIFTED just above the stacks, in bare paint
LIFTED = 0.0015
top = sheet("page_top", lifted(RG, LIFTED))
top_l = sheet("page_top_l", lifted(LG, LIFTED))
# under the top page, the next one: bare ground; on it, in the insert 77a, Chapter Two's pencil underdrawing (decisions 10)
NEXT = [sheet("page_next", lifted(RG, 0.0003))] if SHOT in ("35", "64", "76", "77", "77a") else []
LEAF_H = lambda i: LIFTED + 0.0012 * (i + 1)  # how high the i-th leaf lies on the unread side; it lands as the (2 - i)-th on the read side
LEAVES = [sheet(f"leaf_{i}", lifted(RG, LEAF_H(i))) for i in range(3)] if SHOT == "5" else []
bpy.context.view_layer.update()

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


def tint_sheet(name, img, corners=None, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), fade=False, grid=None):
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
    if grid is not None:  # a sheet that lies on a page: its points (rows, columns, 3) in the world, a (u, v) for each
        pts, uv2 = grid
        nr, nc = pts.shape[:2]
        faces = [(j * nc + i, j * nc + i + 1, (j + 1) * nc + i + 1, (j + 1) * nc + i) for j in range(nr - 1) for i in range(nc - 1)]
        flat = uv2.reshape(-1, 2)
        ob = wc.mesh_object(name, [tuple(v) for v in pts.reshape(-1, 3)], faces, [tuple(flat[k_]) for f_ in faces for k_ in f_], m)
    else:
        ob = wc.mesh_object(name, [tuple(c) for c in corners], [(0, 1, 2, 3)], list(uvs), m)
    ob.visible_shadow = False
    return ob


def page_uv(g, side=1):
    """A picture laid across a page as it was across the plain rectangle: its left edge on the gutter, its right on
    the fore-edge of the rectangle the page was first built as; its foot and head on that rectangle's."""
    return np.stack([(side * g[..., 0] - 0.006) / PW, (g[..., 1] - FOOT[1]) / (HEAD[1] - FOOT[1])], -1)


def ringed(g, side, fore=0.03, ends=0.012):
    """A page's grid carried on past its fore-edge and past its foot and its head: for a shade that falls a little
    wider than the page that throws it. Returns the points and a (u, v) for each, 0 to 1 over the whole."""
    out = np.concatenate([g, g[:, -1:] + np.array((side * fore, 0, 0))], 1)
    out = np.concatenate([out[:1] - np.array((0, ends, 0)), out, out[-1:] + np.array((0, ends, 0))], 0)
    u = (side * out[..., 0] - 0.006) / (PW + fore - 0.006)
    v = (out[..., 1] - (FOOT[1] - ends)) / (HEAD[1] - FOOT[1] + 2 * ends)
    return out, np.stack([u, v], -1)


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


def follow(e, f, m):
    """Set the hinge at frame f to the matrix m."""
    e.matrix_world = m
    e.keyframe_insert("rotation_quaternion", frame=f)
    e.keyframe_insert("location", frame=f)


# ---- a page that turns (human interventions 55) ----
# A page is paper: it bends along its width. Each row of its grid, from the gutter out, is a chain of short pieces,
# each with a length and an angle (0: lying on the unread side; 180 degrees: lying on the read side). At rest on the
# unread side the lengths and angles are the right page's as drawn; landed on the read side they are the left page's
# as drawn: the leaf that has turned lies as the painter drew that side's page, outline and all. Between, every
# piece's angle goes from the one to the other with the turn (e, 0 to 1), and to that is added the bend: while the
# page is lifted its fore-edge leads (a hand or a draught has it by the edge, and its belly hangs behind); once it
# is past upright it falls and its fore-edge trails. The bend is never more than the page has turned, so no part of
# it goes under the page it left or the page it comes down on. A little twist: the foot goes ahead of the head.
def _chain(g):
    d = np.diff(g, axis=1)
    return np.hypot(d[..., 0], d[..., 2]), np.arctan2(d[..., 2], d[..., 0])


LEN_R, PHI_R = _chain(RG)
LEN_L, PHI_L = _chain(LG)
PHI_L = np.mod(PHI_L, 2 * math.pi)
_at_points = lambda a: np.concatenate([a[:, :1], (a[:, 1:] + a[:, :-1]) / 2, a[:, -1:]], 1)
UMID, ROWS = (np.arange(NXG) + 0.5) / NXG, np.linspace(0, 1, NYG + 1)
CURL, TWIST = math.radians(float(KV.get("curl", 35))), float(KV.get("twist", 0.05))


def sag(e):
    """How far the fore-edge's angle is ahead of the page's middle (behind it, past upright), in radians."""
    return np.sign(np.sin(2 * np.pi * e)) * np.minimum(CURL * np.abs(np.sin(2 * np.pi * e)), 0.6 * np.pi * np.minimum(e, 1 - e))


def bent(e, dh0=0.0, dh1=0.0, off=0.0):
    """The page turned by e (0: at rest on the unread side, dh0 above the stack; 1: landed on the read side, dh1
    above it): its grid in the book's frame, and for each point how far it stands off the light (0: lying, 1: on
    edge). off: the sheet lies that far off the page's face (its words)."""
    er = np.clip(e + TWIST * (0.5 - ROWS) * math.sin(math.pi * min(max(e, 0.0), 1.0)), 0, 1)[:, None]
    ln, phi = LEN_R * (1 - er) + LEN_L * er, PHI_R * (1 - er) + PHI_L * er + sag(er) * (2 * UMID[None] - 1)
    g = np.empty_like(RG)
    g[:, 0, 0] = RG[:, 0, 0] * (1 - er[:, 0]) + LG[:, 0, 0] * er[:, 0]
    g[:, 0, 2] = (RG[:, 0, 2] + dh0) * (1 - er[:, 0]) + (LG[:, 0, 2] + dh1) * er[:, 0]
    g[:, 1:, 0] = g[:, :1, 0] + np.cumsum(ln * np.cos(phi), 1)
    g[:, 1:, 2] = g[:, :1, 2] + np.cumsum(ln * np.sin(phi), 1)
    g[..., 1] = RG[..., 1] * (1 - er) + LG[..., 1] * er
    pv = _at_points(phi)
    if off:
        g[..., 0] -= off * np.sin(pv)
        g[..., 2] += off * np.cos(pv)
    return g, 1 - np.abs(np.cos(pv - _at_points(PHI_R)))


TURNS = []  # (a sheet, the turn at a frame, bent()'s other arguments)


def turns(ob, e_of, **kw):
    """The sheet ob is a page that turns: e_of(frame) says how far. Where it stands off the light its paint is in shade."""
    if ob.data.materials and "bend" not in ob.data.attributes:
        nt = ob.data.materials[0].node_tree
        emi = next((n_ for n_ in nt.nodes if n_.type == "EMISSION"), None)
        if emi is None:  # a sheet of ink or shade: it darkens what is under it and takes that page's shade with it
            TURNS.append((ob, e_of, kw))
            return
        ob.data.attributes.new("bend", "FLOAT", "POINT")
        src = emi.inputs["Color"].links[0].from_socket
        at, sh, mu = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
        at.attribute_name = "bend"
        sh.data_type = mu.data_type = "RGBA"
        mu.blend_type = "MULTIPLY"
        rgba = lambda n_, k_: [i_ for i_ in n_.inputs if i_.name == k_ and i_.type == "RGBA"][0]
        rgba(sh, "A").default_value = (1, 1, 1, 1)
        rgba(sh, "B").default_value = tuple(float(v) for v in KV.get("page_shade", "0.70,0.64,0.74").split(",")) + (1,)  # the room's violet shade on paper
        mu.inputs["Factor"].default_value = 1.0
        nt.links.new(at.outputs["Fac"], sh.inputs["Factor"])
        nt.links.new(src, rgba(mu, "A"))
        nt.links.new(sh.outputs["Result"], rgba(mu, "B"))
        nt.links.new(mu.outputs["Result"], emi.inputs["Color"])
    TURNS.append((ob, e_of, kw))


def on_frame(scene, *_):
    for ob, e_of, kw in TURNS:
        g, bend = bent(e_of(scene.frame_current), **kw)
        ob.data.vertices.foreach_set("co", world(g).astype(np.float32).ravel())
        if "bend" in ob.data.attributes:
            ob.data.attributes["bend"].data.foreach_set("value", bend.astype(np.float32).ravel())
        ob.data.update()


HAND_BAND = tuple(float(v) for v in KV.get("hand_band", "0.3,0.07").split(","))  # how far the fingers lie toward the foot and toward the head of the hand's own place
DROPS = []


def tip(e, y, reach):
    """Where a hand under the fore-edge lies when the page is turned by e: a frame (as frame_at's) on the fore-edge
    at the row nearest y up the page, tilted so that the page is nowhere under it for `reach` in from the edge (a
    page's edge across the fingers reads as a page through a hand: human interventions 37, 39, 42). Also returns how
    little the page stands over that plane within the reach (never under it), and the tilt in degrees."""
    g = bent(e, dh0=LIFTED)[0]
    ys = RG[:, -1, 1]
    row = g[int(np.argmin(np.abs(ys - y)))]
    d = row[-1] - row[:-1]
    near = np.hypot(d[:, 0], d[:, 2]) <= reach
    th = float(np.arctan2(d[near, 2], d[near, 0]).max())
    # The hand is as wide as its four fingers, and the page is not the same height all the way up: its drawn foot
    # dips at the outer corner, under the little finger. The plane is let down until no point of the page, on any row
    # the fingers lie under, is under it (M6: at full size the finger's shade stood through the page's corner as a
    # grey patch, and the finger's side through its foot).
    rows = g[(ys >= y - HAND_BAND[0]) & (ys <= y + HAND_BAND[1])]
    dd = row[-1][None, None] - rows
    s_ = dd[..., 0] * math.sin(th) - dd[..., 2] * math.cos(th)  # how far each point stands over the plane
    low = min(float(s_[np.hypot(dd[..., 0], dd[..., 2]) <= reach].min()), 0.0)
    over = float(s_[np.hypot(dd[..., 0], dd[..., 2]) <= reach].min()) - low  # 0: it touches the plane at one point, and is over it everywhere else
    m = Matrix.Identity(4)
    for i, v in enumerate((EX * math.cos(th) + UP * math.sin(th), EY, UP * math.cos(th) - EX * math.sin(th),
                           P(row[-1, 0], 0, row[-1, 2]) + (UP * math.cos(th) - EX * math.sin(th)) * low)):
        for j in range(3):
            m[j][i] = v[j]
    DROPS.append(-low)
    return m, over, math.degrees(th)


FLAT_TIP = frame_at(0.006 + PW, 0, H_R + LIFTED)  # where the plain rectangle had its fore-edge: the hand was laid by it


# the page's words, from code: over the top page of the unread side, and turning with it
words = None
if KV.get("page"):
    words = tint_sheet("page_words", wc.load(ROOT / KV["page"]), grid=(world(bent(0, dh0=LIFTED, off=0.0004)[0]), page_uv(RG)))
RIDE, SHADE_TC = [], None  # what rides the page's fore-edge: the hand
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
        SHADE_TC = tc  # the edge is read in the frame of what carries the hand (set below)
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
    RIDE += HAND
top_h, top_q = hinge("hinge_top", RIDE, H_R + LIFTED)
E0 = frame_at(0, 0, H_R + LIFTED)  # a hinge at rest
sh_px = np.ones((64, 64, 4), np.float32)  # a page's shade on the page under it: soft at its foot, its head and its fore-edge
edge = np.clip(np.minimum(np.arange(64), 63 - np.arange(64)) / 6.0, 0, 1)
sh_px[..., :3] = 1 - (edge[:, None] * np.clip((63 - np.arange(64)) / 6.0, 0, 1)[None, :])[..., None] * (1 - np.array([0.52, 0.46, 0.60], np.float32))
sh_img = bpy.data.images.new("page_shade", 64, 64, alpha=True)
sh_img.pixels.foreach_set(sh_px.ravel())


def shaded(name, g, side, e_of, dh):
    """The shade a turning page throws on the page under it, dh above the stack: on the side it leaves (side 1) it
    deepens as the page rises and is gone when the page stands upright; on the side it comes down on (side -1) it
    gathers as the page falls and goes as the page lands."""
    pts, uv = ringed(lifted(g, dh), side)
    ob = tint_sheet(name, sh_img, grid=(world(pts), uv), fade=True)
    nt = ob.data.materials[0].node_tree
    fade = nt.nodes["fade"].outputs[0]
    # the shade lies under the page and no further: it ends, softly, where the page's fore-edge stands over the
    # stack (one even shade over the whole page under a leaf that stood near the gutter read as a grey board)
    tc, sx, mr, mu, rv = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeValue"))
    mr.interpolation_type, mu.operation = "SMOOTHSTEP", "MULTIPLY"
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
    ad = nt.nodes.new("ShaderNodeMath")
    ad.inputs[1].default_value = float(KV.get("shade_soft", 0.3))
    mix = nt.nodes["fade"].outputs[0].links[0].to_node
    nt.links.new(tc.outputs["UV"], sx.inputs[0])
    nt.links.new(sx.outputs["X"], mr.inputs["Value"])
    nt.links.new(rv.outputs[0], mr.inputs["From Min"])
    nt.links.new(rv.outputs[0], ad.inputs[0])
    nt.links.new(ad.outputs[0], mr.inputs["From Max"])
    nt.links.new(fade, mu.inputs[0])
    nt.links.new(mr.outputs["Result"], mu.inputs[1])
    nt.links.new(mu.outputs[0], mix.inputs["Factor"])
    reach = rv.outputs[0]
    for f in range(1, N + 1):
        a = 180 * e_of(f)
        reach.default_value = (side * bent(e_of(f))[0][NYG // 2, -1, 0] - 0.006) / (PW + 0.03 - 0.006)  # full under the page, dying away over shade_soft past its edge (a wide lamp)
        reach.keyframe_insert("default_value", frame=f)
        fade.default_value = (min(a / 8.0, 1.0) * (1 - min(max((a - 45) / 50, 0.0), 1.0)) if side > 0 else
                              0.9 * ease((a - 95) / 60) * (1 - ease((a - 168) / 12)))
        fade.keyframe_insert("default_value", frame=f)
    return ob


if SHOT == "5":  # the book opens to the page: three leaves turn from the unread side to the read side, one after another
    for i, leaf in enumerate(reversed(LEAVES)):  # the top one first; it lands lowest
        f0, f1 = 14 + i * 16, 14 + i * 16 + 30
        e_of = lambda f, f0=f0, f1=f1: ease((f - f0) / (f1 - f0))
        turns(leaf, e_of, dh0=LEAF_H(2 - i), dh1=LEAF_H(i))
        shaded(f"leaf_shade_{i}", RG, 1, e_of, LEAF_H(2 - i) - 0.0005)
        shaded(f"leaf_shade_l_{i}", LG, -1, e_of, LEAF_H(i) - 0.0005)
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
    REACH = (h_anchor[0] - 0.022) * h_w  # the fingers' length under the page when the hand is in
    if UNDER and SHOT in ("35", "64"):
        # the page starts up as the fingertips come under its edge, not after the hand has come to rest: the fingers lift it
        touch = next(f for f in range(1, N + 1) if HAND_IN * (1 - ease((f - 1) / HAND_BY)) <= REACH)
        LIFT = (min(LIFT[0], touch), LIFT[1], LIFT[2], LIFT[3])
        print(f"HAND the fingertips are under the page's edge from frame {touch}; the page lifts from frame {LIFT[0]}; {REACH * 100:.1f} cm of the fingers under it")
    A_OF = lambda f: LIFT[2] + (LIFT[3] - LIFT[2]) * ease((f - LIFT[0]) / max(LIFT[1] - LIFT[0], 1))  # degrees the page has turned
    E_OF = lambda f: A_OF(f) / 180
    turns(top, E_OF, dh0=LIFTED, dh1=LIFTED + 0.0012)
    if words:
        turns(words, E_OF, dh0=LIFTED, dh1=LIFTED + 0.0012, off=0.0004)
    # under the lifting page the next one falls into its shade, deepening as the page rises; and where the page
    # comes down (77a) the read side's page is in its shade until it lands
    shaded("page_shade", RG, 1, E_OF, 0.00045)  # over the next page (0.3 mm), under its drawing (0.6 mm): two sheets at one height, and the drawing was gone
    if SHOT == "77a":
        shaded("page_shade_l", LG, -1, E_OF, LIFTED + 0.0007)
    # the hand lies under the page's fore-edge and goes where that edge goes, at the edge's own tilt
    CARRY_TO = float(KV.get("carry_to", 40.0)) if SHOT == "77a" else 180.0  # in 77a the hand lets the page go there
    if SHADE_TC:
        SHADE_TC.object = top_h
    gaps = []
    for f in range(1, N + 1):
        m, over, th = tip(min(A_OF(f), CARRY_TO) / 180, hy, REACH + 0.01)
        follow(top_h, f, m @ FLAT_TIP.inverted() @ E0)
        gaps.append((over, th))
    print(f"HAND under the fore-edge: within the fingers' reach the page comes no nearer the hand's plane than {min(g_[0] for g_ in gaps) * 1000:.2f} mm (the hand lies {0.8 if UNDER else -5.0:.1f} mm under that plane); "
          f"the edge's tilt goes from {gaps[0][1]:.1f} to {max(g_[1] for g_ in gaps):.1f} degrees; let down by up to {max(DROPS) * 1000:.1f} mm for the page's lowest row under the fingers", flush=True)
    assert min(g_[0] for g_ in gaps) > -1e-6, "the page would cross the hand"
    if UNDER and SHOT in ("35", "64"):  # the hand comes in under the edge before the page lifts
        for h_ in HAND:
            rest = h_.location.copy()
            for f in range(1, N + 1):
                h_.location = rest + EX * (HAND_IN * (1 - ease((f - 1) / HAND_BY)))
                h_.keyframe_insert("location", frame=f)
if SHOT == "77a":
    # the drawing, pencil on the next page's bare ground: no colour, no brushstrokes
    tint_sheet("page_drawing", wc.load(ROOT / KV["page2"]), grid=(world(lifted(RG, 0.0006)), page_uv(RG)))
    # the hand lets the page go: it follows the page up a little (carry_to) and draws back off its outer edge
    rests = [h_.location.copy() for h_ in HAND]
    for f in range(1, N + 1):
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
        put(sh, f, 0.31 - ux * (h_ + back), 0.02 - uy * (h_ + back), H_R + 0.024, ang)  # over the pages' humps (16 mm): at 12 mm the hump stood through it, a bright strip in the shadow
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
if TURNS:
    bpy.app.handlers.frame_change_pre.append(on_frame)
    S.frame_set(1)
if "hand_shade" in bpy.data.objects:  # where the hand lies in the page's own frame, to hold against the shade's reach
    for f_ in (1, N):
        S.frame_set(f_)
        hs_, dg = bpy.data.objects["hand_shade"], bpy.context.evaluated_depsgraph_get()
        m_ = top_h.evaluated_get(dg).matrix_world.inverted() @ hs_.evaluated_get(dg).matrix_world
        xs_ = [(m_ @ v.co) for v in hs_.data.vertices]
        print(f"HAND frame {f_}: in the page's frame the hand's card runs from x {min(v.x for v in xs_):.3f} to {max(v.x for v in xs_):.3f} (the page's edge is at {0.006 + PW:.3f}), {min(v.z for v in xs_) * 1000:.1f} to {max(v.z for v in xs_) * 1000:.1f} mm off it")
    S.frame_set(1)
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/book_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/book", KV.get("tag", "p"))
