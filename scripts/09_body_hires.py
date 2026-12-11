# -*- coding: utf-8 -*-
"""阶段9: 车身外覆盖件高精度重建 (A级曲面/钣金分缝/边缘圆角/高密度网格)
只替换车身外覆盖件的网格数据 (原地替换 ob.data), 对象本身、原点、父子关系、约束、动画全部保留.
底盘/电池/电机/悬架/车轮/内饰/后视镜 一律不动.
"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Matrix, Vector

BODY = "Body_车身"
sc = get_scene()
sc.frame_set(1)
bpy.context.view_layer.update()

# ---------------- 轮廓公式 (与 01_body.py 完全一致, 仅加密采样) ----------------
def crom(pts, x):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    i = 0
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            break
    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    m0 = (y1 - y0) / (x1 - x0) if i == 0 else (y1 - ys[i - 1]) / (x1 - xs[i - 1])
    m1 = (y1 - y0) / (x1 - x0) if i == n - 2 else (ys[i + 2] - y0) / (xs[i + 2] - x0)
    h = x1 - x0
    t = (x - x0) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * y0 + (t ** 3 - 2 * t ** 2 + t) * h * m0 +
            (-2 * t ** 3 + 3 * t ** 2) * y1 + (t ** 3 - t ** 2) * h * m1)


Z_TOP = [(-2.1505, 0.72), (-2.10, 0.84), (-2.02, 0.94), (-1.95, 1.02), (-1.75, 1.18), (-1.48, 1.33),
         (-1.20, 1.40), (-0.80, 1.44), (-0.30, 1.45), (0.02, 1.40), (0.20, 1.34), (0.45, 1.22),
         (0.70, 1.09), (0.95, 0.97), (1.20, 0.93), (1.60, 0.87), (1.93, 0.76), (2.05, 0.66),
         (2.1095, 0.56)]
Z_BOT = [(-2.1505, 0.40), (-2.10, 0.32), (-2.02, 0.28), (-1.80, 0.22), (-1.40, 0.20), (1.40, 0.20),
         (1.80, 0.22), (1.93, 0.24), (2.05, 0.28), (2.1095, 0.34)]
Z_S = [(-2.1505, 0.66), (-2.10, 0.78), (-2.02, 0.88), (-1.90, 0.95), (-1.48, 1.02), (-0.80, 1.01),
       (0.0, 0.99), (0.50, 0.97), (0.95, 0.94), (1.20, 0.90), (1.60, 0.80), (1.93, 0.68),
       (2.05, 0.58), (2.1095, 0.50)]
Z_R = [(-2.1505, 0.70), (-2.10, 0.82), (-2.02, 0.93), (-1.95, 1.00), (-1.75, 1.13), (-1.48, 1.27),
       (-1.20, 1.33), (-0.80, 1.37), (-0.30, 1.38), (0.02, 1.33), (0.20, 1.27), (0.45, 1.16),
       (0.70, 1.05), (0.95, 0.99), (1.20, 0.95), (1.60, 0.85), (1.93, 0.74), (2.05, 0.64),
       (2.1095, 0.54)]
W_BOT = [(-2.1505, 0.50), (-2.10, 0.70), (-2.02, 0.80), (-1.80, 0.86), (-1.40, 0.88), (1.40, 0.88),
         (1.80, 0.86), (1.93, 0.84), (2.05, 0.76), (2.1095, 0.52)]
W_S = [(-2.1505, 0.55), (-2.10, 0.76), (-2.02, 0.85), (-1.80, 0.895), (-1.40, 0.90), (-0.30, 0.9045),
       (0.30, 0.9045), (1.40, 0.895), (1.80, 0.88), (1.93, 0.85), (2.05, 0.78), (2.1095, 0.55)]
W_R = [(-2.1505, 0.50), (-2.10, 0.70), (-2.02, 0.78), (-1.75, 0.68), (-1.48, 0.62), (-0.80, 0.62),
       (-0.30, 0.62), (0.02, 0.66), (0.45, 0.74), (0.95, 0.85), (1.20, 0.87), (1.60, 0.86),
       (1.93, 0.83), (2.05, 0.76), (2.1095, 0.52)]

# 环带 (半截面 42 段: 4+10+2+8+2+2+2+12)
BANDS_HI = (['SILL'] * 4 + ['LOWER'] * 10 + ['UFS'] * 2 + ['GLASS'] * 8 + ['UFT'] * 2 +
            ['RAIL'] * 2 + ['TOPFRAME'] * 2 + ['TOPCENTER'] * 12)
NS_HALF = len(BANDS_HI)          # 42
NP = NS_HALF * 2 + 1             # 85 点/截面


def section_hi(x):
    zb, zs, zr, zt = crom(Z_BOT, x), crom(Z_S, x), crom(Z_R, x), crom(Z_TOP, x)
    wb, ws, wr = crom(W_BOT, x), crom(W_S, x), crom(W_R, x)
    zr = max(zr, zs + 0.02)
    zt = max(zt, zr + 0.005)
    pts = []
    hs = min(0.10, 0.35 * (zs - zb))
    ysill = wb + 0.35 * (ws - wb)
    for k in range(5):                                     # SILL x4
        t = k / 4.0
        pts.append((wb + (ysill - wb) * t, zb + hs * t))
    for k in range(1, 11):                                 # LOWER x10
        t = k / 10.0
        pts.append((ysill + (ws - ysill) * t + 0.02 * math.sin(math.pi * t),
                    zb + hs + (zs - zb - hs) * t))
    h = zr - zs
    for k in range(1, 13):                                 # UPPER x12 (UFS2 + GLASS8 + UFT2)
        t = k / 12.0
        pts.append((ws + (wr - ws) * t + 0.015 * math.sin(math.pi * t), zs + h * t))
    t_rail = min(0.25, 0.07 / max(wr, 0.2))
    t_tf = t_rail + min(0.20, 0.05 / max(wr, 0.2))
    ts = [t_rail * 0.5, t_rail, t_rail + (t_tf - t_rail) * 0.5, t_tf]
    ts += [t_tf + (1 - t_tf) * k / 12.0 for k in range(1, 13)]
    for t in ts:                                           # TOP x16
        pts.append((wr * (1 - t), zr + (zt - zr) * math.sin(t * math.pi / 2)))
    return pts                                             # 43 点 (y>=0)


def station_points_hi(x):
    p = section_hi(x)
    full = list(p)
    for k in range(NS_HALF - 1, -1, -1):
        full.append((-p[k][0], p[k][1]))
    return full                                            # 85 点


def shell_n(s): return "BodyShell_L_白车身左半" if s == 'L' else "BodyShell_R_白车身右半"
def fend_f(s): return "Fender_FL_左前翼子板" if s == 'L' else "Fender_FR_右前翼子板"
def fend_r(s): return "Fender_RL_左后翼子板" if s == 'L' else "Fender_RR_右后翼子板"
def door_f(s): return "Door_FL_左前车门" if s == 'L' else "Door_FR_右前车门"
def door_r(s): return "Door_RL_左后车门" if s == 'L' else "Door_RR_右后车门"
def glass_f(s): return "Glass_FL_左前车窗" if s == 'L' else "Glass_FR_右前车窗"
def glass_r(s): return "Glass_RL_左后车窗" if s == 'L' else "Glass_RR_右后车窗"
def qglass(s): return "QuarterGlass_L_左后侧窗" if s == 'L' else "QuarterGlass_R_右后侧窗"


def side_panel(xm, band, s):
    if xm > X_FEND_F_R:
        return fend_f(s)
    if xm > X_DOOR_F:
        return shell_n(s)
    if xm > X_DOOR_M1:
        return glass_f(s) if band == 'GLASS' else door_f(s)
    if xm > X_DOOR_M2:
        return shell_n(s)
    if xm > X_DOOR_R1:
        return glass_r(s) if band == 'GLASS' else door_r(s)
    if xm > X_DOOR_R2:
        return shell_n(s)
    if band == 'GLASS' and xm > X_ROOF_R:
        return qglass(s)
    return fend_r(s)


def assign(xm, band, s):
    if xm > X_HOOD_F:
        return "Bumper_Front_前保险杠"
    if xm < X_HATCH_B:
        return "Bumper_Rear_后保险杠"
    if xm > X_COWL:
        if band in ('TOPFRAME', 'TOPCENTER'):
            return "Hood_引擎盖"
        if band == 'SILL':
            return shell_n(s)
        return fend_f(s)
    if xm > X_WS_TOP:
        if band == 'TOPCENTER':
            return "Windshield_前挡风玻璃"
        if band in ('RAIL', 'TOPFRAME', 'SILL'):
            return shell_n(s)
        return side_panel(xm, band, s)
    if xm > X_ROOF_R:
        if band == 'TOPCENTER':
            return "Roof_车顶"
        if band in ('RAIL', 'TOPFRAME', 'SILL'):
            return shell_n(s)
        return side_panel(xm, band, s)
    if band in ('RAIL', 'SILL'):
        return shell_n(s)
    if band == 'TOPFRAME':
        return "Tailgate_尾门"
    if band == 'TOPCENTER':
        return "RearGlass_后挡风玻璃" if xm > X_GLASS_R else "Tailgate_尾门"
    return side_panel(xm, band, s)


MAT_OF = {}
for n in ["BodyShell_L_白车身左半", "BodyShell_R_白车身右半", "Hood_引擎盖", "Windshield_前挡风玻璃",
          "Roof_车顶", "Tailgate_尾门", "RearGlass_后挡风玻璃",
          "Door_FL_左前车门", "Door_FR_右前车门", "Door_RL_左后车门", "Door_RR_右后车门",
          "Glass_FL_左前车窗", "Glass_FR_右前车窗", "Glass_RL_左后车窗", "Glass_RR_右后车窗",
          "Fender_FL_左前翼子板", "Fender_FR_右前翼子板", "Fender_RL_左后翼子板", "Fender_RR_右后翼子板",
          "QuarterGlass_L_左后侧窗", "QuarterGlass_R_右后侧窗",
          "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠"]:
    if n.startswith("Glass") or n.startswith("QuarterGlass") or n.startswith("Windshield") or n.startswith("RearGlass"):
        MAT_OF[n] = "Glass"
    elif n.startswith("Roof"):
        MAT_OF[n] = "Glass"
    elif n.endswith("左半") or n in ("Door_FL_左前车门", "Door_RL_左后车门", "Fender_FL_左前翼子板",
                                     "Fender_RL_左后翼子板"):
        MAT_OF[n] = "BodyCut"
    else:
        MAT_OF[n] = "Body"

# ---------------- 高密度站位 (原始站位 x4 加密, 分缝站位保持不变) ----------------
bounds = sorted(set([X_NOSE, 2.05, X_HOOD_F, X_COWL, X_WS_TOP, X_ROOF_R, X_GLASS_R, X_HATCH_B,
                     -2.10, X_TAIL, X_FEND_F_R, X_DOOR_F, X_DOOR_M1, X_DOOR_M2, X_DOOR_R1,
                     X_DOOR_R2]), reverse=True)
xs0 = []
for a, b in zip(bounds[:-1], bounds[1:]):
    n = max(1, int(math.ceil((a - b) / 0.13)))
    for k in range(n):
        xs0.append(a + (b - a) * k / n)
xs0.append(bounds[-1])
SUB = 4
xs = []
for a, b in zip(xs0[:-1], xs0[1:]):
    for k in range(SUB):
        xs.append(a + (b - a) * k / SUB)
xs.append(xs0[-1])

V = []
for x in xs:
    for (y, z) in station_points_hi(x):
        V.append((x, y, z))
F = {}
for i in range(len(xs) - 1):
    xm = (xs[i] + xs[i + 1]) / 2.0
    for j in range(NP - 1):
        band = BANDS_HI[j] if j < NS_HALF else BANDS_HI[2 * NS_HALF - 1 - j]
        side = 'L' if j < NS_HALF else 'R'
        nm = assign(xm, band, side)
        F.setdefault(nm, []).append((i * NP + j, i * NP + j + 1, (i + 1) * NP + j + 1, (i + 1) * NP + j))
# 前后端面: 三角扇 (中心点)
for nm, i, rev in (("Bumper_Front_前保险杠", 0, False), ("Bumper_Rear_后保险杠", len(xs) - 1, True)):
    base = i * NP
    cz = sum(V[base + j][2] for j in range(NP)) / NP
    cidx = len(V)
    V.append((V[base][0], 0.0, cz))
    for j in range(NP):
        j2 = (j + 1) % NP
        F.setdefault(nm, []).append((base + j, base + j2, cidx) if not rev else (base + j2, base + j, cidx))

print("stations:", len(xs), "| ring pts:", NP, "| total quads:", len(xs) * (NP - 1))

# ---------------- 逐块重建 + 原地替换 ----------------
BODY_CENTER = Vector((0.0, 0.0, 0.7))
GAP = 0.002          # 钣金分缝: 每块内缩 2mm -> 缝宽约 4mm
THICK = 0.02
ARCH = {"Fender_FL_左前翼子板": [(XF, 1)], "Fender_FR_右前翼子板": [(XF, -1)],
        "Fender_RL_左后翼子板": [(XR, 1)], "Fender_RR_右后翼子板": [(XR, -1)],
        "Door_RL_左后车门": [(XR, 1)], "Door_RR_右后车门": [(XR, -1)],
        "BodyShell_L_白车身左半": [(XF, 1), (XR, 1)], "BodyShell_R_白车身右半": [(XF, -1), (XR, -1)]}


def arch_cut(tmp, x, side):
    v, f = cyl((x, side * 0.45, Z_AXLE), (x, side * 1.15, Z_AXLE), 0.40, segs=96)
    cutter = make_obj("__arch_cutter", v, f, coll=BODY)
    mod = tmp.modifiers.new("Arch", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    try:
        mod.solver = 'EXACT'
    except Exception:
        pass
    apply_mods(tmp)
    remove_objs(["__arch_cutter"])


report = []
for nm, faces in F.items():
    tgt = bpy.data.objects.get(nm)
    if tgt is None:
        print("skip (no object):", nm)
        continue
    used = sorted({i for f in faces for i in f})
    remap = {o: k for k, o in enumerate(used)}
    verts = [V[o] for o in used]
    faces2 = [tuple(remap[i] for i in f) for f in faces]
    me = bpy.data.meshes.new("HI_" + nm)
    me.from_pydata(verts, [], faces2)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    s = 0.0
    for p in me.polygons:
        s += p.normal.dot(p.center - BODY_CENTER) * p.area
    if s < 0:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    # 钣金分缝: 整块内缩
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=GAP, use_even_offset=True, use_boundary=True)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M(MAT_OF[nm]))
    tmp = bpy.data.objects.new("__hi_" + nm, me)
    get_col(BODY).objects.link(tmp)
    mod = tmp.modifiers.new("Solid", 'SOLIDIFY')
    mod.thickness = THICK
    mod.offset = -1.0
    apply_mods(tmp)
    for x, side in ARCH.get(nm, []):
        arch_cut(tmp, x, side)
    bv = tmp.modifiers.new("Bevel", 'BEVEL')       # 边缘圆角
    bv.width = 0.004
    bv.segments = 2
    bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(60)
    apply_mods(tmp)
    me = tmp.data
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(50))
    except Exception as e:
        print("sharp:", e)
    # 原地替换: 网格转到目标对象的本地坐标 (装配姿态下的世界原点)
    ow = tgt.matrix_world.translation.copy()
    me.transform(Matrix.Translation(-ow))
    old = tgt.data
    old.name = "OLD_LOWPOLY_" + nm
    old.use_fake_user = True
    me.name = nm
    tgt.data = me
    bpy.data.objects.remove(tmp, do_unlink=True)
    report.append((nm, len(old.vertices), len(me.vertices), len(me.polygons)))

print("rebuilt panels:", len(report))
for r in report:
    print("  %-28s verts %5d -> %5d | faces %5d" % (r[0], r[1], r[2], r[3]))
save_blend("stage9_body_hires")
print("stage9 body hires done")
