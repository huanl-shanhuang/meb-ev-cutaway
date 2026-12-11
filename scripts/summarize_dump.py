import json, io

d = json.load(open(r"D:\豆包输出\MEB_EV_Model\_struct_dump2.json", encoding="utf-8"))
out = io.StringIO()
def w(s=""): out.write(s + "\n")

t = d["totals"]
w(f"# 场景总览  对象 {t['objects']}  网格 {t['meshes']}  材质 {t['mats']}  顶点 {t['scene_verts']}  面 {t['scene_faces']}")
w()

for cname, c in d["collections"].items():
    w(f"## {cname}  —  {c['objects']} 对象 / {c['verts']} 顶点 / {c['faces']} 面")
    w("| 对象 | 顶点 | 面 | 包围盒(长×宽×高) | 中心(x,y,z) | 父级 | 隐藏 | 材质(色/糙/金/自发光) |")
    w("|---|---:|---:|---|---|---|---|---|")
    for i in c["items"]:
        mats = " / ".join(
            f"{m['name']} {m.get('base')} r{m.get('rough')} m{m.get('metal')} e{m.get('emit')}"
            for m in i["mats"] if m["name"])
        bb = "×".join(str(x) for x in (i["bbox"] or []))
        ce = ",".join(str(x) for x in (i["center"] or []))
        w(f"| {i['name']} | {i['verts']} | {i['faces']} | {bb} | {ce} | {i['parent'] or '—'} | {'是' if i['hide_render'] else '否'} | {mats} |")
    w()

w("## 材质总表")
w("| 材质 | 基色 | 糙度 | 金属 | 自发光 | 透明度 |")
w("|---|---|---:|---:|---:|---:|")
for mn, m in d["materials"].items():
    w(f"| {mn} | {m.get('base')} | {m.get('rough')} | {m.get('metal')} | {m.get('emit')} | {m.get('alpha')} |")

open(r"D:\豆包输出\MEB_EV_Model\_struct_report.md", "w", encoding="utf-8").write(out.getvalue())
print("OK", len(d["collections"]), "collections", len(d["materials"]), "mats")
