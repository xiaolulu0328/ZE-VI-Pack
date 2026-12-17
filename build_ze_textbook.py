# -*- coding: utf-8 -*-
"""渲染《ZE 生化大逃杀 系统教程》docx
数据在 ze_data_part1/2/3.py 与 ze_data_appendix.py
"""
import os
import re
import importlib
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "ZE生化大逃杀系统教程.docx")

MAIN = RGBColor(0x1F, 0x3B, 0x73)
GRAY = RGBColor(0x88, 0x88, 0x88)
MIDGRAY = RGBColor(0x66, 0x66, 0x66)


def font_run(run, ea, size, bold=False, color=None, ascii_='Times New Roman'):
    run.font.name = ascii_
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    rf.set(qn('w:ascii'), ascii_)
    rf.set(qn('w:hAnsi'), ascii_)
    rf.set(qn('w:eastAsia'), ea)


def set_style_font(style, ea, ascii_, size, bold=False, color=None):
    style.font.name = ascii_
    style.font.size = Pt(size)
    style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    rf.set(qn('w:ascii'), ascii_)
    rf.set(qn('w:hAnsi'), ascii_)
    rf.set(qn('w:eastAsia'), ea)


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for el, attr in (('w:fldChar', {'w:fldCharType': 'begin'}),
                     ('w:instrText', None),
                     ('w:fldChar', {'w:fldCharType': 'end'})):
        e = OxmlElement(el)
        if attr:
            for k, v in attr.items():
                e.set(qn(k), v)
        if el == 'w:instrText':
            e.set(qn('xml:space'), 'preserve')
            e.text = ' PAGE '
        run._r.append(e)
    font_run(run, '宋体', 9, color=GRAY)


def insert_toc(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement('w:fldChar')
    fld.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = r' TOC \o "1-3" \h \z \u '
    sep = OxmlElement('w:fldChar')
    sep.set(qn('w:fldCharType'), 'separate')
    txt = OxmlElement('w:t')
    txt.text = "（在 Word 中按 F9 更新目录）"
    end = OxmlElement('w:fldChar')
    end.set(qn('w:fldCharType'), 'end')
    for e in (fld, instr, sep, txt, end):
        run._r.append(e)


def add_figure(doc, label, hint, height_cm=9.4):
    """插图占位框：一个带边框的单格表格 + 图注"""
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Cm(15.6)

    tr = t.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    cant = OxmlElement('w:cantSplit')
    trPr.append(cant)
    h = OxmlElement('w:trHeight')
    h.set(qn('w:val'), str(int(height_cm / 2.54 * 1440)))
    h.set(qn('w:hRule'), 'atLeast')
    trPr.append(h)

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    font_run(p.add_run("〔 插 图 占 位 〕"), '黑体', 11, True, GRAY)

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font_run(p2.add_run("绘图要求：" + hint), '宋体', 9.5, color=MIDGRAY)

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(10)
    font_run(cap.add_run(label), '黑体', 9, True, MIDGRAY)


def add_kv_block(doc, title, items, prefix, marker_color=MAIN):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    font_run(p.add_run(title), '黑体', 10.5, True, marker_color)
    for it in items:
        pp = doc.add_paragraph()
        pp.paragraph_format.left_indent = Cm(0.6)
        pp.paragraph_format.space_after = Pt(2)
        pp.paragraph_format.line_spacing = 1.3
        font_run(pp.add_run(prefix), '宋体', 10.5, True, marker_color)
        font_run(pp.add_run(it), '宋体', 10.5)


def add_notes_box(doc, height_cm=6.2):
    """课后笔记栏"""
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Cm(15.6)

    tr = t.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))
    h = OxmlElement('w:trHeight')
    h.set(qn('w:val'), str(int(height_cm / 2.54 * 1440)))
    h.set(qn('w:hRule'), 'atLeast')
    trPr.append(h)

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(8)
    font_run(p.add_run("笔　记"), '黑体', 9.5, True, GRAY)
    for _ in range(4):
        q = cell.add_paragraph()
        q.paragraph_format.space_after = Pt(6)
        font_run(q.add_run("　"), '宋体', 10.5)


