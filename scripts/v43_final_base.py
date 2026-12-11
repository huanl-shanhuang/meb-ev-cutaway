import bpy
import os

# ==============================================================================
# V4.3 FINAL: 五辐轮毂金属对比提亮 + 右侧低位补光 + 2560x1440 终版底图渲染
# 目标工程: MEB_EV_Structure_cutaway_v4_3.blend (严格锁定 frame=1)
# ==============================================================================

scene = bpy.context.scene
scene.frame_set(1)

# 1. 拉出五辐轮毂切削面与暗腔对比（不加假自发光，保留真实金属质感）
rim_tweaks = {
    "MAT_RimMachined_轮毂切削面": ((0.84, 0.86, 0.90, 1.0), 0.78, 0.24),
    "MAT_Rim":                    ((0.58, 0.61, 0.65, 1.0), 0.75, 0.30),
    "MAT_RimDark_轮毂暗面":        ((0.06, 0.07, 0.08, 1.0), 0.60, 0.48),
}
for mname, (col, met, rgh) in rim_tweaks.items():
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = col
            bsdf.inputs['Metallic'].default_value = met
            bsdf.inputs['Roughness'].default_value = rgh

# 2. 加强右侧低位补光 Light_StructFill (35W -> 115W)，点亮右前/右后五辐轮辐
l_fill = bpy.data.objects.get("Light_StructFill")
if l_fill and l_fill.type == 'LIGHT':
    l_fill.data.energy = 115.0
    l_fill.data.color = (0.94, 0.97, 1.0)
    if hasattr(l_fill, "visible_glossy"):
        l_fill.visible_glossy = True

# 3. 锁定装配帧与激活相机，输出 2560x1440 / 160 采样终版底图
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam:
    scene.camera = cam
bpy.context.view_layer.update()

scene.render.engine = 'CYCLES'
scene.render.resolution_x = 2560
scene.render.resolution_y = 1440
scene.render.resolution_percentage = 100
scene.cycles.samples = 160
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transparent_max_bounces = 12

blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
final_blend = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v4_3_final.blend")
final_base_png = os.path.join(blend_dir, "MEB_EV_v4_3_base_2560x1440.png")

bpy.ops.wm.save_as_mainfile(filepath=final_blend)
scene.render.filepath = final_base_png
bpy.ops.render.render(write_still=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=final_blend)
print(f"[FINAL BASE DONE] 已保存 {final_blend} 并输出终版底图 {final_base_png}")