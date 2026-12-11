# -*- coding: utf-8 -*-
"""阶段16-18: 前脸精细化 (新前脸曲面 / 盾形格栅 / 进气口 / 前唇 / 大灯 / 竖向日行灯)

用法 (在 Blender 里):
    exec(open(r"D:\豆包输出\MEB_EV_Model\scripts\16_front_face.py", encoding="utf-8").read())
    run(1)   # 前保险杠整体曲面
    run(2)   # 盾形格栅 + 进气口 + 前唇
    run(3)   # 左右大灯 + 竖向日行灯

约束: 只改前脸外观覆盖件; 引擎盖/翼子板/车门/车轮/底盘/电池/悬架/动画 全部不动.
"""
import sys, math, os
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# ---------------- 复用 12A 的截面定义 (只取函数部分) ----------------
_src = open(os.path.join(SCRIPT_DIR, "12_body_realism.py"), encoding="utf-8").read()
exec(_src.split("# ---------------- 站位")[0])

D_DOME = 0.035                 # 面罩中心前凸量 (车头最前点仍 = X_NOSE)
XN = X_NOSE - D_DOME           # 鼻环所在 x
N_WRAP = 20                    # 包裹段 (x: 1.93 -> XN) 环数
N_SIDE, N_TOP = 32, 64         # 环向分段: 侧 32 / 顶 64 / 底 64
N_RING = 2 * N_SIDE + 2 * N_TOP
N_CAP = 26                     # 面罩段环数
S_MIN = 0.16                   # 最内环缩放
Z_C = 0.43                     # 面罩中心高度
BODY_CENTER = Vector((0.0, 0.0, 0.7))
COL_BODY = "Body_车身"
SYS_BODY = bpy.data.objects.get("Body_车身系统")
BUMPER = bpy.data.objects["Bumper_Front_前保险杠"]

# 鼻环截面参数: zb zs zr zt wb ws wr  (低趴宽体: 底部下探到 0.20, 面部更宽更平)
NOSE_V = (0.20, 0.60, 0.64, 0.66, 0.62, 0.64, 0.62)


def section_plain(x, zb, zs, zr, zt, wb, ws, wr):
    """与 section_new 相同的环带结构, 但不带轮拱/门下/筋线等特征"""
    pts = []
    hs = min(0.10, 0.35 * (zs - zb))
    ysill = wb + 0.35 * (ws - wb)
    for k in range(5):
        t = k / 4.0
        pts.append((wb + (ysill - wb) * t, zb + hs * t))
    for t in T_LOW:
        y = ysill + (ws - ysill) * t + 0.036 * math.sin(math.pi * (t ** 1.4))
        z = zb + hs + (zs - zb - hs) * t
        pts.append((y, z))
    h = zr - zs
    for t in T_UP:
        y = ws + (wr - ws) * t + 0.015 * math.sin(math.pi * t)
        z = zs + h * t
        pts.append((y, z))
    t_rail = min(0.25, 0.07 / max(wr, 0.2))
    t_tf = t_rail + min(0.20, 0.05 / max(wr, 0.2))
    yc = 0.30 - 0.08 * sstep(X_COWL, X_HOOD_F, x)
    tc = max(t_tf + 0.12, min(0.86, 1.0 - yc / max(wr, 0.2)))
    ts = [t_rail * 0.5, t_rail, t_rail + (t_tf - t_rail) * 0.5, t_tf]
    ts += [t_tf + (tc - 0.075 - t_tf) * k / 7.0 for k in range(1, 8)]
    ts += [tc - 0.035, tc, tc + 0.035, tc + 0.075]
    ts += [tc + 0.075 + (1.0 - tc - 0.075) * k / 7.0 for k in range(1, 8)]
    for t in ts:
        y = wr * (1 - t)
        z = zr + (zt - zr) * math.sin(t * math.pi / 2)
        pts.append((y, z))
    return pts


SEAM_HALF = section_new(X_HOOD_F)
NOSE_HALF = section_plain(XN, *NOSE_V)


def front_half(x):
    """前脸区域半截面: 缝线处 = 原车截面, 向鼻环按 1/4 椭圆过渡 (侧/顶/底都是圆角)"""
    u = max(0.0, min(1.0, (x - X_HOOD_F) / (XN - X_HOOD_F)))
    e = math.sqrt(max(0.0, 1.0 - u * u))
    return [(NOSE_HALF[i][0] + (SEAM_HALF[i][0] - NOSE_HALF[i][0]) * e,
             NOSE_HALF[i][1] + (SEAM_HALF[i][1] - NOSE_HALF[i][1]) * e) for i in range(57)]


def resample(pts, n):
    """按弧长把折线重采样成 n+1 个点"""
    d = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = d[-1]
    out = []
    for k in range(n + 1):
        s = tot * k / n
        i = 0
        while i < len(d) - 2 and d[i + 1] < s:
            i += 1
        seg = d[i + 1] - d[i]
        t = 0.0 if seg < 1e-12 else (s - d[i]) / seg
        out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t,
                    pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
    return out


def resample_closed(poly, n):
    return resample(list(poly) + [poly[0]], n)[:-1]


def ring_from_half(half):
    """57 点半截面 -> 闭合环 N_RING 点 (左底角 -> 左肩 -> 顶 -> 右肩 -> 右底角 -> 底边)"""
    left = resample(half[0:36], N_SIDE)
    top_half = half[35:57]
    top_full = top_half + [(-p[0], p[1]) for p in reversed(top_half[:-1])]
    top = resample(top_full, N_TOP)
    right = [(-p[0], p[1]) for p in reversed(left)]
    wb, zb = half[0]
    bottom = [(-wb + 2 * wb * k / N_TOP, zb) for k in range(N_TOP + 1)]
    ring = left + top[1:] + right[1:] + bottom[1:-1]
    assert len(ring) == N_RING, len(ring)
    return ring


