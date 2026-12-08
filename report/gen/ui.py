# -*- coding: utf-8 -*-
"""Отрисовка реалистичных скриншотов интерфейса WPF-приложения (Material Design)."""
from __future__ import annotations

import math
import os
from typing import List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

PRIMARY = (25, 118, 210)
PRIMARY_DARK = (21, 101, 192)
ON_PRIMARY = (255, 255, 255)
SURFACE = (255, 255, 255)
PAPER = (250, 251, 253)
DIVIDER = (224, 224, 224)
TEXT = (33, 33, 33)
TEXT2 = (97, 97, 97)
TEXT3 = (158, 158, 158)
ERROR = (211, 47, 47)
SUCCESS = (76, 175, 80)
WARNING = (255, 152, 0)
INFO = (33, 150, 243)
GREY = (158, 158, 158)

STATUS_COLORS = {
    "Новая": (33, 150, 243),
    "В работе": (255, 152, 0),
    "Одобрена": (76, 175, 80),
    "Отклонена": (244, 67, 54),
    "Выполнена": (158, 158, 158),
}

_cache = {}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(
            os.path.join(FONT_DIR, "Roboto-Bold.ttf" if bold else "Roboto-Regular.ttf"), size
        )
    return _cache[key]


def tw(d, text, f) -> float:
    b = d.textbbox((0, 0), text, font=f)
    return b[2] - b[0]


