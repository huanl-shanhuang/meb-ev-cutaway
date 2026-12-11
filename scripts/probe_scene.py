import bpy
c = bpy.data.collections.get("Scene_场景")
if c:
    for o in c.objects:
        print(f"{o.name:34s} type={o.type:6s} hide_render={o.hide_render} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