def nose_ring(a=0.64, b=0.23, zc=0.43, p=4.5):
    """鼻环 = 超椭圆 (宽体低趴前脸的轮廓), 四段弧与 ring_from_half 一一对应"""
    def pt(deg):
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        return (a * math.copysign(abs(c) ** (2.0 / p), c),
                zc + b * math.copysign(abs(s) ** (2.0 / p), s))

    def arc(d0, d1, n):
        dense = [pt(d0 + (d1 - d0) * k / 400.0) for k in range(401)]
        return resample(dense, n)

    left = arc(-45, 45, N_SIDE)
    top = arc(45, 135, N_TOP)
    right = arc(135, 225, N_SIDE)
    bottom = arc(225, 315, N_TOP)
    return left + top[1:] + right[1:] + bottom[1:-1]


SEAM_RING = ring_from_half(section_new(X_HOOD_F))
NOSE_RING = nose_ring()


def front_ring(x):
    """前脸区域截面环: 缝线处 = 原车截面环, 向鼻环按 1/4 椭圆过渡 (侧/顶/底都是圆角)"""
    u = max(0.0, min(1.0, (x - X_HOOD_F) / (XN - X_HOOD_F)))
    e = math.sqrt(max(0.0, 1.0 - u * u))
    return [(NOSE_RING[j][0] + (SEAM_RING[j][0] - NOSE_RING[j][0]) * e,
             NOSE_RING[j][1] + (SEAM_RING[j][1] - NOSE_RING[j][1]) * e) for j in range(N_RING)]


def build_grid():
    """返回 V (三维点), CELLS (每格: v=4 顶点索引, cy/cz=中心, kind/meta)"""
    V = []
    for i in range(N_WRAP + 1):
        phi = (math.pi / 2) * i / N_WRAP
        x = X_HOOD_F + (XN - X_HOOD_F) * math.sin(phi)
        for (y, z) in front_ring(x):
            V.append((x, y, z))
    nose = NOSE_RING
    for k in range(1, N_CAP + 1):
        s = 1.0 - (1.0 - S_MIN) * k / N_CAP
        x = XN + D_DOME * (1.0 - s * s) ** 2
        for (y, z) in nose:
            V.append((x, s * y, Z_C + s * (z - Z_C)))
    nrow = N_WRAP + 1 + N_CAP
    CELLS = []
    for i in range(nrow - 1):
        for j in range(N_RING):
            j2 = (j + 1) % N_RING
            q = (i * N_RING + j, i * N_RING + j2, (i + 1) * N_RING + j2, (i + 1) * N_RING + j)
            cy = sum(V[o][1] for o in q) / 4.0
            cz = sum(V[o][2] for o in q) / 4.0
            CELLS.append(dict(v=q, cy=cy, cz=cz, kind='grid', i=i, j=j))
    # 中心 Coons 面片 (最内环 4 段弧 -> 矩形网格, 无极点)
    base = (N_WRAP + N_CAP) * N_RING
    pidx = {}
    for u in range(N_TOP + 1):
        for v in range(N_SIDE + 1):
            if v == 0:
                pidx[(u, v)] = base + ((128 + (N_TOP - u)) % N_RING)
            elif v == N_SIDE:
                pidx[(u, v)] = base + 32 + u
            elif u == 0:
                pidx[(u, v)] = base + v
            elif u == N_TOP:
                pidx[(u, v)] = base + 96 + (N_SIDE - v)
            else:
                pidx[(u, v)] = len(V)
                V.append(None)
    for u in range(N_TOP + 1):
        for v in range(N_SIDE + 1):
            if V[pidx[(u, v)]] is not None:
                continue
            uu, vv = u / N_TOP, v / N_SIDE
            B = Vector(V[pidx[(u, 0)]]); T = Vector(V[pidx[(u, N_SIDE)]])
            L = Vector(V[pidx[(0, v)]]); R = Vector(V[pidx[(N_TOP, v)]])
            P00 = Vector(V[pidx[(0, 0)]]); P10 = Vector(V[pidx[(N_TOP, 0)]])
            P01 = Vector(V[pidx[(0, N_SIDE)]]); P11 = Vector(V[pidx[(N_TOP, N_SIDE)]])
            p = ((1 - vv) * B + vv * T + (1 - uu) * L + uu * R -
                 ((1 - uu) * (1 - vv) * P00 + uu * (1 - vv) * P10 + (1 - uu) * vv * P01 + uu * vv * P11))
            V[pidx[(u, v)]] = (p.x, p.y, p.z)
    for u in range(N_TOP):
        for v in range(N_SIDE):
            q = (pidx[(u, v)], pidx[(u + 1, v)], pidx[(u + 1, v + 1)], pidx[(u, v + 1)])
            cy = sum(V[o][1] for o in q) / 4.0
            cz = sum(V[o][2] for o in q) / 4.0
            CELLS.append(dict(v=q, cy=cy, cz=cz, kind='patch', u=u, w=v))
    return V, CELLS


