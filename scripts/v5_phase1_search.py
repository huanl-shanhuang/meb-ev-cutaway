# -*- coding: utf-8 -*-
import bpy, json
kw = {"电机": ["Motor", "电机"], "转向": ["Steer", "转向", "EPS", "Rack"],
      "液冷/冷却": ["Cool", "冷却", "液冷", "Chiller", "Plate"],
      "逆变器": ["Inverter", "逆变", "MCU", "Controller"]}
res = {}
for k, pats in kw.items():
    hits = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(p.lower() in o.name.lower() for p in pats):
            hits.append(o.name)
    res[k] = sorted(hits)[:40]
p = r"D:\豆包输出\MEB_EV_Model\_v5_phase1_search.json"
json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("SEARCH_WRITTEN", p)