import bpy, json

scene = bpy.context.scene
out = {}

# 1) 材质 -> 对象
targets = ["MAT_Body", "MAT_BodyCut", "MAT_Cutaway_Body", "MAT_Cutaway_Glass",
           "MAT_V42_UltraGhost", "MAT_V42_SillR_XRay"]
mat2obj = {t: [] for t in targets}
for o in scene.objects:
    if o.type != 'MESH':
        continue
    for s in o.material_slots:
        if s.material and s.material.name in mat2obj:
            mat2obj[s.material.name].append(o.name)
out["mat_to_objects"] = {k: sorted(v) for k, v in mat2obj.items()}

# 2) 节点树
def dump_tree(mname):
    m = bpy.data.materials.get(mname)
    if not m or not m.node_tree:
        return None
    nodes = []
    for n in m.node_tree.nodes:
        d = {"name": n.name, "type": n.type}
        ins = {}
        for i, s in enumerate(n.inputs):
            key = "%s#%d" % (s.name, i)
            if s.is_linked:
                ins[key] = "LINK<%s.%s>" % (s.links[0].from_node.name, s.links[0].from_socket.name)
            else:
                try:
                    v = s.default_value
                    if hasattr(v, "__len__"):
                        ins[key] = [round(x, 4) for x in v]
                    else:
                        ins[key] = round(v, 4)
                except Exception:
                    ins[key] = "?"
        d["inputs"] = ins
        for attr in ("blend", "clamp", "interpolation_type"):
            try:
                v = getattr(n, attr)
                d[attr] = round(v, 4) if isinstance(v, float) else str(v)
            except Exception:
                pass
        nodes.append(d)
    links = [(l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name)
             for l in m.node_tree.links]
    return {"nodes": nodes, "links": links}

out["trees"] = {t: dump_tree(t) for t in
                ["MAT_Cutaway_Body", "MAT_V42_UltraGhost", "MAT_Body", "MAT_Cutaway_Glass"]}

# 3) 帧 / 动画
out["frame_range"] = [scene.frame_start, scene.frame_end]
out["frame_current"] = scene.frame_current
anim = []
for o in scene.objects:
    ad = o.animation_data
    if ad and (ad.action or len(ad.nla_tracks) > 0):
        anim.append(o.name)
out["animated_objects"] = sorted(anim)
out["animated_count"] = len(anim)

def wpos(names):
    r = {}
    for n in names:
        o = scene.objects.get(n)
        if not o:
            continue
        r[n] = [round(x, 4) for x in o.matrix_world.translation]
    return r

key = ["BatteryPack_电池包", "MotorF_Housing", "SeatFR_Backrest", "Dashboard_仪表台",
       "BodyShell_L_白车身左半", "Roof_车顶", "Door_FL_左前车门", "Hood_引擎盖",
       "M4_BIW_PillarB_L", "M4_BIW_RoofRail_R", "M4_BIW_SillInner_R", "M4_BIW_PillarC_R"]
out["pos_at_current"] = wpos(key)
scene.frame_set(1)
bpy.context.view_layer.update()
out["pos_at_frame1"] = wpos(key)
out["frame_after"] = scene.frame_current

p = r"D:\豆包输出\MEB_EV_Model\_v5_body_probe2.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("WROTE", p)