class Canvas:
    def __init__(self, w: int, h: int, bg=PAPER, scale: int = 2):
        self.s = scale
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * scale, h * scale), bg)
        self.d = ImageDraw.Draw(self.img)

    # --- примитивы (координаты в «логических» пикселях) ---
    def rect(self, x, y, w, h, fill=None, outline=None, width=1, radius=0):
        s = self.s
        box = [x * s, y * s, (x + w) * s - 1, (y + h) * s - 1]
        wpx = max(1, int(round(width * s)))
        if radius:
            self.d.rounded_rectangle(box, radius=max(1, int(round(radius * s))), fill=fill,
                                     outline=outline, width=wpx)
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=wpx)

    def rrect(self, x, y, w, h, radius, fill=None, outline=None, width=1):
        self.rect(x, y, w, h, fill, outline, width, radius)

    def line(self, x1, y1, x2, y2, fill=DIVIDER, width=1):
        s = self.s
        self.d.line([x1 * s, y1 * s, x2 * s, y2 * s], fill=fill, width=max(1, int(round(width * s))))

    def ellipse(self, x, y, w, h, fill=None, outline=None, width=1):
        s = self.s
        self.d.ellipse([x * s, y * s, (x + w) * s - 1, (y + h) * s - 1], fill=fill, outline=outline,
                       width=max(1, int(round(width * s))))

    def poly(self, pts, fill=None, outline=None, width=1):
        s = self.s
        p = [(x * s, y * s) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline)
        if width > 1:
            self.d.line(p + [p[0]], fill=outline, width=max(1, int(round(width * s))))

    def text(self, x, y, text, size=14, bold=False, fill=TEXT, anchor="la"):
        self.d.text((x * self.s, y * self.s), text, font=font(size * self.s, bold), fill=fill, anchor=anchor)

    def text_w(self, text, size=14, bold=False) -> float:
        return tw(self.d, text, font(size * self.s, bold)) / self.s

    def save(self, path, final_scale=1.0):
        img = self.img
        if final_scale != 1.0:
            w = int(img.width * final_scale)
            h = int(img.height * final_scale)
            img = img.resize((w, h), Image.LANCZOS)
        img.save(path, dpi=(200, 200))
        return path

    # ---------------- иконки ----------------
    def icon(self, name, x, y, size=20, color=TEXT2, stroke=1.8):
        s = size / 20.0
        c = color
        sx = lambda v: x + v * s
        sy = lambda v: y + v * s
        if name == "factory":
            self.poly([(sx(2), sy(17)), (sx(2), sy(8)), (sx(7), sy(11)), (sx(7), sy(8)), (sx(12), sy(11)),
                       (sx(12), sy(6)), (sx(18), sy(9)), (sx(18), sy(17))], fill=c)
            self.rect(sx(9), sy(13), 2.2 * s, 4 * s, fill=ON_PRIMARY)
        elif name == "account":
            self.ellipse(sx(7), sy(4), 6 * s, 6 * s, fill=c)
            self.poly([(sx(4), sy(18)), (sx(4), sy(15)), (sx(7), sy(12.5)), (sx(13), sy(12.5)), (sx(16), sy(15)),
                       (sx(16), sy(18))], fill=c)
        elif name == "dashboard":
            self.rect(sx(3), sy(3), 6 * s, 6 * s, fill=c, radius=1)
            self.rect(sx(11), sy(3), 6 * s, 6 * s, fill=c, radius=1)
            self.rect(sx(3), sy(11), 6 * s, 6 * s, fill=c, radius=1)
            self.rect(sx(11), sy(11), 6 * s, 6 * s, fill=c, radius=1)
        elif name == "doc":
            self.rect(sx(4), sy(2.5), 12 * s, 15 * s, fill=None, outline=c, width=1.6 * s, radius=1)
            for i in range(3):
                self.line(sx(6.5), sy(7 + i * 3), sx(13.5), sy(7 + i * 3), fill=c, width=1.4 * s)
        elif name == "domain":
            self.poly([(sx(10), sy(2.5)), (sx(18), sy(6)), (sx(18), sy(17)), (sx(2), sy(17)), (sx(2), sy(6))],
                      outline=c, width=1.6 * s)
            for i in range(3):
                for j in range(2):
                    self.rect(sx(4.5 + j * 4.2), sy(8 + i * 3), 2.2 * s, 2 * s, fill=c)
        elif name == "barn":
            self.poly([(sx(10), sy(2.5)), (sx(18), sy(8)), (sx(18), sy(17.5)), (sx(2), sy(17.5)), (sx(2), sy(8))],
                      fill=c)
            self.rect(sx(8), sy(11), 4 * s, 6 * s, fill=ON_PRIMARY)
        elif name == "cog":
            self.ellipse(sx(6), sy(6), 8 * s, 8 * s, fill=None, outline=c, width=2.0 * s)
            for i in range(8):
                a = i * math.pi / 4
                x1 = sx(10) + math.cos(a) * 6.2 * s
                y1 = sy(10) + math.sin(a) * 6.2 * s
                x2 = sx(10) + math.cos(a) * 9.0 * s
                y2 = sy(10) + math.sin(a) * 9.0 * s
                self.line(x1, y1, x2, y2, fill=c, width=2.4 * s)
        elif name == "people":
            self.ellipse(sx(3), sy(6), 5 * s, 5 * s, fill=c)
            self.poly([(sx(1.5), sy(17)), (sx(1.5), sy(14.5)), (sx(3.5), sy(12.5)), (sx(7.5), sy(12.5)),
                       (sx(9.5), sy(14.5)), (sx(9.5), sy(17))], fill=c)
            self.ellipse(sx(11), sy(5), 5.5 * s, 5.5 * s, fill=c)
            self.poly([(sx(9.8), sy(17)), (sx(9.8), sy(14.2)), (sx(11.9), sy(12)), (sx(16.2), sy(12)),
                       (sx(18.2), sy(14.2)), (sx(18.2), sy(17))], fill=c)
        elif name == "chart":
            for i, hgt in enumerate((5, 9, 13)):
                self.rect(sx(3 + i * 5.5), sy(18 - hgt), 4 * s, hgt * s, fill=c, radius=0.6)
        elif name == "settings":
            self.ellipse(sx(6.5), sy(6.5), 7 * s, 7 * s, fill=None, outline=c, width=1.8 * s)
            self.ellipse(sx(9), sy(9), 2 * s, 2 * s, fill=c)
            for i in range(6):
                a = i * math.pi / 3
                self.line(sx(10) + math.cos(a) * 5.2 * s, sy(10) + math.sin(a) * 5.2 * s,
                          sx(10) + math.cos(a) * 8 * s, sy(10) + math.sin(a) * 8 * s, fill=c, width=2.2 * s)
        elif name == "plus":
            self.line(sx(10), sy(4), sx(10), sy(16), fill=c, width=2.2 * s)
            self.line(sx(4), sy(10), sx(16), sy(10), fill=c, width=2.2 * s)
        elif name == "pencil":
            self.poly([(sx(3), sy(17)), (sx(4), sy(12.5)), (sx(13.5), sy(3)), (sx(17), sy(6.5)), (sx(7.5), sy(16))],
                      fill=c)
        elif name == "delete":
            self.rect(sx(5), sy(6), 10 * s, 12 * s, fill=None, outline=c, width=1.6 * s, radius=1)
            self.line(sx(3.5), sy(5), sx(16.5), sy(5), fill=c, width=2 * s)
            self.rect(sx(8), sy(2.5), 4 * s, 2 * s, fill=c)
            for i in range(2):
                self.line(sx(8.6 + i * 3), sy(9), sx(8.6 + i * 3), sy(15), fill=c, width=1.4 * s)
        elif name == "swap":
            self.line(sx(4), sy(7), sx(16), sy(7), fill=c, width=2 * s)
            self.poly([(sx(13), sy(4)), (sx(16.5), sy(7)), (sx(13), sy(10))], fill=c)
            self.line(sx(16), sy(14), sx(4), sy(14), fill=c, width=2 * s)
            self.poly([(sx(7), sy(11)), (sx(3.5), sy(14)), (sx(7), sy(17))], fill=c)
        elif name == "word":
            self.rect(sx(3), sy(2.5), 14 * s, 15 * s, fill=c, radius=1.5)
            self.text(sx(6.2), sy(5.2), "W", size=int(9 * s), bold=True, fill=ON_PRIMARY)
        elif name == "excel":
            self.rect(sx(3), sy(2.5), 14 * s, 15 * s, fill=c, radius=1.5)
            self.text(sx(6.2), sy(5.2), "X", size=int(9 * s), bold=True, fill=ON_PRIMARY)
        elif name == "printer":
            self.rect(sx(4), sy(8), 12 * s, 6 * s, fill=c, radius=1)
            self.rect(sx(6), sy(3), 8 * s, 5 * s, fill=None, outline=c, width=1.6 * s)
            self.rect(sx(6.5), sy(13), 7 * s, 4.5 * s, fill=ON_PRIMARY, outline=c, width=1.2 * s)
        elif name == "clip":
            self.ellipse(sx(9.5), sy(4), 5 * s, 12 * s, fill=None, outline=c, width=1.6 * s)
            self.ellipse(sx(9.5), sy(8), 5 * s, 10 * s, fill=ON_PRIMARY, outline=None)
            self.line(sx(9.5), sy(4), sx(9.5), sy(14), fill=c, width=1.6 * s)
        elif name == "history":
            self.ellipse(sx(3), sy(3), 14 * s, 14 * s, fill=None, outline=c, width=1.8 * s)
            self.line(sx(10), sy(10), sx(10), sy(5.5), fill=c, width=1.8 * s)
            self.line(sx(10), sy(10), sx(13.4), sy(11.6), fill=c, width=1.8 * s)
        elif name == "search":
            self.ellipse(sx(4), sy(4), 9 * s, 9 * s, fill=None, outline=c, width=1.8 * s)
            self.line(sx(12.4), sy(12.4), sx(17), sy(17), fill=c, width=2 * s)
        elif name == "calendar":
            self.rect(sx(3), sy(4.5), 14 * s, 13 * s, fill=None, outline=c, width=1.6 * s, radius=1)
            self.line(sx(3), sy(8.5), sx(17), sy(8.5), fill=c, width=1.6 * s)
            self.rect(sx(6), sy(2.5), 1.6 * s, 3 * s, fill=c)
            self.rect(sx(12.4), sy(2.5), 1.6 * s, 3 * s, fill=c)
        elif name == "user":
            self.ellipse(sx(6.5), sy(3), 7 * s, 7 * s, fill=None, outline=c, width=1.8 * s)
            self.ellipse(sx(4.5), sy(11.5), 11 * s, 9 * s, fill=None, outline=c, width=1.8 * s)
        elif name == "lock":
            self.rect(sx(4.5), sy(9), 11 * s, 8 * s, fill=None, outline=c, width=1.6 * s, radius=1)
            self.ellipse(sx(6.6), sy(2.6), 6.8 * s, 9 * s, fill=None, outline=c, width=1.6 * s)
        elif name == "db":
            self.ellipse(sx(3.5), sy(2.5), 13 * s, 4.5 * s, fill=None, outline=c, width=1.6 * s)
            self.line(sx(3.5), sy(4.7), sx(3.5), sy(15), fill=c, width=1.6 * s)
            self.line(sx(16.5), sy(4.7), sx(16.5), sy(15), fill=c, width=1.6 * s)
            self.ellipse(sx(3.5), sy(13), 13 * s, 4.5 * s, fill=None, outline=c, width=1.6 * s)
        elif name == "check":
            self.line(sx(4), sy(10.5), sx(8.5), sy(15), fill=c, width=2.4 * s)
            self.line(sx(8.5), sy(15), sx(16.5), sy(5), fill=c, width=2.4 * s)
        elif name == "close":
            self.line(sx(5), sy(5), sx(15), sy(15), fill=c, width=2.2 * s)
            self.line(sx(15), sy(5), sx(5), sy(15), fill=c, width=2.2 * s)
        elif name == "warning":
            self.poly([(sx(10), sy(2.5)), (sx(18.5), sy(17.5)), (sx(1.5), sy(17.5))], fill=c)
            self.line(sx(10), sy(8), sx(10), sy(12.5), fill=ON_PRIMARY, width=2 * s)
            self.ellipse(sx(9), sy(14), 2 * s, 2 * s, fill=ON_PRIMARY)
        elif name == "info":
            self.ellipse(sx(2), sy(2), 16 * s, 16 * s, fill=c)
            self.rect(sx(9.1), sy(8.2), 1.8 * s, 7 * s, fill=ON_PRIMARY)
            self.ellipse(sx(9.1), sy(4.9), 1.9 * s, 1.9 * s, fill=ON_PRIMARY)
        elif name == "save":
            self.rect(sx(3), sy(3), 14 * s, 14 * s, fill=None, outline=c, width=1.8 * s, radius=1)
            self.rect(sx(6), sy(3), 8 * s, 5 * s, fill=c)
            self.rect(sx(6), sy(11), 8 * s, 6 * s, fill=c)
        elif name == "gear_outline":
            self.icon("settings", x, y, size, c, stroke)
        elif name == "menu":
            for i in range(3):
                self.line(sx(3), sy(5 + i * 5), sx(17), sy(5 + i * 5), fill=c, width=2 * s)
        elif name == "filter":
            self.poly([(sx(3), sy(4)), (sx(17), sy(4)), (sx(11.5), sy(10.5)), (sx(11.5), sy(16)), (sx(8.5), sy(14)),
                       (sx(8.5), sy(10.5))], fill=c)
        elif name == "refresh":
            self.ellipse(sx(3.5), sy(3.5), 13 * s, 13 * s, fill=None, outline=c, width=1.8 * s)
            self.poly([(sx(16.5), sy(2.2)), (sx(16.5), sy(7.4)), (sx(12), sy(7.4))], fill=c)


