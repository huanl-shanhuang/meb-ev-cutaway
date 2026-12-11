# -*- coding: utf-8 -*-
# 全量摸底：导出当前 Blender 场景全部结构/参数/坐标/材质到 JSON
import bpy, json, math
from mathutils import Vector

sc = bpy.context.scene

def mat_params(mat):
    if mat is None:
        return None
    p = {"name": mat.name, "use_nodes": bool(mat.use_nodes),
         "diffuse_color": [round(c, 4) for c in mat.diffuse_color]}
    if hasattr(mat, "surface_render_method"):
        p["surface_render_method"] = getattr(mat, "surface_render_method", "?")
    if hasattr(mat, "blend_method"):
        p["blend_method"] = getattr(mat, "blend_method", "?")
    if mat.use_nodes:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            def gv(k):
                return bsdf.inputs[k].default_value if k in bsdf.inputs else None
            bc = gv("Base Color")
            p["base_color"] = [round(x, 4) for x in bc] if bc is not None else None
            p["metallic"] = gv("Metallic")
            p["roughness"] = gv("Roughness")
            p["alpha"] = gv("Alpha")
            p["specular_ior"] = gv("Specular IOR Level")
            p["coat_weight"] = gv("Coat Weight")
            ec = gv("Emission Color")
            p["emission_color"] = [round(x, 4) for x in ec] if ec is not None else None
            p["emission_strength"] = gv("Emission Strength")
        p["node_names"] = [n.name for n in mat.node_tree.nodes]
    return p

def obj_collection(o):
    for col in bpy.data.collections:
        if o.name in col.objects:
            return col.name
    return "(无集合)"

objs = []
tot_v = tot_f = 0
for o in bpy.data.objects:
    entry = {
        "name": o.name, "type": o.type, "collection": obj_collection(o),
        "location": [round(x, 4) for x in o.location],
        "rotation_deg": [round(math.degrees(a), 3) for a in o.rotation_euler],
        "scale": [round(x, 4) for x in o.scale],
        "parent": o.parent.name if o.parent else None,
        "hide_render": bool(o.hide_render),
        "hide_viewport": bool(o.hide_get()),
        "visible": bool(o.visible_get()),
    }
    if o.type == 'MESH':
        me = o.data
        entry["mesh"] = me.name
        entry["mesh_users"] = me.users
        entry["verts"] = len(me.vertices)
        entry["faces"] = len(me.polygons)
        tot_v += entry["verts"]; tot_f += entry["faces"]
        # 世界坐标包围盒
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
        entry["bbox_min"] = [round(min(xs),4), round(min(ys),4), round(min(zs),4)]
        entry["bbox_max"] = [round(max(xs),4), round(max(ys),4), round(max(zs),4)]
        entry["bbox_dim"] = [round(max(xs)-min(xs),4), round(max(ys)-min(ys),4), round(max(zs)-min(zs),4)]
        entry["center"] = [round((min(xs)+max(xs))/2,4), round((min(ys)+max(ys))/2,4), round((min(zs)+max(zs))/2,4)]
        entry["materials"] = [mat_params(s.material) for s in o.material_slots]
    elif o.type in ('CURVE', 'FONT'):
        entry["curve_bevel_depth"] = getattr(o.data, "bevel_depth", None)
        entry["materials"] = [mat_params(s.material) for s in o.material_slots]
    else:
        entry["materials"] = []
    objs.append(entry)

# 相机
cams = []
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        d = o.data
        # 朝向目标：相机 -Z 方向
        dvec = o.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        target = o.location + dvec * 10
        cams.append({"name": o.name, "location": [round(x,4) for x in o.location],
                      "rotation_deg": [round(math.degrees(a),3) for a in o.rotation_euler],
                      "lens": d.lens, "sensor_width": d.sensor_width,
                      "clip_start": d.clip_start, "clip_end": d.clip_end,
                      "target_approx": [round(x,4) for x in target]})

# 灯光
lights = []
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        d = o.data
        lights.append({"name": o.name, "light_type": d.type,
                       "location": [round(x,4) for x in o.location],
                       "rotation_deg": [round(math.degrees(a),3) for a in o.rotation_euler],
                       "energy": d.energy, "color": [round(c,4) for c in d.color],
                       "size": getattr(d, "size", None),
                       "spot_size": getattr(d, "spot_size", None)})

# 材质总表
mats = {m.name: mat_params(m) for m in bpy.data.materials}

# 集合概览
col_overview = {}
for col in bpy.data.collections:
    members = [o for o in col.objects]
    v = sum(len(o.data.vertices) for o in members if o.type=='MESH')
    f = sum(len(o.data.polygons) for o in members if o.type=='MESH')
    col_overview[col.name] = {"objects": len(members), "verts": v, "faces": f,
                              "names": [o.name for o in members]}

# 渲染/场景参数
render = {
    "engine": sc.render.engine,
    "resolution_x": sc.render.resolution_x, "resolution_y": sc.render.resolution_y,
    "resolution_percentage": sc.render.resolution_percentage,
    "image_format": sc.render.image_settings.file_format,
    "filepath": sc.render.filepath,
    "film_transparent": sc.render.film_transparent,
    "view_transform": sc.view_settings.view_transform,
    "view_gamma": sc.view_settings.gamma,
    "camera": sc.camera.name if sc.camera else None,
}
if sc.render.engine == 'CYCLES':
    render["cycles_samples"] = sc.cycles.samples
    render["cycles_device"] = sc.cycles.device
    render["cycles_max_bounces"] = sc.cycles.max_bounces
    render["cycles_diffuse_bounces"] = sc.cycles.diffuse_bounces
    render["cycles_glossy_bounces"] = sc.cycles.glossy_bounces

# OPT 前缀统计
opt = {}
for e in objs:
    if e["name"].startswith("OPT_"):
        pref = e["name"].split("_")[1] if "_" in e["name"] else "X"
        opt.setdefault(pref, []).append(e["name"])

out = {
    "meta": {"blend": bpy.data.filepath, "object_count": len(objs),
             "mesh_count": len(bpy.data.meshes), "material_count": len(bpy.data.materials),
             "total_verts": tot_v, "total_faces": tot_f},
    "render": render, "cameras": cams, "lights": lights,
    "collections": col_overview, "objects": objs, "materials": mats,
    "opt_groups": {k: len(v) for k, v in opt.items()},
}

with open(r"D:\豆包输出\MEB_EV_Model\_struct_v3_dump.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("DUMP_OK", out["meta"])
