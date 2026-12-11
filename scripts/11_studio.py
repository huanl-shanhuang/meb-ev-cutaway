# -*- coding: utf-8 -*-
"""阶段11: 影棚布光 + 车漆材质 + 内部彩色 (只改材质/灯光/相机, 模型结构与动画不动)
用法: exec 后调用 render_studio(mode)  mode = 'semi' (半透外壳) / 'solid' (不透光外壳)
"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Vector

sc = get_scene()
COL = get_col("Scene_场景")
OUT = OUT_DIR
CAM_LOC = Vector((5.20, 5.40, 0.80))
CAM_AIM = Vector((0.0, 0.0, 0.85))
VIEW_DIR = (CAM_AIM - CAM_LOC).normalized()


def principled(m):
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            return n
    return None


def set_alpha_bf(mat, alpha, backcut=1.0):
    """半透明 + 背面全透明 (避免双层壳透光平方衰减)"""
    nt = mat.node_tree
    p = principled(mat)
    for l in list(p.inputs["Alpha"].links):
        nt.links.remove(l)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    v_a = nt.nodes.new('ShaderNodeValue'); v_a.name = v_a.label = "ALPHA"
    v_c = nt.nodes.new('ShaderNodeValue'); v_c.name = v_c.label = "BACKCUT"
    v_a.outputs[0].default_value = alpha
    v_c.outputs[0].default_value = backcut
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    nt.links.new(geo.outputs["Backfacing"], m1.inputs[0])
    nt.links.new(v_c.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'SUBTRACT'
    m2.inputs[0].default_value = 1.0
    nt.links.new(m1.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'
    nt.links.new(v_a.outputs[0], m3.inputs[0])
    nt.links.new(m2.outputs[0], m3.inputs[1])
    nt.links.new(m3.outputs[0], p.inputs["Alpha"])
    try:
        mat.surface_render_method = 'BLENDED'
    except Exception:
        pass


# ---------------- 1) 世界: 深色影棚 ----------------
w = sc.world
w.use_nodes = True
for n in w.node_tree.nodes:
    if n.bl_idname == 'ShaderNodeBackground':
        n.inputs[0].default_value = (0.008, 0.010, 0.014, 1.0)
        n.inputs[1].default_value = 1.0

# ---------------- 2) 地坪: 抛光深灰水磨石质感 ----------------
g = bpy.data.objects["Ground_地面"]
g.scale = (4.0, 4.0, 1.0)
floor = bpy.data.materials.get("MAT_StudioFloor") or bpy.data.materials.new("MAT_StudioFloor")
floor.use_nodes = True
nt = floor.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
b = nt.nodes.new('ShaderNodeBsdfPrincipled')
nt.links.new(b.outputs[0], out.inputs[0])
tc = nt.nodes.new('ShaderNodeTexCoord')
tex = nt.nodes.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value = 8.0
tex.inputs['Detail'].default_value = 3.0
tex.inputs['Roughness'].default_value = 0.45
nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.30
ramp.color_ramp.elements[0].color = (0.038, 0.040, 0.044, 1.0)
ramp.color_ramp.elements[1].position = 0.80
ramp.color_ramp.elements[1].color = (0.054, 0.057, 0.063, 1.0)
nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], b.inputs["Base Color"])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 0.30
mr.inputs['From Max'].default_value = 0.75
mr.inputs['To Min'].default_value = 0.22
mr.inputs['To Max'].default_value = 0.34
nt.links.new(tex.outputs['Fac'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], b.inputs["Roughness"])
b.inputs["Metallic"].default_value = 0.0
try:
    b.inputs["Specular IOR Level"].default_value = 0.38
except Exception:
    pass
g.data.materials.clear()
g.data.materials.append(floor)

# ---------------- 3) 柔光箱 / 灯带 / 背景墙 ----------------
def emissive_plane(name, center, size, rot, strength, color=(1.0, 0.98, 0.96)):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    hx, hy = size[0] / 2.0, size[1] / 2.0
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)])
    me.update()
    m = bpy.data.materials.get("MAT_" + name) or bpy.data.materials.new("MAT_" + name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (color[0], color[1], color[2], 1.0)
    em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    ob.location = center
    ob.rotation_euler = rot
    return ob


SB_ROT = (0, 0, math.radians(46))
emissive_plane("Studio_Softbox_顶部柔光箱", (-1.2, -1.2, 3.00), (9.0, 7.0), SB_ROT, 7.0)
# 柔光箱深色边框 (外框)
emissive_plane("Studio_SoftboxFrame_柔光箱边框", (-1.2, -1.2, 3.02), (9.5, 7.5), SB_ROT, 0.0, (0.01, 0.01, 0.012))
fr = bpy.data.materials["MAT_Studio_SoftboxFrame_柔光箱边框"]
nt = fr.node_tree
nt.nodes.clear()
o2 = nt.nodes.new('ShaderNodeOutputMaterial')
d2 = nt.nodes.new('ShaderNodeBsdfDiffuse')
d2.inputs[0].default_value = (0.012, 0.012, 0.014, 1.0)
nt.links.new(d2.outputs[0], o2.inputs[0])

emissive_plane("Studio_StripL_左侧灯带", (-1.75, 4.6, 2.60), (6.5, 0.8), (math.radians(90), 0, 0), 8.0)
bpy.data.objects["Studio_StripL_左侧灯带"].visible_camera = False
for nm in ("Studio_StripR_右侧灯带", "Studio_StripB_后灯带"):
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)

# 柔光箱: 相机直接看到的亮度压低 (不曝光), 照明/反光保持高亮
sb = bpy.data.materials["MAT_Studio_Softbox_顶部柔光箱"]
nt = sb.node_tree
em = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'][0]
lp = nt.nodes.new('ShaderNodeLightPath')
mx = nt.nodes.new('ShaderNodeMix')
mx.data_type = 'FLOAT'
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
mx.inputs[2].default_value = 7.0    # A: 非相机射线
mx.inputs[3].default_value = 1.6    # B: 相机射线
nt.links.new(mx.outputs[0], em.inputs[1])

# 背景墙 (暗蓝灰渐变)
wall = bpy.data.objects.get("Studio_Wall_背景墙")
if wall is None:
    wm = bpy.data.meshes.new("Studio_Wall_背景墙")
    wm.from_pydata([(-22, 0, 0), (22, 0, 0), (22, 0, 12), (-22, 0, 12)], [], [(0, 1, 2, 3)])
    wm.update()
    wall = bpy.data.objects.new("Studio_Wall_背景墙", wm)
    COL.objects.link(wall)
wm_mat = bpy.data.materials.get("MAT_StudioWall") or bpy.data.materials.new("MAT_StudioWall")
wm_mat.use_nodes = True
pb = principled(wm_mat)
pb.inputs["Base Color"].default_value = (0.0022, 0.0030, 0.0048, 1.0)
pb.inputs["Roughness"].default_value = 0.85
pb.inputs["Metallic"].default_value = 0.0
wall.data.materials.clear()
wall.data.materials.append(wm_mat)
wall.location = CAM_LOC + Vector((VIEW_DIR.x, VIEW_DIR.y, 0)).normalized() * 12.5
wall.rotation_euler = (0, 0, math.atan2(VIEW_DIR.y, VIEW_DIR.x) + math.radians(90))
wall.visible_glossy = True

# 内部补光 (不进入画面)
fill = bpy.data.objects.get("Studio_Fill_内部补光")
if fill is None:
    fd = bpy.data.lights.new("Studio_Fill_内部补光", 'AREA')
    fill = bpy.data.objects.new("Studio_Fill_内部补光", fd)
    COL.objects.link(fill)
fill.data.shape = 'RECTANGLE'
fill.data.size = 3.2
fill.data.size_y = 1.8
fill.data.energy = 1000.0
fill.data.color = (1.0, 0.99, 0.97)
fill.location = (4.6, 4.4, 0.75)
fill.rotation_euler = (Vector((0.0, 0.0, 0.55)) - Vector(fill.location)).to_track_quat('-Z', 'Y').to_euler()
fill.visible_camera = False

# 旧灯光关闭 (保留对象, 只改参数)
for nm in ("Key_Sun_主光", "Fill_Area_补光"):
    o = bpy.data.objects.get(nm)
    if o:
        o.data.energy = 0.0
        o.hide_render = True

# ---------------- 4) 相机: 前侧 45° 展示视角 ----------------
cam = bpy.data.objects.get("Cam_Studio_影棚45度")
if cam is None:
    cd = bpy.data.cameras.new("Cam_Studio_影棚45度")
    cam = bpy.data.objects.new("Cam_Studio_影棚45度", cd)
    COL.objects.link(cam)
cam.location = CAM_LOC
cam.data.lens = 40
cam.data.clip_start = 0.1
cam.data.clip_end = 200
cam.rotation_euler = (CAM_AIM - CAM_LOC).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

# ---------------- 5) 车漆材质 (深灰金属漆 + 可调半透明) ----------------
def build_paint(m):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs["Base Color"].default_value = (0.030, 0.033, 0.038, 1.0)
    p.inputs["Metallic"].default_value = 0.88
    p.inputs["Roughness"].default_value = 0.18
    p.inputs["Coat Weight"].default_value = 0.70
    p.inputs["Coat Roughness"].default_value = 0.02
    # 金属薄片: 高频噪声只扰动底漆层法线, 清漆层 (Coat Normal) 保持光滑
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1800.0
    nz.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.12
    bp.inputs['Distance'].default_value = 0.0005
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs["Blend"].default_value = 0.30
    v_a = nt.nodes.new('ShaderNodeValue'); v_a.name = v_a.label = "ALPHA"
    v_e = nt.nodes.new('ShaderNodeValue'); v_e.name = v_e.label = "EDGE"
    v_c = nt.nodes.new('ShaderNodeValue'); v_c.name = v_c.label = "BACKCUT"
    v_a.outputs[0].default_value = 0.28
    v_e.outputs[0].default_value = 0.70
    v_c.outputs[0].default_value = 1.0

    def math(op, a, b):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = False
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]

    inv = math('SUBTRACT', 1.0, v_a.outputs[0])
    f_e = math('MULTIPLY', lw.outputs["Facing"], v_e.outputs[0])
    add = math('ADD', v_a.outputs[0], math('MULTIPLY', inv, f_e))
    cut = math('MULTIPLY', geo.outputs["Backfacing"], v_c.outputs[0])
    fin = math('MULTIPLY', add, math('SUBTRACT', 1.0, cut))
    cl = nt.nodes.new('ShaderNodeClamp')
    nt.links.new(fin, cl.inputs[0])
    nt.links.new(cl.outputs[0], p.inputs["Alpha"])
    nt.links.new(p.outputs[0], out.inputs[0])
    m.diffuse_color = (0.03, 0.033, 0.038, 0.28)
    try:
        m.surface_render_method = 'BLENDED'
        m.use_backface_culling = False
    except Exception:
        pass


for nm in ("MAT_Body", "MAT_BodyCut"):
    m = bpy.data.materials.get(nm)
    if m:
        build_paint(m)

# ---------------- 6) 玻璃 ----------------
def build_glass(semi):
    """semi: 半透 (Principled + 背面全透明); solid: 深色隐私玻璃 (固定低反射, 避免掠射角把柔光箱整片映白)"""
    gl = bpy.data.materials.get("MAT_Glass")
    if not gl:
        return
    gl.use_nodes = True
    nt = gl.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if semi:
        p = nt.nodes.new('ShaderNodeBsdfPrincipled')
        p.inputs["Base Color"].default_value = (0.012, 0.016, 0.020, 1.0)
        p.inputs["Metallic"].default_value = 0.0
        p.inputs["Roughness"].default_value = 0.12
        try:
            p.inputs["Specular IOR Level"].default_value = 0.15
            p.inputs["Specular Tint"].default_value = (0.40, 0.43, 0.47, 1.0)
        except Exception:
            pass
        nt.links.new(p.outputs[0], out.inputs[0])
        set_alpha_bf(gl, 0.30, 1.0)
        gl.diffuse_color = (0.012, 0.016, 0.02, 0.30)
    else:
        d = nt.nodes.new('ShaderNodeBsdfDiffuse')
        d.inputs[0].default_value = (0.006, 0.008, 0.011, 1.0)
        g = nt.nodes.new('ShaderNodeBsdfGlossy')
        g.inputs[0].default_value = (0.55, 0.60, 0.66, 1.0)
        g.inputs["Roughness"].default_value = 0.10
        v_r = nt.nodes.new('ShaderNodeValue'); v_r.name = v_r.label = "REFL"
        v_r.outputs[0].default_value = 0.030
        mix1 = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(v_r.outputs[0], mix1.inputs[0])
        nt.links.new(d.outputs[0], mix1.inputs[1])
        nt.links.new(g.outputs[0], mix1.inputs[2])
        nt.links.new(mix1.outputs[0], out.inputs[0])
        gl.diffuse_color = (0.006, 0.008, 0.011, 1.0)


build_glass(True)

# ---------------- 7) 内部彩色 ----------------
def flat_mat(name, col, metal=0.35, rough=0.42):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = principled(m)
    b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for l in list(b.inputs["Alpha"].links):
        m.node_tree.links.remove(l)
    b.inputs["Alpha"].default_value = 1.0
    m.diffuse_color = (col[0], col[1], col[2], 1.0)
    return m


M_SPRING = flat_mat("MAT_SuspSpring_弹簧绿", (0.04, 0.68, 0.20))
M_LINK = flat_mat("MAT_SuspLink_连杆绿", (0.02, 0.46, 0.24))
M_DAMPER = flat_mat("MAT_SuspDamper_减震青", (0.03, 0.50, 0.56))
M_SUBF = flat_mat("MAT_Subframe_副车架青", (0.02, 0.36, 0.40), metal=0.55, rough=0.38)
M_RACK = flat_mat("MAT_SteeringRack_转向机金", (0.85, 0.58, 0.06), metal=0.75, rough=0.30)
for ob in sc.objects:
    if ob.type != 'MESH':
        continue
    n = ob.name
    m = None
    if n.startswith("Spring_") or n.startswith("RearSpring_"):
        m = M_SPRING
    elif n.startswith(("LowerArm_", "RearLowerLink_", "RearUpperLink_", "RearToeLink_",
                      "RearTrailingArm_", "TieRod_")):
        m = M_LINK
    elif n.startswith(("StrutBody_", "StrutRod_", "RearDamperBody_", "RearDamperRod_")):
        m = M_DAMPER
    elif n.startswith("Subframe_"):
        m = M_SUBF
    elif n.startswith("SteeringRack_"):
        m = M_RACK
    if m is not None:
        ob.data.materials.clear()
        ob.data.materials.append(m)

for nm, col in (("MAT_Module", (0.30, 0.42, 0.58)), ("MAT_Seat", (0.30, 0.29, 0.28)),
                ("MAT_Interior", (0.20, 0.20, 0.22)), ("MAT_Floor", (0.70, 0.72, 0.75)),
                ("MAT_Rim", (0.50, 0.51, 0.53))):
    m = bpy.data.materials.get(nm)
    if m:
        b = principled(m)
        b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)

# 高压线束: 轻微自发光, 保证橙色在任何遮挡下都醒目
hv = bpy.data.materials.get("MAT_HV")
if hv:
    b = principled(hv)
    try:
        b.inputs["Emission Color"].default_value = (1.0, 0.30, 0.0, 1.0)
        b.inputs["Emission Strength"].default_value = 0.9
    except Exception:
        pass

# 内饰/地板/电池壳 半透明 (让内部三电可见)
for nm, a in (("MAT_Seat", 0.20), ("MAT_Interior", 0.45), ("MAT_Floor", 0.20),
              ("MAT_BatteryShell", 0.38)):
    m = bpy.data.materials.get(nm)
    if m:
        set_alpha_bf(m, a, 1.0)

# ---------------- 8) 渲染设置 ----------------
sc.render.engine = 'CYCLES'
sc.cycles.samples = 512
sc.cycles.use_adaptive_sampling = True
try:
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.adaptive_min_samples = 64
except Exception as e:
    print("adaptive:", e)
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.transparent_max_bounces = 32
sc.cycles.max_bounces = 8
sc.cycles.glossy_bounces = 6
sc.render.resolution_x = 4096
sc.render.resolution_y = 2304
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print("look:", e)
sc.view_settings.exposure = 0.10
try:
    cp = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            cp.compute_device_type = t
            cp.get_devices()
            for dv in cp.devices:
                dv.use = (dv.type != 'CPU')
            sc.cycles.device = 'GPU'
            print("cycles device:", t)
            break
        except Exception as e:
            print("gpu", t, e)
except Exception as e:
    print("cycles prefs:", e)

# 标签在影棚渲染里隐藏 (爆炸动画需要时可再打开)
bpy.data.collections["Labels_标签"].hide_render = True


INTERNAL_COL = {
    "MAT_SuspSpring_弹簧绿": (0.04, 0.68, 0.20),
    "MAT_SuspLink_连杆绿": (0.02, 0.46, 0.24),
    "MAT_SuspDamper_减震青": (0.03, 0.50, 0.56),
    "MAT_Subframe_副车架青": (0.02, 0.36, 0.40),
    "MAT_SteeringRack_转向机金": (0.85, 0.58, 0.06),
    "MAT_Cool": (0.06, 0.33, 0.85),
    "MAT_Module": (0.30, 0.42, 0.58),
    "MAT_HV": (1.00, 0.32, 0.00),
}


def apply_mode(mode):
    """只切换材质状态（半透 / 不透光），不渲染"""
    semi = (mode == 'semi')
    for nm, a, e, c in (("MAT_Body", 0.27, 0.70, 1.0), ("MAT_BodyCut", 0.21, 0.60, 1.0)):
        m = bpy.data.materials.get(nm)
        if m:
            nt = m.node_tree
            nt.nodes["ALPHA"].outputs[0].default_value = a if semi else 1.0
            nt.nodes["EDGE"].outputs[0].default_value = e if semi else 0.0
            nt.nodes["BACKCUT"].outputs[0].default_value = c if semi else 0.0
            p = principled(m)
            p.inputs["Base Color"].default_value = (0.030, 0.033, 0.038, 1.0) if semi else (0.036, 0.039, 0.045, 1.0)
            p.inputs["Roughness"].default_value = 0.18 if semi else 0.30
            p.inputs["Coat Weight"].default_value = 0.70 if semi else 0.85
            p.inputs["Coat Roughness"].default_value = 0.02 if semi else 0.03
    gl = bpy.data.materials.get("MAT_Glass")
    if gl:
        build_glass(semi)
    # 不透光版: 内部件压暗, 避免从保险杠下方/轮拱露出彩色
    for nm, col in INTERNAL_COL.items():
        m = bpy.data.materials.get(nm)
        if not m:
            continue
        p = principled(m)
        if semi:
            p.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
        else:
            p.inputs["Base Color"].default_value = (0.035, 0.036, 0.040, 1.0)
        if nm == "MAT_HV":
            try:
                p.inputs["Emission Strength"].default_value = 0.9 if semi else 0.0
            except Exception:
                pass


def render_studio(mode, pct=100, samples=None, path=None):
    """阻塞式渲染（会占住 Blender 主线程, 界面无响应）"""
    apply_mode(mode)
    sc.frame_set(1)
    sc.camera = bpy.data.objects["Cam_Studio_影棚45度"]
    sc.render.resolution_percentage = pct
    if samples:
        sc.cycles.samples = samples
    sc.render.filepath = path or os.path.join(OUT, "studio_%s.png" % mode)
    bpy.ops.render.render(write_still=True)
    print("rendered:", sc.render.filepath)


def render_studio_async(mode, pct=100, samples=None, path=None):
    """非阻塞渲染: 界面保持可操作, 有进度条, Esc 可中断。需在有窗口的上下文调用"""
    apply_mode(mode)
    sc.frame_set(1)
    sc.camera = bpy.data.objects["Cam_Studio_影棚45度"]
    sc.render.resolution_percentage = pct
    if samples:
        sc.cycles.samples = samples
    sc.render.filepath = path or os.path.join(OUT, "studio_%s.png" % mode)
    bpy.ops.render.render('INVOKE_DEFAULT', write_still=True)
    print("render started (async):", sc.render.filepath)


print("studio setup ok")
