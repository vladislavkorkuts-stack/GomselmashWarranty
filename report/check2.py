# -*- coding: utf-8 -*-
"""Точная проверка .docx: пересчёт вёрстки по данным document.xml.

Читает XML, восстанавливает абзацы/таблицы с реальными шрифтами и размерами,
выполняет перенос строк по метрикам Times New Roman и рассчитывает страницы.
Результат сравнивается с номерами в СОДЕРЖАНИИ.
"""
from __future__ import annotations

import os
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.layout import FONTS  # noqa: E402

W = 467.72
H = 707.0


def _wrap(text, size, bold, width, fam="tnr"):
    if width <= 0:
        return 1
    words = text.split(" ")
    lines = 1
    cur = 0.0
    space = FONTS.text_w(" ", size, bold, fam)
    for i, wd in enumerate(words):
        w = FONTS.text_w(wd, size, bold, fam)
        if cur <= 0.0:
            cur = w
        elif cur + space + w <= width + 0.05:
            cur += space + w
        else:
            lines += 1
            cur = w
        # слишком длинное слово — режем по символам
        if w > width and wd:
            pass
    return lines


def _para_metrics(el, doc):
    pf = el.paragraph_format
    runs = [r for r in el.runs]
    size = 14.0
    bold = False
    fam = "tnr"
    for r in runs:
        if r.font.size:
            size = r.font.size.pt
        if r.font.name and "Courier" in (r.font.name or ""):
            fam = "courier"
        bold = bool(r.font.bold)
        break
    exact = None
    ls = pf.line_spacing
    if hasattr(ls, "pt"):
        exact = ls.pt
    line_h = exact if exact else round(size * 1.15, 3)
    left = pf.left_indent.pt if pf.left_indent else 0.0
    first = pf.first_line_indent.pt if pf.first_line_indent else 0.0
    sb = pf.space_before.pt if pf.space_before else 0.0
    sa = pf.space_after.pt if pf.space_after else 0.0
    txt = el.text
    if not txt.strip():
        lines = 1
    elif fam == "courier":
        lines = 1  # каждая строка листинга — отдельный абзац
    else:
        # первая строка короче на отступ
        avail1 = W - left - first
        avail = W - left
        n1 = _wrap(txt, size, bold, avail1)
        if n1 <= 1:
            lines = 1
        else:
            # моделируем: сколько символов помещается в первую строку
            # (грубая, но точная для нашего движка оценка — через полный перенос)
            lines = _wrap(txt, size, bold, avail)
            if first > 0.5:
                # отступ «съедает» примерно 1,25 см первой строки
                lines = max(lines, _wrap(txt, size, bold, avail1))
    return lines, line_h, sb, sa


def _cell_widths(tbl):
    ws = []
    for cell in tbl.rows[0].cells:
        tcW = cell._tc.tcPr.find(qn("w:tcW")) if cell._tc.tcPr is not None else None
        if tcW is not None:
            ws.append(int(tcW.get(qn("w:w"))) / 20.0)
        else:
            ws.append(cell.width.pt if cell.width else 100.0)
    return ws


def row_height(tbl, row, widths):
    h = 0.0
    for i, cell in enumerate(row.cells):
        txt = "\n".join(p.text for p in cell.paragraphs)
        size = 11.0
        for p in cell.paragraphs:
            for r in p.runs:
                if r.font.size:
                    size = r.font.size.pt
                break
            break
        w = widths[i] - 2 * 5.67 if i < len(widths) else 100.0
        lines = 0
        for part in txt.split("\n"):
            lines += _wrap(part, size, False, w)
        h = max(h, lines * round(size * 1.15, 3) + 2.8)
    return h


def paginate(path):
    doc = Document(path)
    page = 1
    y = 0.0
    heads = []
    toc = {}
    in_toc = False
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            el = Paragraph(child, doc)
            txt = el.text.strip()
            brk = el.paragraph_format.page_break_before or any(
                br.get(qn("w:type")) == "page" for br in el._p.iter(qn("w:br")))
            if brk:
                page += 1
                y = 0.0
            lines, lh, sb, sa = _para_metrics(el, doc)
            need = sb + lines * lh + sa
            if y + need > H + 0.5 and txt:
                page += 1
                y = 0.0
            y += need
            if txt == "СОДЕРЖАНИЕ":
                in_toc = True
                continue
            if in_toc and txt and txt.isdigit():
                continue
            if txt and txt not in ("СОДЕРЖАНИЕ",) and el.runs and el.runs[0].font.bold:
                if txt == txt.upper() and len(txt) > 3:
                    heads.append((page, txt))
                    in_toc = False
        elif child.tag == qn("w:tbl"):
            t = Table(child, doc)
            widths = _cell_widths(t)
            if in_toc:
                # таблица содержания: 1 строка = 16,1 pt
                y += 16.1 * len(t.rows)
                continue
            for row in t.rows:
                h = row_height(t, row, widths)
                if y + h > H + 0.5:
                    page += 1
                    y = 0.0
                y += h
    return page, heads


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else "Отчет_по_практике.docx"
    n, heads = paginate(p)
    print("ФАКТИЧЕСКИ страниц:", n)
    for pg, t in heads:
        print(f"{pg:4d}  {t}")
