# -*- coding: utf-8 -*-
"""阶段1: 车身系统 (白车身/车门/引擎盖/尾门/翼子板/车顶/玻璃/保险杠/后视镜)"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

BODY = "Body_车身"
NAMES = ["BodyShell_L_白车身左半", "BodyShell_R_白车身右半", "Hood_引擎盖", "Windshield_前挡风玻璃",
         "Roof_车顶", "Tailgate_尾门", "RearGlass_后挡风玻璃",
         "Door_FL_左前车门", "Door_FR_右前车门", "Door_RL_左后车门", "Door_RR_右后车门",
         "Glass_FL_左前车窗", "Glass_FR_右前车窗", "Glass_RL_左后车窗", "Glass_RR_右后车窗",
         "Mirror_L_左后视镜", "Mirror_R_右后视镜",
         "Fender_FL_左前翼子板", "Fender_FR_右前翼子板", "Fender_RL_左后翼子板", "Fender_RR_右后翼子板",
         "QuarterGlass_L_左后侧窗", "QuarterGlass_R_右后侧窗",
         "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠"]
remove_objs(NAMES)

body_sys = bpy.data.objects["Body_车身系统"]


# ---------- 轮廓控制点 (x 升序: 车尾 -> 车头) ----------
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

BANDS = (['SILL', 'SILL'] + ['LOWER'] * 5 + ['UFS'] + ['GLASS'] * 4 + ['UFT'] +
         ['RAIL', 'TOPFRAME'] + ['TOPCENTER'] * 6)
assert len(BANDS) == 21


def stations():
    bounds = sorted(set([X_NOSE, 2.05, X_HOOD_F, X_COWL, X_WS_TOP, X_ROOF_R, X_GLASS_R, X_HATCH_B,
                         -2.10, X_TAIL, X_FEND_F_R, X_DOOR_F, X_DOOR_M1, X_DOOR_M2, X_DOOR_R1,
                         X_DOOR_R2]), reverse=True)
    xs = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        n = max(1, int(math.ceil((a - b) / 0.13)))
        for k in range(n):
            xs.append(a + (b - a) * k / n)
    xs.append(bounds[-1])
    return xs


def section(x):
    zb, zs, zr, zt = crom(Z_BOT, x), crom(Z_S, x), crom(Z_R, x), crom(Z_TOP, x)
    wb, ws, wr = crom(W_BOT, x), crom(W_S, x), crom(W_R, x)
    zr = max(zr, zs + 0.02)
    zt = max(zt, zr + 0.005)
    pts = []
    hs = min(0.10, 0.35 * (zs - zb))
    ysill = wb + 0.35 * (ws - wb)
    for k in range(3):                                    # SILL x2
        t = k / 2.0
        pts.append((wb + (ysill - wb) * t, zb + hs * t))
    for k in range(1, 6):                                 # LOWER x5
        t = k / 5.0
        pts.append((ysill + (ws - ysill) * t + 0.02 * math.sin(math.pi * t),
                    zb + hs + (zs - zb - hs) * t))
    h = zr - zs
    for k in range(1, 7):                                 # UPPER x6 (UFS, GLASSx4, UFT)
        t = k / 6.0
        pts.append((ws + (wr - ws) * t + 0.015 * math.sin(math.pi * t), zs + h * t))
    t_rail = min(0.25, 0.07 / max(wr, 0.2))
    t_tf = t_rail + min(0.20, 0.05 / max(wr, 0.2))
    ts = [t_rail, t_tf] + [t_tf + (1 - t_tf) * k / 6.0 for k in range(1, 7)]
    for t in ts:                                          # TOP x8
        pts.append((wr * (1 - t), zr + (zt - zr) * math.sin(t * math.pi / 2)))
    return pts                                            # 22 点 (y>=0)


def station_points(x):
    p = section(x)
    full = list(p)
    for k in range(20, -1, -1):
        full.append((-p[k][0], p[k][1]))
    return full                                           # 43 点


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
    if xm > X_COWL:                                   # 引擎盖区
        if band in ('TOPFRAME', 'TOPCENTER'):
            return "Hood_引擎盖"
        if band == 'SILL':
            return shell_n(s)
        return fend_f(s)
    if xm > X_WS_TOP:                                 # 前挡区
        if band == 'TOPCENTER':
            return "Windshield_前挡风玻璃"
        if band in ('RAIL', 'TOPFRAME', 'SILL'):
            return shell_n(s)
        return side_panel(xm, band, s)
    if xm > X_ROOF_R:                                 # 车顶区
        if band == 'TOPCENTER':
            return "Roof_车顶"
        if band in ('RAIL', 'TOPFRAME', 'SILL'):
            return shell_n(s)
        return side_panel(xm, band, s)
    if band in ('RAIL', 'SILL'):                      # 尾门区
        return shell_n(s)
    if band == 'TOPFRAME':
        return "Tailgate_尾门"
    if band == 'TOPCENTER':
        return "RearGlass_后挡风玻璃" if xm > X_GLASS_R else "Tailgate_尾门"
    return side_panel(xm, band, s)


xs = stations()
NP = 43
V = []
for x in xs:
    for (y, z) in station_points(x):
        V.append((x, y, z))
F = {}
for i in range(len(xs) - 1):
    xm = (xs[i] + xs[i + 1]) / 2.0
    for j in range(42):
        band = BANDS[j] if j < 21 else BANDS[41 - j]
        side = 'L' if j < 21 else 'R'
        nm = assign(xm, band, side)
        F.setdefault(nm, []).append((i * NP + j, i * NP + j + 1, (i + 1) * NP + j + 1, (i + 1) * NP + j))
F.setdefault("Bumper_Front_前保险杠", []).append(tuple(0 * NP + j for j in range(NP)))
F.setdefault("Bumper_Rear_后保险杠", []).append(tuple((len(xs) - 1) * NP + j for j in reversed(range(NP))))

# 铰链原点 / 材质
HINGE = {
    "Door_FL_左前车门": (X_DOOR_F, 0.895, 0.65), "Door_FR_右前车门": (X_DOOR_F, -0.895, 0.65),
    "Door_RL_左后车门": (X_DOOR_M2, 0.895, 0.65), "Door_RR_右后车门": (X_DOOR_M2, -0.895, 0.65),
    "Hood_引擎盖": (X_COWL, 0.0, 0.965), "Tailgate_尾门": (X_ROOF_R, 0.0, 1.33),
}
MAT_OF = {}
for n in NAMES:
    if n.startswith("Glass") or n.startswith("QuarterGlass") or n.startswith("Windshield") or n.startswith("RearGlass"):
        MAT_OF[n] = "Glass"
    elif n.startswith("Roof"):
        MAT_OF[n] = "Glass"
    elif n.endswith("左半") or n in ("Door_FL_左前车门", "Door_RL_左后车门", "Fender_FL_左前翼子板",
                                     "Fender_RL_左后翼子板", "Mirror_L_左后视镜"):
        MAT_OF[n] = "BodyCut"
    else:
        MAT_OF[n] = "Body"

BODY_CENTER = Vector((0.0, 0.0, 0.7))
objs = {}
for nm, faces in F.items():
    used = sorted({i for f in faces for i in f})
    remap = {o: k for k, o in enumerate(used)}
    verts = [V[o] for o in used]
    faces2 = [tuple(remap[i] for i in f) for f in faces]
    mn = Vector((min(v[0] for v in verts), min(v[1] for v in verts), min(v[2] for v in verts)))
    mx = Vector((max(v[0] for v in verts), max(v[1] for v in verts), max(v[2] for v in verts)))
    origin = HINGE.get(nm, (mn + mx) / 2.0)
    ob = make_obj(nm, verts, faces2, mats=[MAT_OF[nm]], parent=body_sys, origin=origin,
                  coll=BODY, fix_normals=False)
    # 法线朝外检查
    me = ob.data
    s = 0.0
    for p in me.polygons:
        s += p.normal.dot(p.center + Vector(origin) - BODY_CENTER) * p.area
    if s < 0:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    mod = ob.modifiers.new("Solid", 'SOLIDIFY')
    mod.thickness = 0.02
    mod.offset = -1.0
    apply_mods(ob)
    objs[nm] = ob
print("panels:", len(objs), "| stations:", len(xs))

# 轮拱布尔开孔
def cut_arch(ob, x, side):
    v, f = cyl((x, side * 0.45, Z_AXLE), (x, side * 1.15, Z_AXLE), 0.40, segs=40)
    cutter = make_obj("__arch_cutter", v, f, coll=BODY)
    mod = ob.modifiers.new("Arch", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    try:
        mod.solver = 'EXACT'
    except Exception:
        pass
    apply_mods(ob)
    remove_objs(["__arch_cutter"])


for nm, x, side in [("Fender_FL_左前翼子板", XF, 1), ("Fender_FR_右前翼子板", XF, -1),
                    ("Fender_RL_左后翼子板", XR, 1), ("Fender_RR_右后翼子板", XR, -1),
                    ("Door_RL_左后车门", XR, 1), ("Door_RR_右后车门", XR, -1),
                    ("BodyShell_L_白车身左半", XF, 1), ("BodyShell_R_白车身右半", XF, -1),
                    ("BodyShell_L_白车身左半", XR, 1), ("BodyShell_R_白车身右半", XR, -1)]:
    cut_arch(objs[nm], x, side)

# 后视镜 (装在前门上)
for nm, side, door in [("Mirror_L_左后视镜", 1, "Door_FL_左前车门"), ("Mirror_R_右后视镜", -1, "Door_FR_右前车门")]:
    mb = MB()
    mb.add(box((0.86, side * 0.965, 1.03), (0.07, 0.13, 0.09)), 0)
    mb.add(box((0.86, side * 0.915, 1.015), (0.05, 0.05, 0.03)), 0)
    mb.build(nm, ["Body"], parent=objs[door], origin=(0.86, side * 0.965, 1.03), coll=BODY)

# 父子关系: 车窗 -> 车门 ; 后挡 -> 尾门 ; 三角窗 -> 后翼子板
for g, d in [("Glass_FL_左前车窗", "Door_FL_左前车门"), ("Glass_FR_右前车窗", "Door_FR_右前车门"),
             ("Glass_RL_左后车窗", "Door_RL_左后车门"), ("Glass_RR_右后车窗", "Door_RR_右后车门"),
             ("RearGlass_后挡风玻璃", "Tailgate_尾门"),
             ("QuarterGlass_L_左后侧窗", "Fender_RL_左后翼子板"),
             ("QuarterGlass_R_右后侧窗", "Fender_RR_右后翼子板")]:
    g_ob, d_ob = objs[g], objs[d]
    o = ORIGINS[g]
    g_ob.parent = d_ob
    g_ob.location = o - ORIGINS[d]

# ---------------- parts.json 登记 ----------------
S = "Body_车身系统"
reg("BodyShell_L_白车身左半", "白车身左半", "BodyShell_L", S, "白车身左侧框架: 门槛/A柱/B柱/C柱/车顶纵梁(半剖侧, 高透明)", (0, 0.35, 0.55))
reg("BodyShell_R_白车身右半", "白车身右半", "BodyShell_R", S, "白车身右侧框架: 门槛/A柱/B柱/C柱/车顶纵梁", (0, -0.35, 0.55))
reg("Hood_引擎盖", "引擎盖", "Hood", S, "前舱盖, 铰链在风挡下沿", (0.25, 0, 0.60), "rotate", "Y", "-50 deg", "hood_open")
reg("Windshield_前挡风玻璃", "前挡风玻璃", "Windshield", S, "前风挡玻璃", (0.30, 0, 0.78))
reg("Roof_车顶", "车顶", "Roof", S, "车顶(全景玻璃顶, 便于观察座舱)", (0, 0, 0.95))
reg("Tailgate_尾门", "尾门", "Tailgate", S, "掀背尾门, 铰链在车顶后缘", (-0.45, 0, 0.55), "rotate", "Y", "+70 deg", "tailgate_open")
reg("RearGlass_后挡风玻璃", "后挡风玻璃", "RearGlass", S, "尾门玻璃, 随尾门运动", (0, 0, 0.12))
reg("Door_FL_左前车门", "左前车门", "Door_FL", S, "左前车门, 铰链在前缘", (0, 0.55, 0.25), "rotate", "Z", "-75 deg", "door_open")
reg("Door_FR_右前车门", "右前车门", "Door_FR", S, "右前车门, 铰链在前缘", (0, -0.55, 0.25), "rotate", "Z", "+75 deg", "door_open")
reg("Door_RL_左后车门", "左后车门", "Door_RL", S, "左后车门, 铰链在前缘", (0, 0.55, 0.25), "rotate", "Z", "-75 deg", "door_open")
reg("Door_RR_右后车门", "右后车门", "Door_RR", S, "右后车门, 铰链在前缘", (0, -0.55, 0.25), "rotate", "Z", "+75 deg", "door_open")
reg("Glass_FL_左前车窗", "左前车窗", "Glass_FL", S, "左前门玻璃, 随左前门运动", (0, 0, 0.12))
reg("Glass_FR_右前车窗", "右前车窗", "Glass_FR", S, "右前门玻璃, 随右前门运动", (0, 0, 0.12))
reg("Glass_RL_左后车窗", "左后车窗", "Glass_RL", S, "左后门玻璃, 随左后门运动", (0, 0, 0.12))
reg("Glass_RR_右后车窗", "右后车窗", "Glass_RR", S, "右后门玻璃, 随右后门运动", (0, 0, 0.12))
reg("Mirror_L_左后视镜", "左后视镜", "Mirror_L", S, "左外后视镜, 装在左前门", (0, 0.10, 0.06))
reg("Mirror_R_右后视镜", "右后视镜", "Mirror_R", S, "右外后视镜, 装在右前门", (0, -0.10, 0.06))
reg("Fender_FL_左前翼子板", "左前翼子板", "Fender_FL", S, "左前翼子板(含轮拱)", (0.10, 0.50, 0.30))
reg("Fender_FR_右前翼子板", "右前翼子板", "Fender_FR", S, "右前翼子板(含轮拱)", (0.10, -0.50, 0.30))
reg("Fender_RL_左后翼子板", "左后翼子板", "Fender_RL", S, "左后翼子板/后侧围(含轮拱)", (-0.10, 0.50, 0.30))
reg("Fender_RR_右后翼子板", "右后翼子板", "Fender_RR", S, "右后翼子板/后侧围(含轮拱)", (-0.10, -0.50, 0.30))
reg("QuarterGlass_L_左后侧窗", "左后侧窗", "QuarterGlass_L", S, "左后三角窗(固定)", (0, 0, 0.10))
reg("QuarterGlass_R_右后侧窗", "右后侧窗", "QuarterGlass_R", S, "右后三角窗(固定)", (0, 0, 0.10))
reg("Bumper_Front_前保险杠", "前保险杠", "Bumper_Front", S, "前保险杠总成(含前脸)", (0.70, 0, 0))
reg("Bumper_Rear_后保险杠", "后保险杠", "Bumper_Rear", S, "后保险杠总成", (-0.70, 0, 0))

dump_registry()
save_blend("stage1_body")
print("stage1 body done")
