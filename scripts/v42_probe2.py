import bpy, json
from mathutils import Vector
sc = bpy.context.scene
cam = sc.camera
dg = bpy.context.evaluated_depsgraph_get()

def ray_px(px, py, W=1600, H=900):
    fr = cam.data.view_frame(scene=sc)  # 4 corners, cam local
    # fr: [top-right, bottom-right, bottom-left, top-left]
    tr, br, bl, tl = fr
    u = px / W
    v = 1.0 - py / H
    top = tl.lerp(tr, u)
    bot = bl.lerp(br, u)
    p = bot.lerp(top, v)
    mw = cam.matrix_world
    origin = mw.translation
    direction = (mw.to_3x3() @ p).normalized()
    hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, origin, direction)
    return {"px": [px, py], "hit": bool(hit), "obj": obj.name if hit else None,
            "loc": [round(c, 3) for c in loc] if hit else None}

res = {}
res["white_triangle"] = ray_px(940, 345)
res["white_triangle2"] = ray_px(930, 380)
res["fr_wheel"] = ray_px(950, 760)
res["front_bay"] = ray_px(1150, 600)
res["battery_side"] = ray_px(700, 640)

w = {}
for n in ["StrutTopMount_L", "StrutTopMount_R", "OPT_Front_BIW_TowerRing_+0.56", "OPT_Front_BIW_TowerRing_-0.56",
          "BrakeDisc_FR_右前制动盘", "BrakeDisc_RR_右后制动盘", "BrakeCaliper_FR_右前制动卡钳",
          "SillRail_R", "Module_01_电池模组01"]:
    o = bpy.data.objects.get(n)
    if o:
        w[n] = [round(c, 3) for c in o.matrix_world.translation]
res["world"] = w
res["cam"] = [round(c, 3) for c in cam.location]
res["frame"] = sc.frame_current
res["light_bay"] = bool(bpy.data.objects.get("OPT_V42_BatteryBayLight"))
print("R:" + json.dumps(res, ensure_ascii=False))