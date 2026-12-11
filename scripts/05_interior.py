# -*- coding: utf-8 -*-
"""阶段5: 内饰系统 (座椅/仪表台/转向柱+方向盘/中控)"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

IN = "Interior_内饰"
NAMES = ["Seat_FL_左前座椅", "Seat_FR_右前座椅", "Seat_Rear_后排座椅", "Dashboard_仪表台",
         "CenterConsole_中控", "SteeringColumn_转向柱", "SteeringWheel_方向盘"]
remove_objs(NAMES)
in_sys = bpy.data.objects["Interior_内饰系统"]


def slanted(x0, x1, y0, y1, z0, z1, dx):
    """顶面相对底面在 x 方向偏移 dx 的斜盒体"""
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0 + dx, y0, z1), (x1 + dx, y0, z1), (x1 + dx, y1, z1), (x0 + dx, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def seat(name, x, y, w, cn, en):
    mb = MB()
    mb.add(box((x, y, 0.345), (0.46, w * 0.9, 0.05)), 1)          # 滑轨
    mb.add(box((x, y, 0.41), (0.50, w, 0.13)), 0)                 # 坐垫
    mb.add(slanted(x - 0.25, x - 0.13, y - w / 2, y + w / 2, 0.47, 1.03, -0.14), 0)   # 靠背
    mb.add(slanted(x - 0.40, x - 0.31, y - w * 0.28, y + w * 0.28, 1.05, 1.22, -0.02), 0)  # 头枕
    return mb.build(name, ["Seat", "Steel"], parent=in_sys, origin=(x, y, 0.32), coll=IN)


seat("Seat_FL_左前座椅", 0.15, 0.36, 0.50, "左前座椅", "Seat_FL")
seat("Seat_FR_右前座椅", 0.15, -0.36, 0.50, "右前座椅", "Seat_FR")
seat("Seat_Rear_后排座椅", -0.78, 0.0, 1.30, "后排座椅", "Seat_Rear")

# 仪表台
mb = MB()
mb.add(box((0.85, 0, 0.90), (0.26, 1.48, 0.20)), 0)
mb.add(slanted(0.72, 0.98, -0.74, 0.74, 1.00, 1.04, 0.05), 0)
mb.add(box((0.80, 0.36, 1.06), (0.10, 0.32, 0.05)), 1)            # 仪表罩
mb.build("Dashboard_仪表台", ["Interior", "Battery"], parent=in_sys, origin=(0.85, 0, 0.90), coll=IN)

# 中控
mb = MB()
mb.add(box((0.61, 0, 0.46), (0.62, 0.24, 0.28)), 0)
mb.add(slanted(0.78, 0.82, -0.16, 0.16, 0.60, 0.82, -0.05), 1)     # 中控屏
mb.build("CenterConsole_中控", ["Interior", "Battery"], parent=in_sys, origin=(0.61, 0, 0.46), coll=IN)

# 转向柱 (原点 = 方向盘中心, 本地 +Y 沿转向柱方向)
WO = Vector((0.62, 0.36, 0.98))
MID = Vector((1.10, 0.36, 0.62))
RACK = Vector((1.62, 0.36, 0.32))
d1 = (MID - WO).normalized()
X = Vector((0, 1, 0))
Z = X.cross(d1).normalized()
M = Matrix((X, d1, Z)).transposed().to_4x4()
M.translation = WO


def to_local(p):
    return M.inverted() @ Vector(p)


lmid, lrack = to_local(MID), to_local(RACK)
mb = MB()
mb.add(cyl((0, -0.02, 0), (0, 0.60, 0), 0.024, 16), 0)
mb.add(box((0, 0.60, 0), (0.06, 0.06, 0.06)), 0)
mb.add(cyl(lmid, lrack, 0.018, 14), 1)
col = mb.build("SteeringColumn_转向柱", ["Interior", "Steel"], parent=in_sys, origin=WO, coll=IN, local=True)
col.matrix_basis = M

# 方向盘 (转向柱的子物体, 绕本地 Y 轴旋转)
mb = MB()
prof = [(0.18 + 0.016 * math.cos(2 * math.pi * k / 10), 0.016 * math.sin(2 * math.pi * k / 10)) for k in range(10)]
mb.add(lathe_y((0, 0, 0), prof, 36), 0)
mb.add(cyl((0, -0.035, 0), (0, 0.02, 0), 0.05, 20), 1)
for a in (0.0, 2.1, 4.2):
    mb.add(cyl((0.04 * math.cos(a), -0.01, 0.04 * math.sin(a)),
               (0.175 * math.cos(a), -0.005, 0.175 * math.sin(a)), 0.014, 10), 1)
sw = mb.build("SteeringWheel_方向盘", ["Interior", "Steel"], parent=col, origin=WO, coll=IN, local=True)
sw.location = (0, 0, 0)

S = "Interior_内饰系统"
reg("Seat_FL_左前座椅", "左前座椅", "Seat_FL", S, "驾驶座椅, 原点在安装面", (0, 0, 0.28))
reg("Seat_FR_右前座椅", "右前座椅", "Seat_FR", S, "副驾座椅, 原点在安装面", (0, 0, 0.28))
reg("Seat_Rear_后排座椅", "后排座椅", "Seat_Rear", S, "后排座椅, 原点在安装面", (0, 0, 0.28))
reg("Dashboard_仪表台", "仪表台", "Dashboard", S, "仪表台总成", (0.10, 0, 0.30))
reg("CenterConsole_中控", "中控", "CenterConsole", S, "中控台与中控屏", (0, 0, 0.22))
reg("SteeringColumn_转向柱", "转向柱", "SteeringColumn", S, "转向柱+中间轴, 下端接转向机", (0, 0, 0.30))
reg("SteeringWheel_方向盘", "方向盘", "SteeringWheel", S, "方向盘, 绕转向柱轴线旋转", (0, -0.10, 0),
    "rotate", "Y(本地)", "±210 deg", "steer")

dump_registry()
save_blend("stage5_interior")
print("stage5 ok")
