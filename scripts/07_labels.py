# -*- coding: utf-8 -*-
"""阶段5c: 零件名称标签 (跟随零件, 爆炸时一起移动)"""
import sys, json
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Euler
from bpy_extras.object_utils import world_to_camera_view

LAB = "Labels_标签"
parts = json.load(open(REG_PATH, encoding="utf-8"))
remove_objs([o.name for o in bpy.data.objects if o.name.startswith("LBL_")])

# 标签材质: 白色自发光, 深色地面/浅色背景都能读
lm = M("Label")
b = [n for n in lm.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'][0]
b.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1.0)
try:
    b.inputs["Emission Color"].default_value = (0.95, 0.95, 0.95, 1.0)
    b.inputs["Emission Strength"].default_value = 0.9
except Exception as e:
    print("emission:", e)

ROT = Euler((math.radians(90), 0, math.radians(135))).to_matrix().to_4x4()
SIZE = 0.045
sc = get_scene()
sc.frame_set(1)
bpy.context.view_layer.update()

# ---- 1) 计算每个标签的锚点 (零件包围盒顶部中心) ----
items = []
for d in parts:
    if d["id"].startswith("Module_"):
        continue
    ob = bpy.data.objects.get(d["id"])
    if ob is None:
        print("missing object:", d["id"])
        continue
    mn, mx = bbox_world(ob)
    c = Vector(((mn.x + mx.x) / 2.0, (mn.y + mx.y) / 2.0, mx.z + 0.05))
    items.append([d, ob, c])

# ---- 2) 在 45° 半剖相机视角下做屏幕空间去重叠 (逐个抬高) ----
cam = bpy.data.objects["Cam_Cutaway45_前45度半剖透视"]
cam_r = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
cam_u = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))


def proj(p):
    v = world_to_camera_view(sc, cam, p)
    return v.x, v.y


placed = []
moved = 0
for d, ob, c in sorted(items, key=lambda t: -t[2].z):
    hw = len(d["name_cn"]) * SIZE * 0.5
    hh = SIZE * 0.6
    x, y = proj(c)
    w = abs(proj(c + cam_r * hw)[0] - x)
    h = abs(proj(c + cam_u * hh)[1] - y)
    for _ in range(14):
        if not any(abs(x - px) < (w + pw) * 1.02 and abs(y - py) < (h + ph) * 1.05
                   for px, py, pw, ph in placed):
            break
        c = c + Vector((0, 0, 0.035))
        x, y = proj(c)
        moved += 1
    placed.append((x, y, w, h))
    d["_c"] = c

# ---- 3) 创建标签对象 (父级 = 零件本身, 本地矩阵相对零件求逆) ----
n = 0
for d, ob, c in items:
    c = d["_c"]
    cu = bpy.data.curves.new("LBL_" + d["id"], 'FONT')
    cu.body = d["name_cn"]
    cu.size = SIZE
    cu.align_x = 'CENTER'
    cu.align_y = 'BOTTOM'
    cu.extrude = 0.002
    cu.materials.append(lm)
    lo = bpy.data.objects.new("LBL_" + d["id"], cu)
    get_col(LAB).objects.link(lo)
    lo.parent = ob
    lo.matrix_parent_inverse = Matrix.Identity(4)
    Mw = Matrix.Translation(c) @ ROT
    lo.matrix_basis = ob.matrix_world.inverted() @ Mw
    n += 1
print("labels:", n, "| de-overlap moves:", moved)
save_blend("stage5_labels")