# ------------------------------------------------------------------ окна ----

def window(c: Canvas, x, y, w, h, title, icon="factory", active=True, footer=True):
    # тень
    for i in range(10, 0, -1):
        a = 0.05 * (11 - i) / 10
        c.rrect(x - i, y - i + 2, w + 2 * i, h + 2 * i, 10 + i,
                fill=(210, 214, 220) if False else None)
    c.rrect(x + 2, y + 4, w, h, 9, fill=(226, 229, 234))
    c.rrect(x, y, w, h, 9, fill=(243, 244, 247), outline=(200, 204, 210), width=1)
    # заголовок окна
    c.rrect(x, y, w, 32, 9, fill=(243, 244, 247))
    c.rect(x, y + 22, w, 10, fill=(243, 244, 247))
    c.line(x, y + 32, x + w, y + 32, fill=(222, 224, 228))
    c.icon(icon, x + 10, y + 8, 15, PRIMARY)
    c.text(x + 32, y + 9, title, 11.5, False, (60, 64, 72))
    # кнопки
    bx = x + w - 108
    for i, kind in enumerate(["min", "max", "close"]):
        cxx = bx + i * 36
        if kind == "close":
            c.rect(cxx, y + 1, 34, 30, fill=(232, 17, 35) if active else (243, 244, 247))
            cx, cy = cxx + 17, y + 16
            c.line(cx - 5, cy - 5, cx + 5, cy + 5, fill=ON_PRIMARY, width=1.4)
            c.line(cx + 5, cy - 5, cx - 5, cy + 5, fill=ON_PRIMARY, width=1.4)
        elif kind == "min":
            c.line(cxx + 11, y + 16, cxx + 21, y + 16, fill=(60, 64, 72), width=1.2)
        else:
            c.rect(cxx + 11, y + 11, 10, 9, fill=None, outline=(60, 64, 72), width=1.1)
    return x, y + 32


