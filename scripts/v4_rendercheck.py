# -*- coding: utf-8 -*-
import bpy, json
sc = bpy.context.scene
r = sc.render
out = {
 "use_border": r.use_border, "use_crop_to_border": r.use_crop_to_border,
 "border": [r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y],
 "res": [r.resolution_x, r.resolution_y, r.resolution_percentage],
 "frame": [sc.frame_start, sc.frame_end, sc.frame_current],
 "camera": sc.camera.name,
}
# 相机在 1600x900 下对几个关键零件的屏幕归一化坐标
from bpy_extras.object_utils import world_to_camera_view
cam = sc.camera
for nm in ["SeatRear_Cushion", "SeatFL_Cushion", "Wheel_FR_右前车轮", "Cam_Structure_LowRight"]:
    o = bpy.data.objects.get(nm)
    if o:
        co = world_to_camera_view(sc, cam, o.matrix_world.translation)
        out[nm] = [round(co.x,3), round(co.y,3), round(co.z,3)]
print("R:" + json.dumps(out, ensure_ascii=False))