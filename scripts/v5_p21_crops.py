# -*- coding: utf-8 -*-
from PIL import Image
import os
D = r"D:\豆包输出\MEB_EV_Model"
src = Image.open(os.path.join(D, "_v5_phase21_preview.png"))
crops = {
    "_p21crop_C.png":    (200, 100, 420, 340),
    "_p21crop_hinge.png": (600, 370, 800, 540),
    "_p21crop_sill.png":  (300, 370, 720, 530),
    "_p21crop_roof.png":  (420, 90, 800, 240),
}
for name, box in crops.items():
    c = src.crop(box)
    w, h = c.size
    c = c.resize((w * 3, h * 3), Image.LANCZOS)
    c.save(os.path.join(D, name))
    print(name, c.size)
