import bpy, json, re

def world_bbox(o):
    if not o.data or not hasattr(o.data, 'vertices'):
        return None
    me = o.data
    if len(me.vertices) == 0:
        return None
    m = o.matrix_world
    xs, ys, zs = [], [], []
    for v in me.vertices:
        p = m @ v.co
        xs.append(p.x); ys.append(p.y); zs.append(p.z)
    return {
        "dim": [round(max(xs)-min(xs), 3), round(max(ys)-min(ys), 3), round(max(zs)-min(zs), 3)],
        "center": [round((max(xs)+min(xs))/2, 3), round((max(ys)+min(ys))/2, 3), round((max(zs)+min(zs))/2, 3)],
    }

def mat_info(me):
    out = []
    for m in me.materials:
        if not m:
            out.append({"name": None})
            continue
        d = {"name": m.name, "alpha": round(m.diffuse_color[3], 2)}
        if m.use_nodes:
            bs = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
            if bs:
                def gv(k):
                    s = bs.inputs.get(k)
                    return round(float(s.default_value), 3) if s else None
                d["base"] = [round(x, 2) for x in bs.inputs['Base Color'].default_value[:3]]
                d["rough"] = gv('Roughness'); d["metal"] = gv('Metallic')
                es = bs.inputs.get('Emission Strength')
                d["emit"] = round(float(es.default_value), 2) if es else 0.0
        out.append(d)
    return out

TARGETS = ["Interior_内饰", "Drive_三电", "FrontAxle_前轴", "RearAxle_后轴", "Chassis_底盘", "Battery_电池"]
out = {"collections": {}, "materials": {}}

for cname in TARGETS:
    c = bpy.data.collections.get(cname)
    if not c:
        continue
    items = []
    for o in c.objects:
        if o.type != 'MESH':
            continue
        bb = world_bbox(o)
        items.append({
            "name": o.name,
            "mesh": o.data.name,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "bbox": bb["dim"] if bb else None,
            "center": bb["center"] if bb else None,
            "rot_deg": [round(v, 1) for v in o.rotation_euler],
            "parent": o.parent.name if o.parent else None,
            "hide_render": bool(o.hide_render),
            "mats": mat_info(o.data),
        })
    items.sort(key=lambda x: (x["hide_render"], x["name"]))
    out["collections"][cname] = {
        "objects": len([o for o in c.objects if o.type == 'MESH']),
        "verts": sum(i["verts"] for i in items),
        "faces": sum(i["faces"] for i in items),
        "items": items,
    }

for m in bpy.data.materials:
    d = {"alpha": round(m.diffuse_color[3], 2)}
    if m.use_nodes:
        bs = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
        if bs:
            d["base"] = [round(x, 2) for x in bs.inputs['Base Color'].default_value[:3]]
            d["rough"] = round(float(bs.inputs['Roughness'].default_value), 2)
            d["metal"] = round(float(bs.inputs['Metallic'].default_value), 2)
            es = bs.inputs.get('Emission Strength')
            d["emit"] = round(float(es.default_value), 2) if es else 0.0
    out["materials"][m.name] = d

out["totals"] = {
    "objects": len(bpy.data.objects),
    "meshes": len(bpy.data.meshes),
    "mats": len(bpy.data.materials),
    "scene_verts": sum(len(m.vertices) for m in bpy.data.meshes),
    "scene_faces": sum(len(m.polygons) for m in bpy.data.meshes),
}

with open(r"D:\豆包输出\MEB_EV_Model\_struct_dump2.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("DUMP2", out["totals"])
