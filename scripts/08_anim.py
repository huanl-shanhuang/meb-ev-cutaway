# -*- coding: utf-8 -*-
"""阶段6: 动画片段 (关键帧 + NLA 轨道, 每个片段一个轨道名, 便于 glTF 导出为独立动画)"""
import sys, json, io, traceback
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Euler

sc = get_scene()
CLIPS = {
    "explode": (10, 46), "assemble": (50, 86),
    "wheel_rotate": (100, 160), "steer": (170, 230),
    "door_open": (240, 300), "hood_open": (310, 370), "tailgate_open": (380, 440),
    "suspension_compress": (450, 510), "motor_rotate": (520, 580),
}
SIDES = [("L", 1), ("R", -1)]
CN = {"L": "左", "R": "右"}


def clear_anim(ob):
    ad = ob.animation_data
    if ad:
        for tr in list(ad.nla_tracks):
            ad.nla_tracks.remove(tr)
        if ad.action:
            act = ad.action
            ad.action = None
            if act.users == 0:
                bpy.data.actions.remove(act)


for ob in sc.objects:
    clear_anim(ob)
for a in list(bpy.data.actions):
    if a.users == 0:
        bpy.data.actions.remove(a)

# 记录装配状态 (可重复执行): 已有的 base_loc 优先, 并把对象恢复到装配姿态
for ob in sc.objects:
    if "base_loc" not in ob:
        ob["base_loc"] = [round(v, 5) for v in ob.location]
        ob["base_rot"] = [round(v, 5) for v in ob.rotation_euler]
    else:
        ob.location = Vector(ob["base_loc"])
        ob.rotation_euler = Euler(ob["base_rot"])
    for c in ob.constraints:
        c.influence = 1.0


def fcurves_of(act):
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
    except Exception:
        pass
    if not out:
        try:
            out = list(act.fcurves)
        except Exception:
            out = []
    return out


def set_interp(act, mode):
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = mode
            if mode == 'BEZIER':
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()


def set_path(ob, path, val):
    if path.startswith("constraints["):
        name = path.split('"')[1]
        ob.constraints[name].influence = val
    else:
        setattr(ob, path, val)


def push_nla(ob, clip, act, f0):
    ad = ob.animation_data
    tr = ad.nla_tracks.new()
    tr.name = clip
    st = tr.strips.new(clip, int(f0), act)
    st.name = clip
    st.extrapolation = 'NOTHING'
    try:
        if getattr(st, "action_slot", 1) is None and len(act.slots):
            st.action_slot = act.slots[0]
    except Exception as e:
        print("slot warn:", e)
    ad.action = None


def make_clip(ob, clip, keys, interp='BEZIER'):
    """keys = [(frame, {data_path: value}), ...]
    每个片段的 action 都补齐"保持"通道 (位置/旋转/约束影响), 这样单独播放某条 NLA 轨道
    (以及 glTF 导出按轨道名逐条烘焙) 时, 对象不会因为其它轨道被静音而回到原点.
    """
    ad = ob.animation_data or ob.animation_data_create()
    act = bpy.data.actions.new(clip + "__" + ob.name)
    ad.action = act
    for frame, vals in keys:
        for path, val in vals.items():
            set_path(ob, path, val)
            ob.keyframe_insert(data_path=path, frame=frame)
    paths = {p for _, vals in keys for p in vals}
    f0, f1 = keys[0][0], keys[-1][0]
    bl, br = base(ob)
    hold = {}
    if "location" not in paths:
        hold["location"] = tuple(bl)
    if "rotation_euler" not in paths:
        hold["rotation_euler"] = tuple(br)
    for c in ob.constraints:
        p = 'constraints["%s"].influence' % c.name
        if p not in paths:
            hold[p] = 1.0
    for frame in (f0, f1):
        for path, val in hold.items():
            set_path(ob, path, val)
            ob.keyframe_insert(data_path=path, frame=frame)
    set_interp(act, interp)
    push_nla(ob, clip, act, keys[0][0])


def base(ob):
    return Vector(ob["base_loc"]), Vector(ob["base_rot"])


