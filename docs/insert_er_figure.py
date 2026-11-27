# -*- coding: utf-8 -*-
"""把业务实体关系图插入报告 3.1.2 节，附图注（幂等）"""
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

REPORT = r"C:\Users\章恒彬\Desktop\《WEB开发与设计》课程实践报告（校园二手物品交易平台）.docx"
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures", "fig-3-1-er.png")
CAPTION = "图 3-1　闲猫二手业务实体关系图"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_content import CONTENT


def set_text(para, text):
    if not para.runs:
        para.add_run(text)
        return
    para.runs[0].text = text
    for r in para.runs[1:]:
        r._element.getparent().remove(r._element)


def main():
    doc = Document(REPORT)
    paras = doc.paragraphs
    i312 = next(i for i, p in enumerate(paras) if p.text.strip().startswith("3.1.2"))
    i313 = next(i for i, p in enumerate(paras) if p.text.strip().startswith("3.1.3"))

    if any(p.text.strip().startswith("图 3-1") for p in paras[i312:i313]):
        print("3.1.2 节已含图 3-1，跳过（幂等）")
        return

    first = paras[i312 + 1]
    if not first.text.strip().startswith("业务实体关系如图 3-1 所示"):
        set_text(first, CONTENT["3.1.2"][0])

    pic = first.insert_paragraph_before()
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.space_before = Pt(6)
    pic.paragraph_format.space_after = Pt(2)
    pic.add_run().add_picture(FIG, width=Cm(15.5))

    cap = first.insert_paragraph_before()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    run = cap.add_run(CAPTION)
    run.font.size = Pt(9)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    # 调整顺序为：正文段 → 图片 → 图注（insert_paragraph_before 默认插在正文段之前）
    first._p.addnext(pic._p)
    pic._p.addnext(cap._p)

    doc.save(REPORT)
    print("已插入业务实体图，报告：", REPORT)


if __name__ == "__main__":
    main()