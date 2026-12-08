import sys, os
sys.path.insert(0,'report')
from build import build_page_layout, layout_all
import preview
pl, body = build_page_layout()
n = layout_all(pl)
# пересобрать ops через flow (resolve уже вызван)
n = pl.flow(first_page=3)
print('pages', n, 'ops', len(pl.ops))
pages = [int(a) for a in sys.argv[1:]] or list(range(3, 12))
preview.render(pl, pages, 'report/preview')
print('rendered', pages)
