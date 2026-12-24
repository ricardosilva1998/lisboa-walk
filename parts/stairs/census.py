# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every public outdoor stair of the focus area from the map, with its rise from the laser scan and the place that covers it. Writes data/census.json (all) and prints the biggest.
python3 tools/slot.py uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/stairs/census.py"""
import json, pathlib, sys
import numpy as np, shapely
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'far')]
import guard      # noqa: F401  ends the script over 2 GB outside the queue
from height import height
import osm
BOX = (-1100, -900, 2500, 1650)      # Marquês de Pombal to Cais do Sodré and Santa Apolónia

nodes, ways = {}, {}      # only the ways people use: osm.load also builds every house and area, which takes minutes
for f in [*(ROOT / 'far/cache').glob('osm-*.json'), ROOT / 'far/cache/east-00.json']:
    for e in json.loads(f.read_text())['elements']:
        if e['type'] == 'node': nodes[e['id']] = (e['lat'], e['lon'])
        elif e['type'] == 'way' and 'highway' in e.get('tags', {}): ways[e['id']] = e
T = {i: w['tags'] for i, w in ways.items()}; L = {i: shapely.LineString(np.c_[osm.xy(*np.array(c).T)]) for i, w in ways.items() if len(c := [nodes[n] for n in w['nodes'] if n in nodes]) > 1}
def layer(t):
    try: return float(t.get('layer', 0))
    except ValueError: return 0      # '-2--1': from the metro up to the street
online = json.loads((ROOT / 'app/places.json').read_text()); places = {}
for f in sorted(ROOT.glob('parts/*/place.json')):
    d = json.loads(f.read_text())
    if len(d.get('outline') or []) > 2: places[f.parent.name] = shapely.make_valid(shapely.Polygon([p[:2] for p in d['outline']]))
near = {i: g for i, g in L.items() if T.get(i, {}).get('highway') and T[i].get('name')}; tree = shapely.STRtree(list(near.values())); names = [T[i]['name'] for i in near]
out, todo = [], []
for i, t in T.items():
    g = L.get(i)
    if t.get('highway') != 'steps' or t.get('indoor') in ('yes', 'room') or t.get('tunnel') or t.get('location') == 'underground' or t.get('access') in ('private', 'no') or i not in L or layer(t) < 0: continue
    x, y = g.centroid.coords[0]
    if not (BOX[0] < x < BOX[2] and BOX[1] < y < BOX[3]): continue
    s = np.linspace(0, g.length, max(2, int(g.length / .5) + 1)); q = np.array([g.interpolate(a).coords[0] for a in s]); todo.append((i, t, g, x, y, s, q))
Z = np.split(height(*np.vstack([d[-1] for d in todo]).T)[0], np.cumsum([len(d[-1]) for d in todo])[:-1])      # one call: every call opens all the tiles
for (i, t, g, x, y, s, q), z in zip(todo, Z):
    if not np.isfinite(z).any(): continue
    z = np.interp(s, s[np.isfinite(z)], z[np.isfinite(z)]); rise = float(np.ptp(z)); own = [k for k, p in places.items() if p.contains(shapely.Point(x, y))]
    out.append(dict(id=i, name=t.get('name') or '~' + names[tree.nearest(shapely.Point(x, y))], at=[round(x, 1), round(y, 1)], line=np.round(np.c_[q[[0, -1]], z[[0, -1]]], 2).tolist(), length=round(g.length, 1), rise=round(rise, 2), slope=round(rise / g.length, 2), steps=t.get('step_count'), handrail=t.get('handrail'), width=t.get('width'), places=own, online=any(k in online for k in own)))
out.sort(key=lambda d: -d['rise']); (HERE := pathlib.Path(__file__).parent / 'data').mkdir(exist_ok=True); (HERE / 'census.json').write_text('[\n' + ',\n'.join(json.dumps(d, ensure_ascii=False) for d in out) + '\n]\n')
assert len(out) > 100 and all(0 <= d['rise'] < 60 for d in out), (len(out), [d for d in out if d['rise'] >= 60][:3])
free = [d for d in out if not d['places']]
print(len(out), 'stairs,', round(sum(d['length'] for d in out)), 'm,', round(sum(d['rise'] for d in out)), 'm of rise;', len(free), 'in no place;', sum(d['online'] for d in out), 'in a place that is online')
by = {}
for d in out: k = (d['name'].strip('~'), ', '.join(d['places']) or '-'); v = by.setdefault(k, [0, 0, 0, d['at']]); v[0] += 1; v[1] += d['length']; v[2] += d['rise']
for (n, p), v in sorted(by.items(), key=lambda q: -q[1][2])[:45]: print(f'{v[2]:6.1f} m up {v[1]:6.0f} m long {v[0]:3d} flights  {n}  [{p}]  {v[3]}')
