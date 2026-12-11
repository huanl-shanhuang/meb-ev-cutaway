import bpy, json
for coll in ["Interior_内饰", "Body_车身", "Chassis_底盘"]:
    c = bpy.data.collections.get(coll)
    if not c: continue
    print("==", coll)
    for o in c.objects:
        print(f"  {o.name:34s} hide={o.hide_get()} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
