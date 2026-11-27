# -*- coding: utf-8 -*-
"""把 docs/figures 下的页面运行截图插入课程实践报告 2.3 节，附图注，可重复运行（幂等）"""
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

REPORT = r"C:\Users\章恒彬\Desktop\《WEB开发与设计》课程实践报告（校园二手物品交易平台）.docx"
FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")

# 说明段（替换 2.3 首段，与 report_content.py 的 CONTENT["2.3"][0] 保持一致）
INTRO = (
    "设计阶段用线框图确定了主要页面结构，实现后的布局与原型一致。以下按「浏览—交易—管理」"
    "顺序给出主要页面的运行截图，均取自本地 Mock 演示环境（npm run preview，视口 1241×808），"
    "未做合成或裁剪；每张图配图注说明布局与交互要点。"
)

# 图 A：插在第一描述段之后；图 B：插在第二描述段之后（2.4 标题之前）
FIGS_A = [
    ("fig-2-1-login.png", "图 2-1　登录页：登录 / 注册双模式、表单校验与错误提示"),
    ("fig-2-2-home-nav.png", "图 2-2　首页（上）：顶部搜索框与 8 宫格分类导航"),
    ("fig-2-3-home-feed.png", "图 2-3　首页（下）：商品瀑布流多列错落与「加载更多」"),
    ("fig-2-4-shop.png", "图 2-4　商品市场：分类筛选、价格与时间排序、分页"),
    ("fig-2-5-detail.png", "图 2-5　商品详情：图集、商品信息、卖家卡片与买家评价"),
]
FIGS_B = [
    ("fig-2-6-publish.png", "图 2-6　发布页：三步进度条、商品信息与定价表单"),
    ("fig-2-7-profile.png", "图 2-7　个人中心：统计概览、我的交易与常用入口"),
    ("fig-2-8-mygoods.png", "图 2-8　我发布的：编辑、下架与重新上架"),
    ("fig-2-9-messages.png", "图 2-9　消息留言：我收到的与我发出的两个页签"),
    ("fig-2-10-admin.png", "图 2-10　管理后台：分类占比、审核列表与通过 / 驳回 / 下架"),
]


def set_text(para, text):
    if not para.runs:
        para.add_run(text)
        return
    para.runs[0].text = text
    for r in para.runs[1:]:
        r._element.getparent().remove(r._element)


def add_figure(anchor, img_path, caption_text):
    """在 anchor 段落之前依次插入「图片段 + 图注段」"""
    pic_para = anchor.insert_paragraph_before()
    pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_para.paragraph_format.space_before = Pt(6)
    pic_para.paragraph_format.space_after = Pt(2)
    pic_para.add_run().add_picture(img_path, width=Cm(14))

    cap_para = anchor.insert_paragraph_before()
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_para.paragraph_format.space_after = Pt(10)
    run = cap_para.add_run(caption_text)
    run.font.size = Pt(9)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def main():
    doc = Document(REPORT)
    paras = doc.paragraphs

    # 定位 2.3 与 2.4 标题
    i23 = next(i for i, p in enumerate(paras) if p.text.strip().startswith("2.3"))
    i24 = next(i for i, p in enumerate(paras) if p.text.strip().startswith("2.4"))

    body = [p.text.strip() for p in paras[i23 + 1:i24]]
    if any(t.startswith("图 2-1") for t in body):
        print("2.3 节已包含图 2-1，跳过插入（幂等）")
        return

    # 章节内应有三段文字：说明、第一描述、第二描述
    if len(body) != 3 or not body[0].startswith("设计阶段"):
        print("2.3 节段落结构异常，实际段数：", len(body))
        for t in body:
            print("  -", t[:30])
        sys.exit(1)

    set_text(paras[i23 + 1], INTRO)

    p_first = paras[i23 + 2]   # 登录 / 首页 / 市场 / 详情
    p_second = paras[i23 + 3]  # 发布 / 个人中心 / 管理端
    p_next = paras[i24]        # 2.4 标题

    for name, cap in FIGS_A:
        add_figure(p_second, os.path.join(FIG_DIR, name), cap)
    for name, cap in FIGS_B:
        add_figure(p_next, os.path.join(FIG_DIR, name), cap)

    doc.save(REPORT)
    print("已插入", len(FIGS_A) + len(FIGS_B), "张截图，报告：", REPORT)


if __name__ == "__main__":
    main()