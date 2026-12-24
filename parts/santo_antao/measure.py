# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights of the two plots, printed. Needs parts/sao_domingos/cache/scan.npz (made by its study.py), our z = height above sea - 10.3.
uv run -q --with numpy --with shapely python parts/santo_antao/measure.py"""
import json, pathlib, sys
import numpy as np, shapely
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'parts/sao_domingos'))
import study as S
WAYS = {w['id']: w for w in json.loads((ROOT / 'parts/sao_domingos/data/osm.json').read_text())['ways']}
GROUND, TOP = S.read('ground'), S.read('top')
COLISEU, ALENTEJO, CHURCH, HOUSE = 96390844, 96299647, 96390848, 96192098      # HOUSE: over the passage
def outline(i): return shapely.Polygon(WAYS[i]['p'])
def inside(i, step=.5):
    p = outline(i).buffer(-1); a, b, c, d = p.bounds; x, y = np.meshgrid(np.arange(a, c, step), np.arange(b, d, step)); k = shapely.contains_xy(p, x, y); return x[k], y[k]
if __name__ == '__main__':
    for n, i in (('Coliseu', COLISEU), ('Alentejo', ALENTEJO), ('Sao Luis', CHURCH)):
        x, y = inside(i); g, t = S.at(GROUND, x, y), S.at(TOP, x, y); k = np.nanargmax(t)
        print(n, 'm2', round(outline(i).area), 'ground', np.nanpercentile(g, [2, 50, 98]).round(1), 'top', np.nanpercentile(t, [2, 10, 25, 50, 75, 90, 98]).round(1), 'highest', round(float(t[k]), 1), 'at', x[k], y[k])
    x, y = inside(COLISEU); t = S.at(TOP, x, y); r = t > 30; cx, cy = x[r].mean(), y[r].mean(); print('dome centre', round(cx, 1), round(cy, 1))
    for q in range(0, 34, 2):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); v = S.at(TOP, cx + q * np.cos(a), cy + q * np.sin(a)); print(q, np.nanpercentile(v, [10, 50, 90]).round(1), end=' | ')
    print(); print('Alentejo roof map, top z every 2 m (rows from north to south)')
    p = outline(ALENTEJO); xs = np.arange(8, 61, 2.); print('y\\x ', *(f'{v:3.0f}' for v in xs))
    for yy in np.arange(263, 213, -2.): print(f'{yy:4.0f}', *(f'{float(S.at(TOP, v, yy)):3.0f}' if p.contains(shapely.Point(v, yy)) else '  .' for v in xs))
