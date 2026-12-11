import bpy
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    if o.location.z < 0.15 and o.dimensions.x > 3:
        print(f"FLOOR {o.name:30s} coll={o.users_collection[0].name:16s} hide_r={o.hide_render} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
for vl in bpy.context.scene.view_layers:
    print("view layer:", vl.name)
    for c in vl.layer_collection.children:
        print("  ", c.name, "excluded=", c.exclude)
