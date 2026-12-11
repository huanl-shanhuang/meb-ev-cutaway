import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy

FA = "FrontAxle_前轴"
RA = "RearAxle_后轴"

# 调色板：摆臂黄 / 弹簧绿 / 转向节银 / 卡钳红 / 盘深灰 / 半轴钢 / 拉杆银 / 转向机金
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

YELLOW = (0.88, 0.70, 0.14)
GREEN  = (0.18, 0.62, 0.22)
SILVER = (0.42, 0.44, 0.47)
RED    = (0.72, 0.14, 0.12)
DISC   = (0.20, 0.21, 0.22)
STEEL  = (0.50, 0.51, 0.53)
RACK   = (0.80, 0.60, 0.12)

for n in ["MAT_STR_LowerArm", "MAT_STR_RearLowerLink", "MAT_STR_RearUpperLink",
          "MAT_STR_RearTrailingArm", "MAT_STR_RearToeLink"]:
    set_mat(n, YELLOW, 0.45, 0.6)
for n in ["MAT_STR_Spring", "MAT_STR_RearSpring"]:
    set_mat(n, GREEN, 0.4, 0.2, emission=GREEN, es=0.25)
for n in ["MAT_STR_Knuckle", "MAT_STR_RearKnuckle"]:
    set_mat(n, SILVER, 0.4, 0.7)
set_mat("MAT_STR_BrakeCaliper", RED, 0.35, 0.3)
set_mat("MAT_STR_BrakeDisc", DISC, 0.42, 0.85)
set_mat("MAT_STR_HalfShaft", STEEL, 0.35, 0.8)
set_mat("MAT_STR_TieRod", STEEL, 0.35, 0.8)
set_mat("MAT_STR_SteeringRack", RACK, 0.32, 0.8)

# 前减震顶胶座
for side, y in (("L", 0.55), ("R", -0.55)):
    L.cyl(f"StrutTopMount_{side}", (1.383, y, 1.03), 0.06, 0.04, SILVER and bpy.data.materials.get("MAT_STR_Knuckle"), FA)

# 前半轴（装饰件，对称后轮）
for side, y in (("L", 0.51), ("R", -0.51)):
    L.cyl(f"HalfShaft_F{side}", (1.383, y, 0.34), 0.035, 0.42,
          bpy.data.materials["MAT_STR_HalfShaft"], FA, rot=(1.5708, 0, 0))

# 前转向节球头小圆柱
for side, y in (("L", 0.725), ("R", -0.725)):
    L.cyl(f"KnuckleBall_{side}", (1.383, y, 0.30), 0.045, 0.08,
          bpy.data.materials["MAT_STR_Knuckle"], FA)

print("suspension recolored + mounts / half shafts added")
