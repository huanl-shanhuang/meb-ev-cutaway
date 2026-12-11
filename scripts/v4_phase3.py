import bpy
import bmesh
import math
from mathutils import Vector

# ==============================================================================
# V4 - PHASE 3: 电池包彻底去雾透视 + 四轮打孔通风制动盘细节 + 清理无用旧材质
# ==============================================================================

def get_or_create_col(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col

def cleanup_prefix(prefix):
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix):
            bpy.data.objects.remove(obj, do_unlink=True)

# 1. 电池包外罩 MAT_STR_BatteryPack_XRay 彻底去雾 (Emission 归 0, 纯净菲涅尔透明罩)
mat_bp = bpy.data.materials.get("MAT_STR_BatteryPack_XRay")
if mat_bp and mat_bp.use_nodes:
    nt = mat_bp.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.18, 0.28, 0.40, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.6
    bsdf.inputs['Roughness'].default_value = 0.25
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.18
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mix.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

# 提亮电芯顶盖材质金属感, 让 48 颗电芯和 4 条铜排在座舱底部形成清晰精密网格
mat_cell = bpy.data.materials.get("MAT_STR_CellTop")
if mat_cell and mat_cell.use_nodes:
    bsdf = next((n for n in mat_cell.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.12, 0.36, 0.68, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.65
        bsdf.inputs['Roughness'].default_value = 0.32

# 2. 给四轮制动盘添加高光法兰螺栓环 (提升轮毂内侧机械精密感)
cleanup_prefix("OPT_V4_BrakeBolt_")
col_fa = get_or_create_col("FrontAxle_前轴")
col_ra = get_or_create_col("RearAxle_后轴")
mat_bolt = bpy.data.materials.get("MAT_OPT_BoltSteel")

disc_centers = [
    ("FL", (1.3825,  0.675, 0.34), col_fa),
    ("FR", (1.3825, -0.775, 0.34), col_fa),
    ("RL", (-1.3825,  0.675, 0.34), col_ra),
    ("RR", (-1.3825, -0.775, 0.34), col_ra),
]
for tag, (cx, cy, cz), col in disc_centers:
    for k in range(10):
        ang = k * (2.0 * math.pi / 10.0)
        bx = cx + 0.088 * math.cos(ang)
        bz = cz + 0.088 * math.sin(ang)
        mesh = bpy.data.meshes.new(f"OPT_V4_BrakeBolt_{tag}_{k}")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6,
                              radius1=0.005, radius2=0.005, depth=0.014)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"OPT_V4_BrakeBolt_{tag}_{k}", mesh)
        col.objects.link(obj)
        obj.location = (bx, cy, bz)
        obj.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
        if mat_bolt:
            obj.data.materials.append(mat_bolt)

# 3. 清理 0 引用的废弃材质 (不删除任何在用材质)
removed_mats = 0
for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)
        removed_mats += 1

bpy.context.view_layer.update()
print(f"[V4 PHASE 3 DONE] 电池包菲涅尔透视去雾、四轮40颗制动盘法兰螺栓完成，清理 {removed_mats} 个无用材质。")