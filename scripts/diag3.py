import bpy
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 16
hidden = []
for o in sc.objects:
    if not o.hide_get() and o.type not in ('CAMERA', 'LIGHT'):
        o.hide_set(True); hidden.append(o)
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_diag_all.png"
bpy.ops.render.render(write_still=True)
for o in hidden:
    o.hide_set(False)
print("all-hidden diag, hidden", len(hidden))
