# -*- coding: utf-8 -*-
import bpy, json
sc = bpy.context.scene
d = bpy.data.objects.get("Dashboard_Pad")
out = {
  "blend": bpy.data.filepath,
  "objects": len(bpy.data.objects),
  "mats": len(bpy.data.materials),
  "dash_scale": list(d.scale) if d else None,
  "dash_loc": list(d.location) if d else None,
  "dash_dims": list(d.dimensions) if d else None,
  "engine": sc.render.engine,
  "view_transform": sc.view_settings.view_transform,
  "camera": sc.camera.name if sc.camera else None,
  "lights": [o.name for o in bpy.data.objects if o.type == 'LIGHT'],
}
print("PROBE:" + json.dumps(out, ensure_ascii=False))