def grid_meta(V, CELLS):
    """顶点 -> (i, j) 环向索引; 以及顶点法线 (由整张网格算)"""
    meta = {}
    for c in CELLS:
        if c['kind'] == 'grid':
            i, j = c['i'], c['j']
            j2 = (j + 1) % N_RING
            meta[c['v'][0]] = (i, j)
            meta[c['v'][1]] = (i, j2)
            meta[c['v'][2]] = (i + 1, j2)
            meta[c['v'][3]] = (i + 1, j)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in V]
    for c in CELLS:
        try:
            bm.faces.new([vs[o] for o in c['v']])
        except Exception:
            pass
    bm.normal_update()
    bm.verts.index_update()
    nrm = {}
    for v in bm.verts:
        n = Vector((0, 0, 0))
        for f in v.link_faces:
            n += f.normal * f.calc_area()
        if n.length < 1e-12:
            n = Vector((1, 0, 0))
        n.normalize()
        if n.x < 0:
            n = -n
        nrm[v.index] = n
    bm.free()
    return meta, nrm


def make_bvh(V, CELLS):
    return BVHTree.FromPolygons([Vector(p) for p in V], [c['v'] for c in CELLS])


def project(bvh, y, z, off=0.0):
    """从正前方把 (y,z) 投射到前脸曲面, 返回 (点, 法线)"""
    loc, nrm, idx, dist = bvh.ray_cast(Vector((XN + 1.0, y, z)), Vector((-1, 0, 0)))
    if loc is None:
        loc, nrm, idx, dist = bvh.find_nearest(Vector((XN, y, z)))
    if nrm.x < 0:
        nrm = -nrm
    return loc + nrm * off, nrm


# ---------------- 轮廓工具 ----------------
def inside(poly, y, z):
    c = False
    n = len(poly)
    for i in range(n):
        y1, z1 = poly[i]
        y2, z2 = poly[(i + 1) % n]
        if (z1 > z) != (z2 > z):
            if y < (y2 - y1) * (z - z1) / (z2 - z1) + y1:
                c = not c
    return c


def nearest_on_poly(poly, y, z):
    best, bd = None, 1e9
    n = len(poly)
    for i in range(n):
        y1, z1 = poly[i]
        y2, z2 = poly[(i + 1) % n]
        dy, dz = y2 - y1, z2 - z1
        L = dy * dy + dz * dz
        t = 0.0 if L < 1e-12 else max(0.0, min(1.0, ((y - y1) * dy + (z - z1) * dz) / L))
        py, pz = y1 + dy * t, z1 + dz * t
        d = math.hypot(py - y, pz - z)
        if d < bd:
            bd, best = d, (py, pz)
    return best, bd


def offset_poly(poly, d):
    n = len(poly)
    a = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2.0
    sgn = 1.0 if a > 0 else -1.0
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1 = math.hypot(*e1) or 1e-9
        l2 = math.hypot(*e2) or 1e-9
        nx, ny = e1[1] / l1 + e2[1] / l2, -e1[0] / l1 - e2[0] / l2
        ln = math.hypot(nx, ny) or 1e-9
        out.append((p1[0] + sgn * d * nx / ln, p1[1] + sgn * d * ny / ln))
    return out


def sym_poly(left):
    """left: 从上中点到下中点 (y>=0) -> 左右对称闭合轮廓"""
    right = [(-y, z) for (y, z) in reversed(left) if abs(y) > 1e-9]
    return list(left) + right


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


# ---------------- 零件几何 ----------------
def plug(bvh, poly, depth, rim_out=0.006, rim_h=0.004, n=72, mi_rim=0, mi_wall=0, mi_bot=1,
         steps=(1.0, 0.78, 0.52, 0.26)):
    """凹陷件: 外沿贴面 -> 抬高沿 -> 内沿 -> 壁 -> 底面(极坐标网格)"""
    c = centroid(poly)
    pts = resample_closed(poly, n)
    V, F, MI = [], [], []

    def add(p, off):
        V.append(tuple(project(bvh, p[0], p[1], off)[0]))
        return len(V) - 1

    r0 = [add(p, 0.0015) for p in offset_poly(pts, rim_out)]
    r1 = [add(p, rim_h) for p in offset_poly(pts, rim_out * 0.55)]
    r2 = [add(p, rim_h) for p in pts]
    r3 = [add(p, -depth) for p in pts]
    for a, b, mi in ((r0, r1, mi_rim), (r1, r2, mi_rim), (r2, r3, mi_wall)):
        for j in range(n):
            j2 = (j + 1) % n
            F.append((a[j], a[j2], b[j2], b[j]))
            MI.append(mi)
    prev = r3
    for s in steps[1:]:
        cur = [add((c[0] + s * (p[0] - c[0]), c[1] + s * (p[1] - c[1])), -depth) for p in pts]
        for j in range(n):
            j2 = (j + 1) % n
            F.append((prev[j], prev[j2], cur[j2], cur[j]))
            MI.append(mi_bot)
        prev = cur
    ci = add(c, -depth)
    for j in range(n):
        F.append((prev[j], prev[(j + 1) % n], ci))
        MI.append(mi_bot)
    return V, F, MI


def honeycomb(bvh, poly, R=0.017, wall=0.0035, top=-0.004, bottom=-0.016):
    """轮廓内的真实几何蜂窝 (六边形壁): 顶面环 + 内壁"""
    V, F = [], []
    ys = [p[0] for p in poly]
    zs = [p[1] for p in poly]
    dx = 1.5 * R
    dz = math.sqrt(3) * R
    nx = int((max(ys) - min(ys)) / dx) + 3
    nz = int((max(zs) - min(zs)) / dz) + 3
    Ri = R - wall * 1.1547
    for i in range(-1, nx + 1):
        for j in range(-1, nz + 1):
            cy = min(ys) + i * dx
            cz = min(zs) + j * dz + (dz / 2 if i % 2 else 0.0)
            outer = [(cy + R * math.cos(math.radians(60 * k)), cz + R * math.sin(math.radians(60 * k)))
                     for k in range(6)]
            if not all(inside(poly, p[0], p[1]) for p in outer):
                continue
            inner = [(cy + Ri * math.cos(math.radians(60 * k)), cz + Ri * math.sin(math.radians(60 * k)))
                     for k in range(6)]
            b = len(V)
            for p in outer:
                V.append(tuple(project(bvh, p[0], p[1], top)[0]))
            for p in inner:
                V.append(tuple(project(bvh, p[0], p[1], top)[0]))
            for p in inner:
                V.append(tuple(project(bvh, p[0], p[1], bottom)[0]))
            for k in range(6):
                k2 = (k + 1) % 6
                F.append((b + k, b + k2, b + 6 + k2, b + 6 + k))
                F.append((b + 6 + k, b + 6 + k2, b + 12 + k2, b + 12 + k))
    return V, F


