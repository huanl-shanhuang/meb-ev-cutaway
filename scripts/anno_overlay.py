# -*- coding: utf-8 -*-
"""在已渲染的净化底图上合成工程剖切图标注层（信息带 / 编号 / 图例 / 尺寸 / 辅助线）。"""
import json
import sys
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else r"D:\豆包输出\MEB_EV_Model\_struct_clean.png"
DST = sys.argv[2] if len(sys.argv) > 2 else r"D:\豆包输出\MEB_EV_Model\structure_poster.png"
PROJ = sys.argv[3] if len(sys.argv) > 3 else r"D:\豆包输出\MEB_EV_Model\_proj.json"

C_ACC = (255, 138, 30)
C_CYAN = (120, 215, 248)
C_TXT = (240, 247, 252)
C_DIM = (166, 214, 238)
C_PANEL = (6, 12, 18)

FONT_CN = r"C:\Windows\Fonts\msyh.ttc"
FONT_CNB = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

img = Image.open(SRC).convert("RGB")
W, H = img.size
data = json.load(open(PROJ, encoding="utf-8"))

layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)


def f(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FONT_CN, size)


F_TAG = f(FONT_MONO, int(H * 0.0165))
F_TITLE = f(FONT_CNB, int(H * 0.0405))
F_SUB = f(FONT_MONO, int(H * 0.0128))
F_RIGHT = f(FONT_MONO, int(H * 0.0142))
F_LEG = f(FONT_CN, int(H * 0.0178))
F_LEG_N = f(FONT_MONO, int(H * 0.0168))
F_NUM = f(FONT_MONO, int(H * 0.0160))
F_DIMC = f(FONT_CN, int(H * 0.0150))


def P(x, y):
    return (x * W, (1.0 - y) * H)


def tw(txt, font):
    bb = d.textbbox((0, 0), txt, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def dashed(p1, p2, color, width=1, dash=10, gap=8):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 1:
        return
    ux, uy = dx / dist, dy / dist
    t = 0.0
    while t < dist:
        e = min(t + dash, dist)
        d.line([(x1 + ux * t, y1 + uy * t), (x1 + ux * e, y1 + uy * e)], fill=color, width=width)
        t += dash + gap


def band(y0, y1, top_line=True, alpha=240):
    d.rectangle([0, y0, W, y1], fill=C_PANEL + (alpha,))
    if top_line:
        d.line([(0, y0), (W, y0)], fill=C_CYAN + (255,), width=2)


def badge(xy, n, r):
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=(7, 15, 22, 235), outline=C_ACC + (255,), width=max(2, int(H * 0.0018)))
    txt = str(n)
    w0, h0 = tw(txt, F_NUM)
    bb = d.textbbox((0, 0), txt, font=F_NUM)
    d.text((x - w0 / 2 - bb[0], y - h0 / 2 - bb[1]), txt, font=F_NUM, fill=C_ACC)


# ---------------- 顶部信息带 ----------------
hy = int(H * 0.115)
band(0, hy)
d.rectangle([0, 0, W, max(3, int(H * 0.0042))], fill=C_ACC + (255,))

d.text((int(W * 0.021), int(H * 0.020)), "FIG.01   STRUCTURE SECTION", font=F_TAG, fill=C_ACC)
d.text((int(W * 0.021), int(H * 0.044)), "MEB 纯电平台 · 整车结构剖切图", font=F_TITLE, fill=C_TXT)
d.text((int(W * 0.021), int(H * 0.0955)),
       "154 PARTS  ·  43 MATERIALS  ·  SCALE 1:1  ·  2026-12-10", font=F_SUB, fill=C_DIM)

for i, (t, dy) in enumerate((("SHEET 01 / 01", 0.026), ("SIDE ELEVATION · RIGHT", 0.052),
                             ("REV A  ·  BLENDER 5.3  ·  CUDA", 0.078))):
    w0, _ = tw(t, F_RIGHT)
    d.text((int(W * 0.978) - w0, int(H * dy)), t, font=F_RIGHT,
           fill=C_DIM if i else C_TXT)

# ---------------- 底部信息带 ----------------
fy = int(H * 0.705)
band(fy, H)
legend_x = (0.021, 0.512)
row0 = 0.7245
rowstep = 0.0360
for i, entry in enumerate(data["parts"]):
    col = i // 7
    row = i % 7
    x = int(W * legend_x[col])
    y = int(H * (row0 + row * rowstep))
    d.text((x, y), "%02d" % (i + 1), font=F_LEG_N, fill=C_ACC)
    d.text((x + int(W * 0.024), y - int(H * 0.0012)), entry[0], font=F_LEG, fill=C_TXT)
    w0, _ = tw(entry[0], F_LEG)
    d.text((x + int(W * 0.024) + w0 + int(W * 0.008), y), entry[1], font=F_LEG, fill=C_DIM)

d.line([(int(W * 0.021), int(H * 0.972)), (int(W * 0.979), int(H * 0.972))],
       fill=C_CYAN + (80,), width=1)
d.text((int(W * 0.021), int(H * 0.978)), "MEB EV PLATFORM  ·  STRUCTURE CUTAWAY",
       font=F_SUB, fill=C_DIM)
