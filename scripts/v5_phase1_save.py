# -*- coding: utf-8 -*-
"""阶段1 备份：另存为 MEB_EV_v5_M4_highres.blend（不覆盖原文件）"""
import bpy, os
sc = bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()
src = bpy.data.filepath
dst = r"D:\豆包输出\MEB_EV_Model\MEB_EV_v5_M4_highres.blend"
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=False)
print("PHASE1_SAVED src=%s -> dst=%s size=%d" % (src, bpy.data.filepath, os.path.getsize(dst)))