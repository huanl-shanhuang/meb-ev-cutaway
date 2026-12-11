import bpy, time
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 24

hide_groups = ["Interior_内饰","Chassis_底盘","Battery_电池","Drive_三电","FrontAxle_前轴",
               "RearAxle_后轴","Helpers_约束目标","Labels_标签","ANNO_结构标注","Scene_场景","Systems_系统"]
hidden = []
for gname in hide_groups:
    g = bpy.data.collections.get(gname)
    if not g: continue
    for o in g.objects:
        if not o.hide_get():
            o.hide_set(True); hidden.append(o)
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_diag_bodyonly.png"
bpy.ops.render.render(write_still=True)
for o in hidden:
    o.hide_set(False)
print("body-only diag, hidden", len(hidden))