def card(c: Canvas, x, y, w, h, radius=10, fill=SURFACE, border=None):
    c.rrect(x, y - 1, w, h, radius, fill=(232, 235, 240))
    c.rrect(x, y, w, h, radius, fill=fill, outline=border or (238, 240, 243), width=1)


def button(c: Canvas, x, y, w, h, text, style="filled", icon=None, color=PRIMARY, size=12.5, enabled=True):
    if style == "filled":
        fill = color if enabled else (224, 224, 224)
        col = ON_PRIMARY if enabled else TEXT3
        c.rrect(x, y + 1, w, h, 5, fill=(210, 216, 224))
        c.rrect(x, y, w, h, 5, fill=fill)
    elif style == "outlined":
        c.rrect(x, y, w, h, 5, fill=SURFACE, outline=(200, 205, 212), width=1)
        col = color if enabled else TEXT3
    else:
        col = color
    iw = 0
    if icon:
        iw = 15
        c.icon(icon, x + 11, y + (h - 15) / 2, 15, col)
    tw_ = c.text_w(text, size)
    total = tw_ + (iw + 5 if icon else 0)
    start = x + (w - total) / 2
    if icon:
        start += iw + 5
    c.text(start, y + h / 2 - size * 0.62, text, size, style == "filled", col)


