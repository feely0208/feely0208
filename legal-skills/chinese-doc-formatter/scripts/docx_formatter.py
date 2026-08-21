#!/usr/bin/env python3
"""
党政机关公文排版格式生成器 — Word 文档 (.docx)
严格遵循 GB/T 9704-2012 标准
"""

import argparse
import os
import subprocess

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# 字号对照（磅 → pt）
FONT_SIZES = {
    '二号': Pt(22),
    '三号': Pt(16),
    '四号': Pt(14),
}

# 标准 GB2312 字体名（Windows / 安装了该字体的机器上使用）
STANDARD_CN_FONT = '仿宋_GB2312'
# macOS 本机渲染字体（未安装 GB2312 字体时的仿宋回退）
MAC_FALLBACK_FONT = 'FandolFang'


def _font_installed(family):
    """检测系统是否安装了指定字体的字面"""
    try:
        out = subprocess.run(['fc-list', f':family={family}'],
                             capture_output=True, text=True, timeout=5)
        return bool(out.stdout.strip())
    except Exception:
        return False


# 全文统一字体：按 GB2312 预留，本机已安装标准字体时自动启用，否则用本机仿宋
CN_FONT = STANDARD_CN_FONT if _font_installed(STANDARD_CN_FONT) else MAC_FALLBACK_FONT


# 字体映射：(西文字体, 中文字体) — 全文统一仿宋
FONT_MAP = {
    'title':      (CN_FONT, CN_FONT),  # 标题：仿宋加粗
    'body':       (CN_FONT, CN_FONT),  # 正文：仿宋
    'h1':         (CN_FONT, CN_FONT),  # 一级标题：仿宋加粗
    'h2':         (CN_FONT, CN_FONT),  # 二级标题：仿宋加粗
    'h3':         (CN_FONT, CN_FONT),  # 三级标题：仿宋加粗
    'h4':         (CN_FONT, CN_FONT),  # 四级标题：仿宋加粗
    'mi_ji':      (CN_FONT, CN_FONT),  # 版头：仿宋
    'attachment': (CN_FONT, CN_FONT),  # 附件说明：仿宋
    'issuer':     (CN_FONT, CN_FONT),  # 发文机关署名：仿宋
    'page_num':   (CN_FONT, CN_FONT),  # 页码：仿宋
}

# 行距（磅）— 固定值，正文 28 磅，标题 36 磅
LINE_SPACING = {
    'title': 36,
    'body': 28,
}

# 三号字（16pt）的字符宽度（磅），用于缩进换算
CHAR_PT = 16


def set_font(run, font_key, font_size, bold=False):
    """设置 run 字体：西文用 Times New Roman，中文用映射字体"""
    ascii_font, east_asia_font = FONT_MAP[font_key]
    rPr = run._element.get_or_add_rPr()
    for rFonts in rPr.findall(qn('w:rFonts')):
        rPr.remove(rFonts)
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), ascii_font)
    rFonts.set(qn('w:hAnsi'), ascii_font)
    rFonts.set(qn('w:eastAsia'), east_asia_font)
    rFonts.set(qn('w:cs'), east_asia_font)
    rPr.insert(0, rFonts)
    run.font.size = font_size
    run.font.bold = bold


def set_line_spacing_exact(para, pt):
    """设置固定值行距（28/36 磅），并清除段前段后距"""
    pPr = para._element.get_or_add_pPr()
    spacing = pPr.find(qn('w:spacing'))
    if spacing is None:
        spacing = OxmlElement('w:spacing')
        pPr.append(spacing)
    spacing.set(qn('w:line'), str(int(pt * 20)))       # 磅 → twip
    spacing.set(qn('w:lineRule'), 'exact')
    spacing.set(qn('w:before'), '0')
    spacing.set(qn('w:after'), '0')


def _clear_ind(pPr):
    for ind in pPr.findall(qn('w:ind')):
        pPr.remove(ind)


def set_indent(para, first_line_chars=0, left_chars=0, right_chars=0,
               char_pt=CHAR_PT):
    """按“字符数”设置缩进（Word 优先按 firstLineChars/leftChars/rightChars 计算）"""
    pPr = para._element.get_or_add_pPr()
    _clear_ind(pPr)
    ind = OxmlElement('w:ind')
    if first_line_chars:
        ind.set(qn('w:firstLine'), str(int(first_line_chars * char_pt * 20)))
        ind.set(qn('w:firstLineChars'), str(int(first_line_chars * 100)))
    if left_chars:
        ind.set(qn('w:left'), str(int(left_chars * char_pt * 20)))
        ind.set(qn('w:leftChars'), str(int(left_chars * 100)))
    if right_chars:
        ind.set(qn('w:right'), str(int(right_chars * char_pt * 20)))
        ind.set(qn('w:rightChars'), str(int(right_chars * 100)))
    pPr.append(ind)


