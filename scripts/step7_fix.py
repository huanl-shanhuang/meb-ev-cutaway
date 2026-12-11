import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import meb_lib as L
import bpy
from mathutils import Vector

# 1) 遮挡座舱的大蓝门板 / 悬浮顶棚 / 地板大盒体 隐藏
for n in ["DoorPanel_L", "DoorPanel_R", "Headliner", "Floor_地板"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

# 2) 座椅蓝色微调（更深一点）
m = bpy.data.materials.get("MAT_STR_Seat")
if m:
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.14, 0.25, 0.48, 1.0)

# 3) 座舱补光加强
cf = bpy.data.objects.get("Light_CabinFill")
if cf:
    cf.data.energy = 42.0
    cf.data.size = 1.4

# 4) 相机：更靠前的右前 3/4
cam = bpy.data.objects.get("Cam_RefCutaway")
if cam is None:
    cd = bpy.data.cameras.new("Cam_RefCutaway")
    cam = bpy.data.objects.new("Cam_RefCutaway", cd)
    bpy.context.scene.collection.objects.link(cam)
eye = Vector((3.55, -3.30, 0.95))
tgt = Vector((0.0, 0.0, 0.50))
cam.location = eye
cam.rotation_euler = (tgt - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 42.0
bpy.context.scene.camera = cam
bpy.context.view_layer.update()
print("fixed: panels/headliner/floor hidden, camera 3/4", [round(v,3) for v in cam.location])
