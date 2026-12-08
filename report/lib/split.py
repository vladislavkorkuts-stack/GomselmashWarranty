# -*- coding: utf-8 -*-
"""Разбиение блоков по страницам с расстановкой жёстких разрывов.

После раскладки движком известно, какие строки/строки таблиц попадают на
какую страницу. Здесь блоки разрезаются постранично и помечаются
force_break, чтобы Word воспроизвёл ту же разбивку.
"""
from __future__ import annotations

from typing import List

from .layout import (Chunk, CodeBlock, ImageBlock, Paragraph, Spacer, TableBlock)


def _line_chunks_to_chunks(lines):
    """Склеиваем строки в абзац, сохраняя разбивку через перевод строки."""
    out: List[Chunk] = []
    for i, ln in enumerate(lines):
        if i:
            out.append(Chunk("\n"))
        for text, bold, italic in ln.chunks:
            out.append(Chunk(text, bold, italic))
    return out


def split_pages(pl, total_pages: int):
    """Возвращает новый список блоков, каждый из которых целиком на одной странице."""
    ops = pl.ops
    # карта: id(block) -> {page: [индексы]}
    per_block = {}
    for op in ops:
        per_block.setdefault(id(op[1]), []).append(op)

    out = []
    for b in pl.blocks:
        blist = per_block.get(id(b), [])
        if not blist:
            out.append(b)
            continue
        pages = sorted({op[2] for op in blist})
        if b.kind == "p":
            # группируем строки по страницам
            groups = {}
            for op in blist:
                if op[0] == "line":
                    groups.setdefault(op[2], []).append(op[4])
            if len(groups) <= 1:
                out.append(b)
                continue
            for i, pg in enumerate(sorted(groups)):
                idxs = sorted(groups[pg])
                seg_lines = [b.lines[j] for j in idxs]
                np = Paragraph(_line_chunks_to_chunks(seg_lines), size=b.size,
                               align=b.align, indent_first=(b.indent_first if i == 0 else 0.0),
                               indent_left=b.indent_left,
                               space_before=(b.space_before if i == 0 else 0.0),
                               space_after=(b.space_after if i == len(groups) - 1 else 0.0),
                               line_mult=b.line_mult,
                               keep_next=(b.keep_next and i == len(groups) - 1),
                               force_break=(i > 0), outline=b.outline, meta=dict(b.meta))
                np.layout(467.72)
                np.page_all = pg
                out.append(np)
            continue
        if b.kind == "code":
            groups = {}
            for op in blist:
                if op[0] == "line":
                    groups.setdefault(op[2], []).append(op[4])
            if len(groups) <= 1:
                out.append(b)
                continue
            for i, pg in enumerate(sorted(groups)):
                idxs = sorted(groups[pg])
                nc = CodeBlock([b.text_lines[j] for j in idxs], size=b.size,
                               space_before=(b.space_before if i == 0 else 0.0),
                               space_after=b.space_after, indent_left=b.indent_left,
                               force_break=(i > 0))
                nc.text_lines = [b.text_lines[j] for j in idxs]
                nc.height = nc.space_before + len(nc.text_lines) * nc.line_h + nc.space_after
                nc.page_all = pg
                out.append(nc)
            continue
        if b.kind == "table":
            groups = {}
            heads = set()
            for op in blist:
                if op[0] == "table_row":
                    groups.setdefault(op[2], []).append(op[4])
                elif op[0] == "table_head":
                    heads.add(op[2])
            if len(groups) <= 1:
                out.append(b)
                continue
            for i, pg in enumerate(sorted(groups)):
                idxs = sorted(groups[pg])
                nt = TableBlock(b.headers, [b.rows[j] for j in idxs], b.widths, size=b.size,
                                align_cells=b.align_cells, header_bold=b.header_bold,
                                space_before=(b.space_before if i == 0 else 0.0),
                                space_after=b.space_after, valign=b.valign, border=b.border,
                                underline_cells=getattr(b, "underline_cells", None))
                nt.force_break = (i > 0)
                nt.layout(pl.width)
                nt.page_all = pg
                out.append(nt)
            continue
        out.append(b)

    # проставить страницы и разрывы
    page = 3
    for b in out:
        if getattr(b, "page_all", None):
            pg = b.page_all
            del b.page_all
        else:
            pg = b.page_start
        if pg > page:
            b.force_break = True
        b.page_start = b.page_end = pg
        b.y_start = 0.0
        page = pg
    return out
