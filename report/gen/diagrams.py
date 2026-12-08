# -*- coding: utf-8 -*-
"""Диаграммы: IDEF0, ER, оргструктура, листинги кода, экраны Windows."""
from __future__ import annotations

import os
from typing import List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from lib.layout import FONTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "fig")
FONT_DIR = os.path.join(ROOT, "fonts")

for f in ("TNR-Regular.ttf", "TNR-Bold.ttf"):
    font_manager.fontManager.addfont(os.path.join(FONT_DIR, f))
plt.rcParams["font.family"] = "Tinos"
plt.rcParams["font.size"] = 9

BLACK = "#000000"
GREY = "#5a5a5a"
LIGHT = "#f2f3f5"


class Diagram:
    """Полотно в пунктах (1 ед. = 1 pt)."""

    def __init__(self, w: float, h: float, dpi: int = 220, scale: float = 1.0):
        self.w, self.h = w, h
        self.fig = plt.figure(figsize=(w / 72, h / 72), dpi=dpi)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(h, 0)
        self.ax.axis("off")
        self.fig.patch.set_facecolor("white")

    # --- текст с точным измерением ---
    def tw(self, text, size=9, bold=False):
        return FONTS.text_w(text, size, bold)

    def text(self, x, y, text, size=9, bold=False, ha="left", va="center", color=BLACK, style=None,
             lh=None, weight=None):
        self.ax.text(x, y, text, fontsize=size, ha=ha, va=va, color=color,
                     fontweight="bold" if bold else "normal",
                     fontstyle=style or "normal", linespacing=1.15, zorder=5)

    def mtext(self, x, y, lines, size=9, bold=False, ha="center", va="center", color=BLACK, lh=1.22):
        if isinstance(lines, str):
            lines = lines.split("\n")
        step = size * lh
        total = step * len(lines)
        if va == "center":
            y0 = y - total / 2 + step / 2
        elif va == "top":
            y0 = y + step / 2
        else:
            y0 = y - total + step / 2
        for i, ln in enumerate(lines):
            self.ax.text(x, y0 + i * step, ln, fontsize=size, ha=ha, va="center", color=color,
                         fontweight="bold" if bold else "normal", zorder=5)
        return total

    def box(self, x, y, w, h, text="", *, size=9, bold=False, fill="white", edge=BLACK, lw=0.9,
            radius=0.0, align="center", lines=None, pad=4, color=BLACK, dashed=False):
        boxstyle = f"round,pad=0,rounding_size={radius}" if radius else "square,pad=0"
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=boxstyle, fc=fill, ec=edge,
                                         lw=lw, zorder=3,
                                         linestyle="--" if dashed else "-"))
        if lines is None and text:
            lines = text.split("\n")
        if lines:
            if align == "center":
                self.mtext(x + w / 2, y + h / 2, lines, size=size, bold=bold, color=color)
            else:
                step = size * 1.22
                y0 = y + pad + size * 0.75
                for i, ln in enumerate(lines):
                    self.ax.text(x + pad + 2, y0 + i * step, ln, fontsize=size, ha="left",
                                 va="center", color=color, fontweight="bold" if bold else "normal",
                                 zorder=5)

    def arrow(self, x1, y1, x2, y2, *, lw=0.9, color=BLACK, style="-|>", ms=7, dashed=False,
              rad=0.0, shrink=2):
        self.ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                          mutation_scale=ms, lw=lw, color=color, zorder=4,
                                          shrinkA=shrink, shrinkB=shrink, linestyle="--" if dashed else "-",
                                          connectionstyle=f"arc3,rad={rad}"))

    def line(self, x1, y1, x2, y2, lw=0.9, color=BLACK, dashed=False):
        self.ax.plot([x1, x2], [y1, y2], color=color, lw=lw, zorder=4,
                     linestyle="--" if dashed else "-", solid_capstyle="butt")

    def save(self, name, trim=True, margin=6.0):
        p = os.path.join(FIG, name)
        self.fig.savefig(p, dpi=self.fig.dpi, facecolor="white")
        plt.close(self.fig)
        if trim:
            from PIL import Image, ImageChops
            im = Image.open(p).convert("RGB")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            diff = ImageChops.difference(im, bg)
            bbox = diff.getbbox()
            if bbox:
                w, h = im.size
                px = margin * self.fig.dpi / 72.0
                x0 = max(0, bbox[0] - px)
                y0 = max(0, bbox[1] - px)
                x1 = min(w, bbox[2] + px)
                y1 = min(h, bbox[3] + px)
                im.crop((int(x0), int(y0), int(x1), int(y1))).save(p)
        return p


# --------------------------------------------------------------- 2.1 ------

