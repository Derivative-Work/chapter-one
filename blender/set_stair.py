"""M4, the spiral stair: a helix of real steps round a central column inside the round tower wall.

  blender -b --python blender/set_stair.py -- <still|orbit> [res=WxH] [spp=N] [tag=T] [q=0.55] [strokes=1] [frames=..]
  blender -b --python blender/set_stair.py -- plate [res=WxH]             the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_stair.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]   shot 7's climb
  blender -b --python blender/set_stair.py -- plate out=1 [tag=..]            shot 46's key frame: the stair from outside, the near wall away
  blender -b --python blender/set_stair.py -- <still|anim> out=1 paint=<repaint> letters=46 n=128   shot 46: the word up the column

Design: the picked painting set_stair (a helix round a column, lamplit). Every surface is built (decisions 23): the
wall is a cylinder with the library's stone painting, the column a cylinder, each step a wedge with a tread and a
riser, and a sloping soffit under the flight. The "orbit" of a stair is a climb: the camera walks one turn up the
steps, looking ahead. Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 0.55))
PAINT, PLATE = KV.get("paint"), MODE == "plate"
S = wc.start("m4_stair", frames=144, strokes=KV.get("strokes", "1") == "1" and not PAINT and not PLATE)
R, R_COL = 2.2, 0.45  # the wall's inner face; the column
N_TURN, TURNS, RISE = 18, 2, 0.172  # steps per turn, turns, metres per step
N = N_TURN * TURNS
H = N * RISE
DA = 360 / N_TURN
# out=1 (shot 46; human interventions 48: "put the "SCALA" on the wall instead so it actually reads left to right -- try
# to see if there's a way to show it on the inner wall so it's also going up. It might help to make it so that the
# outer wall is only visible from the inside or remove it entirely for this shot only"): the stair seen from outside
# its well, at bearing OUT_A, with the wall's near side taken away. On the column's near side the stair goes up from
# left to right, so a word laid along it reads the way it climbs.
OUT = KV.get("out") == "1"
OUT_A, OUT_GAP = 630.0, 80.0  # the camera's bearing (the stair's second turn); the wall is left out this far to each side of it


def polar(a_deg, r, z):
    a = math.radians(a_deg)
    return Vector((r * math.cos(a), r * math.sin(a), z))


def helix_z(a_deg):
    return a_deg / 360 * N_TURN * RISE


# ---- wall ----
stone = wc.load(wc.still("surf_stone_wall", "surf_stone_wall_s1109"))
wall_img = wc.tiled("wall_tiled", stone, nx=3, ny=2)
NA, NZ = 160, 70
Z0, Z1 = -0.3, H + 2.6
verts = [tuple(polar(360 * i / NA, R, Z0 + (Z1 - Z0) * j / NZ)) for j in range(NZ + 1) for i in range(NA)]
faces, uvs = [], []
for j in range(NZ):
    for i in range(NA):
        if OUT and abs((360 * (i + 0.5) / NA - OUT_A + 180) % 360 - 180) < OUT_GAP:
            continue
        a, b = j * NA + i, j * NA + (i + 1) % NA
        faces.append((b, a, a + NA, b + NA))
        uvs += [((i + 1) / NA, j / NZ), (i / NA, j / NZ), (i / NA, (j + 1) / NZ), ((i + 1) / NA, (j + 1) / NZ)]
wall = wc.mesh_object("wall", verts, faces, uvs, wc.image_mat("wall", wall_img))
wc.strokes(wall, image=wall_img, density=46 * Q, length=0.16, width=0.036, seed=1,
           flow=wc.image_flow(wall_img, lambda u, v: polar(360 * u, R - 0.004, Z0 + (Z1 - Z0) * v), spacing=14, half=False))

# ---- column: the same stone, paler, with vertical strokes broken by courses ----
col_img = wc.tiled("col_tiled", stone, nx=1, ny=3)
NC = 32
verts = [tuple(polar(360 * i / NC, R_COL, Z0 + (Z1 - Z0) * j / NZ)) for j in range(NZ + 1) for i in range(NC)]
faces, uvs = [], []
for j in range(NZ):
    for i in range(NC):
        a, b = j * NC + i, j * NC + (i + 1) % NC
        faces.append((a, b, b + NC, a + NC))
        uvs += [(i / NC, j / NZ), ((i + 1) / NC, j / NZ), ((i + 1) / NC, (j + 1) / NZ), (i / NC, (j + 1) / NZ)]
column = wc.mesh_object("column", verts, faces, uvs, wc.image_mat("column", col_img))
wc.strokes(column, image=col_img, density=60 * Q, length=0.14, width=0.03, seed=2,
           flow=wc.image_flow(col_img, lambda u, v: polar(360 * u, R_COL + 0.004, Z0 + (Z1 - Z0) * v), spacing=14))

# ---- steps: one mesh; each a tread and a riser, cut in four along its length so strokes can follow it ----
step_tex = wc.tex("paint_step", (0.88, 0.78, 0.56), vary=0.22, grain=0.15, seed=3)
NR = 4
verts, faces, uvs, flow = [], [], [], []
for i in range(-2, N + 14):
    a0, a1, zt = i * DA, (i + 1) * DA, (i + 1) * RISE
    for k in range(NR):
        r0, r1 = R_COL + (R - R_COL) * k / NR, R_COL + (R - R_COL) * (k + 1) / NR
        n = len(verts)
        verts += [tuple(polar(a0, r0, zt)), tuple(polar(a0, r1, zt)), tuple(polar(a1, r1, zt)), tuple(polar(a1, r0, zt)),  # tread
                  tuple(polar(a0, r0, zt - RISE)), tuple(polar(a0, r1, zt - RISE)),  # the riser's foot
                  tuple(polar(a0, r0, zt - RISE - 0.16)), tuple(polar(a0, r1, zt - RISE - 0.16)),  # soffit, low edge
                  tuple(polar(a1, r1, zt - 0.16)), tuple(polar(a1, r0, zt - 0.16))]  # soffit, high edge
        faces += [(n, n + 1, n + 2, n + 3), (n + 4, n + 5, n + 1, n), (n + 7, n + 6, n + 9, n + 8)]
        u0, u1 = k / NR, (k + 1) / NR
        uvs += [(u0, 0.3), (u1, 0.3), (u1, 0.9), (u0, 0.9), (u0, 0.0), (u1, 0.0), (u1, 0.3), (u0, 0.3), (u1, 0.5), (u0, 0.5), (u0, 1), (u1, 1)]
        if OUT and k == NR - 1:  # the step's outer end, which stood in the wall: closed, as a cut stone is
            faces.append((n + 1, n + 7, n + 8, n + 2))
            uvs += [(0.9, 0.3), (0.9, 0.0), (1.0, 0.0), (1.0, 0.3)]
    am = (a0 + a1) / 2
    for t in (0.25, 0.75):  # along the tread, and along the riser
        a = a0 + (a1 - a0) * t
        flow.append([tuple(polar(a, R_COL + (R - R_COL) * j / 5, zt + 0.003)) for j in range(6)])
    flow.append([tuple(polar(a0 - 0.2, R_COL + (R - R_COL) * j / 5, zt - RISE / 2)) for j in range(6)])
    flow.append([tuple(polar(am, R_COL + (R - R_COL) * j / 5, zt - RISE / 2 - 0.17)) for j in range(6)])
steps = wc.mesh_object("steps", verts, faces, uvs, wc.image_mat("steps", step_tex))
wc.strokes(steps, image=step_tex, density=62 * Q, length=0.14, width=0.03, seed=3, flow=flow, smooth=2)

# ---- light: lamps along the wall as the picked painting has them, indigo where they do not reach ----
S.world = bpy.data.worlds.new("fill")
S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.30, 0.34, 0.75, 1)
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = float(KV.get("world", 0.22))
for name in ("wall", "wall - Brushstrokes"):
    if name in bpy.data.objects:
        bpy.data.objects[name].visible_shadow = bpy.data.objects[name].visible_diffuse = False
for k in range(int(TURNS * 3) + 4):
    a = 60 + 120 * k
    bpy.ops.object.light_add(type="POINT", location=tuple(polar(a, R - 0.35, helix_z(a) + 2.3)))
    L = bpy.context.object
    L.name = f"sconce_{k}"
    L.data.energy, L.data.color, L.data.shadow_soft_size = float(KV.get("lamp", 26)), (1.0, 0.70, 0.36), 0.12

# ---- camera: a climb of one turn, eye 1.6 m above the tread, looking ahead up the flight ----
bpy.ops.object.empty_add()
aim = bpy.context.object
aim.name = "aim"
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.lens = 18
tr = cam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
for f in range(1, S.frame_end + 2, 4):
    a = 60 + 360 * (f - 1) / S.frame_end
    cam.location = tuple(polar(a, 1.8, helix_z(a) + 1.6))
    aim.location = tuple(polar(a + 62, 1.55, helix_z(a + 62) + 0.75))
    cam.keyframe_insert("location", frame=f)
    aim.keyframe_insert("location", frame=f)
S.camera = cam

# ---- the climb of shot 7, painted (decisions 24): the key frame is wider than the shot and sits mid-climb ----
def pose(a):
    return polar(a, 1.8, helix_z(a) + 1.6), polar(a + 62, 1.55, helix_z(a + 62) + 0.75)


KEY_A, KEY_LENS, SHOT_LENS, CLIMB = 90, 13, 22, (90, 126)  # the climb starts at the key frame and moves into it: behind it nothing is painted
if PLATE or PAINT:
    cam.animation_data_clear()
    aim.animation_data_clear()
    cam.location, aim.location = pose(KEY_A)
    if OUT:
        # 0.8 m outside the wall's line, 1 m above the tread that faces it, looking a little down at the column's
        # near side where the word will stand: the column, the treads fanning out from it toward the camera, the far
        # wall behind. A 38 mm key frame; the shot (43 to 48 mm) stays inside it. The word climbs as steeply as the
        # stair does at the column (a riser, 17 cm, for every 16 cm round it), so its height fills the frame and
        # its width cannot: the letters are as large as that slope lets five of them be.
        KEY_LENS = float(KV.get("key_lens", 38))
        OUT_TOP = (math.floor(OUT_A / DA) + 1) * RISE  # the top of the tread at the camera's bearing
        cam.location, aim.location = polar(OUT_A, float(KV.get("out_r", 3.0)), OUT_TOP + float(KV.get("out_h", 1.0))), polar(OUT_A, R_COL, OUT_TOP + 0.27)
    cam.data.lens = KEY_LENS
    S.frame_set(1)
    bpy.context.view_layer.update()
    pm, k = cam.matrix_world.copy(), KEY_LENS / cam.data.sensor_width
if PAINT and OUT:
    # Shot 46 from outside the well. The camera stays where the key camera stands and only turns and closes in
    # (nothing is uncovered: no clean plate, no split by object), from the foot of the word to its head.
    import json
    S.frame_end = NF = int(KV.get("n", 128))
    L0, L1 = (float(v) for v in KV.get("lens", "43,48").split(","))
    A0_, A1_ = (float(v) for v in KV.get("aim_h", "0.22,0.275").split(","))  # the aim's height above the tread that faces the camera
    for f in range(1, NF + 1):
        t_ = (f - 1) / (NF - 1)
        t_ = t_ * t_ * (3 - 2 * t_)
        aim.location, cam.data.lens = polar(OUT_A, R_COL, OUT_TOP + A0_ + (A1_ - A0_) * t_), L0 + (L1 - L0) * t_
        aim.keyframe_insert("location", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    cams = wc.cam_matrices(cam, [1, NF // 2, NF])
    wc.STROKES = KV.get("strokes", "1") == "1"
    room = wc.joined("room", [wall, steps, column])
    wc.project_paint(room, wc.load(ROOT / PAINT), pm, k, cams, float(KV.get("dens", 88)), 0.06, 0.014, 90, margin=0.75)
    if KV.get("letters"):
        # The chant's last word up the column (scripts/chant_letters.py: gilt cards made by code): one letter on
        # the stone over each of the five steps of the near side, its foot 16 cm above its own tread, so each stands
        # one riser higher than the last and the word, read from left to right, climbs with the stair. Each lies on
        # the column's round, 25 mm off the stone (clear of its strokes), bare paint, and comes on in its turn.
        L = json.loads((ROOT / "assets/gen/code/chant/letters.json").read_text())
        CARDS_ = L.get("wall_cards", L["cards"])  # with a shade under each letter: gold on honey stone
        n_ = len(CARDS_)
        per = min(16.0, NF * 0.55 / n_)
        TALL, R_L = float(KV.get("tall", 0.23)), R_COL + 0.025  # 23 cm: the cards' corners lap, the letters in them do not
        for i, nm in enumerate(CARDS_):
            st_ = math.floor(OUT_A / DA) + i - (n_ - 1) // 2  # its step
            a_mid = (st_ + 0.5) * DA
            tall = TALL
            z_mid = (st_ + 1) * RISE + float(KV.get("up", 0.16)) + tall / 2
            half = math.degrees(tall / 2 / R_L)
            NU = 14
            lv = [tuple(polar(a_mid + half * (2 * u_ / NU - 1), R_L + 0.001 * i, z_mid + tall * (v_ - 0.5))) for v_ in (0, 1) for u_ in range(NU + 1)]
            lf = [(u_, u_ + 1, u_ + NU + 2, u_ + NU + 1) for u_ in range(NU)]
            luv = [c_ for u_ in range(NU) for c_ in ((u_ / NU, 0), ((u_ + 1) / NU, 0), ((u_ + 1) / NU, 1), (u_ / NU, 1))]
            lm = bpy.data.materials.new(f"letter_{i}")
            lm.use_nodes = True
            nt = lm.node_tree
            nt.nodes.remove(nt.nodes["Principled BSDF"])
            t_, e_, tr_, mix_, on_ = (nt.nodes.new(k_) for k_ in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeMath"))
            t_.image, t_.extension, on_.operation = wc.load(ROOT / "assets/gen/code/chant" / nm), "CLIP", "MULTIPLY"
            nt.links.new(t_.outputs["Color"], e_.inputs["Color"])
            nt.links.new(t_.outputs["Alpha"], on_.inputs[0])
            nt.links.new(on_.outputs[0], mix_.inputs[0])
            nt.links.new(tr_.outputs[0], mix_.inputs[1])
            nt.links.new(e_.outputs[0], mix_.inputs[2])
            nt.links.new(mix_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
            lo = wc.mesh_object(f"letter_{i}", lv, lf, luv, lm)
            lo.visible_shadow = False
            for f in range(1, NF + 1):
                on_.inputs[1].default_value = min(max((f - 1 - i * per) / 7, 0.0), 1.0)
                on_.inputs[1].keyframe_insert("default_value", frame=f)
            print(f"LETTER {i}: on step {st_}, {a_mid - OUT_A:+.0f} degrees round the column from the camera's bearing, its middle {z_mid - OUT_TOP:+.2f} m from the facing tread, on from frame {1 + i * per:.0f}")
    wc.paint_light()
elif PAINT:
    S.frame_end = int(KV.get("n", 77))  # shot 7 is 3.2 s
    cam.data.lens = float(KV.get("lens", SHOT_LENS))
    if "climb" in KV:  # another shot on the same key frame: its own climb, inside what the key frame saw
        CLIMB = tuple(float(v) for v in KV["climb"].split(","))
    climb_at = lambda f: CLIMB[0] + (CLIMB[1] - CLIMB[0]) * (f - 1) / (S.frame_end - 1)
    # views=<first frame>:<da>,<r>,<h>,<aim da>,<aim r>,<aim h>,<lens>/...: the shot cut into several framings (human
    # interventions 35: "more angles on these as they walk"), each a camera place on the same climb: da degrees ahead of
    # it, r from the axis, h above the tread there, looking at the point aim da ahead, aim r out, aim h up. Every one
    # stays inside what the key frame saw. Without views: the one framing of pose().
    VIEWS = [(1, (0.0, 1.8, 1.6, 62.0, 1.55, 0.75, cam.data.lens))]
    if KV.get("views"):
        VIEWS = sorted((int(t.split(":")[0]), tuple(float(v) for v in t.split(":")[1].split(","))) for t in KV["views"].split("/"))

    def view_at(f):
        v = [v_ for f_, v_ in VIEWS if f_ <= f][-1]
        a = climb_at(f)
        return polar(a + v[0], v[1], helix_z(a + v[0]) + v[2]), polar(a + v[3], v[4], helix_z(a + v[3]) + v[5]), v[6]

    for f in range(1, S.frame_end + 1):  # a key on every frame: a cut is not eased across
        cam.location, aim.location, cam.data.lens = view_at(f)
        cam.keyframe_insert("location", frame=f)
        aim.keyframe_insert("location", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
    ends = [f_ for f_, _v in VIEWS] + [S.frame_end + 1]
    cams = wc.cam_matrices(cam, sorted({f for a_, b_ in zip(ends, ends[1:]) for f in (a_, (a_ + b_ - 1) // 2, b_ - 1)}))
    wc.STROKES = KV.get("strokes", "1") == "1"
    paint = wc.load(ROOT / PAINT)
    col = wc.joined("column_front", [column], cuts=0)
    room = wc.joined("room", [wall, steps])
    front_paint, plate = wc.layers(ROOT / PAINT, ROOT / KV.get("clean", PAINT), [col], pm, k, ROOT / "assets/gen/cutouts/repaint_stair_room_plate.png")
    wc.project_paint(room, plate, pm, k, cams, float(KV.get("dens", 88)), 0.06, 0.014, 90, margin=0.75)
    if KV.get("col", "own") == "own":
        # The column carries its own flat-on stone painting, in the colours the repaint gives it (decisions 23). The
        # key camera sees one narrow strip of its side; projected, that strip was smeared round the column as the
        # camera climbed past it (human interventions 35: "missing some texture on the center").
        A = wc.pixels(paint)[..., :3]
        hh, ww = A.shape[:2]
        m = wc.key_mask([col], pm, k, ww // 2, hh // 2)
        m = np.repeat(np.repeat(1 - wc._dilate(1 - m, 3), 2, 0), 2, 1) > 0.5
        C = wc.pixels(col_img).copy()
        for c in range(3):
            C[..., c] = np.clip((C[..., c] - C[..., c].mean()) / (C[..., c].std() + 1e-6) * A[..., c][m].std() + A[..., c][m].mean(), 0, 1)
        own = wc._save(C, ROOT / "assets/gen/cutouts/repaint_stair_column_own.png")
        zc = helix_z(KEY_A)
        j0, j1 = max(0, int((zc - 1.0 - Z0) / (Z1 - Z0) * NZ)), min(NZ, int((zc + 5.0 - Z0) / (Z1 - Z0) * NZ) + 1)
        verts = [tuple(polar(360 * i / NC, R_COL, Z0 + (Z1 - Z0) * j / NZ)) for j in range(j0, j1 + 1) for i in range(NC)]
        faces, uvs = [], []
        for j in range(j1 - j0):
            for i in range(NC):
                a, b = j * NC + i, j * NC + (i + 1) % NC
                faces.append((a, b, b + NC, a + NC))
                uvs += [(i / NC, (j0 + j) / NZ), ((i + 1) / NC, (j0 + j) / NZ), ((i + 1) / NC, (j0 + j + 1) / NZ), (i / NC, (j0 + j + 1) / NZ)]
        cm = bpy.data.materials.new("column_own")
        cm.use_nodes = True
        nt = cm.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        t_, e_ = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
        t_.image, t_.extension = own, "EXTEND"
        nt.links.new(t_.outputs["Color"], e_.inputs["Color"])
        nt.links.new(e_.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
        bpy.data.objects.remove(col)
        col = wc.mesh_object("column_own", verts, faces, uvs, cm)
        col.visible_shadow = col.visible_diffuse = False
        wc.strokes(col, image=own, density=float(KV.get("dens_col", 70)), length=0.07, width=0.016, seed=91,
                   flow=wc.image_flow(own, lambda u, v: polar(360 * u, R_COL + 0.004, Z0 + (Z1 - Z0) * v), spacing=14))
    else:
        wc.project_paint(col, front_paint, pm, k, cams, float(KV.get("dens", 88)), 0.06, 0.014, 91, margin=0.75)
    if KV.get("march"):
        # Shot 22: the Founder and the Engineers climb in file past the camera, flat cards turned to it (brief: theatre
        # flats, no rigs), one step of the stair to each pulse of the music (timing/map.json). The paintings walk to the
        # right; the stair winds away to the left, so the cards are mirrored. Each figure is eight cards, the poses of
        # one climb drawn for this stair's rise and tread (scripts/walk_collage.py, gait 'climb'); the card goes on
        # and up with each change of pose and its standing foot stays on its step (human interventions 33).
        import json
        tm = json.loads((ROOT / "timing/map.json").read_text())
        f0 = next(s_ for s_ in tm["shots"] if str(s_["id"]) == KV["march"])["start_frame"]
        beats = [p_ * tm["fps"] - f0 + 1 for p_ in tm["grid"]["pulses_edit_s"]]
        A0, GAP_A, R_FIG = float(KV.get("a0", 50)), float(KV.get("gap", 2)) * DA, float(KV.get("r_fig", 1.2))

        def climbed(f):  # footfalls by frame f: one on each pulse
            n_ = int(np.searchsorted(beats, f, side="right")) - 1
            return n_ + (f - beats[n_]) / (beats[n_ + 1] - beats[n_])

        NEAR = float(KV.get("near", 0))
        cards = [("founder", "fig_founder", 1.92)] + [(f"engineer_{i}", "fig_engineer", 1.8) for i in range(int(KV.get("engineers", 4)))]
        for n_, (nm, pic, tall) in enumerate(cards):
            walk, start, up = None, KEY_A + A0 - n_ * GAP_A, 0.0
            if KV.get("poses", "8") != "1":
                wc.CARD_COVER = KV.get("cover", "1") == "1"
                walk = wc.walker(nm, pic, tall, (0, 0, 0), (0, -1, 0), gait=KV.get("gait", "climb"), trim=int(KV.get("trim", 4)))  # gait=climbx: the same climb in sixteen poses (human interventions 37)
                ob, up = walk.root, RISE / 2  # the empty is on the line through the middles of the treads
                if abs(walk.rise - RISE) > 0.004 or abs(walk.advance - math.radians(DA) * R_FIG) > 0.01:
                    print(f"NOTE: the climb was drawn for a rise of {walk.rise:.3f} m and a tread of {walk.advance:.3f} m; here {RISE:.3f} and {math.radians(DA) * R_FIG:.3f}")
                # on a footfall the landing sole's middle is over the middle of a tread
                first = wc.step(walk, 1, climbed(1))
                off = start - DA * first + math.degrees(walk.plant / R_FIG) - DA / 2
                start -= (off + DA / 2) % DA - DA / 2
            else:
                ob, first = wc.figure(nm, ROOT / f"assets/gen/cutouts/{pic}.png", tall, (0, 0, 0), (0, -1, 0)), climbed(1)
            # angles=1: the climber is a different painting from each side it is seen from (human interventions 39:
            # "more angles of the people themselves so that it makes sense visually when they're walking up the stairs
            # away from the camera"): from behind, from three-quarters behind, and in profile, each the same climb in
            # the same poses (scripts/climb_views.py), on one empty each, all moved as one; at each frame the one is
            # shown that is nearest to how the camera sees the climber, turned over for the other side.
            others = {}
            if walk and KV.get("angles") == "1":
                for v_ in ("back", "back34"):
                    if (ROOT / f"assets/gen/cutouts/{pic}_{v_}_{KV.get('gait', 'climb')}.json").exists():
                        others[v_] = wc.walker(f"{nm}_{v_}", f"{pic}_{v_}", tall, (0, 0, 0), (0, -1, 0), gait=KV.get("gait", "climb"), trim=int(KV.get("trim", 4)))
                    else:
                        print(f"NOTE: no {v_} view of {pic}")
            ob.scale.x = -1
            for f in range(1, S.frame_end + 1):
                steps = wc.step(walk, f, climbed(f)) if walk else climbed(f)
                a = start + DA * (steps - first)
                q = polar(a, R_FIG, helix_z(a) + up)
                d = view_at(f)[0] - q
                # A flat card turned to the camera cuts into the riser of the step above it, which then hides part of
                # the boots (human interventions 43: "22: check for feet clipping into the stairs"). near=<m>: the card
                # stands that much nearer the camera along the line of sight, and that much smaller, so it is where it
                # was in the picture and at the size it was, and in front of the step its feet are on.
                if NEAR:
                    q_ = q + d.normalized() * NEAR
                    sc = (d.length - NEAR) / d.length
                    ob.scale = (ob.scale.x / abs(ob.scale.x) * sc, sc, sc)
                    ob.keyframe_insert("scale", frame=f)
                    q = q_
                ob.location, ob.rotation_euler = q, (math.radians(90), 0, math.atan2(d.x, -d.y))
                # how the climber is seen: 0 degrees from straight behind, 90 in profile, 180 from the front; the
                # heading is the helix's tangent. Below zero it goes off to the camera's left.
                hd = Vector((-math.sin(math.radians(a)), math.cos(math.radians(a))))
                seen = math.degrees(Vector((-d.x, -d.y)).angle_signed(hd))
                if f in (1, S.frame_end // 2, S.frame_end):
                    print(f"SEEN {nm} frame {f}: from {seen:.0f} degrees off its back, {d.length:.2f} m away, at {a:.0f} degrees round")
                if others:
                    show = "back" if abs(seen) <= 22.5 and "back" in others else "back34" if abs(seen) <= 67.5 and "back34" in others else ""
                    left = seen < 0 if abs(seen) < 150 else ob.scale.x < 0
                    ob.scale.x = (-1 if left else 1) * abs(ob.scale.y)
                    ob.keyframe_insert("scale", frame=f)
                    for v_, w_ in others.items():
                        wc.step(w_, f, climbed(f))
                        w_.root.location, w_.root.rotation_euler, w_.root.scale = ob.location, ob.rotation_euler, ob.scale
                        for k_ in ("location", "rotation_euler", "scale"):
                            w_.root.keyframe_insert(k_, frame=f)
                    for v_, w_ in [("", walk)] + list(others.items()):
                        if v_ != show:
                            for c_ in w_.cards:
                                c_.hide_render = c_.hide_viewport = True
                                c_.keyframe_insert("hide_render", frame=f)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
    if KV.get("letters"):
        # Shot 46 (human interventions 43: "see about putting this on the actual staircase instead"): the chant's
        # last word, a letter to a step, going up the stair ahead of the camera: gilt cards made by code
        # (scripts/chant_letters.py), each standing on the middle of its tread and turned to the camera, each coming
        # up out of its step in its turn. Bare paint, as everything that moves; clear of the tread's strokes.
        import json
        L = json.loads((ROOT / "assets/gen/code/chant/letters.json").read_text())
        n_ = len(L["cards"])
        per = min(16.0, S.frame_end * 0.55 / n_)
        A0, EVERY, R_L, TALL = float(KV.get("a0", 30)), float(KV.get("every", 1)), float(KV.get("r_fig", 1.3)), float(KV.get("tall", 0.6))
        k0 = round((KEY_A + A0) / DA)
        for i, nm in enumerate(L["cards"]):
            a = (k0 + i * EVERY + 0.5) * DA
            foot = polar(a, R_L + float(KV.get("r_out", 0.0)) * i, helix_z(a) + RISE / 2 + 0.022)
            ob = wc.figure(f"letter_{i}", ROOT / "assets/gen/code/chant" / nm, (TALL + float(KV.get("grow", 0.0)) * i) * (1.12 if i == 0 else 1.0), (0, 0, 0), (0, -1, 0), n=40)
            for f in range(1, S.frame_end + 1):
                u = min(max((f - 1 - i * per) / 9, 0), 1)
                up = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2  # out and a little over, then back
                d = view_at(f)[0] - foot
                ob.location = foot + Vector((0, 0, -0.5 * TALL * (1 - up))) if u > 0 else Vector((0, 0, -200))
                ob.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y))
                ob.scale = (max(up, 0.01),) * 3
                for k_ in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(k_, frame=f)
            print(f"LETTER {i}: on step {k0 + i * EVERY:.0f}, {a - climb_at(1):.0f} degrees ahead of the camera at frame 1, up from frame {1 + i * per:.0f}")
    wc.paint_light()

wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / ("renders/m4/stair_paint.blend" if PAINT else "renders/m4/stair.blend")))
wc.render("anim" if MODE in ("orbit", "anim") else "still", KV, ROOT / "renders/m4/stair", KV.get("tag", "p"))
