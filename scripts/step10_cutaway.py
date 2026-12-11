import bpy

def hide_render(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = True

# 1) 旧的整块板件 / 旧三电盒体 / 旧座椅 / 顶棚 / 门板 隐藏出图
hide_render([
    "Floor_地板", "Subframe_Front_前副车架", "Subframe_Rear_后副车架",
    "HV_Harness_高压线束", "Cooling_Pipe_冷却管路",
    "DoorPanel_L", "DoorPanel_R", "Headliner",
    "Seat_FL_左前座椅", "Seat_FR_右前座椅", "Seat_Rear_后排座椅",
    "DoorHandle_L", "DoorHandle_R",
])

# 2) 近侧（右侧 -Y）车身半壳 / 车门 / 玻璃 / 拉手 / 后视镜 打开座舱
hide_render([
    "BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
    "Glass_FR_右前车窗", "Glass_RR_右后车窗",
    "DoorHandle_RF_右前门把手", "DoorHandle_RR_右后门把手", "Mirror_R_右后视镜",
])

# 3) 影棚灯具面片 / 背景墙 不参与渲染
hide_render([
    "Studio_Softbox_顶部柔光箱", "Studio_SoftboxFrame_柔光箱边框",
    "Studio_StripL_左侧灯带", "Studio_Wall_背景墙",
])

print("cutaway applied via hide_render")
