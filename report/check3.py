# -*- coding: utf-8 -*-
"""Точная проверка вёрстки .docx тем же движком, что и при сборке."""
from __future__ import annotations

import os
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.layout import Chunk, Paragraph as LParagraph  # noqa: E402

W = 467.72
H = 712.4   # полоса набора 728,5 pt минус страховочная строка 16,1 pt (как в flow)
EMU = 12700.0  # EMU в пункте


def para_lines(el):
    """Строки абзаца: чанки по run'ам (жирность/курсив влияют на ширину)."""
    pf = el.paragraph_format
    left = pf.left_indent.pt if pf.left_indent else 0.0
    first = pf.first_line_indent.pt if pf.first_line_indent else 0.0
    align = str(pf.alignment) if pf.alignment is not None else "JUSTIFY (3)"
    chunks = []
    size = 14.0
    for r in el.runs:
        t = r.text
        if r.font.size:
            size = r.font.size.pt
        if t:
            chunks.append(Chunk(t, bool(r.font.bold), bool(r.font.italic), "tnr", size))
    if not chunks:
        chunks = [Chunk("", False, False, "tnr", size)]
    lblk = LParagraph(chunks, size=size,
                      align="center" if "CENTER" in align else ("left" if "LEFT" in align else "justify"),
                      indent_first=first, indent_left=left)
    lblk.layout(W)
    n = len(lblk.lines)
    line_h = lblk.line_h
    sb = pf.space_before.pt if pf.space_before else 0.0
    sa = pf.space_after.pt if pf.space_after else 0.0
    if not el.text.strip():
        n = 1
    return n, line_h, sb, sa


def cell_row_height(row, widths):
    h = 0.0
    for i, cell in enumerate(row.cells):
        txt_parts = [p.text for p in cell.paragraphs] or [""]
        size = 11.0
        for p in cell.paragraphs:
            for r in p.runs:
                if r.font.size:
                    size = r.font.size.pt
                break
            break
        w = (widths[i] if i < len(widths) else 100.0) - 2 * 5.67
        lines = 0
        for part in txt_parts:
            lb = LParagraph([Chunk(part, False, False, "tnr", size)], size=size, align="left")
            lb.width = max(20.0, w)
            from lib.layout import wrap_chunks
            lines += max(1, len(wrap_chunks([Chunk(part, False, False, "tnr", size)], size, max(20.0, w))))
        h = max(h, lines * round(size * 1.15, 3) + 2.8)
    return h


def widths_of(tbl):
    ws = []
    for cell in tbl.rows[0].cells:
        tcW = cell._tc.tcPr.find(qn("w:tcW")) if cell._tc.tcPr is not None else None
        ws.append(int(tcW.get(qn("w:w"))) / 20.0 if tcW is not None else 100.0)
    return ws


def image_height(el):
    ext = el._p.findall(".//" + qn("wp:extent"))
    if not ext:
        return 0.0
    return int(ext[0].get("cy")) / EMU


def paginate(path):
    doc = Document(path)
    page, y = 1, 0.0
    heads, toc_pages = [], []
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
            ih = image_height(el)
            if ih:
                sb = el.paragraph_format.space_before.pt if el.paragraph_format.space_before else 0.0
                sa = el.paragraph_format.space_after.pt if el.paragraph_format.space_after else 0.0
                need = sb + ih + sa
                if y + need > H + 0.5:
                    page += 1
                    y = 0.0
                y += need
                continue
            n, lh, sb, sa = para_lines(el)
            need = sb + n * lh + sa
            if os.environ.get("DBG") and need > 300:
                print("BIG", round(need, 1), repr(el.text[:60]))
            if y + need > H + 0.5 and txt:
                page += 1
                y = 0.0
            y += need
            if txt == "СОДЕРЖАНИЕ":
                in_toc = True
                continue
            if in_toc and txt.isdigit():
                continue
            if txt and el.runs and el.runs[0].font.bold and txt == txt.upper() and len(txt) > 3 \
               and not txt.startswith("(") and not txt.startswith("ГЛАВА") \
               and not txt.startswith("ТРЕБОВАНИЯ") and txt not in ("ОБЩИЕ ТРЕБОВАНИЯ ПО ОХРАНЕ ТРУДА",):
                heads.append((page, txt))
                in_toc = False
        elif child.tag == qn("w:tbl"):
            t = Table(child, doc)
            if in_toc:
                pages_in = []
                y += 16.1 * len(t.rows)
                continue
            ws = widths_of(t)
            for row in t.rows:
                h = cell_row_height(row, ws)
                if y + h > H + 0.5:
                    page += 1
                    y = 0.0
                y += h
    return page, heads


def head_pages(path):
    """{заголовок раздела/приложения: страница} по факту вёрстки .docx."""
    doc = Document(path)
    page, y = 1, 0.0
    out = {}
    in_toc = False
    for child in doc.element.body.iterchildren():
        if child.tag != qn("w:p"):
            if child.tag == qn("w:tbl") and in_toc:
                t = Table(child, doc)
                y += 16.1 * len(t.rows)
            continue
        el = Paragraph(child, doc)
        txt = el.text.strip()
        brk = el.paragraph_format.page_break_before
        if brk:
            page += 1
            y = 0.0
        ih = image_height(el)
        if ih:
            need = ih
        else:
            n, lh, sb, sa = para_lines(el)
            need = sb + n * lh + sa
        if y + need > H + 0.5 and txt and not brk:
            page += 1
            y = 0.0
        y += need
        if txt == "СОДЕРЖАНИЕ":
            in_toc = True
            continue
        if txt and el.runs:
            bold = bool(el.runs[0].font.bold)
            if bold and txt == txt.upper() and len(txt) > 3 and txt.isupper() \
               and (txt[0].isdigit() or txt.startswith("ПРИЛОЖЕНИЕ")):
                out.setdefault(txt, page)
                in_toc = False
            elif bold and len(txt) > 6 and txt[:1].isdigit() and "." in txt[:4] \
                    and txt[0].isdigit() and not txt.isupper():
                out.setdefault(txt, page)
    return out


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else "Отчет_по_практике.docx"
    n, heads = paginate(p)
    print("СТРАНИЦ:", n)
    for pg, t in heads:
        print(f"{pg:4d}  {t}")
