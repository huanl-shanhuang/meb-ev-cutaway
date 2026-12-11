import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# ==============================================================================
# PHASE B: 座椅与仪表台精确坐标重构 (替换8顶点方块, 0穿模, 保留原对象名)
# 坐标系: +X 车头, +Y 左侧, +Z 向上, 1单位=1m
# ==============================================================================

def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col

def get_or_create_metal_mat(name, color=(0.14, 0.15, 0.17, 1.0), metallic=0.85, roughness=0.35):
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

def cleanup_prefix(prefix):
    for obj in list(bpy.data.objects):
        if obj.name.startswith(prefix):
            bpy.data.objects.remove(obj, do_unlink=True)

def set_smooth_and_subsurf(obj, bevel_width=0.012, bevel_segs=2, subsurf_lvl=2):
    obj.modifiers.clear()
    if bevel_width > 0:
        bev = obj.modifiers.new("Bevel", 'BEVEL')
        bev.width = bevel_width
        bev.segments = bevel_segs
        bev.limit_method = 'ANGLE'
    if subsurf_lvl > 0:
        sub = obj.modifiers.new("Subsurf", 'SUBSURF')
        sub.levels = subsurf_lvl
        sub.render_levels = subsurf_lvl
    for poly in obj.data.polygons:
        poly.use_smooth = True

def replace_mesh_with_ergo_cushion(obj_name, center, size_xyz):
    """生成带左右侧翼护翼(Bolsters)和横向缝线凹槽的人体工学坐垫"""
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    sx, sy, sz = size_xyz
    bm = bmesh.new()
    # 创建高密度网格盒子: X方向6段, Y方向8段, Z方向3段
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)

    for v in bm.verts:
        nx = v.co.x / (sx * 0.5 + 1e-6)  # -1(后) ~ +1(前)
        ny = v.co.y / (sy * 0.5 + 1e-6)  # -1(右) ~ +1(左)
        nz = v.co.z / (sz * 0.5 + 1e-6)  # -1(底) ~ +1(顶)

        if nz > 0.2:
            # 1. 左右护翼隆起 (|ny| > 0.55)
            bolster = max(0.0, (abs(ny) - 0.52) / 0.48)
            v.co.z += 0.038 * (bolster ** 1.4) * (1.0 - 0.35 * max(0.0, nx))
            # 2. 中间大腿承托微凹 + 前端微翘
            center_dip = max(0.0, 1.0 - (ny / 0.55) ** 2)
            v.co.z -= 0.015 * center_dip * (1.0 - abs(nx) * 0.5)
            # 3. 横向两道缝线微凹槽
            if abs(ny) < 0.55 and (abs(nx - 0.25) < 0.08 or abs(nx + 0.25) < 0.08):
                v.co.z -= 0.008
        # 前端圆润收窄
        if nx > 0.6:
            v.co.z -= 0.02 * ((nx - 0.6) / 0.4) ** 2 * (1.0 if nz > 0 else -0.4)

    bm.to_mesh(obj.data)
    bm.free()
    obj.location = Vector(center)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    set_smooth_and_subsurf(obj, bevel_width=0.0, subsurf_lvl=2)

