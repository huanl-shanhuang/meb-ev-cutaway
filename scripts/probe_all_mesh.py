import bpy
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    print(f"{o.name:32s} {o.users_collection[0].name:14s} z={round(o.location.z,2):5} dim=({round(o.dimensions.x,2)},{round(o.dimensions.y,2)},{round(o.dimensions.z,2)}) hr={o.hide_render}")
