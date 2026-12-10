"""M4, the mirror-world: a bright vaulted hall lined with tall arched mirrors, a glass floor, and one arched window at
the far end through which the valley burns (shot 38). After the picked paintings set_mirror and set_valley_fire.

  blender -b --python blender/set_mirror.py -- plate [res=1536x864]                    the plain key frame to repaint (decisions 24)
  blender -b --python blender/set_mirror.py -- <still|anim> paint=<repaint> clean=<clean plate> [frames=..]

Built (decisions 23): the floor, two side walls with five arched recesses each holding a mirror set back from the
wall's face, pilasters between them, a barrel vault with ribs, the end wall with its window, and behind the window a
backdrop carrying the burning valley. In the plain render the mirrors and floor reflect; in the painted set the
reflections are paint. Run under scripts/capped.sh.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world_common as wc  # noqa: E402
from world_common import ROOT, Vector, bpy  # noqa: E402

MODE, KV = wc.args()
Q = float(KV.get("q", 1.0))
PAINT, PLATE = KV.get("paint"), MODE == "plate"
S = wc.start("m4_mirror", frames=int(KV.get("n", 120)), strokes=False)
HW, Y0, Y1, Z_SPRING = 3.0, -8.0, 8.0, 3.6  # half the hall's width; its two ends; where the vault springs
N_BAY = 5
BAY = (Y1 - Y0) / N_BAY
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def gloss(name, rgb, rough, metal=0.0):
    m = wc.flat_mat(name, rgb, rough=rough)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
    return m


white, chrome, glass = wc.flat_mat("plaster", (0.72, 0.76, 0.86)), gloss("chrome", (0.9, 0.92, 0.95), 0.04, 1.0), gloss("glass_floor", (0.85, 0.9, 0.97), 0.08, 0.6)
parts = {"hall": [], "mirrors": [], "window": []}


def cut_wall(name, origin, du, dv, nu, nv, mat, hole):
    """A flat wall from origin spanning du (across) and dv (up), cut nu by nv, without the cells where hole(s, z) is true
    (s metres along du, z metres along dv), then given depth."""
    o, du, dv = Vector(origin), Vector(du), Vector(dv)
    verts = [o + du * (i / nu) + dv * (j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)
             if not hole((i + 0.5) / nu * du.length, (j + 0.5) / nv * dv.length)]
    return wc.solid(name, verts, faces, mat)


def arch(s, z, mid, half, sill, spring):
    """Inside an arched opening centred on mid: straight sides from sill to spring, a half round above."""
    return abs(s - mid) < half and sill < z and (z < spring or (s - mid) ** 2 + (z - spring) ** 2 < half * half)


# ---- floor, side walls with their recesses and mirrors, pilasters ----
parts["hall"].append(cut_wall("floor", (-HW, Y0 - 3, 0), (2 * HW, 0, 0), (0, Y1 - Y0 + 3, 0), 30, 95, glass, lambda s, z: False))
M_HALF, M_SILL, M_SPRING = BAY * 0.36, 0.25, 2.6
for sgn, nm in ((-1, "left"), (1, "right")):
    w = cut_wall(f"wall_{nm}", (sgn * HW, Y0 - 3, 0), (0, Y1 - Y0 + 3, 0), (0, 0, Z_SPRING), 380, 90, white,
                 lambda s, z: any(arch(s - 3, z, BAY * (b + 0.5), M_HALF, M_SILL, M_SPRING) for b in range(N_BAY)))
    sol = w.modifiers.new("depth", "SOLIDIFY")
    sol.thickness, sol.offset = 0.22, 1.0 if sgn > 0 else -1.0
    wc.activate(w)
    bpy.ops.object.modifier_apply(modifier="depth")
    parts["hall"].append(w)
    parts["mirrors"].append(cut_wall(f"mirror_{nm}", (sgn * (HW + 0.2), Y0, 0), (0, Y1 - Y0, 0), (0, 0, Z_SPRING), 80, 18, chrome, lambda s, z: False))
    for b in range(N_BAY + 1):
        parts["hall"].append(wc.obox(f"pilaster_{nm}_{b}", (sgn * (HW - 0.07), Y0 + BAY * b, Z_SPRING / 2), X, Y, Z, (0.14, 0.34, Z_SPRING), chrome, cuts=2))

    # the recesses' arches rise past the wall's top: a board over the wall's thickness closes them (without it the
    # white world showed through above every mirror)
    parts["hall"].append(wc.obox(f"wall_cap_{nm}", (sgn * (HW + 0.11), (Y0 - 3 + Y1) / 2, Z_SPRING + 0.01), X, Y, Z, (0.26, Y1 - Y0 + 3, 0.02), white, cuts=2))

# ---- the vault: a half barrel with a rib over every pilaster ----
NV, NY = 36, 64
verts = [(HW * math.cos(math.pi * i / NV), Y0 - 3 + (Y1 - Y0 + 3) * j / NY, Z_SPRING + HW * 0.8 * math.sin(math.pi * i / NV)) for j in range(NY + 1) for i in range(NV + 1)]
faces = [(j * (NV + 1) + i, j * (NV + 1) + i + 1, (j + 1) * (NV + 1) + i + 1, (j + 1) * (NV + 1) + i) for j in range(NY) for i in range(NV)]
parts["hall"].append(wc.solid("vault", verts, faces, white))
for b in range(N_BAY + 1):
    y = Y0 + BAY * b
    rv, rf = [], []
    for i in range(NV + 1):
        a = math.pi * i / NV
        for (r, dy) in ((1.0, -0.14), (0.95, -0.14), (0.95, 0.14), (1.0, 0.14)):
            rv.append((HW * r * math.cos(a), y + dy, Z_SPRING + HW * 0.8 * r * math.sin(a)))
    for i in range(NV):
        b4 = i * 4
        rf += [(b4, b4 + 4, b4 + 5, b4 + 1), (b4 + 1, b4 + 5, b4 + 6, b4 + 2), (b4 + 2, b4 + 6, b4 + 7, b4 + 3)]
    parts["hall"].append(wc.solid(f"rib_{b}", rv, rf, chrome))

# ---- the end wall, its window, and the burning valley behind it ----
W_HALF, W_SILL, W_SPRING = 1.5, 0.55, 3.7  # as wide and as tall as the picked repaint paints it (repaint_mirror_s1108)
end = cut_wall("wall_end", (-HW, Y1, 0), (2 * HW, 0, 0), (0, 0, Z_SPRING + HW * 0.8), 120, 120, white,
               lambda s, z: arch(s, z, HW, W_HALF, W_SILL, W_SPRING) or (z > Z_SPRING and ((s - HW) / HW) ** 2 + ((z - Z_SPRING) / (HW * 0.8)) ** 2 > 1))
sol = end.modifiers.new("depth", "SOLIDIFY")
sol.thickness, sol.offset = 0.35, -1.0
wc.activate(end)
bpy.ops.object.modifier_apply(modifier="depth")
parts["hall"].append(end)
fire_img = wc.load(wc.still("set_valley_fire"))
BACK_W = 30.0
back = wc.grid_plane("valley_fire", BACK_W, BACK_W * fire_img.size[1] / fire_img.size[0], 32, 18, wc.image_mat("valley_fire", fire_img, emit=1.0))
back.rotation_euler, back.location = (math.radians(90), 0, 0), (0, Y1 + 14, -5.5)
parts["window"].append(back)

# ---- camera: down the hall to the window ----
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "cam"
cam.data.sensor_width, cam.data.clip_start = 36, 0.05
S.camera = cam
KEY_POS, KEY_AIM, KEY_LENS, SHOT_LENS = Vector((0.0, -7.2, 1.6)), Vector((0, 8, 2.0)), 16, 21
cam.location, cam.rotation_euler, cam.data.lens = KEY_POS, (KEY_AIM - KEY_POS).to_track_quat("-Z", "Y").to_euler(), KEY_LENS
PM, K = wc.cam_matrices(cam, [1])[0], KEY_LENS / 36

if PLATE:
    for y in (-5, 0, 5):
        bpy.ops.object.light_add(type="AREA", location=(0, y, Z_SPRING + 1.6))
        L = bpy.context.object
        L.data.energy, L.data.size, L.data.color = 70, 3.0, (1.0, 0.98, 0.95)
    S.world = bpy.data.worlds.new("bright")
    S.world.use_nodes = True
    S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 1.0, 1)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
    wc.render_setup(KV, 1536, 864)
    S.cycles.max_bounces = 8
    wc.render("still", {**KV, "matte": "0"}, ROOT / "renders/m4/mirror", KV.get("tag", "plate"))
    sys.exit(0)


# ---- the painted set (decisions 24): the repaint projected from the key camera; the move is a walk down the hall ----
END_POS, END_AIM = Vector((0.0, -5.0, 1.6)), Vector((0, 8, 2.0))
cam.data.lens = SHOT_LENS
cams = [PM] + wc.push_move(cam, KEY_POS, KEY_AIM, END_POS, END_AIM, S.frame_end)
wc.STROKES = KV.get("strokes", "1") == "1"
paint = wc.load(ROOT / PAINT)
hall = wc.joined("hall", parts["hall"] + parts["mirrors"], cuts=0)
# two layers, each with its own colours (decisions 27): the hall, and the valley far behind its window (bare paint)
hall_paint, back_plate = wc.layers(ROOT / PAINT, None, [hall], PM, K, ROOT / "assets/gen/cutouts/repaint_mirror_window_plate.png")
for o in parts["window"]:
    wc.project_paint(o, back_plate, PM, K, cams, 0)
wc.project_paint(hall, hall_paint, PM, K, cams, *wc.px_stroke(6.0, K, 1536, q=Q), 90)
wc.paint_light()
wc.render_setup(KV)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "renders/m4/mirror_paint.blend"))
wc.render(MODE, KV, ROOT / "renders/m4/mirror", KV.get("tag", "p"))