def fig_2_1():
    Wf, Hf = 960, 380
    d = Diagram(Wf, Hf)
    d.text(Wf / 2, 16, "Информационные потоки гарантийного обслуживания в ОАО «Гомсельмаш»",
           size=9.6, bold=True, ha="center")
    LH = 180          # левая колонка
    CW = 200          # центр
    RH = 150          # правая колонка
    col_l, col_c, col_r = 20, 250, 500
    # центр
    cy, ch = 96, 200
    d.ax.add_patch(Rectangle((col_c, cy), CW, ch, fc="#ffffff", ec=BLACK, lw=1.3, zorder=3))
    d.mtext(col_c + CW / 2, cy + 56,
            ["Управление технического", "и сервисного обслуживания", "продукции (УТиСОП)"],
            size=8.6, bold=True)
    d.mtext(col_c + CW / 2, cy + 138,
            ["· регистрация заявок", "· контроль сроков устранения", "· учёт и отчётность"],
            size=7.9)
    # левые блоки
    left = [(78, ["Хозяйства-потребители", "техники", "(заявки, рекламации)"]),
            (170, ["Дилерские и сервисные", "центры (акты осмотра,", "предписания)"]),
            (262, ["Склад запасных частей,", "детали АСЕ", "(наличие, движение)"])]
    for y, lines in left:
        d.box(col_l, y, LH, 62, lines=lines, size=7.9, fill="#eef4fb", radius=3)
    # правые блоки
    right = [(78, ["Руководство", "предприятия", "(отчёты, сводки)"]),
             (170, ["РИО и выездные бригады", "(наряд на устранение,", "лист согласования)"]),
             (262, ["Отдел продаж,", "бухгалтерия", "(акты, рекламации)"])]
    for y, lines in right:
        d.box(col_r, y, RH, 62, lines=lines, size=7.9, fill="#eef6ee", radius=3)
    # входные стрелки и подписи
    labels_in = ["заявка", "акт осмотра", "запрос"]
    for (y, _), lab in zip(left, labels_in):
        d.arrow(col_l + LH + 2, y + 31, col_c - 2, y + 31)
        d.text((col_l + LH + col_c) / 2, y + 21, lab, size=7.4, ha="center")
    labels_out = ["отчёт", "наряд", "акт"]
    for (y, _), lab in zip(right, labels_out):
        d.arrow(col_c + CW + 2, y + 31, col_r - 2, y + 31)
        d.text((col_c + CW + col_r) / 2, y + 21, lab, size=7.4, ha="center")
    # управление (сверху)
    d.arrow(col_c + CW / 2, 46, col_c + CW / 2, cy - 2)
    d.text(col_c + CW / 2, 30, "Положение о гарантийном обслуживании, СТБ ISO 9001,", size=7.6, ha="center")
    d.text(col_c + CW / 2, 40, "регламенты предприятия", size=7.6, ha="center")
    # механизм (снизу)
    d.arrow(col_c + CW / 2, 360, col_c + CW / 2, cy + ch + 2)
    d.text(col_c + CW / 2, 372, "Оператор АИС, инженер РИО, администратор БД, ПЭВМ",
           size=7.6, ha="center")
    # обратная связь справа
    d.arrow(col_r + RH + 14, 294, col_r + RH + 14, 140, dashed=True)
    d.line(col_r + RH + 14, 140, col_r + RH + 2, 140, dashed=True)
    d.line(col_r + RH + 14, 294, col_r + RH + 2, 294, dashed=True)
    d.text(col_r + RH + 22, 196, "обратная связь:", size=7.2, ha="left")
    d.text(col_r + RH + 22, 206, "согласование", size=7.2, ha="left")
    d.text(col_r + RH + 22, 216, "и корректировка", size=7.2, ha="left")
    return d.save("f2_1.png")


# --------------------------------------------------------------- 4.1 ------

def _idef0_box(d: Diagram, x, y, w, h, num, title, size=8.5):
    d.ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=BLACK, lw=1.1, zorder=3))
    d.mtext(x + w / 2, y + h / 2, title.split("\n"), size=size, bold=True)
    d.text(x + 3, y + h - 6, str(num), size=7.5, bold=True)


def fig_4_1():
    Wf, Hf = 900, 430
    d = Diagram(Wf, Hf)
    x, y, w, h = 340, 150, 200, 110
    d.ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=BLACK, lw=1.3, zorder=3))
    d.mtext(x + w / 2, y + h / 2, ["АИС гарантийного", "обслуживания", "техники ОАО «Гомсельмаш»"],
            size=9, bold=True)
    d.text(x + 5, y + h - 11, "0", size=8, bold=True)
    # входы
    inputs = [("Заявки хозяйств-потребителей", 168), ("Акты осмотра дилерских центров", 205),
              ("Данные о деталях АСЕ, сотрудниках РИО", 242)]
    for text, yy in inputs:
        d.arrow(20, yy, x - 3, yy)
        d.text(22, yy - 9, text, size=7.8)
    # выходы
    outs = [("Отчёт о заявках", 168), ("Акт устранения неисправности", 205),
            ("Статистика по статусам заявок", 242)]
    for text, yy in outs:
        d.arrow(x + w + 3, yy, 700, yy)
        d.text(706, yy - 9, text, size=7.8)
    # управление
    d.arrow(x + w / 2, 84, x + w / 2, y - 3)
    d.text(x + w / 2, 56, "Законодательство Республики Беларусь, СТБ ISO 9001,", size=7.8, ha="center")
    d.text(x + w / 2, 67, "стандарты предприятия, должностные инструкции", size=7.8, ha="center")
    # механизм
    d.arrow(x + w / 2, 400, x + w / 2, y + h + 3)
    d.text(x + w / 2, 414, "Оператор АИС, инженер РИО, администратор БД, ПЭВМ", size=7.8, ha="center")
    return d.save("f4_1.png")


