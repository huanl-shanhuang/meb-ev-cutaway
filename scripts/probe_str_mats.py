import bpy
for m in bpy.data.materials:
    if m.name.startswith("MAT_STR_"):
        bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
        if bsdf:
            b = bsdf.inputs['Base Color'].default_value
            e = bsdf.inputs['Emission Color'].default_value
            es = bsdf.inputs['Emission Strength'].default_value
            al = bsdf.inputs['Alpha'].default_value
            print(f"{m.name:28s} base=({b[0]:.2f},{b[1]:.2f},{b[2]:.2f}) alpha={al:.2f} emis=({e[0]:.2f},{e[1]:.2f},{e[2]:.2f}) es={es:.2f}")
