import bpy
import math

# ==============================================================================
# V4 - PHASE 1: CAD线框+菲涅尔去雾外壳 + 玻璃去雾 + 全局微距倒角 + 座椅织物纹理 + 修复仪表台缩放
# ==============================================================================

def build_cad_wireframe_shell_mat(mat_name, edge_color=(0.55, 0.72, 0.92, 1.0), wire_color=(0.75, 0.88, 1.0, 1.0), wire_size=0.0022, edge_power=3.5, edge_strength=0.45):
    """用 Transparent + Fresnel边缘高光 + CAD线框 彻底干掉白雾感"""
    mat = bpy.data.materials.get(mat_name)
    if not mat:
        return
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (700, 0)

    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    transp.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    transp.location = (100, 180)

    # 边缘光泽+微弱冷蓝高光
    glossy = nt.nodes.new('ShaderNodeBsdfPrincipled')
    glossy.inputs['Base Color'].default_value = edge_color
    glossy.inputs['Metallic'].default_value = 0.25
    glossy.inputs['Roughness'].default_value = 0.12
    if 'Emission Color' in glossy.inputs:
        glossy.inputs['Emission Color'].default_value = edge_color
        glossy.inputs['Emission Strength'].default_value = 0.25
    glossy.location = (100, -40)

    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.22
    lw.location = (-320, 120)

    pow_node = nt.nodes.new('ShaderNodeMath')
    pow_node.operation = 'POWER'
    pow_node.inputs[1].default_value = edge_power
    pow_node.location = (-120, 120)

    mul_node = nt.nodes.new('ShaderNodeMath')
    mul_node.operation = 'MULTIPLY'
    mul_node.inputs[1].default_value = edge_strength
    mul_node.use_clamp = True
    mul_node.location = (60, 320)

    mix_edge = nt.nodes.new('ShaderNodeMixShader')
    mix_edge.location = (340, 120)

    # CAD 线框叠加 (像素级细线)
    wire = nt.nodes.new('ShaderNodeWireframe')
    wire.use_pixel_size = False
    wire.inputs['Size'].default_value = wire_size
    wire.location = (-120, -260)

    wire_mul = nt.nodes.new('ShaderNodeMath')
    wire_mul.operation = 'MULTIPLY'
    wire_mul.inputs[1].default_value = 0.18  # 柔和CAD工程线框不刺眼
    wire_mul.use_clamp = True
    wire_mul.location = (100, -260)

    wire_emit = nt.nodes.new('ShaderNodeEmission')
    wire_emit.inputs['Color'].default_value = wire_color
    wire_emit.inputs['Strength'].default_value = 1.15
    wire_emit.location = (300, -260)

    mix_final = nt.nodes.new('ShaderNodeMixShader')
    mix_final.location = (520, 40)

    nt.links.new(lw.outputs['Facing'], pow_node.inputs[0])
    nt.links.new(pow_node.outputs['Value'], mul_node.inputs[0])
    nt.links.new(mul_node.outputs['Value'], mix_edge.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix_edge.inputs[1])
    nt.links.new(glossy.outputs['BSDF'], mix_edge.inputs[2])

    nt.links.new(wire.outputs['Fac'], wire_mul.inputs[0])
    nt.links.new(wire_mul.outputs['Value'], mix_final.inputs['Fac'])
    nt.links.new(mix_edge.outputs['Shader'], mix_final.inputs[1])
    nt.links.new(wire_emit.outputs['Emission'], mix_final.inputs[2])
    nt.links.new(mix_final.outputs['Shader'], out.inputs['Surface'])

# 1. 升级车身外壳与车窗玻璃 (彻底解决 MAT_Cutaway_Glass alpha=1.0 导致的白雾遮挡!)
for mname in ["MAT_Cutaway_Body", "MAT_Body", "MAT_BodyCut"]:
    build_cad_wireframe_shell_mat(mname, edge_color=(0.52, 0.70, 0.90, 1.0), wire_color=(0.70, 0.85, 1.0, 1.0), wire_size=0.0018, edge_power=3.2, edge_strength=0.42)

build_cad_wireframe_shell_mat("MAT_Cutaway_Glass", edge_color=(0.75, 0.88, 1.0, 1.0), wire_color=(0.82, 0.92, 1.0, 1.0), wire_size=0.0012, edge_power=4.5, edge_strength=0.22)

# 2. 全局金属/工程零件挂接 Cycles ShaderNodeBevel (微距倒角高光)
bevel_targets = [
    "MAT_OPT_CastAlu", "MAT_OPT_PEB_DarkAlu", "MAT_OPT_BoltSteel",
    "MAT_OPT_BIW_Frame", "MAT_OPT_SubframeCyan", "MAT_OPT_BatAluRib",
    "MAT_OPT_BMSBox", "MAT_OPT_SeatRailMetal", "MAT_OPT_ChromePost",
    "MAT_STR_Motor", "MAT_STR_Reducer", "MAT_STR_MotorController",
    "MAT_STR_ChassisRail", "MAT_STR_Knuckle", "MAT_STR_RearKnuckle",
    "MAT_STR_LowerArm", "MAT_STR_SteeringRack", "MAT_STR_BrakeDisc",
    "MAT_STR_BrakeCaliper", "MAT_STR_HalfShaft", "MAT_Copper",
    "MAT_STR_Subframe", "MAT_STR_TrayCyan"
]
bevel_count = 0
for mname in bevel_targets:
    mat = bpy.data.materials.get(mname)
    if not mat or not mat.use_nodes:
        continue
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf:
        continue
    if not any(n.type == 'BEVEL' for n in nt.nodes):
        bev = nt.nodes.new('ShaderNodeBevel')
        bev.samples = 4
        bev.inputs['Radius'].default_value = 0.0035  # 3.5mm 精密机加工倒角高光
        bev.location = (bsdf.location.x - 240, bsdf.location.y - 260)
        nt.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
        bevel_count += 1

# 3. 给座椅材质添加细腻织物凹凸纹理 (MAT_STR_Seat / MAT_STR_SeatBack)
for mname in ["MAT_STR_Seat", "MAT_STR_SeatBack"]:
    mat = bpy.data.materials.get(mname)
    if not mat or not mat.use_nodes:
        continue
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf and not any(n.type == 'TEX_NOISE' for n in nt.nodes):
        tex_coord = nt.nodes.new('ShaderNodeTexCoord')
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 180.0
        noise.inputs['Detail'].default_value = 8.0
        noise.inputs['Roughness'].default_value = 0.65
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 0.14
        bump.inputs['Distance'].default_value = 0.002
        nt.links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        bsdf.inputs['Roughness'].default_value = 0.78
        if 'Sheen Weight' in bsdf.inputs:
            bsdf.inputs['Sheen Weight'].default_value = 0.45

# 4. 修复 v3 清单中发现的 Dashboard_Pad 非单位缩放 Bug (原缩放 0.3, 1.46, 0.14 导致宽度异常 2.1m 且太薄)
dash = bpy.data.objects.get("Dashboard_Pad")
if dash:
    dash.scale = (1.0, 1.0, 1.0)
    dash.location = (0.86, 0.0, 0.95)

bpy.context.view_layer.update()
print(f"[V4 PHASE 1 DONE] CAD菲涅尔线框去雾、玻璃通透化、{bevel_count}个金属材质微距倒角、座椅织物纹理与仪表台缩放修复完成。")