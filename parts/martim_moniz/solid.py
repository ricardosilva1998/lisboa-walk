# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything you bump into, in one list for near.js -> data/solid.json {walls: [[ax, ay, bx, by, z0, z1]] with the free side on the LEFT of a -> b, posts: [[x, y, r, z0, z1]]}. After ground.py, houses.py, plants.py and build.py:
uv run -q --with numpy --with "shapely>=2.1" python parts/martim_moniz/solid.py"""
import json, math, pathlib
import numpy as np, shapely
from shapely import Polygon
HERE = pathlib.Path(__file__).resolve().parent; load = lambda p: json.loads((HERE / p).read_text())
import sys; sys.path.insert(0, str(HERE)); import study
from houses import OWN
g = study.scan('ground'); own = load('cache/solid.json'); walls, posts = [], [[*p[:2], round(p[2], 3), *p[3:]] for p in own['posts']]
turned = lambda a, b, z0, z1: walls.append([round(float(v), 2) for v in (*b, *a, z0, z1)]) if math.dist(a, b) > .05 else None      # all sources keep the free side on the right
# drops of the ground: short edges in one line become one wall
W = load('cache/walls.json'); by = {}
for w in W: by.setdefault((round(w[0], 2), round(w[1], 2)), []).append(w)
used = set()
for w in W:
    if id(w) in used: continue
    used.add(id(w)); a, b, z0, z1 = w[:2], w[2:4], w[4], w[5]
    while True:
        d = np.subtract(b, a); n = next((q for q in by.get((round(b[0], 2), round(b[1], 2)), []) if id(q) not in used and abs(d[0]*(q[3] - q[1]) - d[1]*(q[2] - q[0])) < .02*math.hypot(*d)*math.dist(q[:2], q[2:4]) and d @ np.subtract(q[2:4], q[:2]) > 0), None)
        if not n or math.dist(a, b) > 6: break
        used.add(id(n)); b, z0, z1 = n[2:4], min(z0, n[4]), max(z1, n[5])
    turned(a, b, z0, z1)
drops = len(walls)
for w in load('data/osm.json')['ways']:
    if w['id'] in OWN:
        p = shapely.geometry.polygon.orient(Polygon(w['p']).buffer(0).simplify(.1)); c = np.array(p.exterior.coords)
        for a, b in zip(c, c[1:]): z = study.at(g, *np.array([a, b, (a + b)/2]).T); turned(a, b, float(z.min()) - 1, 40.)
for h in load('cache/backs.json'):
    for a, b, free in h['edges']:
        if free: z = study.at(g, *np.array([a, b]).T); turned(a, b, float(z.min()) - 1, h['top'])
for w in own['walls']: turned(w[:2], w[2:4], *w[4:])
posts += [[p[2], p[3], .16, p[4], p[4] + 2.2] for p in load('data/plants.json') if p[0] != 'shrub']
assert np.isfinite(np.array(walls)).all() and np.isfinite(np.array(posts, float)).all(); (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=walls, posts=posts), separators=(',', ':'))); print(drops, 'edges of drops,', len(walls) - drops, 'of buildings,', len(posts), 'posts,', (HERE / 'data/solid.json').stat().st_size // 1000, 'kB')