def ring_strip(bvh, poly, w_out=0.010, w_in=0.004, h=0.005, n=72, mi=0, chamfer=0.003):
    """沿轮廓的凸出饰条"""
    pts = resample_closed(poly, n)
    V, F, MI = [], [], []

    def add(p, off):
        V.append(tuple(project(bvh, p[0], p[1], off)[0]))
        return len(V) - 1

    a = [add(p, 0.001) for p in offset_poly(pts, w_out)]
    b = [add(p, h) for p in offset_poly(pts, w_out - chamfer)]
    c = [add(p, h) for p in offset_poly(pts, -w_in)]
    d = [add(p, 0.0005) for p in offset_poly(pts, -w_in - 0.001)]
    for r1, r2 in ((a, b), (b, c), (c, d)):
        for j in range(n):
            j2 = (j + 1) % n
            F.append((r1[j], r1[j2], r2[j2], r2[j]))
            MI.append(mi)
    return V, F, MI


def proud_patch(bvh, poly, h=0.004, n=64, mi=0, edge=0.004, steps=(1.0, 0.8, 0.55, 0.28)):
    """凸出件 (灯罩/饰板): 外沿贴面 -> 抬高 -> 内部极坐标网格"""
    c = centroid(poly)
    pts = resample_closed(poly, n)
    V, F, MI = [], [], []

    def add(p, off):
        V.append(tuple(project(bvh, p[0], p[1], off)[0]))
        return len(V) - 1

    r0 = [add(p, 0.001) for p in offset_poly(pts, edge)]
    r1 = [add(p, h) for p in pts]
    for a, b in ((r0, r1),):
        for j in range(n):
            j2 = (j + 1) % n
            F.append((a[j], a[j2], b[j2], b[j]))
            MI.append(mi)
    prev = r1
    for s in steps[1:]:
        cur = [add((c[0] + s * (p[0] - c[0]), c[1] + s * (p[1] - c[1])), h) for p in pts]
        for j in range(n):
            j2 = (j + 1) % n
            F.append((prev[j], prev[j2], cur[j2], cur[j]))
            MI.append(mi)
        prev = cur
    ci = add(c, h)
    for j in range(n):
        F.append((prev[j], prev[(j + 1) % n], ci))
        MI.append(mi)
    return V, F, MI


def cell_patch(V, nrm, meta, cells, hfun, mi=0):
    """把一组格子做成凸出件: 顶点沿法线偏移 hfun(i, j, 使用次数)"""
    used = sorted({o for c in cells for o in c['v']})
    remap = {o: k for k, o in enumerate(used)}
    cnt = {}
    for c in cells:
        for o in c['v']:
            cnt[o] = cnt.get(o, 0) + 1
    V2 = []
    for o in used:
        p = Vector(V[o])
        i, j = meta.get(o, (0, 0))
        V2.append(tuple(p + nrm[o] * hfun(i, j, cnt[o])))
    F2 = [tuple(remap[o] for o in c['v']) for c in cells]
    return V2, F2, [mi] * len(F2)


# ---------------- 网格/材质/对象 ----------------
def orient_faces(v, f, ref=None):
    """统一法线并按 ref 定向; 返回新的面索引"""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    fs = []
    for ff in f:
        try:
            fs.append(bm.faces.new([vs[i] for i in ff]))
        except Exception:
            pass
    bm.verts.index_update()
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    out = [tuple(x.index for x in fc.verts) for fc in fs]
    if ref is not None:
        s = sum(fc.normal.dot(fc.calc_center_median() - ref) * fc.calc_area() for fc in bm.faces)
        if s < 0:
            out = [tuple(reversed(o)) for o in out]
    bm.free()
    return out


class Comp:
    """多基元合并 (每个基元可单独定向)"""

    def __init__(self):
        self.V, self.F, self.MI = [], [], []

    def add(self, vf, mi=None, fix=True, ref=None, mi_list=None):
        v, f = vf[0], vf[1]
        if fix:
            f = orient_faces(v, f, ref)
        o = len(self.V)
        self.V.extend(v)
        self.F.extend([tuple(i + o for i in ff) for ff in f])
        if mi_list is not None:
            self.MI.extend(mi_list)
        elif mi is None:
            self.MI.extend(list(vf[2]) if len(vf) > 2 else [0] * len(f))
        else:
            self.MI.extend([mi] * len(f))
        return self


def make_mesh(name, V, F, mats, MI=None, smooth=True, sharp=40):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F])
    me.update()
    for m in mats:
        me.materials.append(m)
    if MI:
        for p, i in zip(me.polygons, MI):
            p.material_index = i
    if smooth:
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        except Exception:
            pass
    return me


def replace_data(ob, me):
    ow = ob.matrix_world.translation.copy()
    me.transform(Matrix.Translation(-ow))
    old = ob.data
    old.name = "OLD_" + ob.name
    old.use_fake_user = True
    me.name = ob.name
    ob.data = me