def add_table(doc, caption, headers, rows):
    doc.add_heading(caption, level=2)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        font_run(c.paragraphs[0].add_run(h), '黑体', 10, True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            font_run(cells[i].paragraphs[0].add_run(v), '宋体', 9.5)
    doc.add_paragraph()


def build():
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.6)
    sec.right_margin = Cm(2.6)
    sec.top_margin = Cm(2.3)
    sec.bottom_margin = Cm(2.3)

    st = doc.styles
    set_style_font(st['Normal'], '宋体', 'Times New Roman', 10.5)
    st['Normal'].paragraph_format.line_spacing = 1.45
    st['Normal'].paragraph_format.space_after = Pt(6)
    st['Normal'].paragraph_format.first_line_indent = Cm(0)

    set_style_font(st['Heading 1'], '黑体', 'Arial', 20, True, MAIN)
    st['Heading 1'].paragraph_format.space_before = Pt(16)
    st['Heading 1'].paragraph_format.space_after = Pt(12)
    set_style_font(st['Heading 2'], '黑体', 'Arial', 15, True, MAIN)
    st['Heading 2'].paragraph_format.space_before = Pt(12)
    st['Heading 2'].paragraph_format.space_after = Pt(8)
    set_style_font(st['Heading 3'], '黑体', 'Arial', 13, True, RGBColor(0x22, 0x22, 0x22))
    st['Heading 3'].paragraph_format.space_before = Pt(6)
    st['Heading 3'].paragraph_format.space_after = Pt(8)

    add_page_number(sec)

    # ---------- 封面 ----------
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font_run(p.add_run("ZE 生化大逃杀"), '黑体', 40, True, MAIN)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font_run(p.add_run("系 统 教 程"), '黑体', 26, True, MAIN)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font_run(p.add_run("从基础玩法到数值机制，再到技巧与配合"), '宋体', 13, color=MIDGRAY)

    for _ in range(9):
        doc.add_paragraph()
    for line in ["三篇　十二单元　四十课时",
                 "每课独立成页 · 含插图位 · 附要点、常见误区与课后练习",
                 "附录：数值速查表 · 冷却预算表 · 术语表 · 常见问题"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font_run(p.add_run(line), '宋体', 11, color=GRAY)

    doc.add_page_break()

    # ---------- 前言 ----------
    doc.add_heading("前　言　如何使用本教程", level=1)
    pre = [
        "这是一本写给「想从会玩变成打得好」的玩家的教程。它不追求覆盖所有地图的所有细节，而是提供一套可以迁移到任何一张 ZE 地图的分析框架：先看清规则，再拆解数值，最后把技巧练成条件反射。",
        "全书分为三篇。基础篇解决「知道自己在干什么」；数值机制篇解决「知道为什么是这样」；技巧与配合篇解决「知道怎么做得更好」。三篇之间存在依赖关系：不懂数值的技巧只是运气，不懂规则的配合只是热闹。",
        "每个课时采用统一结构：学习目标 → 正文 → 插图位 → 要点提示 → 常见误区 → 课后练习。插图位标注了该图应当画什么，方便你边读边把抽象描述变成具体画面；没有配图时，那一页的空白正好用来画你自己的理解图。",
        "阅读建议：第一遍通读，不必停下来算数；第二遍带着自己的实战录像读，遇到与录像不符的地方，那正是你真正需要补的地方；第三遍只读「常见误区」和「课后练习」，把它们当检查表用。",
        "最后提醒一句：教程能给你的是「模型」，不是「手感」。模型决定你在关键时刻想到什么，手感决定你能不能做到。两者只能靠练习合到一起。",
    ]
    for para in pre:
        doc.add_paragraph(para)

    doc.add_paragraph()
    p = doc.add_paragraph()
    font_run(p.add_run("体例说明"), '黑体', 11, True, MAIN)
    for item in [
        "「本图」指你当前正在玩的这张地图；涉及具体数值时，以实战实测为准。",
        "数值表中的「刻」为游戏刻，20 刻 = 1 秒；「cd」指冷却分数。",
        "凡是标注「需实测」的条目，都意味着不同地图/版本可能有差异。",
        "插图位中的「绘图要求」是给你自己或绘图同事的提示，不是必须完成的作业。",
    ]:
        pp = doc.add_paragraph(item, style='List Bullet')
        pp.paragraph_format.line_spacing = 1.35

    doc.add_page_break()

    # ---------- 目录 ----------
    doc.add_heading("目　录", level=1)
    insert_toc(doc)
    doc.add_page_break()

    # ---------- 正文 ----------
    total_lessons = 0
    SUMMARY = importlib.import_module("ze_data_extra").SUMMARY
    for mod_name in ("ze_data_part1", "ze_data_part2", "ze_data_part3"):
        mod = importlib.import_module(mod_name)
        for part_title, units in mod.UNITS:
            doc.add_heading(part_title, level=1)
            for unit_title, lessons in units:
                doc.add_page_break()
                doc.add_heading(unit_title, level=2)
                for idx, ls in enumerate(lessons):
                    title, goal, paras, fig, points, pitfalls, practice = ls
                    if idx > 0:
                        doc.add_page_break()
                    doc.add_heading(title, level=3)

                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(4)
                    font_run(p.add_run("学习目标　"), '黑体', 10.5, True, MAIN)
                    font_run(p.add_run(goal), '宋体', 10.5)

                    for para in paras:
                        doc.add_paragraph(para)

                    add_figure(doc, fig[0], fig[1])

                    add_kv_block(doc, "要点提示", points, "・")
                    add_kv_block(doc, "常见误区", pitfalls, "×", RGBColor(0x99, 0x33, 0x33))
                    add_kv_block(doc, "课后练习", practice, "→")

                    no = int(re.search(r"第\s*(\d+)\s*课", title).group(1))
                    summary = SUMMARY.get(no)
                    if summary:
                        p = doc.add_paragraph()
                        p.paragraph_format.space_before = Pt(8)
                        font_run(p.add_run("本节小结　"), '黑体', 10.5, True, MAIN)
                        font_run(p.add_run(summary), '宋体', 10.5)

                    add_notes_box(doc)

                    total_lessons += 1

    # ---------- 附录 ----------
    doc.add_page_break()
    doc.add_heading("附　录", level=1)
    app = importlib.import_module("ze_data_appendix")
    add_table(doc, *app.TABLE_A)
    add_table(doc, *app.TABLE_B)
    add_table(doc, *app.TABLE_C)
    add_table(doc, *app.TABLE_D)

    doc.add_heading("附录 E　常见问题", level=2)
    for q, a in app.FAQ:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        font_run(p.add_run("问：" + q), '黑体', 10.5, True, MAIN)
        doc.add_paragraph("答：" + a)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font_run(p.add_run("—— 全书完 ——"), '宋体', 11, color=GRAY)

    doc.save(OUT)

    d2 = Document(OUT)
    h1 = sum(1 for p in d2.paragraphs if p.style.name == 'Heading 1')
    h2 = sum(1 for p in d2.paragraphs if p.style.name == 'Heading 2')
    h3 = sum(1 for p in d2.paragraphs if p.style.name == 'Heading 3')
    breaks = d2.element.body.xml.count('w:br w:type="page"')
    print("saved :", OUT)
    print("size  : %.1f KB" % (os.path.getsize(OUT) / 1024.0))
    print("paras : %d   tables: %d   lessons: %d" % (len(d2.paragraphs), len(d2.tables), total_lessons))
    print("H1=%d  H2=%d  H3=%d  pagebreaks=%d" % (h1, h2, h3, breaks))
    return OUT


if __name__ == "__main__":
    build()
