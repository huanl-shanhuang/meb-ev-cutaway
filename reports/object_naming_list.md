# 对象命名清单 (MEB_EV_Structure)

命名规则: `编号_中文名_英文名`; 坐标系 +X=车头, +Y=车辆左侧, +Z=上, 1 单位 = 1 米.

| # | 对象名 (ID) | 中文名 | 英文名 | 所属系统 | 父级 | 面数 | 动画片段 |
|---|---|---|---|---|---|---|---|
| 1 | `BatteryPack_电池包` | 电池包 | BatteryPack | BatterySystem_电池系统 | BatterySystem_电池系统 | 38 | rest_pose, explode, assemble |
| 2 | `BatteryPlate_电池底板` | 电池底板 | BatteryPlate | BatterySystem_电池系统 | BatterySystem_电池系统 | 6 | rest_pose, explode, assemble |
| 3 | `BodyShell_L_白车身左半` | 白车身左半 | BodyShell_L | Body_车身系统 | Body_车身系统 | 5989 | rest_pose, explode, assemble |
| 4 | `BodyShell_R_白车身右半` | 白车身右半 | BodyShell_R | Body_车身系统 | Body_车身系统 | 5995 | rest_pose, explode, assemble |
| 5 | `BrakeCaliper_FL_左前制动卡钳` | 左前制动卡钳 | BrakeCaliper_FL | FrontAxle_前轴系统 | Knuckle_FL_左前转向节 | 6 | rest_pose, explode, assemble |
| 6 | `BrakeCaliper_FR_右前制动卡钳` | 右前制动卡钳 | BrakeCaliper_FR | FrontAxle_前轴系统 | Knuckle_FR_右前转向节 | 6 | rest_pose, explode, assemble |
| 7 | `BrakeCaliper_RL_左后制动卡钳` | 左后制动卡钳 | BrakeCaliper_RL | RearAxle_后轴系统 | RearKnuckle_L_左后转向节 | 6 | rest_pose, explode, assemble |
| 8 | `BrakeCaliper_RR_右后制动卡钳` | 右后制动卡钳 | BrakeCaliper_RR | RearAxle_后轴系统 | RearKnuckle_R_右后转向节 | 6 | rest_pose, explode, assemble |
| 9 | `BrakeDisc_FL_左前制动盘` | 左前制动盘 | BrakeDisc_FL | FrontAxle_前轴系统 | Knuckle_FL_左前转向节 | 60 | rest_pose, explode, assemble, wheel_rotate |
| 10 | `BrakeDisc_FR_右前制动盘` | 右前制动盘 | BrakeDisc_FR | FrontAxle_前轴系统 | Knuckle_FR_右前转向节 | 60 | rest_pose, explode, assemble, wheel_rotate |
| 11 | `BrakeDisc_RL_左后制动盘` | 左后制动盘 | BrakeDisc_RL | RearAxle_后轴系统 | RearKnuckle_L_左后转向节 | 60 | rest_pose, explode, assemble, wheel_rotate |
| 12 | `BrakeDisc_RR_右后制动盘` | 右后制动盘 | BrakeDisc_RR | RearAxle_后轴系统 | RearKnuckle_R_右后转向节 | 60 | rest_pose, explode, assemble, wheel_rotate |
| 13 | `Bumper_Front_前保险杠` | 前保险杠 | Bumper_Front | Body_车身系统 | Body_车身系统 | 2317 | rest_pose, explode, assemble |
| 14 | `Bumper_Rear_后保险杠` | 后保险杠 | Bumper_Rear | Body_车身系统 | Body_车身系统 | 2253 | rest_pose, explode, assemble |
| 15 | `CenterConsole_中控` | 中控 | CenterConsole | Interior_内饰系统 | Interior_内饰系统 | 12 | rest_pose, explode, assemble |
| 16 | `ChargePort_充电口` | 充电口 | ChargePort | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 58 | rest_pose, explode, assemble |
| 17 | `Cooling_Pipe_冷却管路` | 冷却管路 | Cooling_Pipe | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 848 | rest_pose, explode, assemble |
| 18 | `Dashboard_仪表台` | 仪表台 | Dashboard | Interior_内饰系统 | Interior_内饰系统 | 18 | rest_pose, explode, assemble |
| 19 | `Door_FL_左前车门` | 左前车门 | Door_FL | Body_车身系统 | Body_车身系统 | 2052 | rest_pose, explode, assemble, door_open |
| 20 | `Door_FR_右前车门` | 右前车门 | Door_FR | Body_车身系统 | Body_车身系统 | 2052 | rest_pose, explode, assemble, door_open |
| 21 | `Door_RL_左后车门` | 左后车门 | Door_RL | Body_车身系统 | Body_车身系统 | 1868 | rest_pose, explode, assemble, door_open |
| 22 | `Door_RR_右后车门` | 右后车门 | Door_RR | Body_车身系统 | Body_车身系统 | 1868 | rest_pose, explode, assemble, door_open |
| 23 | `Fender_FL_左前翼子板` | 左前翼子板 | Fender_FL | Body_车身系统 | Body_车身系统 | 2713 | rest_pose, explode, assemble |
| 24 | `Fender_FR_右前翼子板` | 右前翼子板 | Fender_FR | Body_车身系统 | Body_车身系统 | 2721 | rest_pose, explode, assemble |
| 25 | `Fender_RL_左后翼子板` | 左后翼子板 | Fender_RL | Body_车身系统 | Body_车身系统 | 2137 | rest_pose, explode, assemble |
| 26 | `Fender_RR_右后翼子板` | 右后翼子板 | Fender_RR | Body_车身系统 | Body_车身系统 | 2137 | rest_pose, explode, assemble |
| 27 | `Floor_地板` | 地板 | Floor | Chassis_底盘系统 | Chassis_底盘系统 | 18 | rest_pose, explode, assemble |
| 28 | `Glass_FL_左前车窗` | 左前车窗 | Glass_FL | Body_车身系统 | Door_FL_左前车门 | 1104 | rest_pose, explode, assemble |
| 29 | `Glass_FR_右前车窗` | 右前车窗 | Glass_FR | Body_车身系统 | Door_FR_右前车门 | 1104 | rest_pose, explode, assemble |
| 30 | `Glass_RL_左后车窗` | 左后车窗 | Glass_RL | Body_车身系统 | Door_RL_左后车门 | 984 | rest_pose, explode, assemble |
| 31 | `Glass_RR_右后车窗` | 右后车窗 | Glass_RR | Body_车身系统 | Door_RR_右后车门 | 984 | rest_pose, explode, assemble |
| 32 | `HV_Harness_高压线束` | 高压线束 | HV_Harness | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 1088 | rest_pose, explode, assemble |
| 33 | `HalfShaft_L_左半轴` | 左半轴 | HalfShaft_L | RearAxle_后轴系统 | RearKnuckle_L_左后转向节 | 16 | rest_pose, explode, assemble, motor_rotate, steer, suspension_compress |
| 34 | `HalfShaft_R_右半轴` | 右半轴 | HalfShaft_R | RearAxle_后轴系统 | RearKnuckle_R_右后转向节 | 16 | rest_pose, explode, assemble, motor_rotate, steer, suspension_compress |
| 35 | `Hood_引擎盖` | 引擎盖 | Hood | Body_车身系统 | Body_车身系统 | 2664 | rest_pose, explode, assemble, hood_open |
| 36 | `Knuckle_FL_左前转向节` | 左前转向节 | Knuckle_FL | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 70 | rest_pose, explode, assemble, steer, suspension_compress |
| 37 | `Knuckle_FR_右前转向节` | 右前转向节 | Knuckle_FR | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 70 | rest_pose, explode, assemble, steer, suspension_compress |
| 38 | `LowerArm_FL_左前下摆臂` | 左前下摆臂 | LowerArm_FL | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 82 | rest_pose, explode, assemble, suspension_compress |
| 39 | `LowerArm_FR_右前下摆臂` | 右前下摆臂 | LowerArm_FR | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 82 | rest_pose, explode, assemble, suspension_compress |
| 40 | `Mirror_L_左后视镜` | 左后视镜 | Mirror_L | Body_车身系统 | Door_FL_左前车门 | 12 | rest_pose, explode, assemble |
| 41 | `Mirror_R_右后视镜` | 右后视镜 | Mirror_R | Body_车身系统 | Door_FR_右前车门 | 12 | rest_pose, explode, assemble |
| 42 | `Module_01_电池模组01` | 电池模组01 | Module_01 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 43 | `Module_02_电池模组02` | 电池模组02 | Module_02 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 44 | `Module_03_电池模组03` | 电池模组03 | Module_03 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 45 | `Module_04_电池模组04` | 电池模组04 | Module_04 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 46 | `Module_05_电池模组05` | 电池模组05 | Module_05 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 47 | `Module_06_电池模组06` | 电池模组06 | Module_06 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 48 | `Module_07_电池模组07` | 电池模组07 | Module_07 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 49 | `Module_08_电池模组08` | 电池模组08 | Module_08 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 50 | `Module_09_电池模组09` | 电池模组09 | Module_09 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 51 | `Module_10_电池模组10` | 电池模组10 | Module_10 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 52 | `Module_11_电池模组11` | 电池模组11 | Module_11 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 53 | `Module_12_电池模组12` | 电池模组12 | Module_12 | BatterySystem_电池系统 | BatterySystem_电池系统 | 12 | rest_pose, explode, assemble |
| 54 | `MotorController_电机控制器` | 电机控制器 | MotorController | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 54 | rest_pose, explode, assemble |
| 55 | `MotorRotor_电机转子` | 电机转子 | MotorRotor | DriveSystem_电驱系统 | Motor_后置驱动电机 | 52 | rest_pose, explode, assemble, motor_rotate |
| 56 | `Motor_后置驱动电机` | 后置驱动电机 | Motor | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 1132 | rest_pose, explode, assemble |
| 57 | `QuarterGlass_L_左后侧窗` | 左后侧窗 | QuarterGlass_L | Body_车身系统 | Fender_RL_左后翼子板 | 504 | rest_pose, explode, assemble |
| 58 | `QuarterGlass_R_右后侧窗` | 右后侧窗 | QuarterGlass_R | Body_车身系统 | Fender_RR_右后翼子板 | 504 | rest_pose, explode, assemble |
| 59 | `RearDamperBody_L_左后减震器` | 左后减震器 | RearDamperBody_L | RearAxle_后轴系统 | RearKnuckle_L_左后转向节 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 60 | `RearDamperBody_R_右后减震器` | 右后减震器 | RearDamperBody_R | RearAxle_后轴系统 | RearKnuckle_R_右后转向节 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 61 | `RearDamperRod_L_左后减震杆` | 左后减震杆 | RearDamperRod_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 62 | `RearDamperRod_R_右后减震杆` | 右后减震杆 | RearDamperRod_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 63 | `RearGlass_后挡风玻璃` | 后挡风玻璃 | RearGlass | Body_车身系统 | Tailgate_尾门 | 1112 | rest_pose, explode, assemble |
| 64 | `RearKnuckle_L_左后转向节` | 左后转向节 | RearKnuckle_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 58 | rest_pose, explode, assemble, suspension_compress |
| 65 | `RearKnuckle_R_右后转向节` | 右后转向节 | RearKnuckle_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 58 | rest_pose, explode, assemble, suspension_compress |
| 66 | `RearLowerLink_L_左后下连杆` | 左后下连杆 | RearLowerLink_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 67 | `RearLowerLink_R_右后下连杆` | 右后下连杆 | RearLowerLink_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 68 | `RearSpring_L_左后弹簧` | 左后弹簧 | RearSpring_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 560 | rest_pose, explode, assemble, steer, suspension_compress |
| 69 | `RearSpring_R_右后弹簧` | 右后弹簧 | RearSpring_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 560 | rest_pose, explode, assemble, steer, suspension_compress |
| 70 | `RearToeLink_L_左后束角连杆` | 左后束角连杆 | RearToeLink_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 71 | `RearToeLink_R_右后束角连杆` | 右后束角连杆 | RearToeLink_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 72 | `RearTrailingArm_L_左后纵臂` | 左后纵臂 | RearTrailingArm_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 73 | `RearTrailingArm_R_右后纵臂` | 右后纵臂 | RearTrailingArm_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 74 | `RearUpperLink_L_左后上连杆` | 左后上连杆 | RearUpperLink_L | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 75 | `RearUpperLink_R_右后上连杆` | 右后上连杆 | RearUpperLink_R | RearAxle_后轴系统 | RearSuspension_后多连杆悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 76 | `Reducer_减速器` | 减速器 | Reducer | DriveSystem_电驱系统 | DriveSystem_电驱系统 | 80 | rest_pose, explode, assemble |
| 77 | `Roof_车顶` | 车顶 | Roof | Body_车身系统 | Body_车身系统 | 3840 | rest_pose, explode, assemble |
| 78 | `Seat_FL_左前座椅` | 左前座椅 | Seat_FL | Interior_内饰系统 | Interior_内饰系统 | 24 | rest_pose, explode, assemble |
| 79 | `Seat_FR_右前座椅` | 右前座椅 | Seat_FR | Interior_内饰系统 | Interior_内饰系统 | 24 | rest_pose, explode, assemble |
| 80 | `Seat_Rear_后排座椅` | 后排座椅 | Seat_Rear | Interior_内饰系统 | Interior_内饰系统 | 24 | rest_pose, explode, assemble |
| 81 | `Spring_FL_左前弹簧` | 左前弹簧 | Spring_FL | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 616 | rest_pose, explode, assemble, steer, suspension_compress |
| 82 | `Spring_FR_右前弹簧` | 右前弹簧 | Spring_FR | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 616 | rest_pose, explode, assemble, steer, suspension_compress |
| 83 | `SteeringColumn_转向柱` | 转向柱 | SteeringColumn | Interior_内饰系统 | Interior_内饰系统 | 40 | rest_pose, explode, assemble |
| 84 | `SteeringRack_转向机` | 转向机 | SteeringRack | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 46 | rest_pose, explode, assemble |
| 85 | `SteeringWheel_方向盘` | 方向盘 | SteeringWheel | Interior_内饰系统 | SteeringColumn_转向柱 | 418 | rest_pose, explode, assemble, steer |
| 86 | `StrutBody_FL_左前减震器` | 左前减震器 | StrutBody_FL | FrontAxle_前轴系统 | Knuckle_FL_左前转向节 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 87 | `StrutBody_FR_右前减震器` | 右前减震器 | StrutBody_FR | FrontAxle_前轴系统 | Knuckle_FR_右前转向节 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 88 | `StrutRod_FL_左前减震杆` | 左前减震杆 | StrutRod_FL | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 89 | `StrutRod_FR_右前减震杆` | 右前减震杆 | StrutRod_FR | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 90 | `Subframe_Front_前副车架` | 前副车架 | Subframe_Front | Chassis_底盘系统 | Chassis_底盘系统 | 102 | rest_pose, explode, assemble |
| 91 | `Subframe_Rear_后副车架` | 后副车架 | Subframe_Rear | Chassis_底盘系统 | Chassis_底盘系统 | 102 | rest_pose, explode, assemble |
| 92 | `Tailgate_尾门` | 尾门 | Tailgate | Body_车身系统 | Body_车身系统 | 1448 | rest_pose, explode, assemble, tailgate_open |
| 93 | `TieRod_FL_左前转向拉杆` | 左前转向拉杆 | TieRod_FL | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 94 | `TieRod_FR_右前转向拉杆` | 右前转向拉杆 | TieRod_FR | FrontAxle_前轴系统 | FrontSuspension_前悬架 | 16 | rest_pose, explode, assemble, steer, suspension_compress |
| 95 | `Wheel_FL_左前车轮` | 左前车轮 | Wheel_FL | FrontAxle_前轴系统 | Knuckle_FL_左前转向节 | 656 | rest_pose, explode, assemble, wheel_rotate |
| 96 | `Wheel_FR_右前车轮` | 右前车轮 | Wheel_FR | FrontAxle_前轴系统 | Knuckle_FR_右前转向节 | 656 | rest_pose, explode, assemble, wheel_rotate |
| 97 | `Wheel_RL_左后车轮` | 左后车轮 | Wheel_RL | RearAxle_后轴系统 | RearKnuckle_L_左后转向节 | 656 | rest_pose, explode, assemble, wheel_rotate |
| 98 | `Wheel_RR_右后车轮` | 右后车轮 | Wheel_RR | RearAxle_后轴系统 | RearKnuckle_R_右后转向节 | 656 | rest_pose, explode, assemble, wheel_rotate |
| 99 | `Windshield_前挡风玻璃` | 前挡风玻璃 | Windshield | Body_车身系统 | Body_车身系统 | 2352 | rest_pose, explode, assemble |

## 其它对象

- 系统空物体 (层级根): `Vehicle_整车`, `Body_车身系统`, `Chassis_底盘系统`, `BatterySystem_电池系统`, `DriveSystem_电驱系统`, `FrontAxle_前轴系统`, `RearAxle_后轴系统`, `FrontSuspension_前悬架`, `RearSuspension_后多连杆悬架`, `Interior_内饰系统`
- 约束目标空物体: 24 个 (`TGT_*`, 挂在转向节上, 仅用于 Damped Track / Stretch To)
- 标签: 87 个 (`LBL_*`, 父级 = 对应零件, 爆炸时跟随)
- 相机: `Cam_Front_正立面`, `Cam_Side_侧视`, `Cam_Top_俯视`, `Cam_Cutaway45_前45度半剖透视`, `Cam_Explode_爆炸视图`
- 场景: `Ground_地面`, `Sun_主光`, `Area_补光` 等