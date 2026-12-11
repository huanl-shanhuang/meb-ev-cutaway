import bpy, json, re

def col_chain(o):
    return [c.name for c in o.users_collection]

out = {"seat": [], "drive": [], "mesh_users": {}, "scene_count": len(bpy.data.objects)}

seat_pat = re.compile(r"座椅|坐垫|靠背|头枕|Seat|Cushion|Backrest|Headrest|Interior|内饰|仪表台|Dashboard|通道|Console|门板|Door|方向盘|Steering|顶棚|地毯", re.I)
drive_pat = re.compile(r"电机|Motor|减速器|Reducer|控制器|Controller|电控|MCU|定子|Stator|转子|Rotor|高压|HV|线束|电缆|冷却|Cooling|Drive|三电", re.I)

for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    rec = {
        "name": o.name,
        "mesh": o.data.name if o.data else None,
        "cols": col_chain(o),
        "parent": o.parent.name if o.parent else None,
        "verts": len(o.data.vertices) if o.data else 0,
        "mats": [m.name if m else None for m in o.data.materials],
        "hide_render": bool(o.hide_render),
    }
    if seat_pat.search(o.name):
        out["seat"].append(rec)
    if drive_pat.search(o.name):
        out["drive"].append(rec)

for m in bpy.data.meshes:
    users = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.data == m]
    if len(users) > 1:
        out["mesh_users"][m.name] = users

with open(r"D:\豆包输出\MEB_EV_Model\_struct_dump.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("DUMPED", len(out["seat"]), len(out["drive"]), len(out["mesh_users"]))
