import bpy
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    zc = o.location.z
    if zc > 1.8 and (o.dimensions.x > 4 or o.dimensions.y > 4):
        print(f"{o.name:34s} coll={o.users_collection[0].name:16s} hide_r={o.hide_render} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
print("---all big horizontal slabs---")
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    if o.dimensions.x > 3 and o.dimensions.z < 0.1:
        print(f"{o.name:34s} coll={o.users_collection[0].name:16s} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
