# -*- coding: utf-8 -*-
"""左侧误报排查：对指定 (x,z) 从 +Y 向 -Y 打射线，遍历全场景网格，列出所有命中"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_left_debug.json"
PTS = [(0.591, 1.078), (0.778, 0.383), (-0.155, 0.35), (-0.237, 0.298), (0.251, 1.267)]
res = {"status": "OK", "errors": [], "probes": []}
try:
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for (x, z) in PTS:
        o = Vector((x, 3.0, z))
        d = Vector((0, -1, 0))
        hits = []
        for t in meshes:
            mwi = t.matrix_world.inverted()
            ol = mwi @ o
            dl = (mwi.to_3x3() @ d).normalized()
            try:
                hit, loc, nor, ix = t.ray_cast(ol, dl)
            except Exception:
                hit = False
            if hit:
                wl = t.matrix_world @ loc
                hits.append({"obj": t.name, "y": round(wl.y, 4)})
        hits.sort(key=lambda h: -h["y"])
        res["probes"].append({"x": x, "z": z, "hits": hits[:12]})
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("LEFT_DEBUG_DONE", res["status"])