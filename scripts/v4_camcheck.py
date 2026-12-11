# -*- coding: utf-8 -*-
import bpy, json
sc = bpy.context.scene
cam = bpy.data.objects.get("Cam_Structure_LowRight")
d = cam.data
out = {
 "scene_camera": sc.camera.name if sc.camera else None,
 "cam_loc": [round(x,4) for x in cam.location],
 "cam_rot_deg": [round(x,3) for x in [__import__('math').degrees(a) for a in cam.rotation_euler]],
 "cam_scale": [round(x,4) for x in cam.scale],
 "cam_parent": cam.parent.name if cam.parent else None,
 "lens": d.lens, "sensor_width": d.sensor_width, "sensor_fit": d.sensor_fit, "shift_x": d.shift_x, "shift_y": d.shift_y,
 "res": [sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
 "pixel_aspect": [sc.render.pixel_aspect_x, sc.render.pixel_aspect_y],
 "constraints": [(c.type, c.name) for c in cam.constraints],
}
# 检查是否有空物体缩放过
emps = {o.name: [round(v,4) for v in o.scale] for o in bpy.data.objects if o.type=='EMPTY' and tuple(round(v,3) for v in o.scale)!=(1.0,1.0,1.0)}
out["scaled_empties"] = emps
print("CAM:" + json.dumps(out, ensure_ascii=False))