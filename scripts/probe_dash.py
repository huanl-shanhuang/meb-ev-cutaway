import bpy, mathutils
for n in ["SteeringWheel_方向盘","SteeringColumn_转向柱","Dashboard_仪表台","Dashboard_Pad","CenterConsole_Base","CenterConsole_Armrest"]:
    o = bpy.data.objects.get(n)
    if not o: print(n,"MISSING"); continue
    print(n, "loc=", [round(v,3) for v in o.location], "rot=", [round(v,2) for v in o.rotation_euler],
          "dim=", [round(v,3) for v in o.dimensions], "hr=", o.hide_render)
# 方向盘世界矩阵
sw = bpy.data.objects.get("SteeringWheel_方向盘")
if sw:
    mw = sw.matrix_world
    print("wheel world loc:", [round(v,3) for v in mw.translation])
