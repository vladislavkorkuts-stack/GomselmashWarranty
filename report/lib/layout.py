# -*- coding: utf-8 -*-
"""Измерительный движок вёрстки, повторяющий метрики MS Word.

Шрифты Tinos / Cousine метрически совместимы с Times New Roman / Courier New,
поэтому ширины строк совпадают с Word с точностью до долей процента.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from typing import List, Optional, Sequence, Tuple

from fontTools.ttLib import TTFont

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

# порядок: (regular, bold)
_FAMILIES = {
    "tnr": ("TNR-Regular.ttf", "TNR-Bold.ttf"),
    "courier": ("Courier-Regular.ttf", "Courier-Bold.ttf"),
    "roboto": ("Roboto-Regular.ttf", "Roboto-Bold.ttf"),
}

MM = 72.0 / 25.4  # пунктов в миллиметре


class Metrics:
    def __init__(self, path: str):
        f = TTFont(path)
        self.upem = f["head"].unitsPerEm
        cmap = f.getBestCmap()
        hmtx = f["hmtx"].metrics
        self.widths = {}
        for cp, gname in cmap.items():
            if gname in hmtx:
                self.widths[cp] = hmtx[gname][0] / self.upem

    def w(self, ch: str, size: float) -> float:
        return self.widths.get(ord(ch), 0.5) * size


class Fonts:
    def __init__(self):
        self.m = {}
        for fam, (reg, bold) in _FAMILIES.items():
            self.m[(fam, False)] = Metrics(os.path.join(FONT_DIR, reg))
            self.m[(fam, True)] = Metrics(os.path.join(FONT_DIR, bold))

    def char_w(self, ch: str, size: float, bold: bool, fam: str = "tnr") -> float:
        return self.m[(fam, bold)].w(ch, size)

    def text_w(self, text: str, size: float, bold: bool = False, fam: str = "tnr") -> float:
        m = self.m[(fam, bold)]
        return sum(m.w(c, size) for c in text)


FONTS = Fonts()


@dataclass
class Chunk:
    text: str
    bold: bool = False
    italic: bool = False
    fam: str = "tnr"
    size: Optional[float] = None


@dataclass
class Line:
    chunks: List[Tuple[str, bool, bool]]  # текст, bold, italic
    width: float = 0.0
    is_last: bool = False


def _expand(chunks: Sequence[Chunk], size: float):
    """-> список (char, bold, italic, fam) с размерами."""
    out = []
    for c in chunks:
        s = c.size or size
        for ch in c.text:
            out.append((ch, c.bold, c.italic, c.fam, s))
    return out


def _width(chars, i, j, cache) -> float:
    s = 0.0
    for k in range(i, j):
        ch, bold, italic, fam, size = chars[k]
        key = (ch, bold, fam, size)
        v = cache.get(key)
        if v is None:
            v = FONTS.char_w(ch, size, bold, fam)
            cache[key] = v
        s += v
    return s


def wrap_chunks(chunks: Sequence[Chunk], size: float, max_width: float) -> List[Line]:
    chars = _expand(chunks, size)
    cache: dict = {}
    lines: List[Line] = []
    n = len(chars)
    i = 0

    def make_line(a, b, is_last=False):
        seg = chars[a:b]
        # убираем хвостовые пробелы
        while seg and seg[-1][0] == " ":
            seg = seg[:-1]
        b2 = a + len(seg)
        chunks_out: List[Tuple[str, bool, bool]] = []
        for ch, bold, italic, fam, _ in seg:
            if chunks_out and chunks_out[-1][1] == bold and chunks_out[-1][2] == italic:
                chunks_out[-1] = (chunks_out[-1][0] + ch, bold, italic)
            else:
                chunks_out.append((ch, bold, italic))
        return Line(chunks_out, _width(chars, a, b2, cache), is_last)

    para_done = False
    while i < n:
        if chars[i][0] == " ":
            i += 1
            continue
        # длина строки от i до максимально возможного
        j = i
        last_space = -1
        last_hyphen = -1
        while j < n:
            if chars[j][0] == " ":
                last_space = j
            elif chars[j][0] == "-":
                last_hyphen = j + 1
            w = _width(chars, i, j + 1, cache)
            if w > max_width + 0.05:
                break
            j += 1
        if j >= n:
            lines.append(make_line(i, n, True))
            break
        # не поместилось: ищем точку разрыва
        if last_space > i:
            cut = last_space
        elif last_hyphen > i:
            cut = last_hyphen
        else:
            cut = j if j > i else i + 1  # слово шире строки — режем по символу
        lines.append(make_line(i, cut, False))
        i = cut
    if not lines:
        lines.append(Line([], 0.0, True))
    lines[-1].is_last = True
    return lines


# ---------------------------------------------------------------- блоки ----

@dataclass
class Block:
    kind: str                      # p | img | table | code | pagebreak
    page_start: int = 0
    page_end: int = 0
    y_start: float = 0.0
    height: float = 0.0
    keep_next: bool = False
    force_break: bool = False
    force_break_page: bool = False
    keep_together: bool = False
    lines: List[Line] = field(default_factory=list)
    line_h: float = 0.0
    space_before: float = 0.0
    space_after: float = 0.0
    align: str = "justify"
    indent_first: float = 0.0
    indent_left: float = 0.0
    size: float = 14.0
    meta: dict = field(default_factory=dict)


class Paragraph(Block):
    def __init__(self, chunks: Sequence[Chunk], *, size=14.0, align="justify", indent_first=0.0,
                 indent_left=0.0, space_before=0.0, space_after=0.0, line_mult=1.0,
                 keep_next=False, force_break=False, keep_together=False, outline=None, meta=None):
        super().__init__("p")
        self.chunks = list(chunks)
        self.size = size
        self.align = align
        self.indent_first = indent_first
        self.indent_left = indent_left
        self.space_before = space_before
        self.space_after = space_after
        self.line_mult = line_mult
        self.keep_next = keep_next
        self.force_break = force_break
        self.keep_together = keep_together
        self.outline = outline
        self.meta = meta or {}
        self.line_h = round(size * 1.15 * line_mult, 3)

    def layout(self, width: float):
        avail = width - self.indent_left
        # жесткие переводы строк внутри абзаца задают границы строк
        segments = [[]]
        for c in self.chunks:
            if "\n" in c.text:
                parts = c.text.split("\n")
                for k, part in enumerate(parts):
                    if k:
                        segments.append([])
                    if part:
                        segments[-1].append(Chunk(part, c.bold, c.italic, c.fam, c.size))
            else:
                segments[-1].append(c)
        if len(segments) > 1:
            lines = []
            for si, seg in enumerate(segments):
                first_w = avail - (self.indent_first if si == 0 else 0.0)
                if first_w < avail - 0.01:
                    chars = _expand(seg, self.size)
                    lines.extend(self._wrap_indented(chars, first_w, avail))
                else:
                    lines.extend(wrap_chunks(seg, self.size, avail))
            self.lines = lines
            self.height = (self.space_before + len(lines) * self.line_h + self.space_after)
            self.measured_h = self.height
            return
        # первая строка короче на отступ
        first_w = avail - self.indent_first
        if first_w < avail - 0.01:
            # режем по частям: моделируем первую строку отдельно
            chars = _expand(self.chunks, self.size)
            lines = self._wrap_indented(chars, first_w, avail)
        else:
            lines = wrap_chunks(self.chunks, self.size, avail)
        self.lines = lines
        self.height = (self.space_before + len(lines) * self.line_h + self.space_after)
        self.measured_h = self.height

    def squeeze_height(self):
        """Высота без последней строки (перенос висячей строки на след. страницу)."""
        return self.space_before + max(1, len(self.lines) - 1) * self.line_h + self.space_after

    def _wrap_indented(self, chars, first_w, rest_w):
        cache: dict = {}

        def mk(a, b, last=False):
            seg = chars[a:b]
            while seg and seg[-1][0] == " ":
                seg = seg[:-1]
            b2 = a + len(seg)
            out = []
            for ch, bold, italic, fam, _ in seg:
                if out and out[-1][1] == bold and out[-1][2] == italic:
                    out[-1] = (out[-1][0] + ch, bold, italic)
                else:
                    out.append((ch, bold, italic))
            return Line(out, _width(chars, a, b2, cache), last)

        lines = []
        n = len(chars)
        i = 0
        first = True
        while i < n:
            while i < n and chars[i][0] == " ":
                i += 1
            if i >= n:
                break
            maxw = first_w if first else rest_w
            j = i
            last_space = -1
            last_hyphen = -1
            while j < n:
                if chars[j][0] == " ":
                    last_space = j
                elif chars[j][0] == "-":
                    last_hyphen = j + 1
                if _width(chars, i, j + 1, cache) > maxw + 0.05:
                    break
                j += 1
            if j >= n:
                lines.append(mk(i, n, True))
                break
            if last_space > i:
                cut = last_space
            elif last_hyphen > i:
                cut = last_hyphen
            else:
                cut = j if j > i else i + 1
            lines.append(mk(i, cut, False))
            i = cut
            first = False
        if not lines:
            lines.append(Line([], 0.0, True))
        lines[-1].is_last = True
        return lines


class ImageBlock(Block):
    def __init__(self, path: str, width_pt: float, px_w: int, px_h: int, *, space_before=6.0,
                 space_after=2.0, caption: Optional[Paragraph] = None, force_break=False):
        super().__init__("img")
        self.path = path
        self.width_pt = width_pt
        self.force_break = force_break
        self.space_before = space_before
        self.space_after = space_after
        self.caption = caption
        self.img_h = width_pt * px_h / px_w
        self.keep_together = True
        self.caption_h = 0.0

    def layout(self, width: float):
        ch = 0.0
        if self.caption is not None:
            self.caption.layout(width)
            self.caption_h = self.caption.height
            ch = self.caption_h
        self.height = self.space_before + self.img_h + self.space_after + ch


class CodeBlock(Block):
    """Листинг: каждая строка — отдельный абзац Courier New."""

    def __init__(self, lines: Sequence[str], *, size=9.5, space_before=0.0, space_after=0.0,
                 indent_left=0.0, force_break=False, keep_next=False, max_width: Optional[float] = None):
        super().__init__("code")
        if max_width:
            from .layout import FONTS as _F
            cw = _F.char_w("M", size, False, "courier")
            lim = int((max_width - indent_left) // cw)
            expanded = []
            for ln in lines:
                if len(ln) <= lim:
                    expanded.append(ln)
                else:
                    rest = ln
                    first = True
                    while len(rest) > lim:
                        cut = rest.rfind(" ", 0, lim + 1)
                        if cut <= 0:
                            cut = lim
                        expanded.append(rest[:cut])
                        rest = " " * 8 + rest[cut:].lstrip()
                        first = False
                    expanded.append(rest)
            lines = expanded
        self.text_lines = list(lines)
        self.size = size
        self.space_before = space_before
        self.space_after = space_after
        self.indent_left = indent_left
        self.force_break = force_break
        self.keep_next = keep_next
        self.line_h = round(size * 1.15, 3)
        self.height = space_before + len(self.text_lines) * self.line_h + space_after


class TableBlock(Block):
    def __init__(self, headers: Sequence[str], rows: Sequence[Sequence[str]], widths_pt: Sequence[float],
                 *, size=11.0, align_cells: Optional[Sequence[str]] = None, header_bold=True,
                 space_before=0.0, space_after=0.0, valign="center", border=True,
                 row_heights=None, no_borders_inside_h=None, underline_cells=None):
        super().__init__("table")
        self.headers = list(headers)
        self.rows = [list(r) for r in rows]
        self.widths = list(widths_pt)
        self.size = size
        self.ncols = len(self.headers)
        self.align_cells = list(align_cells) if align_cells else ["left"] * self.ncols
        self.header_bold = header_bold
        self.space_before = space_before
        self.space_after = space_after
        self.valign = valign
        self.border = border
        self.underline_cells = list(underline_cells) if underline_cells else None
        self.row_heights: List[float] = []
        self.header_h = 0.0
        self.cell_pad_x = 5.67   # 0.2 см
        self.cell_pad_y = 1.4

    def _row_h(self, cells: Sequence[str], bold=False, size=None):
        size = size or self.size
        lh = round(size * 1.15, 3)
        max_lines = 1
        for txt, w in zip(cells, self.widths):
            avail = w - 2 * self.cell_pad_x
            lines = wrap_chunks([Chunk(txt, bold=bold, size=size)], size, avail)
            max_lines = max(max_lines, len(lines))
        return max_lines * lh + 2 * self.cell_pad_y

    def layout(self, width: float):
        self.ncols = len(self.headers)
        if not any(str(h).strip() for h in self.headers):
            self.headers = []
            self.header_h = 0.0
        else:
            self.header_h = self._row_h(self.headers, bold=self.header_bold)
        self.row_heights = [self._row_h(r) for r in self.rows]
        self.height = self.space_before + self.header_h + sum(self.row_heights) + self.space_after
        self.keep_together = False


class Spacer(Block):
    def __init__(self, height_pt: float):
        super().__init__("spacer")
        self.height = height_pt
        self.keep_together = True


# ------------------------------------------------------------- разбивка ----

class PageLayout:
    def __init__(self, width: float, height: float, top: float = 0.0):
        self.width = width
        self.height = height          # высота полосы набора
        self.top = top
        self.blocks: List[Block] = []
        self.ops: List[tuple] = []    # (вид, блок, страница, y, индекс строки)
        self.record = False

    def add(self, b: Block):
        self.blocks.append(b)
        return b

    def flow(self, safety: float = 16.1, first_page: int = 3):
        """safety = одна строка основного текста: страховка от переноса строки в Word."""
        """Раскладка блоков по страницам. Возвращает номер последней страницы."""
        bottom = self.height - safety
        state = {"page": first_page, "y": 0.0}
        ops = []

        def newpage():
            state["page"] += 1
            state["y"] = 0.0

        def place_lines(b, lines, is_code):
            """Построчное размещение (абзац или листинг)."""
            n = len(lines)
            idx = 0
            first = True
            b.page_start = state["page"]
            b.y_start = state["y"]
            while idx < n:
                pad = b.space_before if first else 0.0
                avail = bottom - state["y"] - pad
                fit = int((avail + 0.01) // b.line_h)
                if fit < 1:
                    newpage()
                    first = True
                    if idx == 0:
                        b.page_start = state["page"]
                        b.y_start = 0.0
                    continue
                y0 = state["y"] + pad
                for k in range(min(fit, n - idx)):
                    ops.append(("line", b, state["page"], y0 + k * b.line_h, idx + k))
                if fit >= n - idx:
                    state["y"] = y0 + (n - idx) * b.line_h + b.space_after
                    idx = n
                else:
                    state["y"] = y0 + fit * b.line_h
                    idx += fit
                    if idx < n:
                        newpage()
                        first = False
            b.page_end = state["page"]

        for b in self.blocks:
            if b.force_break and state["y"] > 0.0:
                newpage()
            if b.height <= bottom - state["y"] + 0.01:
                b.page_start = b.page_end = state["page"]
                b.y_start = state["y"]
                ops.append(("block", b, state["page"], state["y"], 0))
                state["y"] += b.height
                continue
            if b.kind == "code":
                place_lines(b, b.text_lines, True)
                continue
            if b.kind == "p" and not b.keep_together and len(b.lines) > 1:
                place_lines(b, b.lines, False)
                continue
            if b.kind == "table" and b.height > 120.0:
                idx, n = 0, len(b.rows)
                first = True
                b.page_start = state["page"]
                b.y_start = state["y"]
                ok = True
                while idx < n:
                    head = b.header_h + (b.space_before if first else 0.0)
                    avail = bottom - state["y"]
                    if head > avail:
                        if first:
                            ok = False      # шапка не помещается — переносим таблицу
                            break
                        newpage()
                        first = False
                        continue
                    rows_fit, used = 0, head
                    while idx + rows_fit < n:
                        rh = b.row_heights[idx + rows_fit]
                        if used + rh > avail:
                            break
                        used += rh
                        rows_fit += 1
                    if rows_fit == 0:
                        newpage()
                        first = False
                        continue
                    ops.append(("table_head", b, state["page"], state["y"], idx))
                    yy = state["y"] + (b.space_before if first else 0.0) + b.header_h
                    for k in range(rows_fit):
                        ops.append(("table_row", b, state["page"], yy, idx + k))
                        yy += b.row_heights[idx + k]
                    state["y"] = yy
                    idx += rows_fit
                    if idx < n:
                        newpage()
                        first = False
                if ok and idx >= n:
                    b.page_end = state["page"]
                    state["y"] += b.space_after
                    continue
                # не поместилась — сброс и перенос целиком
                ops = [o for o in ops if o[1] is not b]
            newpage()
            b.page_start = b.page_end = state["page"]
            b.y_start = 0.0
            ops.append(("block", b, state["page"], 0.0, 0))
            state["y"] = b.height
        self.ops = ops
        return state["page"]

    def apply_keep_next(self) -> bool:
        """keep_next: заголовок/подпись не должны отрываться от следующего блока."""
        changed = False
        for i, b in enumerate(self.blocks[:-1]):
            if not b.keep_next or b.force_break:
                continue
            nxt = self.blocks[i + 1]
            if b.page_end == nxt.page_start:
                continue
            # блок большой (переносится построчно) — не трогаем
            if b.kind == "p" and b.page_end > b.page_start:
                continue
            b.force_break = True
            changed = True
        return changed

    def resolve(self, first_page: int = 3, max_iter: int = 30):
        for _ in range(max_iter):
            n = self.flow(first_page=first_page)
            if not self.apply_keep_next():
                return n
        return self.flow(first_page=first_page)