def fig_4_2():
    Wf, Hf = 900, 600
    d = Diagram(Wf, Hf)
    d.text(Wf / 2, 16, "Декомпозиция функциональной модели АИС (диаграмма A0)", size=9.6,
           bold=True, ha="center")
    bx, bw, bh = 330, 220, 58
    ys = [92, 168, 244, 320, 396]
    titles = [("1", "Регистрация и проверка заявки"),
              ("2", "Проверка условий гарантии"),
              ("3", "Формирование наряда РИО"),
              ("4", "Устранение неисправности"),
              ("5", "Закрытие заявки, отчётность")]
    for i, (num, t) in enumerate(titles):
        d.ax.add_patch(Rectangle((bx, ys[i]), bw, bh, fc="white", ec=BLACK, lw=1.2, zorder=3))
        d.mtext(bx + bw / 2, ys[i] + bh / 2, [t], size=8.4, bold=True)
        d.text(bx + 5, ys[i] + bh - 11, num, size=8, bold=True)
    inputs = [("Заявка хозяйства, данные", "о детали АСЕ", 121),
              ("Условия гарантии,", "наработка техники", 197),
              ("Данные о сотрудниках РИО,", "запасных частях", 273),
              ("Наряд РИО, акт осмотра", "", 349),
              ("Акт устранения,", "заключение инженера", 425)]
    for l1, l2, y in inputs:
        d.arrow(200, y, bx - 3, y)
        if l2:
            d.text(196, y - 15, l1, size=7.4, ha="right")
            d.text(196, y - 5, l2, size=7.4, ha="right")
        else:
            d.text(196, y - 10, l1, size=7.4, ha="right")
    outputs = ["Запись в БД Requests", "Решение о гарантии", "Наряд, лист согласования",
               "Акт устранения", "Отчёты, запись в историю"]
    for label, y in zip(outputs, [121, 197, 273, 349, 425]):
        d.arrow(bx + bw + 3, y, 620, y)
        d.text(626, y - 6, label, size=7.4, ha="left")
    for i in range(4):
        x = bx + bw - 54
        d.arrow(x, ys[i] + bh + 1, x, ys[i + 1] - 1, ms=6)
        d.text(x + 5, (ys[i] + bh + ys[i + 1]) / 2, "заявка", size=6.6, color=GREY)
    d.arrow(bx + 40, 62, bx + 40, ys[0] - 2)
    d.text(bx - 6, 44, "Правила гарантийной политики, СТБ ISO 9001, регламенты предприятия",
           size=7.6)
    d.arrow(bx + 40, 572, bx + 40, ys[-1] + bh + 2)
    d.text(bx - 6, 588, "Информационная система, оператор, инженер РИО, администратор БД",
           size=7.6)
    d.text(bx + bw + 150, 500, "Управление и механизмы, показанные для блоков 1 и 5,\n"
                              "действуют для всех блоков (методология IDEF0)",
           size=7.0, ha="center", color=GREY)
    return d.save("f4_2.png")


# --------------------------------------------------------------- 4.3 ------

