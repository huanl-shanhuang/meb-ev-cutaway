# -*- coding: utf-8 -*-
"""阶段1 摸底探针：集合 / 关键总成世界坐标 / 激活相机 / 灯光 / 材质 / 渲染参数"""
import bpy, json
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

# 集合
cols = []
for c in bpy.data.collections:
    cols.append({"name": c.name, "objects": len(c.objects),
                 "children": [ch.name for ch in c.children]})
out["collections"] = cols
out["scene_root_objects"] = len(sc.collection.objects)

# 14 核心锚点零件（对应 probe_anchors.py 的 PARTS）
ANCHOR = {
    "前驱动电机": ["Motor_Front", "Motor_前置驱动电机", "OPT_Motor_Front"],
    "减速器": ["Reducer", "Gearbox", "减速器"],
    "高压线束": ["HV_Harness_高压线束"],
    "前副车架": ["Subframe_Front_前副车架"],
    "转向机": ["Steering_Rack", "Steering_转向机"],
    "前制动盘": ["BrakeDisc_FR_右前制动盘"],
    "前悬下摆臂": ["LowerArm_FR", "ControlArm_FR"],
    "动力电池包": ["BatteryPack_电池包"],
    "电芯模组": ["Module_01_电池模组01"],
    "液冷板": ["CoolingPlate", "Cooling_Plate"],
    "乘员舱": ["SeatFR_Backrest", "Dashboard_仪表台"],
    "后驱动电机": ["Motor_后置驱动电机", "Motor_Rear"],
    "后电机控制器": ["MotorController_电机控制器"],
    "后悬弹簧": ["RearSpring_R_右后弹簧"],
}
anchor_found = {}
for label, names in ANCHOR.items():
    hits = []
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            hits.append({"name": o.name, "type": o.type, **bb(o)})
    if not hits:
        # 兜底：按关键字模糊搜
        for o in bpy.data.objects:
            if any(k.lower() in o.name.lower() for k in names):
                hits.append({"name": o.name, "type": o.type, **bb(o)})
                if len(hits) >= 3:
                    break
    anchor_found[label] = hits
out["anchors"] = anchor_found

# 关键总成补充
KEY = ["BodyShell_L_白车身左半", "BodyShell_R_白车身右半", "Hood_引擎盖",
       "Windshield_前挡风玻璃", "SillRail_R", "SillRail_L", "Carpet",
       "Wheel_FR_右前车轮", "Wheel_RR_右后车轮", "Dashboard_Pad",
       "OPT_V42_BatteryBayLight", "OPT_V43_RearQuarterFill"]
key = {}
for n in KEY:
    o = bpy.data.objects.get(n)
    if o:
        key[n] = {"type": o.type, **bb(o)}
out["key_objects"] = key

# 相机
cams = {}
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        cams[o.name] = {"active": o == sc.camera,
                        "loc": [round(c, 3) for c in o.location],
                        "rot_euler": [round(c, 3) for c in o.rotation_euler],
                        "lens": o.data.lens, "sensor": o.data.sensor_width,
                        "parent": o.parent.name if o.parent else None,
                        "constraints": [c.type for c in o.constraints]}
out["cameras"] = cams
out["scene_camera"] = sc.camera.name if sc.camera else None

# 灯光
lights = {}
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        lights[o.name] = {"type": o.data.type, "energy": round(o.data.energy, 1),
                          "color": [round(c, 3) for c in o.data.color],
                          "loc": [round(c, 3) for c in o.location]}
out["lights"] = lights

# 统计
out["stats"] = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes),
                "materials": len(bpy.data.materials), "collections": len(bpy.data.collections),
                "prefix_OPT_V4": len([o for o in bpy.data.objects if o.name.startswith("OPT_V4")]),
                "prefix_OPT_V42": len([o for o in bpy.data.objects if o.name.startswith("OPT_V42")]),
                "prefix_OPT_V43": len([o for o in bpy.data.objects if o.name.startswith("OPT_V43")]),
                "prefix_M4": len([o for o in bpy.data.objects if o.name.startswith("M4_")])}

# 渲染参数
r = sc.render
out["render"] = {"engine": r.engine, "res": [r.resolution_x, r.resolution_y, r.resolution_percentage],
                 "samples": sc.cycles.samples, "denoise": sc.cycles.use_denoising,
                 "max_bounces": sc.cycles.max_bounces,
                 "transparent_max_bounces": sc.cycles.transparent_max_bounces,
                 "view_transform": sc.view_settings.view_transform,
                 "look": sc.view_settings.look,
                 "exposure": round(sc.view_settings.exposure, 3),
                 "gamma": round(sc.view_settings.gamma, 3)}

# 透明材质混合模式体检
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

print("PHASE1JSON " + json.dumps(out, ensure_ascii=False))