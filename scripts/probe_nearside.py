import bpy
for o in bpy.context.scene.objects:
    if o.hide_get() or o.hide_render: continue
    if o.type not in ('MESH','CURVE'): continue
    if o.location.y < -0.45:
        print(f"{o.name:32s} coll={o.users_collection[0].name:16s} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
