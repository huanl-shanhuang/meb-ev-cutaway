# -*- coding: utf-8 -*-
"""阶段18b: 后台进程导出 GLB (整车层级 + 原相机 + 地面), 并清理孤立节点
用法: blender -b MEB_EV_Structure.blend --python 18b_export_glb.py
"""
import bpy, os, json, struct

OUT = r"D:\豆包输出\MEB_EV_Model"
sc = bpy.data.scenes["MEB_EV_Structure"]
sc.frame_set(1)
bpy.context.view_layer.update()

KEEP_CAM = ["Cam_Cutaway45_前45度半剖透视", "Cam_Explode_爆炸视图", "Cam_Front_正立面",
            "Cam_Side_侧视", "Cam_Top_俯视"]
root = bpy.data.objects["Vehicle_整车"]
sel = set()


def walk(o):
    sel.add(o.name)
    for c in o.children:
        walk(c)


walk(root)
for n in KEEP_CAM:
    if n in bpy.data.objects:
        sel.add(n)
if "Ground_地面" in bpy.data.objects:
    sel.add("Ground_地面")
sel.discard("Studio_Floor")

for o in bpy.data.objects:
    try:
        o.select_set(False)
    except Exception:
        pass
miss = []
for n in sel:
    o = bpy.data.objects.get(n)
    if o is None:
        miss.append(n)
        continue
    o.hide_set(False)
    o.select_set(True)
print("EXPORT objects %d, missing %d %s" % (len(sel), len(miss), miss[:5]))

glb = os.path.join(OUT, "MEB_EV_Structure.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', export_yup=True, export_apply=True,
    export_cameras=True, export_lights=False, export_extras=True,
    export_animations=True, export_animation_mode='NLA_TRACKS',
    export_nla_strips=True, export_force_sampling=True,
    export_optimize_animation_size=True, export_frame_range=False,
    export_anim_slide_to_zero=True, use_selection=True)
print("EXPORT glb %s %.2f MB" % (glb, os.path.getsize(glb) / 1048576.0))


def strip_orphan_nodes(path):
    data = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<III", data, 0)
    off = 12
    clen, ctype = struct.unpack_from("<II", data, off)
    j = json.loads(data[off + 8: off + 8 + clen].decode("utf-8"))
    rest = data[off + 8 + clen:]
    nodes = j.get("nodes", [])
    used = set()

    def add_children(i):
        for c in nodes[i].get("children", []):
            if c not in used:
                used.add(c)
                add_children(c)

    for s in j.get("scenes", []):
        for i in s.get("nodes", []):
            used.add(i)
            add_children(i)
    for a in j.get("animations", []):
        for ch in a.get("channels", []):
            t = ch.get("target", {})
            if "node" in t:
                used.add(t["node"])
    for s in j.get("skins", []):
        if "skeleton" in s:
            used.add(s["skeleton"])
        for jn in s.get("joints", []):
            used.add(jn)
    drop = set(i for i in range(len(nodes)) if i not in used or nodes[i].get("name") == "Studio_Floor")
    print("EXPORT nodes %d, orphans %d %s" % (len(nodes), len(drop),
          [nodes[i].get("name") for i in sorted(drop)][:8]))
    if drop:
        keep = [i for i in range(len(nodes)) if i not in drop]
        remap = {old: new for new, old in enumerate(keep)}
        j["nodes"] = [nodes[i] for i in keep]
        for n in j["nodes"]:
            if "children" in n:
                n["children"] = [remap[c] for c in n["children"] if c in remap]
        for s in j.get("scenes", []):
            s["nodes"] = [remap[i] for i in s.get("nodes", []) if i in remap]
        for a in j.get("animations", []):
            chans = []
            for ch in a.get("channels", []):
                t = ch.get("target", {})
                if "node" in t and t["node"] in remap:
                    t["node"] = remap[t["node"]]
                    chans.append(ch)
            a["channels"] = chans
        for s in j.get("skins", []):
            if "skeleton" in s and s["skeleton"] in remap:
                s["skeleton"] = remap[s["skeleton"]]
            if "joints" in s:
                s["joints"] = [remap[x] for x in s["joints"] if x in remap]
        js = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        js += b" " * ((4 - len(js) % 4) % 4)
        out = (struct.pack("<III", magic, ver, 12 + 8 + len(js) + len(rest)) +
               struct.pack("<II", len(js), ctype) + js + rest)
        open(path, "wb").write(out)
        print("EXPORT rewritten %.2f MB" % (os.path.getsize(path) / 1048576.0))
    print("EXPORT stats nodes=%d meshes=%d animations=%d materials=%d textures=%d" % (
        len(j.get("nodes", [])), len(j.get("meshes", [])), len(j.get("animations", [])),
        len(j.get("materials", [])), len(j.get("textures", []))))
    print("EXPORT anims:", [a.get("name") for a in j.get("animations", [])])


strip_orphan_nodes(glb)
print("EXPORT DONE")
