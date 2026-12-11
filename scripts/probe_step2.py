# -*- coding: utf-8 -*-
import bpy, json
out = {"cameras": [], "body_objs": [], "sill": []}
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        out["cameras"].append({"name": o.name, "loc": list(o.location),
                               "lens": o.data.lens})
    if o.type == 'MESH':
        mats = [s.material.name if s.material else None for s in o.material_slots]
        if any(m in ("MAT_Body", "MAT_BodyCut", "MAT_Cutaway_Body", "MAT_Cutaway_Glass") for m in mats):
            out["body_objs"].append({"name": o.name, "mats": mats,
                                     "hide_render": o.hide_render})
        if o.name in ("SillRail_R", "SillRail_L"):
            out["sill"].append({"name": o.name, "mats": mats, "hide_render": o.hide_render})
print("PROBE_JSON:" + json.dumps(out, ensure_ascii=False))
