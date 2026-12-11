import bpy
import os
from mathutils import Vector

# ==============================================================================
# V4.1 - PHASE 2: 压低曝光消除过曝 + 退远机位完整收框 + 保存 v4_1 并渲染 1600x900
# ==============================================================================

scene = bpy.context.scene

# 1. 降低曝光与整体灯光能量（彻底解决发白过曝，拉出蓝/铜/橙/绿机械对比）
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    scene.view_settings.view_transform = 'Filmic'
scene.view_settings.exposure = -0.30
scene.view_settings.gamma = 1.0

light_tweaks = {
    "Key_Light": (125.0, (1.0, 0.95, 0.88)),
    "Studio_FrontSoftbox_前补光箱": (110.0, (0.98, 0.99, 1.0)),
    "Studio_Rim_轮廓光": (185.0, (0.80, 0.92, 1.0)),
    "Light_CabinFill": (42.0, (0.95, 0.98, 1.0)),
    "Light_StructBack": (75.0, (0.90, 0.95, 1.0)),
    "Light_StructFill": (35.0, (1.0, 1.0, 1.0)),
    "Studio_Fill_内部补光": (45.0, (1.0, 0.98, 0.95)),
    "Fill_Light": (35.0, (0.92, 0.96, 1.0)),
    "Bounce_Light": (28.0, (1.0, 0.99, 0.97)),
    "Rim_Light": (60.0, (0.92, 0.97, 1.0)),
}
for lname, (energy, color) in light_tweaks.items():
    lobj = bpy.data.objects.get(lname)
    if lobj and lobj.type == 'LIGHT':
        lobj.data.energy = energy
        lobj.data.color = color

# 2. 微调 Cam_Structure_LowRight 稍微后退，确保整车四轮、前后杠与地面完整入画不裁边
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam:
    cam.location = Vector((4.35, -4.10, 2.38))
    target = Vector((0.05, 0.0, 0.58))
    direction = target - cam.location
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 45.0
    scene.camera = cam

bpy.context.view_layer.update()

# 3. 渲染输出 1600x900 校验图并另存 v4_1 工程
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transparent_max_bounces = 12

blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
v41_path = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v4_1.blend")
preview_path = os.path.join(blend_dir, "MEB_EV_v4_1_preview.png")

bpy.ops.wm.save_as_mainfile(filepath=v41_path)
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
print(f"[V4.1 PHASE 2 DONE] 已保存 {v41_path} 并渲染 1600x900 校验图 {preview_path}")