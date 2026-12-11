# -*- coding: utf-8 -*-
"""阶段3: 三电系统 (电机/转子/减速器/电控/高压线束/冷却管路/充电口)"""
import sys
sys.path.insert(0, r"D:\豆包输出\MEB_EV_Model\scripts")
from meb_common import *

DR = "Drive_三电"
NAMES = ["Motor_后置驱动电机", "MotorRotor_电机转子", "Reducer_减速器", "MotorController_电机控制器",
         "HV_Harness_高压线束", "Cooling_Pipe_冷却管路", "ChargePort_充电口"]
remove_objs(NAMES)
dr_sys = bpy.data.objects["DriveSystem_电驱系统"]

# ---- 电机壳体 (空心圆筒 + 散热筋 + 支架), 左端开口便于看到转子 ----
mb = MB()
mb.add(lathe_y((MOTOR_X, 0, MOTOR_Z), [(0.115, MOTOR_Y0), (0.14, MOTOR_Y0),
                                       (0.14, MOTOR_Y1), (0.115, MOTOR_Y1)], segs=40))
for k in range(6):
    y = MOTOR_Y0 + 0.03 + k * 0.05
    mb.add(lathe_y((MOTOR_X, 0, MOTOR_Z), [(0.138, y), (0.156, y), (0.156, y + 0.012), (0.138, y + 0.012)], segs=40))
mb.add(box((MOTOR_X, 0.23, MOTOR_Z + 0.155), (0.12, 0.22, 0.03)))
mb.add(box((MOTOR_X, 0.23, MOTOR_Z - 0.155), (0.12, 0.22, 0.03)))
motor = mb.build("Motor_后置驱动电机", ["Alu"], parent=dr_sys, origin=(MOTOR_X, 0.23, MOTOR_Z), coll=DR)

# ---- 电机转子 + 轴 ----
mb = MB()
mb.add(cyl((MOTOR_X, MOTOR_Y0 + 0.02, MOTOR_Z), (MOTOR_X, MOTOR_Y1 - 0.02, MOTOR_Z), 0.10, 32), 0)
mb.add(cyl((MOTOR_X, MOTOR_Y0 - 0.04, MOTOR_Z), (MOTOR_X, MOTOR_Y1 + 0.03, MOTOR_Z), 0.025, 16), 1)
rotor = mb.build("MotorRotor_电机转子", ["Copper", "Steel"], parent=motor,
                 origin=(MOTOR_X, 0.23, MOTOR_Z), coll=DR)

# ---- 减速器 (含差速器/输出法兰) ----
mb = MB()
mb.add(box(((RED_X0 + RED_X1) / 2, (RED_Y0 + RED_Y1) / 2, (RED_Z0 + RED_Z1) / 2),
           (RED_X1 - RED_X0, RED_Y1 - RED_Y0, RED_Z1 - RED_Z0)))
mb.add(cyl((XR, -0.22, Z_AXLE), (XR, 0.10, Z_AXLE), 0.11, 28))
mb.add(cyl((XR, 0.10, Z_AXLE), (XR, 0.14, Z_AXLE), 0.05, 20))
mb.add(cyl((XR, -0.26, Z_AXLE), (XR, -0.22, Z_AXLE), 0.05, 20))
red = mb.build("Reducer_减速器", ["Cast"], parent=dr_sys, origin=(-1.40, -0.06, 0.44), coll=DR)

# ---- 电机控制器 / 逆变器 ----
mb = MB()
ic, isz = INV_C, INV_S
mb.add(box(ic, isz), 0)
for k in range(7):
    mb.add(box((ic[0] - 0.12 + k * 0.04, ic[1], ic[2] + isz[2] / 2 + 0.012), (0.012, isz[1] * 0.9, 0.024)), 0)
