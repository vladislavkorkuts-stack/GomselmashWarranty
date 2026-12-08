# -*- coding: utf-8 -*-
"""Генерация скриншотов приложения (Приложение Д, рисунки 4.7–4.10, 3.1–3.3)."""
from __future__ import annotations

import os
from typing import List

from PIL import Image

from . import ui
from .ui import (Canvas, PRIMARY, ON_PRIMARY, SURFACE, PAPER, TEXT, TEXT2, TEXT3, DIVIDER,
                 ERROR, SUCCESS, WARNING, INFO, GREY, button, card, checkbox, combo, data_grid,
                 field, message_box, status_chip, switch, window)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fig")

COMPANIES = [
    ("1", 'ООО "АгроТехСервис"', "г. Минск, ул. Промышленная, 15", "+375 (17) 345-67-89", "info@agrotech.by"),
    ("2", 'ЗАО "БелАгроМаш"', "г. Гомель, пр-т Ленина, 42", "+375 (232) 55-44-33", "sales@belagromash.by"),
    ("3", 'ООО "МехСервисПлюс"', "г. Брест, ул. Машиностроителей, 8", "+375 (162) 40-20-10", "service@mechplus.by"),
    ("4", 'ЧП "ТехноАгро"', "г. Могилёв, ул. Челюскинцев, 21", "+375 (222) 31-12-13", "contact@technoagro.by"),
    ("5", 'ООО "ФермерМаш"', "г. Витебск, ул. Гагарина, 5", "+375 (212) 66-77-88", "office@fermermash.by"),
]
FARMS = [
    ("1", 'СПК "Заря"', "Гомельская обл., Добрушский р-н, аг. Заря", "Ковалёв Пётр Андреевич", "+375 (29) 611-22-33"),
    ("2", 'ОАО "Нива"', "Минская обл., Слуцкий р-н, г. Слуцк", "Новикова Елена Викторовна", "+375 (29) 722-33-44"),
    ("3", 'КСУП "Прогресс"', "Брестская обл., Кобринский р-н, д. Прогресс", "Морозов Дмитрий Игоревич", "+375 (33) 633-44-55"),
    ("4", 'СПК "Рассвет"', "Гродненская обл., Лидский р-н, аг. Рассвет", "Волкова Татьяна Михайловна", "+375 (44) 744-55-66"),
    ("5", 'ОАО "Полесье"', "Гомельская обл., Мозырский р-н, г. Мозырь", "Жуков Сергей Павлович", "+375 (25) 855-66-77"),
]
DETAILS = [
    ("1", "ASE-001", "Жатка зерновая 6м", "Жатки"),
    ("2", "ASE-002", "Молотильный барабан", "Молотильный аппарат"),
    ("3", "ASE-003", "Соломотряс", "Соломотряс"),
    ("4", "ASE-004", "Вентилятор очистки", "Система очистки"),
    ("5", "ASE-005", "Бункер зерновой", "Бункер"),
    ("6", "ASE-006", "Гидронасос основной", "Гидравлика"),
    ("7", "ASE-007", "Ремень приводной 2HB-3200", "Трансмиссия"),
    ("8", "ASE-008", "Датчик влажности зерна", "Электроника"),
    ("9", "ASE-009", "Редуктор привода жатки", "Трансмиссия"),
    ("10", "ASE-010", "Шнек выгрузной", "Выгрузное устройство"),
]
EMPLOYEES = [
    ("1", "RIO-001", "Кузнецов Андрей Владимирович", "Ведущий инженер", "+375 (29) 101-11-11"),
    ("2", "RIO-002", "Мельникова Ольга Петровна", "Инженер по гарантии", "+375 (29) 202-22-22"),
    ("3", "RIO-003", "Громов Сергей Александрович", "Старший техник", "+375 (33) 303-33-33"),
    ("4", "RIO-004", "Лебедева Ирина Васильевна", "Специалист по рекламациям", "+375 (44) 404-44-44"),
    ("5", "RIO-005", "Романов Виктор Дмитриевич", "Инженер-механик", "+375 (25) 505-55-55"),
]
USERS = [
    ("1", "admin", "Иванов Иван Иванович", "Администратор", True),
    ("2", "manager", "Петрова Анна Сергеевна", "Менеджер", True),
    ("3", "operator", "Сидоров Алексей Николаевич", "Оператор", True),
]
REQUESTS = [
    ("ЗАЯ-2026-0015", "01.10.2026", "02.10.2026", 'ОАО "Полесье"', 'ЗАО "БелАгроМаш"', "Датчик влажности зерна", "Романов В.Д.", "Новая"),
    ("ЗАЯ-2026-0014", "12.09.2026", "12.09.2026", 'СПК "Рассвет"', 'ООО "АгроТехСервис"', "Молотильный барабан", "Лебедева И.В.", "Выполнена"),
    ("ЗАЯ-2026-0013", "03.08.2026", "04.08.2026", 'КСУП "Прогресс"', 'ООО "ФермерМаш"', "Гидронасос основной", "Громов С.А.", "В работе"),
    ("ЗАЯ-2026-0012", "10.07.2026", "11.07.2026", 'ОАО "Нива"', 'ЧП "ТехноАгро"', "Вентилятор очистки", "Мельникова О.П.", "Одобрена"),
    ("ЗАЯ-2026-0011", "01.06.2026", "01.06.2026", 'СПК "Заря"', 'ООО "МехСервисПлюс"', "Жатка зерновая 6м", "Кузнецов А.В.", "Отклонена"),
    ("ЗАЯ-2026-0010", "05.05.2026", "06.05.2026", 'ОАО "Полесье"', 'ООО "АгроТехСервис"', "Шнек выгрузной", "Романов В.Д.", "Выполнена"),
    ("ЗАЯ-2026-0009", "15.04.2026", "15.04.2026", 'СПК "Рассвет"', 'ООО "ФермерМаш"', "Редуктор привода жатки", "Лебедева И.В.", "Новая"),
    ("ЗАЯ-2026-0008", "02.04.2026", "03.04.2026", 'КСУП "Прогресс"', 'ЧП "ТехноАгро"', "Датчик влажности зерна", "Громов С.А.", "В работе"),
    ("ЗАЯ-2026-0007", "10.03.2026", "11.03.2026", 'ОАО "Нива"', 'ООО "МехСервисПлюс"', "Ремень приводной 2HB-3200", "Мельникова О.П.", "Выполнена"),
    ("ЗАЯ-2026-0006", "01.03.2026", "02.03.2026", 'СПК "Заря"', 'ЗАО "БелАгроМаш"', "Гидронасос основной", "Кузнецов А.В.", "Отклонена"),
    ("ЗАЯ-2026-0005", "12.02.2026", "12.02.2026", 'ОАО "Полесье"', 'ООО "ФермерМаш"', "Бункер зерновой", "Романов В.Д.", "Одобрена"),
    ("ЗАЯ-2026-0004", "05.02.2026", "06.02.2026", 'СПК "Рассвет"', 'ЧП "ТехноАгро"', "Вентилятор очистки", "Лебедева И.В.", "Выполнена"),
]