def add_styled_paragraph(doc, text, font_key, font_size,
                         line_spacing_pt=28, bold=False,
                         align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                         first_line_chars=None, left_chars=None,
                         right_chars=None):
    """添加带格式的段落"""
    para = doc.add_paragraph()
    para.alignment = align
    set_line_spacing_exact(para, line_spacing_pt)
    if first_line_chars or left_chars or right_chars:
        set_indent(para, first_line_chars=first_line_chars or 0,
                   left_chars=left_chars or 0,
                   right_chars=right_chars or 0,
                   char_pt=font_size.pt)
    run = para.add_run(text)
    set_font(run, font_key, font_size, bold)
    return para


def add_title(doc, text, font_size=FONT_SIZES['二号']):
    """标题：居中，二号加粗，小标宋"""
    return add_styled_paragraph(
        doc, text, 'title', font_size,
        line_spacing_pt=LINE_SPACING['title'],
        align=WD_ALIGN_PARAGRAPH.CENTER,
        bold=True,
    )


def add_body_text(doc, text):
    """正文段落：首行缩进 2 字，四号仿宋"""
    return add_styled_paragraph(
        doc, text, 'body', FONT_SIZES['四号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
    )


def add_level1_title(doc, text):
    """一级标题：黑体，三号加粗，左空二字"""
    return add_styled_paragraph(
        doc, text, 'h1', FONT_SIZES['三号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
        bold=True,
    )


def add_level2_title(doc, text):
    """二级标题：楷体，三号加粗，左空二字"""
    return add_styled_paragraph(
        doc, text, 'h2', FONT_SIZES['三号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
        bold=True,
    )


def add_level3_title(doc, text):
    """三级标题：仿宋，三号加粗，左空二字"""
    return add_styled_paragraph(
        doc, text, 'h3', FONT_SIZES['三号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
        bold=True,
    )


def add_level4_title(doc, text):
    """四级标题：仿宋，三号加粗，左空二字"""
    return add_styled_paragraph(
        doc, text, 'h4', FONT_SIZES['三号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
        bold=True,
    )


def add_attachment(doc, text):
    """附件说明：仿宋，四号，首行缩进 2 字"""
    return add_styled_paragraph(
        doc, text, 'attachment', FONT_SIZES['四号'],
        line_spacing_pt=LINE_SPACING['body'],
        first_line_chars=2,
    )


def add_signature(doc, issuer, date_text):
    """发文机关署名和成文日期：距正文下空 3 行；日期右空 4 字，署名以日期为准居中"""
    for _ in range(3):
        p = doc.add_paragraph()
        set_line_spacing_exact(p, LINE_SPACING['body'])
    if issuer and date_text:
        sender_chars = max(0, round(4 + (text_width_chars(date_text)
                                         - text_width_chars(issuer)) / 2))
    else:
        sender_chars = 4
    if issuer:
        add_styled_paragraph(doc, issuer, 'issuer', FONT_SIZES['四号'],
                             align=WD_ALIGN_PARAGRAPH.RIGHT,
                             right_chars=sender_chars)
    if date_text:
        add_styled_paragraph(doc, date_text, 'issuer', FONT_SIZES['四号'],
                             align=WD_ALIGN_PARAGRAPH.RIGHT, right_chars=4)


def text_width_chars(text):
    """估算文本宽度（三号字为单位：汉字/全角=1，半角数字字母=0.5）"""
    return sum(0.5 if ord(ch) < 128 else 1.0 for ch in text)


def set_page_setup(doc):
    """页面参数 + 文档网格（每面 22 行，28 磅行距）"""
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3.7)
    section.bottom_margin = Cm(3.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.6)
    section.footer_distance = Cm(2.8)

    sectPr = section._sectPr
    # 移除模板自带的默认 docGrid，避免重复
    for grid in sectPr.findall(qn('w:docGrid')):
        sectPr.remove(grid)
    docGrid = OxmlElement('w:docGrid')
    docGrid.set(qn('w:type'), 'lines')
    docGrid.set(qn('w:linePitch'), '560')  # 28 磅 = 560 twip
    sectPr.append(docGrid)


def add_header_info(doc, fen_hao='', mi_ji='', jin_ji_chengdu='',
                    fa_wen_zi_hao='', shang_xing_wen=False):
    """可选版头信息（红头文件用）：份号/密级/紧急程度黑体；发文字号仿宋"""
    if not any([fen_hao, mi_ji, jin_ji_chengdu, fa_wen_zi_hao]):
        return
    for text in (fen_hao, mi_ji, jin_ji_chengdu):
        if text:
            add_styled_paragraph(doc, text, 'mi_ji', FONT_SIZES['三号'],
                                 line_spacing_pt=LINE_SPACING['body'],
                                 align=WD_ALIGN_PARAGRAPH.LEFT)
    if fa_wen_zi_hao:
        if shang_xing_wen:
            add_styled_paragraph(doc, fa_wen_zi_hao, 'issuer',
                                 FONT_SIZES['三号'],
                                 line_spacing_pt=LINE_SPACING['body'],
                                 align=WD_ALIGN_PARAGRAPH.LEFT,
                                 left_chars=1)
        else:
            add_styled_paragraph(doc, fa_wen_zi_hao, 'issuer',
                                 FONT_SIZES['三号'],
                                 line_spacing_pt=LINE_SPACING['body'],
                                 align=WD_ALIGN_PARAGRAPH.CENTER)


def _add_page_field_run(para, font_key, font_size, result_text='1'):
    """在段落中插入 PAGE 域，格式：- {PAGE} -"""
    run = para.add_run()
    set_font(run, font_key, font_size)
    r = run._element

    def el(tag, **attrs):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        return e

    r.append(el('w:fldChar', **{'w:fldCharType': 'begin'}))
    instr = el('w:instrText', **{'xml:space': 'preserve'})
    instr.text = 'PAGE'
    r.append(instr)
    r.append(el('w:fldChar', **{'w:fldCharType': 'separate'}))
    t = OxmlElement('w:t')
    t.text = result_text
    r.append(t)
    r.append(el('w:fldChar', **{'w:fldCharType': 'end'}))
    return run


def add_page_number(doc):
    """页脚页码：- 1 -，宋体四号；单页码居右空一字，双页码居左空一字"""
    section = doc.sections[0]
    doc.settings.odd_and_even_pages_header_footer = True

    odd_footer = section.footer
    odd_footer.is_linked_to_previous = False
    para = odd_footer.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_line_spacing_exact(para, LINE_SPACING['body'])
    set_indent(para, right_chars=1)
    _build_page_number_paragraph(para)

    even_footer = section.even_page_footer
    even_footer.is_linked_to_previous = False
    epara = even_footer.paragraphs[0]
    epara.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_line_spacing_exact(epara, LINE_SPACING['body'])
    set_indent(epara, left_chars=1)
    _build_page_number_paragraph(epara)


def _build_page_number_paragraph(para):
    r1 = para.add_run('- ')
    set_font(r1, 'page_num', FONT_SIZES['四号'])
    _add_page_field_run(para, 'page_num', FONT_SIZES['四号'])
    r3 = para.add_run(' -')
    set_font(r3, 'page_num', FONT_SIZES['四号'])


def is_level1_title(line):
    """一级标题：一、二、三……"""
    return bool(line and line[0] in '一二三四五六七八九十'
                and len(line) > 1 and line[1] == '、')


def is_level2_title(line):
    """二级标题：（一）（二）（三）……"""
    return bool(line and line.startswith('（') and len(line) >= 4
                and line[1] in '一二三四五六七八九十' and line[2] == '）')


def is_level3_title(line):
    """三级标题：1. 2. 3. ……（半角或全角点）"""
    return bool(line and line[:1].isdigit() and len(line) >= 2
                and line[1] in '.．')


def is_level4_title(line):
    """四级标题：（1）（2）（3）……"""
    return bool(line and line.startswith('（') and len(line) >= 4
                and line[1].isdigit() and line[2] == '）')


def generate_docx(args):
    """生成 Word 文档"""
    doc = Document()
    set_page_setup(doc)

    add_header_info(doc,
                    fen_hao=args.fen_hao,
                    mi_ji=args.mi_ji,
                    jin_ji_chengdu=args.jin_ji_chengdu,
                    fa_wen_zi_hao=args.fa_wen_zi_hao,
                    shang_xing_wen=args.shang_xing_wen)

    if args.title:
        add_title(doc, args.title)

    if args.body:
        for line in args.body.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            if is_level1_title(line):
                add_level1_title(doc, line)
            elif is_level2_title(line):
                add_level2_title(doc, line)
            elif is_level3_title(line):
                add_level3_title(doc, line)
            elif is_level4_title(line):
                add_level4_title(doc, line)
            else:
                add_body_text(doc, line)

    if args.attachment:
        doc.add_paragraph()
        add_attachment(doc, args.attachment)

    if args.sender or args.date:
        add_signature(doc, args.sender or '', args.date or '')

    add_page_number(doc)

    output_path = args.output
    if not os.path.exists(output_path):
        os.makedirs(output_path)
    filepath = os.path.join(output_path, args.filename or '公文.docx')
    doc.save(filepath)
    print(f'Word 文档已生成: {filepath}')
    return filepath


def main():
    parser = argparse.ArgumentParser(description='党政机关公文排版格式生成器 (.docx)')
    parser.add_argument('--output', required=True, help='输出目录')
    parser.add_argument('--filename', default='公文.docx', help='文件名')
    parser.add_argument('--title', default='', help='标题')
    parser.add_argument('--body', default='', help='正文内容（多行用换行分隔）')
    parser.add_argument('--sender', default='', help='发文机关署名')
    parser.add_argument('--date', default='', help='成文日期')
    parser.add_argument('--attachment', default='', help='附件说明')
    parser.add_argument('--fen_hao', default='', help='份号')
    parser.add_argument('--mi_ji', default='', help='密级')
    parser.add_argument('--jin_ji_chengdu', default='', help='紧急程度')
    parser.add_argument('--fa_wen_zi_hao', default='', help='发文字号')
    parser.add_argument('--shang_xing_wen', action='store_true',
                        help='上行文（发文字号左空一字）')

    args = parser.parse_args()
    generate_docx(args)


if __name__ == '__main__':
    main()
