# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts of the place for parts/chiado/rows.js and plain bodies behind them: data/houses.json, data/bodies.json. After ground.py.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/principe_real/houses.py; node parts/chiado/rows.check.mjs parts/principe_real/data/houses.json
Lines from the map, feet and eaves from the laser; colours, floors and windows by house in LOOK (docs/city/principe-real.md, section 4). Names on shops are trade words only."""
import json, pathlib
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import Polygon, Point, LineString
HERE = pathlib.Path(__file__).resolve().parent; MAP = {w['id']: w for w in json.loads((HERE / 'data/map.json').read_text())['ways']}; base = shapely.from_wkt((HERE / 'cache/base.wkt').read_text()); L = np.load(HERE / 'data/scan.npz'); x0, _, y0, _ = L['box']
at = lambda f, p: nd.map_coordinates(np.nan_to_num(L[f].astype(float), nan=60.), [np.atleast_2d(p)[:, 1] - y0, np.atleast_2d(p)[:, 0] - x0], order=1, mode='nearest')
PALACE = 96494535      # by hand (palace.py); here only a plain body for as long as its file is missing
RING = {1227214578: [(-602.0, 455.0), (-609.2, 460.3), (-611.6, 461.2), (-613.9, 459.9), (-615.6, 453.4), (-614.3, 452.3), (-610.4, 448.6), (-607.7, 447.9)],      # the rounded corners as short straight pieces
        96494500: [(-591.99, 484.0), (-577.9, 490.8), (-575.4, 492.03), (-573.2, 490.3), (-567.3, 485.4), (-578.43, 470.4), (-581.62, 465.42)],      # without the strip over the Arco do Evaristo: STRIP
        96494656: [(-605.4, 444.6), (-602.0, 441.9), (-600.2, 432.4), (-601.9, 426.4), (-591.8, 424.2), (-588.3, 438.6), (-587.6, 441.3), (-588.9, 445.4), (-599.3, 453.0)]}
# roof: attic is dark grey slate, mansard is clay tiles. Window rows from the first floor up: (window, balcony, railing). low: a row of windows on the ground floor too, with the door in the middle part; parts: (share of the width, windows, door?)
A = lambda *k: list(k); fe, ft, fc, re, sg, lo = ('fr', 'e', 'bars'), ('fr', 'e', 'lace'), ('fr', 'c', 'bars'), ('re', None), ('sg', None), ('lo', None)
LOOK = {
 96494611: dict(top=77.2, plaster='e9dfc6', stone='ddd5c4', joinery='green', age='fresh', wear=.12, roof='tile', pitch=2.9, kinds=A(fe, re, sg), low='re'),
 96494525: dict(top=77.2, plaster='d9c7a4', stone='d6cdb9', joinery='white', age='streaks', wear=.25, roof='tile', pitch=3.2, kinds=A(('fr', 'c', 'lace'), re), low='re', parts=[(.38, 2, 0), (.24, 1, 1), (.38, 2, 0)]),
 96494508: dict(top=77.4, plaster='dba99d', stone='efebe0', joinery='white', age='fresh', wear=.12, roof='mansard', balustrade=True, dorm=[0, 1], pitch=3.1, kinds=A(('hb', 'c', 'lace'), ('hb', 'e', 'lace')), low='bra', quoin=1, parts=[(.38, 3, 0), (.24, 2, 1), (.38, 3, 0)]),
 96494629: dict(top=78.1, plaster='e0a596', stone='e4ddcf', joinery='green', age='streaks', wear=.2, roof='attic', pitch=3.2, dorm=[1, 3], kinds=A(fe, lo, sg), shops='shhsh'),
 96753816: dict(top=81.4, plaster='e6d6b4', stone='d9d1c0', joinery='white', age='streaks', wear=.25, roof='tile', pitch=2.9, kinds=A(('fr', 'c', 'bars'), fe, re, sg), shops=['d', 'h', 'c:CAFÉ', 'd', 's']),
 96753813: dict(top=82.9, plaster='dfb5a2', stone='e2dacb', joinery='white', age='fresh', wear=.15, roof='attic', pitch=3.2, kinds=A(ft, ('fr', 'c', 'lace'), ft, re), shops=['s', 'd:ANTIGUIDADES', 'h', 'd', 's']),
 96753849: dict(top=82.5, plaster='cfc3a6', stone='dcd4c4', joinery='brown', age='soot', wear=.3, roof='tile', pitch=2.4, kinds=A(('mz', 'e', 'bars'), ('re', 'low', 'bars'), ('re', 'low', 'bars'), sg), shops=['h', 'd', 'h']),      # no shutter here: narrow and brown it looks like a bare board
 96494536: dict(top=80.2, plaster='d5d6bd', stone='efece2', joinery='white', age='fresh', wear=.1, roof='attic', kinds=A(('hb', 'c', 'lace'),), low='hb', floor1=9.0, lowz=4.9, door=(1.75, 6.2), parts=[(.29, 2, 0), (.13, 1, 0), (.16, 1, 1), (.13, 1, 0), (.29, 2, 0)], dorm=[0, 1]),      # a high stone foot, then the door between arched windows; gable: near.js, lookout tower: below
 96494528: dict(top=77.9, plaster='1f7a45', tiles=[23, '0b2a1a'], stone='eee5d3', joinery='green', age='fresh', wear=.08, roof='tile', dorm=[2, 6], kinds=A(('fr', 'low', 'bars'),), sill=.35, floor1=5.4, low='re', parts=[(.44, 5, 0), (.12, 1, 1), (.44, 5, 0)]),
 1227214578: dict(top=81.6, plaster='cfcdc6', stone='c9c6bd', joinery='white', rail='green', age='soot', wear=.3, roof='tile', pitch=2.0, dorm=[1, 3], kinds=A(ft, ft, ('re', 'low', 'lace')), shops=['h', 'd', 's', 'd']),
 96494635: dict(top=81.4, plaster='edcf6a', stone='e2ddd0', joinery='white', age='fresh', wear=.12, roof='parapet', pitch=1.75, kinds=A(('fr', 'low', 'lace'), ('fr', 'low', 'lace'), ('re', 'low', 'lace')), shops=['k']),
 96494656: dict(top=84.4, plaster='b9b7ae', tiles=[2, 'a3a49c'], stone='d2ccbd', joinery='wine', age='patches', wear=.45, roof='attic', pitch=2.5, kinds=A(('bk', 'c', 'bars'), ('re', 'low', 'lace'), ('re', 'low', 'lace'), ('hb', 'c', 'bars')), shops=['h', 'c:CAFÉ', 'd', 'd', 'd:FARMÁCIA']),
 96494555: dict(top=84.3, plaster='d8cfb8', stone='d8d0bf', joinery='green', age='streaks', wear=.3, roof='mansard', pitch=2.7, dorm=[0, 2, 4], kinds=A(('fr', 'c', 'bars'), fe, fe, re), shops=['d', 'h', 'd:MÓVEIS', 's', 'd']),
 96494548: dict(top=85.2, plaster='e3c077', stone='ddd3bd', joinery='brown', age='fresh', wear=.15, roof='attic', pitch=2.5, kinds=A(('hb', 'low', 'bars'), ('hb', 'low', 'bars'), ('hb', 'low', 'bars'), ('re', 'c', 'bars')), shops='edhde', other='e39a78'),
 96494500: dict(top=77.9, plaster='7d9fcb', stone='ebdfc2', joinery='white', age='fresh', wear=.08, roof='mansard', balustrade=True, dorm=[], count={0: 7, 2: 7, 3: 2, 6: 6}, pitch=2.9, kinds=A(('hb', 'c', 'lace'), sg), shops='hhhhhhh'),      # photo 116; ground floor, gates and dormers: corner() in near.js
 96494552: dict(top=76.7, plaster='f0c63c', stone='f2efe6', joinery='green', age='fresh', wear=.08, roof='parapet', balustrade=True, pitch=3.4, quoin=1, kinds=A(('fr', 'low', 'bars'),), shops=['d', 'c:CAFÉ', 'h', 'd', 's', 'd']),
 96494606: dict(top=82.5, plaster='cbd2cf', tiles=[3, 'a9bfc6'], stone='dcd6c8', joinery='green', age='streaks', wear=.25, roof='tile', pitch=2.0, kinds=A(ft, ft, ft, re), shops='dhs'),
 96494504: dict(top=82.4, plaster='e5bfa6', stone='e1d8c6', joinery='white', age='patches', wear=.35, roof='mansard', dorm=[1], pitch=2.1, kinds=A(('fr', 'c', 'bars'), fe, re, sg), shops=['h', 'd:LIVRARIA', 's']),
 96494597: dict(top=81.0, plaster='e9e3d3', stone='d6cfbf', joinery='wine', age='streaks', wear=.2, roof='tile', pitch=2.6, kinds=A(('mz', 'e', 'bars'), ('fr', 'c', 'bars'), re), shops=['d', 'h', 'c:PASTELARIA', 's']),
 96494618: dict(top=80.8, plaster='d9ccb0', stone='e0d6c0', joinery='brown', age='fresh', wear=.12, roof='parapet', balustrade=True, pitch=3.3, kinds=A(('hb', 'c', 'turned'), ('hb', 'e', 'turned')), shops='dhdhdhd'),
 97482309: dict(top=82.7, plaster='b8705c', stone='f1ede3', joinery='white', age='fresh', wear=.1, roof='attic', dorm=[1, 3, 5], pitch=2.6, kinds=A(('hb', 'low', 'bars'), ('hb', 'low', 'bars'), ('hb', 'low', 'bars'), ('re', 'c', 'bars')), shops=['d', 'h', 'c:RESTAURANTE', 'd', 'h', 's', 'd']),
 97482176: dict(top=83.6, plaster='dcc07c', stone='e6dfcf', joinery='green', age='streaks', wear=.2, roof='attic', dorm=[0, 2, 4, 6], pitch=2.8, kinds=A(('fr', 'c', 'lace'), ft, ft, re), shops=['s', 'd', 'h', 'd:GALERIA', 'h', 'd', 's']),
 97482260: dict(top=78.8, plaster='edebe4', stone='bdbab2', joinery='white', age='fresh', wear=.12, roof='tile', dorm=[1, 5, 9], pitch=3.3, quoin=1, kinds=A(('fr', 'c', 'bars'), re, sg), shops='dhdsdhdsdh'),
 96494505: dict(top=75.3, plaster='e3b3a3', stone='f3efe5', joinery='white', age='fresh', wear=.1, roof='tile', balustrade=True, dorm=[0, 2], kinds=A(ft,), floor1=5.7, low='re', parts=[(.38, 2, 0), (.24, 1, 1), (.38, 2, 0)], door=(2.2, 3.4)),
 # corner house of Rua Dom Pedro V, past our ground: only its street front, `past` m before the simple city's wall (which stays behind it). Colours and floors guessed, no photo of it known
 96494628: dict(top=83.6, plaster='c7d4b8', stone='e6e0d2', joinery='white', age='streaks', wear=.2, roof='tile', pitch=2.8, past=.3, faces=(.59, .81), kinds=A(('fr', 'c', 'bars'), re, sg), shops=['d', 'h', 's', 'd', 'c:CAFÉ', 'd', 's', 'h']),
}
STRIP, OVER = [(-581.62, 465.42), (-580.24, 462.98), (-576.2, 468.92), (-578.43, 470.4)], 3.95      # the blue house over the passage: its own front from the arch up
THROUGH = LineString([(-581, 464.2), (-577.3, 469.8)])
KINDS = dict(h='house', s='shutter', d='display', c='cafe', e='empty', k='clothes'); TALL = dict(fr=.28, bk=.28, hb=.28, br=.28, mz=.6, brw=.7)
BUILT = {k: Polygon(w['line']).buffer(0) for k, w in MAP.items() if 'building' in w['tags'] and len(w['line']) > 3}; ROADS = [LineString(w['line']) for w in MAP.values() if w['tags'].get('highway') in ('residential', 'living_street', 'pedestrian', 'steps', 'tertiary', 'unclassified', 'service') and len(w['line']) > 1]
def elsewhere(k, a, d, out):      # the wall looks onto a street outside our ground
    n = 0
    for t in (.2, .4, .6, .8):
        q = a + d * t + out * .8; ray = LineString([q, q + out * 8]); near = min([g.distance(Point(q)) for j, g in BUILT.items() if j != k and g.intersects(ray)], default=99); n += any(r.intersects(ray) and r.intersection(ray).distance(Point(q)) < near for r in ROADS)
    return n > 1
def pulled(p, keep, d=.35):      # walls without a front stand a little further in, the simple city's houses share the line
    m = len(p); e = np.roll(p, -1, 0) - p; n = np.stack([-e[:, 1], e[:, 0]], 1) / np.hypot(*e.T)[:, None]; off = [0 if i in keep else d for i in range(m)]; out = []
    for i in range(m): j = i - 1; M = np.array([n[j], n[i]]); out.append(p[i] + (np.linalg.solve(M, [off[j], off[i]]) if abs(np.linalg.det(M)) > .3 else n[i] * max(off[i], off[j])))
    return np.array(out)
def bays(w, n): return [round((i + .5) * w / n, 2) for i in range(n)]
def rows_of(look, eave, first):      # floors evenly between the ground floor and the eave
    ks = look['kinds']; step = (eave - first - .75) / len(ks); assert step > 2.4, (step, look); return [[round(first + (look.get('sill', TALL.get(k[0], .85)) if step > 3 or k[0] not in ('mz',) else .3) * min(1, step / 3.2) + i * step, 2), k[0], k[1], k[2] if len(k) > 2 else 'bars'] for i, k in enumerate(ks)]
fronts, bodies = [], []
for k in [*LOOK, PALACE]:
    g = shapely.orient_polygons(Polygon(RING.get(k) or MAP[k]['line']).buffer(0)); g = g if k in RING else shapely.simplify(g, .3); p = np.array(g.exterior.coords)[:-1]; m = len(p)
    if k == PALACE: z = float(at('ground', p).min()); bodies.append(dict(id=k, p=np.round(p, 2).tolist(), z=round(z - 2, 2), top=80.0, front=[], hand=True)); continue
    look = LOOK[k]; street = []
    for i in range(m):
        a, b = p[i], p[(i + 1) % m]; d = b - a; l = np.hypot(*d)
        if l < 2.2 or THROUGH.distance(Point((a + b) / 2)) < 1.6: continue      # the passage's own walls have no front
        u = d / l; out = np.array([u[1], -u[0]]); q = a + d * np.linspace(.06, .94, 15)[:, None]; own = np.mean(shapely.contains_xy(base, *(q + out * .6).T))
        if 'faces' in look:
            if l > 15 and out @ look['faces'] > .95: street.append((i, a + out * look['past'], b + out * look['past'], out, l, 1.))
        elif own > .2 or l > 3 and elsewhere(k, a, d, out): street.append((i, a, b, out, l, own))
    main = max(street, key=lambda s: s[4] * (s[5] > .9)); zs = {i: np.round([float(np.median([at('ground', a + (b - a) * t + out * r) for r in (.8, 1.3, 1.8)])) + .06 for t in np.linspace(.03, .97, max(2, int(l / 3) + 1))], 2) for i, a, b, out, l, _ in street}
    top = look['top']; level = round(max(float(np.median(zs[main[0]])), max(z.max() for z in zs.values()) - 1.2), 2); eave = top - level; have = {i for i, *_ in street}
    keep = {q: look[q] for q in ('plaster', 'stone', 'joinery', 'rail', 'age', 'wear', 'roof', 'tiles', 'quoin', 'balustrade') if q in look}
    for i, a, b, out, l, own in street:
        first = look.get('floor1', 4.12); fl = rows_of(look, eave, first); parts = look.get('parts') if i == main[0] else None; f0 = dict(top=top, base=level, deep=round(float(min(9 if l > 5 else 3, max(3, g.area / l * .8))), 1)); u = (b - a) / l; n = look.get('count', {}).get(i) or max(1, round(l / look.get('pitch', 3.0))); zat = lambda s, e: [round(float(np.interp(t, np.linspace(.03, .97, len(zs[i])) * l, zs[i])), 2) for t in np.linspace(s, e, max(2, int((e - s) / 3) + 1))]
        ends = [bool((i - 1) % m in have), bool((i + 1) % m in have)]; low = [[look.get('lowz', 1.45), look['low'], None, 'bars']] if 'low' in look else []
        def add(s, e, tag, cnt, door, corner):
            w = e - s; y = bays(w, cnt); f = dict(id=f'{k}_{i}{tag}', a=np.round(a + u * s, 2).tolist(), b=np.round(a + u * e, 2).tolist(), z=zat(s, e), corner=corner, bays=y, **f0, **keep, dorm=[d for d in look.get('dorm', []) if d < cnt] if not tag else [d for d in look.get('dorm', [])[:1] if cnt > 1])
            if low and not door: f.update(shops=[], floors=low + fl, strings=[[round(first, 2), round(first + .22, 2)]])
            elif low: dw, dh = look.get('door', (1.6, 3.3)); f.update(shops=[[round(w / 2, 2), min(dw, w - .8), min(dh, first - .5) if first > 4.12 else dh, 'house']], floors=fl, ground='plaster' if k != 96494536 else '', **({'band': first} if first > 4.12 else {}))
            else:
                s_ = look['shops']; q = [s_[(j + (3 * i if i != main[0] else 0)) % len(s_)] for j in range(cnt)] if cnt > 1 or i == main[0] else ['d']; gap = w / cnt; f.update(floors=fl, shops=[[c, 1.25 if t[0] == 'h' else round(min(2.2, max(1.2, gap - .85)), 2), 3.0 if t[0] == 'h' else 2.9, KINDS[t[0]], *([t[2:], 'board'] if ':' in t and i == main[0] and gap > 2.2 else [])] for c, t in zip(y, q)])
            if look.get('side') and i != main[0]: f.update(shops=[], floors=[[1.3, 'lo', None, 'bars']] + fl)
            if k == 96494500: f.update(shops=[], floors=[[4.35, 'hb', 'c', 'lace'], [7.6, 'sg', None, 'bars']] if i == main[0] else [[4.95, 'sg', None, 'bars'], [7.6, 'sg', None, 'bars']])
            if 'other' in look and i != main[0]: f['plaster'] = look['other']
            if k == 96494528: f['trim'] = ['wide', 'hood'][-len(f['floors']):]
            fronts.append(f)
        if parts:
            s = 0
            for j, (share, cnt, door) in enumerate(parts): e = s + share * l; add(s, e, 'abcde'[j], cnt, door, [ends[0] if j == 0 else False, ends[1] if j == len(parts) - 1 else False]); s = e
        else: add(0, l, '', n, False if low else True, ends)
    if k == 96494500:
        a, b, up = *STRIP[:2], round(level + OVER, 2); w = float(np.hypot(*np.subtract(b, a))); fronts.append(dict(id=f'{k}_p', a=list(a), b=list(b), z=[up] * 2, corner=[False, True], bays=[round(w / 2, 2)], **{**f0, 'base': up}, **keep, dorm=[0], shops=[], ground='plaster', floors=[[round(q[0] - OVER, 2), *q[1:]] for q in fl]))
        bodies.append(dict(id=f'{k}_p', p=[list(q) for q in STRIP], z=up, top=round(top - .05, 2), front=[0]))
    lo_ = min(z.min() for z in zs.values()); 'past' in look or bodies.append(dict(id=k, p=np.round(pulled(p, have), 2).tolist(), z=round(min(lo_, float(at('ground', p).min())) - 2, 2), top=round(top - .05, 2), front=sorted(have)))
    print(k, f'ground {lo_:.1f} to {max(z.max() for z in zs.values()):.1f}, eave {top} = {eave:.1f} m, floors {len(look["kinds"]) + 1}', [(i, round(float(l), 1), round(float(own), 1), '*' if i == main[0] else '') for i, *_, l, own in street])
t = shapely.orient_polygons(Polygon(MAP[96494536]['line'])).buffer(-2.5); X, Y = np.meshgrid(x0 + np.arange(L['surface'].shape[1]), y0 + np.arange(L['surface'].shape[0])); h = np.where(shapely.contains_xy(t, X, Y), np.nan_to_num(L['surface']), 0); j, i = np.unravel_index(h.argmax(), h.shape); c = [float(X[j, i]), float(Y[j, i])]; print('lookout tower of Faria at', c, 'top', h.max())
u = np.array(MAP[96494536]['line'][1]) - np.array(MAP[96494536]['line'][0]); u = u / np.hypot(*u) * 2.1; v = np.array([-u[1], u[0]]); bodies.insert(0, dict(id='tower', p=[np.round(np.array(c) + q, 2).tolist() for q in (-u - v, u - v, u + v, -u + v)], z=78, top=round(float(h.max()), 1), front=[]))
(HERE / 'data/houses.json').write_text(json.dumps(fronts, ensure_ascii=False, separators=(',', ':'))); (HERE / 'data/bodies.json').write_text(json.dumps(bodies, separators=(',', ':'))); print(len(fronts), 'fronts,', len(bodies), 'bodies')
near = [(a, b) for a in LOOK for b in LOOK if a < b and BUILT[a].distance(BUILT[b]) < 1]; same = [(a, b) for a, b in near if LOOK[a]['plaster'] == LOOK[b]['plaster'] or (LOOK[a]['kinds'] == LOOK[b]['kinds'] and LOOK[a]['roof'] == LOOK[b]['roof'])]; assert not same, f'neighbours look alike: {same}'
