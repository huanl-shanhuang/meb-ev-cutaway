import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy

CH = "Chassis_底盘"
BT = "Battery_电池"

mat_steel = L.make_mat("MAT_STR_ChassisRail", (0.30, 0.31, 0.33), rough=0.45, metal=0.7)
mat_tray  = L.make_mat("MAT_STR_TrayCyan",    (0.05, 0.50, 0.50), rough=0.50, metal=0.3)
mat_cell  = L.make_mat("MAT_STR_CellTop",     (0.05, 0.22, 0.48), rough=0.5, metal=0.3)

# 隐藏旧的整块副车架/地板板件（换成梁式结构）
for n in ["Subframe_Front_前副车架", "Subframe_Rear_后副车架"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

# 左右纵梁（门槛梁）
for side, y in (("L", 0.74), ("R", -0.74)):
    L.box(f"SillRail_{side}", (0, y, 0.30), (3.50, 0.08, 0.14), mat_steel, CH)

# 四根横梁
for i, x in enumerate((-1.35, -0.45, 0.45, 1.35)):
    L.box(f"CrossMember_{i+1}", (x, 0, 0.28), (0.08, 1.48, 0.10), mat_steel, CH)

# 电池托盘侧梁（青色）
for side, y in (("L", 0.62), ("R", -0.62)):
    L.box(f"BatteryTray_{side}", (0.04, y, 0.20), (2.04, 0.06, 0.16), mat_tray, BT)

# 前/后副车架纵梁
for x, tag in ((1.40, "Front"), (-1.39, "Rear")):
    for side, y in (("L", 0.30), ("R", -0.30)):
        L.box(f"Subframe{tag}_Rail_{side}", (x, y, 0.26), (0.73, 0.08, 0.10), mat_steel, CH)
    L.box(f"Subframe{tag}_Cross", (x, 0, 0.26), (0.08, 0.66, 0.10), mat_steel, CH)

# 每个模组顶部 2×2 电芯小盖
mod_x = [0.865, 0.535, 0.205, -0.125, -0.455, -0.785]
for xi, x in enumerate(mod_x):
    for side, y in (("L", 0.36), ("R", -0.36)):
        for dx in (-0.065, 0.065):
            for dy in (-0.135, 0.135):
                L.box(f"Cell_{xi+1}{side}_{dx:+.2f}_{dy:+.2f}",
                      (x + dx, y + dy, 0.275), (0.11, 0.27, 0.03), mat_cell, BT)

print("chassis rails / tray / cells built")
