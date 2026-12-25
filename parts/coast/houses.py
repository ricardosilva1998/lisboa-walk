# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Houses beside the walk as fronts for parts/chiado/rows.js and roofs for parts/roofs/roofs.js: data/houses.json, data/roofs.json.      ./run.sh houses.py   then   node parts/chiado/rows.check.mjs parts/coast/data/houses.json; node parts/roofs/roofs.check.mjs parts/coast/data/roofs.json
Outline and place from the map; floors guessed by size (land.py), windows, colours and balconies by rule: plaster flats with white joinery, villas with tiled roofs, as in photos 28, 41, 52. No names, no shops in the flats.
shortcut: only houses within NEAR metres of what is walked get fronts, the rest stay plain blocks in build.py; raise NEAR when the budget allows."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import land
from land import HERE, top
NEAR = 45; PLAIN = {'w556268569', 'w564937300', 'w183137230', 'w185718874', 'w389917371', 'w545529678', 'w556268419', 'w556268963', 'w564937703', 'w1262533001'}      # verandas with inner corners: walls would stand before their own windows
HAND = {'w544203194', 'w369437268', 'w229105407'} | land.CAFES; SPECIAL = {'w28284553', 'w991056039', 'w137942603', 'w137228', 'w183133732'}      # by hand in build.py
WALLS = ['f1ead9', 'f4f1e6', 'ead9a6', 'e8d3ae', 'f0dfb8', 'e7c4a2', 'dcd6c8', 'e6b89c', 'f3e6c0', 'e9dcc4', 'e3b566', 'd9987a', 'e8b48c', 'e9c987']
def edges(g, fine=.6):
    """Sides of an outline, anticlockwise: seen from outside each runs left to right. Straight pieces are joined."""
    c = np.array(shapely.geometry.polygon.orient(g.simplify(fine)).exterior.coords)[:-1, :2]; k = True
    while k and len(c) > 3:
        k = False
        for i in range(len(c)):
            a, b, d = c[i - 1], c[i], c[(i + 1) % len(c)]; u, v = b - a, d - b
            if np.hypot(*u) < 1.2 or abs(u[0] * v[1] - u[1] * v[0]) < .07 * np.hypot(*u) * np.hypot(*v): c = np.delete(c, i, 0); k = True; break
    return c
def levels(k, t, g): n = land.osm.number(t, 'building:levels'); low = land.low.buffer(1).contains(g.representative_point()); return int(n) if n else 1 if low or g.area < 70 else 2 if g.area < 260 else 3 if g.area < 700 else 4
def pick():
    walked = unary_union([*[g for _, t, g in land.cars if t.get('name') == 'Avenida Marginal'], land.prom, land.park, land.platform]).intersection(land.BOX); shapely.prepare(walked)
    return {k: (t, g) for k, (t, g) in land.houses.items() if k not in HAND | SPECIAL | PLAIN and g.area > 45 and g.within(land.BOX.buffer(-1)) and g.distance(walked) < NEAR}
