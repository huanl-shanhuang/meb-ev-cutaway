import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
import bpy

def recolor_cutaway(name, base, rough, metal, alpha_min, alpha_max):
    m = bpy.data.materials.get(name)
    bsdf = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    mr = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeMapRange'), None)
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if mr:
        # 把透明度映射范围压到半透
        mr.inputs['To Min'].default_value = alpha_min
        mr.inputs['To Max'].default_value = alpha_max
        # 关掉插值，避免正面过白
        mr.clamp = True
    m.surface_render_method = 'BLENDED'

recolor_cutaway("MAT_Cutaway_Body",  (0.62, 0.72, 0.86), 0.25, 0.15, 0.20, 0.40)
recolor_cutaway("MAT_Cutaway_Glass", (0.78, 0.84, 0.93), 0.20, 0.05, 0.12, 0.25)

# 灯光现状摸底
for o in bpy.context.scene.objects:
    if o.type == 'LIGHT':
        print(f"{o.name:32s} type={o.data.type:6s} energy={o.data.energy:7.1f} loc={[round(v,2) for v in o.location]}")

# 相机：前右 3/4 低机位
from mathutils import Vector
cam = bpy.data.objects.get("Cam_RefCutaway")
if cam is None:
    cd = bpy.data.cameras.new("Cam_RefCutaway")
    cam = bpy.data.objects.new("Cam_RefCutaway", cd)
    bpy.context.scene.collection.objects.link(cam)
eye = Vector((2.85, -4.40, 1.02))
tgt = Vector((0.05, 0.0, 0.52))
cam.location = eye
cam.rotation_euler = (tgt - eye).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 40.0
cam.data.clip_start = 0.05
cam.data.clip_end = 100.0
bpy.context.scene.camera = cam
bpy.context.view_layer.update()
print("camera set:", [round(v,3) for v in cam.location], "lens", cam.data.lens)
