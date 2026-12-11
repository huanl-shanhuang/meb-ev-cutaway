import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy

COLL = "Interior_内饰"

# 材质
mat_seat   = L.make_mat("MAT_STR_Seat",       (0.16, 0.27, 0.50), rough=0.62)
mat_dash   = L.make_mat("MAT_STR_Dashboard",  (0.08, 0.09, 0.10), rough=0.6)
mat_cons   = L.make_mat("MAT_STR_CenterConsole",(0.06,0.065,0.075), rough=0.55)
mat_door   = L.make_mat("MAT_STR_DoorPanel",  (0.13, 0.21, 0.38), rough=0.6)
mat_head   = L.make_mat("MAT_STR_Headliner",   (0.55, 0.56, 0.58), rough=0.8)
mat_carp   = L.make_mat("MAT_STR_Carpet",      (0.10, 0.11, 0.12), rough=0.85)
mat_vent   = L.make_mat("MAT_STR_Vent",        (0.02, 0.02, 0.025), rough=0.5)

# 隐藏旧的整块座椅
for n in ["Seat_FL_左前座椅", "Seat_FR_右前座椅", "Seat_Rear_后排座椅"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

def seat(prefix, x, y, rear=False):
    # 坐垫
    L.box(f"{prefix}_Cushion", (x, y, 0.40), (0.50, 0.50, 0.16), mat_seat, COLL)
    # 靠背（略后仰）
    rot_y = 0.10 if rear else -0.10
    L.box(f"{prefix}_Backrest", (x - 0.17, y, 0.72), (0.16, 0.50, 0.58),
          mat_seat, COLL, rot=(0.0, rot_y, 0.0))
    # 头枕
    L.box(f"{prefix}_Headrest", (x - 0.22, y, 1.06), (0.15, 0.24, 0.16), mat_seat, COLL)

# 前排左右座椅
seat("SeatFL", 0.15,  0.36)
seat("SeatFR", 0.15, -0.36)

# 后排三人长椅：坐垫 + 靠背 + 三个头枕
L.box("SeatRear_Cushion", (-0.78, 0, 0.40), (0.50, 1.30, 0.16), mat_seat, COLL)
L.box("SeatRear_Backrest", (-0.95, 0, 0.72), (0.16, 1.30, 0.58), mat_seat, COLL, rot=(0.0, 0.10, 0.0))
for i, y in enumerate((-0.43, 0.0, 0.43)):
    L.box(f"SeatRear_Headrest_{i+1}", (-0.99, y, 1.06), (0.15, 0.22, 0.16), mat_seat, COLL)

# 仪表台：上盖板 + 两侧出风口
L.box("Dashboard_Pad", (0.90, 0, 1.00), (0.30, 1.46, 0.14), mat_dash, COLL)
for y in (-0.45, 0.45):
    L.box(f"Dashboard_Vent_{'L' if y>0 else 'R'}", (0.74, y, 0.92), (0.04, 0.30, 0.06), mat_vent, COLL)

# 中央通道扶手
L.box("CenterConsole_Armrest", (0.60, 0, 0.72), (0.42, 0.28, 0.10), mat_cons, COLL)
L.box("CenterConsole_Base", (0.62, 0, 0.50), (0.46, 0.26, 0.30), mat_cons, COLL)

# 左右车门内板 + 内拉手
for side, y in (("L", 0.70), ("R", -0.70)):
    L.box(f"DoorPanel_{side}", (-0.35, y, 0.68), (1.95, 0.05, 0.50), mat_door, COLL)
    L.box(f"DoorHandle_{side}", (0.25, y - (0.04 if y > 0 else -0.04), 0.72),
          (0.16, 0.04, 0.05), mat_cons, COLL)

# 顶棚 + 地毯
L.box("Headliner", (0, 0, 1.37), (3.40, 1.45, 0.04), mat_head, COLL)
L.box("Carpet", (0, 0, 0.36), (2.90, 1.45, 0.05), mat_carp, COLL)

print("interior built: seats/dash/console/doors/headliner/carpet")
