# -*- coding: utf-8 -*-
"""阶段18: 交付
1) 补齐 3 个既有外观件的 explode/assemble 轨道 (后灯组/后下护板/充电口盖 原来爆炸时留在原地)
2) 新增前脸件 + 既有遗留外观件 登记进 parts.json (字段结构与原条目一致)
3) 同步 faces 字段
4) 保存 .blend (主工程 + 副本)
"""
import bpy, json, os, shutil
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model"
sc = bpy.data.scenes["MEB_EV_Structure"]
sc.frame_set(1)
bpy.context.view_layer.update()

# ---------------- 1) 既有外观件补轨道 ----------------
src = open(os.path.join(OUT, "scripts", "16_front_face.py"), encoding="utf-8").read()
g = {"__name__": "front16"}
exec(compile(src, "16_front_face.py", "exec"), g)
copy_tracks = g["copy_tracks"]
for ob_name, src_name in (("Lamp_Rear_后灯组", "Bumper_Rear_后保险杠"),
                          ("Grille_Rear_后下护板", "Bumper_Rear_后保险杠"),
                          ("ChargePort_充电口盖", "BodyShell_L_白车身左半")):
    ob = bpy.data.objects.get(ob_name)
    so = bpy.data.objects.get(src_name)
    if ob is None or so is None:
        print("  跳过 %s (源 %s)" % (ob_name, src_name))
        continue
    n = copy_tracks(ob, so)
    print("  tracks %-24s <- %-26s %d" % (ob_name, src_name, n))

# ---------------- 2) parts.json 登记 ----------------
pj = os.path.join(OUT, "parts.json")
items = json.load(open(pj, encoding="utf-8"))
by_id = {it["id"]: it for it in items}


def mk(oid, cn, en, desc, src_id=None, direction="+X", offset=(0.7, 0.0, 0.0)):
    ob = bpy.data.objects[oid]
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
    mx = Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
    clips = [t.name for t in ob.animation_data.nla_tracks] if ob.animation_data else []
    if src_id and src_id in by_id:
        direction = by_id[src_id].get("explode_direction", direction)
        offset = tuple(by_id[src_id].get("explode_offset", offset))
    return {
        "id": oid, "name_cn": cn, "name_en": en, "system": "Body_车身系统",
        "description": desc, "explode_direction": direction,
        "explode_offset": [round(float(v), 4) for v in offset],
        "motion_type": "static", "motion_axis": "-", "max_value": "-",
        "animation_clip": ("explode" if "explode" in clips else (clips[0] if clips else "-")),
        "schematic": False,
        "position": [round(float(v), 4) for v in ob.matrix_world.translation],
        "size": [round(float(v), 4) for v in (mx - mn)],
        "parent": ob.parent.name if ob.parent else None,
        "faces": len(ob.data.polygons),
        "animation_clips": clips,
    }


NEW = [
    ("Grille_Front_前格栅", "前格栅", "Grille_Front",
     "盾形封闭格栅: 凹底 + 真实几何蜂窝 + 枪灰饰条 + 雷达模块 (外观覆盖件)"),
    ("Intake_Center_前下进气口", "前下进气口", "Intake_Center",
     "前保险杠下部进气口: 凹底 + 几何蜂窝 + 饰条 (外观覆盖件)"),
    ("Intake_L_左前进气口", "左前进气口", "Intake_L",
     "前保险杠左侧进气口/导流槽 (外观覆盖件)"),
    ("Intake_R_右前进气口", "右前进气口", "Intake_R",
     "前保险杠右侧进气口/导流槽 (外观覆盖件)"),
    ("Lip_Front_前唇", "前唇", "Lip_Front",
     "前唇: 面罩底部外凸 + 前缘裙边 (外观覆盖件)"),
    ("Headlight_L_左前大灯", "左前大灯", "Headlight_L",
     "横向锐利灯组: 灯壳 + 反光碗 + LED 灯带 + 透镜模组 + 半透明灯罩 (外观覆盖件)"),
    ("Headlight_R_右前大灯", "右前大灯", "Headlight_R",
     "横向锐利灯组: 灯壳 + 反光碗 + LED 灯带 + 透镜模组 + 半透明灯罩 (外观覆盖件)"),
    ("DRL_L_左前日行灯", "左前日行灯", "DRL_L",
     "竖向日行灯: 深色灯座 + 凸出发光灯带 (外观覆盖件)"),
    ("DRL_R_右前日行灯", "右前日行灯", "DRL_R",
     "竖向日行灯: 深色灯座 + 凸出发光灯带 (外观覆盖件)"),
]
LEGACY = [
    ("Lamp_Rear_后灯组", "后灯组", "Lamp_Rear", "贯穿式后灯组 (外观件)", "Bumper_Rear_后保险杠"),
    ("Grille_Rear_后下护板", "后下护板", "Grille_Rear", "后保险杠下护板 (外观件)", "Bumper_Rear_后保险杠"),
    ("ChargePort_充电口盖", "充电口盖", "ChargePort", "左后翼子板充电口盖 (外观件)", "BodyShell_L_白车身左半"),
    ("DoorHandle_LF_左前门把手", "左前门把手", "DoorHandle_LF", "左前车门把手 (外观件)", "Door_FL_左前车门"),
    ("DoorHandle_RF_右前门把手", "右前门把手", "DoorHandle_RF", "右前车门把手 (外观件)", "Door_FR_右前车门"),
    ("DoorHandle_LR_左后门把手", "左后门把手", "DoorHandle_LR", "左后车门把手 (外观件)", "Door_RL_左后车门"),
    ("DoorHandle_RR_右后门把手", "右后门把手", "DoorHandle_RR", "右后车门把手 (外观件)", "Door_RR_右后车门"),
]
added = 0
for oid, cn, en, desc in NEW:
    if bpy.data.objects.get(oid) is None:
        print("  !! 缺对象", oid)
        continue
    if oid not in by_id:
        items.append(mk(oid, cn, en, desc, src_id="Bumper_Front_前保险杠"))
        added += 1
for oid, cn, en, desc, sid in LEGACY:
    if bpy.data.objects.get(oid) is None:
        print("  !! 缺对象", oid)
        continue
    if oid not in by_id:
        items.append(mk(oid, cn, en, desc, src_id=sid))
        added += 1

# ---------------- 3) 同步 faces ----------------
chg = 0
for it in items:
    ob = bpy.data.objects.get(it["id"])
    if ob is not None and ob.type == 'MESH':
        n = len(ob.data.polygons)
        if it.get("faces") != n:
            it["faces"] = n
            chg += 1
json.dump(items, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("parts.json: 新增登记 %d 条, 同步 faces %d 条, 总条目 %d" % (added, chg, len(items)))

# ---------------- 4) 保存 .blend ----------------
main = os.path.join(OUT, "MEB_EV_Structure.blend")
bpy.ops.wm.save_as_mainfile(filepath=main, compress=True)
copy = os.path.join(OUT, "MEB_EV_exterior_realism.blend")
shutil.copyfile(main, copy)
print("saved:", main, os.path.getsize(main))
print("saved:", copy, os.path.getsize(copy))
