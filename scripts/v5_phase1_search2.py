# -*- coding: utf-8 -*-
import bpy, json
from mathutils import Vector
names = ["MotorF_Housing", "MotorF_StatorRing", "SteeringRack_转向机", "SteeringColumn_转向柱",
         "Cooling_Pipe_冷却管路", "BatteryPlate_电池底板", "MotorController_电机控制器",
         "Door_FR_右前车门", "Door_RR_右后车门", "BodyShell_R_白车身右半",
         "OPT_Front_BIW_UpperRail_-0.56", "Roof_车顶", "Pillar_A_右A柱", "Pillar_B_右B柱"]
out = {}
for n in names:
    o = bpy.data.objects.get(n)
    if o:
        w = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [round(min(v[i] for v in w), 3) for i in range(3)]
        hi = [round(max(v[i] for v in w), 3) for i in range(3)]
        out[n] = {"type": o.type, "lo": lo, "hi": hi,
                  "center": [round((lo[i]+hi[i])/2, 3) for i in range(3)]}
    else:
        out[n] = None
# 车身类对象名清单（阶段2 要用）
body = sorted([o.name for o in bpy.data.objects
               if o.type == 'MESH' and (o.name.startswith(("Body", "Door", "Pillar", "Roof", "Sill", "Fender", "Hood", "Bumper", "Trunk", "Tailgate", "Glass", "Windshield", "Window")))])
p = r"D:\豆包输出\MEB_EV_Model\_v5_phase1_search2.json"
json.dump({"probe": out, "body_like": body}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("S2_WRITTEN", p, len(body))