# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kerb lines between Largo de Camões and Cais do Sodré -> parts/alecrim/data/kerb.json, parts/sao_carlos/data/kerb.json, for kerb.js.
uv run -q --with numpy --with pillow --with "shapely>=2.1" python parts/kerb/alecrim.py [--dry]
Road edges from the finished floors. Sides from photos: Rua do Alecrim geo-098 (west side), Rua das Flores geo-061 (east side), António Maria Cardoso away from the tram. The others: the wider half."""
import json, math, pathlib, random, re, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
D = pathlib.Path(__file__).resolve().parent; P = D.parent; sys.path.insert(0, str(D / 'trial')); from floor import floor
J = lambda p: json.loads((P / p).read_text())
AREA = {p: Polygon(J(f'{p}/place.json')['outline']) for p in ('alecrim', 'sao_carlos')}
WAYS = {'Rua do Alecrim': [[-585.3, -636.3], [-585.0, -635.7], [-581.2, -625.8], [-578.8, -620.0], [-569.1, -597.8], [-565.8, -590.1], [-555.4, -565.3], [-550.5, -555.6], [-547.8, -549.8], [-546.2, -546.2], [-541.3, -535.5], [-538.7, -529.7], [-527.0, -503.2], [-501.4, -445.0], [-499.2, -440.0], [-463.6, -359.1], [-460.2, -351.3], [-445.7, -318.3], [-442.1, -310.0], [-419.9, -259.8]], 'Rua das Flores': [[-459.8, -248.2], [-460.5, -259.3], [-465.5, -272.2], [-468.7, -275.7], [-479.1, -303.0], [-488.0, -326.0], [-495.8, -345.8], [-497.4, -349.7], [-528.6, -428.3], [-530.9, -432.0], [-534.2, -437.4], [-570.9, -502.3], [-572.2, -504.3], [-573.7, -506.2], [-574.8, -507.5], [-587.5, -523.0], [-589.5, -526.5], [-590.4, -527.9]], 'Rua António Maria Cardoso': [[-360.8, -267.0], [-363.9, -274.3], [-395.7, -347.8], [-423.1, -408.3], [-438.8, -444.4], [-452.7, -475.6], [-466.6, -505.6], [-468.9, -510.5], [-469.8, -513.3], [-470.2, -515.8], [-470.2, -518.4], [-469.7, -522.2], [-468.8, -524.3]], 'Rua Serpa Pinto': [[-355.6, -560.1], [-355.4, -558.8], [-354.4, -553.1], [-350.1, -537.6], [-317.6, -380.1], [-316.0, -373.1], [-308.5, -336.3], [-296.0, -276.2], [-295.5, -268.7], [-285.3, -217.0], [-283.7, -208.2], [-283.0, -205.0], [-282.3, -203.9], [-281.4, -203.2], [-280.1, -202.7]], 'Rua dos Duques de Bragança': [[-423.9, -560.7], [-419.6, -545.3], [-419.1, -543.7], [-417.5, -539.1], [-413.4, -527.7], [-409.2, -517.0], [-405.8, -509.5], [-397.0, -486.2], [-377.5, -435.4]], 'Rua Capelo': [[-203.4, -408.0], [-208.5, -406.6], [-283.0, -383.4], [-316.0, -373.1]]}      # middle lines from the map (OpenStreetMap)
ROAD = shapely.simplify(shapely.union_all([shapely.union_all(shapely.polygons(np.concatenate([v for k, v in floor(p).items() if re.search(r'(ground|floor)_(asphalt|sett)', k)])[:, :, :2])).buffer(.04) for p in AREA]), .02)
def edges(name):      # every metre: [s, x, y, dx, dy, metres to the road's edge left, right]
    l = LineString(WAYS[name]); out = []
    for s in np.arange(1, l.length, 1.):
        a, b, p = l.interpolate(max(0, s - 1.5)), l.interpolate(min(l.length, s + 1.5)), l.interpolate(s); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); w = []
        for k in (1, -1): g = ROAD.intersection(LineString([(p.x, p.y), (p.x - d[1] * k * 14, p.y + d[0] * k * 14)])); g = [q for q in getattr(g, 'geoms', [g]) if q.distance(p) < .05 and q.length > .1]; w.append(g[0].length if g else 0)
        out.append([float(v) for v in (s, p.x, p.y, *d, *w)])
    return out
# street: (left or right of the measured line, from, to (metres), share of bays taken, share of vans, metres between bollards)
ROWS = {'Rua do Alecrim': [('L', 212, 411, .85, .05, 0)], 'Rua das Flores': [('L', 100, 285, .85, .04, 0), ('R', 100, 285, 0, 0, 2.4)], 'Rua António Maria Cardoso': [('L', 30, 272, .85, .04, 0)],
        'Rua Serpa Pinto': [('L', 10, 330, .8, .05, 0)], 'Rua dos Duques de Bragança': [('L', 28, 124, .8, 0, 0)], 'Rua Capelo': [('L', 8, 112, .8, 0, 0)]}
FREE = [[-395.5, -348, 3], [-412, -392, 3.5]]      # mouth of Travessa dos Teatros, door of the São Luiz theatre
out = {p: [] for p in AREA}
for name, rows in ROWS.items():
    for side, a, b, full, vans, posts in rows:
        k = 1 if side == 'L' else -1; run = []; runs = []
        for s, x, y, dx, dy, L, R in edges(name) + [[1e9, 0, 0, 1, 0, 0, 0]]:
            w = L if side == 'L' else R; q = (x - dy * k * w, y + dx * k * w); home = next((p for p in AREA if AREA[p].contains(Point(q)) and AREA[p].contains(Point(x, y))), None)
            if run and (not (a <= s <= b) or home != run[0][2] or abs(w - run[-1][1]) > .25 or L + R < 5.4): runs.append(run); run = []
            if a <= s <= b and home and L + R >= 5.4 and w < 6.6: run.append((q, w, home))
        for i, r in enumerate(runs):
            if len(r) < 14: continue
            l = [[round(v, 2) for v in p] for p in LineString([q for q, *_ in r]).simplify(.06).coords]; l = l[::-1] if side == 'L' else l; long = LineString(l).length; print(f'{r[0][2]:11} {name} {side} {long:.0f} m', l[0], l[-1])      # road on the left of the line
            if not full: out[r[0][2]].append(dict(line=l, cars=False, signs=[], bollards=posts)); continue
            out[r[0][2]].append(dict(line=l, full=full, vans=vans, bikes=.05, ends=5, out=.08, free=[q for q in FREE if LineString(l).distance(Point(q[:2])) < 9], seed=i, signs=[dict(at=2.2, kind='parking')] + ([dict(at=round(long / 2), kind='parking')] if long > 60 else []), bins=[dict(at=round(long * .55), n=2)] if long > 30 else []))
# iron covers in the road, where no rail runs: metres to the left of the middle line, from and to; radius
COVERS = {'Rua do Alecrim': (-1.0, .1), 'Rua das Flores': (-1.1, .4), 'Rua António Maria Cardoso': (.2, 1.4), 'Rua Serpa Pinto': (-.9, 1.1), 'Rua dos Duques de Bragança': (-.75, -.6), 'Rua Capelo': (-1.8, .6)}; covers = {p: [] for p in AREA}; r = random.Random(7)
ZEBRA = dict(alecrim=[[[-503.2, -438.3], [-495.7, -441.6]], [[-467.4, -357.6], [-460, -360.6]]], sao_carlos=[[[-357.2, -552.5], [-351.7, -553.6]]])      # crossings of the map
for name, (lo, hi) in COVERS.items():
    E = edges(name); s = 6 + r.random() * 9
    while s < len(E):
        _, x, y, dx, dy, *_ = E[int(s)]; o = r.uniform(lo, hi); q = Point(x - dy * o, y + dx * o); s += r.uniform(11, 27)
        for p in AREA:
            if AREA[p].buffer(-1).contains(q) and ROAD.contains(q.buffer(.5)): covers[p].append([round(q.x, 2), round(q.y, 2), r.choice([.3, .33, .33, .4])])
print({p: len(c) for p, c in covers.items()}, 'covers')
for p, lines in out.items(): (P / p / 'data/kerb.json').write_text(json.dumps(dict(open=.2, lines=lines, covers=covers[p], zebra=ZEBRA[p]), separators=(',', ':'))) if '--dry' not in sys.argv else None
