# -*- coding: utf-8 -*-
# 第 2 步：前右 3/4 俯视机位 + 掀开地毯 + 车身外壳更通透
import bpy, json, traceback
from mathutils import Vector

report = {"found": {}, "missing": [], "errors": []}

def get(name):
    o = bpy.data.objects.get(name)
    if o is None:
        report["missing"].append(name)
    return o

sc = bpy.context.scene

# ---------- 1. 相机：前右 3/4 俯视 ----------
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam is None:
    cam = bpy.data.objects.new("Cam_Structure_LowRight", bpy.data.cameras.new("Cam_Structure_LowRight"))
    sc.collection.objects.link(cam)

cam.location = Vector((3.6, -3.4, 2.15))
target = Vector((0.15, 0.0, 0.55))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 45.0
cam.data.sensor_width = 36.0
sc.camera = cam
report["found"]["camera"] = {"loc": list(cam.location), "lens": cam.data.lens,
                             "target": list(target)}

# ---------- 2. 掀开地毯 ----------
carpet = get("Carpet")
if carpet:
    carpet.hide_render = True
    report["found"]["Carpet"] = {"hide_render": True}

# ---------- 3. 右侧门槛梁半透明 ----------
def set_alpha(mat, alpha):
    if mat is None:
        return
    mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1],
                         mat.diffuse_color[2], alpha)
    if mat.use_nodes:
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED' and "Alpha" in node.inputs:
                node.inputs["Alpha"].default_value = alpha
    if hasattr(mat, "surface_render_method"):
        try: mat.surface_render_method = 'BLEND'
        except Exception: pass
    if hasattr(mat, "blend_method"):
        try: mat.blend_method = 'BLEND'
        except Exception: pass

sill = get("SillRail_R")
if sill:
    src = sill.material_slots[0].material if sill.material_slots else None
    xray = bpy.data.materials.get("MAT_STR_ChassisRail_R_XRay")
    if xray is None:
        xray = (src.copy() if src else bpy.data.materials.new("MAT_STR_ChassisRail_R_XRay"))
        xray.name = "MAT_STR_ChassisRail_R_XRay"
    set_alpha(xray, 0.25)
    sill.data.materials.clear()
    sill.data.materials.append(xray)
    report["found"]["SillRail_R"] = {"alpha": 0.25}

# ---------- 4. 车身外壳材质更通透 ----------
body_targets = {"MAT_Body": 0.15, "MAT_BodyCut": 0.15, "MAT_Cutaway_Body": 0.18}
for mn, alpha in body_targets.items():
    m = bpy.data.materials.get(mn)
    if m:
        set_alpha(m, alpha)
        report["found"][mn] = {"alpha": alpha}
    else:
        report["missing"].append(mn)

bpy.context.view_layer.update()

# ---------- 5. 渲染小样 ----------
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_step2_preview.png"
if sc.render.engine == 'CYCLES':
    sc.cycles.samples = 24

try:
    bpy.ops.render.render(write_still=True)
    report["render"] = sc.render.filepath
except Exception:
    report["errors"].append("render: " + traceback.format_exc())

print("RESULT_JSON:" + json.dumps(report, ensure_ascii=False))
