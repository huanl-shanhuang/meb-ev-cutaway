# -*- coding: utf-8 -*-
"""MEB EV 半剖结构模型 - 公共模块 (Blender 5.x, 单位: 米)
坐标约定: +X = 车头方向, +Y = 车辆左侧, +Z = 向上; 原点 = 地面 + 轴距中点.
"""
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

OUT_DIR = r"D:\豆包输出\MEB_EV_Model"
SCRIPT_DIR = os.path.join(OUT_DIR, "scripts")
os.makedirs(OUT_DIR, exist_ok=True)
BLEND_PATH = os.path.join(OUT_DIR, "MEB_EV_Structure.blend")
REG_PATH = os.path.join(OUT_DIR, "parts_registry.json")
SCENE_NAME = "MEB_EV_Structure"

# ---------------- 参考图核对后的关键尺寸 (m) ----------------
WB = 2.765                      # 轴距
XF, XR = WB / 2.0, -WB / 2.0    # 前/后轴 x
X_NOSE = XF + 0.727             # 车头最前点
X_TAIL = XR - 0.768             # 车尾最后点
W_TOTAL = 1.809
H_TOTAL = 1.450
TRACK_F = 1.450
TRACK_R = 1.450                 # 图上未标注 -> 假设, 需确认
R_WHEEL = 0.34                  # 轮胎外半径 (按图比例 ~680mm 外径)
TIRE_W = 0.215
Y_WF = TRACK_F / 2.0
Y_WR = TRACK_R / 2.0
Z_AXLE = R_WHEEL

# 车身分缝站位 (x)
X_HOOD_F = 1.93     # 引擎盖前缘 / 前保险杠分界
X_COWL = 0.95       # 引擎盖后缘 = 前挡下沿
X_WS_TOP = 0.02     # 前挡上沿 = 车顶前缘
X_ROOF_R = -1.48    # 车顶后缘 = 尾门铰链
X_GLASS_R = -1.78   # 后挡下沿
X_HATCH_B = -2.02   # 尾门下缘 / 后保险杠分界
X_FEND_F_R = 0.84   # 前翼子板后缘
X_DOOR_F = 0.80     # 前门前缘
X_DOOR_M1 = -0.20   # 前门后缘
X_DOOR_M2 = -0.24   # 后门前缘
X_DOOR_R1 = -1.08   # 后门后缘
X_DOOR_R2 = -1.12   # 后翼子板前缘

# 电池包 (按俯视图比例)
PACK_X0, PACK_X1 = -0.94, 1.02
PACK_HW = 0.68
PACK_Z0, PACK_Z1 = 0.16, 0.30
MOD_L, MOD_W, MOD_H = 0.28, 0.60, 0.10
MOD_PITCH = 0.33
MOD_Y = 0.36
MOD_Z0 = 0.18

# 电驱 (示意布置, 需确认)
MOTOR_X, MOTOR_Z = -1.40, 0.52
MOTOR_Y0, MOTOR_Y1 = 0.06, 0.40
RED_X0, RED_X1 = -1.58, -1.22
RED_Y0, RED_Y1 = -0.18, 0.06
RED_Z0, RED_Z1 = 0.26, 0.62
INV_C = (-1.43, -0.06, 0.68)
INV_S = (0.34, 0.28, 0.12)

# ---------------- 材质表 ----------------
MATDEF = {
    "Body":    ((0.88, 0.89, 0.91), 0.30, 0.10, 0.45),
    "BodyCut": ((0.88, 0.89, 0.91), 0.05, 0.10, 0.45),
    "Glass":   ((0.50, 0.70, 0.85), 0.16, 0.00, 0.08),
    "Battery": ((0.07, 0.07, 0.08), 1.00, 0.30, 0.50),
    "BatteryShell": ((0.09, 0.09, 0.10), 0.55, 0.30, 0.50),
    "Floor":   ((0.80, 0.81, 0.83), 0.28, 0.10, 0.60),
    "Module":  ((0.24, 0.26, 0.29), 1.00, 0.50, 0.40),
    "HV":      ((1.00, 0.32, 0.00), 1.00, 0.00, 0.40),
    "Cool":    ((0.06, 0.33, 0.85), 1.00, 0.00, 0.40),
    "Alu":     ((0.78, 0.79, 0.81), 1.00, 0.85, 0.35),
    "Steel":   ((0.36, 0.37, 0.39), 1.00, 0.85, 0.40),
    "Cast":    ((0.55, 0.56, 0.58), 1.00, 0.70, 0.50),
    "Rubber":  ((0.02, 0.02, 0.02), 1.00, 0.00, 0.80),
    "Rim":     ((0.62, 0.64, 0.67), 1.00, 0.90, 0.30),
    "Disc":    ((0.48, 0.48, 0.50), 1.00, 0.90, 0.35),
    "Caliper": ((0.65, 0.10, 0.08), 1.00, 0.20, 0.45),
    "Interior": ((0.20, 0.20, 0.22), 1.00, 0.00, 0.70),
    "Seat":    ((0.32, 0.30, 0.28), 1.00, 0.00, 0.80),
    "Copper":  ((0.85, 0.45, 0.20), 1.00, 0.90, 0.35),
    "Ground":  ((0.80, 0.81, 0.83), 1.00, 0.00, 0.90),
    "Label":   ((0.04, 0.04, 0.05), 1.00, 0.00, 0.50),
}

