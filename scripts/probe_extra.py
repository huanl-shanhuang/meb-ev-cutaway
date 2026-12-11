import bpy
SKIP = {"Body_车身","Chassis_底盘","Battery_电池","Drive_三电","FrontAxle_前轴","RearAxle_后轴","Interior_内饰"}
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    col = o.users_collection[0].name
    if col in SKIP: continue
    print(f"{o.name:34s} {col:16s} hr={o.hide_render} loc={[round(v,2) for v in o.location]} dim={[round(v,2) for v in o.dimensions]}")
