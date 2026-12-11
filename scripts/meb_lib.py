"""MEB 结构解构图建模共享库：基础几何 + 材质助手。"""
import bpy, bmesh, math
from mathutils import Vector

def get_coll(name):
    c = bpy.data.collections.get(name)
    return c if c else bpy.context.scene.collection

def make_mat(name, base, rough=0.5, metal=0.0, alpha=1.0, emission=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    if not m.use_nodes:
        m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if bsdf is None:
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    if emission:
        bsdf.inputs['Emission Color'].default_value = (emission[0], emission[1], emission[2], 1.0)
        bsdf.inputs['Emission Strength'].default_value = es
    if alpha < 1.0:
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    return m

def box(name, loc, dims, mat, coll, rot=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    get_coll(coll).objects.link(obj)
    obj.data.materials.append(mat)
    obj.scale = dims
    obj.location = loc
    if rot:
        obj.rotation_euler = rot
    return obj

def cyl(name, loc, radius, depth, mat, coll, rot=None, verts=20):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    get_coll(coll).objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = loc
    if rot:
        obj.rotation_euler = rot
    return obj

def spring(name, loc, radius, height, turns, wire, mat, coll, rot=None):
    pts = []
    n = turns * 24
    for i in range(n + 1):
        t = i / n
        a = t * turns * 2 * math.pi
        pts.append((radius * math.cos(a), radius * math.sin(a), height * t))
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.resolution_u = 2
    cu.bevel_depth = wire; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    obj = bpy.data.objects.new(name, cu)
    get_coll(coll).objects.link(obj)
    obj.data.materials.append(mat)
    obj.location = loc
    if rot:
        obj.rotation_euler = rot
    return obj

def tube(name, pts, radius, mat, coll, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.resolution_u = 3
    cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    sp.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, cu)
    get_coll(coll).objects.link(obj)
    obj.data.materials.append(mat)
    return obj

def link_to(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    get_coll(coll).objects.link(obj)