PARTS = []
ORIGINS = {}


def M(name):
    m = bpy.data.materials.get("MAT_" + name)
    if m:
        return m
    col, alpha, metal, rough = MATDEF[name]
    m = bpy.data.materials.new("MAT_" + name)
    m.use_nodes = True
    b = None
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            b = n
            break
    if b is None:
        b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (col[0], col[1], col[2], alpha)
    if alpha < 1.0:
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"),
                          ("use_transparency_overlap", True), ("show_transparent_back", True),
                          ("use_backface_culling", False)):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    return m


# ---------------- 场景 / 集合 ----------------
def get_scene():
    sc = bpy.data.scenes.get(SCENE_NAME)
    if sc is None:
        sc = bpy.data.scenes.new(SCENE_NAME)
    return sc


def get_col(name):
    sc = get_scene()
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        sc.collection.children.link(col)
    return col


def remove_objs(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            try:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Curve):
                    bpy.data.curves.remove(data)
            except Exception:
                pass


def make_empty(name, loc=(0, 0, 0), parent=None, coll="Systems_系统", size=0.15, display='PLAIN_AXES'):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_type = display
    ob.empty_display_size = size
    get_col(coll).objects.link(ob)
    loc = Vector(loc)
    ORIGINS[name] = loc.copy()
    if parent is not None:
        ob.parent = parent
        ob.location = loc - ORIGINS.get(parent.name, Vector((0, 0, 0)))
    else:
        ob.location = loc
    return ob


