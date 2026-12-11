import bpy
from mathutils import Vector

# ==============================================================================
# V4.3 - PHASE 1: 根治前挡三角硬高光 + 绕过NLA彻底修正右侧五辐轮毂露出 + 拉开48电芯分列缝 + 提亮车尾暗区
# 严格锁死坐标系 (+X车头, +Y左侧, +Z向上), 强制锁定 frame=1
# ==============================================================================

scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()

# 1. 根治前挡风玻璃白色三角硬高光 (关闭室内补光灯的镜面/透射可见性 + 去掉玻璃清漆强反光)
for lname in ["OPT_V42_BatteryBayLight", "Light_CabinFill", "Studio_Fill_内部补光"]:
    lobj = bpy.data.objects.get(lname)
    if lobj:
        for attr in ("visible_glossy", "visible_transmission", "visible_camera"):
            if hasattr(lobj, attr):
                setattr(lobj, attr, False)

mat_glass = bpy.data.materials.get("MAT_Cutaway_Glass")
if mat_glass and mat_glass.use_nodes:
    bsdf = next((n for n in mat_glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Roughness'].default_value = 0.22
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.0
        if 'Specular IOR Level' in bsdf.inputs:
            bsdf.inputs['Specular IOR Level'].default_value = 0.22
    mr = next((n for n in mat_glass.node_tree.nodes if n.type == 'MAP_RANGE'), None)
    if mr:
        mr.inputs['To Min'].default_value = 0.03
        mr.inputs['To Max'].default_value = 0.28

# 2. 绕过 NLA 动画重置坑：直接平移网格顶点，把右前/右后刹车盘与卡钳精准移回轮毂内侧对称位，彻底露出五辐合金轮毂!
def fix_mesh_world_y_via_verts(obj_name, target_world_y, trigger_threshold_y):
    """直接修改网格顶点(mesh_users=1)，不受NLA/关键帧重置影响，同时100%保留对象原点与动画轨道"""
    obj = bpy.data.objects.get(obj_name)
    if not obj or obj.type != 'MESH':
        return f"{obj_name}: 未找到"
    # 确保独享网格数据块，避免误伤左侧件
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    bpy.context.view_layer.update()
    bbox_world = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    cy_before = sum(v.y for v in bbox_world) / 8.0
    if cy_before < trigger_threshold_y:
        dy = target_world_y - cy_before
        inv_m3 = obj.matrix_world.to_3x3().inverted()
        local_delta = inv_m3 @ Vector((0.0, dy, 0.0))
        for v in obj.data.vertices:
            v.co += local_delta
        obj.data.update()
        bpy.context.view_layer.update()
        bbox_after = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        cy_after = sum(v.y for v in bbox_after) / 8.0
        return f"{obj_name}: Y {cy_before:.4f} -> {cy_after:.4f} (已内移 {dy:+.4f}m)"
    return f"{obj_name}: Y={cy_before:.4f} (已到位, 跳过)"

brake_logs = []
for oname, target_y, thresh_y in [
    ("BrakeDisc_FR_右前制动盘",   -0.6465, -0.71),
    ("BrakeDisc_RR_右后制动盘",   -0.6465, -0.71),
    ("BrakeCaliper_FR_右前制动卡钳", -0.6660, -0.71),
    ("BrakeCaliper_RR_右后制动卡钳", -0.6660, -0.71),
]:
    brake_logs.append(fix_mesh_world_y_via_verts(oname, target_y, thresh_y))

# 同步对齐右侧 20 颗刹车盘螺栓到新盘面外沿 Y=-0.673
for obj in bpy.data.objects:
    if obj.name.startswith("OPT_V4_BrakeBolt_FR_") or obj.name.startswith("OPT_V4_BrakeBolt_RR_"):
        obj.location.y = -0.673

# 3. 拉开 48 颗电芯之间的真实物理缝隙 (原 Y 宽 0.27 与间距 0.27 紧贴导致糊成一片) 并关掉电芯自发光
cell_count = 0
for obj in bpy.data.objects:
    if obj.name.startswith("Cell_") and obj.type == 'MESH':
        obj.scale = Vector((0.092, 0.236, 0.032))
        cell_count += 1

for mname, base_rgba, metal_v, rough_v in [
    ("MAT_STR_CellTop", (0.06, 0.32, 0.72, 1.0), 0.62, 0.28),
    ("MAT_STR_Module",  (0.04, 0.16, 0.42, 1.0), 0.38, 0.42),
]:
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = base_rgba
            bsdf.inputs['Metallic'].default_value = metal_v
            bsdf.inputs['Roughness'].default_value = rough_v
            if 'Emission Strength' in bsdf.inputs:
                bsdf.inputs['Emission Strength'].default_value = 0.0

# 4. 收窄仪表台 Dashboard_Pad 右端悬出 (从 Y=-0.72 收回至 Y=-0.56 与副驾外沿齐平)
dash = bpy.data.objects.get("Dashboard_Pad")
if dash:
    dash.scale = Vector((0.92, 0.86, 0.88))
    dash.location = Vector((0.86, 0.06, 0.94))

# 5. 提亮车尾与右后悬暗区 (新增无镜面反光柔光灯, 消除左后/后风挡死黑)
for obj in list(bpy.data.objects):
    if obj.name == "OPT_V43_RearQuarterFill":
        bpy.data.objects.remove(obj, do_unlink=True)

ld = bpy.data.lights.new("OPT_V43_RearQuarterFill", type='AREA')
ld.energy = 75.0
ld.color = (0.86, 0.93, 1.0)
ld.shape = 'RECTANGLE'
ld.size = 2.2
ld.size_y = 1.4
lobj = bpy.data.objects.new("OPT_V43_RearQuarterFill", ld)
bpy.context.scene.collection.objects.link(lobj)
lobj.location = Vector((-3.15, -2.55, 1.85))
target_rear = Vector((-1.35, -0.35, 0.52))
lobj.rotation_mode = 'XYZ'
lobj.rotation_euler = (target_rear - lobj.location).to_track_quat('-Z', 'Y').to_euler()
for attr in ("visible_glossy", "visible_transmission", "visible_camera"):
    if hasattr(lobj, attr):
        setattr(lobj, attr, False)

# 6. 锁定 frame=1、保存 v4_3 并输出 1600x900 验收图
scene.frame_set(1)
bpy.context.view_layer.update()

import os
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transparent_max_bounces = 12

blend_dir = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else r"D:\豆包输出\MEB_EV_Model"
v43_path = os.path.join(blend_dir, "MEB_EV_Structure_cutaway_v4_3.blend")
preview_path = os.path.join(blend_dir, "MEB_EV_v4_3_preview.png")

bpy.ops.wm.save_as_mainfile(filepath=v43_path)
scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=v43_path)

print("[V4.3 PHASE 1 DONE] 制动对称复核:")
for line in brake_logs:
    print("  -", line)
print(f"  - 电芯间距拉开: {cell_count} 颗 | 已保存 {v43_path} 并渲染 {preview_path}")