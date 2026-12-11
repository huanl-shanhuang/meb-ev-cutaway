import bpy
c = bpy.data.collections.get("Scene_场景")
for o in c.objects:
    if o.type == 'MESH':
        mats = [s.material.name if s.material else None for s in o.material_slots]
        print(f"{o.name:30s} hr={o.hide_render} mats={mats} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
# 世界背景
w = bpy.context.scene.world
print("world:", w.name)
if w.use_nodes:
    bg = next((n for n in w.node_tree.nodes if n.bl_idname=='ShaderNodeBackground'), None)
    if bg: print("bg color:", [round(x,3) for x in bg.inputs['Color'].default_value], "strength:", bg.inputs['Strength'].default_value)
