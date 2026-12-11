import bpy, json
from mathutils import Vector
sc = bpy.context.scene
cam = sc.camera
dg = bpy.context.evaluated_depsgraph_get()

def bbox_cy(o):
    w = [o.matrix_world @ Vector(c) for c in o.bound_box]
    ys = [v.y for v in w]; zs = [v.z for v in w]
    return round(sum(ys)/8.0, 4), round(min(ys), 4), round(max(ys), 4), round(min(zs), 4), round(max(zs), 4)

out = {"brake": {}}
for n in ["BrakeDisc_FR_右前制动盘", "BrakeDisc_RR_右后制动盘",
          "BrakeCaliper_FR_右前制动卡钳", "BrakeCaliper_RR_右后制动卡钳",
          "BrakeDisc_FL_左前制动盘", "BrakeCaliper_FL_左前制动卡钳"]:
    o = bpy.data.objects.get(n)
    if o:
        cy, y0, y1, z0, z1 = bbox_cy(o)
        out["brake"][n] = {"cy": cy, "y_min": y0, "y_max": y1, "z_range": [z0, z1]}

def ray_px(px, py, W=1600, H=900):
    fr = cam.data.view_frame(scene=sc)
    tr, br, bl, tl = fr
    u = px / W; v = 1.0 - py / H
    p = bl.lerp(br, u).lerp(tl.lerp(tr, u), v)
    mw = cam.matrix_world
    hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, mw.translation, (mw.to_3x3() @ p).normalized())
    return {"hit": bool(hit), "obj": obj.name if hit else None,
            "loc": [round(c, 3) for c in loc] if hit else None}

out["ray_windshield_tri_1"] = ray_px(940, 345)
out["ray_windshield_tri_2"] = ray_px(900, 300)
out["ray_windshield_tri_3"] = ray_px(1000, 380)
out["ray_fr_wheel_center"] = ray_px(950, 760)
out["ray_fr_wheel_rim"] = ray_px(920, 700)
out["frame"] = sc.frame_current
out["cam"] = [round(c, 3) for c in cam.location]
o = bpy.data.objects.get("OPT_V43_RearQuarterFill")
out["rear_fill"] = bool(o)
g = bpy.data.materials.get("MAT_Cutaway_Glass")
if g:
    b = next((n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    out["glass"] = {"rough": round(b.inputs['Roughness'].default_value, 3),
                    "coat": round(b.inputs['Coat Weight'].default_value, 3) if 'Coat Weight' in b.inputs else None}
print("V:" + json.dumps(out, ensure_ascii=False))