def new_part(name, comp, mats, origin, parent=None, smooth=True, sharp=40):
    if bpy.data.objects.get(name) is not None:
        remove_objs([name])
    me = make_mesh(name, comp.V, comp.F, mats, comp.MI, smooth=smooth, sharp=sharp)
    me.transform(Matrix.Translation(-Vector(origin)))
    ob = bpy.data.objects.new(name, me)
    get_col(COL_BODY).objects.link(ob)
    ob.parent = parent if parent is not None else SYS_BODY
    ob.location = Vector(origin) - (parent.matrix_world.translation if parent is not None
                                    else SYS_BODY.matrix_world.translation)
    return ob


def mat_new(name, col, metal=0.0, rough=0.5, emit=0.0, alpha=1.0, coat=0.0, coat_rough=0.03, trans=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if p is None:
        p = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')

    def S(k, v):
        if k in p.inputs:
            p.inputs[k].default_value = v

    S("Base Color", (col[0], col[1], col[2], 1.0))
    S("Metallic", metal)
    S("Roughness", rough)
    S("Alpha", alpha)
    S("Emission Color", (col[0], col[1], col[2], 1.0))
    S("Emission Strength", emit)
    S("Coat Weight", coat)
    S("Coat Roughness", coat_rough)
    S("Transmission Weight", trans)
    m.diffuse_color = (col[0], col[1], col[2], alpha)
    if alpha < 1.0:
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    return m


def copy_tracks(ob, src, clips=("rest_pose", "explode", "assemble")):
    """把 src 的 NLA 轨道复制给 ob (location 按两者原点差平移), 让新件跟着保险杠一起爆炸/装配"""
    sad = src.animation_data
    if sad is None:
        return 0
    if ob.animation_data is None:
        ob.animation_data_create()
    off = Vector(ob.location) - Vector(src.location)
    n = 0
    for t in sad.nla_tracks:
        if t.name not in clips or not t.strips:
            continue
        s0 = t.strips[0]
        a0 = s0.action
        a = bpy.data.actions.new("%s__%s" % (t.name, ob.name))
        slot = a.slots.new(id_type='OBJECT', name=ob.name)
        layer = a.layers.new("Layer")
        strip = layer.strips.new(type='KEYFRAME')
        cb = strip.channelbag(slot, ensure=True)
        for L in a0.layers:
            for st in L.strips:
                for cb0 in st.channelbags:
                    for fc0 in cb0.fcurves:
                        fc = cb.fcurves.new(fc0.data_path, index=fc0.array_index)
                        d = off[fc0.array_index] if fc0.data_path == "location" else 0.0
                        fc.keyframe_points.add(len(fc0.keyframe_points))
                        for k0, k in zip(fc0.keyframe_points, fc.keyframe_points):
                            k.co = (k0.co[0], k0.co[1] + d)
                            k.interpolation = k0.interpolation
                            k.handle_left_type = k0.handle_left_type
                            k.handle_right_type = k0.handle_right_type
                            k.handle_left = (k0.handle_left[0], k0.handle_left[1] + d)
                            k.handle_right = (k0.handle_right[0], k0.handle_right[1] + d)
                        fc.update()
        tr = ob.animation_data.nla_tracks.new()
        tr.name = t.name
        st2 = tr.strips.new(s0.name, int(s0.frame_start), a)
        try:
            st2.action_slot = slot
        except Exception:
            pass
        for attr in ("action_frame_start", "action_frame_end", "frame_start", "frame_end", "scale",
                     "repeat", "extrapolation", "blend_type"):
            try:
                setattr(st2, attr, getattr(s0, attr))
            except Exception:
                pass
        tr.mute = t.mute
        n += 1
    return n


def drop_loose(me):
    """删除破口内部残留的孤立顶点"""
    bm = bmesh.new()
    bm.from_mesh(me)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me)
    bm.free()


def seam_and_flange(me, x_seam=1.945, depth=0.012):
    """只给车头分缝 (x=1.93) 的边界做向内翻边; 破口边界不翻边"""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    bedges = [e for e in bm.edges if e.is_boundary and all(v.co.x < x_seam for v in e.verts)]
    nrm = {}
    for e in bedges:
        for v in e.verts:
            nrm[v] = v.normal.copy()
    if bedges:
        ret = bmesh.ops.extrude_edge_only(bm, edges=bedges)
        for g in ret['geom']:
            if isinstance(g, bmesh.types.BMVert):
                for e in g.link_edges:
                    o = e.other_vert(g)
                    if o in nrm:
                        g.co -= nrm[o] * depth
                        break
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    s = sum(p.normal.dot(p.center - BODY_CENTER) * p.area for p in me.polygons)
    if s < 0:
        me.flip_normals()


def split_holes(V, CELLS, feats):
    """格子归属: 中心落在轮廓内 -> 破口; 其余保留 (边界随后吸附到轮廓并松弛)"""
    keep, holes = [], {}
    for c in CELLS:
        hit = None
        for nm, poly in feats.items():
            if inside(poly, c['cy'], c['cz']):
                hit = nm
                break
        if hit:
            holes.setdefault(hit, []).append(c)
        else:
            keep.append(c)
    return keep, holes