def fig_4_3():
    d = Diagram(820, 560)
    d.text(410, 16, "Физическая модель реляционной базы данных АИС", size=9.5, bold=True, ha="center")
    tables = {
        "Farms": dict(x=20, y=40, w=175, fields=[
            ("Id", "int", "PK"), ("Name", "nvarchar(200)", "UQ"), ("Address", "nvarchar(500)", ""),
            ("ContactPerson", "nvarchar(200)", ""), ("Phone", "nvarchar(50)", "")]),
        "Companies": dict(x=20, y=146, w=175, fields=[
            ("Id", "int", "PK"), ("Name", "nvarchar(200)", "UQ"), ("Address", "nvarchar(500)", ""),
            ("Phone", "nvarchar(50)", ""), ("Email", "nvarchar(200)", "")]),
        "DetailASE": dict(x=20, y=252, w=175, fields=[
            ("Id", "int", "PK"), ("Code", "nvarchar(100)", "UQ"), ("Name", "nvarchar(300)", ""),
            ("Category", "nvarchar(200)", "")]),
        "RIOEmployees": dict(x=20, y=344, w=175, fields=[
            ("Id", "int", "PK"), ("TabNumber", "nvarchar(50)", "UQ"), ("FullName", "nvarchar(300)", ""),
            ("Position", "nvarchar(200)", ""), ("Phone", "nvarchar(50)", "")]),
        "Users": dict(x=20, y=450, w=175, fields=[
            ("Id", "int", "PK"), ("Login", "nvarchar(100)", "UQ"), ("PasswordHash", "nvarchar(500)", ""),
            ("FullName", "nvarchar(300)", ""), ("Role", "nvarchar(50)", ""), ("IsActive", "bit", "")]),
        "Requests": dict(x=610, y=40, w=195, fields=[
            ("Id", "int", "PK"), ("RequestNumber", "nvarchar(50)", "UQ"), ("FailureDate", "datetime2", ""),
            ("RegistrationDate", "datetime2", ""), ("FarmId", "int", "FK"), ("CompanyId", "int", "FK"),
            ("DetailASEId", "int", "FK"), ("RIOEmployeeId", "int", "FK"), ("RegisteredById", "int", "FK"),
            ("FailureDescription", "nvarchar(2000)", ""), ("EliminationDate", "datetime2", ""),
            ("Status", "nvarchar(50)", ""), ("RejectionReason", "nvarchar(1000)", ""),
            ("AttachmentPath", "nvarchar(1000)", ""), ("Notes", "nvarchar(2000)", "")]),
        "RequestHistories": dict(x=610, y=330, w=195, fields=[
            ("Id", "int", "PK"), ("RequestId", "int", "FK"), ("ChangedAt", "datetime2", ""),
            ("ChangedBy", "nvarchar(300)", ""), ("OldStatus", "nvarchar(50)", ""),
            ("NewStatus", "nvarchar(50)", ""), ("Comment", "nvarchar(1000)", "")]),
    }
    row_h, head_h = 13.4, 17.0
    for name, t in tables.items():
        t["h"] = head_h + row_h * len(t["fields"]) + 4
        d.ax.add_patch(Rectangle((t["x"], t["y"]), t["w"], t["h"], fc="#fbfcfd", ec=BLACK, lw=0.9, zorder=2))
        d.ax.add_patch(Rectangle((t["x"], t["y"]), t["w"], head_h, fc="#dde6f0", ec=BLACK, lw=0.9, zorder=3))
        d.text(t["x"] + t["w"] / 2, t["y"] + head_h / 2, name, size=8, bold=True, ha="center")
        for i, (fname, ftype, key) in enumerate(t["fields"]):
            yy = t["y"] + head_h + 2 + i * row_h + row_h / 2
            mark = "PK " if key == "PK" else ("FK " if key == "FK" else "")
            d.text(t["x"] + 5, yy, mark + fname, size=6.9, bold=(key in ("PK", "FK")))
            d.text(t["x"] + t["w"] - 5, yy, ftype + ("" if key != "UQ" else "  UQ"), size=6.3,
                   ha="right", color=GREY)

    def fy(tname, fname):
        t = tables[tname]
        idx = [f[0] for f in t["fields"]].index(fname)
        return t["y"] + head_h + 2 + idx * row_h + row_h / 2

    def link(parent, pfield, child, cfield, cx):
        p, ch = tables[parent], tables[child]
        y1 = fy(parent, pfield)
        y2 = fy(child, cfield)
        x1 = p["x"] + p["w"]
        x2 = ch["x"]
        d.line(x1, y1, cx, y1, lw=0.85)
        d.line(cx, y1, cx, y2, lw=0.85)
        d.line(cx, y2, x2 - 2, y2, lw=0.85)
        d.arrow(cx + 0.1, y2, x2 - 1, y2, ms=6)
        d.text(x1 + 4, y1 - 6, "1", size=7.4, bold=True)
        d.text(x2 - 30, y2 - 6, "1:M", size=6.9, bold=True)

    link("Farms", "Id", "Requests", "FarmId", 400)
    link("Companies", "Id", "Requests", "CompanyId", 420)
    link("DetailASE", "Id", "Requests", "DetailASEId", 440)
    link("RIOEmployees", "Id", "Requests", "RIOEmployeeId", 460)
    link("Users", "Id", "Requests", "RegisteredById", 480)
    # Requests -> RequestHistories
    rq, rh = tables["Requests"], tables["RequestHistories"]
    x = rq["x"] + 60
    d.line(x, rq["y"] + rq["h"], x, rh["y"] - 2, lw=0.85)
    d.arrow(x, rh["y"] - 8, x, rh["y"] - 1, ms=6)
    d.text(x + 5, rq["y"] + rq["h"] + 9, "1", size=7.4, bold=True)
    d.text(x + 5, rh["y"] - 24, "1:M", size=6.9, bold=True)
    d.text(410, 546, "PK — первичный ключ;  FK — внешний ключ;  UQ — уникальный индекс;  связь 1:M — «один ко многим»",
           size=6.8, ha="center", color=GREY)
    return d.save("f4_3.png")


