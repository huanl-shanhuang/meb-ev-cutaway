import sys, math
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy

FA = "FrontAxle_前轴"
DR = "Drive_三电"

# 材质（沿用三电配色）
motor_mat = bpy.data.materials["MAT_STR_Motor"]
copper    = bpy.data.materials["MAT_Copper"]
red_mat   = bpy.data.materials["MAT_STR_Reducer"]
hv_mat    = bpy.data.materials["MAT_STR_HV"]
cool_mat  = bpy.data.materials["MAT_STR_Cooling"]

# —— 前舱电驱总成（对应参考图前轮之间的银色电机+铜定子+减速器）——
# 电机壳体（横向圆柱，轴线 Y）
L.cyl("MotorF_Housing", (1.35, 0.0, 0.46), 0.16, 0.42, motor_mat, FA, rot=(1.5708, 0, 0))
# 定子铜环（朝相机 -Y 侧）
L.cyl("MotorF_StatorRing", (1.35, -0.21, 0.46), 0.13, 0.05, copper, FA, rot=(1.5708, 0, 0))
# 定子线圈段
for i in range(8):
    a = i * math.pi / 4
    L.box(f"MotorF_Coil_{i+1}",
          (1.35 + 0.12 * math.cos(a), -0.245, 0.46 + 0.12 * math.sin(a)),
          (0.04, 0.03, 0.04), copper, FA, rot=(0.0, a, 0.0))
# 散热筋
for i in range(6):
    a = i * math.pi / 3
    L.box(f"MotorF_Fin_{i+1}",
          (1.35 + 0.175 * math.cos(a), 0.0, 0.46 + 0.175 * math.sin(a)),
          (0.03, 0.18, 0.02), motor_mat, FA, rot=(0.0, a, 0.0))
# 减速器钟壳
L.cyl("ReducerF_Housing", (1.35, 0.27, 0.40), 0.12, 0.16, red_mat, FA, rot=(1.5708, 0, 0))

# 高压线束：电池包 → 前电机，两段橙色环路
L.tube("HV_Front_1", [(0.55, -0.58, 0.28), (0.95, -0.58, 0.34), (1.28, -0.28, 0.45)], 0.022, hv_mat, DR)
L.tube("HV_Front_2", [(1.35, -0.15, 0.58), (1.10, -0.50, 0.46), (0.80, -0.56, 0.33)], 0.020, hv_mat, DR)
# 冷却管：前舱 → 电池侧梁
L.tube("Cooling_FrontBay", [(1.35, 0.30, 0.32), (0.60, 0.58, 0.26), (-0.30, 0.58, 0.24)], 0.016, cool_mat, DR)

# —— 座椅靠背稍深一档，拉开坐垫/靠背层次 ——
seat_back = L.make_mat("MAT_STR_SeatBack", (0.12, 0.22, 0.40), rough=0.62)
for n in ["SeatFL_Backrest", "SeatFR_Backrest", "SeatRear_Backrest"]:
    o = bpy.data.objects.get(n)
    if o:
        o.data.materials.clear()
        o.data.materials.append(seat_back)

print("front drive bay + seat layers built")
