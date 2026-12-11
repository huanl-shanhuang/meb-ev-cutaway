# -*- coding: utf-8 -*-
"""阶段2 穿壳终判 v2：外蒙皮包络法（蒙皮集合已扩全，含车门/车窗/尾门）"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_envelope2.json"
TOL = 0.003

SIDE_SKIN = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
             "Fender_FR_右前翼子板", "Fender_RR_右后翼子板", "Glass_FR_右前车窗",
             "Glass_RR_右后车窗", "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠",
             "Tailgate_尾门", "Hood_引擎盖", "Roof_车顶"]
TOP_SKIN = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
            "BodyShell_L_白车身左半", "Tailgate_尾门", "Glass_RR_右后车窗",
            "Glass_RL_左后车窗", "Door_RR_右后车门", "Door_RL_左后车门"]

SIDE_BEAMS = ["M4_BIW_PillarA_R", "M4_BIW_HingePillar_R", "M4_BIW_HingeGusset_R",
              "M4_BIW_PillarB_R", "M4_BIW_PillarC_R", "M4_BIW_WheelArch_RR",
              "M4_BIW_SillInner_R"]
TOP_BEAMS = ["M4_BIW_RoofRail_R", "M4_BIW_RoofBow_Front", "M4_BIW_RoofBow_Mid",
             "M4_BIW_RoofBow_Rear"]

res = {"status": "OK", "errors": [], "objects": [], "tol_mm": TOL * 1000}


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
    side_objs = [bpy.data.objects[n] for n in SIDE_SKIN if bpy.data.objects.get(n)]
    top_objs = [bpy.data.objects[n] for n in TOP_SKIN if bpy.data.objects.get(n)]

    for name in SIDE_BEAMS:
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        verts = ob.data.vertices
        step = max(1, len(verts) // 1200)
        idxs = list(range(0, len(verts), step))
        n_out, n_open, worst = 0, 0, -1e9
        worst_co, worst_ref = None, None
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            h = first_hit(side_objs, Vector((pw.x, -3.0, pw.z)), Vector((0, 1, 0)))
            if h is None:
                n_open += 1
                continue
            d = h[1].y - pw.y
            if d > worst:
                worst = d; worst_co = [round(c, 3) for c in pw]; worst_ref = h[2]
            if d > TOL:
                n_out += 1
        res["objects"].append({"name": name, "mode": "side", "sampled": len(idxs),
                               "outside": n_out, "opening": n_open,
                               "max_out_mm": round(worst * 1000, 1),
                               "worst_at": worst_co, "worst_ref": worst_ref})

    for name in TOP_BEAMS:
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        verts = ob.data.vertices
        step = max(1, len(verts) // 1200)
        idxs = list(range(0, len(verts), step))
        n_out, n_open, worst = 0, 0, -1e9
        worst_co, worst_ref = None, None
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            h = first_hit(top_objs, Vector((pw.x, pw.y, 3.0)), Vector((0, 0, -1)))
            if h is None:
                n_open += 1
                continue
            d = pw.z - h[1].z
            if d > worst:
                worst = d; worst_co = [round(c, 3) for c in pw]; worst_ref = h[2]
            if d > TOL:
                n_out += 1
        res["objects"].append({"name": name, "mode": "top", "sampled": len(idxs),
                               "outside": n_out, "opening": n_open,
                               "max_out_mm": round(worst * 1000, 1),
                               "worst_at": worst_co, "worst_ref": worst_ref})

    # C 柱顶端细查
    ob = bpy.data.objects.get("M4_BIW_PillarC_R")
    if ob:
        zs = [(ob.matrix_world @ v.co) for v in ob.data.vertices]
        top_v = max(zs, key=lambda p: p.z)
        h = first_hit(top_objs, Vector((top_v.x, top_v.y, 3.0)), Vector((0, 0, -1)))
        res["pillarC_top"] = {
            "top_vertex": [round(c, 3) for c in top_v],
            "skin_z": round(h[1].z, 3) if h else None,
            "skin_obj": h[2] if h else None,
            "excess_mm": round((top_v.z - h[1].z) * 1000, 1) if h else None,
        }
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("ENVELOPE2_DONE", res["status"])