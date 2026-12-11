# -*- coding: utf-8 -*-
"""阶段5b: 场景 (地面/灯光/世界/相机/渲染设置)"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

SC = "Scene_场景"
sc = get_scene()
remove_objs(["Ground_地面", "Key_Sun_主光", "Fill_Area_补光", "Cam_Front_正立面", "Cam_Side_侧视",
             "Cam_Top_俯视", "Cam_Cutaway45_前45度半剖透视", "Cam_Explode_爆炸视图"])


def node_of(nt, idname):
    for n in nt.nodes:
        if n.bl_idname == idname:
            return n
    return nt.nodes.new(idname)


# ---- 世界: 柔和环境光 ----
w = bpy.data.worlds.get("MEB_World") or bpy.data.worlds.new("MEB_World")
w.use_nodes = True
bg = node_of(w.node_tree, 'ShaderNodeBackground')
bg.inputs[0].default_value = (0.60, 0.64, 0.70, 1.0)
bg.inputs[1].default_value = 0.30
sc.world = w

# ---- 地面: 浅灰网格 ----
gm = bpy.data.materials.get("MAT_GroundGrid")
if gm is not None:
    bpy.data.materials.remove(gm)
gm = bpy.data.materials.new("MAT_GroundGrid")
gm.use_nodes = True
nt = gm.node_tree
bsdf = node_of(nt, 'ShaderNodeBsdfPrincipled')
try:
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 2.0
    ch.inputs['Color1'].default_value = (0.30, 0.32, 0.35, 1.0)
    ch.inputs['Color2'].default_value = (0.24, 0.26, 0.29, 1.0)
    nt.links.new(tc.outputs['Object'], ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], bsdf.inputs['Base Color'])
except Exception as e:
    print("checker fallback:", e)
    bsdf.inputs['Base Color'].default_value = (0.28, 0.30, 0.33, 1.0)
bsdf.inputs['Roughness'].default_value = 0.9
gv, gf = box((0, 0, -0.01), (16, 16, 0.02))
g = make_obj("Ground_地面", gv, gf, mats=[gm], coll=SC, fix_normals=True)

# ---- 灯光 ----
sun = bpy.data.lights.new("Key_Sun_主光", 'SUN')
sun.energy = 1.6
sun.angle = math.radians(12)
so = bpy.data.objects.new("Key_Sun_主光", sun)
get_col(SC).objects.link(so)
so.location = (6.0, 6.0, 8.0)
so.rotation_euler = (math.radians(48), 0, math.radians(135))

fill = bpy.data.lights.new("Fill_Area_补光", 'AREA')
fill.energy = 90
fill.size = 6.0
fo = bpy.data.objects.new("Fill_Area_补光", fill)
get_col(SC).objects.link(fo)
fo.location = (-5.0, 6.5, 3.0)
fo.rotation_euler = (math.radians(70), 0, math.radians(-140))


def look_at(ob, target, up=(0, 0, 1)):
    loc = Vector(ob.location)
    fwd = (Vector(target) - loc).normalized()
    right = fwd.cross(Vector(up)).normalized()
    upv = right.cross(fwd)
    M = Matrix((right, upv, -fwd)).transposed().to_4x4()
    M.translation = loc
    ob.matrix_world = M


def add_cam(name, loc, target, ortho=None, lens=50, up=(0, 0, 1)):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'
        cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 200
    ob = bpy.data.objects.new(name, cd)
    get_col(SC).objects.link(ob)
    ob.location = loc
    look_at(ob, target, up)
    return ob


add_cam("Cam_Front_正立面", (12.0, 0.0, 0.75), (0, 0, 0.75), ortho=3.0)
add_cam("Cam_Side_侧视", (0.0, 12.0, 0.75), (0, 0, 0.75), ortho=5.0)
add_cam("Cam_Top_俯视", (0.0, 0.0, 12.0), (0, 0, 0), ortho=5.0, up=(0, -1, 0))
add_cam("Cam_Cutaway45_前45度半剖透视", (4.5, 4.7, 2.7), (0.05, 0.0, 0.55), lens=40)
add_cam("Cam_Explode_爆炸视图", (7.6, 8.2, 5.2), (0.0, 0.0, 1.55), lens=35)

# ---- 渲染设置 ----
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    if e in engines:
        sc.render.engine = e
        break
try:
    sc.eevee.taa_render_samples = 64
except Exception:
    pass
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.image_settings.file_format = 'PNG'
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
except Exception:
    pass
sc.camera = bpy.data.objects["Cam_Cutaway45_前45度半剖透视"]
sc.frame_start = 1
sc.frame_end = 580
sc.frame_set(1)
print("scene ok | engine:", sc.render.engine, "| cams:", 5)
