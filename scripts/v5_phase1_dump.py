# -*- coding: utf-8 -*-
"""阶段1 摸底探针（落盘版）：结果直接写文件，避开 mcp_call.py 的 8000 字符截断"""
import bpy, json, os
from mathutils import Vector

sc = bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()

def bb(o):
    w = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [round(min(v[i] for v in w), 3) for i in range(3)]
    hi = [round(max(v[i] for v in w), 3) for i in range(3)]
    cen = [round((lo[i] + hi[i]) / 2.0, 3) for i in range(3)]
    return {"origin": [round(c, 3) for c in o.matrix_world.translation],
            "bbox_lo": lo, "bbox_hi": hi, "center": cen}

out = {}
out["file"] = bpy.data.filepath
out["frame"] = {"current": sc.frame_current, "start": sc.frame_start, "end": sc.frame_end}
out["actions"] = len(bpy.data.actions)

cols = [{"name": c.name, "objects": len(c.objects),
         "children": [ch.name for ch in c.children]} for c in bpy.data.collections]
out["collections"] = cols
out["scene_root_objects"] = [o.name for o in sc.collection.objects]

ANCHOR = {
    "01_前驱动电机": ["Motor_Front", "Motor_前置驱动电机", "Motor_前驱动电机", "OPT_Motor_Front"],
    "02_减速器": ["Reducer_减速器", "Reducer_Housing"],
    "03_高压线束": ["HV_Harness_高压线束"],
    "04_前副车架": ["Subframe_Front_前副车架"],
    "05_转向机": ["Steering_Rack", "Steering_转向机", "SteeringRack", "EPS"],
    "06_前制动盘": ["BrakeDisc_FR_右前制动盘"],
    "07_前悬下摆臂": ["LowerArm_FR_右前下摆臂"],
    "08_动力电池包": ["BatteryPack_电池包"],
    "09_电芯模组": ["Module_01_电池模组01"],
    "10_液冷板": ["CoolingPlate", "Cooling_Plate", "Cooling_液冷板", "LiquidCooling"],
    "11_乘员舱": ["SeatFR_Backrest", "Dashboard_仪表台"],
    "12_后驱动电机": ["Motor_后置驱动电机"],
    "13_后电机控制器": ["MotorController_电机控制器"],
    "14_后悬弹簧": ["RearSpring_R_右后弹簧"],
}
anch = {}
for label, names in ANCHOR.items():
    hits = []
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            hits.append({"name": o.name, "type": o.type, **bb(o)})
    anch[label] = hits
out["anchors"] = anch

KEY = ["BodyShell_L_白车身左半", "BodyShell_R_白车身右半", "Hood_引擎盖",
       "Windshield_前挡风玻璃", "SillRail_R", "SillRail_L", "Carpet",
       "Wheel_FR_右前车轮", "Wheel_RR_右后车轮", "Dashboard_Pad",
       "OPT_V42_BatteryBayLight", "OPT_V43_RearQuarterFill",
       "FrontSpring_R_右前弹簧", "StrutTopMount_R", "OPT_Front_BIW_UpperRail_-0.56"]
out["key_objects"] = {n: {"type": bpy.data.objects[n].type, **bb(bpy.data.objects[n])}
                      for n in KEY if bpy.data.objects.get(n)}

out["cameras"] = {o.name: {"active": o == sc.camera,
                           "loc": [round(c, 3) for c in o.location],
                           "rot_euler": [round(c, 3) for c in o.rotation_euler],
                           "lens": o.data.lens, "sensor": o.data.sensor_width,
                           "parent": o.parent.name if o.parent else None,
                           "constraints": [c.type for c in o.constraints]}
                  for o in bpy.data.objects if o.type == 'CAMERA'}
out["scene_camera"] = sc.camera.name if sc.camera else None

out["lights"] = {o.name: {"type": o.data.type, "energy": round(o.data.energy, 1),
                          "color": [round(c, 3) for c in o.data.color],
                          "loc": [round(c, 3) for c in o.location],
                          "glossy": getattr(o, "visible_glossy", None)}
                 for o in bpy.data.objects if o.type == 'LIGHT'}

out["stats"] = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes),
                "materials": len(bpy.data.materials), "collections": len(bpy.data.collections),
                "prefix_OPT_V4": len([o for o in bpy.data.objects if o.name.startswith("OPT_V4")]),
                "prefix_OPT_V42": len([o for o in bpy.data.objects if o.name.startswith("OPT_V42")]),
                "prefix_OPT_V43": len([o for o in bpy.data.objects if o.name.startswith("OPT_V43")]),
                "prefix_OPT_": len([o for o in bpy.data.objects if o.name.startswith("OPT_")]),
                "prefix_M4_": len([o for o in bpy.data.objects if o.name.startswith("M4_")])}

r = sc.render
out["render"] = {"engine": r.engine, "res": [r.resolution_x, r.resolution_y, r.resolution_percentage],
                 "samples": sc.cycles.samples, "denoise": sc.cycles.use_denoising,
                 "max_bounces": sc.cycles.max_bounces,
                 "transparent_max_bounces": sc.cycles.transparent_max_bounces,
                 "view_transform": sc.view_settings.view_transform,
                 "look": sc.view_settings.look,
                 "exposure": round(sc.view_settings.exposure, 3),
                 "gamma": round(sc.view_settings.gamma, 3)}

blend_issue = []
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    has_t = any(n.bl_idname == 'ShaderNodeBsdfTransparent' for n in m.node_tree.nodes)
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    a = b.inputs['Alpha'].default_value if b else 1.0
    method = getattr(m, 'surface_render_method', '?')
    if (has_t or a < 0.999) and method != 'BLENDED':
        blend_issue.append({"mat": m.name, "alpha": round(a, 3), "method": method, "users": m.users})
out["blend_issues"] = blend_issue

# 座椅 / 电芯 / BIW 现状（阶段2、3 要用）
out["seat_objs"] = [{"name": o.name, "verts": len(o.data.vertices), "faces": len(o.data.polygons),
                     **bb(o)} for o in bpy.data.objects
                    if o.type == 'MESH' and o.name.startswith("Seat")]
out["cell_count"] = len([o for o in bpy.data.objects if o.name.startswith("Cell_")])
out["module_count"] = len([o for o in bpy.data.objects if o.name.startswith("Module_")])
out["biw_objs"] = [o.name for o in bpy.data.objects if "BIW" in o.name]
out["wheel_objs"] = [{"name": o.name, "verts": len(o.data.vertices), **bb(o)}
                     for o in bpy.data.objects if o.name.startswith("Wheel_")]

p = r"D:\豆包输出\MEB_EV_Model\_v5_phase1_dump.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("PHASE1_DUMP_WRITTEN", p, os.path.getsize(p))