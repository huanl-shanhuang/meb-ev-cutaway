# -*- coding: utf-8 -*-
"""
Blender 侧锚点投影探针：在当前相机下把零件世界坐标投影成归一化屏幕坐标，
输出给 Pillow 标注合成脚本使用。

运行方式（经 Blender MCP execute_code 把本文件内容送入）：
    import bpy, json
    ... 见脚本末尾 "PROJJSON" 打印行

换车型只改下面三段配置：
  CAM_NAME  相机对象名
  PARTS     [显示名, 规格, 世界坐标(x,y,z)]
  REF_POINT 尺寸参考点（尾/头/轮心/车顶/胎顶/地面），用于尺寸线投影
"""
import bpy
import json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

# ---------------- 配置区（按车型修改） ----------------
CAM_NAME = "Cam_Structure_LowRight"

# [名称, 规格, (x, y, z)]，坐标原点=地面轴距中点，1 单位=1 m
PARTS = [
    ["前驱动电机",   "永磁同步电机",  (1.35, -0.21, 0.46)],
    ["减速器",       "单级减速器",   (1.18, -0.30, 0.36)],
    ["高压线束",     "橙色 HV 线缆", (0.55, -0.42, 0.58)],
    ["前副车架",     "铝合金副车架", (1.32, -0.50, 0.38)],
    ["转向机",       "电动助力转向", (1.62, -0.28, 0.34)],
    ["前制动盘",     "通风制动盘",   (1.30, -0.74, 0.44)],
    ["前悬下摆臂",   "麦弗逊下摆臂", (1.45, -0.55, 0.26)],
    ["动力电池包",   "液冷电池包",   (-0.10, -0.62, 0.24)],
    ["电芯模组",     "磷酸铁锂模组", (0.60, -0.36, 0.24)],
    ["液冷板",       "电池液冷板",   (-0.60, -0.55, 0.20)],
    ["乘员舱",       "座椅·仪表台",   (0.20, -0.30, 0.92)],
    ["后驱动电机",   "永磁同步电机", (-1.40, 0.23, 0.52)],
    ["后电机控制器", "MCU 电控",     (-1.43, -0.06, 0.68)],
    ["后悬弹簧",     "螺旋弹簧减震", (-1.42, -0.49, 0.72)],
]

# 尺寸参考点（世界坐标）：投影后供尺寸线使用
REF_POINTS = {
    "tail":     (-2.13, 0.0, 0.35),
    "nose":     ( 2.13, 0.0, 0.35),
    "wheel_r":  (-1.3825, 0.0, 0.34),
    "wheel_f":  ( 1.3825, 0.0, 0.34),
    "roof":     ( 0.0, 0.0, 1.45),
    "tire_top": (-1.3825, 0.0, 0.68),
    "ground_r": (-1.3825, -0.6, 0.0),
    "ground_f": ( 1.3825, -0.6, 0.0),
}

# 车型尺寸标签（标注层文字）
DIM_LABELS = {
    "length": "车长 4 260 mm",
    "wheelbase": "轴距 2 765 mm",
    "height": "1 450 mm",
    "tire": "Ø 680",
}
# ---------------- 配置区结束 ----------------

scene = bpy.context.scene
cam = bpy.data.objects.get(CAM_NAME)
bpy.context.view_layer.update()  # 必须先更新视图层，否则读到旧机位


def project(co):
    v = Vector(co)
    return [round(x, 5) for x in world_to_camera_view(scene, cam, v)]


out_parts = [[name, spec, project(coord)] for name, spec, coord in PARTS]
out_ref = {key: project(coord) for key, coord in REF_POINTS.items()}

payload = {"parts": out_parts, "ref": out_ref, "dims": DIM_LABELS}
# MCP 侧捕获本行 JSON，写入 _proj.json
print("PROJJSON", json.dumps(payload, ensure_ascii=False))

