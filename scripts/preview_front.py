# -*- coding: utf-8 -*-
"""前脸/车轮精细化: 低分辨率预览 (前45° / 正前方 / 侧前方 / 轮胎特写)"""
import bpy, os, time
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model"
sc = bpy.data.scenes["MEB_EV_Structure"]

SHOTS = {
    "f45":  ((5.30, 3.70, 1.30), (1.55, 0.00, 0.55), 62),
    "front": ((6.60, 0.00, 0.72), (2.00, 0.00, 0.58), 90),
    "side": ((3.30, 4.70, 0.85), (1.45, 0.25, 0.50), 75),
    "tire": ((2.55, 1.55, 0.24), (1.66, 0.76, 0.28), 100),
    "rim":  ((2.30, 2.05, 0.42), (1.42, 0.80, 0.34), 85),
    "lamp": ((4.30, 1.35, 0.80), (2.00, 0.66, 0.60), 110),
    "face": ((4.60, 0.90, 0.62), (2.05, 0.30, 0.45), 85),
    "full": ((6.20, 4.60, 1.45), (0.20, 0.00, 0.55), 50),
}


def shot(name, tag, pct=25, samples=48, res=(3840, 2160)):
    loc, tgt, lens = SHOTS[name]
    cam = bpy.data.objects.get("Cam_Check_检查")
    if cam is None:
        cd = bpy.data.cameras.new("Cam_Check_检查")
        cam = bpy.data.objects.new("Cam_Check_检查", cd)
        sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    path = os.path.join(OUT, "_prev_%s_%s.png" % (tag, name))
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("shot %s %s  %.1fs -> %s" % (tag, name, time.time() - t, path))
    return path


def shots(tag, names=("f45", "front", "side"), **kw):
    for n in names:
        shot(n, tag, **kw)
