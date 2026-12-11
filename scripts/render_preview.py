import bpy, time
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 24
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_ref_p2.png"
t = time.time()
bpy.ops.render.render(write_still=True)
print("rendered %.1fs" % (time.time() - t))
