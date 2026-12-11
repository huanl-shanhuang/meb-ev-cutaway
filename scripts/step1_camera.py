import bpy, json, time
from mathutils import Vector

sc = bpy.context.scene
# 1) 现状摸底
info = {
    "engine": sc.render.engine,
    "device": sc.cycles.device if sc.render.engine == 'CYCLES' else None,
    "res": [sc.render.resolution_x, sc.render.resolution_y],
    "samples": sc.cycles.samples,
    "view_transform": sc.view_settings.view_transform,
    "exposure": sc.view_settings.exposure,
    "gamma": sc.view_settings.gamma,
    "cameras": [(c.name, [round(v,2) for v in c.location]) for c in sc.objects if c.type == 'CAMERA'],
    "world": sc.world.name if sc.world else None,
    "anno": [o.name for o in bpy.data.collections.get("ANNO_结构标注", sc.collection).objects],
}
print(json.dumps(info, ensure_ascii=False, indent=1))

# 2) 建一个前右 3/4 低机位相机
cam = bpy.data.objects.get("Cam_RefCutaway")
if cam is None:
    cd = bpy.data.cameras.new("Cam_RefCutaway")
    cam = bpy.data.objects.new("Cam_RefCutaway", cd)
    sc.collection.objects.link(cam)

eye = Vector((2.75, -4.35, 1.05))
tgt = Vector((0.05, 0.0, 0.55))
cam.location = eye
cam.rotation_euler = (tgt - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42.0
cam.data.clip_start = 0.05
cam.data.clip_end = 100.0
sc.camera = cam

# 3) ANNO 里遗留的 3D 标注先隐藏（地面会遮挡下方文字）
for o in bpy.data.collections.get("ANNO_结构标注", sc.collection).objects:
    o.hide_set(True)

bpy.context.view_layer.update()

# 4) 小样渲染
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.cycles.samples = 24
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_ref_preview.png"
t = time.time()
bpy.ops.render.render(write_still=True)
print("rendered %.1fs" % (time.time() - t))
