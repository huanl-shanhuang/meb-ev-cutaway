import bpy, json, time

scene = bpy.context.scene
res = {}

# 0) 播放状态
playing = []
try:
    for win in bpy.context.window_manager.windows:
        if win.screen and win.screen.is_animation_playing:
            playing.append(win.screen.name)
except Exception as e:
    res["play_check_err"] = str(e)
res["playing_screens_before"] = playing

# 1) 停播放
stopped = []
if playing:
    for win in bpy.context.window_manager.windows:
        if win.screen and win.screen.is_animation_playing:
            try:
                with bpy.context.temp_override(window=win, screen=win.screen):
                    bpy.ops.screen.animation_cancel(restore_frame=False)
                stopped.append(win.screen.name)
            except Exception as e:
                res["stop_err_" + win.screen.name] = str(e)
res["stopped"] = stopped

# 2) 材质回退：9 件 UltraGhost -> MAT_Cutaway_Body
target = bpy.data.materials.get("MAT_Cutaway_Body")
ghost = bpy.data.materials.get("MAT_V42_UltraGhost")
names = ["Bumper_Front_前保险杠", "Fender_FR_右前翼子板", "Fender_RR_右后翼子板",
         "Grille_Front_前格栅", "Hood_引擎盖", "Intake_Center_前下进气口",
         "Intake_L_左前进气口", "Intake_R_右前进气口", "Lip_Front_前唇"]
changed = []
for n in names:
    o = scene.objects.get(n)
    if o is None:
        changed.append({"obj": n, "r": "MISSING"})
        continue
    before = [s.material.name if s.material else None for s in o.material_slots]
    hit = False
    for s in o.material_slots:
        if s.material and s.material.name == "MAT_V42_UltraGhost":
            s.material = target
            hit = True
    after = [s.material.name if s.material else None for s in o.material_slots]
    changed.append({"obj": n, "r": "OK" if hit else "NO_GHOST",
                    "before": before, "after": after})
res["changed"] = changed

if ghost is not None:
    ghost.use_fake_user = True      # 保留材质，便于日后回退
    res["ghost_users_after"] = ghost.users
if target is not None:
    res["target_users_after"] = target.users

# 3) 全数据块里 MAT_Body / UltraGhost 的使用者（跨 scene）
def users_of(mname):
    r = []
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        for s in o.material_slots:
            if s.material and s.material.name == mname:
                r.append(o.name)
    return sorted(r)
res["MAT_Body_users_all"] = users_of("MAT_Body")
res["UltraGhost_users_all"] = users_of("MAT_V42_UltraGhost")
res["scenes"] = [s.name for s in bpy.data.scenes]

# 4) 锁 frame=1
scene.frame_set(1)
bpy.context.view_layer.update()
res["frame"] = scene.frame_current

# 5) 保存
bpy.ops.wm.save_mainfile()
res["saved"] = bpy.data.filepath

# 6) 稳定性检查（2 秒后帧号是否仍为 1、是否又自动播放）
time.sleep(2.0)
res["frame_after_2s"] = scene.frame_current
res["playing_after"] = [win.screen.name for win in bpy.context.window_manager.windows
                        if win.screen and win.screen.is_animation_playing]

p = r"D:\豆包输出\MEB_EV_Model\_v5_bodycolor_result.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("WROTE", p)
