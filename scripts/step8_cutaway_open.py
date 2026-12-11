import bpy

# 1) 影棚灯具面片不参与渲染（保留独立面光对象照明）
for n in ["Studio_Softbox_顶部柔光箱", "Studio_SoftboxFrame_柔光箱边框", "Studio_StripL_左侧灯带"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = True

# 2) 近侧（右侧 -Y）车身半壳 / 车门 / 玻璃 / 拉手 / 后视镜 隐藏，露出座舱
near = ["BodyShell_R_白车身右半", "Door_FR_右前车门", "Door_RR_右后车门",
        "Glass_FR_右前车窗", "Glass_RR_右后车窗",
        "DoorHandle_RF_右前门把手", "DoorHandle_RR_右后门把手", "Mirror_R_右后视镜"]
for n in near:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

# 3) 近侧车门内板把手也一并隐藏
for n in ["DoorHandle_R", "DoorPanel_R"]:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

print("near-side cutaway opened, fixture planes hidden")
