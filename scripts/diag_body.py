import bpy, time
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 24
body = bpy.data.collections.get("Body_车身")
hidden = []
for o in body.objects:
    if o.hide_get(): continue
    o.hide_set(True); hidden.append(o)
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_diag_body.png"
bpy.ops.render.render(write_still=True)
# 恢复
for o in hidden:
    o.hide_set(False)
print("diag rendered; body restored", len(hidden))
