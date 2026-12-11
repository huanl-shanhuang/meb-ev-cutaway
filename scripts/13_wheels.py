# -*- coding: utf-8 -*-
"""阶段13: 轮胎 / 轮毂 / 制动盘 / 卡钳 精细化
原地替换网格 (ob.data), 对象 / 原点 / 父子 / 约束 / NLA 动画全部保留。
- 轮胎: 96 段回转体, 3 条主排水沟为真实几何沟槽; 横向沟槽 + 胎肩花块 + 胎壁文字为法线贴图
- 轮毂: 10 辐 (参考图) + 轮辋 + 中心盖 + 5 颗螺栓, 全部真实几何
- 制动盘: 摩擦环 + 帽部为几何, 打孔为贴图 (法线 + 底色)
- 卡钳: 弧形三段式实体 (跨在制动盘两侧)
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model"
TEX = os.path.join(OUT, "textures")
os.makedirs(TEX, exist_ok=True)

NSEG = 192
N_PITCH = 48          # 胎面横向花纹节数 (每节 4 段: 沟/壁/块/壁)
R_TIRE = 0.340
R_BEAD = 0.2285
W_HALF = 0.1075
LAT_DEPTH = 0.0062    # 胎肩横向沟槽深度

# =====================================================================
# 网格工具
# =====================================================================
def grid_part(profile, nseg, mat, uvfn=None, a0=0.0, a1=2 * math.pi, closed=False, rfn=None, afn=None):
    """profile: [(r, y)] 绕 Y 轴回转。返回 dict(V,F,MI,UV)。
    剖面在 (r,y) 平面内逆时针 -> 法线朝外。uvfn(i, k) -> {map: (u,v)}
    rfn(i, k) -> 半径偏移 (胎面沟槽深度); afn(i, k) -> 角度偏移 (斜向花纹)"""
    V = []; F = []; MI = []; UV = []
    npf = len(profile)
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    for i in range(nseg + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / nseg
        for k, (r, y) in enumerate(profile):
            aa = a + (afn(i, k) if afn else 0.0)
            ca, sa = math.cos(aa), math.sin(aa)
            rr = r + (rfn(i, k) if rfn else 0.0)
            V.append((rr * ca, y, rr * sa))
    nring = nseg
    for i in range(nring):
        j = (i + 1) % nseg if full else i + 1
        kmax = npf if closed else npf - 1
        for k in range(kmax):
            k2 = (k + 1) % npf
            F.append((i * npf + k, i * npf + k2, j * npf + k2, j * npf + k))
            MI.append(mat)
            if uvfn:
                for (ii, kk) in ((i, k), (i, k2), (i + 1, k2), (i + 1, k)):
                    UV.append(uvfn(ii, kk))
            else:
                UV.extend([{}, {}, {}, {}])
    return {"V": V, "F": F, "MI": MI, "UV": UV}


def loft_part(stations, mat, ang_fn, sgn=1.0):
    """stations: [(r, w, yf, yb)] 沿半径放样; 截面为切角矩形 (t 切向, y 轴向)"""
    V = []; F = []; MI = []; UV = []
    c = 0.005
    for (r, w, yf, yb) in stations:
        ang = ang_fn(r)
        ca, sa = math.cos(ang), math.sin(ang)
        sect = [(-w, yb), (-w, yf - c), (-w + c, yf), (w - c, yf), (w, yf - c), (w, yb)]
        for (t, y) in sect:
            V.append((r * ca - t * sa, sgn * y, r * sa + t * ca))
    m = 6
    for s in range(len(stations) - 1):
        for k in range(m):
            k2 = (k + 1) % m
            F.append((s * m + k, s * m + k2, (s + 1) * m + k2, (s + 1) * m + k))
            MI.append(mat)
            UV.extend([{}, {}, {}, {}])
    return {"V": V, "F": F, "MI": MI, "UV": UV}


def make_mesh(name, parts, mats, flip=False):
    V = []; F = []; MI = []; UV = {}
    names = set()
    for p in parts:
        names.update(p["UV"][0].keys()) if p["UV"] else None
    for p in parts:
        off = len(V)
        V.extend(p["V"])
        for f in p["F"]:
            ff = tuple(i + off for i in f)
            F.append(ff[::-1] if flip else ff)
        MI.extend(p["MI"])
        for n in names:
            UV.setdefault(n, [])
        for loops in p["UV"]:
            for n in names:
                UV[n].append(loops.get(n, (0.0, 0.0)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("material_index", MI)
    for m in mats:
        me.materials.append(m)
    for n in sorted(names):
        uvl = me.uv_layers.new(name=n)
        uvl.data.foreach_set("uv", [c for uv in UV[n] for c in uv])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    try:
        me.set_sharp_from_angle(angle=math.radians(38))
    except Exception:
        pass
    return me


def replace_mesh(ob, me):
    old = ob.data
    nm = old.name
    ob.data = me
    me.name = nm + "_v13"
    if old.users == 0:
        bpy.data.meshes.remove(old)
    try:
        me.name = nm
    except Exception:
        pass


# =====================================================================
# 贴图生成 (numpy -> PNG)
# =====================================================================
def save_png(name, arr, colorspace="Non-Color", flip=True):
    """arr: HxWx3 float 0..1; flip=True 表示 arr 第 0 行是顶部"""
    H, W, _ = arr.shape
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, W, H, alpha=False)
    px = np.ones((H, W, 4), dtype=np.float32)
    px[:, :, :3] = arr[::-1] if flip else arr
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(TEX, name + ".png")
    img.file_format = 'PNG'
    img.save()
    img.colorspace_settings.name = colorspace
    return img


def height_to_normal(h, strength):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength; ny = -dy * strength; nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], axis=-1)


def gen_textures():
    # ---- 1. 胎面: 中央胎肋细缝 (胎肩横向沟槽已改为真实几何, 贴图只管中间) ----
    H, W = 512, 128
    v = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    u = np.ones((H, 1)) * np.linspace(0, 1, W)[None, :]
    band = np.clip((0.265 - np.abs(v - 0.5)) / 0.02, 0, 1)      # 1=中央胎肋带, 0=胎肩
    sipes = np.ones_like(v)
    for uc in (0.22, 0.72):
        uc2 = uc + 0.26 * (v - 0.5)
        d = np.abs(u - uc2); d = np.minimum(d, 1 - d)
        sipes = np.minimum(sipes, np.clip((d - 0.030) / 0.008, 0, 1))
    h = 1 - (1 - sipes) * band
    save_png("tire_tread_n", height_to_normal(h, 9.0))

    # ---- 2. 胎壁文字 (由 PowerShell 生成的灰度图转法线) ----
    src = os.path.join(TEX, "tire_text_h.png")
    if os.path.exists(src):
        im = bpy.data.images.load(src, check_existing=False)
        w, hh = im.size
        px = np.empty(w * hh * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        g = px.reshape(hh, w, 4)[:, :, 0]
        bpy.data.images.remove(im)
        save_png("tire_side_n", height_to_normal(g, 7.0), flip=False)
    else:
        print("  !! 缺少 tire_text_h.png, 跳过胎壁文字")

    # ---- 3. 制动盘打孔 ----
    H, W = 256, 256
    v = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    u = np.ones((H, 1)) * np.linspace(0, 1, W)[None, :]
    dots = np.zeros((H, W))
    for (cu, cv) in ((0.25, 0.28), (0.75, 0.52), (0.25, 0.76)):
        du = np.minimum(np.abs(u - cu), 1 - np.abs(u - cu)) * 81.0
        dv = np.abs(v - cv) * 65.0
        dots = np.maximum(dots, np.clip((7.0 - np.hypot(du, dv)) / 1.5, 0, 1))
    save_png("disc_holes_n", height_to_normal(1 - dots, 10.0))
    col = np.ones((H, W, 3)) * np.array([0.62, 0.62, 0.64])
    col = col * (1 - 0.93 * dots[:, :, None])
    save_png("disc_holes_c", col, "sRGB")


# =====================================================================
# 轮胎 / 轮毂 几何
# =====================================================================
def tire_profile():
    """(r, y, lat) ; lat>=0 表示该行位于胎肩花块区, 数值 = 斜沟相位行号"""
    half = [
        (0.2285, 0.0880, -1),   # 胎圈
        (0.2320, 0.0960, -1),
        (0.2345, 0.0990, -1),   # 轮辋保护条
        (0.2375, 0.1012, -1),
        (0.2400, 0.1006, -1),
        (0.2440, 0.1035, -1),
        (0.2560, 0.1070, -1),
        (0.2700, 0.1080, -1),   # 胎壁最鼓处
        (0.2850, 0.1065, -1),
        (0.2980, 0.1020, -1),
        (0.3020, 0.1005, -1),   # 胎肩加强筋
        (0.3045, 0.1012, -1),
        (0.3070, 0.0995, -1),
        (0.3100, 0.0950, -1),
        (0.3200, 0.0870, 4),    # 胎肩花块区: 横向沟槽为真实几何
        (0.3280, 0.0790, 3),
        (0.3340, 0.0720, 2),
        (0.3375, 0.0660, 1),
        (0.3395, 0.0600, 0),
        (0.3400, 0.0570, -1),
        (0.3400, 0.0560, -1),   # 外纵沟 (真实几何)
        (0.3325, 0.0550, -1),
        (0.3325, 0.0450, -1),
        (0.3400, 0.0440, -1),
        (0.3400, 0.0240, -1),   # 内纵沟 (真实几何)
        (0.3325, 0.0230, -1),
        (0.3325, 0.0150, -1),
        (0.3400, 0.0140, -1),
        (0.3400, 0.0000, -1),
    ]
    inner = [(r, -y, l) for (r, y, l) in half]
    outer = [(r, y, l) for (r, y, l) in reversed(half)][1:]
    return inner + outer


def build_wheel(side):
    """side: 'L' 外侧面朝 +Y ; 'R' 外侧面朝 -Y (镜像 + 绕向翻转)"""
    sgn = 1.0 if side == "L" else -1.0
    prof3 = tire_profile()
    prof = [(p[0], p[1]) for p in prof3]
    py = [p[1] for p in prof3]; pr = [p[0] for p in prof3]
    lat = [p[2] for p in prof3]

    DANG = 2 * math.pi / NSEG

    def rfn(i, k):
        """胎肩横向沟槽: 每节 4 段, 沟占 2 段 (真实几何)"""
        if lat[k] < 0:
            return 0.0
        return -LAT_DEPTH if (i % 4) in (0, 1) else 0.0

    def afn(i, k):
        """胎肩各行顶点沿周向错开半格 -> 沟槽变成真正的斜直线 (左右两侧反向 = V 形花纹)"""
        row = lat[k]
        if row < 0:
            return 0.0
        return (1.0 if py[k] > 0 else -1.0) * row * 0.5 * DANG

    def uv_tread(i, k):
        v = (py[k] + 0.095) / 0.19
        return {"UVTread": (i / NSEG * N_PITCH, min(max(v, 0.002), 0.998))}

    def uv_side(i, k):
        v = (pr[k] - 0.240) / 0.060
        return {"UVSide": (i / NSEG, min(max(v, 0.002), 0.998))}

    def uv_both(i, k):
        d = uv_tread(i, k); d.update(uv_side(i, k)); return d

    parts = []
    # --- 轮胎 (材质 0 = 胎面, 材质 2 = 胎壁) ---
    tp = grid_part(prof, NSEG, 0, uv_both, rfn=rfn, afn=afn)
    for fi, f in enumerate(tp["F"]):
        c = tp["V"][f[0]]
        r = math.hypot(c[0], c[2])
        tp["MI"][fi] = 0 if (abs(c[1]) <= 0.0955 and r >= 0.315) else 2
    parts.append(tp)

    # --- 轮辋 barrel (材质 1) ---
    barrel = [
        (0.2290, 0.1000), (0.2320, 0.1030), (0.2290, 0.1060), (0.2220, 0.1050),
        (0.2160, 0.0980), (0.2080, 0.0880), (0.2050, 0.0600), (0.2050, -0.0900),
        (0.2160, -0.1000), (0.2290, -0.1040), (0.2320, -0.1010), (0.2290, -0.0980),
    ]
    parts.append(grid_part(barrel, NSEG, 1))

    # --- 轮辐: 5 对 V 形 10 辐 (参考图) ---
    stations = [
        (0.072, 0.0200, 0.0760, 0.0460),
        (0.105, 0.0185, 0.0810, 0.0510),
        (0.140, 0.0170, 0.0870, 0.0570),
        (0.175, 0.0158, 0.0925, 0.0630),
        (0.214, 0.0150, 0.0965, 0.0670),
    ]
    for k in range(5):
        base = 2 * math.pi * k / 5 + math.radians(18)
        for s in (-1.0, 1.0):
            def ang_fn(r, b=base, s=s):
                t = (r - 0.072) / (0.214 - 0.072)
                return b + s * (0.050 + (0.165 - 0.050) * t)
            parts.append(loft_part(stations, 1, ang_fn, sgn))

    # --- 轮毂中心盘 + 中心盖 + 螺栓 ---
    hub = [(0.0, 0.0480), (0.0880, 0.0480), (0.0880, 0.0770), (0.0830, 0.0810), (0.0, 0.0810)]
    parts.append(grid_part(hub, 48, 1))
    cap = [(0.0, 0.0800), (0.0360, 0.0800), (0.0360, 0.0860), (0.0320, 0.0895), (0.0, 0.0905)]
    parts.append(grid_part(cap, 32, 1))
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        bx, bz = 0.060 * math.cos(a), 0.060 * math.sin(a)
        bolt = [(0.0, 0.0800), (0.0110, 0.0800), (0.0110, 0.0880), (0.0090, 0.0895), (0.0, 0.0895)]
        p = grid_part(bolt, 12, 1)
        p["V"] = [(x + bx, y, z + bz) for (x, y, z) in p["V"]]
        parts.append(p)

    # 镜像: y -> -y, 同时翻转绕向
    if side == "R":
        for p in parts:
            p["V"] = [(x, -y, z) for (x, y, z) in p["V"]]
    me = make_mesh("Wheel_%s_v13" % side, parts, [M_RUBBER, M_RIM, M_SIDE], flip=(side == "R"))
    return me


# =====================================================================
# 制动盘 / 卡钳
# =====================================================================
def build_disc():
    parts = []
    ring = [(0.0850, -0.0780), (0.1550, -0.0780), (0.1550, -0.0520), (0.0850, -0.0520)]
    parts.append(grid_part(ring, 64, 0, lambda i, k: {"UVDisc": (i / 64 * 12, (ring[k][0] - 0.085) / 0.070)},
                           closed=True))
    hat = [(0.0500, -0.1050), (0.0900, -0.1050), (0.0900, -0.0520), (0.0500, -0.0520)]
    parts.append(grid_part(hat, 48, 0, lambda i, k: {"UVDisc": (i / 48 * 12, 0.0)}, closed=True))
    return make_mesh("BrakeDisc_v13", parts, [M_DISC])


def build_caliper(origin):
    """在转向节坐标系建模, 再减去卡钳原点"""
    parts = []
    a0, a1 = math.radians(98), math.radians(166)
    n = 14

    def arc(r0, r1, y0, y1, mat):
        prof = [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]
        p = grid_part(prof, n, mat, None, a0, a1, closed=True)
        # 端面封口
        V = p["V"]; F = p["F"]; MI = p["MI"]; UV = p["UV"]
        npf = 4
        base0 = 0
        base1 = n * npf
        F.append((base0 + 0, base0 + 3, base0 + 2, base0 + 1)); MI.append(mat); UV.extend([{}, {}, {}, {}])
        F.append((base1 + 0, base1 + 1, base1 + 2, base1 + 3)); MI.append(mat); UV.extend([{}, {}, {}, {}])
        return p

    parts.append(arc(0.1000, 0.1600, -0.0980, -0.0800, 0))   # 外侧板
    parts.append(arc(0.1000, 0.1600, -0.0500, -0.0200, 0))   # 内侧板
    parts.append(arc(0.1580, 0.1800, -0.0980, -0.0200, 0))   # 跨桥
    for p in parts:
        p["V"] = [(x - origin[0], y - origin[1], z - origin[2]) for (x, y, z) in p["V"]]
    return make_mesh("BrakeCaliper_v13", parts, [M_CALIPER])


# =====================================================================
# 材质
# =====================================================================
def principled(mat):
    for n in mat.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            return n
    return None


def setup_materials():
    global M_RUBBER, M_RIM, M_DISC, M_CALIPER, M_SIDE
    M_RUBBER = bpy.data.materials["MAT_Rubber"]
    M_RIM = bpy.data.materials["MAT_Rim"]
    M_DISC = bpy.data.materials["MAT_Disc"]
    M_CALIPER = bpy.data.materials["MAT_Caliper"]
    M_SIDE = bpy.data.materials.get("MAT_RubberSide_胎壁")
    if M_SIDE is None:
        M_SIDE = bpy.data.materials.new("MAT_RubberSide_胎壁")

    def rubber(mat, uvname, imgname, strength):
        mat.use_nodes = True
        nt = mat.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        bsdf.inputs['Base Color'].default_value = (0.012, 0.012, 0.014, 1)
        bsdf.inputs['Roughness'].default_value = 0.86
        bsdf.inputs['Metallic'].default_value = 0.0
        try:
            bsdf.inputs['Specular IOR Level'].default_value = 0.12
        except Exception:
            pass
        img = bpy.data.images.get(imgname)
        if img:
            uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = uvname
            tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
            tex.extension = 'REPEAT'
            nt.links.new(uvn.outputs[0], tex.inputs[0])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = uvname
            nm.inputs['Strength'].default_value = strength
            nt.links.new(tex.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs[0], bsdf.inputs['Normal'])

    rubber(M_RUBBER, "UVTread", "tire_tread_n", 1.0)
    rubber(M_SIDE, "UVSide", "tire_side_n", 1.0)

    # 轮毂: 银灰金属
    mat = M_RIM; mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs['Base Color'].default_value = (0.50, 0.51, 0.54, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.30

    # 制动盘: 略粗糙金属 + 打孔贴图
    mat = M_DISC; mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.42
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = "UVDisc"
    for (imgname, sock) in (("disc_holes_c", 'Base Color'), ("disc_holes_n", None)):
        img = bpy.data.images.get(imgname)
        if not img:
            continue
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
        nt.links.new(uvn.outputs[0], tex.inputs[0])
        if sock:
            nt.links.new(tex.outputs['Color'], bsdf.inputs[sock])
        else:
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = "UVDisc"
            nm.inputs['Strength'].default_value = 1.0
            nt.links.new(tex.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs[0], bsdf.inputs['Normal'])


# =====================================================================
# 执行
# =====================================================================
def main():
    for m in list(bpy.data.meshes):
        if m.users == 0 and ("_v13" in m.name or m.name.startswith(("Wheel_", "BrakeDisc", "BrakeCaliper"))):
            bpy.data.meshes.remove(m)
    gen_textures()
    setup_materials()

    meL = build_wheel("L")
    meR = build_wheel("R")
    report = []
    for o in bpy.data.objects:
        n = o.name
        if n.startswith("Wheel_"):
            side = "L" if "_L" in n.split("_")[1] or n.startswith("Wheel_FL") or n.startswith("Wheel_RL") else "R"
            if n.startswith("Wheel_FL") or n.startswith("Wheel_RL"):
                side = "L"
            else:
                side = "R"
            old = len(o.data.polygons)
            replace_mesh(o, meL if side == "L" else meR)
            report.append("%s  faces %d -> %d" % (n, old, len(o.data.polygons)))
        elif n.startswith("BrakeDisc_"):
            old = len(o.data.polygons)
            replace_mesh(o, build_disc())
            report.append("%s  faces %d -> %d" % (n, old, len(o.data.polygons)))
        elif n.startswith("BrakeCaliper_"):
            old = len(o.data.polygons)
            replace_mesh(o, build_caliper(tuple(o.location)))
            report.append("%s  faces %d -> %d" % (n, old, len(o.data.polygons)))
    print("stage13 wheels done")
    for r in report:
        print("  " + r)


main()
