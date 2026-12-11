import bpy
for nm in ["MAT_Studio_Softbox_顶部柔光箱", "MAT_Studio_SoftboxFrame_柔光箱边框", "MAT_Studio_StripL_左侧灯带"]:
    m = bpy.data.materials.get(nm)
    print("==", nm, "use_nodes=", m.use_nodes)
    for n in m.node_tree.nodes:
        print("  node:", n.name, n.bl_idname)
        for k, v in n.inputs.items():
            if not hasattr(v, "default_value"): continue
            try:
                print("    ", k, "=", [round(float(x),3) for x in v.default_value] if hasattr(v.default_value,'__len__') else round(float(v.default_value),3))
            except Exception:
                print("    ", k, "=", v.default_value)
    for l in m.node_tree.links:
        print("  link:", l.from_node.name, "->", l.to_node.name)
