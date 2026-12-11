# -*- coding: utf-8 -*-
"""
阶段2：右半侧 BIW 冲压骨架 + 真实几何减重孔
目标工程：MEB_EV_v5_M4_highres.blend  锁定 frame=1
新增对象统一前缀 M4_BIW_，归入 Body_车身 集合，脚本开头幂等清理
"""
import bpy, bmesh, math, json, os, traceback
from mathutils import Vector

RESULT = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_result.json"

# ---------------- 冲压截面参数 ----------------
T_THICK   = 0.005     # 板厚 5mm（规范 4~6mm）
FLANGE_H  = 0.013     # 翻边 13mm（规范 12~15mm）
RETURN_W  = 0.012     # 帽型回折边 12mm
END_MARGIN = 0.050    # 端部留边
CUT_LEN   = 0.050     # 冲孔刀具沿板厚方向长度
COL_OFFSET = 0.028    # 双列孔中心到梁边的距离
TWO_COL_MIN_W = 0.105 # 梁宽 >= 105mm 才排双列

NARROW = {"cd": 0.028, "sl": 0.055, "sw": 0.026, "pitch": 0.080}
WIDE   = {"cd": 0.040, "sl": 0.075, "sw": 0.034, "pitch": 0.100}

log = {"beams": [], "errors": [], "holes_total": 0}

# ---------------- 几何工具 ----------------
def offset_polyline(pts, d):
    """把折线向行进方向左侧偏移 d（斜接 miter）"""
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
    """闭合截面多边形 (u, v)；v>0 为翻边方向"""
    w2 = width / 2.0
    if kind == "C":
        mid = [(-w2, FLANGE_H), (-w2, 0.0), (w2, 0.0), (w2, FLANGE_H)]
    else:  # 帽型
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
    """返回每站 (T, U, V)：U=宽度方向，V=翻边方向"""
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
    """返回 [(P, T, U, V, shape, dims)]"""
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


# ---------------- 穿壳检查 ----------------
def poke_check(ob, outward):
    targets = [bpy.data.objects.get(n) for n in
               ("BodyShell_R_白车身右半", "BodyShell_L_白车身左半", "Roof_车顶",
                "Windshield_前挡风玻璃", "Glass_FR_右前车窗", "Glass_RR_右后车窗")]
    targets = [t for t in targets if t]
    d = Vector(outward).normalized()
    verts = ob.data.vertices
    step = max(1, len(verts) // 500)
    idxs = list(range(0, len(verts), step))
    outside = 0
    for i in idxs:
        pw = ob.matrix_world @ verts[i].co
        o = pw + d * 2.0
        hit_any = False
        for t in targets:
            mwi = t.matrix_world.inverted()
            ol = mwi @ o
            dl = (mwi.to_3x3() @ (-d)).normalized()
            try:
                hit, loc, nor, ix = t.ray_cast(ol, dl)
            except Exception:
                hit = False
            if hit:
                hit_any = True
                break
        if not hit_any:
            outside += 1
    return outside, len(idxs)


# ---------------- 主流程 ----------------
try:
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()

    # 幂等清理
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

    IN = (0, 1, 0)     # 右侧件翻边朝车内
    DOWN = (0, 0, -1)  # 车顶件翻边朝下

    BEAMS = [
        # name, path, width_fn, flange_dir, kind, spec, outward
        ("M4_BIW_PillarA_R",
         bezier2((0.90, -0.68, 0.94), (0.50, -0.635, 1.185), (0.04, -0.52, 1.34), 26),
         lambda P: 0.065, IN, "C", NARROW, (0, -1, 0)),

        ("M4_BIW_HingePillar_R",
         line_pts((0.86, -0.69, 0.92), (0.82, -0.70, 0.35), 12),
         lambda P: 0.095, IN, "hat", WIDE, (0, -1, 0)),

        ("M4_BIW_HingeGusset_R",
         line_pts((0.86, -0.685, 0.905), (0.90, -0.575, 0.785), 8),
         lambda P: 0.060, IN, "C", NARROW, (0, -1, 0)),

        ("M4_BIW_RoofRail_R",
         bezier2((0.04, -0.52, 1.34), (-0.70, -0.52, 1.455), (-1.44, -0.52, 1.31), 30),
         lambda P: 0.065, DOWN, "C", NARROW, (0, 0, 1)),

        ("M4_BIW_RoofBow_Front",
         line_pts((0.04, -0.52, 1.34), (0.04, 0.52, 1.34), 14),
         lambda P: 0.065, DOWN, "C", NARROW, (0, 0, 1)),

        ("M4_BIW_RoofBow_Mid",
         line_pts((-0.22, -0.52, 1.37), (-0.22, 0.52, 1.37), 14),
         lambda P: 0.065, DOWN, "C", NARROW, (0, 0, 1)),

        ("M4_BIW_RoofBow_Rear",
         line_pts((-1.42, -0.52, 1.31), (-1.42, 0.52, 1.31), 14),
         lambda P: 0.065, DOWN, "C", NARROW, (0, 0, 1)),

        ("M4_BIW_PillarB_R",
         line_pts((-0.22, -0.71, 0.35), (-0.22, -0.53, 1.36), 18),
         lambda P: 0.125 + (0.090 - 0.125) * max(0.0, min(1.0, (P.z - 0.35) / (1.36 - 0.35))),
         IN, "hat", WIDE, (0, -1, 0)),

        ("M4_BIW_PillarC_R",
         bezier2((-1.08, -0.53, 1.33), (-1.38, -0.63, 1.12), (-1.62, -0.69, 0.85), 22),
         lambda P: 0.120, IN, "hat", WIDE, (0, -1, 0)),

        ("M4_BIW_WheelArch_RR",
         arc_pts(-1.383, -0.61, 0.34, 0.41, 0.0, math.pi, 34),
         lambda P: 0.090, IN, "C", WIDE, (0, -1, 0)),

        ("M4_BIW_SillInner_R",
         line_pts((-1.05, -0.68, 0.315), (0.88, -0.68, 0.315), 20),
         lambda P: 0.130, IN, "hat", WIDE, (0, -1, 0)),
    ]

    for name, path, wfn, fdir, kind, spec, outward in BEAMS:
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

        outside, sampled = poke_check(beam, outward)
        w = [wfn(P) for P in path]
        log["beams"].append({
            "name": name,
            "kind": kind,
            "spec": "NARROW" if spec is NARROW else "WIDE",
            "length_m": round(arclen(path)[-1], 3),
            "width_mm": [round(min(w) * 1000, 1), round(max(w) * 1000, 1)],
            "holes": len(holes),
            "verts_after_bool": len(beam.data.vertices),
            "faces_after_bool": len(beam.data.polygons),
            "poke_outside": outside,
            "poke_sampled": sampled,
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
print("PHASE2_BUILD_DONE", log.get("status"), log.get("holes_total"))
