# -*- coding: utf-8 -*-
"""Сборка .docx строго по требованиям оформления (OOXML)."""
from __future__ import annotations

import copy
import os
from typing import List, Optional, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Emu, Mm, Pt, RGBColor, Twips

from .layout import CodeBlock, ImageBlock, Paragraph, Spacer, TableBlock

FONT = "Times New Roman"
MONO = "Courier New"


def _set_run_font(run, name=FONT, size=14.0, bold=False, italic=False, color="000000"):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    # szCs
    szCs = rPr.find(qn("w:szCs"))
    if szCs is None:
        szCs = OxmlElement("w:szCs")
        rPr.append(szCs)
    szCs.set(qn("w:val"), str(int(round(size * 2))))


def _set_par(p, *, align="justify", first=0.0, left=0.0, right=0.0, before=0.0, after=0.0,
             line=1.0, keep_next=False, keep_lines=False, break_before=False, page_break_after=False,
             outline=None, tabs=None, snap_to_grid=True, widow=True, exact=None):
    pf = p.paragraph_format
    pf.alignment = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }[align]
    pf.first_line_indent = Pt(first)
    pf.left_indent = Pt(left)
    pf.right_indent = Pt(right)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if exact is not None:
        pf.line_spacing = Pt(exact)
    else:
        pf.line_spacing = line
    pf.keep_with_next = keep_next
    pf.keep_together = keep_lines
    pf.page_break_before = break_before
    pf.widow_control = widow
    pPr = p._p.get_or_add_pPr()
    # запрет автоматического межстрочного «сеточного» сдвига
    if not snap_to_grid:
        el = OxmlElement("w:snapToGrid")
        el.set(qn("w:val"), "0")
        pPr.append(el)
    if outline is not None:
        el = OxmlElement("w:outlineLvl")
        el.set(qn("w:val"), str(outline))
        pPr.append(el)
    if tabs:
        tabs_el = OxmlElement("w:tabs")
        for pos, kind, leader in tabs:
            tab = OxmlElement("w:tab")
            tab.set(qn("w:val"), kind)
            tab.set(qn("w:pos"), str(int(pos * 20)))
            if leader:
                tab.set(qn("w:leader"), leader)
            tabs_el.append(tab)
        pPr.append(tabs_el)


def _cell_margins(table, top=1.4, bottom=1.4, left=5.67, right=5.67):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(int(round(val * 20))))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def _table_borders(table, sz=4, color="000000", inside=True, outer=True, none=False):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    sides = ["top", "left", "bottom", "right"] + (["insideH", "insideV"] if inside else [])
    for side in sides:
        el = OxmlElement(f"w:{side}")
        if none:
            el.set(qn("w:val"), "none")
            el.set(qn("w:sz"), "0")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def _cell_bottom_border(cell, sz=6):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    el = OxmlElement("w:bottom")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")
    borders.append(el)
    tcPr.append(borders)


def _row_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    trPr.append(el)


def _row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    trPr.append(el)


def _row_height(row, h):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:trHeight")
    el.set(qn("w:val"), str(int(round(h * 20))))
    el.set(qn("w:hRule"), "atLeast")
    trPr.append(el)


def _cell_width(cell, w):
    cell.width = Pt(w)
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(int(round(w * 20))))
    tcW.set(qn("w:type"), "dxa")


def _cell_valign(cell, val="center"):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:vAlign")
    el.set(qn("w:val"), val)
    tcPr.append(el)


def _table_fixed_layout(table):
    tblPr = table._tbl.tblPr
    el = OxmlElement("w:tblLayout")
    el.set(qn("w:type"), "fixed")
    tblPr.append(el)