# --------------------------------------------------------------- Б.1 ------

def fig_b1():
    d = Diagram(680, 470)
    d.text(340, 14, "Организационная структура управления ОАО «Гомсельмаш»", size=9.5, bold=True,
           ha="center")
    bw, bh = 132, 30

    def node(x, y, t, w=bw, h=bh, fill="white", size=7.8, bold=False, lw=0.9):
        d.box(x, y, w, h, lines=t.split("\n"), size=size, fill=fill, bold=bold, lw=lw)

    top_y = 40
    node(340 - bw / 2, top_y, "Общее собрание акционеров", fill="#e8eef7", bold=True, size=7.6)
    y2 = 84
    node(340 - bw / 2, y2, "Наблюдательный совет", fill="#eef2f8")
    y3 = 128
    node(340 - 80, y3, "Генеральный директор\n(управляющая компания\nхолдинга)", w=160, h=40,
         fill="#dde6f0", bold=True, size=7.6)
    d.line(340, top_y + bh, 340, y2)
    d.line(340, y2 + bh, 340, y3)
    # заместители
    y4 = 196
    subs = [
        (24, "Первый заместитель\nгенерального директора"),
        (150, "Заместитель по\nпроизводству"),
        (276, "Заместитель по\nтехническим вопросам —\nглавный инженер"),
        (402, "Заместитель по\nэкономике и финансам"),
        (528, "Заместитель по\nкадрам и идеологии"),
    ]
    for x, t in subs:
        node(x, y4, t, w=124, h=38, size=7.4)
        d.arrow(x + 62, y3 + 40, x + 62, y4 - 2, style="-", lw=0.9)
    # горизонтальная шина
    d.line(340, y3 + 40, 340, y3 + 50)
    d.line(86, y3 + 50, 590, y3 + 50, lw=0.9)
    # подразделения
    y5 = 258
    deps = [
        (24, ["Управление\nтехнического и\nсервисного\nобслуживания\nпродукции"]),
        (150, ["Отдел продаж,\nдилерская сеть"]),
        (276, ["Конструкторско-\nтехнологические\nподразделения,\nНТЦК"]),
        (402, ["Бухгалтерия,\nпланово-экономический\nотдел"]),
        (528, ["Отдел кадров,\nохрана труда,\nсоциальная сфера"]),
    ]
    for i, (x, t) in enumerate(deps):
        node(x, y5, "\n".join(t), w=124, h=56, size=7.2)
        d.line(x + 62, y4 + 38, x + 62, y5 - 2, lw=0.9)
    # уровень цехов / участков
    y6 = 336
    node(24, y6, "Производственные\nцеха и участки", w=124, h=34, size=7.2, fill="#f7f8fa")
    node(150, y6, "РИО — ремонтно-\nинженерный отдел", w=124, h=34, size=7.2, fill="#f7f8fa")
    node(276, y6, "Складское хозяйство,\nлогистика", w=124, h=34, size=7.2, fill="#f7f8fa")
    node(402, y6, "ИТ-служба,\nотдел АСУ", w=124, h=34, size=7.2, fill="#f7f8fa")
    node(528, y6, "Служба охраны труда\nи ТБ", w=124, h=34, size=7.2, fill="#f7f8fa")
    for x in (24, 150, 276, 402, 528):
        d.line(x + 62, y5 + 56, x + 62, y6 - 2, lw=0.7, dashed=True)
    d.text(340, 400, "Пунктиром показаны подразделения, входящие в состав соответствующих\n"
                     "направлений деятельности (детализация — по штатному расписанию предприятия)",
           size=7, ha="center", color=GREY)
    return d.save("fb1.png")


# ------------------------------------------------- код с подсветкой --------

from pygments.lexers import CSharpLexer, SqlLexer
from pygments.token import Token
from PIL import Image, ImageDraw

COLORS = {
    "kw": (0, 0, 192),
    "str": (163, 21, 21),
    "com": (0, 128, 0),
    "num": (9, 134, 173),
    "type": (43, 145, 175),
    "func": (121, 94, 38),
    "plain": (30, 30, 30),
}


def _tok_color(ttype):
    if ttype in Token.Comment:
        return COLORS["com"]
    if ttype in Token.Literal.String or ttype in Token.Literal.Char:
        return COLORS["str"]
    if ttype in Token.Literal.Number:
        return COLORS["num"]
    if ttype in Token.Keyword or ttype in Token.Keyword.Type:
        return COLORS["kw"]
    if ttype in Token.Name.Builtin or ttype in Token.Name.Class:
        return COLORS["type"]
    return COLORS["plain"]


