"""M4, the spiral stair: a helix of real steps round a central column inside the round tower wall.

  blender -b --python blender/set_stair.py -- <still|orbit> [res=WxH] [spp=N] [tag=T] [q=0.55] [strokes=1] [frames=..]

Design: the picked painting set_stair (a helix round a column, lamplit). Every surface is built (decisions 23): the
wall is a cylinder with the library's stone painting, the column a cylinder, each step a wedge with a tread and a
riser, and a sloping soffit under the flight. The "orbit" of a stair is a climb: the camera walks one turn up the
steps, looking ahead. Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 0.55))
S = wc.start("m4_stair", frames=144, strokes=KV.get("strokes", "1") == "1")
R, R_COL = 2.2, 0.45  # the wall's inner face; the column
N_TURN, TURNS, RISE = 18, 2, 0.172  # steps per turn, turns, metres per step
N = N_TURN * TURNS
H = N * RISE
DA = 360 / N_TURN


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

wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/stair.blend"))
wc.render("anim" if MODE == "orbit" else "still", KV, ROOT / "renders/m4/stair", KV.get("tag", "p"))
