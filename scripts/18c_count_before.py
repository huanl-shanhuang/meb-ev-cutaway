# -*- coding: utf-8 -*-
"""统计备份工程 (改造前) 的面数, 用于前后对比"""
import bpy
tot = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print("BEFORE total faces", tot)
for n in ("Bumper_Front_前保险杠", "Grille_Front_前格栅", "Lamp_Front_前灯组",
          "Wheel_FL_左前车轮", "BrakeCaliper_FL_左前制动卡钳", "BrakeDisc_FL_左前制动盘"):
    o = bpy.data.objects.get(n)
    print("BEFORE %-30s %s" % (n, len(o.data.polygons) if o else "-"))
print("BEFORE objects", len(bpy.data.objects))
