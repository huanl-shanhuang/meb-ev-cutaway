import bpy, json, os

out = {}
scene = bpy.context.scene

# 1) 所有材质清单
mats = {}
for m in bpy.data.materials:
    d = {"users": m.users, "use_nodes": bool(m.use_nodes)}
    try:
        d["surface_render_method"] = m.surface_render_method
    except Exception as e:
        d["surface_render_method"] = "N/A"
    try:
        d["blend_method"] = m.blend_method
    except Exception:
        d["blend_method"] = "N/A"
    if m.use_nodes and m.node_tree:
        bsdf = None
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                bsdf = n
                break
        if bsdf:
            def val(k):
                try:
                    s = bsdf.inputs[k]
                    if s.is_linked:
                        return "LINKED<" + (s.links[0].from_node.name if s.links else "?") + ">"
                    v = s.default_value
                    if hasattr(v, "__len__"):
                        return [round(x, 4) for x in v]
                    return round(v, 4)
                except Exception as e:
                    return "ERR:" + str(e)[:40]
            d["base_color"] = val("Base Color")
            d["alpha"] = val("Alpha")
            d["metallic"] = val("Metallic")
            d["roughness"] = val("Roughness")
            d["ior"] = val("IOR")
            for k in ("Transmission Weight", "Transmission"):
                try:
                    d["transmission"] = val(k)
                    break
                except Exception:
                    pass
            for k in ("Emission Color", "Emission"):
                try:
                    d["emission_color"] = val(k)
                    break
                except Exception:
                    pass
            try:
                d["emission_strength"] = val("Emission Strength")
            except Exception:
                pass
        # 其它节点类型
        d["node_types"] = sorted({n.type for n in m.node_tree.nodes})
    mats[m.name] = d
out["materials"] = mats

# 2) 车身外覆盖件对象 -> 材质槽
shell_keys = ("BodyShell", "Door_", "Fender_", "Roof_", "Tailgate", "Hood", "Bumper", "Glass_", "Windshield", "RearGlass", "QuarterGlass", "Mirror", "Grille", "灯", "Light")
objs = {}
for o in scene.objects:
    if o.type != 'MESH':
        continue
    if any(k in o.name for k in shell_keys):
        objs[o.name] = {
            "hide_render": bool(o.hide_render),
            "hide_viewport": bool(o.hide_get()) if hasattr(o, "hide_get") else None,
            "collections": [c.name for c in o.users_collection],
            "slots": [s.material.name if s.material else None for s in o.material_slots],
        }
out["shell_objects"] = objs

# 3) 世界 / 色彩管理
out["view_transform"] = scene.view_settings.view_transform
out["look"] = scene.view_settings.look
out["exposure"] = scene.view_settings.exposure
out["res"] = [scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage]
out["samples"] = scene.cycles.samples if hasattr(scene, "cycles") else None
out["frame"] = scene.frame_current
out["blend_filepath"] = bpy.data.filepath

p = r"D:\豆包输出\MEB_EV_Model\_v5_body_mat_probe.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("WROTE", p)
print("MATCOUNT", len(mats), "SHELLOBJ", len(objs))
