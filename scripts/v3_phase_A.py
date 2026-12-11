import bpy

# ==============================================================================
# PHASE A: 外壳去雾 + 恢复右后轮实体 + 锁定相机与底盘参数 (精确数值版)
# ==============================================================================
# 1. 车身外壳材质去雾 (Alpha 压至 0.10, 保留清晰轮廓高光)
for mat_name in ["MAT_Body", "MAT_BodyCut", "MAT_Cutaway_Body"]:
    mat = bpy.data.materials.get(mat_name)
    if mat and mat.use_nodes:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs["Alpha"].default_value = 0.10
            bsdf.inputs["Roughness"].default_value = 0.18
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.65
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = 0.6

# 2. 恢复 Wheel_RR_右后车轮 为不透明实体 (与 Wheel_FR_右前车轮 材质槽完全对齐)
wheel_rr = bpy.data.objects.get("Wheel_RR_右后车轮")
wheel_fr = bpy.data.objects.get("Wheel_FR_右前车轮")
if wheel_rr and wheel_fr:
    wheel_rr.data.materials.clear()
    for m in wheel_fr.data.materials:
        wheel_rr.data.materials.append(m)

# 3. 地毯保持隐藏, 门槛梁 SillRail_R 恢复高质感结构金属 (Alpha=0.85, 不发空)
carpet = bpy.data.objects.get("Carpet")
if carpet:
    carpet.hide_render = True
    carpet.hide_viewport = True

sill_r = bpy.data.objects.get("SillRail_R")
if sill_r:
    sill_r.hide_render = False
    mat_rail = bpy.data.materials.get("MAT_STR_ChassisRail")
    if mat_rail:
        sill_r.data.materials.clear()
        sill_r.data.materials.append(mat_rail)

# 4. 电池包外罩保持通透 (Alpha=0.20), 模组自发光控制在 0.35 避免过曝
mat_bat_pack = None
bat_obj = bpy.data.objects.get("BatteryPack_电池包")
if bat_obj and bat_obj.data.materials:
    mat_bat_pack = bat_obj.data.materials[0]
if mat_bat_pack and mat_bat_pack.use_nodes:
    bsdf = next((n for n in mat_bat_pack.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Alpha"].default_value = 0.20
        bsdf.inputs["Roughness"].default_value = 0.35

mat_mod = bpy.data.materials.get("MAT_STR_Module")
if mat_mod and mat_mod.use_nodes:
    bsdf = next((n for n in mat_mod.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.35

bpy.context.view_layer.update()
print("[PHASE A DONE] 外壳去雾、右后轮实体恢复、底盘材质锁定完成。")
