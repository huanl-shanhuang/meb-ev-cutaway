# -*- coding: utf-8 -*-
"""阶段0: 新建独立场景 + 系统父级空物体 + 材质 (不破坏默认场景)"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

sc = get_scene()
try:
    bpy.context.window.scene = sc
except Exception as e:
    print("window.scene:", e)

sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 1.0
sc.render.fps = 30

for c in ["Systems_系统", "Body_车身", "Chassis_底盘", "Battery_电池", "Drive_三电",
          "FrontAxle_前轴", "RearAxle_后轴", "Interior_内饰", "Labels_标签",
          "Helpers_约束目标", "Scene_场景"]:
    get_col(c)

# 清理旧的系统空物体 (可重复执行)
remove_objs(["Vehicle_整车", "Body_车身系统", "Chassis_底盘系统", "BatterySystem_电池系统",
             "DriveSystem_电驱系统", "FrontAxle_前轴系统", "RearAxle_后轴系统",
             "FrontSuspension_前悬架", "RearSuspension_后多连杆悬架", "Interior_内饰系统"])

root = make_empty("Vehicle_整车", (0, 0, 0), None, size=0.4, display='ARROWS')
root["model_note"] = "MEB platform EV semi-cutaway structure model (schematic, not official CAD)"
root["cutaway_side"] = "left (+Y) panels use ghost material"
make_empty("Body_车身系统", parent=root)
make_empty("Chassis_底盘系统", parent=root)
make_empty("BatterySystem_电池系统", parent=root)
make_empty("DriveSystem_电驱系统", parent=root)
fa = make_empty("FrontAxle_前轴系统", parent=root)
ra = make_empty("RearAxle_后轴系统", parent=root)
make_empty("FrontSuspension_前悬架", parent=fa)
make_empty("RearSuspension_后多连杆悬架", parent=ra)
make_empty("Interior_内饰系统", parent=root)

for k in MATDEF:
    M(k)

print("setup ok | scene:", sc.name, "| objects:", len(sc.objects))
