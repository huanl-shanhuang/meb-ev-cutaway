import bpy, json
sc = bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()
mod1 = bpy.data.objects.get("Module_01_电池模组01")
body_l = bpy.data.objects.get("BodyShell_L_白车身左半")
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("RESAVE:" + json.dumps({
 "file": bpy.data.filepath,
 "frame": sc.frame_current,
 "mod1_z": round(mod1.matrix_world.translation.z, 3) if mod1 else None,
 "body_z": round(body_l.matrix_world.translation.z, 3) if body_l else None,
}, ensure_ascii=False))