import bpy, json
sc = bpy.context.scene
cam = bpy.data.objects.get("Cam_Structure_LowRight")
d = {
 "file": bpy.data.filepath,
 "frame_current": sc.frame_current,
 "frame_start": sc.frame_start,
 "exposure": round(sc.view_settings.exposure, 3),
 "look": sc.view_settings.look,
 "view_transform": sc.view_settings.view_transform,
 "cam_loc": [round(v, 3) for v in cam.location] if cam else None,
 "cam_lens": cam.data.lens if cam else None,
 "res": [sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
 "samples": sc.cycles.samples,
 "lights": {o.name: round(o.data.energy, 1) for o in bpy.data.objects if o.type == 'LIGHT'},
 "wireframe_nodes": {m.name: sum(1 for n in m.node_tree.nodes if n.type == 'WIREFRAME_FRAME' or n.bl_idname == 'ShaderNodeWireframe')
                     for m in bpy.data.materials if m.use_nodes and any(n.bl_idname == 'ShaderNodeWireframe' for n in m.node_tree.nodes)},
 "reducer_method": getattr(bpy.data.materials.get("MAT_V4_ReducerXRay"), 'surface_render_method', '?'),
 "seat_bsdf_color": None,
}
m = bpy.data.materials.get("MAT_STR_Seat")
if m and m.use_nodes:
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b:
        d["seat_bsdf_color"] = [round(v, 3) for v in b.inputs['Base Color'].default_value]
print("CHK:" + json.dumps(d, ensure_ascii=False))