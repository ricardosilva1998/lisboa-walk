# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything the map and the laser scan know about Rua de São José, north piece, in our metres: data/map.json (houses, ways, trees, points) and data/scan.npz (ground, surface, half-metre grid).
uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/jose_a/study.py"""
import sys; sys.path.insert(0, 'tools'); import guard
import json, math, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; BOX = (-240, -80, 660, 880); sys.path.insert(0, str(ROOT / 'docs/city'))
from height import height, LAT, LON, B
def xy(p): e, n = (p['lon'] - LON) * 111320 * math.cos(math.radians(LAT)), (p['lat'] - LAT) * 111000; return round(e * math.cos(B) - n * math.sin(B), 2), round(e * math.sin(B) + n * math.cos(B), 2)
nodes, ways, rels = {}, {}, {}
for f in ('osm-20', 'osm-21', 'osm-30', 'osm-31', 'north-00'):
    for e in json.loads((ROOT / f'far/cache/{f}.json').read_text())['elements']:
        d = {'node': nodes, 'way': ways, 'relation': rels}[e['type']]
        if e['id'] not in d or 'tags' in e: d[e['id']] = e
near = lambda p: BOX[0] < p[0] < BOX[1] and BOX[2] < p[1] < BOX[3]; P = {}
def line(w):
    if 'geometry' in w: return [xy(g) for g in w['geometry']]
    return [xy(nodes[n]) for n in w.get('nodes', []) if n in nodes]
out = {'ways': [], 'points': [], 'rels': []}
for w in ways.values():
    if not w.get('tags'): continue
    l = line(w)
    if any(near(p) for p in l): out['ways'].append({'id': w['id'], 'tags': w['tags'], 'line': l})
for n in nodes.values():
    if n.get('tags') and near(p := xy(n)): out['points'].append({'id': n['id'], 'tags': n['tags'], 'at': p})
have = {w['id'] for w in out['ways']}
for r in rels.values():
    m = [x for x in r.get('members', []) if x['type'] == 'way']
    if 'building' in r.get('tags', {}) or r.get('tags', {}).get('type') == 'multipolygon':
        ls = [(x['role'], line(ways[x['ref']]) if x['ref'] in ways else line(x)) for x in m]
        if any(near(p) for _, l in ls for p in l): out['rels'].append({'id': r['id'], 'tags': r['tags'], 'lines': ls})
(HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/map.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
X, Y = np.meshgrid(np.arange(BOX[0], BOX[1], .5), np.arange(BOX[2], BOX[3], .5)); g, s = height(X.ravel(), Y.ravel()); np.savez_compressed(HERE / 'data/scan.npz', ground=g.reshape(X.shape).astype(np.float32), surface=s.reshape(X.shape).astype(np.float32), box=BOX)
print(len(out['ways']), 'ways', len(out['points']), 'points', len(out['rels']), 'rels', 'unknown ground', np.isnan(g).mean(), 'z', np.nanmin(g), np.nanmax(g))
