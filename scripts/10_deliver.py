# -*- coding: utf-8 -*-
"""阶段10: 交付 (预览图 / parts.json / GLB / 对象命名清单)"""
import sys, json, os
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
import numpy as np

sc = get_scene()
OUT = OUT_DIR
LAB = bpy.data.collections["Labels_标签"]


def render(cam, frame, path, pct=100, labels=True):
    LAB.hide_render = not labels
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(frame)
    sc.render.resolution_percentage = pct
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------- 1) 三张预览图 ----------------
CUT = "Cam_Cutaway45_前45度半剖透视"
EXP = "Cam_Explode_爆炸视图"
render(CUT, 1, os.path.join(OUT, "preview_01_half_cutaway.png"), 100, False)
render(EXP, 46, os.path.join(OUT, "preview_02_explode.png"), 100, True)
shots = [(CUT, 270, "door_open"), (CUT, 185, "steer"), (CUT, 340, "hood_open"), (CUT, 410, "tailgate_open")]
paths = []
for cam, fr, nm in shots:
    p = os.path.join(OUT, "_motion_%s.png" % nm)
    render(cam, fr, p, 50, False)
    paths.append(p)


def load(p):
    img = bpy.data.images.load(p)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)


arrs = [load(p) for p in paths]
H, W = arrs[0].shape[:2]
sheet = np.zeros((H * 2, W * 2, 4), dtype=np.float32)
sheet[H:2 * H, 0:W] = arrs[0]          # 左上 door_open
sheet[H:2 * H, W:2 * W] = arrs[1]      # 右上 steer
sheet[0:H, 0:W] = arrs[2]              # 左下 hood_open
sheet[0:H, W:2 * W] = arrs[3]          # 右下 tailgate_open
sheet[:, :, 3] = 1.0
img = bpy.data.images.new("motion_sheet", W * 2, H * 2, alpha=True)
img.pixels.foreach_set(sheet.ravel())
img.filepath_raw = os.path.join(OUT, "preview_03_motion_states.png")
img.file_format = 'PNG'
img.save()
bpy.data.images.remove(img)
for p in paths:
    try:
        os.remove(p)
    except Exception:
        pass
LAB.hide_render = False
print("previews ok")

# ---------------- 2) parts.json ----------------
sc.frame_set(1)
bpy.context.view_layer.update()
parts = json.load(open(REG_PATH, encoding="utf-8"))
out = []
for d in parts:
    ob = bpy.data.objects.get(d["id"])
    e = dict(d)
    if ob is not None:
        e["position"] = [round(v, 4) for v in ob.matrix_world.translation]
        mn, mx = bbox_world(ob)
        e["size"] = [round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)]
        e["parent"] = ob.parent.name if ob.parent else None
        e["faces"] = len(ob.data.polygons) if ob.type == 'MESH' else 0
        e["animation_clips"] = ([t.name for t in ob.animation_data.nla_tracks]
                                if ob.animation_data else [])
    out.append(e)
json.dump(out, open(os.path.join(OUT, "parts.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("parts.json:", len(out), "parts")

# ---------------- 3) 对象命名清单 ----------------
lines = ["# 对象命名清单 (MEB_EV_Structure)", "",
         "命名规则: `编号_中文名_英文名`; 坐标系 +X=车头, +Y=车辆左侧, +Z=上, 1 单位 = 1 米.", "",
         "| # | 对象名 (ID) | 中文名 | 英文名 | 所属系统 | 父级 | 面数 | 动画片段 |",
         "|---|---|---|---|---|---|---|---|"]
for i, e in enumerate(out, 1):
    lines.append("| %d | `%s` | %s | %s | %s | %s | %d | %s |" % (
        i, e["id"], e["name_cn"], e["name_en"], e["system"], e.get("parent") or "-",
        e.get("faces", 0), ", ".join(e.get("animation_clips", [])) or "-"))
lines += ["", "## 其它对象", "",
          "- 系统空物体 (层级根): " + ", ".join(
              "`%s`" % o.name for o in sc.objects if o.type == 'EMPTY' and not o.name.startswith("TGT_")),
          "- 约束目标空物体: %d 个 (`TGT_*`, 挂在转向节上, 仅用于 Damped Track / Stretch To)" %
          sum(1 for o in sc.objects if o.name.startswith("TGT_")),
          "- 标签: %d 个 (`LBL_*`, 父级 = 对应零件, 爆炸时跟随)" %
          sum(1 for o in sc.objects if o.name.startswith("LBL_")),
          "- 相机: " + ", ".join("`%s`" % o.name for o in sc.objects if o.type == 'CAMERA'),
          "- 场景: `Ground_地面`, `Sun_主光`, `Area_补光` 等"]
open(os.path.join(OUT, "object_naming_list.md"), "w", encoding="utf-8").write("\n".join(lines))
print("naming list ok")

# ---------------- 4) GLB 导出 ----------------
glb = os.path.join(OUT, "MEB_EV_Structure.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', export_yup=True, export_apply=True,
    export_cameras=True, export_lights=False, export_extras=True,
    export_animations=True, export_animation_mode='NLA_TRACKS',
    export_nla_strips=True, export_force_sampling=True,
    export_optimize_animation_size=True, export_frame_range=False,
    export_anim_slide_to_zero=True, use_selection=False)
print("glb:", glb, round(os.path.getsize(glb) / 1048576.0, 2), "MB")
sc.frame_set(1)
save_blend("stage10_deliver")
print("stage10 deliver done")
