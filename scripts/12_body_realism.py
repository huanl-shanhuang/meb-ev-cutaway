# -*- coding: utf-8 -*-
"""阶段12A: 车身外覆盖件写实化重建 (肌肉线 / 钣金分缝 / 轮拱翻边 / 单层壳+内翻边)

做法:
  1. 沿车长放样截面, 截面轮廓上"画"出肩线/引擎盖筋线/轮拱隆起/门下内凹/后臀线
  2. 特征线两侧加密布点 (= 支撑循环边), 控制线条半径
  3. 单层曲面 (不做 solidify) + 边界内翻边 12mm -> 省一半面数, 面数全部用在曲面密度上
  4. 轮拱用"删面 + 边界顶点径向吸附到圆"实现, 避免布尔产生三角面破坏曲率连续
  5. 原地替换 ob.data, 对象/原点/父子/约束/NLA 动画全部保留
"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Matrix, Vector

BODY = "Body_车身"
sc = get_scene()
sc.frame_set(1)
bpy.context.view_layer.update()

R_ARCH = 0.40          # 轮拱半径 (轮胎外半径 0.34 + 60mm 间隙)
GAP = 0.0025           # 每块内缩 2.5mm -> 缝宽 5mm
FLANGE = 0.012         # 边界内翻边深度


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


def sstep(a, b, x):
    if a == b:
        return 1.0 if x >= a else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------- 轮廓表 (肩线内收 / 后臀外扩 / 车头车尾更圆更低) ----------------
Z_TOP = [(-2.1505, 0.72), (-2.10, 0.82), (-2.02, 0.92), (-1.95, 1.01), (-1.75, 1.18), (-1.48, 1.33),
         (-1.20, 1.40), (-0.80, 1.44), (-0.30, 1.45), (0.02, 1.40), (0.20, 1.34), (0.45, 1.22),
         (0.70, 1.09), (0.95, 0.97), (1.20, 0.93), (1.60, 0.85), (1.93, 0.72), (2.00, 0.66),
         (2.05, 0.60), (2.09, 0.55), (2.1095, 0.52)]
Z_BOT = [(-2.1505, 0.40), (-2.10, 0.32), (-2.02, 0.28), (-1.80, 0.22), (-1.40, 0.20), (1.40, 0.20),
         (1.80, 0.22), (1.93, 0.25), (2.00, 0.28), (2.05, 0.31), (2.09, 0.36), (2.1095, 0.40)]
Z_S = [(-2.1505, 0.66), (-2.10, 0.76), (-2.02, 0.86), (-1.90, 0.95), (-1.48, 1.02), (-0.80, 1.01),
       (0.0, 0.99), (0.50, 0.97), (0.95, 0.94), (1.20, 0.90), (1.60, 0.79), (1.93, 0.66),
       (2.00, 0.61), (2.05, 0.56), (2.09, 0.50), (2.1095, 0.46)]
Z_R = [(-2.1505, 0.70), (-2.10, 0.80), (-2.02, 0.91), (-1.95, 0.99), (-1.75, 1.13), (-1.48, 1.27),
       (-1.20, 1.33), (-0.80, 1.37), (-0.30, 1.38), (0.02, 1.33), (0.20, 1.27), (0.45, 1.16),
       (0.70, 1.05), (0.95, 0.99), (1.20, 0.95), (1.60, 0.83), (1.93, 0.70), (2.00, 0.64),
       (2.05, 0.58), (2.09, 0.53), (2.1095, 0.50)]
W_BOT = [(-2.1505, 0.34), (-2.10, 0.54), (-2.02, 0.74), (-1.80, 0.855), (-1.40, 0.87), (1.40, 0.87),
         (1.80, 0.855), (1.93, 0.82), (2.00, 0.77), (2.05, 0.69), (2.09, 0.53), (2.1095, 0.35)]
# 肩线内收 (比最大宽度小 ~4cm) -> 车身侧面形成"腰线内收"的肌肉感; 后臀/前翼子板处外扩
W_S = [(-2.1505, 0.38), (-2.10, 0.58), (-2.02, 0.76), (-1.80, 0.872), (-1.40, 0.885), (-1.12, 0.880),
       (-0.90, 0.872), (-0.30, 0.865), (0.30, 0.865), (0.80, 0.870), (1.00, 0.876), (1.40, 0.882),
       (1.80, 0.868), (1.93, 0.830), (2.00, 0.780), (2.05, 0.700), (2.09, 0.545), (2.1095, 0.37)]
W_R = [(-2.1505, 0.32), (-2.10, 0.52), (-2.02, 0.72), (-1.75, 0.68), (-1.48, 0.62), (-0.80, 0.62),
       (-0.30, 0.62), (0.02, 0.66), (0.45, 0.74), (0.95, 0.85), (1.20, 0.87), (1.60, 0.85),
       (1.93, 0.80), (2.00, 0.74), (2.05, 0.64), (2.09, 0.49), (2.1095, 0.31)]

# 环带 (半截面 56 段)
BANDS = (['SILL'] * 4 + ['LOWER'] * 17 + ['UFS'] * 2 + ['GLASS'] * 9 + ['UFT'] * 2 +
         ['RAIL'] * 2 + ['TOPFRAME'] * 2 + ['TOPCENTER'] * 18)
NS = len(BANDS)            # 56
NP = NS * 2 + 1            # 113 点/截面

T_LOW = (0.08, 0.16, 0.24, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72, 0.79, 0.85, 0.90, 0.94,
         0.965, 0.982, 0.993, 1.0)
T_UP = (0.02, 0.06, 0.12, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.88, 0.94, 1.0)


def section_new(x):
    """返回半截面 57 点 [(y, z)] (y>=0)"""
    zb, zs, zr, zt = crom(Z_BOT, x), crom(Z_S, x), crom(Z_R, x), crom(Z_TOP, x)
    wb, ws, wr = crom(W_BOT, x), crom(W_S, x), crom(W_R, x)
    zr = max(zr, zs + 0.02)
    zt = max(zt, zr + 0.005)

    w_arch = max(math.exp(-((x - XF) / 0.42) ** 2), math.exp(-((x - XR) / 0.42) ** 2))
    w_door = sstep(X_DOOR_F + 0.05, X_DOOR_F - 0.25, x) * sstep(X_DOOR_R2 - 0.05, X_DOOR_R2 + 0.25, x)
    w_hood = sstep(X_COWL - 0.05, X_COWL + 0.25, x) * sstep(X_HOOD_F + 0.02, X_HOOD_F - 0.15, x)

    pts = []
    hs = min(0.10, 0.35 * (zs - zb))
    ysill = wb + 0.35 * (ws - wb)

    # ---- SILL x4 ----
    for k in range(5):
        t = k / 4.0
        pts.append((wb + (ysill - wb) * t, zb + hs * t))

    # ---- LOWER x17 (t 向肩线聚拢 = 支撑循环边) ----
    for t in T_LOW:
        # 车身侧面外凸: 峰值在 t≈0.6 (门把手高度), 肩线处内收 -> 形成腰线高光带
        y = ysill + (ws - ysill) * t + 0.036 * math.sin(math.pi * (t ** 1.4))
        z = zb + hs + (zs - zb - hs) * t
        y -= w_door * 0.022 * math.exp(-((t - 0.33) / 0.16) ** 2)      # 门下内凹
        y += w_arch * 0.024 * math.exp(-((t - 0.62) / 0.26) ** 2)      # 翼子板/后臀隆起
        for xw in (XF, XR):                                            # 轮拱翻边
            d = math.hypot(x - xw, z - Z_AXLE)
            y += 0.012 * math.exp(-((d - R_ARCH) / 0.035) ** 2)
        pts.append((y, z))

    # ---- UPPER x13 (UFS2 + GLASS9 + UFT2) ----
    h = zr - zs
    for t in T_UP:
        y = ws + (wr - ws) * t + 0.015 * math.sin(math.pi * t)
        z = zs + h * t
        pts.append((y, z))

    # ---- TOP: RAIL2 + TOPFRAME2 + TOPCENTER18 (含引擎盖筋线加密) ----
    t_rail = min(0.25, 0.07 / max(wr, 0.2))
    t_tf = t_rail + min(0.20, 0.05 / max(wr, 0.2))
    yc = 0.30 - 0.08 * sstep(X_COWL, X_HOOD_F, x)          # 筋线向前收敛
    tc = max(t_tf + 0.12, min(0.86, 1.0 - yc / max(wr, 0.2)))
    ts = [t_rail * 0.5, t_rail, t_rail + (t_tf - t_rail) * 0.5, t_tf]
    ts += [t_tf + (tc - 0.075 - t_tf) * k / 7.0 for k in range(1, 8)]
    ts += [tc - 0.035, tc, tc + 0.035, tc + 0.075]          # 筋线峰值点必须命中
    ts += [tc + 0.075 + (1.0 - tc - 0.075) * k / 7.0 for k in range(1, 8)]
    for t in ts:
        y = wr * (1 - t)
        z = zr + (zt - zr) * math.sin(t * math.pi / 2)
        if w_hood > 0:                                     # 引擎盖筋线
            z += w_hood * 0.013 * math.exp(-((y - yc) / 0.030) ** 2)
        pts.append((y, z))
    return pts


def station_points(x):
    p = section_new(x)
    full = list(p)
    for k in range(NS - 1, -1, -1):
        full.append((-p[k][0], p[k][1]))
    return full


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
    if n.startswith(("Glass", "QuarterGlass", "Windshield", "RearGlass", "Roof")):
        MAT_OF[n] = "Glass"
    elif n.endswith("左半") or n in ("Door_FL_左前车门", "Door_RL_左后车门",
                                     "Fender_FL_左前翼子板", "Fender_RL_左后翼子板"):
        MAT_OF[n] = "BodyCut"
    else:
        MAT_OF[n] = "Body"

# ---------------- 站位 (6mm 间距, 分缝站位必须命中) ----------------
bounds = sorted(set([X_NOSE, 2.09, 2.05, 2.00, X_HOOD_F, X_COWL, X_WS_TOP, X_ROOF_R, X_GLASS_R,
                     X_HATCH_B, -2.10, X_TAIL, X_FEND_F_R, X_DOOR_F, X_DOOR_M1, X_DOOR_M2,
                     X_DOOR_R1, X_DOOR_R2]), reverse=True)
STEP = 0.006
xs = []
for a, b in zip(bounds[:-1], bounds[1:]):
    n = max(1, int(math.ceil((a - b) / STEP)))
    for k in range(n):
        xs.append(a + (b - a) * k / n)
xs.append(bounds[-1])

V = []
for x in xs:
    for (y, z) in station_points(x):
        V.append((x, y, z))
F = {}
for i in range(len(xs) - 1):
    xm = (xs[i] + xs[i + 1]) / 2.0
    for j in range(NP - 1):
        band = BANDS[j] if j < NS else BANDS[2 * NS - 1 - j]
        side = 'L' if j < NS else 'R'
        nm = assign(xm, band, side)
        F.setdefault(nm, []).append((i * NP + j, i * NP + j + 1, (i + 1) * NP + j + 1, (i + 1) * NP + j))
for nm, i, rev in (("Bumper_Front_前保险杠", 0, False), ("Bumper_Rear_后保险杠", len(xs) - 1, True)):
    base = i * NP
    cz = sum(V[base + j][2] for j in range(NP)) / NP
    cidx = len(V)
    V.append((V[base][0], 0.0, cz))
    for j in range(NP):
        j2 = (j + 1) % NP
        F.setdefault(nm, []).append((base + j, base + j2, cidx) if not rev else (base + j2, base + j, cidx))

print("stations:", len(xs), "| ring pts:", NP, "| quads:", (len(xs) - 1) * (NP - 1))

BODY_CENTER = Vector((0.0, 0.0, 0.7))
ARCH = {"Fender_FL_左前翼子板": [(XF, 1)], "Fender_FR_右前翼子板": [(XF, -1)],
        "Fender_RL_左后翼子板": [(XR, 1)], "Fender_RR_右后翼子板": [(XR, -1)],
        "Door_RL_左后车门": [(XR, 1)], "Door_RR_右后车门": [(XR, -1)],
        "BodyShell_L_白车身左半": [(XF, 1), (XR, 1)], "BodyShell_R_白车身右半": [(XF, -1), (XR, -1)]}


def arch_cut(me, xw, side):
    bm = bmesh.new()
    bm.from_mesh(me)
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(c.y) < 0.40 or (c.y > 0) != (side > 0):
            continue
        if math.hypot(c.x - xw, c.z - Z_AXLE) < R_ARCH:
            dead.append(f)
    if dead:
        dv = set()
        for f in dead:
            for v in f.verts:
                dv.add(v)
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        keep = set()
        for f in bm.faces:
            for v in f.verts:
                keep.add(v)
        for v in (dv & keep):
            dx, dz = v.co.x - xw, v.co.z - Z_AXLE
            d = math.hypot(dx, dz)
            if d > 1e-6:
                v.co.x = xw + dx / d * R_ARCH
                v.co.z = Z_AXLE + dz / d * R_ARCH
    bm.to_mesh(me)
    bm.free()


def seam_and_flange(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    ret = bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=GAP,
                                 use_even_offset=True, use_boundary=True)
    ring = [g for g in ret['faces']]
    if ring:
        bmesh.ops.delete(bm, geom=ring, context='FACES')
    bm.normal_update()
    bedges = [e for e in bm.edges if e.is_boundary]
    nrm = {}
    for e in bedges:
        for v in e.verts:
            nrm[v] = v.normal.copy()
    ret2 = bmesh.ops.extrude_edge_only(bm, edges=bedges)
    for g in ret2['geom']:
        if isinstance(g, bmesh.types.BMVert):
            for e in g.link_edges:
                o = e.other_vert(g)
                if o in nrm:
                    g.co -= nrm[o] * FLANGE
                    break
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()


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
    me = bpy.data.meshes.new("REAL_" + nm)
    me.from_pydata(verts, [], faces2)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    s = 0.0
    for p in me.polygons:
        s += p.normal.dot(p.center - BODY_CENTER) * p.area
    if s < 0:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
    for x, side in ARCH.get(nm, []):
        arch_cut(me, x, side)
    seam_and_flange(me)
    me.materials.append(M(MAT_OF[nm]))
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(42))
    except Exception as e:
        print("sharp:", e)
    ow = tgt.matrix_world.translation.copy()
    me.transform(Matrix.Translation(-ow))
    old = tgt.data
    old.name = "OLD_LOWPOLY2_" + nm
    old.use_fake_user = True
    me.name = nm
    tgt.data = me
    report.append((nm, len(old.polygons), len(me.polygons)))

print("rebuilt panels:", len(report))
tot_old = tot_new = 0
for r in report:
    tot_old += r[1]
    tot_new += r[2]
    print("  %-28s faces %6d -> %6d" % (r[0], r[1], r[2]))
print("外观件面数合计: %d -> %d" % (tot_old, tot_new))
print("stage12A body realism done")
