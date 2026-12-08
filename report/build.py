# -*- coding: utf-8 -*-
"""Сборка отчёта: раскладка → .docx."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib.layout import (Chunk, CodeBlock, ImageBlock, PageLayout, Paragraph, Spacer,
                        TableBlock)
from lib.docxbuild import DocBuilder
from lib.split import split_pages

import gen.blocks as B
from gen.blocks import W, H, IND
import gen.content_s0 as C0
import gen.content_s1 as C1
import gen.content_s2 as C2
import gen.content_s3 as C3
import gen.content_s4 as C4
import gen.content_s5 as C5
import gen.content_app as CA

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Отчет_по_практике.docx")


def sig_block():
    """Блок подписей раздела 5 — невидимая таблица."""
    return "SIG"


def build_page_layout():
    pl = PageLayout(W, H)
    body = []
    body += C1.intro()
    body += C1.section1()
    body += C2.section2()
    body += C3.section3()
    body += C4.section4()
    body += C5.section5()
    body += C5.conclusion()
    body += C5.sources()
    body += CA.appendix_a()
    body += CA.appendix_b()
    body += CA.appendix_v()
    body += CA.appendix_g()
    body += CA.appendix_d()
    body += CA.appendix_e()
    body += CA.appendix_zh()

    for blk in body:
        if blk is None:
            continue
        if isinstance(blk, list):
            for x in blk:
                pl.add(x)
        elif blk == "SIG":
            continue
        else:
            pl.add(blk)
    return pl, body


H_SAFE = 702.0     # высота полосы набора с учётом запаса движка


def fit_pages(blocks):
    """Раскладка уже нарезанных блоков по страницам с разрывами (без разбиения)."""
    for b in blocks:
        b.force_break = False
    page = 3
    y = 0.0
    for b in blocks:
        h = getattr(b, "measured_h", None) or b.height
        if y + h > H_SAFE + 0.01 and y > 0.0:
            page += 1
            y = 0.0
            b.force_break = True
        b.page_start = b.page_end = page
        b.y_start = y
        y += h
    return page


def layout_all(pl: PageLayout):
    for b in pl.blocks:
        if b.kind == "p":
            b.layout(W)
        elif b.kind == "img":
            b.layout(W)
        elif b.kind == "table":
            b.layout(W)
    # «сиротские» строки: подпись рисунка не должна разрываться
    n = pl.resolve(first_page=3)
    return n


def toc_entries(pl: PageLayout, total_pages: int):
    """Собирает строки содержания: разделы, подразделы и приложения."""
    items = []
    in_appendix = False
    for b in pl.blocks:
        if b.kind != "p":
            continue
        if "h1" in b.meta:
            title = b.meta["h1"].upper()
            if title.startswith("ПРИЛОЖЕНИЕ"):
                in_appendix = True
                items.append((1, title, b.page_start))
            else:
                items.append((1, title, b.page_start))
        elif "h2" in b.meta and not in_appendix:
            items.append((2, b.meta["h2"], b.page_start))
    return items


def main(out_path=OUT, dry=False):
    pl, body = build_page_layout()
    n = layout_all(pl)
    print(f"страниц: {n}")
    entries = toc_entries(pl, n)
    blocks = split_pages(pl, n)
    if dry:
        for lvl, t, p in entries:
            print(("  " if lvl == 2 else "") + f"{p:4d}  {t}")
        return pl, entries
    # страница 2 занята СОДЕРЖАНИЕМ, тело отчёта начинается со страницы 3
    shift = 0
    entries2 = [(lvl, t, p + shift) for lvl, t, p in entries]
    db = DocBuilder(blocks)
    db.build(out_path, title_builder=C0.build_title,
             toc_builder=lambda doc: C0.build_toc(doc, entries2))
    # самопроверка: реальные страницы заголовков в собранном .docx
    try:
        import check3
        real = check3.head_pages(out_path)
        wrong = [(t, p, real.get(t)) for lvl, t, p in entries2
                 if real.get(t) is not None and real[t] != p]
        if wrong:
            print("СОДЕРЖАНИЕ уточнено по факту:", len(wrong), "поз.")
            for t, old, new in wrong:
                print(f"   {old} -> {new}  {t[:60]}")
            entries3 = [(lvl, t, real.get(t, p)) for lvl, t, p in entries2]
            db = DocBuilder(blocks)
            db.build(out_path, title_builder=C0.build_title,
                     toc_builder=lambda doc: C0.build_toc(doc, entries3))
            entries2 = entries3
    except Exception as e:  # noqa: BLE001
        print("самопроверка недоступна:", e)
    print("saved", os.path.abspath(out_path))
    return pl, entries2


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