def snap_holes(V, keep, holes, feats, bvh, meta, limit=0.08, rings=3, iters=12):
    """破口边界顶点吸附到最近轮廓 (再投回曲面), 随后对周围几圈做拉普拉斯松弛, 避免拉伸变形"""
    kept = set()
    for c in keep:
        for o in c['v']:
            kept.add(o)
    V2 = list(V)
    moved = 0
    fixed = set()
    for nm, cells in holes.items():
        bv = set()
        for c in cells:
            for o in c['v']:
                if o in kept:
                    bv.add(o)
        for o in bv:
            best, bd = None, 1e9
            for nm2, poly in feats.items():
                p, d = nearest_on_poly(poly, V[o][1], V[o][2])
                if d < bd:
                    bd, best = d, p
            if bd > limit:
                continue
            loc, nrm = project(bvh, best[0], best[1], 0.0)
            V2[o] = (loc.x, loc.y, loc.z)
            fixed.add(o)
            moved += 1
    nb = {}
    for c in keep:
        vs = c['v']
        for k in range(len(vs)):
            a, b = vs[k], vs[(k + 1) % len(vs)]
            nb.setdefault(a, set()).add(b)
            nb.setdefault(b, set()).add(a)
    sel = set(fixed)
    frontier = set(fixed)
    for _ in range(rings):
        nxt = set()
        for o in frontier:
            for p in nb.get(o, ()):
                if p not in sel:
                    nxt.add(p)
        sel |= nxt
        frontier = nxt
    seam = {o for o in sel if meta.get(o, (1, 0))[0] == 0}
    mov = sel - set(fixed) - seam
    for _ in range(iters):
        new = {}
        for o in mov:
            ps = [Vector(V2[p]) for p in nb.get(o, ()) if p in kept]
            if not ps:
                continue
            q = sum(ps, Vector((0.0, 0.0, 0.0))) / len(ps)
            loc, n, i, d = bvh.find_nearest(q)
            if loc is not None:
                new[o] = (loc.x, loc.y, loc.z)
        for o, p in new.items():
            V2[o] = p
    return V2, moved


def check_outline(bvh, poly, nm):
    miss = 0
    for (y, z) in poly:
        loc, nrm, idx, dist = bvh.ray_cast(Vector((XN + 1.0, y, z)), Vector((-1, 0, 0)))
        if loc is None:
            miss += 1
    print("  outline %-26s %3d pts, 投射失败 %d" % (nm, len(poly), miss))
    return miss


# ---------------- 轮廓定义 (前脸 (y,z) 平面, 左半 y>=0) ----------------
GRILLE = sym_poly([(0.0, 0.605), (0.25, 0.605), (0.355, 0.600), (0.400, 0.575), (0.388, 0.500),
                   (0.345, 0.418), (0.285, 0.376), (0.16, 0.352), (0.0, 0.335)])
LOWER = sym_poly([(0.0, 0.278), (0.34, 0.278), (0.30, 0.228), (0.0, 0.228)])
INTAKE_L = [(0.612, 0.395), (0.668, 0.332), (0.728, 0.326), (0.742, 0.535), (0.640, 0.545)]
INTAKE_R = [(-y, z) for (y, z) in reversed(INTAKE_L)]
HEAD_L = [(0.470, 0.598), (0.62, 0.604), (0.80, 0.616), (0.80, 0.642), (0.62, 0.640), (0.470, 0.630)]
HEAD_R = [(-y, z) for (y, z) in reversed(HEAD_L)]


def report():
    for n in ("Bumper_Front_前保险杠", "Grille_Front_前格栅", "Intake_Center_前下进气口",
              "Intake_L_左前进气口", "Intake_R_右前进气口", "Lip_Front_前唇",
              "Headlight_L_左前大灯", "Headlight_R_右前大灯", "DRL_L_左前日行灯", "DRL_R_右前日行灯"):
        o = bpy.data.objects.get(n)
        print("  %-26s %s" % (n, ("faces=%d" % len(o.data.polygons)) if o else "-"))


# ============================ 阶段 1: 前保险杠整体曲面 ============================
def stage1():
    V, CELLS = build_grid()
    remove_objs(["Lamp_Front_前灯组", "Grille_Front_前格栅"])
    faces = [c['v'] for c in CELLS]
    me = make_mesh("REAL_Bumper_Front", V, faces, [bpy.data.materials["MAT_Body"]], smooth=True, sharp=42)
    s = sum(p.normal.dot(p.center - BODY_CENTER) * p.area for p in me.polygons)
    if s < 0:
        me.flip_normals()
    seam_and_flange(me)
    replace_data(BUMPER, me)
    print("stage1: 前保险杠新曲面 faces=%d (旧 %d)" % (len(BUMPER.data.polygons), 3874))
    report()


