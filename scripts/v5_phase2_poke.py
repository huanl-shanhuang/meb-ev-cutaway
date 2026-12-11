# -*- coding: utf-8 -*-
"""阶段2 穿壳复核：最近点有符号距离法（法线按"离车身中心更远"自动定向）"""
import bpy, json, math, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_poke.json"
CENTER = Vector((0.0, 0.0, 0.70))
TOL = 0.002   # 2mm 容差

REF = {
    "M4_BIW_PillarA_R":      ["BodyShell_R_白车身右半", "Windshield_前挡风玻璃"],
    "M4_BIW_HingePillar_R":  ["BodyShell_R_白车身右半"],
    "M4_BIW_HingeGusset_R":  ["BodyShell_R_白车身右半"],
    "M4_BIW_RoofRail_R":     ["Roof_车顶", "BodyShell_R_白车身右半"],
    "M4_BIW_RoofBow_Front":  ["Roof_车顶", "Windshield_前挡风玻璃"],
    "M4_BIW_RoofBow_Mid":    ["Roof_车顶"],
    "M4_BIW_RoofBow_Rear":   ["Roof_车顶"],
    "M4_BIW_PillarB_R":      ["BodyShell_R_白车身右半"],
    "M4_BIW_PillarC_R":      ["BodyShell_R_白车身右半"],
    "M4_BIW_WheelArch_RR":   ["BodyShell_R_白车身右半"],
    "M4_BIW_SillInner_R":    ["BodyShell_R_白车身右半"],
}

res = {"objects": [], "status": "OK", "errors": []}
try:
    bpy.context.view_layer.update()
    for name, refs in REF.items():
        ob = bpy.data.objects.get(name)
        if not ob:
            res["objects"].append({"name": name, "missing": True})
            continue
        shells = [bpy.data.objects.get(r) for r in refs]
        shells = [s for s in shells if s]
        verts = ob.data.vertices
        step = max(1, len(verts) // 800)
        idxs = list(range(0, len(verts), step))
        worst = -1e9
        worst_co = None
        worst_ref = None
        n_out = 0
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            best = None
            for s in shells:
                mwi = s.matrix_world.inverted()
                pl = mwi @ pw
                ok, loc, nor, ix = s.closest_point_on_mesh(pl)
                if not ok:
                    continue
                # 法线定向：离车身中心更远的一侧为外侧
                a = (loc + nor * 0.05 - CENTER).length
                b = (loc - nor * 0.05 - CENTER).length
                if a < b:
                    nor = -nor
                sd = (pl - loc).dot(nor)
                if best is None or sd > best[0]:
                    best = (sd, s.name, pw)
            if best is None:
                continue
            sd, refname, pw = best
            if sd > worst:
                worst = sd
                worst_co = [round(c, 3) for c in pw]
                worst_ref = refname
            if sd > TOL:
                n_out += 1
        res["objects"].append({
            "name": name,
            "sampled": len(idxs),
            "max_signed_mm": round(worst * 1000, 1),
            "beyond_tol": n_out,
            "worst_at": worst_co,
            "worst_ref": worst_ref,
        })
    res["tol_mm"] = TOL * 1000
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("POKE_DONE", res["status"])