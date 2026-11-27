# -*- coding: utf-8 -*-
"""把项目内容填入《WEB开发与设计》报告模板，保持原有段落格式"""
import copy
import os
import sys

from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_content import CONTENT

SRC = r"C:\Users\章恒彬\Desktop\《WEB开发与设计》报告模板.docx"
DST = r"C:\Users\章恒彬\Desktop\《WEB开发与设计》课程实践报告（校园二手物品交易平台）.docx"

# 提示段落 → 内容键（按正文中出现顺序）
PAIRS = [
    ("（说明选题要解决的模拟场景问题", "1.1.1"),
    ("（给出系统总体技术方案", "1.1.2"),
    ("（说明开发实现过程与简单测试方案", "1.1.3"),
    ("（列出核心业务功能及完整功能清单", "1.2"),
    ("（组长是谁，组员有谁", "1.3"),
    ("（系统有哪些角色", "2.1"),
    ("（按模块说明系统功能及操作流程", "2.2"),
    ("（给出主要页面的原型示意", "2.3"),
    ("（说明组件划分、组件功能与复用关系", "2.4"),
    ("（梳理业务实体、实体关系", "3.1.1"),
    ("（画出业务实体图", "3.1.2"),
    ("（区分页面组件与业务实体之间的关系", "3.1.3"),
    ("（将业务实体转化为前端数据模型", "3.2.1"),
    ("（对数据模型设计的合理性进行分析说明", "3.2.2"),
    ("（区分组件局部状态与全局状态", "3.2.3"),
    ("（说明如何合理使用", "3.2.4"),
    ("（设计不少于", "3.2.5"),
    ("（说明如何正确使用", "4.1"),
    ("（说明登录", "4.2"),
    ("（说明", "4.3"),
    ("（说明页面布局是否合理", "5.1"),
    ("（说明项目功能贴合选题主题", "5.2"),
    ("（说明 Vue 语法使用", "5.3"),
    ("总结本次课设所开发系统的优点", "__SUMMARY__"),
    ("在需求分析、组件设计等部分，如用到大模型", "__APPENDIX1__"),
    ("在编写前端页面方面，用了哪些提示词", "__APPENDIX2__"),
]


def set_text(p: Paragraph, text: str):
    """清空段落中除 pPr 外的内容，写入一个与模板同格式的 run"""
    for child in list(p._p):
        if child.tag == qn("w:pPr"):
            continue
        p._p.remove(child)
    p.add_run(text)


def fill_block(p: Paragraph, texts):
    proto = copy.deepcopy(p._p)
    set_text(p, texts[0])
    prev = p._p
    for t in texts[1:]:
        el = copy.deepcopy(proto)
        q = Paragraph(el, p._parent)
        set_text(q, t)
        prev.addnext(el)
        prev = el


def main():
    doc = Document(SRC)
    body = doc.element.body
    idx = 0
    hits = []
    for child in body.iterchildren():
        if child.tag != qn("w:p"):
            continue
        p = Paragraph(child, doc)
        if idx >= len(PAIRS):
            break
        prefix, key = PAIRS[idx]
        if p.style.name.startswith("Normal") and p.text.strip().startswith(prefix):
            texts = CONTENT[key]
            fill_block(p, texts)
            hits.append((key, len(texts)))
            idx += 1

    missing = [k for _, k in PAIRS[idx:]]
    if missing:
        raise SystemExit(f"未匹配到的条目：{missing}")

    try:
        doc.save(DST)
        out = DST
    except PermissionError:
        out = DST.replace(".docx", "（精简版）.docx")
        doc.save(out)
        print("目标文件被 Word 等程序占用，已另存为：", out)

    print(f"已保存：{out}")
    print("替换条目数：", len(hits))
    for key, n in hits:
        print(f"  {key}: {n} 段")


if __name__ == "__main__":
    main()