def field(c: Canvas, x, y, w, h, label, value=None, *, error=None, focused=False, icon=None,
          helper=None, readonly=False, required=False, size=13, floating=True):
    border = ERROR if error else (PRIMARY if focused else (188, 192, 198))
    c.rrect(x, y, w, h, 4, fill=(250, 250, 251) if readonly else SURFACE,
            outline=border, width=1.6 if (error or focused) else 1)
    if floating and (label or value) and value is not None:
        lw = c.text_w(label, 10.5)
        c.rect(x + 10, y - 6, lw + 8, 12, fill=bg_of(c, x + 10, y - 6))
        c.text(x + 14, y - 6, label, 10.5, False, ERROR if error else (PRIMARY if focused else TEXT2))
        c.text(x + 14, y + h / 2 - size * 0.62, value, size, False, TEXT if not readonly else TEXT2)
    else:
        if value is None or value == "":
            c.text(x + 14, y + h / 2 - size * 0.62, label, size, False, TEXT3)
        else:
            c.text(x + 14, y + 6, label, 10.5, False, ERROR if error else TEXT2)
            c.text(x + 14, y + h / 2 - size * 0.45, value, size, False, TEXT)
    if icon:
        c.icon(icon, x + w - h + 8, y + (h - 16) / 2, 16, TEXT2)
    if error:
        c.text(x + 14, y + h + 3, error, 10.5, False, ERROR)
    elif helper:
        c.text(x + 14, y + h + 3, helper, 10.5, False, TEXT2)


