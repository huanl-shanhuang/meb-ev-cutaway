# -*- coding: utf-8 -*-
# 读取 _struct_v3_dump.json，生成结构化纯文本现状清单
import json, datetime, os

base = r"D:\豆包输出\MEB_EV_Model"
dump = json.load(open(os.path.join(base, "_struct_v3_dump.json"), encoding="utf-8"))
L = []
def w(s=""): L.append(s)

meta = dump["meta"]; r = dump["render"]

w("=" * 90)
w("MEB 纯电整车 Blender 工程 · 现状全量数据清单（v3 剖切版）")
w("=" * 90)
w("用途: 供外部 AI（Gemini）仅凭本文本掌握当前场景的结构、参数、坐标与材质，再给出优化建模指导。")
w("生成方式: BlenderMCP 实时读取当前打开工程导出，非人工推断；所有坐标为世界坐标（除标注局部位置外）。")
w(f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
w(f"工程文件: {meta['blend']}")
w("")
w("【坐标与单位口径（锁死，后续指导不得改动）】")
w("- 坐标系: +X 车头方向，+Y 车辆左侧，+Z 向上；原点=地面、轴距中点；1 Blender 单位 = 1 m。")
w("- 整车尺寸参考: 轴距 2.765 m，车长 4.26 m，车宽 1.809 m，车高 1.45 m，轮胎外径 0.68 m；")
w("  车轮中心 x=±1.383、z=0.34。")
w("- 包围盒格式: 长(X)×宽(Y)×高(Z)，单位 m；中心为世界坐标 (x,y,z)。")
w("- 可见性: hide_render=True 表示排除出 Cycles 渲染；hide_viewport 仅影响视口。")
w("")

# 一、总览
w("【一、场景总览】")
w(f"- 对象总数: {meta['object_count']}")
w(f"- 网格数据块: {meta['mesh_count']}")
w(f"- 材质数量: {meta['material_count']}")
w(f"- 顶点合计: {meta['total_verts']:,}")
w(f"- 面合计: {meta['total_faces']:,}")
w(f"- 当前激活相机: {r['camera']}")
w("")

# 二、渲染参数
w("【二、渲染与场景参数】")
w(f"- 引擎: {r['engine']}")
w(f"- 分辨率: {r['resolution_x']} × {r['resolution_y']}（百分比 {r['resolution_percentage']}%）")
w(f"- 输出格式: {r['image_format']}")
w(f"- 渲染输出路径: {r['filepath']}")
w(f"- 透明背景 film_transparent: {r['film_transparent']}")
w(f"- 视图变换 view_transform: {r['view_transform']}，gamma: {r['view_gamma']}")
if "cycles_samples" in r:
    w(f"- Cycles 采样: {r['cycles_samples']}，设备: {r['cycles_device']}")
    w(f"- Cycles 反弹: 最大 {r['cycles_max_bounces']}，漫射 {r['cycles_diffuse_bounces']}，光泽 {r['cycles_glossy_bounces']}")
w("")

# 三、相机
w("【三、相机清单】")
for i, c in enumerate(dump["cameras"], 1):
    w(f"{i}. {c['name']}")
    w(f"   位置: {tuple(c['location'])}")
    w(f"   旋转(欧拉角 度): {tuple(c['rotation_deg'])}")
    w(f"   焦距: {c['lens']} mm，传感器宽: {c['sensor_width']} mm")
    w(f"   裁剪: 近 {c['clip_start']} / 远 {c['clip_end']}")
    w(f"   朝向近似目标: {tuple(c['target_approx'])}")
w("")

# 四、灯光
w("【四、灯光清单】")
for i, l in enumerate(dump["lights"], 1):
    w(f"{i}. {l['name']} [{l['light_type']}]")
    w(f"   位置: {tuple(l['location'])}，旋转(度): {tuple(l['rotation_deg'])}")
    w(f"   能量: {l['energy']}，颜色: {tuple(l['color'])}，尺寸: {l['size']}，聚光角: {l['spot_size']}")
w("")

# 五、集合概览
w("【五、集合结构概览】")
w(f"{'集合名':32} {'对象':>5} {'顶点':>9} {'面':>9}")
for cn, cv in dump["collections"].items():
    w(f"{cn:32} {cv['objects']:>5} {cv['verts']:>9,} {cv['faces']:>9,}")
w("")

# 六、逐对象明细
w("【六、逐对象明细（按集合分组，全字段）】")
by_col = {}
for e in dump["objects"]:
    by_col.setdefault(e["collection"], []).append(e)

def mat_line(m):
    if not m:
        return "(无材质)"
    bc = m.get("base_color")
    parts = [m["name"]]
    parts.append("base=" + (str([round(x,3) for x in bc]) if bc else "None"))
    parts.append("metallic=" + str(m.get("metallic")))
    parts.append("rough=" + str(m.get("roughness")))
    parts.append("alpha=" + str(m.get("alpha")))
    parts.append("emit=" + str(m.get("emission_strength")))
    parts.append("method=" + str(m.get("surface_render_method") or m.get("blend_method")))
    return " | ".join(parts)

for cn, members in by_col.items():
    w("-" * 90)
    w(f"== 集合: {cn}（{len(members)} 个对象）")
    w("-" * 90)
    for i, e in enumerate(members, 1):
        w(f"  {i:02d}. {e['name']} [{e['type']}]")
        if e["type"] == "MESH":
            w(f"      网格数据块: {e['mesh']}（mesh_users={e['mesh_users']}）")
            w(f"      顶点/面: {e['verts']} / {e['faces']}")
            w(f"      包围盒(X×Y×Z): {'×'.join(str(x) for x in e['bbox_dim'])}")
            w(f"      中心(世界): {tuple(e['center'])}")
            w(f"      局部位置: {tuple(e['location'])}，旋转(度): {tuple(e['rotation_deg'])}，缩放: {tuple(e['scale'])}")
        else:
            w(f"      局部位置: {tuple(e['location'])}，旋转(度): {tuple(e['rotation_deg'])}，缩放: {tuple(e['scale'])}")
        w(f"      父级: {e['parent'] or '（无父级）'}")
        w(f"      渲染隐藏: {'是' if e['hide_render'] else '否'}；视口隐藏: {'是' if e['hide_viewport'] else '否'}；可见: {'是' if e['visible'] else '否'}")
        if e.get("materials"):
            for m in e["materials"]:
                w(f"      材质: {mat_line(m)}")
        if e.get("curve_bevel_depth") is not None:
            w(f"      曲线管径 bevel_depth: {e['curve_bevel_depth']}")
    w("")

# 七、材质总表
w("【七、材质总表】")
for mn, m in dump["materials"].items():
    bc = m.get("base_color")
    w(f"- {mn} | base={[round(x,3) for x in bc] if bc else 'None'} | metallic={m.get('metallic')} | "
      f"rough={m.get('roughness')} | alpha={m.get('alpha')} | emit={m.get('emission_strength')} | "
      f"method={m.get('surface_render_method') or m.get('blend_method')}")
w("")

# 八、OPT 新增件
w("【八、本轮 PHASE A→D 新增件（OPT_ 前缀，幂等可清理）】")
opt_groups = dump["opt_groups"]
w("- 前缀分组计数: " + ", ".join(f"{k}={v}" for k, v in opt_groups.items()))
w("")
for e in dump["objects"]:
    if e["name"].startswith("OPT_"):
        line = f"  · {e['name']}"
        if e["type"] == "MESH":
            line += f" | 中心 {tuple(e['center'])} | 包围盒 {'×'.join(str(x) for x in e['bbox_dim'])} | {e['verts']}v/{e['faces']}f"
        mats = [m["name"] for m in e.get("materials", []) if m]
        if mats:
            line += f" | 材质: {', '.join(mats)}"
        w(line)
w("")

# 九、状态与铁律
w("【九、保留项铁律（后续指导必须遵守）】")
w("- 内部零件位置/尺寸/层级/原点/对象命名/材质归属/动画片段保持不变；")
w("- 车门/引擎盖/尾门/车轮铰链原点、旋转轴、运动范围、约束、NLA 轨道与动画片段保留；")
w("- 不破坏对象命名、集合层级、parts.json 字段、GLB 节点层级与已有相机；")
w("- 不复制真实品牌 Logo、车标、轮胎/卡钳品牌文字；")
w("- 渲染排除出图必须设置 hide_render=True（hide_set 只管视口，Cycles 仍会画）；")
w("- 改完相机必须 view_layer.update() 再读世界坐标投影。")
w("")
w("【十、当前已知短板（事实记录，供下一步优先级参考）】")
w("- 座椅已由 8 顶点方块升级为带侧翼/腰托/缝线的曲面，但曲面偏光滑、缺少缝线材质与面料纹理；")
w("- 电池内部隔梁/铜排/模组在当前前右 3/4 俯视角度下被地板与座椅遮挡，辨识度有限；")
w("- 车身外壳半透明后仍有一层白雾感，轮廓高光够用但不够干净；")
w("- 材质表中存在早期未使用的旧版材质（Doubao_*、MAT_Alu/Steel/Cast/Battery/HV/Cool/Module 等），可按‘无使用对象’清理；")
w("- 后三电（后置电机/电控/后悬）在后排座椅下方，辨识度偏低。")

out_txt = os.path.join(base, "MEB_EV_v3_工程现状全量清单.txt")
open(out_txt, "w", encoding="utf-8").write("\n".join(L))
print("TXT_OK", out_txt, len(L), "lines", os.path.getsize(out_txt), "bytes")