def code_figure(code: str, name: str, lexer, title: str, width_pt=470.0, size=8.2, start_line=1):
    from fontTools.ttLib import TTFont
    reg = TTFont(os.path.join(FONT_DIR, "Courier-Regular.ttf"))
    upem = reg["head"].unitsPerEm
    hm = reg["hmtx"].metrics
    cmap = reg.getBestCmap()

    def cw(ch):
        g = cmap.get(ord(ch))
        return hm[g][0] / upem * size if g else 0.6 * size

    lines = code.split("\n")
    # максимальная длина строки в pt
    maxw = max(sum(cw(c) for c in ln) for ln in lines)
    linenum_w = 26
    pad = 10
    w = max(width_pt, maxw + linenum_w + 2 * pad + 6)
    line_h = size * 1.28
    head_h = 18
    h = head_h + pad * 2 + line_h * len(lines)

    scale = 4
    img = Image.new("RGB", (int(w * scale), int(h * scale)), (252, 252, 252))
    d = ImageDraw.Draw(img)
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(FONT_DIR, "Courier-Regular.ttf"), int(size * scale))
    fb = ImageFont.truetype(os.path.join(FONT_DIR, "Courier-Bold.ttf"), int(size * scale))
    fr = ImageFont.truetype(os.path.join(FONT_DIR, "TNR-Regular.ttf"), int(8 * scale))
    # шапка
    d.rectangle([0, 0, img.width, head_h * scale], fill=(238, 241, 245))
    d.line([0, head_h * scale, img.width, head_h * scale], fill=(205, 210, 216))
    for i, col in enumerate([(237, 106, 94), (245, 191, 79), (97, 197, 84)]):
        cx = (8 + i * 11) * scale
        d.ellipse([cx, 5 * scale, cx + 7 * scale, 12 * scale], fill=col)
    d.text((44 * scale, 4 * scale), title, font=fr, fill=(70, 76, 84))
    d.rectangle([(w - 88) * scale, 4 * scale, (w - 6) * scale, 14 * scale], fill=(252, 252, 252))
    d.text(((w - 84) * scale, 4.5 * scale), name, font=fr, fill=(96, 100, 108))

    y = head_h + pad
    # подсветка активной строки не нужна; номера строк
    for idx, ln in enumerate(lines):
        yy = (y + idx * line_h) * scale
        d.text((pad * scale, yy), f"{idx + start_line}", font=f, fill=(160, 165, 172))
        x = (pad + linenum_w) * scale
        for ttype, val in lexer.get_tokens(ln):
            val = val.replace("\n", "")
            if not val:
                continue
            col = _tok_color(ttype)
            bold = ttype in Token.Keyword or ttype in Token.Keyword.Type
            d.text((x, yy), val, font=fb if bold else f, fill=col)
            x += sum(cw(c) for c in val) * scale
    p = os.path.join(FIG, name.rsplit(".", 1)[0] + ".png")
    img.save(p, dpi=(300, 300))
    return p, w, h


def fig_4_4():
    code = """SELECT r.Id, r.RequestNumber, r.RegistrationDate,
       f.Name AS FarmName, c.Name AS CompanyName,
       d.Code AS DetailCode, d.Name AS DetailName,
       e.FullName AS RioEngineer, r.Status
FROM Requests AS r
INNER JOIN Farms       AS f ON f.Id = r.FarmId
INNER JOIN Companies   AS c ON c.Id = r.CompanyId
INNER JOIN DetailsASE  AS d ON d.Id = r.DetailASEId
INNER JOIN RIOEmployees AS e ON e.Id = r.RIOEmployeeId
WHERE r.RegistrationDate >= @dateFrom
  AND r.RegistrationDate <  @dateTo
  AND (@status IS NULL OR r.Status = @status)
ORDER BY r.RegistrationDate DESC, r.Id DESC;"""
    return code_figure(code, "SQLQuery1.sql", SqlLexer(), "Запрос выборки заявок с объединением таблиц")


def _unused():
    pass


def fig_4_5():
    code = """public async Task<Request> CreateAsync(Request request, string userName)
{
    ValidateRequest(request);                       // проверка входных данных

    if (string.IsNullOrWhiteSpace(request.RequestNumber))
        request.RequestNumber = await GenerateRequestNumberAsync();

    var exists = await _unitOfWork.Requests
        .AnyAsync(r => r.RequestNumber == request.RequestNumber);
    if (exists)
        throw new InvalidOperationException(
            $"Заявка с номером '{request.RequestNumber}' уже существует.");

    await _unitOfWork.Requests.AddAsync(request);
    await _unitOfWork.SaveChangesAsync();           // параметризованный INSERT

    await _unitOfWork.RequestHistories.AddAsync(new RequestHistory
    {
        RequestId = request.Id, ChangedAt = DateTime.Now,
        ChangedBy = userName, OldStatus = request.Status,
        NewStatus = request.Status, Comment = "Заявка создана."
    });
    await _unitOfWork.SaveChangesAsync();
    return request;
}"""
    return code_figure(code, "RequestService_insert.cs", CSharpLexer(),
                       "Метод создания заявки (параметризованный INSERT через EF Core)")


