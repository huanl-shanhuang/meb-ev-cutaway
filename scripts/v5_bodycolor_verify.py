import bpy, json

scene = bpy.context.scene
out = {}
names = ["Bumper_Front_前保险杠", "Fender_FR_右前翼子板", "Fender_RR_右后翼子板",
         "Grille_Front_前格栅", "Hood_引擎盖", "Intake_Center_前下进气口",
         "Intake_L_左前进气口", "Intake_R_右前进气口", "Lip_Front_前唇"]
out["nine"] = {}
for n in names:
    o = scene.objects.get(n)
    out["nine"][n] = ([s.material.name if s.material else None for s in o.material_slots]
                      if o else "MISSING")

gu = bpy.data.materials.get("MAT_V42_UltraGhost")
cb = bpy.data.materials.get("MAT_Cutaway_Body")
out["ultraghost"] = {"users": gu.users if gu else None,
                     "fake_user": gu.use_fake_user if gu else None}
out["cutaway_body_users"] = cb.users if cb else None

out["frame"] = scene.frame_current
out["playing"] = [w.screen.name for w in bpy.context.window_manager.windows
                  if w.screen and w.screen.is_animation_playing]
out["active_cam"] = scene.camera.name if scene.camera else None
out["res"] = [scene.render.resolution_x, scene.render.resolution_y]
out["samples"] = scene.cycles.samples
out["file"] = bpy.data.filepath
out["m4_biw_count"] = len([o for o in scene.objects if o.name.startswith("M4_BIW_")])

p = r"D:\豆包输出\MEB_EV_Model\_v5_bodycolor_verify.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("WROTE", p)