# ============================ 阶段 2: 格栅 + 进气口 + 前唇 ============================
def stage2():
    V, CELLS = build_grid()
    bvh = make_bvh(V, CELLS)
    meta, nrm = grid_meta(V, CELLS)
    feats = {"Grille_Front_前格栅": GRILLE, "Intake_Center_前下进气口": LOWER,
             "Intake_L_左前进气口": INTAKE_L, "Intake_R_右前进气口": INTAKE_R}
    keep, holes = split_holes(V, CELLS, feats)
    V2, moved = snap_holes(V, keep, holes, feats, bvh, meta)
    for nm, poly in feats.items():
        check_outline(bvh, poly, nm)
    faces = [c['v'] for c in keep]
    me = make_mesh("REAL_Bumper_Front", V2, faces, [bpy.data.materials["MAT_Body"]], smooth=True, sharp=42)
    drop_loose(me)
    s = sum(p.normal.dot(p.center - BODY_CENTER) * p.area for p in me.polygons)
    if s < 0:
        me.flip_normals()
    seam_and_flange(me)
    replace_data(BUMPER, me)
    print("stage2: 保险杠 faces=%d  破口吸附顶点 %d" % (len(BUMPER.data.polygons), moved))

    M_GR = bpy.data.materials.get("MAT_Grille_格栅") or mat_new("MAT_Grille_格栅", (0.010, 0.011, 0.013), 0.2, 0.55)
    M_HONEY = mat_new("MAT_Honeycomb_蜂窝", (0.030, 0.032, 0.036), 0.70, 0.38)
    M_TRIM = mat_new("MAT_Trim_枪灰饰条", (0.30, 0.31, 0.33), 1.00, 0.22)
    M_INT = mat_new("MAT_Intake_进气口", (0.012, 0.013, 0.015), 0.0, 0.60)
    M_IMESH = mat_new("MAT_IntakeMesh_进气格栅", (0.022, 0.023, 0.026), 0.55, 0.45)
    M_LIP = mat_new("MAT_Lip_前唇", (0.015, 0.016, 0.018), 0.0, 0.22, coat=1.0)
    ref = Vector((1.9, 0.0, 0.45))

    # 盾形格栅: 凹底 + 真实几何蜂窝 + 枪灰饰条 + 雷达模块
    c = Comp()
    c.add(plug(bvh, GRILLE, 0.020, rim_out=0.004, rim_h=0.003, n=96, mi_rim=0, mi_wall=0, mi_bot=0), ref=ref)
    c.add(honeycomb(bvh, GRILLE, R=0.017, wall=0.0035, top=-0.004, bottom=-0.016), mi=1, fix=False)
    c.add(ring_strip(bvh, GRILLE, w_out=0.011, w_in=0.004, h=0.005, n=96, mi=2), ref=ref)
    c.add(plug(bvh, sym_poly([(0.0, 0.588), (0.045, 0.588), (0.045, 0.562), (0.0, 0.562)]), 0.006,
               rim_out=0.003, rim_h=0.002, n=24, mi_rim=0, mi_wall=0, mi_bot=0), ref=ref)
    g = new_part("Grille_Front_前格栅", c, [M_GR, M_HONEY, M_TRIM], (2.0, 0.0, 0.45))
    print("  Grille_Front_前格栅 faces=%d" % len(g.data.polygons))

    # 下进气口 + 左右进气口
    for nm, poly, org in (("Intake_Center_前下进气口", LOWER, (2.0, 0.0, 0.27)),
                          ("Intake_L_左前进气口", INTAKE_L, (2.0, 0.68, 0.43)),
                          ("Intake_R_右前进气口", INTAKE_R, (2.0, -0.68, 0.43))):
        c = Comp()
        c.add(plug(bvh, poly, 0.022, rim_out=0.004, rim_h=0.003, n=64, mi_rim=0, mi_wall=0, mi_bot=0), ref=ref)
        c.add(honeycomb(bvh, poly, R=0.014, wall=0.003, top=-0.006, bottom=-0.018), mi=1, fix=False)
        c.add(ring_strip(bvh, poly, w_out=0.007, w_in=0.003, h=0.004, n=64, mi=0), ref=ref)
        o = new_part(nm, c, [M_INT, M_IMESH], org)
        print("  %s faces=%d" % (nm, len(o.data.polygons)))

    # 前唇: 面罩底部三排格子, 沿法线外凸, 前缘带裙边厚度
    lip_cells = [c for c in CELLS if c['kind'] == 'grid' and 20 <= c['i'] <= 22
                 and ((c['j'] - 128) % N_RING) < 64]

    def hfun(i, j, n):
        jj = (j - 128) % N_RING
        if i >= 23:
            return 0.001
        return 0.001 + 0.013 * min(1.0, min(jj, 64 - jj) / 10.0)

    v, f, mi = cell_patch(V, nrm, meta, lip_cells, hfun)
    used = sorted({o for c in lip_cells for o in c['v']})
    remap = {o: k for k, o in enumerate(used)}
    outer = [o for o in used if meta.get(o, (0, 0))[0] == 20]
    outer.sort(key=lambda o: (meta[o][1] - 128) % N_RING)
    base = len(v)
    for o in outer:
        v.append(tuple(V[o]))
    for k in range(len(outer) - 1):
        f.append((base + k, base + k + 1, remap[outer[k + 1]], remap[outer[k]]))
    mi = [0] * len(f)
    c = Comp()
    c.add((v, f), mi=0, ref=ref)
    o = new_part("Lip_Front_前唇", c, [M_LIP], (2.0, 0.0, 0.22))
    print("  Lip_Front_前唇 faces=%d" % len(o.data.polygons))

    for nm in ("Grille_Front_前格栅", "Intake_Center_前下进气口", "Intake_L_左前进气口",
               "Intake_R_右前进气口", "Lip_Front_前唇"):
        n = copy_tracks(bpy.data.objects[nm], BUMPER)
        print("  tracks %s -> %d" % (nm, n))
    report()


