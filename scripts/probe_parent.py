import bpy, json
names = ["SteeringWheel_方向盘","SteeringColumn_转向柱","Seat_FL_左前座椅","Seat_FR_右前座椅","Seat_Rear_后排座椅",
         "Dashboard_仪表台","CenterConsole_中控","Motor_后置驱动电机","MotorRotor_电机转子","Reducer_减速器",
         "MotorController_电机控制器","HV_Harness_高压线束","Cooling_Pipe_冷却管路",
         "Wheel_FL_左前车轮","BrakeDisc_FL_左前制动盘","HalfShaft_L_左半轴","HalfShaft_R_右半轴"]
for n in names:
    o = bpy.data.objects.get(n)
    if not o:
        print(n, "MISSING"); continue
    par = o.parent.name if o.parent else None
    print(f"{n:28s} parent={par} loc={[round(v,3) for v in o.location]} rot={[round(v,2) for v in o.rotation_euler]} hide={o.hide_get()} anim={bool(o.animation_data and o.animation_data.action)}")
