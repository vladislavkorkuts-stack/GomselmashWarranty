# -*- coding: utf-8 -*-
"""Предварительный просмотр вёрстки: рендер страниц в PNG по данным движка."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

from lib.layout import FONTS, Paragraph, TableBlock
from gen.blocks import H, IND, W

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
MM = 72.0 / 25.4
PAGE_W = 210 * MM
PAGE_H = 297 * MM
LEFT = 30 * MM
TOP = 20 * MM
SCALE = 1.6


def _font(size, bold, fam):
    name = {"tnr": "TNR-Bold.ttf" if bold else "TNR-Regular.ttf",
            "courier": "Courier-Bold.ttf" if bold else "Courier-Regular.ttf"}[fam]
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size * SCALE)))


def render(pl, pages, outdir, include_title=False, toc_pages=1):
    os.makedirs(outdir, exist_ok=True)
    by_page = {}
    for op in pl.ops:
        by_page.setdefault(op[2], []).append(op)
    for pno in pages:
        img = Image.new("RGB", (int(PAGE_W * SCALE), int(PAGE_H * SCALE)), "white")
        d = ImageDraw.Draw(img)
        for op in by_page.get(pno, []):
            kind = op[0]
            b = op[1]
            y = op[3]
            if kind == "line" and b.kind == "code":
                f = _font(b.size, False, "courier")
                d.text(((LEFT + b.indent_left) * SCALE,
                        (TOP + y + b.space_before) * SCALE),
                       b.text_lines[op[4]], font=f, fill=(0, 0, 0))
            elif kind == "line":
                line = b.lines[op[4]]
                x = LEFT + b.indent_left + (b.indent_first if op[4] == 0 else 0.0)
                if b.align == "center":
                    x = LEFT + (W - line.width) / 2
                elif b.align == "right":
                    x = LEFT + W - line.width
                for text, bold, italic in line.chunks:
                    f = _font(b.size, bold, "tnr")
                    d.text((x * SCALE, (TOP + y) * SCALE), text, font=f, fill=(0, 0, 0))
                    x += FONTS.text_w(text, b.size, bold, "tnr")
            elif kind == "block":
                if b.kind == "p":
                    for li, line in enumerate(b.lines):
                        lx = LEFT + b.indent_left + (b.indent_first if li == 0 else 0.0)
                        if b.align == "center":
                            lx = LEFT + (W - line.width) / 2
                        elif b.align == "right":
                            lx = LEFT + W - line.width
                        ly = y + b.space_before + li * b.line_h + TOP
                        xx = lx
                        for text, bold, italic in line.chunks:
                            f = _font(b.size, bold, "tnr")
                            d.text((xx * SCALE, ly * SCALE), text, font=f, fill=(0, 0, 0))
                            xx += FONTS.text_w(text, b.size, bold, "tnr")
                elif b.kind == "code":
                    f = _font(b.size, False, "courier")
                    for li, ln in enumerate(b.text_lines):
                        d.text(((LEFT + b.indent_left) * SCALE,
                                (TOP + y + b.space_before + li * b.line_h) * SCALE),
                               ln, font=f, fill=(0, 0, 0))
                elif b.kind == "img":
                    from PIL import Image as I
                    im = I.open(b.path).convert("RGB")
                    tw = int(b.width_pt * SCALE)
                    th = int(b.width_pt * im.height / im.width * SCALE)
                    im = im.resize((tw, th), I.LANCZOS)
                    img.paste(im, (int((LEFT + (W - b.width_pt) / 2) * SCALE),
                                   int((TOP + y + b.space_before) * SCALE)))
                    # подпись
                    if b.caption is not None:
                        cy = (y + b.space_before + b.img_h + b.space_after
                              + b.caption.space_before)
                        for li, line in enumerate(b.caption.lines):
                            x = LEFT + (W - line.width) / 2
                            for text, bold, italic in line.chunks:
                                f = _font(b.caption.size, bold, "tnr")
                                d.text((x * SCALE, (TOP + cy + li * b.caption.line_h) * SCALE),
                                       text, font=f, fill=(0, 0, 0))
                                x += FONTS.text_w(text, b.caption.size, bold, "tnr")
                elif b.kind == "table":
                    yy = y + b.space_before
                    if b.headers:
                        _draw_table(d, b, yy, 0, header=True, cells=b.headers)
                        yy += b.header_h
                    for ri in range(len(b.rows)):
                        _draw_table(d, b, yy, ri, header=False, cells=b.rows[ri])
                        yy += b.row_heights[ri]
                elif b.kind == "spacer":
                    pass
            elif kind == "table_head":
                _draw_table(d, b, y, 0, header=True, cells=b.headers)
            elif kind == "table_row":
                _draw_table(d, b, y, op[4], header=False, cells=b.rows[op[4]])
        # номер страницы
        f = _font(12, False, "tnr")
        d.text(((PAGE_W - 30 * MM) * SCALE - 8 * SCALE, (PAGE_H - 14 * MM) * SCALE),
               str(pno), font=f, fill=(0, 0, 0))
        img.save(os.path.join(outdir, f"p{pno:03d}.png"))
    return outdir


def _draw_table(d, b, y, row, header, cells):
    y = y + TOP
    x = LEFT + (W - sum(b.widths)) / 2
    h = b.header_h if header else b.row_heights[row]
    if b.border:
        d.rectangle([x * SCALE, y * SCALE, (x + sum(b.widths)) * SCALE,
                     (y + h) * SCALE], outline=(0, 0, 0), width=1)
        cx = x
        for i, w in enumerate(b.widths):
            d.line([cx * SCALE, y * SCALE, cx * SCALE, (y + h) * SCALE],
                   fill=(0, 0, 0), width=1)
            cx += w
    elif b.underline_cells:
        cx = x
        for i, w in enumerate(b.widths):
            if i in b.underline_cells:
                d.line([cx * SCALE, (y + h) * SCALE, (cx + w) * SCALE, (y + h) * SCALE],
                       fill=(0, 0, 0), width=2)
            cx += w
    cx = x
    for i, w in enumerate(b.widths):
        txt = cells[i]
        size = b.size
        lines = []
        cur = ""
        for word in txt.split(" "):
            test = (cur + " " + word).strip()
            if FONTS.text_w(test, size, header) <= w - 2 * b.cell_pad_x:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = word
        lines.append(cur)
        ty = y + b.cell_pad_y
        for ln in lines:
            f = _font(size, header, "tnr")
            tw = FONTS.text_w(ln, size, header)
            tx = cx + b.cell_pad_x
            if header:
                tx = cx + (w - tw) / 2
            d.text((tx * SCALE, ty * SCALE), ln, font=f, fill=(0, 0, 0))
            ty += round(size * 1.15, 3)
        cx += w
