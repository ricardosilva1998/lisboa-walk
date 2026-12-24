# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Footprints of the simple city's houses that Rossio and the places (app/places.json) replace -> app/walls.json, so that nobody walks into them (app/around.js). Open stay: a place's own floor (asked in the page) and arched ways through.
far/ hides these houses, and with them went their walls: on 23 December one walked through the theatre's front (online r19c).
uv run --with shapely --with numpy python parts/sky/walls.py [<package>/.public/site]   (again for every package, after app/places.json: a place hides whole houses, wider than its own strip; from Rua dos Douradores one walked into those of Rua dos Fanqueiros)"""
import gzip, json, pathlib, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'far')); import osm
P = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else R      # a package's site folder instead of the project: its own city, places and place.json
H = json.loads((P / 'far/data/hide.json').read_text()); NOT = {'w696491829', 'w696491830', 'w696491831', 'w663311597', 'w41683195', 'w96301719'}; ids = set(H['houses']) - NOT      # not the fountain, the column's foot, the arch and Carmo
nodes, ways, rels = {}, {}, {}
for f in sorted((R / 'far/cache').glob('o*-[0-9]*.json')):
    for e in json.loads(f.read_text())['elements']:
        if e['type'] == 'node': nodes[e['id']] = osm.xy(e['lat'], e['lon'])
        elif e['type'] == 'way': ways[e['id']] = e
        else: rels[e['id']] = e
def ring(w):
    w = ways[w]; return [osm.xy(p['lat'], p['lon']) for p in w['geometry']] if 'geometry' in w else [nodes[n] for n in w['nodes']]
def shape(i):
    if i[0] == 'w': return Polygon(ring(int(i[1:]))).buffer(0)
    m = [x for x in rels[int(i[1:])]['members'] if x['role'] != 'inner' and x['type'] == 'way']; lines = [shapely.LineString([osm.xy(p['lat'], p['lon']) for p in x['geometry']] if 'geometry' in x else ring(x['ref'])) for x in m]; return shapely.unary_union(list(shapely.polygonize(lines).geoms))
places = [json.loads((P / f'parts/{n}/place.json').read_text()) for n in json.loads((P / 'app/places.json').read_text())]; areas = [Polygon(o).buffer(0) for d in places if not d.get('line') for o in [d['outline'], *(d.get('hide') or [])] if len(o) > 2]
T = json.loads((P / 'far/data/index.json').read_text()); spot = {q[0]: q[1:3] for q in T['tiles']}; areas += [Polygon(a['outline']).buffer(0) for a in H['areas']]
S, open_ = {}, []      # the house as it is built (tiles/*.house): its roof from above, without the arched ways through
for f in sorted((P / 'far/tiles').glob('*.house')):
    t = int(f.stem); x0, y0 = spot.get(t, (9e9, 0))
    if not (-1500 < x0 < 1500 and -1800 < y0 < 1500): continue
    raw = gzip.decompress(f.read_bytes()); h = int.from_bytes(raw[:4], 'little'); d = json.loads(raw[4:4 + h]); n, m, o = d['n'], d['m'], 4 + h
    p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(-1, 4); o += 8 * n + 2 * n + 10 * d['trees']; o += 2 if o % 4 else 0; c = np.frombuffer(raw, 'u1', n, o); o += 2 * n + (2 if n % 2 else 0); idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o)
    for i, (x, y), a, k in d['runs']:
        if i in NOT or i not in ids and not any(shapely.contains_xy(q, x, y) for q in areas): continue
        q = idx[3 * a:3 * (a + k)].reshape(-1, 3); q = q[(c[q[:, 0]] >= 32) & (c[q[:, 0]] < 128)]; g = shapely.polygons(p[q][:, :, :2] * .008 + (x0 - 128, y0 - 128)); up = c[q[:, 0]] >= 96; flat = shapely.area(g) > 1e-4
        S[i] = shapely.unary_union(shapely.buffer(g[flat & ~up], .01)); open_ += list(g[flat & up])
print(len(S), 'houses from the tiles,', len(ids - set(S)), 'from the map')
S.update({i: shape(i) for i in ids - set(S)}); all_ = shapely.unary_union([g.buffer(.02) for g in S.values()]).difference(shapely.unary_union([box(-5.2, -128, 6.4, -100), *open_])).simplify(.05)      # but the way through the Arco do Bandeira
for g in shapely.get_parts(all_):      # a small courtyard is closed too; a large one (Rossio station's tracks) opens by a cut through its middle, a ring has no holes
    for r in g.interiors:
        if (q := Polygon(r)).area > 1500: all_ = all_.difference(box(q.centroid.x, q.centroid.y, q.centroid.x + .02, 1e4).intersection(g))
out = [[[round(x, 2), round(y, 2)] for x, y in g.exterior.coords[:-1]] for g in shapely.get_parts(all_) if g.area > 5]      # courtyards count as closed
(P / 'app/walls.json').write_text(json.dumps(out, separators=(',', ':')) + '\n'); print(len(S), 'houses,', len(out), 'outlines,', [[round(v) for v in Polygon(o).bounds] for o in out])
