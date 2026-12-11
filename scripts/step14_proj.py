import bpy, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sc = bpy.context.scene
cam = bpy.data.objects.get("Cam_RefCutaway")
bpy.context.view_layer.update()

def p(co):
    v = Vector(co)
    return [round(x, 5) for x in world_to_camera_view(sc, cam, v)]

parts = [
    ("前驱动电机",   "永磁同步电机",  (1.35, -0.21, 0.46)),
    ("减速器",       "单级减速器",   (1.18, -0.30, 0.36)),
    ("高压线束",     "橙色 HV 线缆", (0.55, -0.42, 0.58)),
    ("前副车架",     "铝合金副车架", (1.32, -0.50, 0.38)),
    ("转向机",       "电动助力转向", (1.62, -0.28, 0.34)),
    ("前制动盘",     "通风制动盘",   (1.30, -0.74, 0.44)),
    ("前悬下摆臂",   "麦弗逊下摆臂", (1.45, -0.55, 0.26)),
    ("动力电池包",   "液冷电池包",   (-0.10, -0.62, 0.24)),
    ("电芯模组",     "磷酸铁锂模组", (0.60, -0.36, 0.24)),
    ("液冷板",       "电池液冷板",   (-0.60, -0.55, 0.20)),
    ("乘员舱",       "座椅·仪表台",   (0.20, -0.30, 0.92)),
    ("后驱动电机",   "永磁同步电机", (-1.40, 0.23, 0.52)),
    ("后电机控制器", "MCU 电控",     (-1.43, -0.06, 0.68)),
    ("后悬弹簧",     "螺旋弹簧减震", (-1.42, -0.49, 0.72)),
]
out_parts = [[n, s, p(c)] for n, s, c in parts]

ref = {
    "tail":   p((-2.13, 0, 0.35)),
    "nose":   p((2.13, 0, 0.35)),
    "wheel_r":p((-1.3825, 0, 0.34)),
    "wheel_f":p((1.3825, 0, 0.34)),
    "roof":   p((0, 0, 1.45)),
    "tire_top":p((-1.3825, 0, 0.68)),
    "ground_r":p((-1.3825, -0.6, 0.0)),
    "ground_f":p((1.3825, -0.6, 0.0)),
}
print("PROJJSON", json.dumps({"parts": out_parts, "ref": ref}, ensure_ascii=False))
