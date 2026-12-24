# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map and laser round the Estadio do Restelo, cut once -> data/osm.json, data/laser.npz (2 m grid). No download.
uv run -q --with numpy --with rasterio --with pyproj python parts/restelo/study.py"""
import glob, json, pathlib, sys
import numpy as np
P = pathlib.Path(__file__).resolve().parent; ROOT = P.parents[1]; sys.path.insert(0, str(ROOT/'tools'))
from height import height, LAT, LON, B
import math
BOX = -6420, 0, -5720, 960
def xy(lat, lon):
    e, n = (lon - LON)*111320*math.cos(math.radians(LAT)), (lat - LAT)*111000
    return round(e*math.cos(B) - n*math.sin(B), 2), round(e*math.sin(B) + n*math.cos(B), 2)
nodes, ways, rels = {}, {}, {}
for f in sorted(glob.glob(str(ROOT/'far/cache/west-*.json')) + glob.glob(str(ROOT/'far/cache/osm-*.json'))):
    for e in json.load(open(f))['elements']:
        {'node': nodes, 'way': ways, 'relation': rels}[e['type']].setdefault(e['id'], e)
inside = lambda p: BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]
at = {i: xy(n['lat'], n['lon']) for i, n in nodes.items()}
out = {'ways': [], 'nodes': [], 'relations': []}
keep = set()
for i, w in ways.items():
    pts = [at[n] for n in w['nodes'] if n in at]
    if w.get('tags') is None: w['tags'] = {}
    if any(map(inside, pts)): keep.add(i); out['ways'].append({'id': i, 'tags': w['tags'], 'pts': pts})
out['nodes'] = [{'id': i, 'tags': n['tags'], 'at': at[i]} for i, n in nodes.items() if n.get('tags') and inside(at[i])]
out['relations'] = [{'id': i, 'tags': r.get('tags', {}), 'members': [(m['type'], m['ref'], m['role']) for m in r['members']]} for i, r in rels.items() if any(m['type'] == 'way' and m['ref'] in keep for m in r['members']) and r.get('tags', {}).get('type') == 'multipolygon']
(P/'data/osm.json').write_text(json.dumps(out, ensure_ascii=False))
x, y = np.arange(BOX[0], BOX[2] + 1, 2.), np.arange(BOX[1], BOX[3] + 1, 2.)
X, Y = np.meshgrid(x, y); g, s = height(X.ravel(), Y.ravel())
np.savez_compressed(P/'data/laser.npz', x=x, y=y, ground=g.reshape(X.shape).astype('f4'), top=s.reshape(X.shape).astype('f4'))
print(len(out['ways']), 'ways', len(out['nodes']), 'nodes', len(out['relations']), 'relations; missing laser', int(np.isnan(g).sum()))
