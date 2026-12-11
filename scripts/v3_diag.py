# -*- coding: utf-8 -*-
import bpy, json
opt_bat = [o.name for o in bpy.data.objects if o.name.startswith("OPT_Bat_")]
opt_front = [o.name for o in bpy.data.objects if o.name.startswith("OPT_Front_")]
opt_seat = [o.name for o in bpy.data.objects if o.name.startswith("OPT_Seat_")]
sc = bpy.context.scene
out = {"opt_bat": len(opt_bat), "opt_front": len(opt_front), "opt_seat": len(opt_seat),
       "engine": sc.render.engine, "samples": sc.cycles.samples if sc.render.engine=='CYCLES' else None,
       "render_fp": sc.render.filepath, "blend": bpy.data.filepath,
       "objects": len(bpy.data.objects), "mats": len(bpy.data.materials)}
print("DIAG_JSON:" + json.dumps(out, ensure_ascii=False))
