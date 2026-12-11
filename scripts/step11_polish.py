import bpy
from mathutils import Vector

# 1) 隐藏原始厚仪表台板，保留新的仪表台上盖板
o = bpy.data.objects.get("Dashboard_仪表台")
if o: o.hide_render = True

# 2) 座舱补光加强
cf = bpy.data.objects.get("Light_CabinFill")
if cf:
    cf.data.energy = 55.0
    cf.data.size = 1.6

# 3) 座椅颜色微调（稍降饱和）
m = bpy.data.materials.get("MAT_STR_Seat")
bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
if bsdf:
    bsdf.inputs['Base Color'].default_value = (0.15, 0.26, 0.46, 1.0)

# 4) 相机：更低、更靠前的右前 3/4
cam = bpy.data.objects.get("Cam_RefCutaway")
eye = Vector((3.45, -3.50, 0.88))
tgt = Vector((0.05, 0.0, 0.48))
cam.location = eye
cam.rotation_euler = (tgt - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42.0
bpy.context.view_layer.update()
print("step11 done")
