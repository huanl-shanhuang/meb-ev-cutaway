# -*- coding: utf-8 -*-
"""
阶段2 穿壳终判：外蒙皮包络法
思路：对每个新顶点，从车外沿 -Y（或 +Z）方向打射线，取「外蒙皮」首次命中位置，
     若顶点比该命中面更靠外，则判定穿出；若无任何蒙皮命中（真实开口），记为 opening 跳过。
"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_envelope.json"
TOL = 0.003

SIDE_SKIN = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
             "Fender_FR_右前翼子板", "Fender_RR_右后翼子板", "Glass_FR_右前车窗",
             "Glass_RR_右后车窗", "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠",
             "Tailgate_尾门", "Windshield_前挡风玻璃", "Hood_引擎盖", "Roof_车顶"]
TOP_SKIN = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
            "BodyShell_L_白车身左半", "Tailgate_尾门"]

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
        step = max(1, len(verts) // 900)
        idxs = list(range(0, len(verts), step))
        n_out, n_open, worst = 0, 0, 0.0
        worst_co, worst_ref = None, None
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            o = Vector((pw.x, -3.0, pw.z))
            h = first_hit(side_objs, o, Vector((0, 1, 0)))
            if h is None:
                n_open += 1
                continue
            skin_y = h[1].y
            d = skin_y - pw.y          # >0 表示顶点在蒙皮之外
            if d > worst:
                worst = d
                worst_co = [round(c, 3) for c in pw]
                worst_ref = h[2]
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
        step = max(1, len(verts) // 900)
        idxs = list(range(0, len(verts), step))
        n_out, n_open, worst = 0, 0, 0.0
        worst_co, worst_ref = None, None
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            o = Vector((pw.x, pw.y, 3.0))
            h = first_hit(top_objs, o, Vector((0, 0, -1)))
            if h is None:
                n_open += 1
                continue
            skin_z = h[1].z
            d = pw.z - skin_z
            if d > worst:
                worst = d
                worst_co = [round(c, 3) for c in pw]
                worst_ref = h[2]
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
print("ENVELOPE_DONE", res["status"])