# -*- coding: utf-8 -*-
"""阶段2 小样渲染：1280x720 / 64 采样"""
import bpy, os, json, traceback
OUT = r"D:\豆包输出\MEB_EV_Model\MEB_EV_v5_M4_phase2_preview.png"
RES = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_render.json"
res = {"status": "OK", "errors": []}
try:
    sc = bpy.context.scene
    sc.frame_set(1)
    cam = bpy.data.objects.get("Cam_Structure_LowRight")
    if cam:
        sc.camera = cam
    bpy.context.view_layer.update()
    sc.render.engine = 'CYCLES'
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    res["png"] = OUT
    res["size"] = os.path.getsize(OUT)
    res["m4_biw"] = len([o for o in bpy.data.objects if o.name.startswith("M4_BIW_")])
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())
with open(RES, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("PHASE2_RENDER_DONE", res["status"])