def make_obj(name, verts, faces, mats=None, mat_idx=None, parent=None, origin=None,
             coll="Parts", smooth=False, local=False, fix_normals=True):
    origin = Vector(origin) if origin is not None else Vector((0, 0, 0))
    me = bpy.data.meshes.new(name)
    if local:
        me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    else:
        me.from_pydata([tuple(Vector(v) - origin) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if fix_normals:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    if mats:
        for m in mats:
            me.materials.append(M(m) if isinstance(m, str) else m)
    if mat_idx:
        for p, i in zip(me.polygons, mat_idx):
            p.material_index = i
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    get_col(coll).objects.link(ob)
    ORIGINS[name] = origin.copy()
    if parent is not None:
        ob.parent = parent
        ob.location = origin - ORIGINS.get(parent.name, Vector((0, 0, 0)))
    else:
        ob.location = origin
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    if old.users == 0:
        bpy.data.meshes.remove(old)


def bbox_world(ob):
    bpy.context.view_layer.update()
    mw = ob.matrix_world
    pts = [mw @ Vector(c) for c in ob.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


# ---------------- 几何基元 ----------------
def box(c, s):
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2.0, s[1] / 2.0, s[2] / 2.0
    v = [(cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
         (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
         (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
         (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def box_open_top(c, s):
    v, f = box(c, s)
    return v, f[1:]


def cyl(p0, p1, r, segs=20, r1=None, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    z = (p1 - p0).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
    x = up.cross(z).normalized()
    y = z.cross(x)
    r1 = r if r1 is None else r1
    V, F = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        d = x * math.cos(a) + y * math.sin(a)
        V.append(tuple(p0 + d * r))
        V.append(tuple(p1 + d * r1))
    for i in range(segs):
        j = (i + 1) % segs
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    if caps:
        F.append(tuple(2 * i for i in reversed(range(segs))))
        F.append(tuple(2 * i + 1 for i in range(segs)))
    return V, F


def lathe_y(center, profile, segs=36):
    """绕 Y 轴回转; profile = [(r, y偏移)...] 闭合截面"""
    cx, cy, cz = center
    n = len(profile)
    V, F = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for (r, yo) in profile:
            V.append((cx + r * ca, cy + yo, cz + r * sa))
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n):
            k2 = (k + 1) % n
            F.append((i * n + k, j * n + k, j * n + k2, i * n + k2))
    return V, F


def coil_y(length, radius, wire_r, turns, segs=14, tube_segs=8):
    """沿本地 +Y 的螺旋弹簧"""
    V, F = [], []
    n = int(turns * segs)
    for i in range(n + 1):
        a = 2 * math.pi * i / segs
        y = length * i / n
        c = Vector((radius * math.cos(a), y, radius * math.sin(a)))
        t = Vector((-radius * math.sin(a), length / (2 * math.pi * turns), radius * math.cos(a))).normalized()
        nrm = Vector((math.cos(a), 0, math.sin(a)))
        b = t.cross(nrm).normalized()
        nrm = b.cross(t).normalized()
        for k in range(tube_segs):
            ph = 2 * math.pi * k / tube_segs
            V.append(tuple(c + wire_r * (math.cos(ph) * nrm + math.sin(ph) * b)))
    for i in range(n):
        for k in range(tube_segs):
            k2 = (k + 1) % tube_segs
            F.append((i * tube_segs + k, i * tube_segs + k2, (i + 1) * tube_segs + k2, (i + 1) * tube_segs + k))
    return V, F


class MB:
    """多基元合并为一个对象 (仍是独立对象, 只是同一零件内的多个几何体)"""

    def __init__(self):
        self.V, self.F, self.MI = [], [], []

    def add(self, vf, mat=0):
        v, f = vf
        o = len(self.V)
        self.V.extend(v)
        self.F.extend([tuple(i + o for i in face) for face in f])
        self.MI.extend([mat] * len(f))
        return self

    def build(self, name, mats, **kw):
        return make_obj(name, self.V, self.F, mats=mats, mat_idx=self.MI, **kw)


def make_pipe(name, splines, radius, mat_name, parent=None, origin=(0, 0, 0),
              coll="Drive_三电", bevel_res=3, res_u=8):
    """贝塞尔曲线管道 -> 转成网格"""
    cu = bpy.data.curves.new(name + "_cu", 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    cu.resolution_u = res_u
    for pts in splines:
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = Vector(p)
            bp.handle_left_type = 'AUTO'
            bp.handle_right_type = 'AUTO'
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    get_col(coll).objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.name = name
    origin = Vector(origin)
    me.transform(Matrix.Translation(-origin))
    me.materials.append(M(mat_name))
    ob = bpy.data.objects.new(name, me)
    get_col(coll).objects.link(ob)
    ORIGINS[name] = origin.copy()
    if parent is not None:
        ob.parent = parent
        ob.location = origin - ORIGINS.get(parent.name, Vector((0, 0, 0)))
    else:
        ob.location = origin
    return ob


# ---------------- 零件登记表 (parts.json 数据源) ----------------
def dir_label(v):
    v = [round(float(x), 3) for x in v]
    if all(abs(x) < 1e-6 for x in v):
        return "none"
    s = []
    for ax, val in zip("XYZ", v):
        if abs(val) > 1e-6:
            s.append(("+" if val > 0 else "-") + ax)
    return " ".join(s)


def reg(name, cn, en, system, desc, explode=(0, 0, 0), motion_type="static",
        motion_axis="-", max_value="-", clip="-", schematic=False):
    d = dict(id=name, name_cn=cn, name_en=en, system=system, description=desc,
             explode_direction=dir_label(explode), explode_offset=[round(float(x), 3) for x in explode],
             motion_type=motion_type, motion_axis=motion_axis, max_value=max_value,
             animation_clip=clip, schematic=schematic)
    PARTS.append(d)
    return d


def dump_registry():
    cur = []
    if os.path.exists(REG_PATH):
        try:
            cur = json.load(open(REG_PATH, encoding="utf-8"))
        except Exception:
            cur = []
    by = {d["id"]: d for d in cur}
    for d in PARTS:
        by[d["id"]] = d
    out = sorted(by.values(), key=lambda d: d["id"])
    json.dump(out, open(REG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("registry ->", REG_PATH, len(out), "parts")


def save_blend(tag=""):
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    if tag:
        import shutil
        shutil.copyfile(BLEND_PATH, os.path.join(OUT_DIR, "MEB_EV_%s.blend" % tag))
    print("saved", BLEND_PATH)