t = "ORTHOGRAPHIC PROJECTION  ·  1 : 1"
w0, _ = tw(t, F_SUB)
d.text((int(W * 0.979) - w0, int(H * 0.978)), t, font=F_SUB, fill=C_DIM)

# ---------------- 尺寸标定 ----------------
ref = data["ref"]
g_r = P(*ref["ground_r"])
g_f = P(*ref["ground_f"])
roof = P(*ref["roof"])
w_r = P(*ref["wheel_r"])
w_f = P(*ref["wheel_f"])
tail = P(*ref["tail"])
nose = P(*ref["nose"])
tire_top = P(*ref["tire_top"])
LINE_C = C_DIM + (255,)
LW = max(2, int(H * 0.0022))

# 车长
len_y = roof[1] - H * 0.048
d.line([(tail[0], len_y), (nose[0], len_y)], fill=LINE_C, width=LW)
for x in (tail[0], nose[0]):
    d.line([(x, len_y - H * 0.011), (x, len_y + H * 0.011)], fill=LINE_C, width=LW)
t = "车长 4 260 mm"
w0, h0 = tw(t, F_DIMC)
d.text(((tail[0] + nose[0]) / 2 - w0 / 2, len_y - H * 0.034), t, font=F_DIMC, fill=LINE_C)

# 轴距
wb_y = max(g_r[1], g_f[1]) + H * 0.016
d.line([(w_r[0], wb_y), (w_f[0], wb_y)], fill=LINE_C, width=LW)
for x in (w_r[0], w_f[0]):
    d.line([(x, wb_y - H * 0.011), (x, wb_y + H * 0.011)], fill=LINE_C, width=LW)
t = "轴距 2 765 mm"
w0, h0 = tw(t, F_DIMC)
d.text(((w_r[0] + w_f[0]) / 2 - w0 / 2, wb_y - H * 0.036), t, font=F_DIMC, fill=LINE_C)

# 车高
hx = W * 0.098
d.line([(hx, roof[1]), (hx, g_r[1])], fill=LINE_C, width=LW)
for y in (roof[1], g_r[1]):
    d.line([(hx - W * 0.007, y), (hx + W * 0.007, y)], fill=LINE_C, width=LW)
t = "1 450 mm"
w0, h0 = tw(t, F_DIMC)
d.text((hx - w0 - W * 0.011, roof[1] + (g_r[1] - roof[1]) / 2 - h0 / 2), t, font=F_DIMC, fill=LINE_C)

# 轮胎直径
tx = w_r[0] - W * 0.024
d.line([(tx, g_r[1]), (tx, tire_top[1])], fill=LINE_C, width=LW)
for y in (g_r[1], tire_top[1]):
    d.line([(tx - W * 0.005, y), (tx + W * 0.005, y)], fill=LINE_C, width=LW)
t = "Ø 680"
w0, h0 = tw(t, F_DIMC)
d.text((tx - w0 - W * 0.010, tire_top[1] - h0 - H * 0.016), t, font=F_DIMC, fill=LINE_C)

# 辅助虚线
dashed((w_r[0], roof[1] - H * 0.008), (w_r[0], wb_y), C_CYAN + (95,), 1, 9, 8)
dashed((w_f[0], roof[1] - H * 0.008), (w_f[0], wb_y), C_CYAN + (95,), 1, 9, 8)
dashed((tail[0], roof[1] - H * 0.008), (tail[0], g_r[1]), C_CYAN + (60,), 1, 6, 9)
dashed((nose[0], roof[1] - H * 0.008), (nose[0], g_f[1]), C_CYAN + (60,), 1, 6, 9)

# ---------------- 零件编号 ----------------
OFF = [(-0.016, 0.030), (-0.010, 0.036), (-0.020, -0.006), (0.012, 0.034), (-0.048, 0.030),
       (-0.012, -0.034), (-0.004, -0.036), (0.006, -0.036), (0.000, 0.014), (0.022, 0.026),
       (0.014, 0.002), (0.026, 0.014), (0.030, 0.028), (0.040, -0.020)]
r_badge = H * 0.0138
for i, (name, spec, xy) in enumerate(data["parts"]):
    x, y = P(*xy)
    ox, oy = OFF[i % len(OFF)]
    bx, by = x + ox * W, y - oy * H
    d.line([(x, y), (bx, by)], fill=C_CYAN + (150,), width=1)
    d.ellipse([x - H * 0.0035, y - H * 0.0035, x + H * 0.0035, y + H * 0.0035],
              fill=C_ACC + (255,))
    badge((bx, by), i + 1, r_badge)

# ---------------- 边标尺 ----------------
for i in range(9):
    y = hy + (fy - hy) * (i / 8.0)
    w = W * 0.007 if i % 2 == 0 else W * 0.004
    d.line([(0, y), (w, y)], fill=C_CYAN + (60,), width=1)
    d.line([(W - w, y), (W, y)], fill=C_CYAN + (60,), width=1)

out = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
out.save(DST, quality=96)
print("saved", DST, out.size)