def fig_4_6():
    code = """public async Task<Request> ChangeStatusAsync(int requestId, RequestStatus newStatus,
                                              string userName, string? comment = null)
{
    await _unitOfWork.BeginTransactionAsync();      // BEGIN TRANSACTION
    try
    {
        var request = await _unitOfWork.Requests.GetByIdAsync(requestId)
            ?? throw new InvalidOperationException($"Заявка с Id={requestId} не найдена.");

        var oldStatus = request.Status;
        request.Status = newStatus;
        if (newStatus == RequestStatus.Rejected && !string.IsNullOrWhiteSpace(comment))
            request.RejectionReason = comment;
        if (newStatus == RequestStatus.Completed && !request.EliminationDate.HasValue)
            request.EliminationDate = DateTime.Today;

        _unitOfWork.Requests.Update(request);       // UPDATE Requests SET Status = @p0 ...
        await _unitOfWork.RequestHistories.AddAsync(new RequestHistory { /* ... */ });
        await _unitOfWork.SaveChangesAsync();
        await _unitOfWork.CommitTransactionAsync(); // COMMIT TRANSACTION
        return request;
    }
    catch
    {
        await _unitOfWork.RollbackTransactionAsync();
        throw;
    }
}"""
    return code_figure(code, "RequestService_update.cs", CSharpLexer(),
                       "Смена статуса заявки в транзакции (UPDATE)")


# ------------------------------------------------- Windows-экраны -----------

from gen import ui as appui


def _win_window(c, w, h, title, icon=None):
    c.rect(0, 0, w, 31, fill=(243, 244, 246))
    c.text(16, 9, title, 11.5, False, (60, 64, 72))
    c.rect(w - 34, 1, 33, 29, fill=(232, 17, 35))
    c.line(w - 24, 11, w - 14, 21, fill=(255, 255, 255), width=1.3)
    c.line(w - 14, 11, w - 24, 21, fill=(255, 255, 255), width=1.3)
    c.line(w - 72, 15, w - 63, 15, fill=(60, 64, 72), width=1.2)
    c.rect(w - 106, 11, 10, 8, fill=None, outline=(60, 64, 72), width=1.0)


def fig_3_1():
    w, h = 760, 480
    c = appui.Canvas(w, h, bg=(28, 33, 40))
    _win_window(c, w, h, "Установка Windows")
    c.text(w / 2, 90, "Установка Windows", 30, False, (255, 255, 255), anchor="ma")
    steps = ["Копирование файлов Windows", "Подготовка файлов для установки",
             "Установка компонентов", "Установка обновлений"]
    y = 168
    for i, s in enumerate(steps):
        done = i < 2
        c.ellipse(140, y, 26, 26, fill=(0, 120, 212) if done else (60, 68, 80))
        if done:
            c.line(147, y + 13, 152, y + 18, fill=(255, 255, 255), width=2)
            c.line(152, y + 18, 161, y + 8, fill=(255, 255, 255), width=2)
        c.text(184, y + 5, s, 15, False, (255, 255, 255) if done else (170, 178, 190))
        if i == 2:
            c.text(w - 140, y + 5, "65%", 15, False, (255, 255, 255), anchor="ra")
            c.rrect(w - 400, y + 30, 340, 6, 3, fill=(70, 78, 90))
            c.rrect(w - 400, y + 30, 221, 6, 3, fill=(0, 120, 212))
            c.text(w - 140, y + 46, "Не выключайте компьютер.", 11.5, False, (150, 158, 170), anchor="ra")
        y += 62
    # нижняя панель
    c.rect(0, h - 60, w, 60, fill=(20, 24, 30))
    c.text(28, h - 44, "Windows 11 Pro  ·  64-разрядная  ·  Этап 3 из 4", 12, False, (170, 178, 190))
    c.rrect(w - 250, h - 46, 220, 30, 4, fill=None, outline=(90, 98, 110))
    c.text(w - 140, h - 38, "Отменить установку", 11.5, False, (200, 206, 214), anchor="ma")
    return c.save(os.path.join(FIG, "f3_1.png"))


