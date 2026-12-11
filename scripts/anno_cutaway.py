# -*- coding: utf-8 -*-
"""3/4 工程解构图标注层：编号徽标+引线+尺寸+坐标轴+图例。"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else r"D:\豆包输出\MEB_EV_Model\_cutaway_base.png"
DST = sys.argv[2] if len(sys.argv) > 2 else r"D:\豆包输出\MEB_EV_Model\MEB_EV_结构剖切海报.png"
PROJ = sys.argv[3] if len(sys.argv) > 3 else r"D:\豆包输出\MEB_EV_Model\_proj.json"

C_ACC = (255, 138, 30)
C_CYAN = (120, 215, 248)
C_TXT = (240, 247, 252)
C_DIM = (166, 214, 238)
C_PANEL = (6, 12, 18)
C_R = (230, 80, 70)
C_G = (90, 210, 110)
C_B = (90, 150, 240)

FONT_CN = r"C:\Windows\Fonts\msyh.ttc"
FONT_CNB = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

img = Image.open(SRC).convert("RGB")
W, H = img.size
data = json.load(open(PROJ, encoding="utf-8"))
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)

def f(path, size):
    try: return ImageFont.truetype(path, size)
    except Exception: return ImageFont.truetype(FONT_CN, size)

F_TAG  = f(FONT_MONO, int(H*0.0165))
F_TITLE= f(FONT_CNB,  int(H*0.0405))
F_SUB  = f(FONT_MONO, int(H*0.0128))
F_RIGHT= f(FONT_MONO, int(H*0.0142))
F_LEG  = f(FONT_CN,   int(H*0.0178))
F_LEGN = f(FONT_MONO,  int(H*0.0168))
F_NUM  = f(FONT_MONO,  int(H*0.0160))
F_DIMC = f(FONT_CN,    int(H*0.0150))

def P(x, y): return (x*W, (1.0-y)*H)
def tw(t, font):
    bb = d.textbbox((0,0), t, font=font); return bb[2]-bb[0], bb[3]-bb[1]

def dashed(p1, p2, color, width=1, dash=10, gap=8):
    x1,y1=p1; x2,y2=p2; dx,dy=x2-x1,y2-y1
    dist=(dx*dx+dy*dy)**0.5
    if dist<1: return
    ux,uy=dx/dist,dy/dist; t=0.0
    while t<dist:
        e=min(t+dash,dist)
        d.line([(x1+ux*t,y1+uy*t),(x1+ux*e,y1+uy*e)], fill=color, width=width)
        t+=dash+gap

# 徽标落点（屏幕归一化 y 向下），对应 parts 顺序
TARGET = [
    (0.88, 0.46), (0.72, 0.63), (0.50, 0.34), (0.62, 0.66),
    (0.90, 0.58), (0.55, 0.62), (0.82, 0.68), (0.28, 0.64),
    (0.45, 0.66), (0.17, 0.56), (0.46, 0.20), (0.21, 0.44),
    (0.15, 0.36), (0.12, 0.30),
]

# ---------- 顶部信息带 ----------
hy = int(H*0.115)
d.rectangle([0,0,W,hy], fill=C_PANEL+(240,))
d.line([(0,hy),(W,hy)], fill=C_CYAN+(255,), width=2)
d.rectangle([0,0,W,max(3,int(H*0.0042))], fill=C_ACC+(255,))
d.text((int(W*0.021),int(H*0.020)), "FIG.01   STRUCTURE SECTION", font=F_TAG, fill=C_ACC)
d.text((int(W*0.021),int(H*0.044)), "MEB 纯电平台 · 整车结构剖切图", font=F_TITLE, fill=C_TXT)
d.text((int(W*0.021),int(H*0.0955)), "14 SUBSYSTEMS  ·  43 MATERIALS  ·  SCALE 1:1  ·  2026-12-10", font=F_SUB, fill=C_DIM)
for i,(t,dy) in enumerate((("SHEET 01 / 01",0.026),("FRONT 3/4 CUTAWAY",0.052),("REV A  ·  BLENDER 5.3  ·  CUDA",0.078))):
    w0,_=tw(t,F_RIGHT)
    d.text((int(W*0.978)-w0,int(H*dy)), t, font=F_RIGHT, fill=C_DIM if i else C_TXT)

# ---------- 底部图例带 ----------
fy = int(H*0.78)
d.rectangle([0,fy,W,H], fill=C_PANEL+(240,))
legend_x=(0.021,0.512); row0=0.782; rowstep=0.0295
for i,(name,spec,xy) in enumerate(data["parts"]):
    col=i//7; row=i%7
    x=int(W*legend_x[col]); y=int(H*(row0+row*rowstep))
    d.text((x,y), "%02d"%(i+1), font=F_LEGN, fill=C_ACC)
    d.text((x+int(W*0.024),y-int(H*0.0012)), name, font=F_LEG, fill=C_TXT)
    w0,_=tw(name,F_LEG)
    d.text((x+int(W*0.024)+w0+int(W*0.008),y), spec, font=F_LEG, fill=C_DIM)
d.line([(int(W*0.021),int(H*0.972)),(int(W*0.979),int(H*0.972))], fill=C_CYAN+(80,), width=1)
d.text((int(W*0.021),int(H*0.978)), "MEB EV PLATFORM  ·  STRUCTURE CUTAWAY", font=F_SUB, fill=C_DIM)
t="ORTHOGRAPHIC PROJECTION  ·  1 : 1"; w0,_=tw(t,F_SUB)
d.text((int(W*0.979)-w0,int(H*0.978)), t, font=F_SUB, fill=C_DIM)

# ---------- 尺寸标定 ----------
ref=data["ref"]
g_r=P(*ref["ground_r"][:2]); g_f=P(*ref["ground_f"][:2])
roof=P(*ref["roof"][:2]); w_r=P(*ref["wheel_r"][:2]); w_f=P(*ref["wheel_f"][:2])
tail=P(*ref["tail"][:2]); nose=P(*ref["nose"][:2]); tire_top=P(*ref["tire_top"][:2])
LINE=C_DIM+(255,); LW=max(2,int(H*0.0022))

# 车长（车顶上方沿投影）
ly=roof[1]-H*0.045
d.line([(tail[0],ly),(nose[0],ly)], fill=LINE, width=LW)
for x in (tail[0],nose[0]):
    d.line([(x,ly-H*0.011),(x,ly+H*0.011)], fill=LINE, width=LW)
t="车长 4 260 mm"; w0,h0=tw(t,F_DIMC)
d.text(((tail[0]+nose[0])/2-w0/2, ly-H*0.034), t, font=F_DIMC, fill=LINE)

# 轴距（沿两车轮中心连线）
wb_mx=(w_r[0]+w_f[0])/2; wb_my=(w_r[1]+w_f[1])/2
d.line([(w_r[0],w_r[1]),(w_f[0],w_f[1])], fill=LINE, width=LW)
for w in (w_r,w_f):
    d.line([(w[0],w[1]-H*0.011),(w[0],w[1]+H*0.011)], fill=LINE, width=LW)
t="轴距 2 765 mm"; w0,h0=tw(t,F_DIMC)
d.text((wb_mx-w0/2, wb_my-H*0.034), t, font=F_DIMC, fill=LINE)

# 车高（左侧）
hx=W*0.075
d.line([(hx,roof[1]),(hx,g_r[1])], fill=LINE, width=LW)
for y in (roof[1],g_r[1]):
    d.line([(hx-W*0.007,y),(hx+W*0.007,y)], fill=LINE, width=LW)
t="1 450 mm"; w0,h0=tw(t,F_DIMC)
d.text((hx-w0-W*0.011, roof[1]+(g_r[1]-roof[1])/2-h0/2), t, font=F_DIMC, fill=LINE)

# 轮胎直径
tx=w_r[0]-W*0.024
d.line([(tx,g_r[1]),(tx,tire_top[1])], fill=LINE, width=LW)
for y in (g_r[1],tire_top[1]):
    d.line([(tx-W*0.005,y),(tx+W*0.005,y)], fill=LINE, width=LW)
t="Ø 680"; w0,h0=tw(t,F_DIMC)
d.text((tx-w0-W*0.010, tire_top[1]-h0-H*0.016), t, font=F_DIMC, fill=LINE)

# 投影辅助虚线
for w in (w_r,w_f):
    dashed((w[0],roof[1]-H*0.008),(w[0],w[1]), C_CYAN+(95,), 1, 9, 8)
for tp in (tail,nose):
    dashed((tp[0],roof[1]-H*0.008),(tp[0],g_r[1]), C_CYAN+(60,), 1, 6, 9)

# ---------- 零件编号徽标 ----------
r_badge=H*0.0138
for i,(name,spec,xy) in enumerate(data["parts"]):
    ax,ay=P(*xy[:2])
    tx,ty=TARGET[i]
    bx,by=tx*W, ty*H
    d.line([(ax,ay),(bx,by)], fill=C_CYAN+(150,), width=1)
    d.ellipse([ax-H*0.0035,ay-H*0.0035,ax+H*0.0035,ay+H*0.0035], fill=C_ACC+(255,))
    d.ellipse([bx-r_badge,by-r_badge,bx+r_badge,by+r_badge], fill=(7,15,22,235),
              outline=C_ACC+(255,), width=max(2,int(H*0.0018)))
    txt=str(i+1); w0,h0=tw(txt,F_NUM)
    bb=d.textbbox((0,0),txt,font=F_NUM)
    d.text((bx-w0/2-bb[0], by-h0/2-bb[1]), txt, font=F_NUM, fill=C_ACC)

# ---------- 坐标轴三视图标（左下） ----------
ox,oy=int(W*0.055),int(H*0.66)
d.line([(ox,oy),(ox+W*0.045,oy)], fill=C_R+(255,), width=3)
d.line([(ox,oy),(ox,oy-H*0.045)], fill=C_G+(255,), width=3)
d.line([(ox,oy),(ox-W*0.020,oy+H*0.018)], fill=C_B+(255,), width=3)
d.text((ox+W*0.050,oy-H*0.010), "X", font=F_NUM, fill=C_R)
d.text((ox+W*0.006,oy-H*0.052), "Y", font=F_NUM, fill=C_G)
d.text((ox-W*0.034,oy+H*0.014), "Z", font=F_NUM, fill=C_B)

# ---------- 边角标尺 ----------
for i in range(9):
    y=hy+(fy-hy)*(i/8.0)
    w=W*0.007 if i%2==0 else W*0.004
    d.line([(0,y),(w,y)], fill=C_CYAN+(60,), width=1)
    d.line([(W-w,y),(W,y)], fill=C_CYAN+(60,), width=1)

out=Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
out.save(DST, quality=96)
print("saved", DST, out.size)
