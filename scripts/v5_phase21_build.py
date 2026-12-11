# -*- coding: utf-8 -*-
"""
阶段2.1：右侧 4 处修正 + 左侧对称镜像
目标工程：MEB_EV_v5_M4_highres.blend  锁定 frame=1
新增对象统一前缀 M4_BIW_，归入 Body_车身 集合，脚本开头幂等清理
修正项：
  1) C 柱：上端贴合边梁尾、下端嵌入后轮拱腹板（消除两端悬空）
  2) 门槛内梁：Y=-0.68 不动，Z 收紧到 [0.30,0.38]（改 C 型截面，80mm 腹板）
  3) 铰链柱：顶端下移到 Z=0.795，脱离仪表台包围盒；连接件重定位衔接前纵梁
  4) 车顶边梁/后横梁：按外蒙皮实测高度逐站钳制，消除外凸
镜像：右侧 8 件沿 Y=0 对称到左侧，车顶横梁保持横跨左右
"""
import bpy, bmesh, math, json, os, traceback
from mathutils import Vector

RESULT = r"D:\豆包输出\MEB_EV_Model\_v5_phase21_result.json"

# ---------------- 冲压截面参数 ----------------
T_THICK   = 0.005
FLANGE_H  = 0.013
RETURN_W  = 0.012
END_MARGIN = 0.050
CUT_LEN   = 0.050
COL_OFFSET = 0.028
TWO_COL_MIN_W = 0.105
RAIL_CLEAR = 0.0055      # 边梁外沿到蒙皮的净空 = 半板厚 2.5mm + 3mm

NARROW = {"cd": 0.028, "sl": 0.055, "sw": 0.026, "pitch": 0.080}
WIDE   = {"cd": 0.040, "sl": 0.075, "sw": 0.034, "pitch": 0.100}

TOP_SKIN_NAMES = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
                  "BodyShell_L_白车身左半", "Tailgate_尾门", "Glass_RR_右后车窗",
                  "Glass_RL_左后车窗", "Door_RR_右后车门", "Door_RL_左后车门",
                  "RearGlass_后挡风玻璃", "QuarterGlass_R_右后侧窗",
                  "QuarterGlass_L_左后侧窗"]

log = {"beams": [], "errors": [], "holes_total": 0, "rail_clamp": {}}
TOP_SKIN = []


# ---------------- 蒙皮查询 ----------------
def skin_z(x, y):
    """从 Z=3 向下打射线，返回外蒙皮首次命中高度；无命中返回 None"""
    best = None
    o = Vector((x, y, 3.0))
    d = Vector((0, 0, -1))
    for t in TOP_SKIN:
        mwi = t.matrix_world.inverted()
        ol = mwi @ o
        dl = (mwi.to_3x3() @ d).normalized()
        try:
            hit, loc, nor, ix = t.ray_cast(ol, dl)
        except Exception:
            hit = False
        if hit:
            wl = t.matrix_world @ loc
            dist = (wl - o).length
            if best is None or dist < best[0]:
                best = (dist, wl.z)
    return best[1] if best else None


# ---------------- 几何工具 ----------------
def offset_polyline(pts, d):
    n = len(pts)
    nors = []
    for i in range(n - 1):
        dx = pts[i + 1][0] - pts[i][0]
        dy = pts[i + 1][1] - pts[i][1]
        L = math.hypot(dx, dy)
        nors.append((-dy / L, dx / L))
    out = []
    for i in range(n):
        if i == 0:
            nx, ny = nors[0]
            out.append((pts[0][0] + nx * d, pts[0][1] + ny * d))
        elif i == n - 1:
            nx, ny = nors[-1]
            out.append((pts[-1][0] + nx * d, pts[-1][1] + ny * d))
        else:
            n1, n2 = nors[i - 1], nors[i]
            mx, my = n1[0] + n2[0], n1[1] + n2[1]
            L = math.hypot(mx, my)
            if L < 1e-9:
                out.append((pts[i][0] + n1[0] * d, pts[i][1] + n1[1] * d))
            else:
                mx /= L; my /= L
                cosh = mx * n1[0] + my * n1[1]
                s = d / max(cosh, 0.25)
                out.append((pts[i][0] + mx * s, pts[i][1] + my * s))
    return out


