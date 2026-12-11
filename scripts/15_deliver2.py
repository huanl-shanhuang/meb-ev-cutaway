# -*- coding: utf-8 -*-
"""阶段15: 交付 (同步 parts.json / 保存 .blend / 重新导出 GLB)"""
import bpy, json, os, shutil

OUT = r"D:\豆包输出\MEB_EV_Model"
sc = bpy.data.scenes["MEB_EV_Structure"]
sc.frame_set(1)
bpy.context.view_layer.update()

# ---------------- 1) 同步 parts.json 的 faces 字段 (字段/命名/条目数不变) ----------------
pj = os.path.join(OUT, "parts.json")
items = json.load(open(pj, encoding="utf-8"))
chg = 0
for it in items:
    ob = bpy.data.objects.get(it["id"])
    if ob is not None and ob.type == 'MESH':
        n = len(ob.data.polygons)
        if it.get("faces") != n:
            it["faces"] = n
            chg += 1
json.dump(items, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("parts.json 同步 faces: %d 条, 总条目 %d" % (chg, len(items)))

# ---------------- 2) 保存 .blend ----------------
main = os.path.join(OUT, "MEB_EV_Structure.blend")
bpy.ops.wm.save_as_mainfile(filepath=main, compress=True)
copy = os.path.join(OUT, "MEB_EV_exterior_realism.blend")
shutil.copyfile(main, copy)
print("saved:", main, os.path.getsize(main))
print("saved:", copy, os.path.getsize(copy))

# ---------------- 3) 重新导出 GLB (只导出整车层级 + 原相机 + 地面, 排除影棚临时对象) ----------------
KEEP_CAM = ["Cam_Cutaway45_前45度半剖透视", "Cam_Explode_爆炸视图", "Cam_Front_正立面",
            "Cam_Side_侧视", "Cam_Top_俯视"]
root = bpy.data.objects["Vehicle_整车"]
sel = set()


def walk(o):
    sel.add(o.name)
    for c in o.children:
        walk(c)


walk(root)
for n in KEEP_CAM:
    if n in bpy.data.objects:
        sel.add(n)
if "Ground_地面" in bpy.data.objects:
    sel.add("Ground_地面")
sel.discard("Studio_Floor")

for o in bpy.data.objects:
    try:
        o.select_set(False)
    except Exception:
        pass
miss = []
for n in sel:
    o = bpy.data.objects.get(n)
    if o is None:
        miss.append(n); continue
    o.hide_set(False)
    o.select_set(True)
print("导出对象 %d 个, 缺失 %d %s" % (len(sel), len(miss), miss[:5]))

glb = os.path.join(OUT, "MEB_EV_Structure.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', export_yup=True, export_apply=True,
    export_cameras=True, export_lights=False, export_extras=True,
    export_animations=True, export_animation_mode='NLA_TRACKS',
    export_nla_strips=True, export_force_sampling=True,
    export_optimize_animation_size=True, export_frame_range=False,
    export_anim_slide_to_zero=True, use_selection=True)
print("glb:", glb, round(os.path.getsize(glb) / 1048576.0, 2), "MB")
for o in bpy.data.objects:
    try:
        o.select_set(False)
    except Exception:
        pass
