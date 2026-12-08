# -*- coding: utf-8 -*-
"""Конструкторы блоков отчёта."""
from __future__ import annotations

import os
import re
from typing import List, Optional, Sequence

from PIL import Image

from lib.layout import (Chunk, CodeBlock, ImageBlock, Line, PageLayout, Paragraph, Spacer,
                        TableBlock)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGDIR = os.path.join(ROOT, "fig")
CM = 72.0 / 2.54
W = 467.72          # ширина полосы набора, pt (210-30-15 мм)
H = 728.5           # высота полосы набора, pt (297-20-20 мм)
IND = 35.43         # 1,25 см

TNR = "tnr"


def _chunks(text: str, size: float, bold=False, italic=False) -> List[Chunk]:
    """Разбор **полужирного** и *курсива*."""
    out: List[Chunk] = []
    pattern = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            out.append(Chunk(text[pos:m.start()], bold, italic, TNR, size))
        frag = m.group(0)
        if frag.startswith("**"):
            out.append(Chunk(frag[2:-2], True, italic, TNR, size))
        else:
            out.append(Chunk(frag[1:-1], bold, True, TNR, size))
        pos = m.end()
    if pos < len(text):
        out.append(Chunk(text[pos:], bold, italic, TNR, size))
    return out or [Chunk(" ", bold, italic, TNR, size)]


def H1(title: str, *, page_break=True, space_after=14.0, outline=0) -> Paragraph:
    return Paragraph(_chunks(title.upper(), 14, bold=True), size=14, align="center",
                     space_after=space_after, keep_next=True, force_break=page_break,
                     outline=outline, meta={"h1": title})


def H1_keep(title: str, space_after=14.0) -> Paragraph:
    return Paragraph(_chunks(title.upper(), 14, bold=True), size=14, align="center",
                     space_after=space_after, keep_next=True, outline=0, meta={"h1": title})


def H2(title: str, space_before=12.0, space_after=6.0, outline=1) -> Paragraph:
    return Paragraph(_chunks(title, 14, bold=True), size=14, align="left",
                     space_before=space_before, space_after=space_after, keep_next=True,
                     outline=outline, meta={"h2": title})


def H3(title: str, space_before=6.0, space_after=3.0) -> Paragraph:
    return Paragraph(_chunks(title, 14, bold=True, italic=True), size=14, align="left",
                     space_before=space_before, space_after=space_after, keep_next=True,
                     meta={"h3": title})


def P(text: str, *, first=IND, align="justify", size=14.0, before=0.0, after=0.0,
      keep_next=False, left=0.0) -> Paragraph:
    return Paragraph(_chunks(text, size), size=size, align=align, indent_first=first,
                     indent_left=left, space_before=before, space_after=after,
                     keep_next=keep_next)


def PC(text: str, *, size=14.0, before=0.0, after=0.0, bold=False, keep_next=False) -> Paragraph:
    return Paragraph(_chunks(text, size, bold=bold), size=size, align="center",
                     space_before=before, space_after=after, keep_next=keep_next)


def BUL(items: Sequence[str], *, first=IND, after=0.0, size=14.0) -> List[Paragraph]:
    out = []
    for it in items:
        out.append(Paragraph(_chunks("– " + it, size), size=size, align="justify",
                             indent_first=first, indent_left=0.0, space_after=after))
    return out


def NUM(items: Sequence[str], *, first=IND, size=14.0) -> List[Paragraph]:
    out = []
    for i, it in enumerate(items, 1):
        out.append(Paragraph(_chunks(f"{i}. " + it, size), size=size, align="justify",
                             indent_first=first))
    return out


def IMG(path: str, width_cm: float, caption: Optional[str], *, space_before=8.0,
        space_after=2.0, size=14.0) -> ImageBlock:
    # вписываем рисунок в полосу набора по высоте (не более 60% полосы)
    p = path if os.path.isabs(path) else os.path.join(FIGDIR, path)
    w, h = Image.open(p).size
    max_h = 420.0
    if width_cm * CM * h / w > max_h:
        width_cm = max_h * w / h / CM
    cap = None
    if caption:
        cap = Paragraph(_chunks(caption, size), size=size, align="center", space_before=6.0,
                        space_after=12.0, keep_next=False, meta={"caption": caption})
    return ImageBlock(p, width_cm * CM, w, h, space_before=space_before, space_after=1.0,
                      caption=cap)


def FIGCAP(caption: str) -> Paragraph:
    return Paragraph(_chunks(caption, 14), size=14, align="center", space_before=6.0,
                     space_after=12.0, meta={"caption": caption})


def TABCAP(caption: str) -> Paragraph:
    return Paragraph(_chunks(caption, 14), size=14, align="left", space_before=8.0,
                     space_after=4.0, keep_next=True, meta={"caption": caption})


def TAB(headers: Sequence[str], rows: Sequence[Sequence[str]], widths_cm: Sequence[float],
        *, size=11.0, aligns=None, caption=None, after=8.0, before=0.0,
        valign="center") -> List:
    out = []
    if caption:
        out.append(TABCAP(caption))
    tb = TableBlock(headers, rows, [w * CM for w in widths_cm], size=size, align_cells=aligns,
                    space_before=before, space_after=after, valign=valign)
    out.append(tb)
    return out


def CODE(lines: Sequence[str], *, size=9.5, before=4.0, after=8.0, indent=0.0) -> CodeBlock:
    return CodeBlock(lines, size=size, space_before=before, space_after=after, indent_left=indent,
                     max_width=W)


def SP(h: float) -> Spacer:
    return Spacer(h)