blank = []      # sides without windows: a plain wall in build.py
def fronts():
    mine = pick(); tree = shapely.STRtree(all_ := [g for _, g in land.houses.values()]); ids = list(land.houses); out, roofs, bare = [], [], []; blank.clear()
    for k, (t, g) in mine.items():
        is_low = land.low.buffer(1).contains(g.representative_point()); c = edges(g, 3. if is_low and g.area > 300 or k == 'w1856534759' else 1.1 if g.area > 420 else .6); r = np.random.default_rng(int(k[1:]) % 2 ** 31); n = levels(k, t, g); low = is_low; flats = n > 2 or g.area > 420; each = 3.05 if flats else 3.2
        if len(c) < 3 or not (P := shapely.Polygon(c)).is_valid: bare.append(k); continue
        zs = top(*np.array(P.buffer(.4, join_style='mitre').exterior.coords).T); base = land.LEVEL['prom'] - land.ASL if is_low else max(float(np.median(zs)), float(zs.max()) - .9); band = 3.3 if low else 3.05 if flats else 3.25; eave = band + max(0, n - 1) * each + (.95 if n > 1 else .75); wall = WALLS[r.integers(len(WALLS))]; rows, sides = [], []
        style = dict(plaster='f4f0e4' if low else wall, joinery='white' if flats or r.random() < .6 else 'green', rail='iron', bare=True, wear=round(float(r.uniform(.12, .3)), 2), age='streaks' if r.random() < .5 else 'fresh', ground='plaster', head='straight', stone='d9d3c5', ac=0, pipe=1)
        nxt = np.roll(c, -1, 0); L = np.hypot(*(nxt - c).T); D = (nxt - c) / L[:, None]; out_ = (c + nxt) / 2 + 1.2 * np.c_[D[:, 1], -D[:, 0]]
        face = [i for i in range(len(c)) if L[i] > 2.4 and not any(ids[j] != k for j in tree.query(Point(*out_[i]), predicate='intersects'))]
        if not face: bare.append(k); continue
        road = lambda i: Point(*(c[i] + c[(i + 1) % len(c)]) / 2).distance(land.road.union(land.prom)); main = min(face, key=lambda i: road(i) - L[i] * .5)
        for i in range(len(c)):
            a, b, d = c[i], c[(i + 1) % len(c)], D[i]; z = top(*(a + (b - a) * np.linspace(0, 1, 9)[:, None] + .5 * np.array([d[1], -d[0]])).T)
            if i not in face or np.median(z) > base + 1.2: sides.append('b'); blank.append([k, *map(float, a), *map(float, b), round(float(zs.min()) - .8, 2), round(base + eave + .1, 2), style['plaster']]); continue      # against a neighbour or against the slope
            if is_low: z = np.full(9, base)
            m = max(1, round(L[i] / (3.3 if flats else 3.0))); w = L[i] / m; bays = [round((j + .5) * w, 2) for j in range(m)]; door = m // 2 if i == main else -1; right = lambda j: abs(np.dot(d, (c[(j + 1) % len(c)] - c[j]) / L[j])) < .12
            long_ = flats and L[i] > 9 and n > 2 and (i == main or r.random() < .5); floors = []
            for f in range(n - 1): tall = long_ and w > 2.4; floors.append([round(band + f * each + (.22 if tall else .85), 2), 'fr' if tall else 'sg' if each < 3.1 else 're', 'c' if tall else None, 'bars'])
            shops = [[bays[j], 1.15 if j == door and not low else round(min(2.3 if low and P.area / L[i] > 9 and L[i] > 9 and 2.5 < bays[j] < L[i] - 2.5 else 1.25, w - .7), 2), 2.45 if j == door or low else 1.35, 'house' if j == door and not low else ('cafe' if P.area / L[i] > 9 and 2.5 < bays[j] < L[i] - 2.5 and L[i] > 9 else 'house') if low else 'shutter'] for j in range(m)] if w > 1.7 else [[bays[0], .9, 2.2, 'shutter']]
            if low and i == main: shops = [[*s, None, 'awning', 1.3, 'e9e2cf'] for s in shops]
            rows.append(dict(id=f'{k}_{i}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], base=round(base, 2), eave=round(eave, 2), top=round(base + eave, 2), band=band, bays=bays, floors=floors, shops=shops, upper=n - 1, roof='tile', dorm=[], corner=[bool((i - 1) % len(c) in face and right((i - 1) % len(c))), bool((i + 1) % len(c) in face and right((i + 1) % len(c)))], deep=min(11, round(P.area / L[i] * .9, 1)), **style)); sides.append('e')
        out += rows; flat = low or (flats and g.area > 420); roofs.append(dict(id=k, ring=[[round(float(v), 3) for v in p] for p in c], sides=''.join('w' if flat and s == 'e' else s for s in sides), z=round(base + eave, 2), foot=round(float(zs.min()) - .6, 2), pitch=.03 if flat else .42, fronts=[q['id'] for q in rows], **({} if not flat else dict(chimney=[]))))
    return out, roofs, bare
if __name__ == '__main__':
    out, roofs, bare = fronts(); (HERE / 'data/houses.json').write_text(json.dumps(out, separators=(',', ':'))); (HERE / 'data/roofs.json').write_text(json.dumps(roofs, separators=(',', ':'))); (HERE / 'data/rowed.json').write_text(json.dumps(dict(ids=[r['id'] for r in roofs], blank=blank)))
    print(len(out), 'fronts,', len(roofs), 'houses, left plain:', bare, 'highest', max(q['top'] for q in out) + land.ASL); assert all(math.dist(q['a'], q['b']) > 2.3 and q['eave'] > q['band'] + .5 for q in out) and len({q['id'] for q in out}) == len(out)
