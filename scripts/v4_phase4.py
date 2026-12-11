import bpy
import os

# ==============================================================================
# V4 - PHASE 4: 工程级影棚布光重构 + AgX高对比色彩管理 + 保存 v4 并渲染 1600x900 校验图
# ==============================================================================

scene = bpy.context.scene

# 1. 升级色彩管理: Standard -> AgX (防止金属高光和橙色线束发灰过曝)
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = 0.25
scene.view_settings.gamma = 1.0

# 2. 地面材质微调: 柔和深灰反光影棚地面 (增强机械倒影层次)
mat_floor = bpy.data.materials.get("MAT_StudioFloor")
if mat_floor and mat_floor.use_nodes:
    bsdf = next((n for n in mat_floor.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.045, 0.050, 0.058, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.34
        bsdf.inputs['Metallic'].default_value = 0.15

# 3. 压暗杂乱补光, 强化顶部暖主光 + 冷轮廓光 (对齐目标图立体金属光影)
light_tweaks = {
    "Key_Light": (240.0, (1.0, 0.95, 0.88)),              # 顶部暖主光
    "Studio_FrontSoftbox_前补光箱": (220.0, (0.98, 0.99, 1.0)),
    "Studio_Rim_轮廓光": (300.0, (0.82, 0.92, 1.0)),      # 冷蓝边缘轮廓光
    "Light_CabinFill": (95.0, (0.96, 0.98, 1.0)),         # 座舱与电池舱内部补光
    "Light_StructBack": (120.0, (0.90, 0.95, 1.0)),
    "Light_StructFill": (60.0, (1.0, 1.0, 1.0)),
    "Studio_Fill_内部补光": (80.0, (1.0, 0.98, 0.95)),
}
for lname, (energy, color) in light_tweaks.items():
    lobj = bpy.data.objects.get(lname)
    if lobj and lobj.type == 'LIGHT':
        lobj.data.energy = energy
        lobj.data.color = color

# 4. 锁定激活相机 Cam_Structure_LowRight 并升级渲染参数
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam:
    scene.camera = cam

bpy.context.view_layer.update()

scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transparent_max_bounces = 12  # 关键: 多层透明外壳+玻璃+电池罩必须提高透明反弹次数防止黑斑!

blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
v4_path = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v4.blend")
preview_path = os.path.join(blend_dir, "MEB_EV_v4_preview.png")

bpy.ops.wm.save_as_mainfile(filepath=v4_path)
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
print(f"[V4 PHASE 4 DONE] 已保存 {v4_path} 并渲染 1600x900 校验图 {preview_path}")