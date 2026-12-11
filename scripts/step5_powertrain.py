import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy

DR = "Drive_三电"

def set_mat(name, base, rough, metal, emission=None, es=0.0):
    m = bpy.data.materials.get(name)
    if not m:
        return
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (*base, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metal
        if emission:
            bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
            bsdf.inputs['Emission Strength'].default_value = es

# 旧的线束/冷却大盒体隐藏
for n in ["HV_Harness_高压线束", "Cooling_Pipe_冷却管路"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

# 电机/减速器/控制器配色
set_mat("MAT_STR_Motor",          (0.55, 0.57, 0.60), 0.35, 0.8)
set_mat("MAT_STR_Reducer",        (0.25, 0.26, 0.28), 0.5, 0.7)
set_mat("MAT_STR_MotorController",(0.18, 0.20, 0.22), 0.5, 0.5)
set_mat("MAT_STR_HV",             (0.95, 0.42, 0.06), 0.45, 0.0, emission=(0.95,0.42,0.06), es=0.25)
set_mat("MAT_STR_Cooling",        (0.10, 0.55, 0.60), 0.4, 0.2, emission=(0.10,0.55,0.60), es=0.2)

copper = bpy.data.materials["MAT_Copper"]
motor_mat = bpy.data.materials["MAT_STR_Motor"]
red_mat   = bpy.data.materials["MAT_STR_Reducer"]
ctrl_mat  = bpy.data.materials["MAT_STR_MotorController"]
hv_mat    = bpy.data.materials["MAT_STR_HV"]
cool_mat  = bpy.data.materials["MAT_STR_Cooling"]

# 电机定子铜环（朝相机一侧）+ 线圈段
L.cyl("Motor_StatorRing", (-1.40, -0.03, 0.52), 0.145, 0.06, copper, DR, rot=(1.5708, 0, 0))
for i in range(8):
    a = i * 3.14159265 / 4
    L.box(f"Motor_Coil_{i+1}",
          (-1.40 + 0.13 * __import__('math').cos(a), -0.075, 0.52 + 0.13 * __import__('math').sin(a)),
          (0.04, 0.03, 0.04), copper, DR, rot=(0.0, a, 0.0))

# 电机壳体散热筋
for i in range(6):
    a = i * 3.14159265 / 3
    L.box(f"Motor_Fin_{i+1}",
          (-1.40 + 0.165 * __import__('math').cos(a), 0.23, 0.52 + 0.165 * __import__('math').sin(a)),
          (0.03, 0.18, 0.02), motor_mat, DR, rot=(0.0, a, 0.0))

# 减速器壳体（钟形壳）
L.cyl("Reducer_Housing", (-1.40, -0.06, 0.44), 0.13, 0.20, red_mat, DR, rot=(1.5708, 0, 0))

# 控制器高压端子
for i, y in enumerate((-0.14, 0.02)):
    L.box(f"Controller_Terminal_{i+1}", (-1.43, y, 0.77), (0.06, 0.05, 0.05), hv_mat, DR)

# 高压线束管路（橙）
L.tube("HV_CtrlMotor", [(-1.43, -0.06, 0.75), (-1.40, 0.10, 0.70), (-1.40, 0.23, 0.62)], 0.022, hv_mat, DR)
L.tube("HV_CtrlPack",  [(-1.43, -0.06, 0.66), (-1.20, -0.55, 0.40), (-0.80, -0.60, 0.28)], 0.022, hv_mat, DR)
L.tube("HV_MotorRear", [(-1.40, 0.23, 0.50), (-1.60, 0.55, 0.40), (-1.70, 0.70, 0.36)], 0.022, hv_mat, DR)
L.tube("HV_PackFront", [(-0.20, -0.60, 0.26), (0.60, -0.62, 0.26), (1.20, -0.55, 0.30)], 0.02, hv_mat, DR)

# 冷却管路（青蓝），左右沿电池侧梁
for side, y in (("L", 0.62), ("R", -0.62)):
    L.tube(f"Cooling_Side_{side}", [(0.86, y, 0.24), (-0.78, y, 0.24)], 0.016, cool_mat, DR)
    L.tube(f"Cooling_Front_{side}", [(1.20, y * 0.8, 0.26), (1.60, y * 0.6, 0.30)], 0.016, cool_mat, DR)

print("powertrain: stator/fin/reducer/terminals/HV tubes/cooling tubes built")
