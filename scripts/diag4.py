import bpy
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 16
hidden = []
for o in sc.objects:
    if o.type not in ('CAMERA', 'LIGHT'):
        o.hide_render = True; hidden.append(o)
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_diag_hr.png"
bpy.ops.render.render(write_still=True)
for o in hidden:
    o.hide_render = False
print("hide_render diag, n=", len(hidden))
