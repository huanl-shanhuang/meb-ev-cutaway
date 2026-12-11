import bpy, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

# 1) 仪表台压深，贴近参考图黑色内饰
pad = bpy.data.objects.get("Dashboard_Pad")
if pad:
    m = pad.data.materials[0]
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.08, 0.09, 0.10, 1.0)

# 2) 座舱补光 + 整体曝光
cf = bpy.data.objects.get("Light_CabinFill")
if cf: cf.data.energy = 60.0
sc = bpy.context.scene
sc.view_settings.exposure = -0.55

# 3) 检查后三电可见性
for n in ["Motor_后置驱动电机", "Reducer_减速器", "MotorController_电机控制器", "MotorRotor_电机转子"]:
    o = bpy.data.objects.get(n)
    if o:
        print(n, "hr=", o.hide_render, "loc=", [round(v, 2) for v in o.location])

# 4) 更新锚点投影（当前相机）
cam = bpy.data.objects.get("Cam_RefCutaway")
bpy.context.view_layer.update()
anchors = {
    "rear_motor": (-1.40, 0.23, 0.52),
    "rear_ctrl":  (-1.43, -0.06, 0.68),
    "rear_arm":   (-1.38, -0.46, 0.30),
    "rear_spring":(-1.42, -0.49, 0.72),
    "rear_disc":  (-1.38, -0.70, 0.34),
    "cooling":    (-0.60, -0.55, 0.20),
    "pack":       (-0.10, -0.62, 0.24),
    "module":     (0.60, -0.36, 0.24),
    "cabin":      (0.20, -0.30, 0.92),
    "hv":         (0.55, -0.42, 0.58),
    "front_sub":  (1.32, -0.50, 0.38),
    "steer":      (1.62, -0.28, 0.34),
    "front_disc": (1.30, -0.74, 0.44),
    "front_motor":(1.35, -0.21, 0.46),
}
proj = {k: [round(x, 5) for x in world_to_camera_view(sc, cam, Vector(co))] for k, co in anchors.items()}
print("PROJ", json.dumps(proj, ensure_ascii=False))
