# -*- coding: utf-8 -*-
"""Проверка собранного .docx: страницы заголовков и структура."""
from __future__ import annotations
import sys, os
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
import docx.oxml.ns as ns

H = 707.0

def estimate(path):
    doc = Document(path)
    page = 1
    y = 0.0
    heads = []
    for child in doc.element.body.iterchildren():
        if child.tag == ns.qn('w:p'):
            el = Paragraph(child, doc)
            txt = el.text
            brk = any(br.get(ns.qn('w:type')) == 'page' for br in el._p.iter(ns.qn('w:br'))) \
                  or el.paragraph_format.page_break_before
            if brk:
                page += 1
                y = 0.0
            size = 14
            for r in el.runs:
                if r.font.size:
                    size = r.font.size.pt
                    break
            ls = el.paragraph_format.line_spacing
            h = ls.pt if hasattr(ls, 'pt') else size * 1.15
            sb = el.paragraph_format.space_before.pt if el.paragraph_format.space_before else 0
            sa = el.paragraph_format.space_after.pt if el.paragraph_format.space_after else 0
            if y + sb + h + sa > H and txt.strip():
                page += 1
                y = 0.0
            y += sb + h + sa
            if el.runs and el.runs[0].font.bold and txt.strip() and txt.strip() == txt.strip().upper() \
               and len(txt.strip()) > 3 and not txt.startswith('('):
                heads.append((page, txt.strip()))
        elif child.tag == ns.qn('w:tbl'):
            t = Table(child, doc)
            hh = sum(16.1 + 3.0 for _ in t.rows)
            if y + hh > H:
                page += 1
                y = 0.0
            y += hh
    return page, heads

if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'Отчет_по_практике.docx'
    n, heads = estimate(p)
    print('страниц ~', n)
    for pg, t in heads:
        print(pg, t)