# ---------------- 0) rest_pose 轨道 (最底层, 全时间轴保持装配姿态) ----------------
# Blender 的 NLA 在片段范围之外会把"被动画过的属性"重置为默认值(0),
# 因此每个参与动画的对象都需要一条覆盖全时间轴的静止姿态轨道放在最底层.
parts = json.load(open(REG_PATH, encoding="utf-8"))
REST_END = 580
n_rest = 0
for d in parts:
    ob = bpy.data.objects.get(d["id"])
    if ob is None or Vector(d["explode_offset"]).length < 1e-6:
        continue
    bl, br = base(ob)
    vals = {"location": tuple(bl), "rotation_euler": tuple(br)}
    for c in ob.constraints:
        vals['constraints["%s"].influence' % c.name] = 1.0
    make_clip(ob, "rest_pose", [(1, vals), (REST_END, vals)], interp='CONSTANT')
    n_rest += 1

# ---------------- 1) explode / assemble ----------------
root = bpy.data.objects["Vehicle_整车"]
f0, f1 = CLIPS["explode"]
g0, g1 = CLIPS["assemble"]
LIFT = 0.85
make_clip(root, "explode", [(f0, {"location": (0, 0, 0)}), (f1, {"location": (0, 0, LIFT)})])
make_clip(root, "assemble", [(g0, {"location": (0, 0, LIFT)}), (g1, {"location": (0, 0, 0)})])

n_ex = 0
for d in parts:
    off = Vector(d["explode_offset"])
    ob = bpy.data.objects.get(d["id"])
    if ob is None or off.length < 1e-6:
        continue
    bl, br = base(ob)
    ke = [(f0, {"location": tuple(bl)}), (f1, {"location": tuple(bl + off)})]
    ka = [(g0, {"location": tuple(bl + off)}), (g1, {"location": tuple(bl)})]
    for c in ob.constraints:                       # 爆炸时关闭约束, 保持刚体位移
        p = 'constraints["%s"].influence' % c.name
        ke[0][1][p] = 0.0
        ke[1][1][p] = 0.0
        ka[0][1][p] = 0.0
        ka[1][1][p] = 0.0
    make_clip(ob, "explode", ke)
    make_clip(ob, "assemble", ka)
    n_ex += 1

# ---------------- 2) wheel_rotate (前进 360 -> 倒车回零) ----------------
a0, a1 = CLIPS["wheel_rotate"]
mid = (a0 + a1) // 2
for s, sy in SIDES:
    for nm in ("Wheel_F%s_%s前车轮" % (s, CN[s]), "Wheel_R%s_%s后车轮" % (s, CN[s]),
               "BrakeDisc_F%s_%s前制动盘" % (s, CN[s]), "BrakeDisc_R%s_%s后制动盘" % (s, CN[s])):
        ob = bpy.data.objects[nm]
        bl, br = base(ob)
        make_clip(ob, "wheel_rotate", [
            (a0, {"rotation_euler": tuple(br)}),
            (mid, {"rotation_euler": (br.x, br.y + 2 * math.pi, br.z)}),
            (a1, {"rotation_euler": tuple(br)})], interp='LINEAR')

# ---------------- 3) steer (前轮 ±30°, 方向盘联动) ----------------
a0, a1 = CLIPS["steer"]
q = (a1 - a0) // 4
for s, sy in SIDES:
    ob = bpy.data.objects["Knuckle_F%s_%s前转向节" % (s, CN[s])]
    bl, br = base(ob)
    make_clip(ob, "steer", [
        (a0, {"rotation_euler": tuple(br)}),
        (a0 + q, {"rotation_euler": (br.x, br.y, br.z + math.radians(30))}),
        (a0 + 3 * q, {"rotation_euler": (br.x, br.y, br.z - math.radians(30))}),
        (a1, {"rotation_euler": tuple(br)})])
sw = bpy.data.objects["SteeringWheel_方向盘"]
bl, br = base(sw)
make_clip(sw, "steer", [
    (a0, {"rotation_euler": tuple(br)}),
    (a0 + q, {"rotation_euler": (br.x, br.y - math.radians(210), br.z)}),
    (a0 + 3 * q, {"rotation_euler": (br.x, br.y + math.radians(210), br.z)}),
    (a1, {"rotation_euler": tuple(br)})])

# ---------------- 4) door_open (最大 75°) ----------------
a0, a1 = CLIPS["door_open"]
mid = (a0 + a1) // 2
for nm, ang in (("Door_FL_左前车门", -75), ("Door_RL_左后车门", -75),
                ("Door_FR_右前车门", 75), ("Door_RR_右后车门", 75)):
    ob = bpy.data.objects[nm]
    bl, br = base(ob)
    make_clip(ob, "door_open", [
        (a0, {"rotation_euler": tuple(br)}),
        (mid, {"rotation_euler": (br.x, br.y, br.z + math.radians(ang))}),
        (a1, {"rotation_euler": tuple(br)})])

