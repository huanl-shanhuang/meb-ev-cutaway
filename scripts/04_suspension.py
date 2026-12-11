# -*- coding: utf-8 -*-
"""阶段4: 行走系统 (前麦弗逊悬架/转向机/后多连杆/车轮/制动/半轴) + 约束目标空物体"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

FA, RA, HP = "FrontAxle_前轴", "RearAxle_后轴", "Helpers_约束目标"
fsp = bpy.data.objects["FrontSuspension_前悬架"]
rsp = bpy.data.objects["RearSuspension_后多连杆悬架"]
SIDES = [("L", 1), ("R", -1)]
CN = {"L": "左", "R": "右"}

NAMES = ["SteeringRack_转向机", "TGT_RackEnd_L", "TGT_RackEnd_R"]
for s, sy in SIDES:
    c = CN[s]
    NAMES += ["Knuckle_F%s_%s前转向节" % (s, c), "LowerArm_F%s_%s前下摆臂" % (s, c),
              "StrutBody_F%s_%s前减震器" % (s, c), "StrutRod_F%s_%s前减震杆" % (s, c),
              "Spring_F%s_%s前弹簧" % (s, c), "TieRod_F%s_%s前转向拉杆" % (s, c),
              "BrakeDisc_F%s_%s前制动盘" % (s, c), "BrakeCaliper_F%s_%s前制动卡钳" % (s, c),
              "Wheel_F%s_%s前车轮" % (s, c),
              "TGT_StrutTop_F%s" % s, "TGT_StrutLow_F%s" % s, "TGT_SpringLow_F%s" % s, "TGT_TieRod_F%s" % s,
              "RearKnuckle_%s_%s后转向节" % (s, c), "RearLowerLink_%s_%s后下连杆" % (s, c),
              "RearUpperLink_%s_%s后上连杆" % (s, c), "RearToeLink_%s_%s后束角连杆" % (s, c),
              "RearTrailingArm_%s_%s后纵臂" % (s, c),
              "RearDamperBody_%s_%s后减震器" % (s, c), "RearDamperRod_%s_%s后减震杆" % (s, c),
              "RearSpring_%s_%s后弹簧" % (s, c), "HalfShaft_%s_%s半轴" % (s, c),
              "BrakeDisc_R%s_%s后制动盘" % (s, c), "BrakeCaliper_R%s_%s后制动卡钳" % (s, c),
              "Wheel_R%s_%s后车轮" % (s, c),
              "TGT_RearDamperTop_%s" % s, "TGT_RearDamperLow_%s" % s, "TGT_RearSpringLow_%s" % s,
              "TGT_RearLower_%s" % s, "TGT_RearUpper_%s" % s, "TGT_RearToe_%s" % s,
              "TGT_RearTrailing_%s" % s, "TGT_HalfShaft_%s" % s]
remove_objs(NAMES)


def dist(a, b):
    return (Vector(b) - Vector(a)).length


def tgt(name, loc, parent):
    return make_empty(name, loc, parent, coll=HP, size=0.03, display='SPHERE')


def orient_y(ob, pt):
    d = (Vector(pt) - ORIGINS[ob.name]).normalized()
    if d.y < -0.999:
        ob.rotation_euler = (math.pi, 0, 0)
    else:
        ob.rotation_euler = Vector((0, 1, 0)).rotation_difference(d).to_euler()


def dtrack(ob, target):
    c = ob.constraints.new('DAMPED_TRACK')
    c.target = target
    c.track_axis = 'TRACK_Y'
    return c


def stretch(ob, target, L):
    c = ob.constraints.new('STRETCH_TO')
    c.target = target
    c.rest_length = L
    c.volume = 'NO_VOLUME'
    c.keep_axis = 'PLANE_X'
    c.bulge = 0.0
    return c


def bar(name, L, r, mat, parent, origin, coll, segs=14):
    mb = MB()
    mb.add(cyl((0, 0, 0), (0, L, 0), r, segs))
    return mb.build(name, [mat], parent=parent, origin=origin, coll=coll, local=True)


def spring(name, L, radius, wire, turns, parent, origin, coll):
    v, f = coil_y(L, radius, wire, turns)
    return make_obj(name, v, f, mats=["Steel"], parent=parent, origin=origin, coll=coll,
                    local=True, smooth=True)


def build_wheel(name, wc, side, parent, coll):
    mb = MB()
    prof = [(0.225, -0.100), (0.265, -0.1075), (0.305, -0.105), (0.330, -0.088), (0.340, -0.055),
            (0.340, 0.055), (0.330, 0.088), (0.305, 0.105), (0.265, 0.1075), (0.225, 0.100)]
    mb.add(lathe_y(wc, prof, 40), 0)
    mb.add(lathe_y(wc, [(0.205, -0.098), (0.228, -0.098), (0.228, 0.098), (0.205, 0.098)], 40), 1)
    mb.add(cyl((wc[0], wc[1] + side * 0.045, wc[2]), (wc[0], wc[1] + side * 0.105, wc[2]), 0.065, 24), 1)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        p0 = (wc[0] + 0.05 * math.cos(a), wc[1] + side * 0.078, wc[2] + 0.05 * math.sin(a))
        p1 = (wc[0] + 0.215 * math.cos(a), wc[1] + side * 0.078, wc[2] + 0.215 * math.sin(a))
        mb.add(cyl(p0, p1, 0.024, 12), 1)
    return mb.build(name, ["Rubber", "Rim"], parent=parent, origin=wc, coll=coll)


def build_brake(name_d, name_c, wc, side, parent, coll):
    yd = wc[1] - side * 0.055
    mb = MB()
    mb.add(cyl((wc[0], yd - 0.014, wc[2]), (wc[0], yd + 0.014, wc[2]), 0.155, 32))
    mb.add(cyl((wc[0], yd - side * 0.014, wc[2]), (wc[0], yd - side * 0.050, wc[2]), 0.075, 24))
    d = mb.build(name_d, ["Disc"], parent=parent, origin=wc, coll=coll)
    cc = (wc[0] - 0.11, yd, wc[2] + 0.10)
    mb = MB()
    mb.add(box(cc, (0.12, 0.075, 0.09)))
    c = mb.build(name_c, ["Caliper"], parent=parent, origin=cc, coll=coll)
    return d, c


# ================= 前悬架 (麦弗逊) =================
for s, sy in SIDES:
    c = CN[s]
    WC = Vector((XF, sy * Y_WF, Z_AXLE))
    mb = MB()
    mb.add(box((XF, sy * 0.57, Z_AXLE), (0.11, 0.14, 0.30)))
    mb.add(cyl((XF, sy * 0.64, Z_AXLE), (XF, sy * 0.70, Z_AXLE), 0.07, 20))
    mb.add(cyl((XF, sy * 0.60, 0.19), (XF, sy * 0.60, 0.25), 0.035, 16))
    mb.add(cyl((XF, sy * 0.60, 0.38), (XF, sy * 0.60, 0.46), 0.04, 16))
    mb.add(box((XF + 0.09, sy * 0.60, Z_AXLE), (0.09, 0.05, 0.05)))
    kn = mb.build("Knuckle_F%s_%s前转向节" % (s, c), ["Cast"], parent=fsp, origin=WC, coll=FA)

    build_wheel("Wheel_F%s_%s前车轮" % (s, c), WC, sy, kn, FA)
    build_brake("BrakeDisc_F%s_%s前制动盘" % (s, c), "BrakeCaliper_F%s_%s前制动卡钳" % (s, c), WC, sy, kn, FA)

    # 下摆臂 (A 臂, 原点 = 内侧铰接点中点, 绕 X 轴摆动)
    o = Vector((XF, sy * 0.34, 0.26))
    bj = Vector((XF, sy * 0.60, 0.22))
    mb = MB()
    for dx in (-0.175, 0.175):
        pi = Vector((XF + dx, sy * 0.34, 0.26))
        mb.add(cyl(pi - Vector((0.035, 0, 0)), pi + Vector((0.035, 0, 0)), 0.032, 16))
        mb.add(cyl(pi, bj, 0.022, 12))
    mb.add(cyl(bj - Vector((0, 0, 0.03)), bj + Vector((0, 0, 0.03)), 0.04, 16))
    mb.build("LowerArm_F%s_%s前下摆臂" % (s, c), ["Steel"], parent=fsp, origin=o, coll=FA)

    top = (XF, sy * 0.55, 0.84)
    low = (XF, sy * 0.60, 0.42)
    slow = (XF, sy * 0.595, 0.47)
    tie = (XF + 0.1175, sy * 0.60, Z_AXLE)
    t_top = tgt("TGT_StrutTop_F%s" % s, top, fsp)
    t_low = tgt("TGT_StrutLow_F%s" % s, low, kn)
    t_slow = tgt("TGT_SpringLow_F%s" % s, slow, kn)
    t_tie = tgt("TGT_TieRod_F%s" % s, tie, kn)

    sb = bar("StrutBody_F%s_%s前减震器" % (s, c), 0.22, 0.030, "Alu", kn, low, FA)
    orient_y(sb, top)
    dtrack(sb, t_top)
    sr = bar("StrutRod_F%s_%s前减震杆" % (s, c), 0.25, 0.014, "Steel", fsp, top, FA)
    orient_y(sr, low)
    dtrack(sr, t_low)
    sp_o = (XF, sy * 0.552, 0.82)
    sp = spring("Spring_F%s_%s前弹簧" % (s, c), dist(sp_o, slow), 0.065, 0.009, 5.5, fsp, sp_o, FA)
    orient_y(sp, slow)
    stretch(sp, t_slow, dist(sp_o, slow))
    rack_end = (1.62, sy * 0.30, 0.30)
    tr = bar("TieRod_F%s_%s前转向拉杆" % (s, c), dist(rack_end, tie), 0.012, "Steel", fsp, rack_end, FA)
    orient_y(tr, tie)
    dtrack(tr, t_tie)

# 转向机
mb = MB()
mb.add(box((1.62, 0, 0.30), (0.08, 0.56, 0.08)))
mb.add(cyl((1.62, 0.28, 0.30), (1.62, 0.40, 0.30), 0.05, 20))
mb.add(cyl((1.62, -0.28, 0.30), (1.62, -0.34, 0.30), 0.035, 16))
mb.build("SteeringRack_转向机", ["Alu"], parent=fsp, origin=(1.62, 0, 0.30), coll=FA)

# ================= 后悬架 (多连杆) =================
for s, sy in SIDES:
    c = CN[s]
    WC = Vector((XR, sy * Y_WR, Z_AXLE))
    mb = MB()
    mb.add(box((XR, sy * 0.57, 0.36), (0.12, 0.14, 0.34)))
    mb.add(cyl((XR, sy * 0.64, Z_AXLE), (XR, sy * 0.70, Z_AXLE), 0.07, 20))
    mb.add(cyl((XR, sy * 0.56, 0.50), (XR, sy * 0.64, 0.50), 0.03, 16))
    mb.add(box((XR - 0.17, sy * 0.60, 0.33), (0.05, 0.05, 0.05)))
    mb.add(box((XR + 0.08, sy * 0.62, 0.34), (0.05, 0.05, 0.05)))
    kn = mb.build("RearKnuckle_%s_%s后转向节" % (s, c), ["Cast"], parent=rsp, origin=WC, coll=RA)

    build_wheel("Wheel_R%s_%s后车轮" % (s, c), WC, sy, kn, RA)
    build_brake("BrakeDisc_R%s_%s后制动盘" % (s, c), "BrakeCaliper_R%s_%s后制动卡钳" % (s, c), WC, sy, kn, RA)

    pts = {
        "RearLowerLink_%s_%s后下连杆" % (s, c): ((XR, sy * 0.32, 0.27), (XR, sy * 0.60, 0.25), "TGT_RearLower_%s" % s, 0.020),
        "RearUpperLink_%s_%s后上连杆" % (s, c): ((XR, sy * 0.36, 0.50), (XR, sy * 0.60, 0.50), "TGT_RearUpper_%s" % s, 0.018),
        "RearToeLink_%s_%s后束角连杆" % (s, c): ((XR - 0.17, sy * 0.34, 0.33), (XR - 0.17, sy * 0.60, 0.33), "TGT_RearToe_%s" % s, 0.016),
        "RearTrailingArm_%s_%s后纵臂" % (s, c): ((XR + 0.40, sy * 0.56, 0.30), (XR + 0.08, sy * 0.62, 0.34), "TGT_RearTrailing_%s" % s, 0.022),
    }
    for nm, (o, p, tn, r) in pts.items():
        t = tgt(tn, p, kn)
        b = bar(nm, dist(o, p), r, "Steel", rsp, o, RA)
        orient_y(b, p)
        dtrack(b, t)

    dtop = (XR - 0.04, sy * 0.48, 0.74)
    dlow = (XR - 0.02, sy * 0.60, 0.40)
    dslow = (XR - 0.0225, sy * 0.585, 0.50)
    t_dtop = tgt("TGT_RearDamperTop_%s" % s, dtop, rsp)
    t_dlow = tgt("TGT_RearDamperLow_%s" % s, dlow, kn)
    t_dslow = tgt("TGT_RearSpringLow_%s" % s, dslow, kn)
    db = bar("RearDamperBody_%s_%s后减震器" % (s, c), 0.24, 0.032, "Alu", kn, dlow, RA)
    orient_y(db, dtop)
    dtrack(db, t_dtop)
    dr = bar("RearDamperRod_%s_%s后减震杆" % (s, c), 0.26, 0.015, "Steel", rsp, dtop, RA)
    orient_y(dr, dlow)
    dtrack(dr, t_dlow)
    sp_o = (XR - 0.04, sy * 0.485, 0.72)
    sp = spring("RearSpring_%s_%s后弹簧" % (s, c), dist(sp_o, dslow), 0.060, 0.009, 5.0, rsp, sp_o, RA)
    orient_y(sp, dslow)
    stretch(sp, t_dslow, dist(sp_o, dslow))

    # 半轴 (外端随转向节, 内端指向减速器输出法兰)
    inner = (XR, 0.14 if sy > 0 else -0.26, Z_AXLE)
    t_hs = tgt("TGT_HalfShaft_%s" % s, inner, rsp)
    hs_o = (XR, sy * 0.66, Z_AXLE)
    hs = bar("HalfShaft_%s_%s半轴" % (s, c), dist(hs_o, inner), 0.020, "Steel", kn, hs_o, RA)
    orient_y(hs, inner)
    dtrack(hs, t_hs)

# ---------------- parts.json ----------------
BF, BR = (0.45, 0, -0.20), (-0.45, 0, -0.20)
SF, SR = "FrontAxle_前轴系统", "RearAxle_后轴系统"
reg("SteeringRack_转向机", "转向机", "SteeringRack", SF, "转向机(齿轮齿条), 位于前副车架, 通过转向拉杆连接转向节",
    (BF[0], BF[1], BF[2] - 0.12), "static", "-", "-", "steer")
for s, sy in SIDES:
    c = CN[s]
    reg("Knuckle_F%s_%s前转向节" % (s, c), "%s前转向节" % c, "Knuckle_F%s" % s, SF,
        "麦弗逊转向节, 原点在轮心(转向主销近似轴)", BF, "rotate+translate", "Z / +Z", "±30 deg / 50 mm", "steer, suspension_compress")
    reg("LowerArm_F%s_%s前下摆臂" % (s, c), "%s前下摆臂" % c, "LowerArm_F%s" % s, SF,
        "A 型下摆臂, 原点在内侧铰接点, 绕 X 轴摆动", (BF[0], BF[1] - 0.12 * sy, BF[2] - 0.08),
        "rotate", "X", "~11 deg", "suspension_compress")
    reg("StrutBody_F%s_%s前减震器" % (s, c), "%s前减震器" % c, "StrutBody_F%s" % s, SF,
        "麦弗逊减震器缸筒(下端接转向节), 约束指向塔顶", (0, 0, 0.10), "constraint", "Y->塔顶", "伸缩 50 mm", "suspension_compress")
    reg("StrutRod_F%s_%s前减震杆" % (s, c), "%s前减震杆" % c, "StrutRod_F%s" % s, SF,
        "减震器活塞杆(上端接车身塔顶), 约束指向转向节", (BF[0], BF[1], BF[2] + 0.22),
        "constraint", "Y->转向节", "伸缩 50 mm", "suspension_compress")
    reg("Spring_F%s_%s前弹簧" % (s, c), "%s前弹簧" % c, "Spring_F%s" % s, SF,
        "螺旋弹簧, Stretch To 约束随行程压缩", (BF[0], BF[1], BF[2] + 0.32),
        "stretch", "Y", "压缩约 14%", "suspension_compress")
    reg("TieRod_F%s_%s前转向拉杆" % (s, c), "%s前转向拉杆" % c, "TieRod_F%s" % s, SF,
        "转向拉杆, 内端接转向机, 外端接转向节臂", (BF[0], BF[1] - 0.10 * sy, BF[2]),
        "constraint", "Y->转向节", "随转向联动", "steer")
    reg("BrakeDisc_F%s_%s前制动盘" % (s, c), "%s前制动盘" % c, "BrakeDisc_F%s" % s, SF,
        "制动盘, 原点在轮心, 随车轮旋转", (0, 0.22 * sy, 0), "rotate", "Y", "360 deg", "wheel_rotate")
    reg("BrakeCaliper_F%s_%s前制动卡钳" % (s, c), "%s前制动卡钳" % c, "BrakeCaliper_F%s" % s, SF,
        "制动卡钳, 固定在转向节上不随轮旋转", (0, 0.22 * sy, 0.12))
    reg("Wheel_F%s_%s前车轮" % (s, c), "%s前车轮" % c, "Wheel_F%s" % s, SF,
        "车轮(轮胎+轮辋), 原点在轮心, 绕 Y 轴旋转", (0, 0.50 * sy, 0), "rotate", "Y", "360 deg", "wheel_rotate")

    reg("RearKnuckle_%s_%s后转向节" % (s, c), "%s后转向节" % c, "RearKnuckle_%s" % s, SR,
        "后轮转向节(轮毂座), 原点在轮心", BR, "translate", "+Z", "50 mm", "suspension_compress")
    reg("RearLowerLink_%s_%s后下连杆" % (s, c), "%s后下连杆" % c, "RearLowerLink_%s" % s, SR,
        "后多连杆下连杆, 原点在内侧铰接点", (BR[0], BR[1] - 0.12 * sy, BR[2] - 0.06),
        "constraint", "Y->转向节", "随行程摆动", "suspension_compress")
    reg("RearUpperLink_%s_%s后上连杆" % (s, c), "%s后上连杆" % c, "RearUpperLink_%s" % s, SR,
        "后多连杆上连杆, 原点在内侧铰接点", (BR[0], BR[1] - 0.12 * sy, BR[2] + 0.10),
        "constraint", "Y->转向节", "随行程摆动", "suspension_compress")
    reg("RearToeLink_%s_%s后束角连杆" % (s, c), "%s后束角连杆" % c, "RearToeLink_%s" % s, SR,
        "后束角控制连杆", (BR[0], BR[1] - 0.12 * sy, BR[2]),
        "constraint", "Y->转向节", "随行程摆动", "suspension_compress")
    reg("RearTrailingArm_%s_%s后纵臂" % (s, c), "%s后纵臂" % c, "RearTrailingArm_%s" % s, SR,
        "后纵臂, 前端铰接车身, 后端接转向节", (BR[0] + 0.10, BR[1] - 0.10 * sy, BR[2]),
        "constraint", "Y->转向节", "随行程摆动", "suspension_compress")
    reg("RearDamperBody_%s_%s后减震器" % (s, c), "%s后减震器" % c, "RearDamperBody_%s" % s, SR,
        "后减震器缸筒(下端接转向节)", (0, 0, 0.10), "constraint", "Y->上支点", "伸缩 50 mm", "suspension_compress")
    reg("RearDamperRod_%s_%s后减震杆" % (s, c), "%s后减震杆" % c, "RearDamperRod_%s" % s, SR,
        "后减震器活塞杆(上端接车身)", (BR[0], BR[1], BR[2] + 0.20),
        "constraint", "Y->转向节", "伸缩 50 mm", "suspension_compress")
    reg("RearSpring_%s_%s后弹簧" % (s, c), "%s后弹簧" % c, "RearSpring_%s" % s, SR,
        "后螺旋弹簧, Stretch To 约束随行程压缩", (BR[0], BR[1], BR[2] + 0.30),
        "stretch", "Y", "压缩约 20%", "suspension_compress")
    reg("HalfShaft_%s_%s半轴" % (s, c), "%s半轴" % c, "HalfShaft_%s" % s, SR,
        "驱动半轴, 外端随转向节, 内端接减速器输出法兰", (0, 0.18 * sy, 0),
        "rotate+constraint", "Y", "720 deg", "motor_rotate")
    reg("BrakeDisc_R%s_%s后制动盘" % (s, c), "%s后制动盘" % c, "BrakeDisc_R%s" % s, SR,
        "后制动盘, 原点在轮心, 随车轮旋转", (0, 0.22 * sy, 0), "rotate", "Y", "360 deg", "wheel_rotate")
    reg("BrakeCaliper_R%s_%s后制动卡钳" % (s, c), "%s后制动卡钳" % c, "BrakeCaliper_R%s" % s, SR,
        "后制动卡钳, 固定在转向节上", (0, 0.22 * sy, 0.12))
    reg("Wheel_R%s_%s后车轮" % (s, c), "%s后车轮" % c, "Wheel_R%s" % s, SR,
        "后车轮(驱动轮), 原点在轮心, 绕 Y 轴旋转", (0, 0.50 * sy, 0), "rotate", "Y", "360 deg", "wheel_rotate")

dump_registry()
save_blend("stage4_suspension")
print("stage4 ok")
