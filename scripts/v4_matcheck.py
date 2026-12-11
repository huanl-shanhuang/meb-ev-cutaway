# -*- coding: utf-8 -*-
import bpy, json
info = {}
# 1. 所有 alpha<1 或含 Transparent BSDF 的材质，检查混合模式
susp = []
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    a = bsdf.inputs['Alpha'].default_value if bsdf else None
    has_transp = any(n.type == 'BSDF_TRANSPARENT' for n in m.node_tree.nodes)
    method = getattr(m, 'surface_render_method', '?')
    if (a is not None and a < 0.999) or has_transp:
        susp.append({"mat": m.name, "alpha": (round(a,3) if a is not None else None),
                     "has_transparent_bsdf": has_transp, "method": method, "users": m.users})
info["transparent_mats"] = susp
# 2. v4 新增材质
info["v4_mats"] = [m.name for m in bpy.data.materials if m.name.startswith("MAT_V4")]
# 3. OPT_V4 计数
info["opt_v4"] = len([o for o in bpy.data.objects if o.name.startswith("OPT_V4")])
info["total_objs"] = len(bpy.data.objects); info["total_mats"] = len(bpy.data.materials)
info["look"] = bpy.context.scene.view_settings.look
info["view_transform"] = bpy.context.scene.view_settings.view_transform
info["exposure"] = bpy.context.scene.view_settings.exposure
print("T:" + json.dumps(info, ensure_ascii=False))