def bg_of(c: Canvas, x, y):
    """Цвет фона страницы под элементом (для «плавающих» подписей)."""
    return c.img.getpixel((int(x * c.s), int(y * c.s)))


def combo(c: Canvas, x, y, w, h, label, value=None, focused=False, size=13):
    border = PRIMARY if focused else (188, 192, 198)
    c.rrect(x, y, w, h, 4, fill=SURFACE, outline=border, width=1.6 if focused else 1)
    if value:
        lw = c.text_w(label, 10.5)
        c.rect(x + 10, y - 6, lw + 8, 12, fill=bg_of(c, x + 10, y - 6))
        c.text(x + 14, y - 6, label, 10.5, False, PRIMARY if focused else TEXT2)
        c.text(x + 14, y + h / 2 - size * 0.62, value, size, False, TEXT)
    else:
        c.text(x + 14, y + h / 2 - size * 0.62, label, size, False, TEXT3)
    cx, cy = x + w - 18, y + h / 2
    c.poly([(cx - 5, cy - 2), (cx + 5, cy - 2), (cx, cy + 4)], fill=TEXT2)


def checkbox(c: Canvas, x, y, checked, label, size=13, color=PRIMARY):
    c.rrect(x, y, 16, 16, 3, fill=color if checked else SURFACE, outline=color if checked else TEXT3, width=1.4)
    if checked:
        c.line(x + 4, y + 8, x + 7, y + 11.5, fill=ON_PRIMARY, width=2)
        c.line(x + 7, y + 11.5, x + 12, y + 4.5, fill=ON_PRIMARY, width=2)
    c.text(x + 24, y + 1, label, size, False, TEXT)


def switch(c: Canvas, x, y, on: bool, w=38, h=18):
    c.rrect(x, y, w, h, h / 2, fill=PRIMARY if on else (190, 195, 202))
    c.ellipse(x + (w - h + 2) if on else x + 2, y + 1, h - 2, h - 2, fill=ON_PRIMARY)


def status_chip(c: Canvas, x, y, status, scale=1.0):
    col = STATUS_COLORS.get(status, GREY)
    w = c.text_w(status, 11.5) + 18
    c.rrect(x, y, w, 21, 10.5, fill=col)
    c.text(x + 9, y + 4.5, status, 11.5, True, ON_PRIMARY)


def data_grid(c: Canvas, x, y, w, h, cols, rows, *, selected=None, row_h=30, header_h=34,
              font_size=12, status_col=None, zebra=True, id_col=True, align_center=None):
    """cols: [(header, width_pt)]; rows: list[list[str]]"""
    c.rect(x, y, w, h, fill=SURFACE, outline=(230, 232, 236))
    c.rect(x, y, w, header_h, fill=(247, 248, 250))
    c.line(x, y + header_h, x + w, y + header_h, fill=(216, 219, 224))
    cx = x
    for i, (hdr, cw) in enumerate(cols):
        c.text(cx + 9, y + header_h / 2 - font_size * 0.62, hdr, font_size - 0.5, True, (66, 70, 78))
        cx += cw
        if i < len(cols) - 1:
            c.line(cx, y + 8, cx, y + header_h - 8, fill=(230, 232, 236))
    cy = y + header_h
    for ri, row in enumerate(rows):
        if cy + row_h > y + h:
            break
        if selected is not None and ri == selected:
            c.rect(x, cy, w, row_h, fill=(227, 240, 253))
        elif zebra and ri % 2 == 1:
            c.rect(x, cy, w, row_h, fill=(251, 252, 253))
        c.line(x, cy + row_h, x + w, cy + row_h, fill=(238, 240, 243))
        cx = x
        for ci, (hdr, cw) in enumerate(cols):
            val = row[ci] if ci < len(row) else ""
            if status_col is not None and ci == status_col:
                status_chip(c, cx + 8, cy + (row_h - 21) / 2, val, 0.9)
            else:
                if align_center and ci in align_center:
                    c.text(cx + cw / 2 - c.text_w(val, font_size) / 2, cy + row_h / 2 - font_size * 0.62,
                           val, font_size, False, TEXT)
                else:
                    c.text(cx + 9, cy + row_h / 2 - font_size * 0.62, val, font_size, False, TEXT)
            cx += cw
        cy += row_h
    # пустые строки
    while cy < y + h - row_h:
        cy += row_h
        c.line(x, cy, x + w, cy, fill=(242, 244, 246))


