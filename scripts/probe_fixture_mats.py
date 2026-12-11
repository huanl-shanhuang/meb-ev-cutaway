import bpy, json
for nm in ["MAT_StudioFloor", "MAT_StudioWall", "MAT_Studio_Softbox_顶部柔光箱",
           "MAT_Studio_SoftboxFrame_柔光箱边框", "MAT_Studio_StripL_左侧灯带"]:
    m = bpy.data.materials.get(nm)
    if not m:
        print(nm, "MISSING"); continue
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if not bsdf:
        print(nm, "no bsdf"); continue
    def g(i):
        v = bsdf.inputs[i].default_value
        try: return [round(float(x),3) for x in v]
        except TypeError: return round(float(v),3)
    print(nm, "base=", g('Base Color'), "rough=", g('Roughness'), "metal=", g('Metallic'),
          "emis=", g('Emission Color'), "es=", g('Emission Strength'))
# MapRange 现状
m = bpy.data.materials["MAT_Cutaway_Body"]
mr = next((n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeMapRange'), None)
if mr:
    print("MapRange inputs:")
    for k, v in mr.inputs.items():
        print("  ", k, "=", [round(float(x),3) for x in v.default_value] if hasattr(v.default_value,'__len__') else round(float(v.default_value),3))