def profile_poly(width, kind="C"):
    w2 = width / 2.0
    if kind == "C":
        mid = [(-w2, FLANGE_H), (-w2, 0.0), (w2, 0.0), (w2, FLANGE_H)]
    else:
        mid = [(-w2 - RETURN_W, FLANGE_H), (-w2, FLANGE_H), (-w2, 0.0),
               (w2, 0.0), (w2, FLANGE_H), (w2 + RETURN_W, FLANGE_H)]
    left = offset_polyline(mid, +T_THICK / 2.0)
    right = offset_polyline(mid, -T_THICK / 2.0)
    return left + right[::-1]


def bezier2(p0, c, p2, n):
    p0, c, p2 = Vector(p0), Vector(c), Vector(p2)
    return [p0 * (1 - t) ** 2 + c * 2 * t * (1 - t) + p2 * t ** 2
            for t in [i / (n - 1) for i in range(n)]]


def line_pts(a, b, n):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / (n - 1)) for i in range(n)]


def arc_pts(cx, cy, cz, r, a0, a1, n):
    return [Vector((cx + r * math.cos(a0 + (a1 - a0) * i / (n - 1)),
                    cy,
                    cz + r * math.sin(a0 + (a1 - a0) * i / (n - 1))))
            for i in range(n)]


def make_frames(path_pts, flange_dir):
    frames = []
    n = len(path_pts)
    F = Vector(flange_dir).normalized()
    for i in range(n):
        if i == 0:
            T = path_pts[1] - path_pts[0]
        elif i == n - 1:
            T = path_pts[-1] - path_pts[-2]
        else:
            T = path_pts[i + 1] - path_pts[i - 1]
        T.normalize()
        U = F.cross(T)
        if U.length < 1e-6:
            U = Vector((1, 0, 0))
        U.normalize()
        V = T.cross(U)
        V.normalize()
        frames.append((T, U, V))
    return frames


def arclen(path_pts):
    s = [0.0]
    for i in range(1, len(path_pts)):
        s.append(s[-1] + (path_pts[i] - path_pts[i - 1]).length)
    return s


def sample_at(path_pts, frames, s_arr, sv):
    for i in range(len(s_arr) - 1):
        if s_arr[i] <= sv <= s_arr[i + 1]:
            f = (sv - s_arr[i]) / max(s_arr[i + 1] - s_arr[i], 1e-9)
            P = path_pts[i].lerp(path_pts[i + 1], f)
            T = frames[i][0].lerp(frames[i + 1][0], f).normalized()
            U = frames[i][1].lerp(frames[i + 1][1], f).normalized()
            V = frames[i][2].lerp(frames[i + 1][2], f).normalized()
            return P, T, U, V
    return None


