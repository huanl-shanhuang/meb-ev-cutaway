# -*- coding: utf-8 -*-
"""阶段12B: 新增外观件 (前后灯组 / 后视镜外壳 / 门把手 / 充电口盖 / 前后格栅暗区)
所有新件挂在原有系统空物体下; 后视镜为原地替换网格 (保留原点与父级).
不动任何已有对象的原点 / 层级 / 动画.
"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Matrix, Vector

# 复用 12_body_realism.py 的曲面定义 (只取函数部分, 不重建车身)
_src = open(os.path.join(SCRIPT_DIR, "12_body_realism.py"), encoding="utf-8").read()
exec(_src.split("# ---------------- 站位")[0])

BODY_CENTER = Vector((0.0, 0.0, 0.7))
SYS_BODY = bpy.data.objects.get("Body_车身系统")
COL_BODY = "Body_车身"

# 半截面点索引: SILL 0-4 | LOWER 5-21 | UPPER 22-34 | TOP 35-56
I_LOW0, I_LOW1 = 5, 21
I_TOP0, I_TOP1 = 35, 56


def patch(x0, x1, i0, i1, offset, nx=6, mirror=True):
    """车身曲面上一块: x 范围 [x0,x1], 半截面点索引 i0..i1, 沿法线外扩 offset"""
    rows = []
    for a in range(nx + 1):
        x = x0 + (x1 - x0) * a / nx
        sec = section_new(x)
        rows.append([Vector((x, sec[i][0], sec[i][1])) for i in range(i0, i1 + 1)])
    ni = i1 - i0 + 1
    V, F = [], []
    for a in range(nx + 1):
        for b in range(ni):
            p = rows[a][b]
            da = rows[min(a + 1, nx)][b] - rows[max(a - 1, 0)][b]
            db = rows[a][min(b + 1, ni - 1)] - rows[a][max(b - 1, 0)]
            n = db.cross(da)
            if n.length < 1e-9:
                n = Vector((0, 1, 0))
            n.normalize()
            if n.dot(p - BODY_CENTER) < 0:
                n = -n
            V.append(tuple(p + n * offset))
    for a in range(nx):
        for b in range(ni - 1):
            o = a * ni + b
            F.append((o, o + 1, o + ni + 1, o + ni))
    if mirror:
        base = len(V)
        for v in list(V):
            V.append((v[0], -v[1], v[2]))
        for f in list(F):
            F.append(tuple(base + i for i in reversed(f)))
    return V, F


def emis_mat(name, col, strength, rough=0.25):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    p = None
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            p = n
            break
    if p is None:
        p = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    p.inputs["Emission Color"].default_value = (col[0], col[1], col[2], 1.0)
    p.inputs["Emission Strength"].default_value = strength
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = 0.0
    m.diffuse_color = (col[0], col[1], col[2], 1.0)
    return m


def flat_mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    p = None
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            p = n
            break
    if p is None:
        p = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Strength"].default_value = 0.0
    m.diffuse_color = (col[0], col[1], col[2], 1.0)
    return m


def new_part(name, vf, mats, origin, parent, mat_idx=None, smooth=True):
    if bpy.data.objects.get(name) is not None:
        remove_objs([name])
    v, f = vf
    return make_obj(name, v, f, mats=mats, mat_idx=mat_idx, parent=parent, origin=origin,
                    coll=COL_BODY, smooth=smooth)


def replace_mesh(ob, vf, mats, mat_idx=None):
    v, f = vf
    ow = ob.matrix_world.translation.copy()
    me = bpy.data.meshes.new(ob.name + "_real")
    me.from_pydata([tuple(Vector(p) - ow) for p in v], [], [tuple(x) for x in f])
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if mat_idx:
        for p, i in zip(me.polygons, mat_idx):
            p.material_index = i
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    old = ob.data
    old.name = "OLD_" + ob.name
    old.use_fake_user = True
    me.name = ob.name
    ob.data = me


M_LAMP_F = emis_mat("MAT_LampFront_前灯", (0.95, 0.97, 1.00), 3.2)
M_LAMP_R = emis_mat("MAT_LampRear_后灯", (1.00, 0.10, 0.06), 3.0)
M_LAMP_D = flat_mat("MAT_LampDark_灯罩", (0.012, 0.013, 0.016), 0.0, 0.12)
M_GRILLE = flat_mat("MAT_Grille_格栅", (0.010, 0.011, 0.013), 0.2, 0.55)
M_HANDLE = flat_mat("MAT_Handle_门把手", (0.030, 0.033, 0.038), 0.88, 0.22)
M_MIRROR = flat_mat("MAT_MirrorGlass_镜片", (0.75, 0.78, 0.82), 1.0, 0.03)

# ---------------- 1. 前灯组: 贯穿式灯带 + 两侧灯组 ----------------
mb = MB()
mb.add(patch(2.072, 2.100, I_TOP0 + 2, I_TOP1, 0.005, nx=6), 0)       # 贯穿灯带 (细)
mb.add(patch(1.860, 2.020, I_LOW1 - 6, I_LOW1, 0.004, nx=10), 1)      # 两侧灯罩
mb.add(patch(1.890, 1.995, I_LOW1 - 4, I_LOW1 - 2, 0.008, nx=8), 0)   # 两侧 LED 条
new_part("Lamp_Front_前灯组", (mb.V, mb.F), [M_LAMP_F, M_LAMP_D], (2.0, 0.0, 0.6), SYS_BODY,
         mat_idx=mb.MI)

# ---------------- 2. 后灯组: 贯穿式尾灯 ----------------
mb = MB()
mb.add(patch(-2.145, -2.115, I_TOP0 + 2, I_TOP1, 0.005, nx=6), 0)
mb.add(patch(-2.090, -1.900, I_LOW1 - 6, I_LOW1, 0.004, nx=10), 1)
mb.add(patch(-2.080, -1.920, I_LOW1 - 4, I_LOW1 - 2, 0.008, nx=8), 0)
new_part("Lamp_Rear_后灯组", (mb.V, mb.F), [M_LAMP_R, M_LAMP_D], (-2.0, 0.0, 0.7), SYS_BODY,
         mat_idx=mb.MI)

# ---------------- 3. 前后格栅暗区 ----------------
mb = MB()
mb.add(patch(1.985, 2.095, I_LOW0, I_LOW0 + 6, 0.003, nx=8), 0)
new_part("Grille_Front_前格栅", (mb.V, mb.F), [M_GRILLE], (2.0, 0.0, 0.4), SYS_BODY)
mb = MB()
mb.add(patch(-2.140, -2.030, I_LOW0, I_LOW0 + 5, 0.003, nx=8), 0)
new_part("Grille_Rear_后下护板", (mb.V, mb.F), [M_GRILLE], (-2.0, 0.0, 0.4), SYS_BODY)

# ---------------- 4. 门把手 (随车门运动, 挂在车门下) ----------------
for s, sgn in (("L", 1), ("R", -1)):
    cn = "左" if s == "L" else "右"
    for tag, x0, x1 in (("F", -0.140, 0.040), ("R", -1.020, -0.840)):
        door = bpy.data.objects.get("Door_%s%s_%s%s车门" % (tag, s, cn, "前" if tag == "F" else "后"))
        if door is None:
            print("no door", s, tag)
            continue
        v, f = patch(x0, x1, I_LOW1 - 6, I_LOW1 - 4, 0.004, nx=6, mirror=False)
        if sgn < 0:
            v = [(p[0], -p[1], p[2]) for p in v]
            f = [tuple(reversed(ff)) for ff in f]
        nm = "DoorHandle_%s%s_%s%s门把手" % (s, tag, cn, "前" if tag == "F" else "后")
        hob = new_part(nm, (v, f), [M_HANDLE], ((x0 + x1) / 2, sgn * 0.90, 0.85), door)
        # 父级是车门: 本地坐标 = 世界原点 - 车门世界原点 (本次会话 ORIGINS 为空, 需显式计算)
        hob.location = Vector(((x0 + x1) / 2, sgn * 0.90, 0.85)) - door.matrix_world.translation

# ---------------- 5. 充电口盖 (左后翼子板) ----------------
v, f = patch(-1.300, -1.170, I_LOW1 - 6, I_LOW1 - 2, 0.003, nx=5, mirror=False)
new_part("ChargePort_充电口盖", (v, f), [M_HANDLE], (-1.235, 0.89, 0.86), SYS_BODY)


# ---------------- 6. 后视镜: 原地替换网格 (保留原点/父级) ----------------
def mirror_geo(c, sx, sy, sz, segs=22, rings=12, back=-0.35):
    cx, cy, cz = c
    V, F = [], []
    for i in range(rings + 1):
        ph = math.pi * i / rings
        for j in range(segs):
            th = 2 * math.pi * j / segs
            x = math.sin(ph) * math.cos(th)
            y = math.sin(ph) * math.sin(th)
            z = math.cos(ph)
            x = math.copysign(abs(x) ** 0.55, x)
            z = math.copysign(abs(z) ** 0.55, z)
            px, py, pz = cx + sx * x, cy + sy * y, cz + sz * z
            if px < cx + back * sx:
                px = cx + back * sx
            V.append((px, py, pz))
    for i in range(rings):
        for j in range(segs):
            j2 = (j + 1) % segs
            F.append((i * segs + j, i * segs + j2, (i + 1) * segs + j2, (i + 1) * segs + j))
    return V, F


def mirror_glass(c, sx, sy, sz, back=-0.35, segs=24):
    cx, cy, cz = c
    px = cx + back * sx - 0.003
    V = [(px, cy, cz)]
    for j in range(segs):
        th = 2 * math.pi * j / segs
        V.append((px, cy + sy * 0.80 * math.cos(th), cz + sz * 0.78 * math.sin(th)))
    F = [(0, 1 + j, 1 + (j + 1) % segs) for j in range(segs)]
    return V, F


def stalk(c, sx, sy, sz, sgn):
    cx, cy, cz = c
    y0 = cy - sgn * sy * 0.95
    y1 = cy - sgn * (sy + 0.045)
    ya, yb = min(y0, y1), max(y0, y1)
    return box((cx, (ya + yb) / 2, cz - sz * 0.45), (sx * 0.9, yb - ya, sz * 0.55))


for s, sgn in (("L", 1), ("R", -1)):
    cn = "左" if s == "L" else "右"
    ob = bpy.data.objects.get("Mirror_%s_%s后视镜" % (s, cn))
    if ob is None:
        print("no mirror", s)
        continue
    ow = ob.matrix_world.translation.copy()
    c = (ow.x, ow.y, ow.z)
    mb = MB()
    mb.add(mirror_geo(c, 0.055, 0.085, 0.060), 0)
    mb.add(mirror_glass(c, 0.055, 0.085, 0.060), 1)
    mb.add(stalk(c, 0.055, 0.085, 0.060, sgn), 0)
    replace_mesh(ob, (mb.V, mb.F), [M_LAMP_D, M_MIRROR], mb.MI)

print("stage12B exterior parts done")
for n in ("Lamp_Front_前灯组", "Lamp_Rear_后灯组", "Grille_Front_前格栅", "Grille_Rear_后下护板",
          "ChargePort_充电口盖", "Mirror_L_左后视镜", "Mirror_R_右后视镜",
          "DoorHandle_LF_左前门把手", "DoorHandle_RF_右前门把手",
          "DoorHandle_LR_左后门把手", "DoorHandle_RR_右后门把手"):
    o = bpy.data.objects.get(n)
    print("  %-26s %s" % (n, ("faces=%d" % len(o.data.polygons)) if o else "MISSING"))
