# -*- coding: utf-8 -*-
"""Титульный лист и СОДЕРЖАНИЕ."""
from __future__ import annotations

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.shared import Pt

from lib.docxbuild import FONT, _set_par, _set_run_font

STUDENT = "Иванов Алексей Сергеевич"
STUDENT_GEN = "Иванова Алексея Сергеевича"
GROUP = "ПО-42"
COLLEGE = "Учреждение образования «Гомельский государственный аграрно-экономический колледж»"
SPEC = "5-04-0612-02 «Разработка и сопровождение программного обеспечения информационных систем»"
ENTERPRISE = "ОАО «Гомсельмаш», г. Гомель"
PERIOD = "с 02 ноября 2026 г. по 05 декабря 2026 г."
YEAR = "2026/2027 учебный год"


def _line(doc, text, size=12, bold=False, align="center", before=0, after=0):
    p = doc.add_paragraph()
    _set_par(p, align=align, before=before, after=after, line=1.0, widow=False)
    r = p.add_run(text)
    _set_run_font(r, FONT, size, bold)
    return p


def _blank(doc, size=12, count=1):
    for _ in range(count):
        p = doc.add_paragraph()
        _set_par(p, align="center", before=0, after=0, line=1.0, widow=False)
        r = p.add_run("")
        _set_run_font(r, FONT, size)


def _underscore_line(doc, size=12, width_chars=72, after=0):
    p = doc.add_paragraph()
    _set_par(p, align="left", before=0, after=after, line=1.0, widow=False)
    r = p.add_run("_" * width_chars)
    _set_run_font(r, FONT, size)
    return p


def _filled_line(doc, text, size=14):
    """Строка с вписанным значением над подчёркиванием-подсказкой."""
    p = doc.add_paragraph()
    _set_par(p, align="center", before=0, after=0, line=1.0, widow=False)
    r = p.add_run(text)
    _set_run_font(r, FONT, size)
    return p


def build_title(doc):
    """Титульный лист — по образцу (стр. 1)."""
    _blank(doc, 12)
    _line(doc, "Министерство образования Республики Беларусь", 12)
    _line(doc, "Главное управление образования", 12)
    _line(doc, "Гомельского областного исполнительного комитета", 12)
    _line(doc, "Учреждение образования «Гомельский государственный", 12)
    _line(doc, "аграрно-экономический колледж»", 12)
    _blank(doc, 12, 3)
    _line(doc, "ОТЧЕТ", 18, bold=True)
    _line(doc, "по производственной технологической практике", 14)
    _blank(doc, 12)
    _line(doc, "обучающегося 4 курса группы ПО-42", 14)
    _line(doc, "по специальности 5-04-0612-02", 14)
    _line(doc, "«Разработка и сопровождение программного обеспечения", 14)
    _line(doc, "информационных систем»", 14)
    _blank(doc, 12, 2)
    _filled_line(doc, "Иванов Алексей Сергеевич")
    _line(doc, "(фамилия, имя, отчество)", 10)
    _blank(doc, 10)
    _filled_line(doc, "ОАО «Гомсельмаш», г. Гомель")
    _line(doc, "(место прохождения практики)", 10)
    _blank(doc, 10)
    _line(doc, "за период с 02 ноября 2026 г. по 05 декабря 2026 г.", 12)
    _blank(doc, 12, 2)
    # подписи руководителей — невидимая таблица
    for role, who in (("Руководитель практики\nот организации", "(должность, фамилия, имя, отчество)"),
                      ("Руководитель практики\nот учреждения образования", "(должность, фамилия, имя, отчество)")):
        t = doc.add_table(rows=1, cols=3)
        t.autofit = False
        widths = (150, 210, 20)
        for i, w in enumerate(widths):
            t.columns[i].width = Pt(w)
            t.rows[0].cells[i].width = Pt(w)
        c0 = t.rows[0].cells[0]
        lines = role.split("\n")
        for i, ln in enumerate(lines):
            p = c0.paragraphs[0] if i == 0 else c0.add_paragraph()
            _set_par(p, align="left", before=0, after=0, line=1.0, widow=False)
            r = p.add_run(ln)
            _set_run_font(r, FONT, 12)
        c1 = t.rows[0].cells[1]
        p = c1.paragraphs[0]
        _set_par(p, align="left", before=0, after=0, line=1.0, widow=False)
        _sig = ("______________             Ковалёв Д. С."
                if role.startswith("Руководитель практики\nот организации")
                else "______________             Петрова И. В.")
        r = p.add_run(_sig)
        _set_run_font(r, FONT, 12)
        p2 = c1.add_paragraph()
        _set_par(p2, align="left", before=0, after=0, line=1.0, widow=False)
        r2 = p2.add_run(who)
        _set_run_font(r2, FONT, 8)
        if role.startswith("Руководитель практики\nот организации"):
            _blank(doc, 12, 1)
    _blank(doc, 12, 2)
    _line(doc, "Дата сдачи отчета _________________________", 12, align="left")
    _line(doc, "Дата защиты         _________________________", 12, align="left")
    _line(doc, "Отметка                _________________________", 12, align="left")
    _blank(doc, 12, 3)
    _line(doc, YEAR, 12)


def build_toc(doc, entries):
    """СОДЕРЖАНИЕ: невидимая таблица «наименование — страница»."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    def no_borders(table):
        tblPr = table._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"), "none")
            el.set(qn("w:sz"), "0")
            borders.append(el)
        tblPr.append(borders)

    p = doc.add_paragraph()
    _set_par(p, align="center", before=0, after=14, line=1.0, keep_next=True, widow=False)
    r = p.add_run("СОДЕРЖАНИЕ")
    _set_run_font(r, FONT, 14, bold=True)

    table = doc.add_table(rows=len(entries), cols=2)
    table.autofit = False
    no_borders(table)
    # нулевые внутренние отступы, чтобы строка = 16,1 pt
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), "0")
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for i, (level, title, page) in enumerate(entries):
        row = table.rows[i]
        row._tr.get_or_add_trPr()
        c0, c1 = row.cells
        w0 = 415.0 if level == 1 else 392.0
        c0.width = Pt(w0)
        c1.width = Pt(467.72 - w0)
        p = c0.paragraphs[0]
        _set_par(p, align="left", before=0, after=0, line=1.0, widow=False,
                 left=0.0 if level == 1 else 17.7)
        r = p.add_run(title)
        _set_run_font(r, FONT, 14, bold=(level == 1))
        p2 = c1.paragraphs[0]
        _set_par(p2, align="right", before=0, after=0, line=1.0, widow=False)
        r2 = p2.add_run(str(page))
        _set_run_font(r2, FONT, 14)
    return table