def replace_mesh_with_ergo_backrest(obj_name, center, size_xyz, recline_rad=-0.18):
    """生成带侧翼、腰托弧度、肩部收窄的人体工学靠背"""
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    sx, sy, sz = size_xyz
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)

    for v in bm.verts:
        nx = v.co.x / (sx * 0.5 + 1e-6)  # +1 朝车头(前表面), -1 朝车尾(背板)
        ny = v.co.y / (sy * 0.5 + 1e-6)
        nz = v.co.z / (sz * 0.5 + 1e-6)  # -1 底部, +1 肩部顶部

        # 上部肩部略微收窄
        if nz > 0.2:
            taper = 1.0 - 0.14 * ((nz - 0.2) / 0.8) ** 1.5
            v.co.y *= taper
        # 前表面: 左右侧翼前突 + 腰部支撑前凸 + 横向缝线
        if nx > 0.2:
            bolster = max(0.0, (abs(ny) - 0.50) / 0.50)
            v.co.x += 0.045 * (bolster ** 1.4) * (1.0 - 0.3 * max(0.0, nz))
            # 腰部微凸 (nz in [-0.4, 0.1])
            lumbar = math.exp(-((nz + 0.15) / 0.35) ** 2)
            v.co.x += 0.018 * lumbar * (1.0 - bolster)
            # 横向缝线凹槽
            if abs(ny) < 0.52 and (abs(nz + 0.35) < 0.07 or abs(nz - 0.15) < 0.07 or abs(nz - 0.55) < 0.07):
                v.co.x -= 0.008
        # 背面微弧
        elif nx < -0.2:
            v.co.x += 0.015 * (ny ** 2)

    bm.to_mesh(obj.data)
    bm.free()
    obj.location = Vector(center)
    obj.rotation_euler = (0.0, recline_rad, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    set_smooth_and_subsurf(obj, bevel_width=0.0, subsurf_lvl=2)

def replace_mesh_with_headrest(obj_name, center, size_xyz):
    """生成带前倾人体工学弧度的圆润头枕"""
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    sx, sy, sz = size_xyz
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    for v in bm.verts:
        nz = v.co.z / (sz * 0.5 + 1e-6)
        ny = v.co.y / (sy * 0.5 + 1e-6)
        # 顶部收窄 + 微微前倾贴合后脑
        if nz > 0.0:
            v.co.y *= (1.0 - 0.16 * nz)
            v.co.x += 0.015 * nz
        v.co.x -= 0.012 * (ny ** 2)
    bm.to_mesh(obj.data)
    bm.free()
    obj.location = Vector(center)
    obj.rotation_euler = (0.0, -0.08, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    set_smooth_and_subsurf(obj, bevel_width=0.0, subsurf_lvl=2)

def add_cyl_part(name, p1, p2, radius, mat, col):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12,
                          radius1=radius, radius2=radius, depth=length)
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

def add_box_part(name, center, size_xyz, mat, col, bevel=0.004):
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

# --- 清理旧的附加件 (保证幂等) ---
cleanup_prefix("OPT_Seat_")
col_int = get_or_create_collection("Interior_内饰")
mat_rail_metal = get_or_create_metal_mat("MAT_OPT_SeatRailMetal", (0.12, 0.13, 0.15, 1.0), 0.88, 0.32)
mat_chrome = get_or_create_metal_mat("MAT_OPT_ChromePost", (0.78, 0.80, 0.82, 1.0), 0.95, 0.18)

# 1. 重构前排左/右座椅 (精确对齐原坐标)
for side, y_pos in [("FL", 0.36), ("FR", -0.36)]:
    replace_mesh_with_ergo_cushion(f"Seat{side}_Cushion", (0.15, y_pos, 0.42), (0.50, 0.50, 0.14))
    replace_mesh_with_ergo_backrest(f"Seat{side}_Backrest", (-0.04, y_pos, 0.74), (0.16, 0.48, 0.58), recline_rad=-0.18)
    replace_mesh_with_headrest(f"Seat{side}_Headrest", (-0.11, y_pos, 1.09), (0.12, 0.23, 0.16))

    # 头枕双镀铬插杆
    for dy in (-0.065, 0.065):
        add_cyl_part(f"OPT_Seat_{side}_Post_{dy:+.2f}",
                     (-0.09, y_pos + dy, 0.98), (-0.11, y_pos + dy, 1.06),
                     0.007, mat_chrome, col_int)
    # 底部双金属滑轨 (位于 Z=0.33, 紧贴电池包上方不穿模)
    for dy in (-0.18, 0.18):
        add_box_part(f"OPT_Seat_{side}_Rail_{dy:+.2f}",
                     (0.14, y_pos + dy, 0.335), (0.48, 0.028, 0.032), mat_rail_metal, col_int)
        # 靠背调角器转轴护板
        add_cyl_part(f"OPT_Seat_{side}_Recliner_{dy:+.2f}",
                     (-0.04, y_pos + dy * 1.15, 0.44), (-0.04, y_pos + dy * 1.32, 0.44),
                     0.032, mat_rail_metal, col_int)

# 2. 重构后排三座座椅 (精确对齐原坐标)
replace_mesh_with_ergo_cushion("SeatRear_Cushion", (-0.78, 0.0, 0.42), (0.50, 1.30, 0.14))
replace_mesh_with_ergo_backrest("SeatRear_Backrest", (-0.97, 0.0, 0.74), (0.16, 1.30, 0.58), recline_rad=-0.16)
for idx, y_hr in [(1, -0.43), (2, 0.0), (3, 0.43)]:
    replace_mesh_with_headrest(f"SeatRear_Headrest_{idx}", (-1.03, y_hr, 1.08), (0.11, 0.21, 0.15))
    for dy in (-0.055, 0.055):
        add_cyl_part(f"OPT_Seat_Rear_Post_{idx}_{dy:+.2f}",
                     (-1.01, y_hr + dy, 0.98), (-1.03, y_hr + dy, 1.05),
                     0.006, mat_chrome, col_int)

# 3. 流线化重构 Dashboard_Pad (消除厚方砖感, 减薄并增加主驾仪表罩与中控过渡)
dash = bpy.data.objects.get("Dashboard_Pad")
if dash:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.30, 1.44, 0.11), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        nx = v.co.x / 0.15
        ny = v.co.y / 0.72
        nz = v.co.z / 0.055
        # 前缘向下倾斜贴合风挡
        if nx > 0.2 and nz > 0:
            v.co.z -= 0.035 * ((nx - 0.2) / 0.8) ** 1.3
        # 主驾(+Y=0.36, ny≈0.5)上方隆起仪表遮光罩
        if nz > 0.2:
            hood = math.exp(-((v.co.y - 0.36) / 0.16) ** 2) * max(0.0, 1.0 - abs(nx + 0.15))
            v.co.z += 0.048 * hood
        # 两侧门板过渡弧度
        v.co.x -= 0.04 * (ny ** 2)
    bm.to_mesh(dash.data)
    bm.free()
    dash.location = Vector((0.88, 0.0, 0.97))
    dash.rotation_euler = (0.0, 0.0, 0.0)
    set_smooth_and_subsurf(dash, bevel_width=0.0, subsurf_lvl=2)

bpy.context.view_layer.update()
print("[PHASE B DONE] 座椅人体工学曲面、头枕插杆、金属滑轨、流线仪表台重构完成。")
