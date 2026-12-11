# -*- coding: utf-8 -*-
import json

d = json.load(open(r"D:\豆包输出\MEB_EV_Model\_struct_dump2.json", encoding="utf-8"))
t = d["totals"]
L = []
def w(s=""): L.append(s)

w("=" * 78)
w("MEB 纯电整车 Blender 场景 · 完整结构清单（供优化建模指令使用）")
w("=" * 78)
w("坐标系：+X 车头方向，+Y 车辆左侧，+Z 向上；原点=地面轴距中点；1 单位=1 m。")
w("尺寸单位均为米；包围盒格式 长(X)×宽(Y)×高(Z)；中心为世界坐标 (x,y,z)。")
w("可见性：hide_render=True 表示该对象已被排除出渲染（不影响视口）。")
w("")
w(f"场景总计：对象 {t['objects']} 个，网格 {t['meshes']} 个，材质 {t['mats']} 个，"
  f"顶点 {t['scene_verts']}，面 {t['scene_faces']}。")
w("")

def mat_str(ms):
    out = []
    for m in ms:
        if not m["name"]:
            out.append("(无材质)")
            continue
        parts = [m["name"]]
        if "base" in m: parts.append("基色" + str(m["base"]))
        if "rough" in m: parts.append("糙度" + str(m["rough"]))
        if "metal" in m: parts.append("金属度" + str(m["metal"]))
        if "emit" in m: parts.append("自发光" + str(m["emit"]))
        parts.append("透明度" + str(m["alpha"]))
        out.append(" / ".join(parts))
    return " ; ".join(out)

for cname, c in d["collections"].items():
    w("-" * 78)
    w(f"【{cname}】 {c['objects']} 个网格对象，合计 {c['verts']} 顶点，{c['faces']} 面")
    w("-" * 78)
    for i, it in enumerate(c["items"], 1):
        bb = "×".join(str(x) for x in (it["bbox"] or []))
        ce = "(" + ",".join(str(x) for x in (it["center"] or [])) + ")"
        rot = "(" + ",".join(str(x) for x in it["rot_deg"]) + ")"
        w(f"  {i:02d}. {it['name']}")
        w(f"      网格数据块: {it['mesh']}")
        w(f"      顶点/面: {it['verts']} / {it['faces']}")
        w(f"      包围盒(X×Y×Z): {bb}")
        w(f"      中心坐标: {ce}")
        w(f"      旋转(欧拉角 度): {rot}")
        w(f"      父级: {it['parent'] or '（无父级）'}")
        w(f"      渲染隐藏: {'是' if it['hide_render'] else '否'}")
        w(f"      材质: {mat_str(it['mats'])}")
    w("")

w("=" * 78)
w("【材质总表】（共 %d 个）" % len(d["materials"]))
w("=" * 78)
for mn, m in d["materials"].items():
    base = m.get("base")
    rough = m.get("rough"); metal = m.get("metal"); emit = m.get("emit")
    w(f"  - {mn} | 基色 {base} | 糙度 {rough} | 金属度 {metal} | 自发光 {emit} | 透明度 {m.get('alpha')}")

open(r"D:\豆包输出\MEB_EV_Model\_struct_full_report.txt", "w", encoding="utf-8").write("\n".join(L))
print("OK", len(L), "lines")
