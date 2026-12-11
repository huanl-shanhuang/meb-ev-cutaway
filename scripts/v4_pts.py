# -*- coding: utf-8 -*-
import bpy, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
cam = sc.camera
pts = {
 "front_tip(2.13,0,0.6)": (2.13, 0.0, 0.6),
 "rear_tip(-2.13,0,0.6)": (-2.13, 0.0, 0.6),
 "right_side(0,-0.905,0.6)": (0.0, -0.905, 0.6),
 "left_side(0,0.905,0.6)": (0.0, 0.905, 0.6),
 "roof(0,0,1.45)": (0.0, 0.0, 1.45),
 "ground_front(2.13,-0.9,0)": (2.13, -0.9, 0.0),
 "ground_rear(-2.13,-0.9,0)": (-2.13, -0.9, 0.0),
}
out = {}
for k, p in pts.items():
    co = world_to_camera_view(sc, cam, Vector(p))
    out[k] = [round(co.x, 3), round(co.y, 3), round(co.z, 3)]
print("PTS:" + json.dumps(out, ensure_ascii=False))