# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kerb lines of the three streets of the Baixa that have no session of their own -> next/<place>/kerb.json, for kerb.js. Edges from the finished floors, sides from the photos named below.
uv run -q --with numpy --with "shapely>=2.1" --with pillow python parts/kerb/rows.py"""
import json, math, pathlib, re, sys
import numpy as np, shapely
from shapely import LineString
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D / 'trial')); from floor import floor
def blocks(place, rx, x, y0, y1, wide, east):
    """stretches of one kerb between two crossings, south to north: [(x, y)]; wide: the road there, more is a crossing"""
    T = np.concatenate([v for k, v in floor(place).items() if re.search(rx, k)]); R = shapely.union_all(shapely.polygons(T[:, :, :2])).buffer(.03); out, run = [], []
    for y in np.arange(y0, y1, 1.):
        g = R.intersection(LineString([(x[0], y), (x[1], y)])); g = [q.bounds for q in getattr(g, 'geoms', [g]) if not q.is_empty and q.length > 3]; ok = len(g) >= 1 and wide[0] < g[0][2] - g[0][0] < wide[1]
        if ok: run.append((g[0][2] - .03 if east else g[0][0] + .03, float(y)))
        if (not ok or y + 1 >= y1) and run:
            if len(run) > 12: out.append([[round(v, 2) for v in p] for p in LineString(run).simplify(.06).coords])
            run = []
    return out
down = lambda l: l[::-1]
def gaps(lines, zebras): return [[round(x, 1), round(y, 1), 5.5] for x, y in zebras]
long = lambda l: math.dist(l[0], l[-1])
def write(place, open_, lines):
    p = D / 'next' / place; p.mkdir(parents=True, exist_ok=True); (p / 'kerb.json').write_text(json.dumps(dict(open=open_, lines=lines), separators=(',', ':'))); print(place, [(l.get('cars', 'along'), [round(v) for v in l['line'][0]], round(long(l['line']))) for l in lines])
# Rua dos Sapateiros north: photo 1016 (from the south): van and cars on the west side facing south, bins on the east pavement; 1025: P signs west, two-wheelers in the painted bay (there already)
w = blocks('sapateiros', 'sett|polished|white|stains', (-4.5, 4.5), -169, -130, (5, 6), False)[0]; e = blocks('sapateiros', 'sett|polished|white|stains', (-4.5, 4.5), -169, -112, (5, 6), True)[0]
write('sapateiros', .0, [dict(line=down(w), seed=4, full=.92, vans=.16, bikes=0, ends=1.5, signs=[dict(at=1, kind='parking'), dict(at=20, kind='parking')]), dict(line=e, cars=False, signs=[], bins=[dict(at=-138 - e[0][1] - 3.4 * 2.3, n=3), dict(at=-138 - e[0][1] - 1.6, n=2)])])
# Rua dos Fanqueiros: photos 00 and 14: cars on the east side facing north, P signs; 18: in the two southern blocks on the west side facing south; 07: green bins on the pavement; 14, 18: bollards at the corners
Z = [[float(np.mean([p[0] for p in z])), float(np.mean([p[1] for p in z]))] for z in json.loads((D.parent / 'fanqueiros/data/tracks.json').read_text())['zebra']] + [[182.6, -194.7]]      # and the steps of Rua de Santa Justa
E = blocks('fanqueiros', 'asphalt|floor_sett$|rail|wline', (165, 190), -490, -122, (7, 7.8), True); W = blocks('fanqueiros', 'asphalt|floor_sett$|rail|wline', (165, 190), -636, -508, (7, 8.6), False)
corner = lambda l: [dict(at=2.2, kind='parking')] + ([dict(at=long(l) / 2, kind='parking')] if long(l) > 60 else [])
write('fanqueiros', .1, [dict(line=l, full=.86, vans=0, bikes=0, out=.08, free=gaps(l, Z), signs=corner(l), bins=[dict(at=long(l) * .55, n=2 + i % 2), dict(at=6, kind='litter')]) for i, l in enumerate(E)] + [dict(line=down(l), full=.86, vans=0, bikes=0, out=.08, free=gaps(l, Z), signs=corner(l), bins=[dict(at=long(l) * .4, n=2), dict(at=5, kind='litter')]) for l in W])
# Rua da Madalena: photos 01, 09, 17, 19: one row on the east side facing north; bollards on both sides stand already; 01: no parking at the corner, then P, crossing sign; 19: bin on the west side
E = blocks('madalena', 'asphalt|floor_sett', (205, 231), -646, -100, (6, 7.1), True); W = blocks('madalena', 'asphalt|floor_sett', (205, 231), -646, -100, (6, 7.1), False)
# seed 31: one shape in the first 40 m, every other shape there costs 6 draws in the view from the south end (258 of 250)
write('madalena', .1, [dict(line=l, seed=0 if i else 31, full=.85, vans=0, bikes=0, ends=7, signs=[dict(at=1.5, kind='no_parking'), dict(at=7, kind='parking')] + ([dict(at=long(l) / 2, kind='parking')] if long(l) > 60 else []), bins=[dict(at=long(l) * .5, n=2)]) for i, l in enumerate(E)] + [dict(line=down(l), cars=False, signs=[dict(at=3, kind='no_parking')], bins=[dict(at=long(l) * .35, kind='litter')]) for l in W if long(l) > 25])
