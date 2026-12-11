# -*- coding: utf-8 -*-
"""查左侧蒙皮对象真实名称与包围盒"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_left_skin.json"
res = {"status": "OK", "errors": [], "objs": []}
try:
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        n = o.name
        if any(k in n for k in ("左", "_L_", "_FL", "_RL", "_L")):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = [round(min(p[i] for p in bb), 3) for i in range(3)]
            hi = [round(max(p[i] for p in bb), 3) for i in range(3)]
            if lo[1] > -0.2:      # 只看确实在左侧（Y>0）的
                res["objs"].append({"name": n, "lo": lo, "hi": hi,
                                    "hide_render": o.hide_render})
    res["objs"].sort(key=lambda d: d["name"])
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("LEFT_SKIN_DONE", res["status"], len(res["objs"]))