import bpy
from mathutils import Vector

# ==============================================================================
# V4.1 - PHASE 1: 强制归位装配帧(修复爆炸错位) + 去纱窗线框换菲涅尔半透蓝壳 + 修减速器噪点 + 压实座椅电芯色彩
# ==============================================================================

scene = bpy.context.scene

# 1. 核心修复：把时间轴归位到“整车正常装配帧”（解决 v4 预览图零件漂浮、电池穿模座椅的爆炸帧问题）
mod1 = bpy.data.objects.get("Module_01_电池模组01")
best_frame = scene.frame_start
if mod1:
    best_err = 999.0
    for f in [1, 0, scene.frame_start, 2, 5, 10]:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        z_now = mod1.matrix_world.translation.z
        err = abs(z_now - 0.236)
        if err < best_err:
            best_err = err
            best_frame = f
scene.frame_set(best_frame)
bpy.context.view_layer.update()

body_l = bpy.data.objects.get("BodyShell_L_白车身左半")
print(f"[FRAME CHECK] 已锁定装配帧 frame={best_frame} | Module_01 Z={mod1.matrix_world.translation.z if mod1 else 'N/A':.3f} | BodyShell_L Z={body_l.matrix_world.translation.z if body_l else 'N/A':.3f}")

# 2. 重写车身与玻璃材质：移除密密麻麻的三角面 Wireframe 纱窗，改为“通透+冷蓝菲涅尔强轮廓”半透实体壳
def build_clean_fresnel_shell(mat_name, base_color, edge_color, base_opacity=0.14, edge_opacity=0.76, blend_val=0.32, roughness=0.14):
    mat = bpy.data.materials.get(mat_name)
    if not mat:
        return
    mat.use_nodes = True
    # 兼容 Blender 4.2+ 与旧版混合模式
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
    out.location = (640, 0)

    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    transp.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    transp.location = (120, 160)

    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Metallic'].default_value = 0.35
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = 0.85
    if 'Coat Roughness' in bsdf.inputs:
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    if 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = edge_color
        bsdf.inputs['Emission Strength'].default_value = 0.08
    bsdf.location = (120, -100)

    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = blend_val
    lw.location = (-360, 120)

    # MapRange: 正面保留 base_opacity 的半透蓝实体感，边缘拉高到 edge_opacity 形成清晰车体轮廓
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.clamp = True
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = base_opacity
    mr.inputs['To Max'].default_value = edge_opacity
    mr.location = (-120, 120)

    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.location = (400, 40)

    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mix.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

for mname in ["MAT_Cutaway_Body", "MAT_Body", "MAT_BodyCut"]:
    build_clean_fresnel_shell(
        mname,
        base_color=(0.24, 0.38, 0.58, 1.0),
        edge_color=(0.50, 0.72, 0.96, 1.0),
        base_opacity=0.14,
        edge_opacity=0.78,
        blend_val=0.34,
        roughness=0.14
    )

build_clean_fresnel_shell(
    "MAT_Cutaway_Glass",
    base_color=(0.55, 0.70, 0.88, 1.0),
    edge_color=(0.75, 0.88, 1.0, 1.0),
    base_opacity=0.05,
    edge_opacity=0.38,
    blend_val=0.25,
    roughness=0.06
)

# 3. 修复减速器外壳 MAT_V4_ReducerXRay 紫灰麻点噪点 (改为纯节点 Transparent+Principled 混合，消除 DITHERED 抖动)
mat_red = bpy.data.materials.get("MAT_V4_ReducerXRay")
if mat_red:
    mat_red.use_nodes = True
    try:
        mat_red.surface_render_method = 'BLENDED'
    except Exception:
        pass
    nt = mat_red.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.30, 0.33, 0.38, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.80
    bsdf.inputs['Roughness'].default_value = 0.25
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs['Fac'].default_value = 0.24
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

# 4. 压实座椅与电池模组色彩，避免 AgX 下发白漂色
seat_colors = {
    "MAT_STR_Seat":     (0.08, 0.16, 0.34, 1.0),
    "MAT_STR_SeatBack": (0.06, 0.13, 0.28, 1.0),
}
for mname, col_rgba in seat_colors.items():
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = col_rgba
            bsdf.inputs['Roughness'].default_value = 0.72

mat_mod = bpy.data.materials.get("MAT_STR_Module")
if mat_mod and mat_mod.use_nodes:
    bsdf = next((n for n in mat_mod.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.05, 0.22, 0.56, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.35
        bsdf.inputs['Roughness'].default_value = 0.42
        if 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Strength'].default_value = 0.08

bpy.context.view_layer.update()
print("[V4.1 PHASE 1 DONE] 装配帧归位、去纱窗菲涅尔半透蓝壳、减速器去噪点、座椅电芯色彩压实完成。")