mb.add(box((ic[0], ic[1] - isz[1] / 2 - 0.02, ic[2] - 0.02), (0.16, 0.04, 0.06)), 1)     # 高压接口
inv = mb.build("MotorController_电机控制器", ["Alu", "Battery"], parent=dr_sys, origin=ic, coll=DR)

# ---- 高压线束 (橙色) ----
hv = make_pipe("HV_Harness_高压线束", [
    [(1.00, 0.0, 0.25), (0.45, 0.0, 0.25), (-0.45, 0.0, 0.25), (-0.92, 0.0, 0.25),
     (-1.05, -0.04, 0.33), (-1.24, -0.12, 0.46), (-1.40, -0.20, 0.60), (-1.43, -0.20, 0.66)],
    [(-1.40, 0.02, 0.66), (-1.40, 0.10, 0.69), (-1.40, 0.20, 0.68), (-1.40, 0.27, 0.665)],
    [(-1.10, -0.10, 0.40), (-1.35, -0.40, 0.55), (-1.65, -0.66, 0.72), (-1.88, -0.80, 0.86)],
], 0.016, "HV", parent=dr_sys, origin=(0, 0, 0.25), coll=DR)

# ---- 冷却管路 (蓝色) ----
cool = make_pipe("Cooling_Pipe_冷却管路", [
    [(1.00, 0.72, 0.22), (1.20, 0.72, 0.24), (1.45, 0.70, 0.32), (1.72, 0.60, 0.42), (1.86, 0.45, 0.48)],
    [(-0.92, 0.72, 0.22), (-1.05, 0.72, 0.26), (-1.20, 0.60, 0.40), (-1.32, 0.45, 0.58), (-1.40, 0.30, 0.665)],
    [(-1.40, 0.20, 0.668), (-1.42, 0.05, 0.70), (-1.43, -0.06, 0.745)],
], 0.012, "Cool", parent=dr_sys, origin=(0, 0.70, 0.22), coll=DR)

# ---- 充电口 ----
mb = MB()
mb.add(cyl((-1.90, -0.78, 0.86), (-1.90, -0.88, 0.86), 0.05, 24), 0)
mb.add(cyl((-1.90, -0.88, 0.86), (-1.90, -0.895, 0.86), 0.035, 24), 1)
mb.add(box((-1.90, -0.885, 0.93), (0.11, 0.012, 0.11)), 0)
cp = mb.build("ChargePort_充电口", ["Steel", "Battery"], parent=dr_sys, origin=(-1.90, -0.84, 0.86), coll=DR)

S = "DriveSystem_电驱系统"
reg("Motor_后置驱动电机", "后置驱动电机", "Motor", S, "后置永磁同步电机壳体(定子), 位于后轴上方, 左端开口可见转子", (-0.75, 0.25, 0.10), schematic=True)
reg("MotorRotor_电机转子", "电机转子", "MotorRotor", S, "电机转子与电机轴, 原点在电机轴心", (0, 0.35, 0), "rotate", "Y", "720 deg", "motor_rotate")
reg("Reducer_减速器", "减速器", "Reducer", S, "减速器(含差速器与输出法兰), 与电机同轴布置", (-0.75, -0.15, 0.10), schematic=True)
reg("MotorController_电机控制器", "电机控制器", "MotorController", S, "电机控制器/逆变器, 紧邻电机与减速器", (-0.85, -0.30, 0.35), schematic=True)
reg("HV_Harness_高压线束", "高压线束", "HV_Harness", S, "橙色高压线束: 电池包->电控->电机, 另有充电口支路", (0, 0, 0.30), schematic=True)
reg("Cooling_Pipe_冷却管路", "冷却管路", "Cooling_Pipe", S, "蓝色冷却管路: 电池包->前部/电机->电控", (0, 0, 0.22), schematic=True)
reg("ChargePort_充电口", "充电口", "ChargePort", S, "充电口(位置为示意, 放在右后翼子板)", (-0.30, -0.35, 0.25), schematic=True)

dump_registry()
save_blend("stage3_drive")
print("stage3 ok")
