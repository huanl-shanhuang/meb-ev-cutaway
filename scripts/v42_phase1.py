import bpy
import math
from mathutils import Vector

# ==============================================================================
# V4.2 - PHASE 1: 修复前脸泡泡/右后遮挡 + 消除引擎盖浮空银蘑菇 + 修复右侧刹车盘穿出轮毂Bug + 座椅贴合优化
# 严格锁死坐标系 (+X车头, +Y左侧, +Z向上), 强制锚定 frame=1
# ==============================================================================

scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()

# 1. 创建极清幽灵轮廓材质 (正面仅 1.5% 雾度, 边缘 22% 轮廓线 —— 彻底消除前脸“透明泡泡”并透出后三电)
def get_or_create_ultra_ghost_mat(name="MAT_V42_UltraGhost"):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = 'BLENDED'
    except Exception:
        pass
    try:
        mat.blend_method = 'BLEND'
    except Exception:
        pass

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.35, 0.52, 0.75, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.25
    bsdf.inputs['Roughness'].default_value = 0.12
    if 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = (0.50, 0.72, 0.95, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 0.10

    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.20

    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.015
    mr.inputs['To Max'].default_value = 0.24

    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return mat

mat_ghost = get_or_create_ultra_ghost_mat()

# 将前脸泡泡件与面向镜头的右前后翼子板换为极清幽灵轮廓材质 (保留整车轮廓, 彻底清空前舱和后三电视线)
ghost_targets = [
    "Hood_引擎盖",
    "Bumper_Front_前保险杠",
    "Grille_Front_前格栅",
    "Intake_Center_前下进气口",
    "Intake_L_左前进气口",
    "Intake_R_右前进气口",
    "Lip_Front_前唇",
    "Fender_FR_右前翼子板",
    "Fender_RR_右后翼子板",
]
ghost_applied = 0
for oname in ghost_targets:
    obj = bpy.data.objects.get(oname)
    if obj and obj.type == 'MESH':
        obj.data.materials.clear()
        obj.data.materials.append(mat_ghost)
        ghost_applied += 1

# 压低日行灯/大灯自发光, 避免透明车头上出现刺眼白条抢戏
for mname, emit_val in [("MAT_DRL_日行灯", 0.22), ("MAT_HeadlightLED_大灯灯带", 0.8)]:
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf and 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Strength'].default_value = emit_val

# 2. 消除穿出引擎盖的两个浮空“银蘑菇” (StrutTopMount 原Z=1.03, BIW塔顶环原Z=0.9625, 弹簧顶实际在Z=0.838)
for name, y_val in [("StrutTopMount_L", 0.56), ("StrutTopMount_R", -0.56)]:
    obj = bpy.data.objects.get(name)
    if obj:
        obj.location = Vector((1.383, y_val, 0.835))

for name, y_val in [("OPT_Front_BIW_TowerRing_+0.56", 0.56), ("OPT_Front_BIW_TowerRing_-0.56", -0.56)]:
    obj = bpy.data.objects.get(name)
    if obj:
        obj.location = Vector((1.383, y_val, 0.815))

# 同步微降前舱 BIW 纵梁与横梁并改为深枪灰结构钢, 贴合机舱不浮空
biw_adjust = {
    "OPT_Front_BIW_UpperRail_+0.56": ((1.32,  0.56, 0.77), (0.0, 0.16, 0.0), (1.0, 0.72, 0.72)),
    "OPT_Front_BIW_UpperRail_-0.56": ((1.32, -0.56, 0.77), (0.0, 0.16, 0.0), (1.0, 0.72, 0.72)),
    "OPT_Front_BIW_FrontHeader":     ((1.73,  0.0,  0.69), (0.0, 0.0,  0.0), (0.85, 1.0, 0.75)),
    "OPT_Front_BIW_CowlBeam":        ((0.92,  0.0,  0.84), (0.0, 0.0,  0.0), (0.85, 1.0, 0.75)),
}
for name, (loc, rot, scl) in biw_adjust.items():
    obj = bpy.data.objects.get(name)
    if obj:
        obj.location = Vector(loc)
        obj.rotation_euler = rot
        obj.scale = Vector(scl)

mat_biw = bpy.data.materials.get("MAT_OPT_BIW_Frame")
if mat_biw and mat_biw.use_nodes:
    bsdf = next((n for n in mat_biw.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.20, 0.23, 0.27, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.85
        bsdf.inputs['Roughness'].default_value = 0.34

# 3. 修复右侧刹车盘/卡钳镜像偏移 Bug (原世界Y=-0.8035/-0.784 穿出轮毂外侧, 修正为对称的 -0.6465/-0.666 露出五辐合金轮毂!)
def shift_obj_y_idempotent(obj_name, target_world_y_threshold, delta_y):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return False
    bpy.context.view_layer.update()
    # 用包围盒世界中心Y做幂等判断, 避免重复偏移
    bbox_world = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    cy = sum(v.y for v in bbox_world) / 8.0
    if cy < target_world_y_threshold:
        obj.location.y += delta_y
        # 若该对象自身有 location.y 动画曲线则同步平移, 不破坏动画
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                if fc.data_path == "location" and fc.array_index == 1:
                    for kp in fc.keyframe_points:
                        kp.co.y += delta_y
                        kp.handle_left.y += delta_y
                        kp.handle_right.y += delta_y
        return True
    return False

brake_fixed = 0
for bname, thresh, dy in [
    ("BrakeDisc_FR_右前制动盘", -0.74, 0.157),
    ("BrakeDisc_RR_右后制动盘", -0.74, 0.157),
    ("BrakeCaliper_FR_右前制动卡钳", -0.73, 0.118),
    ("BrakeCaliper_RR_右后制动卡钳", -0.73, 0.118),
]:
    if shift_obj_y_idempotent(bname, thresh, dy):
        brake_fixed += 1

# 同步修正右侧 20 颗刹车盘螺栓的 Y 坐标 (-0.775 -> -0.675, 与左侧 +0.675 对称)
for obj in bpy.data.objects:
    if obj.name.startswith("OPT_V4_BrakeBolt_FR_") or obj.name.startswith("OPT_V4_BrakeBolt_RR_"):
        if obj.location.y < -0.72:
            obj.location.y = -0.675

# 4. 座椅微调: 增加自然靠背后倾角(-15度)与坐垫贴合, 压实哑光织物感告别蓝塑料感
for side, y_pos in [("FL", 0.36), ("FR", -0.36)]:
    br = bpy.data.objects.get(f"Seat{side}_Backrest")
    if br:
        br.location = Vector((-0.075, y_pos, 0.725))
        br.rotation_euler = (0.0, -0.25, 0.0)
    hr = bpy.data.objects.get(f"Seat{side}_Headrest")
    if hr:
        hr.location = Vector((-0.155, y_pos, 1.075))
    for obj in bpy.data.objects:
        if obj.name.startswith(f"OPT_Seat_{side}_Post_"):
            obj.location.x = -0.140

br_rear = bpy.data.objects.get("SeatRear_Backrest")
if br_rear:
    br_rear.location = Vector((-1.005, 0.0, 0.725))
    br_rear.rotation_euler = (0.0, -0.22, 0.0)
for idx in (1, 2, 3):
    hr = bpy.data.objects.get(f"SeatRear_Headrest_{idx}")
    if hr:
        hr.location.x = -1.070
for obj in bpy.data.objects:
    if obj.name.startswith("OPT_Seat_Rear_Post_"):
        obj.location.x = -1.055

for mname, col_val in [("MAT_STR_Seat", (0.09, 0.17, 0.33, 1.0)), ("MAT_STR_SeatBack", (0.07, 0.13, 0.26, 1.0))]:
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = col_val
            bsdf.inputs['Roughness'].default_value = 0.85
            if 'Specular IOR Level' in bsdf.inputs:
                bsdf.inputs['Specular IOR Level'].default_value = 0.18

bpy.context.view_layer.update()
print(f"[V4.2 PHASE 1 DONE] 前脸/右翼子板幽灵去泡({ghost_applied}件)、塔顶蘑菇归位、右侧刹车对称修复({brake_fixed}件)、座椅自然贴合完成。")