# ---------------- 5) hood_open / tailgate_open ----------------
a0, a1 = CLIPS["hood_open"]
mid = (a0 + a1) // 2
ob = bpy.data.objects["Hood_引擎盖"]
bl, br = base(ob)
make_clip(ob, "hood_open", [(a0, {"rotation_euler": tuple(br)}),
                            (mid, {"rotation_euler": (br.x, br.y - math.radians(50), br.z)}),
                            (a1, {"rotation_euler": tuple(br)})])
a0, a1 = CLIPS["tailgate_open"]
mid = (a0 + a1) // 2
ob = bpy.data.objects["Tailgate_尾门"]
bl, br = base(ob)
make_clip(ob, "tailgate_open", [(a0, {"rotation_euler": tuple(br)}),
                                (mid, {"rotation_euler": (br.x, br.y + math.radians(70), br.z)}),
                                (a1, {"rotation_euler": tuple(br)})])

# ---------------- 6) suspension_compress (行程 50 mm) ----------------
a0, a1 = CLIPS["suspension_compress"]
mid = (a0 + a1) // 2
TRAVEL = 0.05
for s, sy in SIDES:
    for nm in ("Knuckle_F%s_%s前转向节" % (s, CN[s]), "RearKnuckle_%s_%s后转向节" % (s, CN[s])):
        ob = bpy.data.objects[nm]
        bl, br = base(ob)
        make_clip(ob, "suspension_compress", [
            (a0, {"location": tuple(bl)}),
            (mid, {"location": (bl.x, bl.y, bl.z + TRAVEL)}),
            (a1, {"location": tuple(bl)})])
    # 前下摆臂: 绕内侧铰接轴 (本地 X) 摆动, 解析求解
    ob = bpy.data.objects["LowerArm_F%s_%s前下摆臂" % (s, CN[s])]
    bl, br = base(ob)
    dy, dz0 = 0.26 * sy, -0.04
    th = math.atan2(dz0 + TRAVEL, dy) - math.atan2(dz0, dy)
    th = (th + math.pi) % (2 * math.pi) - math.pi
    make_clip(ob, "suspension_compress", [
        (a0, {"rotation_euler": tuple(br)}),
        (mid, {"rotation_euler": (br.x + th, br.y, br.z)}),
        (a1, {"rotation_euler": tuple(br)})])

# ---------------- 7) motor_rotate ----------------
a0, a1 = CLIPS["motor_rotate"]
mid = (a0 + a1) // 2
for nm in ("MotorRotor_电机转子", "HalfShaft_L_左半轴", "HalfShaft_R_右半轴"):
    ob = bpy.data.objects[nm]
    bl, br = base(ob)
    make_clip(ob, "motor_rotate", [
        (a0, {"rotation_euler": tuple(br)}),
        (mid, {"rotation_euler": (br.x, br.y + 4 * math.pi, br.z)}),
        (a1, {"rotation_euler": tuple(br)})], interp='LINEAR')

# ---------------- 8) 约束从动件: 转向/悬架压缩片段补"跟随"轨道 ----------------
# 这些零件靠 Damped Track / Stretch To 跟随转向节, 自身没有关键帧;
# 但 glTF 按轨道名逐条烘焙时需要它们在该片段里有轨道, 否则导出后不会跟随.
n_follow = 0
for ob in sc.objects:
    if not ob.constraints or ob.type != 'MESH':
        continue
    have = {t.name for t in ob.animation_data.nla_tracks} if ob.animation_data else set()
    for clip in ("steer", "suspension_compress"):
        if clip in have:
            continue
        a0, a1 = CLIPS[clip]
        make_clip(ob, clip, [(a0, {}), (a1, {})])
        n_follow += 1

# ---------------- 时间轴标记 ----------------
sc.timeline_markers.clear()
for clip, (c0, c1) in CLIPS.items():
    sc.timeline_markers.new(clip, frame=c0)
sc.frame_start = 1
sc.frame_end = 580
sc.frame_set(1)
save_blend("stage6_anim")
print("anim ok | explode parts:", n_ex, "| clips:", len(CLIPS), "| follow tracks:", n_follow)