# --------------------------------------------------------------- окна ------

def login(error: str = None, out="d01_login.png", size=(520, 480)):
    w, h = size
    c = Canvas(w, h, bg=PAPER)
    # заголовок окна
    c.rect(0, 0, w, 31, fill=(240, 242, 245))
    c.icon("factory", 10, 8, 15, PRIMARY)
    c.text(32, 9, "Авторизация — Гомсельмаш", 11.5, False, (60, 64, 72))
    c.rect(w - 34, 0, 34, 30, fill=(232, 17, 35))
    c.line(w - 23, 11, w - 13, 21, fill=ON_PRIMARY, width=1.4)
    c.line(w - 13, 11, w - 23, 21, fill=ON_PRIMARY, width=1.4)
    # шапка
    c.rect(0, 31, w, 130, fill=PRIMARY)
    c.text(w / 2, 58, 'ОАО "Гомсельмаш"', 30, True, ON_PRIMARY, anchor="ma")
    c.text(w / 2, 100, "Система гарантийного обслуживания техники", 14.5, False, (222, 236, 251), anchor="ma")
    # карточка
    card(c, 40, 178, w - 80, 270, radius=8)
    c.text(w / 2, 200, "Вход в систему", 19, True, (48, 52, 60), anchor="ma")
    field(c, 72, 248, w - 144, 52, "Логин", "admin")
    field(c, 72, 312, w - 144, 52, "Пароль", "••••••••", icon="lock",
          error=error if error and len(error) <= 46 else None)
    if error:
        if len(error) > 46:
            # длинное сообщение выводим в отдельной панели под полем
            c.rrect(72, 372, w - 144, 34, 4, fill=(253, 236, 236), outline=(240, 190, 190))
            c.icon("close", 82, 380, 16, ERROR)
            c.text(106, 381, error, 10.5, False, ERROR)
        else:
            c.text(86, 370, error, 11.5, False, ERROR)
    button(c, 72, 414, w - 144, 42, "Войти", "filled", size=14)
    c.text(w / 2, 466, "Версия 1.0.0  ·  .NET 10 · WPF · EF Core", 10.5, False, TEXT3, anchor="ma")
    return c.save(os.path.join(OUT, out))


