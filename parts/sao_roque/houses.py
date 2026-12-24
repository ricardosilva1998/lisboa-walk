# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts of the place for parts/chiado/rows.js and plain bodies behind them: data/houses.json, data/bodies.json. After ground.py.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/sao_roque/houses.py; node parts/chiado/rows.check.mjs parts/sao_roque/data/houses.json
Lines from the map, eaves from the laser; colours and floors by house in LOOK (photos: STUDY.md)."""
import json, pathlib, re
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import Polygon, Point
HERE = pathlib.Path(__file__).resolve().parent; MAP = json.loads((HERE / 'data/map.json').read_text())['ways']; base = shapely.from_wkt((HERE / 'cache/base.wkt').read_text())
ids = set(re.findall(r"'(\d{6})'", (HERE / 'ground.py').read_text().split('HOUSES = ')[1].split('\n')[0])); L = np.load(HERE / 'cache/laser.npz'); x0, y0 = L['at']
at = lambda f, p: nd.map_coordinates(np.nan_to_num(L[f].astype(float), nan=50.), [(np.atleast_2d(p)[:, 1] - y0) * 2, (np.atleast_2d(p)[:, 0] - x0) * 2], order=1, mode='nearest')
LOOK = json.loads((HERE / 'data/look.json').read_text()) if (HERE / 'data/look.json').exists() else {}      # {last 6 digits of the map number: fields of rows.js, "front": {n: fields}}
OWN = {'027072', '472248'}; HAND = {'301784'}      # built by hand, church.js: OWN altogether, HAND the front only
def storeys(kinds, eave, band=4.12):      # [[window, balcony, railing], ...] from the first floor up, evenly between ground floor and eave, as rows.js does it
    step = (eave - band - .75) / len(kinds); return [[round(band + (.28 if k[0] == 'fr' else .85) + i * step, 2), k[0], k[1], k[2] if len(k) > 2 else 'bars'] for i, k in enumerate(kinds)]
fronts, bodies = [], []
ROADS = [(w['tags'], shapely.LineString(w['p'])) for w in MAP.values() if w['tags'].get('highway') in ('residential', 'living_street', 'pedestrian', 'steps', 'tertiary', 'unclassified') and len(w['p']) > 1]; BUILT = [Polygon(w['p']).buffer(0) for w in MAP.values() if 'building' in w['tags'] and len(w['p']) > 3]
def elsewhere(a, d, out):      # the wall looks onto a street outside our ground: whoever builds that street leaves the whole house to us (parts/bairro_alto/houses.py)
    n = 0
    for t in (.2, .4, .6, .8):
        q = a + d * t + out * .8; ray = shapely.LineString([q, q + out * 8.2]); near = min([g.distance(Point(q)) for g in BUILT if g.intersects(ray)], default=99); n += any(r.intersects(ray) and r.intersection(ray).distance(Point(q)) < near for _, r in ROADS)
    return n > 1
def pulled(p, keep, d=.35):      # walls without a front of ours stand a little further in: other places set their fronts on the same line
    m = len(p); e = np.roll(p, -1, 0) - p; n = np.stack([-e[:, 1], e[:, 0]], 1) / np.hypot(*e.T)[:, None]; off = np.array([0 if i in keep else d for i in range(m)]); out = []
    for i in range(m):
        j = i - 1; A = np.array([n[j], n[i]]); out.append(p[i] + (np.linalg.solve(A, [off[j], off[i]]) if abs(np.linalg.det(A)) > .3 else n[i] * max(off[i], off[j])))
    return np.array(out)
def split(p, long=13):      # a side wall that only begins at our street gets a front as far as one sees round the corner; the rest stays plain
    out = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        out.append(a); d = b - a; l = np.hypot(*d)
        if l < long + 4: continue
        q = a + d * np.linspace(0, 1, 60)[:, None] + np.array([d[1], -d[0]]) / l * .6; c = shapely.contains_xy(base, *q.T)
        if .05 < c.mean() < .6: out.append(a + d * (long / l if c[:12].mean() > c[-12:].mean() else 1 - long / l))
    return np.array(out)
for k, w in MAP.items():
    if 'building' not in w['tags'] or k[-6:] not in ids: continue
    n6 = k[-6:]; g = shapely.orient_polygons(Polygon(w['p']).buffer(0)); p = np.array(shapely.simplify(g, .12).exterior.coords)[:-1]; look = dict(LOOK.get(n6, {})); per = look.pop('front', {}); p = split(p); m = len(p); street = []; ours = set()
    for i in range(m):
        a, b = p[i], p[(i + 1) % m]; d = b - a; l = np.hypot(*d)
        if l < 2.5: continue
        u = d / l; out = np.array([u[1], -u[0]]); q = a + d * np.linspace(.1, .9, 9)[:, None]
        if np.mean(shapely.contains_xy(base, *(q + out * .6).T)) > .3: street.append((i, a, b, u, out, l)); ours.add(i)
        elif l >= 3 and elsewhere(a, d, out): street.append((i, a, b, u, out, l))
    if n6 in OWN: bodies.append(dict(id=n6, p=np.round(p, 2).tolist(), own=True)); continue
    tops = {}
    for i, a, b, u, out, l in street:
        q = a + (b - a) * np.linspace(.12, .88, 13)[:, None]; tops[i] = float(np.median([at('surface', q - out * r) for r in (.8, 1.3, 1.8)]))
    if not ours: print('no front', n6); continue
    zs = {}
    for i, a, b, u, out, l in street: zs[i] = np.round([float(np.median([at('ground', a + (b - a) * t + out * r) for r in (.7, 1.2, 1.7)])) + .1 for t in np.linspace(.03, .97, max(2, int(l / 4) + 1))], 2)
    main = max(street, key=lambda s: (s[0] in ours, s[5])); top = look.pop('top', None) or round(float(np.median([tops[i] for i, *_ in street])), 1); hi = max(z.max() for z in zs.values()); lo = min(z.min() for z in zs.values()); level = look.pop('base', None) or round(max(float(np.median(zs[main[0]])), hi - 4.12 + 2.9), 2)
    if 'kinds' in look: look['floors'] = storeys(look.pop('kinds'), top - level)
    for i, a, b, u, out, l in street if n6 not in HAND else []:
        nxt = {j for j, *_ in street}; f = dict(id=f'{n6}_{i}', a=np.round(a, 2).tolist(), b=np.round(b, 2).tolist(), z=zs[i].tolist(), top=top, base=level, corner=[(i - 1) % m in nxt, (i + 1) % m in nxt], deep=round(min(9, g.area / l * .8), 1)); fronts.append({**f, **look, **per.get(str(i), {})})
    bodies.append(dict(id=n6, p=np.round(pulled(p, {i for i, *_ in street}), 2).tolist(), z=round(lo - 2, 2), top=top - .05, front=[i for i, *_ in street]))
    print(n6, MAP[k]['tags'].get('name', '')[:28].ljust(28), 'ground', f'{lo:.1f} {hi:.1f}', 'eave', top, 'high', round(top - level, 1), [(i, round(l, 1), round(tops[i], 1)) for i, *_, l in street])
(HERE / 'data/houses.json').write_text(json.dumps(fronts, ensure_ascii=False)); (HERE / 'data/bodies.json').write_text(json.dumps(bodies)); print(len(fronts), 'fronts')
