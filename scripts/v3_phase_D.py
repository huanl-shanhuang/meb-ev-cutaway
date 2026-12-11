import bpy
import bmesh
from mathutils import Vector

# ==============================================================================
# PHASE D: 电池包内部铜排汇流条 + 模组铝合金隔梁 + 校验图渲染与保存 v3
# 严格锚定 Battery_电池 (X: -0.85~0.93, Y: ±0.60, Z: 0.23~0.30)
# ==============================================================================

def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col

def cleanup_prefix(prefix):
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix):
            bpy.data.objects.remove(obj, do_unlink=True)

def get_or_create_mat(name, color, metallic=0.85, roughness=0.32):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = color
            bsdf.inputs["Metallic"].default_value = metallic
            bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_box(name, center, size_xyz, mat, col, bevel=0.003):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size_xyz, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.location = Vector(center)
    obj.data.materials.append(mat)
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", 'BEVEL')
        bev.width = bevel
        bev.segments = 2
    return obj

cleanup_prefix("OPT_Bat_")
col_bat = get_or_create_collection("Battery_电池")

mat_alu_rib = get_or_create_mat("MAT_OPT_BatAluRib", (0.72, 0.74, 0.78, 1.0), 0.88, 0.30)
mat_busbar_copper = bpy.data.materials.get("MAT_Copper") or get_or_create_mat("MAT_OPT_BusbarCopper", (0.92, 0.46, 0.16, 1.0), 0.92, 0.28)
mat_bms_box = get_or_create_mat("MAT_OPT_BMSBox", (0.12, 0.14, 0.16, 1.0), 0.65, 0.40)

# 1. 电池包模组间 5 道铝合金防撞横梁 (对应 6 排模组间隙)
cross_xs = [0.70, 0.37, 0.04, -0.29, -0.62]
for i, cx in enumerate(cross_xs):
    add_box(f"OPT_Bat_CrossRib_{i+1}", (cx, 0.0, 0.265), (0.026, 1.24, 0.075), mat_alu_rib, col_bat)

# 中央纵梁 (分隔左右两列模组)
add_box("OPT_Bat_CenterSpine", (0.04, 0.0, 0.265), (1.96, 0.055, 0.078), mat_alu_rib, col_bat)

# 2. 电芯顶部铜排汇流条 (Busbars, 位于 Z=0.296, 俯视可见精密电芯网格感)
for sy in (-0.495, -0.225, 0.225, 0.495):
    add_box(f"OPT_Bat_Busbar_{sy:+.3f}", (0.04, sy, 0.295), (1.82, 0.022, 0.008), mat_busbar_copper, col_bat, bevel=0.001)

# 3. 电池包前部 BMS 控制盒与高压配电盒 (BDU)
add_box("OPT_Bat_BDU_Front", (1.02, 0.0, 0.26), (0.14, 0.46, 0.085), mat_bms_box, col_bat, bevel=0.005)

# 4. 刷新视图、另存 v3 工程并输出 1280x720 校验小样
bpy.context.view_layer.update()

scene = bpy.context.scene
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
if scene.render.engine == 'CYCLES':
    scene.cycles.samples = 64

import os
blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
v3_path = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v3.blend")
preview_path = os.path.join(blend_dir, "MEB_EV_v3_preview.png")

bpy.ops.wm.save_as_mainfile(filepath=v3_path)
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
print(f"[PHASE D DONE] 已保存 {v3_path} 并渲染校验图 {preview_path}")
