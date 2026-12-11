import bpy, json
for nm in ["MAT_Cutaway_Body", "MAT_Cutaway_Glass"]:
    m = bpy.data.materials.get(nm)
    if not m: continue
    print("==", nm)
    for n in m.node_tree.nodes:
        print("  node", n.name, n.bl_idname)
    for l in m.node_tree.links:
        print("  link", l.from_node.name, "->", l.to_node.name, l.to_socket.name)
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'), None)
    if bsdf:
        for k in ['Base Color','Alpha','Roughness','Metallic']:
            s = bsdf.inputs[k]
            print("   ", k, "val=", [round(x,3) for x in s.default_value] if hasattr(s.default_value,'__len__') else round(float(s.default_value),3), "linked=", bool(s.is_linked))
