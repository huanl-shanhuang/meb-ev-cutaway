import bpy
import os
from mathutils import Vector

# ==============================================================================
# V4.2 - PHASE 2: 打通电池电芯俯视可见性 + 门槛梁半透 + 电池舱补光 + 锁定frame=1出图校验
# ==============================================================================

scene = bpy.context.scene
scene.frame_set(1)

# 1. 右侧门槛梁 SillRail_R 改为 28% 半透冷灰金属, 让青色电池托盘与蓝/铜电芯阵列从侧上方清晰露出
sill_r = bpy.data.objects.get("SillRail_R")
if sill_r:
    mat_sill_xray = bpy.data.materials.get("MAT_V42_SillR_XRay")
    if not mat_sill_xray:
        mat_sill_xray = bpy.data.materials.new("MAT_V42_SillR_XRay")
    mat_sill_xray.use_nodes = True
    try:
        mat_sill_xray.surface_render_method = 'BLENDED'
    except Exception:
        pass
    nt = mat_sill_xray.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.32, 0.36, 0.42, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.75
    bsdf.inputs['Roughness'].default_value = 0.30
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs['Fac'].default_value = 0.28
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    sill_r.data.materials.clear()
    sill_r.data.materials.append(mat_sill_xray)

# 2. 电池包外罩极清化 + 提亮 48 颗电芯顶盖与 4 条铜排汇流条的金属对比度
mat_bp = bpy.data.materials.get("MAT_STR_BatteryPack_XRay")
if mat_bp and mat_bp.use_nodes:
    nt = mat_bp.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.20, 0.35, 0.52, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.5
    bsdf.inputs['Roughness'].default_value = 0.20
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.12
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['To Min'].default_value = 0.02
    mr.inputs['To Max'].default_value = 0.24
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

mat_cell = bpy.data.materials.get("MAT_STR_CellTop")
if mat_cell and mat_cell.use_nodes:
    bsdf = next((n for n in mat_cell.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.08, 0.42, 0.82, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.55
        bsdf.inputs['Roughness'].default_value = 0.28
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = (0.08, 0.38, 0.78, 1.0)
            bsdf.inputs['Emission Strength'].default_value = 0.14

# 3. 增补一盏专照底盘电池舱的柔和顶灯 (幂等清理后创建, 不影响整车曝光)
for obj in list(bpy.data.objects):
    if obj.name == "OPT_V42_BatteryBayLight":
        bpy.data.objects.remove(obj, do_unlink=True)

ld = bpy.data.lights.new("OPT_V42_BatteryBayLight", type='AREA')
ld.energy = 26.0
ld.color = (0.90, 0.96, 1.0)
ld.shape = 'RECTANGLE'
ld.size = 1.6
ld.size_y = 0.65
lobj = bpy.data.objects.new("OPT_V42_BatteryBayLight", ld)
bpy.context.scene.collection.objects.link(lobj)
lobj.location = Vector((0.05, -0.35, 1.05))
lobj.rotation_euler = (0.18, 0.0, 0.0)

# 4. 略微抬高 Cam_Structure_LowRight 俯视角 (Z: 2.38 -> 2.75), 兼顾车头三电、底盘电芯阵列与整车留白
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam:
    cam.location = Vector((4.20, -3.95, 2.75))
    target = Vector((0.05, 0.0, 0.56))
    direction = target - cam.location
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 45.0
    scene.camera = cam

# 5. 锁定装配帧 frame=1 并输出 1600x900 快速校验图 + 保存 v4_2
scene.frame_set(1)
bpy.context.view_layer.update()

scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transparent_max_bounces = 12

blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
v42_path = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v4_2.blend")
preview_path = os.path.join(blend_dir, "MEB_EV_v4_2_preview.png")

bpy.ops.wm.save_as_mainfile(filepath=v42_path)
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=v42_path)
print(f"[V4.2 PHASE 2 DONE] 已锁定 frame=1 保存 {v42_path} 并渲染校验图 {preview_path}")