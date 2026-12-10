#!/usr/bin/env python3
"""
Сборка одного автономного HTML-файла: вся игра (стили, скрипты, шрифты, картинки)
упаковывается в один index-standalone.html, который можно открыть двойным кликом
или отправить одним файлом.

Запуск:  python3 build.py
"""
from pathlib import Path
import base64
import mimetypes
import re

ROOT = Path(__file__).parent
HTML = ROOT / 'index.html'
OUT = ROOT / 'index-standalone.html'


def data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    if path.suffix == '.woff2':
        mime = 'font/woff2'
    if path.suffix == '.webp':
        mime = 'image/webp'
    mime = mime or 'application/octet-stream'
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def read(p: Path) -> str:
    return p.read_text(encoding='utf-8')


def main() -> None:
    html = read(HTML)

    # 1. стили: fonts.css + styles.css, шрифты внутрь
    fonts_css = read(ROOT / 'assets/fonts/fonts.css')
    for woff in (ROOT / 'assets/fonts').glob('*.woff2'):
        fonts_css = fonts_css.replace(f"url('{woff.name}')", f"url('{data_uri(woff)}')")

    styles = read(ROOT / 'styles.css')
    # логотип-ослик из favicon
    css = fonts_css + '\n' + styles
    html = html.replace(
        '<link rel="stylesheet" href="assets/fonts/fonts.css">\n<link rel="stylesheet" href="styles.css">',
        f'<style>\n{css}\n</style>',
    )

    # 2. favicon внутрь файла
    fav = (ROOT / 'favicon.svg').read_text(encoding='utf-8')
    html = html.replace('href="favicon.svg"', f'href="data:image/svg+xml;base64,{base64.b64encode(fav.encode()).decode()}"')

    # 3. модули -> один классический скрипт
    assets_js = read(ROOT / 'js/assets.js')
    data_js = read(ROOT / 'js/data.js')
    game_js = read(ROOT / 'js/game.js')

    assets_js = re.sub(r'^export const ', 'const ', assets_js, flags=re.M)
    data_js = re.sub(r'^export const ', 'const ', data_js, flags=re.M)
    game_js = re.sub(r"^import .*?;\n", '', game_js, flags=re.M | re.S)

    bundle = '(function () {\n"use strict";\n' + assets_js + '\n' + data_js + '\n' + game_js + '\n})();\n'
    html = html.replace('<script type="module" src="js/game.js"></script>', f'<script>\n{bundle}</script>')

    # 4. картинки внутрь файла
    for img in (ROOT / 'assets').glob('*.webp'):
        html = html.replace(f'assets/{img.name}', data_uri(img))

    OUT.write_text(html, encoding='utf-8')
    size = OUT.stat().st_size / 1024 / 1024
    print(f'Готово: {OUT.name} — {size:.2f} МБ')


if __name__ == '__main__':
    main()
