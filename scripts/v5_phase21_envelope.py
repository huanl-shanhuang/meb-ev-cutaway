# -*- coding: utf-8 -*-
"""阶段2.1 穿壳终判：外蒙皮包络法（左右两侧 + 车顶梁）"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_phase21_envelope.json"
TOL = 0.003

SIDE_SKIN = ["BodyShell_R_白车身右半", "BodyShell_L_白车身左半",
             "Door_FR_右前车门", "Door_FL_左前车门",
             "Door_RR_右后车门", "Door_RL_左后车门",
             "Fender_FR_右前翼子板", "Fender_FL_左前翼子板",
             "Fender_RR_右后翼子板", "Fender_RL_左后翼子板",
             "Glass_FR_右前车窗", "Glass_FL_左前车窗",
             "Glass_RR_右后车窗", "Glass_RL_左后车窗",
             "QuarterGlass_R_右后侧窗", "QuarterGlass_L_左后侧窗",
             "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠",
             "Tailgate_尾门", "Hood_引擎盖", "Roof_车顶",
             "RearGlass_后挡风玻璃"]
TOP_SKIN = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
            "BodyShell_L_白车身左半", "Tailgate_尾门", "RearGlass_后挡风玻璃",
            "Glass_RR_右后车窗", "Glass_RL_左后车窗",
            "Door_RR_右后车门", "Door_RL_左后车门",
            "QuarterGlass_R_右后侧窗", "QuarterGlass_L_左后侧窗"]

# 侧向梁：右侧从 -Y 打，左侧从 +Y 打
SIDE_BEAMS_R = ["M4_BIW_PillarA_R", "M4_BIW_HingePillar_R", "M4_BIW_HingeGusset_R",
                "M4_BIW_PillarB_R", "M4_BIW_PillarC_R", "M4_BIW_WheelArch_RR",
                "M4_BIW_SillInner_R"]
SIDE_BEAMS_L = ["M4_BIW_PillarA_L", "M4_BIW_HingePillar_L", "M4_BIW_HingeGusset_L",
                "M4_BIW_PillarB_L", "M4_BIW_PillarC_L", "M4_BIW_WheelArch_RL",
                "M4_BIW_SillInner_L"]
TOP_BEAMS = ["M4_BIW_RoofRail_R", "M4_BIW_RoofRail_L",
             "M4_BIW_RoofBow_Front", "M4_BIW_RoofBow_Mid", "M4_BIW_RoofBow_Rear"]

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

    for names, sgn in ((SIDE_BEAMS_R, -1.0), (SIDE_BEAMS_L, 1.0)):
        for name in names:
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
                o = Vector((pw.x, -3.0 if sgn < 0 else 3.0, pw.z))
                h = first_hit(side_objs, o, Vector((0, 1.0 if sgn < 0 else -1.0, 0)))
                if h is None:
                    n_open += 1
                    continue
                d = (h[1].y - pw.y) * (-sgn)   # >0 表示顶点在蒙皮之外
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
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("P21_ENV_DONE", res["status"])