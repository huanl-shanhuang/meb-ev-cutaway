# -*- coding: utf-8 -*-
"""阶段2.1 设计前探针：车顶后角 / 车顶边梁外沿 / 后横梁 / C柱底部 蒙皮实测"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_p21_probe.json"
res = {"status": "OK", "errors": []}

TOP_SKIN = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
            "BodyShell_L_白车身左半", "Tailgate_尾门", "Glass_RR_右后车窗",
            "Glass_RL_左后车窗", "Door_RR_右后车门", "Door_RL_左后车门"]
SIDE_SKIN = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
             "Fender_FR_右前翼子板", "Fender_RR_右后翼子板", "Glass_FR_右前车窗",
             "Glass_RR_右后车窗", "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠",
             "Tailgate_尾门", "Hood_引擎盖", "Roof_车顶"]


def first_hit(objs, origin, direction):
    best = None
    for t in objs:
        mwi = t.matrix_world.inverted()
        ol = mwi @ origin
        dl = (mwi.to_3x3() @ direction).normalized()
        try:
            hit, loc, nor, ix = t.ray_cast(ol, dl)
        except Exception:
            hit = False
        if hit:
            wl = t.matrix_world @ loc
            dist = (wl - origin).length
            if best is None or dist < best[0]:
                best = (dist, wl, t.name)
    return best


try:
    bpy.context.view_layer.update()
    # 0) 候选后窗/尾门对象名
    cand = []
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        n = o.name
        if any(k in n for k in ("Glass", "玻璃", "窗", "Backlight", "Tailgate", "尾门", "Roof", "车顶")):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = [round(min(p[i] for p in bb), 3) for i in range(3)]
            hi = [round(max(p[i] for p in bb), 3) for i in range(3)]
            cand.append({"name": n, "lo": lo, "hi": hi, "hide_render": o.hide_render})
    res["glass_candidates"] = cand

    top = [bpy.data.objects[n] for n in TOP_SKIN if bpy.data.objects.get(n)]
    side = [bpy.data.objects[n] for n in SIDE_SKIN if bpy.data.objects.get(n)]
    # 把候选后窗也加入顶向蒙皮集合
    for c in cand:
        if ("Tailgate" in c["name"] or "尾门" in c["name"] or "Backlight" in c["name"]
                or ("Glass" in c["name"] and "Rear" in c["name"])):
            o = bpy.data.objects.get(c["name"])
            if o and o not in top:
                top.append(o)

    def sz(x, y):
        h = first_hit(top, Vector((x, y, 3.0)), Vector((0, 0, -1)))
        return (round(h[1].z, 4) if h else None, h[2] if h else None)

    def sy(x, z, sgn=-1):
        o = Vector((x, -3.0 if sgn < 0 else 3.0, z))
        d = Vector((0, 1 if sgn < 0 else -1, 0))
        h = first_hit(side, o, d)
        return (round(h[1].y, 4) if h else None, h[2] if h else None)

    # 1) 车顶边梁外沿 Y=-0.5525 蒙皮高度
    res["rail_outer"] = [{"x": round(0.04 - 0.02 * i, 2), "z": sz(0.04 - 0.02 * i, -0.5525)[0],
                          "obj": sz(0.04 - 0.02 * i, -0.5525)[1]} for i in range(0, 78)]
    # 2) C 柱顶部区域 Y=-0.52
    res["cpillar_top"] = [{"x": round(-1.30 - 0.01 * i, 2), "z": sz(-1.30 - 0.01 * i, -0.52)[0],
                           "obj": sz(-1.30 - 0.01 * i, -0.52)[1]} for i in range(0, 31)]
    # 3) 三根车顶横梁沿 Y 的蒙皮高度
    for tag, x in (("bowF", 0.04), ("bowM", -0.22), ("bowR", -1.42)):
        res[tag] = [{"y": round(-0.60 + 0.05 * j, 2), "z": sz(x, -0.60 + 0.05 * j)[0]}
                    for j in range(0, 25)]
    # 4) C 柱底部区域侧向蒙皮 Y
    res["cpillar_bottom_side"] = [{"x": round(-1.50 - 0.02 * i, 2),
                                   "y_z072": sy(-1.50 - 0.02 * i, 0.72)[0],
                                   "y_z060": sy(-1.50 - 0.02 * i, 0.60)[0]}
                                  for i in range(0, 16)]
    # 5) 后轮拱实际几何（中心/半径/厚度）
    arch = bpy.data.objects.get("M4_BIW_WheelArch_RR")
    if arch:
        ws = [arch.matrix_world @ v.co for v in arch.data.vertices]
        res["arch_bbox"] = {"lo": [round(min(p[i] for p in ws), 4) for i in range(3)],
                            "hi": [round(max(p[i] for p in ws), 4) for i in range(3)]}
    # 6) 铰链柱顶端区域：仪表台包围盒 & 前纵梁后端
    dash = bpy.data.objects.get("Dashboard_仪表台")
    if dash:
        bb = [dash.matrix_world @ Vector(c) for c in dash.bound_box]
        res["dash_bbox"] = {"lo": [round(min(p[i] for p in bb), 4) for i in range(3)],
                            "hi": [round(max(p[i] for p in bb), 4) for i in range(3)]}
    for n in ("OPT_Front_BIW_UpperRail_-0.56", "SillRail_R"):
        o = bpy.data.objects.get(n)
        if o:
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            res["bbox_" + n] = {"lo": [round(min(p[i] for p in bb), 4) for i in range(3)],
                                "hi": [round(max(p[i] for p in bb), 4) for i in range(3)]}
    # 7) 电芯阵列顶部高度
    zmax = -1e9
    ymin, ymax = 1e9, -1e9
    for o in bpy.data.objects:
        if o.name.startswith("Module_") or o.name.startswith("Cell_"):
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            zmax = max(zmax, max(p.z for p in bb))
            ymin = min(ymin, min(p.y for p in bb))
            ymax = max(ymax, max(p.y for p in bb))
    res["cells"] = {"z_top": round(zmax, 4), "y_min": round(ymin, 4), "y_max": round(ymax, 4)}
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("P21_PROBE_DONE", res["status"])