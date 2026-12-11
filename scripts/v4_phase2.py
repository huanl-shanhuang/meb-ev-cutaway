import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# ==============================================================================
# V4 - PHASE 2: 前舱密集微机械组件 (24组铜定子绕组 + 多级直齿减速齿轮组 + 带卡箍液冷管路 + 高压插接件)
# 锚定坐标: MotorF_Housing (1.35, 0.0, 0.46), ReducerF_Housing (1.35, 0.27, 0.40)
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

def get_or_create_mat(name, color, metallic=0.85, roughness=0.30, emission=0.0):
    mat = bpy.data.materials.get(name)
    if not mat:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = color
            bsdf.inputs['Metallic'].default_value = metallic
            bsdf.inputs['Roughness'].default_value = roughness
            if emission > 0 and 'Emission Color' in bsdf.inputs:
                bsdf.inputs['Emission Color'].default_value = color
                bsdf.inputs['Emission Strength'].default_value = emission
            bev = mat.node_tree.nodes.new('ShaderNodeBevel')
            bev.samples = 4
            bev.inputs['Radius'].default_value = 0.0025
            mat.node_tree.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
    return mat

def create_spur_gear(name, center, radius, teeth, thickness, mat, col):
    """生成带真实齿形的直齿轮 (轴线沿 Y 方向)"""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    r_root = radius * 0.84
    r_tip = radius * 1.04
    r_hub = radius * 0.35
    pts_front = []
    pts_back = []
    half_t = thickness * 0.5
    steps = teeth * 4
    for i in range(steps):
        ang = (i / steps) * 2.0 * math.pi
        phase = i % 4
        r = r_tip if phase in (1, 2) else r_root
        x = r * math.cos(ang)
        z = r * math.sin(ang)
        pts_front.append(bm.verts.new((x, -half_t, z)))
        pts_back.append(bm.verts.new((x,  half_t, z)))
    for i in range(steps):
        ni = (i + 1) % steps
        bm.faces.new((pts_front[i], pts_front[ni], pts_back[ni], pts_back[i]))
    bm.faces.new(pts_front)
    bm.faces.new(list(reversed(pts_back)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16,
                          radius1=r_hub, radius2=r_hub, depth=thickness * 1.35,
                          matrix=Matrix.Rotation(math.pi * 0.5, 4, 'X'))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.location = Vector(center)
    obj.data.materials.append(mat)
    return obj

def add_cyl(name, p1, p2, r, mat, col, segs=14):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    if diff.length < 1e-4:
        return None
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r, radius2=r, depth=diff.length)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

def add_tube(name, points, radius, mat, col):
    cd = bpy.data.curves.new(name, type='CURVE')
    cd.dimensions = '3D'
    cd.bevel_depth = radius
    cd.bevel_resolution = 5
    cd.resolution_u = 14
    sp = cd.splines.new('NURBS')
    sp.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        sp.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    sp.use_endpoint_u = True
    obj = bpy.data.objects.new(name, cd)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

cleanup_prefix("OPT_V4_Mech_")
col_front = get_or_create_col("FrontAxle_前轴")

mat_copper = bpy.data.materials.get("MAT_Copper") or get_or_create_mat("MAT_V4_Copper", (0.94, 0.45, 0.14, 1.0), 0.95, 0.25)
mat_gear_steel = get_or_create_mat("MAT_V4_GearSteel", (0.68, 0.70, 0.74, 1.0), 0.94, 0.22)
mat_cool_hose = get_or_create_mat("MAT_V4_CoolantHose", (0.04, 0.36, 0.52, 1.0), 0.15, 0.42)
mat_clamp_steel = get_or_create_mat("MAT_V4_HoseClamp", (0.82, 0.84, 0.86, 1.0), 0.96, 0.18)

# 1. 24 组密集铜定子绕组线圈 (围绕 MotorF_StatorRing 中心 (1.35, -0.225, 0.46), 半径 0.115m)
for k in range(24):
    ang = k * (2.0 * math.pi / 24.0)
    cx = 1.35 + 0.115 * math.cos(ang)
    cz = 0.46 + 0.115 * math.sin(ang)
    add_cyl(f"OPT_V4_Mech_Winding_{k:02d}",
            (cx, -0.255, cz), (cx, -0.195, cz), 0.012, mat_copper, col_front, segs=10)

# 2. 减速器端开放式多级直齿齿轮组 (位于 MotorF 与 ReducerF 衔接处 Y=0.22~0.31)
red_h = bpy.data.objects.get("ReducerF_Housing")
if red_h:
    mat_red_xray = bpy.data.materials.get("MAT_V4_ReducerXRay")
    if not mat_red_xray:
        mat_red_xray = bpy.data.materials.new("MAT_V4_ReducerXRay")
        mat_red_xray.use_nodes = True
        bsdf = next((n for n in mat_red_xray.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.35, 0.38, 0.42, 1.0)
            bsdf.inputs['Metallic'].default_value = 0.8
            bsdf.inputs['Roughness'].default_value = 0.25
            bsdf.inputs['Alpha'].default_value = 0.28
    red_h.data.materials.clear()
    red_h.data.materials.append(mat_red_xray)

create_spur_gear("OPT_V4_Mech_Gear_Input",  (1.35, 0.24, 0.46), 0.055, 14, 0.032, mat_gear_steel, col_front)
create_spur_gear("OPT_V4_Mech_Gear_Inter",  (1.35, 0.24, 0.365), 0.088, 22, 0.032, mat_gear_steel, col_front)
create_spur_gear("OPT_V4_Mech_Gear_Final",  (1.43, 0.285, 0.355), 0.072, 18, 0.036, mat_gear_steel, col_front)

# 3. 前舱液冷管路 + 金属卡箍环 (连接 PEB 逆变器 -> 前水箱区域)
cool_routes = [
    ("OPT_V4_Mech_CoolPipe_1", [(1.48, -0.10, 0.65), (1.60, -0.18, 0.62), (1.68, -0.22, 0.48), (1.72, -0.18, 0.34)]),
    ("OPT_V4_Mech_CoolPipe_2", [(1.48,  0.10, 0.65), (1.60,  0.18, 0.60), (1.68,  0.22, 0.46), (1.72,  0.18, 0.34)]),
]
for name, pts in cool_routes:
    add_tube(name, pts, 0.011, mat_cool_hose, col_front)
    add_cyl(f"{name}_ClampA", pts[0], (pts[0][0]+0.02, pts[0][1], pts[0][2]), 0.015, mat_clamp_steel, col_front, segs=12)
    add_cyl(f"{name}_ClampB", pts[-1], (pts[-1][0], pts[-1][1], pts[-1][2]+0.02), 0.015, mat_clamp_steel, col_front, segs=12)

bpy.context.view_layer.update()
print("[V4 PHASE 2 DONE] 24组铜定子绕组、多级直齿减速齿轮组、带卡箍液冷管路构建完成。")