class DocBuilder:
    def __init__(self, blocks, *, width_pt=467.72, height_pt=707.0, toc_entries=None,
                 title_builder=None, page_number_footer=True):
        self.blocks = blocks
        self.width_pt = width_pt
        self.height_pt = height_pt
        self.doc = Document()
        self.toc_entries = toc_entries or []
        self.title_builder = title_builder

    # ------------------------------------------------------------------
    def _setup_document(self):
        d = self.doc
        # страница A4, поля
        sec = d.sections[0]
        sec.page_width = Mm(210)
        sec.page_height = Mm(297)
        sec.left_margin = Mm(30)
        sec.right_margin = Mm(15)
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
        sec.header_distance = Pt(12)
        sec.footer_distance = Pt(10)
        sec.different_first_page_header_footer = True

        # стили
        styles = d.styles
        normal = styles["Normal"]
        rpr = normal.element.get_or_add_rPr()
        rFonts = rpr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rpr.insert(0, rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), FONT)
        normal.font.size = Pt(14)
        normal.font.name = FONT
        normal.font.color.rgb = RGBColor(0, 0, 0)
        pf = normal.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        # язык
        lang = OxmlElement("w:lang")
        lang.set(qn("w:val"), "ru-RU")
        lang.set(qn("w:eastAsia"), "ru-RU")
        lang.set(qn("w:bidi"), "ar-SA")
        rpr.append(lang)
        # docDefaults
        styles_el = d.styles.element
        dd = styles_el.find(qn("w:docDefaults"))
        if dd is not None:
            rpr_def = dd.find(qn("w:rPrDefault"))
            if rpr_def is not None:
                r = rpr_def.find(qn("w:rPr"))
                if r is None:
                    r = OxmlElement("w:rPr")
                    rpr_def.append(r)
                rf = r.find(qn("w:rFonts"))
                if rf is None:
                    rf = OxmlElement("w:rFonts")
                    r.insert(0, rf)
                for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                    rf.set(qn(attr), FONT)

        # нижний колонтитул с номером страницы
        footer = sec.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = p.add_run()
        _set_run_font(run, FONT, 12)
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = " PAGE "
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t")
        t.text = "1"
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        r = run._r
        r.append(fld_begin)
        r.append(instr)
        r.append(fld_sep)
        r.append(t)
        r.append(fld_end)
        # первая страница — пустой колонтитул
        first = sec.first_page_footer
        fp = first.paragraphs[0]
        fp.text = ""

    # ------------------------------------------------------------------
    def _add_paragraph(self, block: Paragraph, break_before=False):
        p = self.doc.add_paragraph()
        before = 0.0 if break_before else block.space_before
        _set_par(p, align=block.align, first=block.indent_first, left=block.indent_left,
                 before=before, after=block.space_after, line=block.line_mult,
                 keep_next=block.keep_next, keep_lines=block.keep_together,
                 break_before=break_before, tabs=block.meta.get("tabs"),
                 exact=round(block.line_h, 2),
                 outline=(block.outline if block.outline is not None else None))
        for text, bold, italic in self._merge(block.chunks):
            parts = text.split("\n")
            for k, part in enumerate(parts):
                if k:
                    brk_run = p.add_run()
                    _set_run_font(brk_run, FONT, block.size, bold, italic)
                    br = OxmlElement("w:br")
                    brk_run._r.append(br)
                if part:
                    run = p.add_run(part)
                    _set_run_font(run, FONT, block.size, bold, italic)
        return p

    @staticmethod
    def _merge(chunks):
        out = []
        for c in chunks:
            if out and out[-1][1] == c.bold and out[-1][2] == c.italic:
                out[-1] = (out[-1][0] + c.text, c.bold, c.italic)
            else:
                out.append((c.text, c.bold, c.italic))
        return out

    def _add_image(self, block: ImageBlock, break_before=False):
        p = self.doc.add_paragraph()
        _set_par(p, align="center", before=0 if break_before else block.space_before,
                 after=0, line=1.0, keep_next=True, break_before=break_before, keep_lines=True)
        run = p.add_run()
        run.add_picture(block.path, width=Pt(block.width_pt))
        if block.caption is not None:
            cap = block.caption
            # строки подписи: первая — вплотную к рисунку, остальные — обычным интервалом
            for i, line in enumerate(cap.lines):
                cp = self.doc.add_paragraph()
                is_last = i == len(cap.lines) - 1
                _set_par(cp, align="center", before=(6.0 if i == 0 else 0.0),
                         after=(12.0 if is_last else 0.0), line=1.0, keep_lines=True)
                for text, bold, italic in line.chunks:
                    if text:
                        r = cp.add_run(text)
                        _set_run_font(r, FONT, cap.size, bold, italic)

    def _add_code(self, block: CodeBlock, break_before=False):
        first = True
        for i, line in enumerate(block.text_lines):
            p = self.doc.add_paragraph()
            _set_par(p, align="left", before=0, after=0, line=1.0,
                     break_before=(break_before and first), keep_lines=False,
                     left=block.indent_left, widow=False, snap_to_grid=False,
                     exact=round(block.line_h, 2))
            run = p.add_run(line if line else "")
            _set_run_font(run, MONO, block.size)
            if not line:
                _set_par(p, align="left", before=0, after=0, line=1.0, left=block.indent_left,
                         snap_to_grid=False)
            first = False

    def _add_table(self, block: TableBlock, break_before=False):
        ncols = block.ncols
        nrows = (1 if block.headers else 0) + len(block.rows)
        table = self.doc.add_table(rows=nrows, cols=ncols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        _table_fixed_layout(table)
        _table_borders(table, none=not block.border)
        _cell_margins(table)
        # ширина таблицы
        tblW = OxmlElement("w:tblW")
        tblW.set(qn("w:w"), str(int(round(sum(block.widths) * 20))))
        tblW.set(qn("w:type"), "dxa")
        table._tbl.tblPr.append(tblW)

        def fill_row(row, values, bold=False, header=False, ri=-1):
            _row_cant_split(row)
            if header:
                _row_header(row)
            for i, val in enumerate(values):
                cell = row.cells[i]
                _cell_width(cell, block.widths[i])
                _cell_valign(cell, block.valign)
                if block.underline_cells and (ri, i) in block.underline_cells:
                    _cell_bottom_border(cell)
                p = cell.paragraphs[0]
                align = "center" if header else block.align_cells[i]
                _set_par(p, align=align, before=0, after=0, line=1.0, keep_lines=False)
                run = p.add_run(val)
                _set_run_font(run, FONT, block.size, bold)

        off = 0
        if block.headers:
            fill_row(table.rows[0], block.headers, bold=block.header_bold, header=True)
            off = 1
        for ri, row in enumerate(block.rows):
            fill_row(table.rows[ri + off], row, ri=ri)
        # запрет разрыва первой строки таблицы от шапки
        return table

    def _add_page_break(self):
        p = self.doc.add_paragraph()
        _set_par(p, align="left", before=0, after=0, line=1.0, widow=False)
        r = p.add_run()
        br = OxmlElement("w:br")
        br.set(qn("w:type"), "page")
        r._r.append(br)
        _set_run_font(r, FONT, 14)

    # ------------------------------------------------------------------
    def build(self, path, title_builder=None, toc_builder=None, start_page=None):
        self._setup_document()
        if title_builder is not None:
            title_builder(self.doc)
        if toc_builder is not None:
            self._add_page_break()
            toc_builder(self.doc)
        prev_page = None
        used = False            # на текущей странице уже что-то размещено
        for b in self.blocks:
            if b.kind == "p" and b.force_break:
                used = False        # pageBreakBefore сам создаёт новую страницу
            brk = bool(b.force_break)
            if b.kind == "p":
                self._add_paragraph(b, break_before=brk)
            elif b.kind == "img":
                self._add_image(b, break_before=brk)
            elif b.kind == "code":
                self._add_code(b, break_before=brk)
            elif b.kind == "table":
                self._add_table(b, break_before=brk)
            elif b.kind == "spacer":
                p = self.doc.add_paragraph()
                _set_par(p, align="left", before=0, after=0, line=1.0,
                         exact=max(1.0, b.height))
                _set_run_font(p.add_run(""), FONT, 2)
            prev_page = b.page_end
            if b.kind == "p" and b.force_break and b.align == "center":
                used = True
            else:
                used = True
        self.doc.save(path)
        return path