def fig_3_2():
    w, h = 780, 520
    c = appui.Canvas(w, h, bg=(243, 244, 247))
    _win_window(c, w, h, "Установка программного обеспечения — Microsoft .NET SDK 10.0")
    c.rect(0, 31, w, 56, fill=(0, 120, 212))
    c.text(24, 46, "Установка .NET SDK 10.0.100", 17, True, (255, 255, 255))
    card_h = h - 31 - 56 - 70
    appui.card(c, 24, 106, w - 48, card_h, radius=6)
    c.text(48, 124, "Выберите компоненты для установки", 14, True, (40, 44, 50))
    items = [("Среда выполнения .NET Runtime 10.0", True),
             (".NET SDK 10.0 (компилятор, CLI, шаблоны)", True),
             ("Пакет ASP.NET Core Runtime", False),
             ("Средства сборки и отладки", True),
             ("Интеграция с Visual Studio 2022", False)]
    y = 158
    for label, chk_ in items:
        appui.checkbox(c, 48, y, chk_, label, size=13)
        y += 34
    c.text(48, y + 6, "Папка установки:", 12.5, False, (90, 96, 104))
    c.rrect(48, y + 26, 420, 34, 4, fill=(255, 255, 255), outline=(196, 200, 206))
    c.text(58, y + 34, r"C:\Program Files\dotnet", 12, False, (40, 44, 50))
    # прогресс
    py = y + 82
    c.text(48, py, "Установка компонентов…", 12.5, False, (60, 66, 74))
    c.rrect(48, py + 22, w - 96, 10, 5, fill=(222, 226, 231))
    c.rrect(48, py + 22, (w - 96) * 0.72, 10, 5, fill=(0, 120, 212))
    c.text(w - 48, py + 22, "72 %", 12, False, (60, 66, 74), anchor="ra")
    # кнопки
    appui.button(c, w - 300, h - 58, 120, 34, "Отмена", "outlined", size=12)
    appui.button(c, w - 170, h - 58, 140, 34, "Установить", "filled", size=12, color=(0, 120, 212))
    return c.save(os.path.join(FIG, "f3_2.png"))


def fig_3_3():
    w, h = 860, 560
    c = appui.Canvas(w, h, bg=(243, 244, 247))
    _win_window(c, w, h, "Диспетчер устройств")
    c.rect(0, 31, w, 42, fill=(250, 250, 251))
    c.line(0, 73, w, 73, fill=(214, 218, 224))
    c.icon("settings", 16, 42, 18, (70, 76, 84))
    c.text(42, 48, "Диспетчер устройств", 13, True, (40, 44, 50))
    c.text(w - 12, 48, "Обновить конфигурацию", 11.5, False, (60, 66, 74), anchor="ra")
    # дерево
    c.rect(0, 74, w, h - 74, fill=(255, 255, 255))
    tree = [
        (0, "Видеоадаптеры", True, False),
        (1, "NVIDIA GeForce GT 730", False, False),
        (0, "Дисковые устройства", True, False),
        (1, "ST1000DM010-2EP102", False, False),
        (1, "WDC WD5000AZLX-00K", False, False),
        (0, "Звуковые, видео и игровые устройства", True, False),
        (1, "Realtek High Definition Audio", False, False),
        (0, "Клавиатуры", True, False),
        (1, "Стандартная клавиатура PS/2", False, False),
        (0, "Мыши и иные указывающие устройства", True, False),
        (1, "HID-совместимая мышь", False, False),
        (0, "Принтеры", True, False),
        (1, "HP LaserJet Pro M404dn (сетевой)", False, False),
        (0, "Сетевые адаптеры", True, False),
        (1, "Realtek PCIe GbE Family Controller", False, False),
        (1, "Intel(R) Wi-Fi 6 AX201 160MHz", False, True),
        (0, "Системные устройства", True, False),
        (1, "Драйвер шины Microsoft System Management", False, True),
    ]
    y = 84
    for lvl, label, group, warn in tree:
        x = 20 + lvl * 22
        if group:
            c.poly([(x, y + 4), (x + 8, y + 4), (x + 11, y + 8), (x + 20, y + 8), (x + 20, y + 16),
                    (x, y + 16)], fill=(240, 196, 90))
            c.text(x + 28, y + 1, label, 12.5, True, (40, 44, 50))
        else:
            c.rect(x + 2, y + 3, 12, 11, fill=(230, 233, 238), outline=(150, 156, 164))
            c.text(x + 22, y + 1, label, 12.5, False, (55, 60, 68))
            if warn:
                c.icon("warning", x + 26 + c.text_w(label, 12.5), y - 1, 15, (240, 170, 20))
        y += 22
    c.rect(0, h - 34, w, 34, fill=(246, 247, 249))
    c.line(0, h - 34, w, h - 34, fill=(220, 224, 230))
    c.text(14, h - 24, "Устройств: 24   ·   Проблемные устройства: 2 (драйвер не установлен)",
           11.5, False, (90, 96, 104))
    return c.save(os.path.join(FIG, "f3_3.png"))


if __name__ == "__main__":
    print(fig_2_1())
    print(fig_4_1())
    print(fig_4_2())
    print(fig_4_3())
    print(fig_b1())
    print(fig_4_4()[0])
    print(fig_4_5()[0])
    print(fig_4_6()[0])
    print(fig_3_1())
    print(fig_3_2())
    print(fig_3_3())
