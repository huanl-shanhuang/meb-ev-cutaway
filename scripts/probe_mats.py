import bpy, json
rows = []
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if not bsdf:
        continue
    def g(i):
        v = bsdf.inputs[i].default_value
        try:
            return [round(float(x), 3) for x in v]
        except TypeError:
            return round(float(v), 3)
    rows.append({
        "name": m.name,
        "base": g('Base Color'),
        "rough": g('Roughness'),
        "metal": g('Metallic'),
        "alpha": g('Alpha'),
        "emission": g('Emission Color'),
        "em_str": g('Emission Strength'),
    })
for r in rows:
    print(json.dumps(r, ensure_ascii=False))
print("MAT_COUNT", len(rows))
