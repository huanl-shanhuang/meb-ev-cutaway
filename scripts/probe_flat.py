import bpy
for o in bpy.context.scene.objects:
    if o.type not in ('MESH', 'CURVE'): continue
    dx, dy, dz = o.dimensions
    # 又大又扁的板件
    if dx > 2.5 and dz < 0.12 and o.location.z > 1.1:
        print(f"FLAT {o.name:30s} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]} hide={o.hide_get()}")
