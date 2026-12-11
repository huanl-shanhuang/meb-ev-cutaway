# -*- coding: utf-8 -*-
import bpy, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
cam = sc.camera
# 全场景包围盒
xs=[];ys=[];zs=[]
for o in bpy.data.objects:
    if o.type in ('MESH','CURVE') and not o.hide_render:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
lo = (min(xs),min(ys),min(zs)); hi=(max(xs),max(ys),max(zs))
corners=[]
for x in (lo[0],hi[0]):
    for y in (lo[1],hi[1]):
        for z in (lo[2],hi[2]):
            co = world_to_camera_view(sc, cam, Vector((x,y,z)))
            corners.append([round(co.x,3),round(co.y,3)])
print("BBOX:" + json.dumps({"lo":[round(v,3) for v in lo],"hi":[round(v,3) for v in hi],
      "corners":corners,
      "x_range":[min(c[0] for c in corners),max(c[0] for c in corners)],
      "y_range":[min(c[1] for c in corners),max(c[1] for c in corners)]}, ensure_ascii=False))