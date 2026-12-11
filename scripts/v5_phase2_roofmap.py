# -*- coding: utf-8 -*-
"""车顶外蒙皮高度图 + A柱复判（排除挡风玻璃避免掠射误判）"""
import bpy, json, traceback
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model\_v5_phase2_roofmap.json"
TOP_SKIN = ["Roof_车顶", "Windshield_前挡风玻璃", "BodyShell_R_白车身右半",
            "BodyShell_L_白车身左半", "Tailgate_尾门", "Glass_RR_右后车窗",
            "Glass_RL_左后车窗", "Door_RR_右后车门", "Door_RL_左后车门"]
SIDE_NOWINDSHIELD = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
                     "Fender_FR_右前翼子板", "Fender_RR_右后翼子板",
                     "Glass_FR_右前车窗", "Glass_RR_右后车窗",
                     "Bumper_Front_前保险杠", "Bumper_Rear_后保险杠", "Tailgate_尾门"]

res = {"status": "OK", "errors": []}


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
    top = [bpy.data.objects[n] for n in TOP_SKIN if bpy.data.objects.get(n)]
    side = [bpy.data.objects[n] for n in SIDE_NOWINDSHIELD if bpy.data.objects.get(n)]

    # 1) 车顶蒙皮高度图
    rows = []
    xs = [round(-1.6 + 0.1 * i, 2) for i in range(19)]     # -1.6 .. 0.2
    ys = [round(-0.70 + 0.10 * j, 2) for j in range(8)]    # -0.70 .. 0.0
    for y in ys:
        row = []
        for x in xs:
            h = first_hit(top, Vector((x, y, 3.0)), Vector((0, 0, -1)))
            row.append(round(h[1].z, 3) if h else None)
        rows.append({"y": y, "z": row})
    res["roofmap"] = {"xs": xs, "rows": rows}

    # 2) A 柱复判（排除挡风玻璃）
    ob = bpy.data.objects.get("M4_BIW_PillarA_R")
    if ob:
        verts = ob.data.vertices
        step = max(1, len(verts) // 900)
        idxs = list(range(0, len(verts), step))
        n_out, n_open, worst = 0, 0, -1e9
        worst_co = None
        for i in idxs:
            pw = ob.matrix_world @ verts[i].co
            h = first_hit(side, Vector((pw.x, -3.0, pw.z)), Vector((0, 1, 0)))
            if h is None:
                n_open += 1
                continue
            d = h[1].y - pw.y
            if d > worst:
                worst = d
                worst_co = [round(c, 3) for c in pw]
            if d > 0.003:
                n_out += 1
        res["pillarA_recheck"] = {"sampled": len(idxs), "outside": n_out,
                                  "opening": n_open,
                                  "max_out_mm": round(worst * 1000, 1),
                                  "worst_at": worst_co}

    # 3) C 柱顶部与车顶边梁尾端在蒙皮上的实际高度
    probe = {}
    for label, (x, y) in {"C柱顶(-1.08,-0.53)": (-1.08, -0.53),
                          "C柱顶外沿(-1.12,-0.53)": (-1.12, -0.53),
                          "C柱中(-1.38,-0.63)": (-1.38, -0.63),
                          "边梁尾(-1.44,-0.52)": (-1.44, -0.52),
                          "边梁中(-0.70,-0.52)": (-0.70, -0.52),
                          "边梁前(0.04,-0.52)": (0.04, -0.52)}.items():
        h = first_hit(top, Vector((x, y, 3.0)), Vector((0, 0, -1)))
        probe[label] = {"skin_z": round(h[1].z, 3) if h else None,
                        "obj": h[2] if h else None}
    res["skin_probe"] = probe
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("ROOFMAP_DONE", res["status"])