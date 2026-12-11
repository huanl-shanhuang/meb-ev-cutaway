# -*- coding: utf-8 -*-
# 第 1 步：零建模成本的显隐与透视优化
import bpy, json, traceback

report = {"found": {}, "missing": [], "render": None, "errors": []}

def get(name):
    o = bpy.data.objects.get(name)
    if o is None:
        report["missing"].append(name)
    return o

# ---------- 1. 先另存为 v2，保留原工程 ----------
out_blend = r"D:\豆包输出\MEB_EV_Model\MEB_EV_Structure_cutaway_v2.blend"
try:
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    report["blend_saved"] = out_blend
except Exception:
    report["errors"].append("save_as: " + traceback.format_exc())

sc = bpy.context.scene

# ---------- 2. 开启高压线束 / 冷却管路渲染 ----------
for n in ["HV_Harness_高压线束", "Cooling_Pipe_冷却管路"]:
    o = get(n)
    if o:
        o.hide_render = False
        o.hide_viewport = False
        report["found"][n] = {"hide_render": o.hide_render, "hide_viewport": o.hide_viewport}

# ---------- 材质工具：复制独立材质并设半透明 ----------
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

def xray_copy(mat, alpha, suffix):
    if mat is None:
        return None
    nm = mat.name + suffix
    dup = bpy.data.materials.get(nm)
    if dup is None:
        dup = mat.copy()
        dup.name = nm
    set_alpha(dup, alpha)
    return dup

# ---------- 3. 电池包壳体半透明；模组自发光 1.6 -> 0.4 ----------
bp = get("BatteryPack_电池包")
if bp:
    src = bpy.data.materials.get("MAT_STR_BatteryPack")
    pack = bpy.data.materials.get("MAT_STR_BatteryPack_XRay")
    if pack is None:
        pack = (src.copy() if src else bpy.data.materials.new("MAT_STR_BatteryPack_XRay"))
        pack.name = "MAT_STR_BatteryPack_XRay"
    pack.diffuse_color = (0.12, 0.13, 0.15, 0.3)
    set_alpha(pack, 0.3)
    if pack.use_nodes:
        for node in pack.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                if "Base Color" in node.inputs:
                    node.inputs["Base Color"].default_value = (0.12, 0.13, 0.15, 1.0)
                if "Metallic" in node.inputs:
                    node.inputs["Metallic"].default_value = 0.6
                if "Roughness" in node.inputs:
                    node.inputs["Roughness"].default_value = 0.5
    bp.data.materials.clear()
    bp.data.materials.append(pack)
    report["found"]["BatteryPack_电池包"] = {"alpha": 0.3}

mod = bpy.data.materials.get("MAT_STR_Module")
if mod and mod.use_nodes:
    for node in mod.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            if "Emission Strength" in node.inputs:
                node.inputs["Emission Strength"].default_value = 0.4
            elif "Emission" in node.inputs:
                node.inputs["Emission"].default_value = 0.4
    report["found"]["MAT_STR_Module"] = {"emission_strength": 0.4}

# ---------- 4. 右后轮 X-Ray（独立复制网格 + 独立材质，不影响其他三轮）----------
rr = get("Wheel_RR_右后车轮")
if rr:
    rr.data = rr.data.copy()
    rr.data.name = "Wheel_RR_mesh_XRay"
    new_mats = []
    for slot in rr.material_slots:
        new_mats.append(xray_copy(slot.material, 0.25, "_XRay"))
    rr.data.materials.clear()
    for m in new_mats:
        if m:
            rr.data.materials.append(m)
    report["found"]["Wheel_RR_右后车轮"] = {"mesh_dup": True, "alpha": 0.25,
                                            "slots": [m.name for m in new_mats if m]}

# ---------- 5. 副车架：精细件开显，简陋方块件隐藏 ----------
for n in ["Subframe_Front_前副车架", "Subframe_Rear_后副车架"]:
    o = get(n)
    if o:
        o.hide_render = False
        o.hide_viewport = False
        report["found"][n] = {"hide_render": False}

for n in ["SubframeFront_Cross", "SubframeFront_Rail_L", "SubframeFront_Rail_R",
          "SubframeRear_Cross", "SubframeRear_Rail_L", "SubframeRear_Rail_R"]:
    o = get(n)
    if o:
        o.hide_render = True
        report["found"][n] = {"hide_render": True}

# ---------- 相机 / 渲染 ----------
cam = bpy.data.objects.get("Cam_Structure_LowRight")
if cam:
    sc.camera = cam
    report["camera"] = cam.name

bpy.context.view_layer.update()

sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = r"D:\豆包输出\MEB_EV_Model\_step1_preview.png"
if sc.render.engine == 'CYCLES':
    sc.cycles.samples = 24

try:
    bpy.ops.render.render(write_still=True)
    report["render"] = sc.render.filepath
except Exception:
    report["errors"].append("render: " + traceback.format_exc())

print("RESULT_JSON:" + json.dumps(report, ensure_ascii=False))