def dashboard(out="d02_dashboard.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="dashboard")
    c.text(x + 20, y + 18, "Дашборд", 24, True, (45, 50, 58))
    # карточки
    cw = (w - 40 - 3 * 16) / 4
    cards = [("Всего заявок", "15", PRIMARY, "doc"), ("В работе", "3", WARNING, "settings"),
             ("Выполнено", "5", SUCCESS, "check"), ("Отклонено", "2", (244, 67, 54), "close")]
    for i, (label, val, col, ic) in enumerate(cards):
        cx = x + 20 + i * (cw + 16)
        card(c, cx, y + 62, cw, 96)
        c.icon(ic, cx + 18, y + 78, 26, col)
        c.text(cx + 54, y + 82, label, 13.5, False, TEXT2)
        c.text(cx + 18, y + 114, val, 34, True, col)
    # график динамики
    gw = (w - 40 - 16) * 0.62
    card(c, x + 20, y + 174, gw, 330)
    c.text(x + 40, y + 190, "Динамика заявок по месяцам (текущий год)", 14, True, (60, 66, 74))
    px, py, pw_, ph = x + 60, y + 234, gw - 80, 232
    months = ["Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"]
    vals = [2, 3, 2, 2, 1, 1, 1, 1, 1, 1, 0, 0]
    # сетка
    for gy in range(0, 5):
        yy = py + ph - gy * ph / 4
        c.line(px, yy, px + pw_, yy, fill=(236, 238, 242))
        c.text(px - 10, yy - 7, str(gy), 11, False, TEXT3, anchor="ra")
    step = pw_ / 11
    pts = []
    for i, v in enumerate(vals):
        xx = px + i * step
        yy = py + ph - v * ph / 4
        pts.append((xx, yy))
        c.text(xx, py + ph + 8, months[i], 11, False, TEXT2, anchor="ma")
    # заливка
    s = c.s
    poly = [(px, py + ph)] + [(p[0], p[1]) for p in pts] + [(pts[-1][0], py + ph)]
    overlay = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    from PIL import ImageDraw as ID
    d2 = ID.Draw(overlay)
    d2.polygon([(p[0] * s, p[1] * s) for p in poly], fill=(100, 149, 237, 48))
    c.img = Image.alpha_composite(c.img.convert("RGBA"), overlay).convert("RGB")
    c.d = ID.Draw(c.img)
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill=(100, 149, 237), width=2.4)
    for p in pts:
        c.ellipse(p[0] - 4.5, p[1] - 4.5, 9, 9, fill=SURFACE, outline=(100, 149, 237), width=2)
    c.text(x + 40, y + 480, "— Заявки 2026", 11.5, False, (100, 149, 237))
    # круговая
    px2 = x + 20 + gw + 16
    card(c, px2, y + 174, w - (px2 - x) - 20, 330)
    c.text(px2 + 20, y + 190, "Распределение по статусам", 14, True, (60, 66, 74))
    panel_w = w - (px2 - x) - 20
    cx0, cy0, r = px2 + panel_w / 2, y + 322, 80
    data = [("Новая", 3, (33, 150, 243)), ("В работе", 3, (255, 152, 0)), ("Одобрена", 2, (76, 175, 80)),
            ("Отклонена", 2, (244, 67, 54)), ("Выполнена", 5, (158, 158, 158))]
    total = sum(v for _, v, _ in data)
    import math
    a0 = -90
    for name, v, col in data:
        a1 = a0 + 360 * v / total
        c.d.pieslice([(cx0 - r) * s, (cy0 - r) * s, (cx0 + r) * s, (cy0 + r) * s], a0, a1, fill=col)
        mid = math.radians((a0 + a1) / 2)
        c.text(cx0 + math.cos(mid) * r * 0.62 - 4, cy0 + math.sin(mid) * r * 0.62 - 7, str(v), 13, True, ON_PRIMARY)
        a0 = a1
    c.ellipse(cx0 - r, cy0 - r, 2 * r, 2 * r, outline=SURFACE, width=2)
    # легенда
    lx = px2 + 34
    ly = y + 424
    for i, (name, v, col) in enumerate(data):
        col_x = lx + (i % 2) * ((w - (px2 - x) - 90) / 2)
        row = ly + (i // 2) * 20
        c.rrect(col_x, row + 3, 10, 10, 2, fill=col)
        c.text(col_x + 16, row, f"{name} ({v})", 11, False, TEXT2)
    # топ-5 хозяйств
    card(c, x + 20, y + 520, w - 40, 232)
    c.text(x + 40, y + 536, "Топ-5 хозяйств по количеству заявок", 14, True, (60, 66, 74))
    rows = [[f'СПК "Заря"', "3"], ['ОАО "Нива"', "3"], ['КСУП "Прогресс"', "3"], ['СПК "Рассвет"', "3"], ['ОАО "Полесье"', "3"]]
    data_grid(c, x + 40, y + 566, 520, 162, [("Хозяйство", 400), ("Количество заявок", 120)], rows,
              row_h=26, header_h=30, font_size=12)
    return c.save(os.path.join(OUT, out))


def requests_list(filtered=False, out="d03_requests.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="requests")
    c.text(x + 20, y + 18, "Заявки на гарантийное обслуживание", 24, True, (45, 50, 58))
    # фильтры
    card(c, x + 20, y + 62, w - 40, 110)
    fx = x + 26
    field(c, fx, y + 90, 128, 46, "Дата с", "01.01.2026", icon="calendar", readonly=True)
    fx += 136
    field(c, fx, y + 90, 128, 46, "Дата по", "31.12.2026", icon="calendar", readonly=True)
    fx += 136
    combo(c, fx, y + 90, 138, 46, "Статус", "Все статусы")
    fx += 146
    combo(c, fx, y + 90, 160, 46, "Хозяйство", 'СПК "Заря"' if filtered else "Все хозяйства")
    fx += 168
    combo(c, fx, y + 90, 160, 46, "Компания", "Все компании")
    fx += 168
    field(c, fx, y + 90, 175, 46, "Поиск", "")
    button(c, fx + 191, y + 94, 100, 38, "Применить", "filled", size=11.5)
    button(c, fx + 299, y + 94, 100, 38, "Сбросить", "outlined", size=11.5)
    # панель действий
    acts = [("Создать", "filled", "plus"), ("Редактировать", "outlined", "pencil"), ("Удалить", "outlined", "delete"),
            ("Сменить статус", "outlined", "swap"), ("Экспорт в Word", "outlined", "word"),
            ("Экспорт в Excel", "outlined", "excel"), ("Печать", "outlined", "printer"),
            ("Прикрепить файл", "outlined", "clip"), ("История", "outlined", "history")]
    ax, ay = x + 20, y + 188
    for label, style, ic in acts:
        bw = c.text_w(label, 12) + 46
        if ax + bw > x + w - 24:
            ax = x + 20
            ay += 46
        button(c, ax, ay, bw, 38, label, style, icon=ic, size=12)
        ax += bw + 8
    rows = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in REQUESTS]
    if filtered:
        rows = [r for r in rows if r[3] == 'СПК "Заря"']
    cols = [("№ заявки", 128), ("Дата неиспр.", 108), ("Дата рег.", 104), ("Хозяйство", 168),
            ("Компания", 190), ("Деталь АСЕ", 196), ("Сотрудник РИО", 152), ("Статус", 128)]
    data_grid(c, x + 20, y + 240, w - 40, h - 240 - 20, cols, rows, selected=0, status_col=7,
              row_h=34, header_h=36, font_size=12)
    return c.save(os.path.join(OUT, out))


def request_edit(mode="create", errors: List[str] = None, filled=True, out="d04_edit.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="requests")
    c.text(x + 20, y + 14, "Редактирование заявки" if mode == "edit" else "Создание заявки",
           23, True, (45, 50, 58))
    button(c, x + w - 300, y + 12, 148, 38, "Сохранить", "filled", icon="save", size=13)
    button(c, x + w - 140, y + 12, 116, 38, "Отмена", "outlined", icon="close", size=13)
    card(c, x + 20, y + 58, w - 40, h - 88)
    col1 = x + 44
    col2 = x + (w - 40) / 2 + 16
    fw = (w - 40) / 2 - 48
    R = [y + 90, y + 156, y + 222, y + 288, y + 354]
    field(c, col1, R[0], fw, 48, "Номер заявки", "ЗАЯ-2026-0016", readonly=True)
    field(c, col2, R[0], fw, 48, "Дата регистрации", "07.12.2026", icon="calendar", readonly=True)
    field(c, col1, R[1], fw, 48, "Дата неисправности *", "01.12.2026", icon="calendar", required=True)
    field(c, col2, R[1], fw, 48, "Дата устранения", "05.12.2026" if filled else "", icon="calendar")
    combo(c, col1, R[2], fw, 48, "Хозяйство *", 'СПК "Заря"' if filled else None)
    combo(c, col2, R[2], fw, 48, "Компания *", 'ЗАО "БелАгроМаш"' if filled else None)
    combo(c, col1, R[3], fw, 48, "Деталь АСЕ *", "ASE-002 — Молотильный барабан" if filled else None)
    combo(c, col2, R[3], fw, 48, "Сотрудник РИО *", "Кузнецов Андрей Владимирович" if filled else None)
    combo(c, col1, R[4], fw, 48, "Статус", "Новая")
    described = ("При работе комбайна под нагрузкой появилась повышенная вибрация "
                 "молотильного барабана, наблюдается неравномерный обмолот зерна.") if filled else ""
    dy = y + 424
    c.rrect(col1, dy, w - 88, 70, 4, fill=SURFACE, outline=ERROR if errors else (188, 192, 198),
            width=1.6 if errors else 1)
    c.rect(col1 + 10, dy - 6, c.text_w("Описание неисправности * (минимум 10 символов)", 10.5) + 8, 12,
           fill=SURFACE)
    c.text(col1 + 14, dy - 6, "Описание неисправности * (минимум 10 символов)", 10.5, False,
           ERROR if errors else TEXT2)
    if described:
        words, line, ly = described.split(), "", dy + 12
        for wd in words:
            if c.text_w(line + " " + wd, 13) > w - 88 - 28:
                c.text(col1 + 14, ly, line, 13, False, TEXT)
                ly += 19
                line = wd
            else:
                line = (line + " " + wd).strip()
        c.text(col1 + 14, ly, line, 13, False, TEXT)
    ny = y + 514
    c.rrect(col1, ny, w - 88, 58, 4, fill=SURFACE, outline=(188, 192, 198))
    c.rect(col1 + 10, ny - 6, c.text_w("Примечания", 10.5) + 8, 12, fill=SURFACE)
    c.text(col1 + 14, ny - 6, "Примечания", 10.5, False, TEXT2)
    if filled:
        c.text(col1 + 14, ny + 12, "Требуется выезд специалиста РИО на место эксплуатации техники.",
               13, False, TEXT)
    ay = y + 592
    c.text(col1, ay, "Прикреплённый файл", 12.5, True, TEXT2)
    button(c, col1, ay + 22, 146, 34, "Выбрать файл", "outlined", icon="clip", size=12)
    button(c, col1 + 156, ay + 22, 128, 34, "Удалить файл", "outlined", size=12)
    c.text(col1 + 300, ay + 31, "акт_осмотра_ЗАЯ-2026-0016.pdf" if filled else "файл не выбран",
           12.5, False, TEXT2)
    if errors:
        ey = y + 672
        c.rrect(col1, ey, w - 88, 22 + len(errors) * 20, 4, fill=(253, 236, 236),
                outline=(244, 199, 199))
        c.icon("warning", col1 + 10, ey + 8, 18, ERROR)
        c.text(col1 + 34, ey + 5, "Сохранение невозможно. Исправьте ошибки ввода:", 12.5, True, ERROR)
        for i, e in enumerate(errors):
            c.text(col1 + 34, ey + 26 + i * 20, e, 12, False, ERROR)
    return c.save(os.path.join(OUT, out))


def dictionary(title, key, cols, rows, out, form=None, extra_buttons=None, width=None, view_w=1000, view_h=700):
    c, (x, y, w, h) = ui.app_shell(menu_selected=key)
    c.text(x + 20, y + 18, title, 24, True, (45, 50, 58))
    bx = x + 20
    for label, style, ic in (extra_buttons or [("Добавить", "filled", "plus"),
                                               ("Редактировать", "outlined", "pencil"),
                                               ("Удалить", "outlined", "delete")]):
        bw = c.text_w(label, 12.5) + 52
        button(c, bx, y + 66, bw, 38, label, style, icon=ic, size=12.5)
        bx += bw + 10
    data_grid(c, x + 20, y + 120, w - 40, h - 150, cols, rows, selected=0, row_h=34, header_h=36, font_size=12)
    if form:
        form(c, x, y, w, h)
    return c.save(os.path.join(OUT, out))


def form_card(c, x, y, w, h, title, fields, error=None, select=None, checkbox_label=None, width=560):
    c.rect(x, y, w, h, fill=(80, 90, 100))
    # затемнение через полупрозрачный слой
    from PIL import ImageDraw as ID
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    d2 = ID.Draw(ov)
    d2.rectangle([0, 0, c.img.width, c.img.height], fill=(30, 36, 44, 70))
    c.img = Image.alpha_composite(c.img.convert("RGBA"), ov).convert("RGB")
    c.d = ID.Draw(c.img)
    cx = x + (w - width) / 2
    ch = 130 + len(fields) * 66 + (40 if checkbox_label else 0) + (52 if error else 0)
    cy = y + (h - ch) / 2
    card(c, cx, cy, width, ch, radius=8)
    c.text(cx + 24, cy + 20, title, 18, True, (48, 52, 60))
    fy = cy + 66
    for f in fields:
        kind = f[0]
        if kind == "text":
            field(c, cx + 24, fy, width - 48, 50, f[1], f[2], error=f[3] if len(f) > 3 else None)
        elif kind == "combo":
            combo(c, cx + 24, fy, width - 48, 50, f[1], f[2])
        fy += 66
    if checkbox_label:
        checkbox(c, cx + 24, fy - 10, True, checkbox_label)
        fy += 40
    if error:
        c.rrect(cx + 24, fy - 6, width - 48, 42, 4, fill=(253, 236, 236), outline=(244, 199, 199))
        c.icon("warning", cx + 32, fy + 2, 17, ERROR)
        c.text(cx + 56, fy + 1, error, 12, False, ERROR)
        c.text(cx + 56, fy + 19, "Исправьте данные и повторите сохранение.", 11, False, (150, 60, 60))
    button(c, cx + width - 268, cy + ch - 52, 108, 36, "Отмена", "outlined", size=12.5)
    button(c, cx + width - 150, cy + ch - 52, 126, 36, "Сохранить", "filled", size=12.5)


def companies(form=False, duplicate=False, out="d06_companies.png"):
    rows = [[r[0], r[1], r[2], r[3], r[4]] for r in COMPANIES]
    def f(c, x, y, w, h):
        form_card(c, x, y, w, h, "Добавление компании",
                  [("text", "Наименование *", 'ООО "АгроТехСервис"' if duplicate else ""),
                   ("text", "Адрес", ""), ("text", "Телефон", ""), ("text", "Email", "")],
                  error="Компания с таким наименованием уже существует." if duplicate else None)
    return dictionary("Справочник: Компании", "companies",
                      [("ID", 70), ("Наименование", 330), ("Адрес", 300), ("Телефон", 180), ("Email", 260)],
                      rows, out, form=f if form else None)


def farms(out="d07_farms.png"):
    rows = [[r[0], r[1], r[2], r[3], r[4]] for r in FARMS]
    return dictionary("Справочник: Хозяйства", "farms",
                      [("ID", 70), ("Наименование", 260), ("Адрес", 360), ("Контактное лицо", 250), ("Телефон", 180)],
                      rows, out)


def details(out="d08_details.png"):
    rows = [[r[0], r[1], r[2], r[3]] for r in DETAILS]
    return dictionary("Справочник: Детали АСЕ", "details",
                      [("ID", 80), ("Код", 200), ("Наименование", 420), ("Категория", 300)], rows, out)


def employees(out="d09_employees.png"):
    rows = [[r[0], r[1], r[2], r[3], r[4]] for r in EMPLOYEES]
    return dictionary("Справочник: Сотрудники РИО", "employees",
                      [("ID", 70), ("Табельный номер", 180), ("ФИО", 380), ("Должность", 280), ("Телефон", 180)],
                      rows, out)


def users(form=False, out="d10_users.png"):
    rows = [[u[0], u[1], u[2], u[3], "Да" if u[4] else "Нет"] for u in USERS]
    def f(c, x, y, w, h):
        form_card(c, x, y, w, h, "Добавление пользователя",
                  [("text", "Логин *", ""), ("text", "Пароль", ""), ("text", "ФИО *", ""),
                   ("combo", "Роль", "Оператор")], checkbox_label="Учётная запись активна")
    return dictionary("Управление пользователями", "users",
                      [("ID", 70), ("Логин", 200), ("ФИО", 420), ("Роль", 200), ("Активен", 120)],
                      rows, out, form=f if form else None)


def status_change(out="d11_status.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="requests")
    c.text(x + 20, y + 18, "Заявки на гарантийное обслуживание", 24, True, (45, 50, 58))
    rows = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in REQUESTS]
    cols = [("№ заявки", 128), ("Дата неиспр.", 108), ("Дата рег.", 104), ("Хозяйство", 168),
            ("Компания", 190), ("Деталь АСЕ", 196), ("Сотрудник РИО", 152), ("Статус", 128)]
    data_grid(c, x + 20, y + 62, w - 40, h - 92, cols, rows, selected=1, status_col=7, row_h=34,
              header_h=36, font_size=12)
    # модальное окно «Смена статуса заявки» (480x320)
    from PIL import ImageDraw as ID
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    d2 = ID.Draw(ov)
    d2.rectangle([0, 0, c.img.width, c.img.height], fill=(30, 36, 44, 80))
    c.img = Image.alpha_composite(c.img.convert("RGBA"), ov).convert("RGB")
    c.d = ID.Draw(c.img)
    mw, mh = 480, 320
    mx, my = x + (w - mw) / 2, y + (h - mh) / 2 - 20
    c.rrect(mx + 3, my + 5, mw, mh, 8, fill=(140, 146, 154))
    c.rrect(mx, my, mw, mh, 8, fill=(247, 248, 250), outline=(190, 195, 202))
    c.rect(mx, my, mw, 31, fill=(240, 242, 245))
    c.icon("swap", mx + 10, my + 8, 15, PRIMARY)
    c.text(mx + 32, my + 9, "Смена статуса заявки", 11.5, False, (60, 64, 72))
    c.rect(mx + mw - 34, my, 34, 30, fill=(232, 17, 35))
    c.line(mx + mw - 23, my + 11, mx + mw - 13, my + 21, fill=ON_PRIMARY, width=1.4)
    c.line(mx + mw - 13, my + 11, mx + mw - 23, my + 21, fill=ON_PRIMARY, width=1.4)
    c.text(mx + 24, my + 48, "Смена статуса заявки", 19, True, (48, 52, 60))
    combo(c, mx + 24, my + 92, mw - 48, 52, "Новый статус", "Одобрена")
    c.rrect(mx + 24, my + 168, mw - 48, 78, 4, fill=SURFACE, outline=(188, 192, 198))
    c.text(mx + 38, my + 160, "Комментарий / причина отклонения", 10.5, False, TEXT2)
    c.text(mx + 38, my + 180, "Гарантийный случай подтверждён, замена", 12.5, False, TEXT)
    c.text(mx + 38, my + 199, "детали согласована с РИО.", 12.5, False, TEXT)
    button(c, mx + mw - 266, my + mh - 56, 108, 36, "Отмена", "outlined", size=12.5)
    button(c, mx + mw - 150, my + mh - 56, 126, 36, "Применить", "filled", size=12.5)
    return c.save(os.path.join(OUT, out))


def history(out="d12_history.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="requests")
    rows = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in REQUESTS]
    cols = [("№ заявки", 128), ("Дата неиспр.", 108), ("Дата рег.", 104), ("Хозяйство", 168),
            ("Компания", 190), ("Деталь АСЕ", 196), ("Сотрудник РИО", 152), ("Статус", 128)]
    data_grid(c, x + 20, y + 62, w - 40, h - 92, cols, rows, selected=1, status_col=7, row_h=34,
              header_h=36, font_size=12)
    from PIL import ImageDraw as ID
    ov = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    d2 = ID.Draw(ov)
    d2.rectangle([0, 0, c.img.width, c.img.height], fill=(30, 36, 44, 80))
    c.img = Image.alpha_composite(c.img.convert("RGBA"), ov).convert("RGB")
    c.d = ID.Draw(c.img)
    mw, mh = 800, 450
    mx, my = x + (w - mw) / 2, y + (h - mh) / 2 - 10
    c.rrect(mx + 3, my + 5, mw, mh, 8, fill=(140, 146, 154))
    c.rrect(mx, my, mw, mh, 8, fill=(247, 248, 250), outline=(190, 195, 202))
    c.rect(mx, my, mw, 31, fill=(240, 242, 245))
    c.icon("history", mx + 10, my + 8, 15, PRIMARY)
    c.text(mx + 32, my + 9, "История изменений заявки", 11.5, False, (60, 64, 72))
    c.rect(mx + mw - 34, my, 34, 30, fill=(232, 17, 35))
    c.line(mx + mw - 23, my + 11, mx + mw - 13, my + 21, fill=ON_PRIMARY, width=1.4)
    c.line(mx + mw - 13, my + 11, mx + mw - 23, my + 21, fill=ON_PRIMARY, width=1.4)
    c.text(mx + 16, my + 44, "История изменений заявки ЗАЯ-2026-0014", 17, True, (48, 52, 60))
    rows = [
        ["12.09.2026 14:00:05", "Иванов Иван Иванович", "Новая", "Новая", "Заявка создана."],
        ["16.09.2026 09:00:41", "Иванов Иван Иванович", "Новая", "В работе", "Принята в работу, назначен исполнитель."],
        ["16.09.2026 09:14:02", "Петрова Анна Сергеевна", "В работе", "Одобрена", "Гарантийный случай подтверждён."],
        ["25.09.2026 16:30:12", "Лебедева Ирина Васильевна", "Одобрена", "Выполнена", "Барабан заменён, дефект устранён."],
    ]
    data_grid(c, mx + 16, my + 78, mw - 32, 260,
              [("Дата/время", 160), ("Пользователь", 200), ("Было", 110), ("Стало", 110), ("Комментарий", 172)],
              rows, row_h=34, header_h=36, font_size=11.5)
    button(c, mx + mw - 128, my + mh - 54, 112, 36, "Закрыть", "filled", size=12.5)
    return c.save(os.path.join(OUT, out))


def reports(out="d13_reports.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="reports")
    c.text(x + 20, y + 18, "Отчёты", 24, True, (45, 50, 58))
    card(c, x + 20, y + 62, w - 40, 112)
    field(c, x + 36, y + 90, 150, 46, "Дата с", "01.01.2026", icon="calendar", readonly=True)
    field(c, x + 200, y + 90, 150, 46, "Дата по", "07.12.2026", icon="calendar", readonly=True)
    combo(c, x + 364, y + 90, 160, 46, "Статус", "Все статусы")
    combo(c, x + 538, y + 90, 200, 46, "Хозяйство", "Все хозяйства")
    combo(c, x + 752, y + 90, 200, 46, "Компания", "Все компании")
    button(c, x + 972, y + 94, 220, 38, "Сформировать предпросмотр", "filled", size=11.5)
    button(c, x + 1204, y + 94, 150, 38, "Экспорт в Word", "outlined", icon="word", size=11.5)
    button(c, x + 1366, y + 94, 150, 38, "Экспорт в Excel", "outlined", icon="excel", size=11.5)
    # сводка
    cw = (w - 40 - 3 * 12) / 4
    cards = [("Всего заявок", "15", TEXT), ("Выполнено", "5", SUCCESS),
             ("Процент выполнения", "33,3 %", TEXT), ("Среднее время устранения (дн.)", "11,4", TEXT)]
    for i, (label, val, col) in enumerate(cards):
        cx = x + 20 + i * (cw + 12)
        card(c, cx, y + 186, cw, 92)
        c.text(cx + 18, y + 202, label, 12.5, False, TEXT2)
        c.text(cx + 18, y + 226, val, 27, True, col)
    card(c, x + 20, y + 290, w - 40, h - 290 - 20)
    c.text(x + 40, y + 306, "Предпросмотр заявок", 14, True, (60, 66, 74))
    rows = [[r[0], r[2], r[3], r[4], r[5], r[7]] for r in REQUESTS]
    data_grid(c, x + 40, y + 338, w - 80, h - 338 - 40,
              [("№ заявки", 150), ("Дата регистрации", 150), ("Хозяйство", 220), ("Компания", 230),
               ("Деталь", 250), ("Статус", 130)], rows, row_h=30, header_h=34, font_size=12, status_col=5)
    return c.save(os.path.join(OUT, out))


def settings(out="d14_settings.png"):
    c, (x, y, w, h) = ui.app_shell(menu_selected="settings")
    c.text(x + 20, y + 18, "Настройки", 24, True, (45, 50, 58))
    card(c, x + 20, y + 66, 860, 120)
    c.text(x + 40, y + 82, "Оформление", 14.5, True, (60, 66, 74))
    c.text(x + 40, y + 114, "Тёмная тема", 13, False, TEXT)
    switch(c, x + 160, y + 112, False)
    c.text(x + 40, y + 146, "Переключение между светлой и тёмной темой Material Design.", 12, False, TEXT2)
    card(c, x + 20, y + 200, 860, 176)
    c.text(x + 40, y + 216, "Резервное копирование базы данных", 14.5, True, (60, 66, 74))
    c.text(x + 40, y + 248, "Создаёт резервную копию базы данных SQL Server (.bak) в выбранной папке.", 12.5, False, TEXT2)
    button(c, x + 40, y + 276, 268, 40, "Создать резервную копию БД", "filled", icon="db", size=12.5)
    c.text(x + 40, y + 332, "Последняя копия: D:\\Backup\\GomselmashWarranty_backup_20261207_143215.bak",
           12, False, TEXT2)
    card(c, x + 20, y + 392, 860, 138)
    c.text(x + 40, y + 408, "О программе", 14.5, True, (60, 66, 74))
    c.text(x + 40, y + 438, "Система автоматизации гарантийного обслуживания техники ОАО «Гомсельмаш»", 13, False, TEXT)
    c.text(x + 40, y + 464, "Версия: 1.0.0", 12.5, False, TEXT2)
    c.text(x + 40, y + 488, "Платформа: .NET 10, WPF, MVVM, EF Core, SQL Server", 12.5, False, TEXT2)
    return c.save(os.path.join(OUT, out))


# ------------------------------------------------ сообщения и ошибки -------

def login_error(out="d15_login_error.png"):
    out_path = os.path.join(OUT, out)
    login(error="Неверный логин или пароль, либо учётная запись отключена.", out=out)
    return out_path


def msg_company_delete(out="t_company_delete.png"):
    """Рисунок 4.9 — защита внешнего ключа."""
    companies()
    img = Image.open(os.path.join(OUT, "d06_companies.png")).convert("RGB")
    c = message_box(img, (1500, 900), "Удаление",
                    "Невозможно удалить компанию: существуют связанные заявки.",
                    kind="error")
    return c.save(os.path.join(OUT, out))


def msg_saved(out="d16_saved.png"):
    request_edit(mode="edit", filled=True)
    img = Image.open(os.path.join(OUT, "d04_edit.png")).convert("RGB")
    c = message_box(img, (1500, 900), "Сохранение", "Заявка успешно обновлена.", kind="success")
    return c.save(os.path.join(OUT, out))


def msg_backup(out="d17_backup.png"):
    settings()
    img = Image.open(os.path.join(OUT, "d14_settings.png")).convert("RGB")
    c = message_box(img, (1500, 900), "Резервное копирование",
                    "Резервная копия успешно создана:\nD:\\Backup\\GomselmashWarranty_backup_20261207_143215.bak",
                    kind="success")
    return c.save(os.path.join(OUT, out))


def validation_empty(out="t_empty_field.png"):
    """Рисунок 4.7 — пустое поле."""
    return request_edit(mode="create", filled=False,
                        errors=["Выберите хозяйство.", "Выберите деталь АСЕ.",
                                "Описание неисправности должно содержать минимум 10 символов."],
                        out=out)


def validation_duplicate(out="t_duplicate.png"):
    """Рисунок 4.8 — дубликат уникального поля."""
    return companies(form=True, duplicate=True, out=out)


def both_empty_and_duplicate():
    validation_empty()
    validation_duplicate()
