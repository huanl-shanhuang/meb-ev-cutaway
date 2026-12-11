import bpy
import bmesh
import math
from mathutils import Vector

# ==============================================================================
# PHASE C: 前机舱高精密机械组件增补 (逆变器PEB + 18片电机散热筋 + 粗橙色HV线束 + 前舱管架 + 青色副车架前梁)
# 所有坐标严格锚定前电机 MotorF_Housing (1.35, 0.0, 0.46) 与前副车架 (1.40, 0.0, 0.275)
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

def get_or_create_mat(name, color, metallic=0.8, roughness=0.35, emission=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs["Base Color"].default_value = color
            bsdf.inputs["Metallic"].default_value = metallic
            bsdf.inputs["Roughness"].default_value = roughness
            if emission > 0 and "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = color
                bsdf.inputs["Emission Strength"].default_value = emission
    return mat

def add_beveled_box(name, center, size_xyz, mat, col, bevel=0.005, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size_xyz, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.location = Vector(center)
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", 'BEVEL')
        bev.width = bevel
        bev.segments = 2
    return obj

def add_cylinder(name, p1, p2, r1, r2, mat, col, segs=16):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r1, radius2=r2, depth=length)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj

def add_cable_curve(name, points, radius, mat, col):
    curve_data = bpy.data.curves.new(name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    curve_data.resolution_u = 12
    spline = curve_data.splines.new('NURBS')
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True
    obj = bpy.data.objects.new(name, curve_data)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

cleanup_prefix("OPT_Front_")
col_front = get_or_create_collection("FrontAxle_前轴")

mat_peb_dark = get_or_create_mat("MAT_OPT_PEB_DarkAlu", (0.14, 0.15, 0.17, 1.0), 0.78, 0.36)
mat_cast_alu = get_or_create_mat("MAT_OPT_CastAlu", (0.60, 0.62, 0.65, 1.0), 0.85, 0.32)
mat_bolt = get_or_create_mat("MAT_OPT_BoltSteel", (0.75, 0.77, 0.80, 1.0), 0.95, 0.22)
mat_hv_orange = get_or_create_mat("MAT_OPT_HV_BrightOrange", (1.0, 0.30, 0.02, 1.0), 0.05, 0.38, emission=0.35)
mat_subframe_cyan = get_or_create_mat("MAT_OPT_SubframeCyan", (0.04, 0.48, 0.56, 1.0), 0.55, 0.36)
mat_biw_steel = get_or_create_mat("MAT_OPT_BIW_Frame", (0.52, 0.55, 0.59, 1.0), 0.82, 0.38)

# 1. 前电驱上方逆变器 / 电力电子控制盒 (PEB) 位于 (1.35, 0.0, 0.68)
add_beveled_box("OPT_Front_PEB_Body", (1.35, 0.0, 0.665), (0.28, 0.34, 0.085), mat_peb_dark, col_front, bevel=0.008)
add_beveled_box("OPT_Front_PEB_Lid",  (1.35, 0.0, 0.715), (0.295, 0.355, 0.018), mat_cast_alu, col_front, bevel=0.004)
# 顶部 7 道散热肋片
for i in range(-3, 4):
    add_beveled_box(f"OPT_Front_PEB_Rib_{i+3}", (1.35 + i * 0.036, 0.0, 0.728),
                    (0.010, 0.30, 0.012), mat_cast_alu, col_front, bevel=0.002)
# 盒盖四周 8 颗高光螺栓
for bx in (-0.125, 0.0, 0.125):
    for by in (-0.155, 0.155):
        if bx == 0.0 and abs(by) < 0.01:
            continue
        add_cylinder(f"OPT_Front_PEB_Bolt_{bx:+.2f}_{by:+.2f}",
                     (1.35 + bx, by, 0.724), (1.35 + bx, by, 0.736), 0.007, 0.007, mat_bolt, col_front, segs=6)

# 2. 加密前驱动电机径向散热筋 (围绕 MotorF_Housing 中心 (1.35, 0.0, 0.46), 半径 0.165, 18片)
for k in range(18):
    ang = k * (2.0 * math.pi / 18.0)
    rx = 1.35 + 0.165 * math.cos(ang)
    rz = 0.46 + 0.165 * math.sin(ang)
    add_beveled_box(f"OPT_Front_MotorFin_{k:02d}", (rx, 0.0, rz),
                    (0.022, 0.34, 0.009), mat_cast_alu, col_front, bevel=0.002, rot=(0.0, -ang, 0.0))

# 电机端盖法兰环与螺栓圈
for y_flange in (-0.195, 0.195):
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0)
        bx = 1.35 + 0.145 * math.cos(ang)
        bz = 0.46 + 0.145 * math.sin(ang)
        add_cylinder(f"OPT_Front_MotorBolt_{y_flange:+.2f}_{k}",
                     (bx, y_flange - 0.01, bz), (bx, y_flange + 0.01, bz), 0.006, 0.006, mat_bolt, col_front, segs=6)

# 3. 前舱粗橙色高压线束 (4 根空间 NURBS 管线 + 黑色接头法兰)
hv_routes = [
    # 电池前部 -> 逆变器右侧 (面向镜头主视觉线束)
    ("OPT_Front_HV_1", [(0.92, -0.18, 0.28), (1.02, -0.24, 0.48), (1.14, -0.22, 0.65), (1.24, -0.14, 0.67)]),
    ("OPT_Front_HV_2", [(0.92, -0.12, 0.28), (1.03, -0.18, 0.46), (1.16, -0.15, 0.64), (1.24, -0.08, 0.67)]),
    # 逆变器 -> 电机定子三相线 (高辨识度弯曲橙线)
    ("OPT_Front_HV_3", [(1.42, -0.14, 0.65), (1.50, -0.22, 0.62), (1.50, -0.25, 0.52), (1.42, -0.21, 0.48)]),
    ("OPT_Front_HV_4", [(1.35,  0.14, 0.65), (1.35,  0.25, 0.62), (1.35,  0.26, 0.50), (1.35,  0.21, 0.46)]),
]
for name, pts in hv_routes:
    add_cable_curve(name, pts, 0.015, mat_hv_orange, col_front)
    # 端点接头套筒
    add_cylinder(f"{name}_Conn", pts[-2], pts[-1], 0.021, 0.021, mat_peb_dark, col_front, segs=10)

# 4. 前部特征青色副车架防撞横梁 (匹配目标图车头青色横梁)
add_beveled_box("OPT_Front_CyanCrossBeam", (1.76, 0.0, 0.275), (0.09, 0.92, 0.095), mat_subframe_cyan, col_front, bevel=0.008)
for sy in (-0.36, 0.36):
    add_beveled_box(f"OPT_Front_CyanSideRail_{sy:+.2f}", (1.58, sy, 0.275), (0.38, 0.075, 0.08), mat_subframe_cyan, col_front, bevel=0.006)

# 5. 前机舱开放式白车身(BIW)纵梁与塔顶加强框架 (增强工程剖切结构感)
for sy in (-0.56, 0.56):
    # 上边梁 (翼子板纵梁)
    add_beveled_box(f"OPT_Front_BIW_UpperRail_{sy:+.2f}", (1.32, sy, 0.86), (0.86, 0.055, 0.055), mat_biw_steel, col_front, bevel=0.005, rot=(0.0, 0.14, 0.0))
    # 减震塔顶环
    add_cylinder(f"OPT_Front_BIW_TowerRing_{sy:+.2f}", (1.383, sy, 0.94), (1.383, sy, 0.985), 0.095, 0.085, mat_biw_steel, col_front, segs=20)
# 水箱框架上横梁
add_beveled_box("OPT_Front_BIW_FrontHeader", (1.74, 0.0, 0.78), (0.05, 1.14, 0.05), mat_biw_steel, col_front, bevel=0.005)
# 机舱防火墙上横梁
add_beveled_box("OPT_Front_BIW_CowlBeam", (0.92, 0.0, 0.92), (0.07, 1.24, 0.06), mat_biw_steel, col_front, bevel=0.005)

bpy.context.view_layer.update()
print("[PHASE C DONE] 前机舱 PEB 逆变器、18片散热筋、4根橙色高压线束、青色前横梁及 BIW 机舱框架构建完成。")