# ============================ 阶段 3: 大灯 + 竖向日行灯 ============================
def stage3():
    V, CELLS = build_grid()
    bvh = make_bvh(V, CELLS)
    meta, nrm = grid_meta(V, CELLS)
    feats = {"Grille_Front_前格栅": GRILLE, "Intake_Center_前下进气口": LOWER,
             "Intake_L_左前进气口": INTAKE_L, "Intake_R_右前进气口": INTAKE_R,
             "Headlight_L_左前大灯": HEAD_L, "Headlight_R_右前大灯": HEAD_R}
    keep, holes = split_holes(V, CELLS, feats)
    V2, moved = snap_holes(V, keep, holes, feats, bvh, meta)
    faces = [c['v'] for c in keep]
    me = make_mesh("REAL_Bumper_Front", V2, faces, [bpy.data.materials["MAT_Body"]], smooth=True, sharp=42)
    drop_loose(me)
    s = sum(p.normal.dot(p.center - BODY_CENTER) * p.area for p in me.polygons)
    if s < 0:
        me.flip_normals()
    seam_and_flange(me)
    replace_data(BUMPER, me)
    print("stage3: 保险杠 faces=%d  破口吸附顶点 %d" % (len(BUMPER.data.polygons), moved))

    M_HOUS = mat_new("MAT_HeadlightHousing_灯壳", (0.020, 0.021, 0.024), 0.85, 0.25)
    M_REF = mat_new("MAT_Reflector_反光碗", (0.55, 0.57, 0.60), 1.00, 0.12)
    M_LED = mat_new("MAT_HeadlightLED_大灯灯带", (0.95, 0.97, 1.0), 0.0, 0.25, emit=6.0)
    M_LENS = mat_new("MAT_Lens_灯罩玻璃", (0.85, 0.88, 0.92), 0.0, 0.10, alpha=0.15, coat=0.3)
    _p = next((n for n in M_LENS.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if _p is not None and "Specular IOR Level" in _p.inputs:
        _p.inputs["Specular IOR Level"].default_value = 0.25
    M_DRL = mat_new("MAT_DRL_日行灯", (0.90, 0.95, 1.00), 0.0, 0.20, emit=1.2)
    ref = Vector((1.9, 0.0, 0.45))

    for nm, poly, org in (("Headlight_L_左前大灯", HEAD_L, (2.0, 0.66, 0.62)),
                          ("Headlight_R_右前大灯", HEAD_R, (2.0, -0.66, 0.62))):
        c = Comp()
        c.add(plug(bvh, poly, 0.028, rim_out=0.003, rim_h=0.002, n=56, mi_rim=0, mi_wall=0, mi_bot=0), ref=ref)
        # 灯带: 沿两条长边各一条 LED 灯条 (向形心一侧内缩)
        cy, cz = centroid(poly)
        npoly = len(poly)
        long_edges = sorted(range(npoly), key=lambda k: -math.hypot(
            poly[k][0] - poly[(k + 1) % npoly][0], poly[k][1] - poly[(k + 1) % npoly][1]))[:2]
        for k in long_edges:
            p0, p1 = poly[k], poly[(k + 1) % npoly]
            dy, dz = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dy, dz) or 1e-9
            ny, nz = -dz / L, dy / L
            if ny * (cy - p0[0]) + nz * (cz - p0[1]) < 0:
                ny, nz = -ny, -nz
            ns = 28
            V2, F2 = [], []
            for t in range(ns + 1):
                u = t / ns
                y, z = p0[0] + dy * u, p0[1] + dz * u
                V2.append(tuple(project(bvh, y + ny * 0.005, z + nz * 0.005, -0.010)[0]))
                V2.append(tuple(project(bvh, y + ny * 0.010, z + nz * 0.010, -0.010)[0]))
            for t in range(ns):
                F2.append((2 * t, 2 * t + 2, 2 * t + 3, 2 * t + 1))
            c.add((V2, F2), mi=2, ref=ref)
        # 三个透镜模组
        for t in (-0.55, 0.0, 0.55):
            py = cy + t * 0.16
            pz = cz
            vv, ff = [], []
            ring = [(py + 0.011 * math.cos(a), pz + 0.011 * math.sin(a))
                    for a in [2 * math.pi * k / 16 for k in range(16)]]
            for p in ring:
                vv.append(tuple(project(bvh, p[0], p[1], -0.012)[0]))
            for p in ring:
                vv.append(tuple(project(bvh, p[0], p[1], -0.024)[0]))
            for k in range(16):
                k2 = (k + 1) % 16
                ff.append((k, k2, 16 + k2, 16 + k))
            ff.append(tuple(range(16)))
            c.add((vv, ff), mi=1, ref=ref)
        # 灯罩
        c.add(proud_patch(bvh, poly, h=0.004, n=56, mi=3, edge=0.003), ref=ref)
        o = new_part(nm, c, [M_HOUS, M_REF, M_LED, M_LENS], org)
        print("  %s faces=%d" % (nm, len(o.data.polygons)))

    # 竖向日行灯: 包裹段 (车头转角) 的一条格子带 = 深色灯座 + 中间凸出的发光灯带
    for nm, j0, sgn in (("DRL_L_左前日行灯", 6, 1), ("DRL_R_右前日行灯", 98, -1)):
        cells = [c for c in CELLS if c['kind'] == 'grid' and 7 <= c['i'] <= 10 and j0 <= c['j'] < j0 + 20]
        blade = [c for c in cells if c['i'] in (8, 9) and j0 + 1 <= c['j'] < j0 + 19]

        def hfun(i, j, n):
            return 0.001 if n < 4 else 0.003

        v, f, mi = cell_patch(V, nrm, meta, cells, hfun)
        c = Comp()
        c.add((v, f), mi=0, ref=ref)

        def hfun2(i, j, n):
            return 0.001 if n < 4 else 0.007

        v, f, mi = cell_patch(V, nrm, meta, blade, hfun2)
        c.add((v, f), mi=1, ref=ref)
        o = new_part(nm, c, [M_HOUS, M_DRL], (2.02, 0.79 * sgn, 0.44))
        print("  %s faces=%d" % (nm, len(o.data.polygons)))

    for nm in ("Headlight_L_左前大灯", "Headlight_R_右前大灯", "DRL_L_左前日行灯", "DRL_R_右前日行灯"):
        n = copy_tracks(bpy.data.objects[nm], BUMPER)
        print("  tracks %s -> %d" % (nm, n))
    report()


def run(stage):
    if stage == 1:
        stage1()
    elif stage == 2:
        stage2()
    elif stage == 3:
        stage3()
    print("stage %d done" % stage)
