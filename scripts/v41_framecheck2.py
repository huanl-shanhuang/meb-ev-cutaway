import bpy, json
sc = bpy.context.scene
mods = [bpy.data.objects.get("Module_01_电池模组01"), bpy.data.objects.get("BodyShell_L_白车身左半")]
res = {"frame_now": sc.frame_current, "frame_end": sc.frame_end, "frame_start": sc.frame_start,
       "has_anim": bool(bpy.data.actions), "n_actions": len(bpy.data.actions)}
# 当前帧关键件 Z
zz = {}
for o in mods:
    if o:
        zz[o.name] = round(o.matrix_world.translation.z, 3)
res["z_now"] = zz
# 对比 frame 1
sc.frame_set(1); bpy.context.view_layer.update()
sc.frame_set(1); bpy.context.view_layer.update()
zz1 = {o.name: round(o.matrix_world.translation.z, 3) for o in mods if o}
res["z_frame1"] = zz1
res["frame_after_probe"] = sc.frame_current
print("F:" + json.dumps(res, ensure_ascii=False))