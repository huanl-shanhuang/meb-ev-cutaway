# -*- coding: utf-8 -*-
"""
阶段2.1 验收小样渲染：1280x720 @ 64 采样
  1) 主机位 Cam_Structure_LowRight → _v5_phase21_preview.png
  2) 临时左视机位（主机位沿 Y=0 镜像，验证左侧骨架）→ _v5_phase21_preview_left.png
渲染后删除临时相机、恢复原分辨率/采样/激活相机，锁定 frame=1 保存工程
"""
import bpy, json, os, traceback
from mathutils import Vector, Matrix

OUT_DIR = r"D:\豆包输出\MEB_EV_Model"
MARK = os.path.join(OUT_DIR, "_v5_phase21_render.json")
P_MAIN = os.path.join(OUT_DIR, "_v5_phase21_preview.png")
P_LEFT = os.path.join(OUT_DIR, "_v5_phase21_preview_left.png")

res = {"status": "OK", "errors": []}
try:
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()

    orig = {
        "rx": sc.render.resolution_x, "ry": sc.render.resolution_y,
        "rp": sc.render.resolution_percentage,
        "samples": sc.cycles.samples,
        "cam": sc.camera.name if sc.camera else None,
        "filepath": sc.render.filepath,
    }
    res["orig"] = orig

    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.cycles.samples = 64
    sc.render.image_settings.file_format = 'PNG'

    # --- 1) 主机位 ---
    sc.render.filepath = P_MAIN
    bpy.ops.render.render(write_still=True)
    res["main"] = {"path": P_MAIN, "size": os.path.getsize(P_MAIN) if os.path.exists(P_MAIN) else 0}

    # --- 2) 临时左视机位 ---
    cam = sc.camera
    mw = cam.matrix_world.copy()
    loc = mw.translation
    fwd = (mw.to_3x3() @ Vector((0, 0, -1))).normalized()
    up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    n_loc = Vector((loc.x, -loc.y, loc.z))
    n_fwd = Vector((fwd.x, -fwd.y, fwd.z)).normalized()
    n_up = Vector((up.x, -up.y, up.z)).normalized()
    right = n_fwd.cross(n_up).normalized()
    up2 = right.cross(n_fwd).normalized()
    R = Matrix((right, up2, -n_fwd)).transposed()

    cd = bpy.data.cameras.new("M4_Cam_LeftCheck")
    cd.lens = cam.data.lens
    cd.sensor_width = cam.data.sensor_width
    cd.clip_start = cam.data.clip_start
    cd.clip_end = cam.data.clip_end
    co = bpy.data.objects.new("M4_Cam_LeftCheck", cd)
    sc.collection.objects.link(co)
    co.matrix_world = Matrix.Translation(n_loc) @ R.to_4x4()
    bpy.context.view_layer.update()

    sc.camera = co
    sc.render.filepath = P_LEFT
    bpy.ops.render.render(write_still=True)
    res["left"] = {"path": P_LEFT, "size": os.path.getsize(P_LEFT) if os.path.exists(P_LEFT) else 0,
                   "cam_loc": [round(c, 3) for c in n_loc],
                   "lens": cd.lens}

    # --- 还原 ---
    sc.camera = bpy.data.objects[orig["cam"]]
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)
    sc.render.resolution_x = orig["rx"]
    sc.render.resolution_y = orig["ry"]
    sc.render.resolution_percentage = orig["rp"]
    sc.cycles.samples = orig["samples"]
    sc.render.filepath = orig["filepath"]

    sc.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
    res["saved"] = bpy.data.filepath
    res["saved_size"] = os.path.getsize(bpy.data.filepath)
    res["restored"] = {"rx": sc.render.resolution_x, "ry": sc.render.resolution_y,
                       "samples": sc.cycles.samples, "cam": sc.camera.name}
except Exception:
    res["status"] = "ERROR"
    res["errors"].append(traceback.format_exc())

with open(MARK, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("P21_RENDER_DONE", res["status"])