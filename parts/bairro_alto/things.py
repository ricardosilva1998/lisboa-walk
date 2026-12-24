# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Wall lanterns, posts on the kerbs, and what the walker bumps into -> data/spots.json, data/solid.json. After houses.py and floors.py (all three ways).
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/bairro_alto/things.py"""
import json, math, pathlib, sys
sys.argv = sys.argv[:1] + ['light']; import floors as G      # its plan only, nothing is written
import numpy as np, shapely
from shapely import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; r2 = lambda *v: [round(float(q), 2) for q in v]
houses = json.loads((HERE / 'data/houses.json').read_text()); spots, posts, walls = [], [], []
for f in houses:      # a lantern on an iron arm about every 16 m of lane (1097, 48)
    d = np.subtract(f['b'], f['a']); L = np.hypot(*d); d /= L; p = np.array(f['a']) + d*min(.7, L/2)
    if L > 3 and f['top'] - max(f['z']) > 5.6 and all(math.dist(p, s[1:3]) > 16 for s in spots): spots.append(['lamp', *r2(*p), round(f['z'][0] + 4.2, 2), round(math.atan2(-d[0], d[1]), 3), 1, [1, 1, 1]])
mouths = shapely.union_all([Point(p).buffer(6.5) for p, n in __import__('collections').Counter(tuple(q) for w in G.road_ for q in w['p']).items() if n > 1])      # none on the crossings
rim = G.hard.boundary.difference(mouths).difference(G.EDGE.buffer(3)).difference(G.STAIRS.buffer(1.5)).difference(G.wide); shapely.prepare(G.walk)
for l in shapely.get_parts(shapely.line_merge(rim)):
    if l.length < 5: continue
    for t in np.arange(1.2, l.length - 1, 2.2):      # 1097: every 2 m or so, on both sides
        a, b = (np.array(l.interpolate(q).coords[0]) for q in (t, t + .1)); o = np.array([b[1] - a[1], a[0] - b[0]])/.1
        for s in (.28, -.28):
            p = a + o*s
            if shapely.contains_xy(G.walk, *p) and all(math.dist(p, q[:2]) > 1.4 for q in posts[-80:]): posts.append(p.tolist()); break
z = G.pave(*np.array(posts).T); posts = [r2(*p, h) for p, h in zip(posts, z)]
P = json.loads((HERE / 'data/outline.json').read_text())['houses']; F = {f"w{w['id']}": Polygon(w['p']).buffer(0) for w in G.OSM['ways'] if 'building' in w['tags'] and len(w['p']) > 3} | {str(a['id']): Polygon(a['p'][0], a['p'][1:]).buffer(0) for a in G.OSM['areas'] if 'building' in a['tags']}
door = []      # the passage of Rua da Rosa, as wide as the openings of its two fronts and a metre out at both ends
for f in houses:
    if f.get('open'): d = np.subtract(f['b'], f['a']); d = d/np.hypot(*d); o = np.array([d[1], -d[0]]); door += [np.array(f['a']) + d*q + o*s for q in f['open'][:2] for s in (0, 1)]
block = shapely.union_all([F[k] for k in P if k in F]).buffer(.05).difference(shapely.MultiPoint(door).convex_hull)      # whole blocks: the walker never gets between two houses
for g in shapely.get_parts(block):
    c = shapely.geometry.polygon.orient(g.simplify(.08)); at = G.study.at(G.S.z, *np.array(c.exterior.coords).T)
    for (a, b), (za, zb) in zip(zip(c.exterior.coords, c.exterior.coords[1:]), zip(at, at[1:])): walls.append(r2(*b, *a, min(za, zb) - 1.5, max(za, zb) + 8))      # free side on the left
for a in json.loads((HERE / 'cache/walls.json').read_text()):
    if not block.buffer(.1).contains(Point((a[0] + a[2])/2, (a[1] + a[3])/2)) and math.dist(a[:2], a[2:4]) > .05: walls.append(r2(a[2], a[3], a[0], a[1], a[4], a[5]))
(HERE / 'data/spots.json').write_text(json.dumps(dict(spots=spots, posts=posts, poles=json.loads((HERE.parent / 'props/tram_bairro_alto_posts.json').read_text())), separators=(',', ':'))); (HERE / 'data/solid.json').write_text(json.dumps(walls, separators=(',', ':'))); print(len(spots), 'lanterns', len(posts), 'posts', len(walls), 'walls')