# ---------------- 实体构建 ----------------
def build_solid(path_pts, frames, width_fn, kind):
    bm = bmesh.new()
    rings = []
    for P, (T, U, V) in zip(path_pts, frames):
        prof = profile_poly(width_fn(P), kind)
        rings.append([bm.verts.new(P + U * u + V * v) for (u, v) in prof])
    n = len(rings[0])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((a[j], a[j2], b[j2], b[j]))
    caps = [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    bmesh.ops.triangulate(bm, faces=caps)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def add_cutter(bm, P, T, U, V, shape, dims):
    if shape == "circle":
        r = dims[0] / 2.0
        pts2d = [(r * math.cos(2 * math.pi * i / 24), r * math.sin(2 * math.pi * i / 24))
                 for i in range(24)]
    else:
        l, w = dims
        r = w / 2.0
        hl = l / 2.0 - r
        pts2d = []
        for i in range(13):
            a = -math.pi / 2 + math.pi * i / 12
            pts2d.append((hl + r * math.cos(a), r * math.sin(a)))
        for i in range(13):
            a = math.pi / 2 + math.pi * i / 12
            pts2d.append((-hl + r * math.cos(a), r * math.sin(a)))
    bot = [bm.verts.new(P + T * a + U * b - V * (CUT_LEN / 2)) for (a, b) in pts2d]
    top = [bm.verts.new(P + T * a + U * b + V * (CUT_LEN / 2)) for (a, b) in pts2d]
    n = len(pts2d)
    for j in range(n):
        j2 = (j + 1) % n
        bm.faces.new((bot[j], bot[j2], top[j2], top[j]))
    c1 = bm.faces.new(bot[::-1])
    c2 = bm.faces.new(top)
    bmesh.ops.triangulate(bm, faces=[c1, c2])


def plan_holes(path_pts, frames, width_fn, spec):
    s_arr = arclen(path_pts)
    L = s_arr[-1]
    pitch = spec["pitch"]
    n_st = int((L - 2 * END_MARGIN) / pitch) + 1
    if n_st < 1:
        return []
    s0 = (L - (n_st - 1) * pitch) / 2.0
    holes = []
    for k in range(n_st):
        sv = s0 + k * pitch
        r = sample_at(path_pts, frames, s_arr, sv)
        if not r:
            continue
        P, T, U, V = r
        w = width_fn(P)
        if w >= TWO_COL_MIN_W:
            off = w / 2.0 - COL_OFFSET
            shp_a = "circle" if k % 2 == 0 else "stadium"
            shp_b = "stadium" if k % 2 == 0 else "circle"
            da = (spec["cd"],) if shp_a == "circle" else (spec["sl"], spec["sw"])
            db = (spec["cd"],) if shp_b == "circle" else (spec["sl"], spec["sw"])
            holes.append((P + U * off, T, U, V, shp_a, da))
            holes.append((P - U * off, T, U, V, shp_b, db))
        else:
            shp = "circle" if k % 2 == 0 else "stadium"
            d = (spec["cd"],) if shp == "circle" else (spec["sl"], spec["sw"])
            holes.append((P, T, U, V, shp, d))
    return holes


def new_obj(name, bm, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def apply_boolean(beam, cutter):
    mod = beam.modifiers.new("M4_Bool", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = beam.evaluated_get(dg)
    new_me = bpy.data.meshes.new_from_object(ev)
    beam.modifiers.remove(mod)
    old = beam.data
    name = old.name
    beam.data = new_me
    bpy.data.meshes.remove(old)
    new_me.name = name


def finish_mesh(ob, mat):
    me = ob.data
    me.materials.clear()
    me.materials.append(mat)
    try:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(38))
    except Exception:
        pass
    me.update()


# ---------------- 材质 ----------------
def build_mat():
    m = bpy.data.materials.get("MAT_M4_BIW_StampedSteel")
    if not m:
        m = bpy.data.materials.new("MAT_M4_BIW_StampedSteel")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (520, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (220, 0)
    bsdf.inputs['Base Color'].default_value = (0.68, 0.72, 0.77, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.84
    bsdf.inputs['Roughness'].default_value = 0.33
    bev = nt.nodes.new('ShaderNodeBevel'); bev.location = (-80, -220)
    bev.samples = 4
    bev.inputs['Radius'].default_value = 0.0025
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-880, 120)
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-640, 120)
    noise.inputs['Scale'].default_value = 60.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.location = (-340, 120)
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.28
    mr.inputs['To Max'].default_value = 0.38
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nout = 'Fac'
    for cand in ('Fac', 'Factor'):
        if cand in noise.outputs:
            nout = cand
            break
    nt.links.new(noise.outputs[nout], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
    nt.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m


# ---------------- 车顶边梁路径（按蒙皮钳制） ----------------
def rail_path(side):
    sgn = -1.0 if side == "R" else 1.0
    y = -0.52 if side == "R" else 0.52
    y_out = y + sgn * 0.0325          # 腹板外沿
    pts = bezier2((0.04, y, 1.34), (-0.70, y, 1.4775), (-1.44, y, 1.265), 40)
    lim, raw = [], []
    for P in pts:
        s = skin_z(P.x, y_out)
        lim.append(None if s is None else s - RAIL_CLEAR)
        raw.append(P.z)
    for i, P in enumerate(pts):
        if lim[i] is not None and P.z > lim[i]:
            P.z = lim[i]
    zs = [P.z for P in pts]
    for i in range(1, len(pts) - 1):
        pts[i].z = (zs[i - 1] + 2 * zs[i] + zs[i + 1]) / 4.0
    for i, P in enumerate(pts):
        if lim[i] is not None and P.z > lim[i]:
            P.z = lim[i]
    log["rail_clamp"][side] = {
        "y_out": round(y_out, 4),
        "raw_z": [round(v, 4) for v in raw],
        "final_z": [round(P.z, 4) for P in pts],
        "max_drop_mm": round(max(raw[i] - pts[i].z for i in range(len(pts))) * 1000, 1),
        "apex_raw": round(max(raw), 4),
        "apex_final": round(max(P.z for P in pts), 4),
        "tail_final": round(pts[-1].z, 4),
    }
    return pts


# ---------------- 主流程 ----------------
try:
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()

    TOP_SKIN[:] = [bpy.data.objects[n] for n in TOP_SKIN_NAMES if bpy.data.objects.get(n)]
    log["top_skin"] = [o.name for o in TOP_SKIN]

    # 幂等清理（含上一轮右侧件与本轮新增左侧件）
    removed = []
    for o in list(bpy.data.objects):
        if o.name.startswith("M4_BIW_"):
            me = o.data
            removed.append(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
    log["idempotent_removed"] = removed

    coll = bpy.data.collections.get("Body_车身") or sc.collection
    mat = build_mat()

    IN_R = (0, 1, 0)      # 右侧件翻边朝车内
    IN_L = (0, -1, 0)     # 左侧件翻边朝车内
    DOWN = (0, 0, -1)     # 车顶件翻边朝下
    FWD = (1, 0, 0)       # 连接件翻边朝前

    def w_b(P):
        return 0.125 + (0.090 - 0.125) * max(0.0, min(1.0, (P.z - 0.35) / (1.36 - 0.35)))

    # ---- 右侧 11 件 ----
    R_BEAMS = [
        ("M4_BIW_PillarA_R",
         bezier2((0.90, -0.68, 0.94), (0.50, -0.635, 1.185), (0.04, -0.52, 1.34), 26),
         lambda P: 0.065, IN_R, "C", NARROW),

        ("M4_BIW_HingePillar_R",
         line_pts((0.8512, -0.6922, 0.795), (0.82, -0.70, 0.35), 12),
         lambda P: 0.095, IN_R, "hat", WIDE),

        ("M4_BIW_HingeGusset_R",
         line_pts((0.8512, -0.6922, 0.765), (0.8923, -0.56, 0.745), 8),
         lambda P: 0.060, FWD, "C", NARROW),

        ("M4_BIW_RoofRail_R",
         rail_path("R"),
         lambda P: 0.065, DOWN, "C", NARROW),

        ("M4_BIW_RoofBow_Front",
         line_pts((0.04, -0.52, 1.34), (0.04, 0.52, 1.34), 14),
         lambda P: 0.065, DOWN, "C", NARROW),

        ("M4_BIW_RoofBow_Mid",
         line_pts((-0.22, -0.52, 1.37), (-0.22, 0.52, 1.37), 14),
         lambda P: 0.065, DOWN, "C", NARROW),

        ("M4_BIW_RoofBow_Rear",
         line_pts((-1.42, -0.52, 1.285), (-1.42, 0.52, 1.285), 14),
         lambda P: 0.065, DOWN, "C", NARROW),

        ("M4_BIW_PillarB_R",
         line_pts((-0.22, -0.71, 0.35), (-0.22, -0.53, 1.36), 18),
         w_b, IN_R, "hat", WIDE),

        ("M4_BIW_PillarC_R",
         line_pts((-1.44, -0.52, 1.2644), (-1.62, -0.618, 0.69), 16),
         lambda P: 0.075, IN_R, "C", WIDE),

        ("M4_BIW_WheelArch_RR",
         arc_pts(-1.383, -0.61, 0.34, 0.41, 0.0, math.pi, 34),
         lambda P: 0.090, IN_R, "C", WIDE),

        ("M4_BIW_SillInner_R",
         line_pts((-1.05, -0.68, 0.34), (0.88, -0.68, 0.34), 20),
         lambda P: 0.080, IN_R, "C", WIDE),
    ]

    # ---- 左侧 8 件（沿 Y=0 对称；车顶横梁保持横跨左右不镜像） ----
    L_BEAMS = [
        ("M4_BIW_PillarA_L",
         bezier2((0.90, 0.68, 0.94), (0.50, 0.635, 1.185), (0.04, 0.52, 1.34), 26),
         lambda P: 0.065, IN_L, "C", NARROW),

        ("M4_BIW_HingePillar_L",
         line_pts((0.8512, 0.6922, 0.795), (0.82, 0.70, 0.35), 12),
         lambda P: 0.095, IN_L, "hat", WIDE),

        ("M4_BIW_HingeGusset_L",
         line_pts((0.8512, 0.6922, 0.765), (0.8923, 0.56, 0.745), 8),
         lambda P: 0.060, FWD, "C", NARROW),

        ("M4_BIW_RoofRail_L",
         rail_path("L"),
         lambda P: 0.065, DOWN, "C", NARROW),

        ("M4_BIW_PillarB_L",
         line_pts((-0.22, 0.71, 0.35), (-0.22, 0.53, 1.36), 18),
         w_b, IN_L, "hat", WIDE),

        ("M4_BIW_PillarC_L",
         line_pts((-1.44, 0.52, 1.2644), (-1.62, 0.618, 0.69), 16),
         lambda P: 0.075, IN_L, "C", WIDE),

        ("M4_BIW_WheelArch_RL",
         arc_pts(-1.383, 0.61, 0.34, 0.41, 0.0, math.pi, 34),
         lambda P: 0.090, IN_L, "C", WIDE),

        ("M4_BIW_SillInner_L",
         line_pts((-1.05, 0.68, 0.34), (0.88, 0.68, 0.34), 20),
         lambda P: 0.080, IN_L, "C", WIDE),
    ]

    for name, path, wfn, fdir, kind, spec in (R_BEAMS + L_BEAMS):
        frames = make_frames(path, fdir)
        solid = build_solid(path, frames, wfn, kind)
        beam = new_obj(name, solid, coll)

        holes = plan_holes(path, frames, wfn, spec)
        if holes:
            cbm = bmesh.new()
            for (P, T, U, V, shp, dims) in holes:
                add_cutter(cbm, P, T, U, V, shp, dims)
            bmesh.ops.recalc_face_normals(cbm, faces=cbm.faces[:])
            cutter = new_obj(name + "_cutter", cbm, coll)
            apply_boolean(beam, cutter)
            cme = cutter.data
            bpy.data.objects.remove(cutter, do_unlink=True)
            bpy.data.meshes.remove(cme)

        finish_mesh(beam, mat)
        bpy.context.view_layer.update()

        w = [wfn(P) for P in path]
        ws = [beam.matrix_world @ v.co for v in beam.data.vertices]
        log["beams"].append({
            "name": name,
            "side": "L" if name.endswith("_L") or name.endswith("_RL") else "R",
            "kind": kind,
            "spec": "NARROW" if spec is NARROW else "WIDE",
            "length_m": round(arclen(path)[-1], 3),
            "width_mm": [round(min(w) * 1000, 1), round(max(w) * 1000, 1)],
            "holes": len(holes),
            "verts": len(beam.data.vertices),
            "faces": len(beam.data.polygons),
            "bbox_lo": [round(min(p[i] for p in ws), 4) for i in range(3)],
            "bbox_hi": [round(max(p[i] for p in ws), 4) for i in range(3)],
        })
        log["holes_total"] += len(holes)

    # 保存
    sc.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    log["saved"] = bpy.data.filepath
    log["saved_size"] = os.path.getsize(bpy.data.filepath)
    log["m4_biw_count"] = len([o for o in bpy.data.objects if o.name.startswith("M4_BIW_")])
    log["status"] = "OK"

except Exception:
    log["status"] = "ERROR"
    log["errors"].append(traceback.format_exc())

with open(RESULT, "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=1)
print("PHASE21_BUILD_DONE", log.get("status"), log.get("holes_total"), log.get("m4_biw_count"))
