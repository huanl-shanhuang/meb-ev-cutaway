# -*- coding: utf-8 -*-
"""阶段2: 底盘系统 + 电池系统"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

CH = "Chassis_底盘"
BT = "Battery_电池"
NAMES = ["Subframe_Front_前副车架", "Subframe_Rear_后副车架", "Floor_地板",
         "BatteryPack_电池包", "BatteryPlate_电池底板"] + ["Module_%02d_电池模组%02d" % (i, i) for i in range(1, 13)]
remove_objs(NAMES)

ch_sys = bpy.data.objects["Chassis_底盘系统"]
bt_sys = bpy.data.objects["BatterySystem_电池系统"]

# ---- 前副车架 ----
mb = MB()
for sy in (1, -1):
    mb.add(box((1.40, sy * 0.36, 0.26), (0.72, 0.07, 0.08)))
    mb.add(cyl((1.08, sy * 0.36, 0.28), (1.08, sy * 0.36, 0.34), 0.045, 16))
    mb.add(cyl((1.72, sy * 0.36, 0.28), (1.72, sy * 0.36, 0.34), 0.045, 16))
mb.add(box((1.72, 0, 0.26), (0.07, 0.72, 0.08)))
mb.add(box((1.08, 0, 0.26), (0.07, 0.72, 0.08)))
mb.add(box((1.40, 0, 0.24), (0.06, 0.72, 0.06)))
sf_f = mb.build("Subframe_Front_前副车架", ["Cast"], parent=ch_sys, origin=(1.40, 0, 0.26), coll=CH)

# ---- 后副车架 ----
mb = MB()
for sy in (1, -1):
    mb.add(box((-1.39, sy * 0.42, 0.27), (0.74, 0.07, 0.08)))
    mb.add(cyl((-1.05, sy * 0.42, 0.29), (-1.05, sy * 0.42, 0.35), 0.045, 16))
    mb.add(cyl((-1.73, sy * 0.42, 0.29), (-1.73, sy * 0.42, 0.35), 0.045, 16))
mb.add(box((-1.73, 0, 0.27), (0.07, 0.84, 0.08)))
mb.add(box((-1.05, 0, 0.27), (0.07, 0.84, 0.08)))
mb.add(box((-1.39, 0, 0.23), (0.06, 0.84, 0.06)))
sf_r = mb.build("Subframe_Rear_后副车架", ["Cast"], parent=ch_sys, origin=(-1.39, 0, 0.27), coll=CH)

# ---- 地板 (含前脚坑 + 后部抬高地板) ----
mb = MB()
mb.add(box((0.135, 0, 0.31), (2.23, 1.60, 0.02)))          # 主地板 x: -0.98 ~ 1.25
mb.add(box((-1.57, 0, 0.79), (0.76, 1.40, 0.02)))          # 后部抬高地板 x: -1.95 ~ -1.19
mb.add(box((-1.19, 0, 0.55), (0.02, 1.40, 0.46)))          # 立面封板
floor = mb.build("Floor_地板", ["Floor"], parent=ch_sys, origin=(0.135, 0, 0.31), coll=CH)

# ---- 电池包外壳 (开口托盘) + 高低压接口 ----
cx = (PACK_X0 + PACK_X1) / 2.0
cl = PACK_X1 - PACK_X0
mb = MB()
mb.add(box_open_top((cx, 0, (PACK_Z0 + PACK_Z1) / 2.0), (cl, PACK_HW * 2, PACK_Z1 - PACK_Z0)))
mb.add(box((PACK_X0 - 0.02, 0, 0.24), (0.04, 0.14, 0.08)))   # 后端高压接口
mb.add(box((PACK_X1 + 0.02, 0, 0.24), (0.04, 0.14, 0.08)))   # 前端接口
pack = mb.build("BatteryPack_电池包", ["BatteryShell"], parent=bt_sys, origin=(cx, 0, 0.23), coll=BT)
mod = pack.modifiers.new("Solid", 'SOLIDIFY')
mod.thickness = 0.015
mod.offset = -1.0
apply_mods(pack)

# ---- 电池底板 ----
plate = make_obj("BatteryPlate_电池底板",
                 *box((cx, 0, PACK_Z0 - 0.012), (cl + 0.04, PACK_HW * 2 + 0.04, 0.024)),
                 mats=["Battery"], parent=bt_sys, origin=(cx, 0, PACK_Z0 - 0.012), coll=BT)

# ---- 12 个电池模组 (2 排 x 6) ----
mods = []
x_front = PACK_X1 - 0.015
for row, sy in ((1, 1), (2, -1)):
    for k in range(6):
        idx = (row - 1) * 6 + k + 1
        mx = x_front - MOD_L / 2.0 - k * MOD_PITCH
        nm = "Module_%02d_电池模组%02d" % (idx, idx)
        mb = MB()
        mb.add(box((mx, sy * MOD_Y, MOD_Z0 + MOD_H / 2.0), (MOD_L, MOD_W, MOD_H)), 0)
        mb.add(box((mx, sy * MOD_Y, MOD_Z0 + MOD_H + 0.006), (MOD_L * 0.8, 0.06, 0.012)), 1)   # 汇流排
        ob = mb.build(nm, ["Module", "Copper"], parent=bt_sys,
                      origin=(mx, sy * MOD_Y, MOD_Z0 + MOD_H / 2.0), coll=BT)
        mods.append(ob)

# ---------------- parts.json ----------------
S1, S2 = "Chassis_底盘系统", "BatterySystem_电池系统"
reg("Subframe_Front_前副车架", "前副车架", "Subframe_Front", S1, "前副车架, 承载前悬架/转向机/前电驱", (0.45, 0, -0.20))
reg("Subframe_Rear_后副车架", "后副车架", "Subframe_Rear", S1, "后副车架, 承载后多连杆悬架与后电驱", (-0.45, 0, -0.20))
reg("Floor_地板", "地板", "Floor", S1, "地板(半透明便于观察电池包), 含后部抬高地板", (0, 0, 0.12))
reg("BatteryPack_电池包", "电池包", "BatteryPack", S2, "地板一体式动力电池包外壳(开口托盘), 尺寸按俯视图比例", (0, 0, -0.55))
reg("BatteryPlate_电池底板", "电池底板", "BatteryPlate", S2, "电池包底部护板", (0, 0, -0.72))
for i, ob in enumerate(mods, 1):
    reg(ob.name, "电池模组%02d" % i, "Module_%02d" % i, S2,
        "电池模组 (2排x6, 按俯视图排列)", (0, 0, -0.32))

dump_registry()
save_blend("stage2_chassis_battery")
print("stage2 ok | modules:", len(mods))
