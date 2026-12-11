# -*- coding: utf-8 -*-
"""阶段14: 校验 (只读检查, 不改模型)"""
import bpy, bmesh, math, json, os
import numpy as np
from mathutils import Vector

OUT = r"D:\豆包输出\MEB_EV_Model"
sc = bpy.data.scenes["MEB_EV_Structure"]

EXT_PREFIX = ("Door_", "Glass_", "Mirror_", "Hood_", "Tailgate_", "Roof_", "Windshield_",
              "RearGlass_", "Fender_", "Bumper_", "QuarterGlass_", "BodyShell_", "Lamp_",
              "Grille_", "ChargePort_", "DoorHandle_", "Intake_", "Lip_", "Headlight_", "DRL_")
BODY = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(EXT_PREFIX)]

print("=" * 62)
print("A. 面数统计")
tot = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
ext = sum(len(o.data.polygons) for o in BODY)
wh = sum(len(o.data.polygons) for o in bpy.data.objects
         if o.name.startswith(("Wheel_", "BrakeDisc_", "BrakeCaliper_")))
print("  全场景网格面数 %d" % tot)
print("  外观件 %d 面 / %d 个对象" % (ext, len(BODY)))
print("  车轮+制动件 %d 面" % wh)

print("=" * 62)
print("B. 法线翻转 / 退化面 / 非流形 (外观件 + 车轮)")
bad = []
for o in BODY + [x for x in bpy.data.objects if x.name.startswith(("Wheel_", "BrakeDisc_", "BrakeCaliper_"))]:
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    flip = 0
    for e in bm.edges:
        if len(e.link_faces) == 2 and not e.is_contiguous:
            flip += 1
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    bm.free()
    if flip or degen or loose:
        bad.append((o.name, len(me.polygons), flip, degen, loose))
if bad:
    for b in bad:
        print("  %-32s 面=%5d 翻转边=%4d 退化面=%3d 孤立点=%3d" % b)
else:
    print("  全部通过: 无翻转边 / 无退化面 / 无孤立点")

print("=" * 62)
print("C. 轮胎与车身/轮拱间隙")
for tag in ("FL", "FR", "RL", "RR"):
    w = [o for o in bpy.data.objects if o.name.startswith("Wheel_%s" % tag)]
    if not w:
        continue
    w = w[0]
    mw = w.matrix_world
    tv = np.array([tuple(mw @ v.co) for v in w.data.vertices])
    tcen = np.array(tuple(mw.translation))
    dmin = 1e9; who = ""
    for o in BODY:
        if not o.data.vertices:
            continue
        om = o.matrix_world
        ov = np.array([tuple(om @ v.co) for v in o.data.vertices])
        sel = ov[(np.abs(ov[:, 0] - tcen[0]) < 0.5) & (np.abs(ov[:, 2] - tcen[2]) < 0.5)]
        if len(sel) == 0:
            continue
        d = np.sqrt(((sel[:, None, :] - tv[None, :, :]) ** 2).sum(-1)).min()
        if d < dmin:
            dmin = d; who = o.name
    print("  %s 轮胎外径 %.3f m  与车身最近距离 %.4f m (%s)" % (
        tag, 2 * np.sqrt(((tv[:, 0] - tcen[0]) ** 2 + (tv[:, 2] - tcen[2]) ** 2).max()), dmin, who))

print("=" * 62)
print("D. 9 段动画实测 (每 5 帧采样, 取最大变化)")
SEG = {
    "explode": (10, 46, "BodyShell_L_白车身左半"),
    "assemble": (50, 86, "BodyShell_L_白车身左半"),
    "wheel_rotate": (100, 160, "Wheel_FL_左前车轮"),
    "steer": (170, 230, "Knuckle_FL_左前转向节"),
    "door_open": (240, 300, "Door_FL_左前车门"),
    "hood_open": (310, 370, "Hood_引擎盖"),
    "tailgate_open": (380, 440, "Tailgate_尾门"),
    "suspension_compress": (450, 510, "Knuckle_FL_左前转向节"),
    "motor_rotate": (520, 580, "MotorRotor_电机转子"),
}
for seg, (f0, f1, oname) in SEG.items():
    ob = bpy.data.objects.get(oname)
    if ob is None:
        print("  %-20s 缺失 %s" % (seg, oname)); continue
    ms = []
    for f in range(f0, f1 + 1, 5):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        ms.append(ob.matrix_world.copy())
    dl = max((m.translation - ms[0].translation).length for m in ms)
    dr = max(math.degrees(ms[0].to_quaternion().rotation_difference(m.to_quaternion()).angle) for m in ms)
    ntr = len(ob.animation_data.nla_tracks) if ob.animation_data else 0
    print("  %-20s %-26s 位移 %.4f m  转角 %7.2f°  NLA %d  %s" % (
        seg, oname, dl, dr, ntr, "OK" if (dl > 1e-4 or dr > 0.5) else "!! 无变化"))
sc.frame_set(1)
bpy.context.view_layer.update()

print("=" * 62)
print("E. 铰链 / 车轮原点核对")
for nm, exp in (("Door_FL_左前车门", (0.80, 0.895, 0.65)), ("Door_RL_左后车门", (-0.24, 0.895, 0.65)),
                ("Hood_引擎盖", (0.95, 0.0, 0.965)), ("Tailgate_尾门", (-1.48, 0.0, 1.33)),
                ("Wheel_FL_左前车轮", (1.3825, 0.725, 0.34)), ("Wheel_RR_右后车轮", (-1.3825, -0.725, 0.34))):
    o = bpy.data.objects.get(nm)
    if o:
        t = tuple(round(v, 4) for v in o.matrix_world.translation)
        print("  %-22s %s  %s" % (nm, t, "OK" if all(abs(a - b) < 2e-3 for a, b in zip(t, exp)) else "!! 偏移"))

print("=" * 62)
print("F. parts.json 兼容")
pj = os.path.join(OUT, "parts.json")
if os.path.exists(pj):
    items = json.load(open(pj, encoding="utf-8"))
    names = set(it["id"] for it in items if isinstance(it, dict) and "id" in it)
    cur = set(o.name for o in bpy.data.objects)
    miss = sorted(n for n in names if n not in cur)
    print("  parts.json %d 条, 场景缺失 %d 条 %s" % (len(names), len(miss), miss[:8]))
    extra = sorted(o.name for o in BODY if o.name not in names)
    print("  外观件中未登记在 parts.json 的新增节点 %d 个: %s" % (len(extra), extra))
    stale = []
    for it in items:
        o = bpy.data.objects.get(it["id"])
        if o and o.type == 'MESH' and it.get("faces") != len(o.data.polygons):
            stale.append((it["id"], it.get("faces"), len(o.data.polygons)))
    print("  faces 字段与实际不一致 %d 个 (导出前会同步)" % len(stale))
    for s in stale[:40]:
        print("     %-30s %s -> %s" % s)
