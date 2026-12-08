import sys; sys.path.insert(0,'report')
from gen.blocks import *
from lib.layout import PageLayout
from lib.docxbuild import DocBuilder
pl=PageLayout(W,H)
h=H1("Введение"); pl.add(h)
for i in range(8):
    pl.add(P("Тестовый абзац номер %d. "%i + "Слово "*150))
g=IMG('d01_login.png', 11.0, None); pl.add(g)
pl.add(FIGCAP("Рисунок Д.1 – Окно авторизации системы"))
pl.add(P("Текст после рисунка "*60))
tb=TAB(["Имя поля","Тип данных","Описание подлиннее"],[["Id","int","PK, идентификатор записи"],["Name","nvarchar(200)","Наименование компании"]],[4.0,3.5,8.0],caption="Таблица 4.1 – Структура таблицы Users")
for b in tb: pl.add(b)
for b in pl.blocks:
    if b.kind=='p': b.layout(W)
    elif b.kind=='table': b.layout(W)
n=pl.resolve(first_page=3)
print('pages', n)
DocBuilder(pl.blocks).build('/tmp/test.docx')
print('ok')
