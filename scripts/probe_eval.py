import bpy
dg = bpy.context.evaluated_depsgraph_get()
for n in ["Ground_地面", "Studio_Wall_背景墙", "Studio_Softbox_顶部柔光箱", "Floor_地板"]:
    o = bpy.data.objects.get(n)
    if not o: continue
    ev = o.evaluated_get(dg)
    print(n, "obj.hide_render=", o.hide_render, "eval.hide_render=", ev.hide_render,
          "hide_viewport=", o.hide_get(), "in view layer?", o.name in [x.name for x in dg.objects])
print("scene:", bpy.context.scene.name, "render engine:", bpy.context.scene.render.engine)
# 检查是否存在第二个场景
for s in bpy.data.scenes:
    print("scene:", s.name, "objects:", len(s.objects))
