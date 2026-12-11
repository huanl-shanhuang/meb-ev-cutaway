# -*- coding: utf-8 -*-
"""阶段17: 车轮升级 (轮毂切削双色调 / 刹车盘磨损纹理 / 卡钳细节)

只改外观材质与细节, 不动轮心原点 / 旋转轴 / 动画 / 层级.
    exec(open(r"D:\豆包输出\MEB_EV_Model\scripts\17_wheels.py", encoding="utf-8").read())
    run()
"""
import sys, math, os
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *
from mathutils import Vector

WHEELS = (("Wheel_FL_左前车轮", 1), ("Wheel_FR_右前车轮", -1),
          ("Wheel_RL_左后车轮", 1), ("Wheel_RR_右后车轮", -1))
R_RIM = 0.2286          # 18 英寸轮辋半径
Y_OUT = 0.070           # 外侧唇边判定


def mat_principled(name, col, metal, rough, emit=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if p is None:
        p = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')

    def S(k, v):
        if k in p.inputs:
            p.inputs[k].default_value = v
    S("Base Color", (col[0], col[1], col[2], 1.0))
    S("Metallic", metal)
    S("Roughness", rough)
    S("Alpha", alpha)
    S("Emission Color", (col[0], col[1], col[2], 1.0))
    S("Emission Strength", emit)
    S("Coat Weight", coat)
    m.diffuse_color = (col[0], col[1], col[2], alpha)
    return m


def rim_two_tone():
    """轮毂: 轴向正面 = 亮面切削铝, 侧面/凹槽/轮辋内壁 = 枪灰暗面"""
    M_BRIGHT = mat_principled("MAT_RimMachined_轮毂切削面", (0.85, 0.86, 0.88), 1.0, 0.20)
    M_DARK = mat_principled("MAT_RimDark_轮毂暗面", (0.035, 0.037, 0.042), 0.3, 0.55)
    for nm, side in WHEELS:
        ob = bpy.data.objects[nm]
        me = ob.data
        names = [m.name for m in me.materials]
        for m in (M_BRIGHT, M_DARK):
            if m.name not in names:
                me.materials.append(m)
        names = [m.name for m in me.materials]
        ib, idk = names.index("MAT_RimMachined_轮毂切削面"), names.index("MAT_RimDark_轮毂暗面")
        if "MAT_Rim" not in names:
            print("  %s: 未找到 MAT_Rim, 跳过" % nm)
            continue
        irim = names.index("MAT_Rim")
        nb = nd = 0
        for p in me.polygons:
            if p.material_index != irim:
                continue
            c = p.center
            r = math.hypot(c.x, c.z)
            axial = p.normal.y * side > 0.85
            lip = (r > 0.80 * R_RIM and c.y * side > Y_OUT and p.normal.y * side > -0.2)
            if axial or lip:
                p.material_index = ib
                nb += 1
            else:
                p.material_index = idk
                nd += 1
        print("  %-22s 亮面 %d / 暗面 %d" % (nm, nb, nd))


def disc_wear():
    """刹车盘: 同心圆磨损纹 (粗糙度/颜色微变)"""
    m = bpy.data.materials.get("MAT_Disc")
    if m is None:
        print("  未找到 MAT_Disc")
        return
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if p is None:
        return
    for n in list(nt.nodes):
        if n.name.startswith("WEAR_"):
            nt.nodes.remove(n)
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.name = "WEAR_tc"
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.name = "WEAR_wave"
    wv.wave_type = 'RINGS'
    wv.rings_direction = 'Y'
    wv.inputs['Scale'].default_value = 42.0
    wv.inputs['Distortion'].default_value = 1.0
    wv.inputs['Detail'].default_value = 4.0
    wv.inputs['Detail Scale'].default_value = 2.0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.name = "WEAR_ramp"
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.26, 0.26, 0.26, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.40, 0.40, 0.40, 1.0)
    ramp2 = nt.nodes.new('ShaderNodeValToRGB'); ramp2.name = "WEAR_ramp2"
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[0].color = (0.26, 0.26, 0.27, 1.0)
    ramp2.color_ramp.elements[1].position = 1.0
    ramp2.color_ramp.elements[1].color = (0.40, 0.40, 0.41, 1.0)
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(wv.outputs['Fac'], ramp2.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Roughness'])
    nt.links.new(ramp2.outputs['Color'], p.inputs['Base Color'])
    print("  刹车盘磨损纹已加 (MAT_Disc)")


def caliper_detail():
    """卡钳: 红色烤漆 + 棱边倒角 (只改网格, 不动层级/原点/动画)"""
    import bmesh
    M_CAL = bpy.data.materials.get("MAT_Caliper")
    if M_CAL is not None:
        mat_principled("MAT_Caliper", (0.62, 0.035, 0.03), 0.35, 0.28, coat=1.0)
    for nm in ("BrakeCaliper_FL_左前制动卡钳", "BrakeCaliper_FR_右前制动卡钳",
               "BrakeCaliper_RL_左后制动卡钳", "BrakeCaliper_RR_右后制动卡钳"):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        me = ob.data
        before = len(me.polygons)
        if before < 400:
            bm = bmesh.new()
            bm.from_mesh(me)
            edges = [e for e in bm.edges if e.calc_face_angle(0.0) > math.radians(30)]
            if edges:
                bmesh.ops.bevel(bm, geom=edges, offset=0.004, segments=2, profile=0.5,
                                affect='EDGES')
            bm.to_mesh(me)
            bm.free()
            me.update()
            try:
                me.shade_smooth()
                me.set_sharp_from_angle(angle=math.radians(35))
            except Exception:
                pass
        print("  %-30s faces %d -> %d" % (nm, before, len(me.polygons)))


def run():
    rim_two_tone()
    disc_wear()
    caliper_detail()
    print("stage 17 done")