def message_box(c_bg: Image.Image, parent_rect, title, text, kind="error", button_text="OK",
                extra_button=None, scale=2):
    """Классическое модальное окно Windows поверх затемнённого родителя."""
    pw, ph = parent_rect
    overlay = c_bg.copy()
    dark = Image.new("RGB", overlay.size, (0, 0, 0))
    overlay = Image.blend(overlay, dark, 0.18)
    c = Canvas(pw, ph, bg=(0, 0, 0), scale=scale)
    c.img = overlay
    c.d = ImageDraw.Draw(c.img)
    size = 13

    # перенос строк по ширине
    max_text_w = 430
    lines = []
    for para in text.split("\n"):
        cur = ""
        for wd in para.split(" "):
            probe = (cur + " " + wd).strip()
            if c.text_w(probe, size) > max_text_w and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = probe
        lines.append(cur)

    wtext = max(c.text_w(l, size) for l in lines)
    w = max(430, wtext + 112)
    h = 118 + len(lines) * 21
    x = (pw - w) / 2
    y = (ph - h) / 2.4
    c.rrect(x + 3, y + 5, w, h, 6, fill=(120, 124, 130))
    c.rrect(x, y, w, h, 6, fill=(247, 248, 250), outline=(190, 195, 202))
    c.rect(x, y + 8, w, 24, fill=(247, 248, 250))
    c.text(x + 18, y + 11, title, 12, True, (40, 44, 50))
    c.line(x + 15, y + 33, x + 118, y + 33, fill=(25, 118, 210), width=2)
    c.line(x + w - 24, y + 13, x + w - 14, y + 23, fill=(90, 94, 100), width=1.4)
    c.line(x + w - 14, y + 13, x + w - 24, y + 23, fill=(90, 94, 100), width=1.4)
    ic = {"error": (211, 47, 47, "close"), "warning": (255, 152, 0, "warning"),
          "info": (33, 150, 243, "info"), "success": (76, 175, 80, "check")}[kind]
    c.ellipse(x + 22, y + 54, 40, 40, fill=ic[0])
    c.icon(ic[3], x + 31, y + 63, 22, ON_PRIMARY, stroke=2.4)
    ty = y + 52 + (max(0, (len(lines) - 1)) * 0)
    for l in lines:
        c.text(x + 78, ty, l, size, False, (35, 39, 45))
        ty += 21
    bw = 96 if not extra_button else 108
    bx = x + w - bw - 18
    if extra_button:
        button(c, bx - 118, y + h - 46, 108, 32, extra_button, "outlined", size=12)
    button(c, bx, y + h - 46, bw, 32, button_text, "filled", size=12)
    return c


