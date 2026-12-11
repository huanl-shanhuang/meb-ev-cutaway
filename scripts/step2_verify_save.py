# -*- coding: utf-8 -*-
import bpy, json, os
sc = bpy.context.scene
out = {"blend": bpy.data.filepath, "checks": {}}
for n in ["Carpet", "SillRail_R", "BodyShell_L_白车身左半", "BodyShell_R_白车身右半"]:
    o = bpy.data.objects.get(n)
    if o:
        out["checks"][n] = {"hide_render": o.hide_render,
            "alpha": [ (s.material.diffuse_color[3] if s.material else None) for s in o.material_slots]}
for mn in ["MAT_Body", "MAT_BodyCut", "MAT_Cutaway_Body"]:
    m = bpy.data.materials.get(mn)
    if m:
        out["checks"][mn] = {"alpha": m.diffuse_color[3],
            "method": getattr(m, "surface_render_method", getattr(m, "blend_method", "?"))}
out["camera"] = {"name": sc.camera.name, "loc": list(sc.camera.location), "lens": sc.camera.data.lens}
bpy.ops.wm.save_mainfile(filepath=r"D:\豆包输出\MEB_EV_Model\MEB_EV_Structure_cutaway_v2.blend")
out["saved"] = True
print("VERIFY_JSON:" + json.dumps(out, ensure_ascii=False))
