import bpy

# 临时：场景里所有网格面片（地面/背景墙/灯具片）渲染隐藏，定位顶部白板
c = bpy.data.collections.get("Scene_场景")
if c:
    for o in c.objects:
        if o.type == 'MESH':
            o.hide_render = True

# 恢复近侧车身件（剖面用半透壳，不用隐藏）
near = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
        "Glass_FR_右前车窗", "Glass_RR_右后车窗",
        "DoorHandle_RF_右前门把手", "DoorHandle_RR_右后门把手", "Mirror_R_右后视镜",
        "DoorHandle_R", "DoorPanel_R"]
for n in near:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(False)

# 车身/玻璃透明度压淡
def tune(name, base, amin, amax, rough, metal):
    m = bpy.data.materials.get(name)
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    mr = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeMapRange'), None)
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if mr:
        mr.inputs['To Min'].default_value = amin
        mr.inputs['To Max'].default_value = amax

tune("MAT_Cutaway_Body",  (0.62, 0.72, 0.86), 0.10, 0.24, 0.30, 0.10)
tune("MAT_Cutaway_Glass", (0.78, 0.84, 0.93), 0.08, 0.16, 0.22, 0.05)
print("diag: scene meshes hidden, body alpha tuned")