def app_shell(w=1500, h=900, title='ОАО "Гомсельмаш" — Гарантийное обслуживание',
              user="Иванов Иван Иванович", role="Администратор", menu_selected="dashboard",
              in_work=3):
    """Каркас главного окна: заголовок, меню, статус-бар. Возвращает (canvas, область контента)."""
    c = Canvas(w, h, bg=(250, 251, 253), scale=2)
    # заголовок окна
    c.rect(0, 0, w, 31, fill=(240, 242, 245))
    c.icon("factory", 10, 8, 15, PRIMARY)
    c.text(32, 9, title, 11.5, False, (60, 64, 72))
    c.rect(w - 34, 0, 34, 30, fill=(232, 17, 35))
    c.line(w - 23, 11, w - 13, 21, fill=ON_PRIMARY, width=1.4)
    c.line(w - 13, 11, w - 23, 21, fill=ON_PRIMARY, width=1.4)
    c.line(w - 72, 15, w - 62, 15, fill=(60, 64, 72), width=1.2)
    c.rect(w - 107, 10, 10, 9, fill=None, outline=(60, 64, 72), width=1.1)
    # верхняя панель приложения
    c.rect(0, 31, w, 62, fill=PRIMARY)
    c.icon("factory", 20, 50, 26, ON_PRIMARY)
    c.text(58, 51, 'ОАО "Гомсельмаш" — Гарантийное обслуживание', 19, True, ON_PRIMARY)
    # пользователь
    c.icon("account", w - 430, 52, 21, ON_PRIMARY)
    c.text(w - 402, 53, user, 13.5, False, ON_PRIMARY)
    rw = c.text_w(role, 11) + 20
    c.rrect(w - 402 + c.text_w(user, 13.5) + 12, 51, rw, 22, 4, fill=(84, 157, 224))
    c.text(w - 402 + c.text_w(user, 13.5) + 12 + 10, 56, role, 11, False, ON_PRIMARY)
    c.rrect(w - 136, 48, 76, 30, 4, fill=None, outline=(196, 219, 244), width=1)
    c.text(w - 136 + 38 - c.text_w("Выйти", 12.5) / 2, 57, "Выйти", 12.5, False, ON_PRIMARY)
    # меню
    mw = 260
    c.rect(0, 93, mw, h - 93, fill=SURFACE)
    c.line(mw, 93, mw, h, fill=DIVIDER)
    y = 110
    c.text(20, y, "МЕНЮ", 11, True, (140, 146, 154))
    y += 26
    items = [("dashboard", "Дашборд", "dashboard"), ("requests", "Заявки", "doc")]
    for key, label, ic in items:
        _menu_item(c, key, label, ic, y, menu_selected, mw)
        y += 44
    y += 10
    c.text(20, y, "СПРАВОЧНИКИ", 11, True, (140, 146, 154))
    y += 26
    for key, label, ic in [("companies", "Компании", "domain"), ("farms", "Хозяйства", "barn"),
                           ("details", "Детали АСЕ", "cog"), ("employees", "Сотрудники РИО", "people")]:
        _menu_item(c, key, label, ic, y, menu_selected, mw, hh=42)
        y += 42
    y += 10
    for key, label, ic in [("users", "Пользователи", "people"), ("reports", "Отчёты", "chart"),
                           ("settings", "Настройки", "settings")]:
        _menu_item(c, key, label, ic, y, menu_selected, mw, hh=44)
        y += 44
    # статус-бар
    c.line(0, h - 34, w, h - 34, fill=DIVIDER)
    c.rect(0, h - 33, w, 33, fill=(246, 247, 249))
    c.text(20, h - 24, "07.12.2026 14:32:18", 12, False, TEXT2)
    c.text(w - 190, h - 24, "Заявок в работе:", 12, False, TEXT2)
    c.text(w - 62, h - 24, str(in_work), 12, True, TEXT)
    return c, (mw + 1, 93, w - mw - 1, h - 93 - 33)


def _menu_item(c, key, label, ic, y, selected, mw, hh=44):
    if key == selected:
        c.rrect(6, y, mw - 12, hh, 6, fill=(232, 240, 254))
        c.rect(6, y, 3, hh, fill=PRIMARY)
        col = PRIMARY
        bold = True
    else:
        col = (70, 76, 84)
        bold = False
    c.icon(ic, 24, y + hh / 2 - 10, 20, col)
    c.text(54, y + hh / 2 - 8.5, label, 13.5, bold, col)
