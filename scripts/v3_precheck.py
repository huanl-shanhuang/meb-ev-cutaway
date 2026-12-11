# -*- coding: utf-8 -*-
import bpy, json
names = ["SeatFL_Cushion","SeatFL_Backrest","SeatFL_Headrest","SeatFR_Cushion",
"SeatFR_Backrest","SeatFR_Headrest","SeatRear_Cushion","SeatRear_Backrest",
"SeatRear_Headrest_1","SeatRear_Headrest_2","SeatRear_Headrest_3",
"Dashboard_Pad","Wheel_FR_右前车轮","Wheel_RR_右后车轮","Carpet","SillRail_R","BatteryPack_电池包"]
exist, missing = {}, []
for n in names:
    o = bpy.data.objects.get(n)
    if o:
        exist[n] = {"hide_render": o.hide_render, "verts": len(o.data.vertices) if o.type=='MESH' else None}
    else:
        missing.append(n)
# 同时列出所有含 Seat 的对象名，便于核对真实命名
seats = [o.name for o in bpy.data.objects if 'Seat' in o.name or 'seat' in o.name]
print("PRECHECK_JSON:" + json.dumps({"exist": exist, "missing": missing, "seats": seats, "blend": bpy.data.filepath}, ensure_ascii=False))
