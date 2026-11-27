# -*- coding: utf-8 -*-
"""绘制「闲猫二手」业务实体关系图（E-R 风格），输出 docs/figures/fig-3-1-er.png

口径与报告 3.1.1、3.1.2 一致：
  用户 1:N 商品（发布）、分类 1:N 商品（归属）、商品 1:N 订单（产生）、
  用户 1:N 订单（下单）、商品 1:N 留言（收到）、订单 1:0..1 评价（产生）、
  用户 M:N 商品（收藏，经关联实体）、用户 1:N 求购、用户 1:N 校园圈动态
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CW, CH = 1960, 1250
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"

BG = "#FFFFFF"
FILL = "#F4F9F7"
FILL_REL = "#FFFDF6"
LINE = "#A6C4B8"
EDGE = "#7E9C90"
TITLE = "#0E3B2E"
FIELD = "#63756E"
TEXT = "#20493B"
GOLD = "#DCC58C"
GOLD_INK = "#8E7838"

T_TITLE, T_FIELD, T_LABEL = 40, 30, 32


def f(size, bold=False):
    return ImageFont.truetype(FONT_BD if bold else FONT, size)


img = Image.new("RGB", (CW, CH), BG)
d = ImageDraw.Draw(img)


def rounded(box, fill, outline, width=4, radius=20):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def entity(box, name, lines, rel=False):
    x0, y0, x1, y1 = box
    rounded(box, FILL_REL if rel else FILL, GOLD if rel else LINE)
    d.text((x0 + 26, y0 + 16), name, font=f(T_TITLE, True), fill=GOLD_INK if rel else TITLE)
    yy = y0 + 86
    for ln in lines:
        d.text((x0 + 26, yy), ln, font=f(T_FIELD), fill="#8B7A4E" if rel else FIELD)
        yy += 38


def arrow_head(p1, p2, size=22):
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    a1, a2 = ang + math.radians(152), ang - math.radians(152)
    d.polygon([p2,
               (p2[0] + size * math.cos(a1), p2[1] + size * math.sin(a1)),
               (p2[0] + size * math.cos(a2), p2[1] + size * math.sin(a2))], fill=EDGE)


def relation(p1, p2, label, lab_xy, size=T_LABEL):
    d.line((p1, p2), fill=EDGE, width=4)
    arrow_head(p1, p2)
    font = f(size, True)
    tw = d.textbbox((0, 0), label, font=font)
    lw, lh = tw[2] - tw[0], tw[3] - tw[1]
    cx, cy = lab_xy
    pad = 8
    d.rectangle((cx - lw / 2 - pad, cy - lh / 2 - pad, cx + lw / 2 + pad, cy + lh / 2 + pad), fill=BG)
    d.text((cx, cy), label, font=font, fill=TEXT, anchor="mm")


# ---------------- 实体 ----------------
U = (60, 470, 440, 650)
F = (600, 470, 980, 650)
P = (880, 180, 1260, 360)
C = (1520, 180, 1900, 360)
M = (1520, 430, 1900, 610)
O = (880, 720, 1260, 900)
R = (1520, 720, 1900, 900)
W = (60, 960, 440, 1140)
D = (540, 960, 920, 1140)

entity(U, "用户", ["id、账号、昵称、权限", "地址、电话（可买卖）"])
entity(F, "收藏", ["userId、commodityId", "多对多关系的实例表"], rel=True)
entity(P, "商品", ["名称、价格、分类", "状态、卖家、图片"])
entity(C, "分类", ["名称、商品数", "改名同步已有商品"])
entity(M, "留言", ["商品、作者、内容", "时间（≤200 字）"])
entity(O, "订单", ["状态、物流状态", "买卖双方、价格快照"])
entity(R, "评价", ["订单、评分 1~5", "内容、作者、时间"])
entity(W, "求购", ["标题、预算、分类", "期望交易时间"])
entity(D, "校园圈动态", ["主题、内容、点赞", "评论"])

# ---------------- 关系 ----------------
relation((440, 505), (880, 275), "发布 1:N", (600, 360))
relation((1520, 270), (1260, 270), "归属 1:N", (1390, 235))
relation((1070, 360), (1070, 720), "产生 1:N", (1152, 540))
relation((440, 610), (880, 815), "下单 1:N", (740, 760))
relation((440, 560), (600, 560), "收藏 M:N", (520, 690))
relation((900, 470), (1020, 360), "收藏 N", (960, 408))
relation((1260, 820), (1520, 810), "评价 1:0..1", (1390, 778))
relation((1260, 320), (1520, 470), "收到 1:N", (1400, 365))
relation((120, 650), (210, 960), "发布 1:N", (132, 800))
relation((300, 650), (500, 960), "发布 1:N", (366, 822))

# ---------------- 图例（单行） ----------------
ly = 1188
d.text((60, ly - 4), "图例", font=f(32, True), fill=TITLE)
rounded((240, ly - 6, 320, ly + 40), FILL, LINE, width=3, radius=10)
d.text((336, ly - 2), "业务实体", font=f(28), fill=FIELD)
rounded((510, ly - 6, 590, ly + 40), FILL_REL, GOLD, width=3, radius=10)
d.text((606, ly - 2), "多对多关联实体", font=f(28), fill=FIELD)
d.line((900, ly + 17, 954, ly + 17), fill=EDGE, width=4)
arrow_head((900, ly + 17), (958, ly + 17), 16)
d.text((976, ly - 2), "箭头指向「多」端，标注 1:N / M:N", font=f(28), fill=FIELD)

# 裁掉四周多余留白
gray = np.array(img.convert("L"))
ys, xs = np.where(gray < 250)
if xs.size:
    pad = 40
    img = img.crop((max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad),
                    min(CW, int(xs.max()) + pad), min(CH, int(ys.max()) + pad)))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures", "fig-3-1-er.png")
img.save(out, "PNG")
print("saved:", out, img.size)