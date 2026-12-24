# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Garden and street trees on free ground: data/trees.json -> data/trees_placed.json (x, y, z of our floor, height, crown, species), from which parts/trees_lamps/zone_trees.py makes trees_estrela.glb; and data/posts_ok.json, where posts may stand. After ground.py."""
import json, sys, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import ground as G, shapely
from shapely import Point
stop = G.U([G.ROAD.buffer(.4), G.SETT.buffer(.4), G.BODY.buffer(.8), G.FLIGHT1[0].buffer(1), *[w.buffer(.5) for w in G.WATER]]); placed = []; moved = gone = 0
for x, y, z, h, r, s in json.loads((HERE / 'data/trees.json').read_text()):
    p = Point(x, y)
    if stop.contains(p):          # laser peak or list point on road, water or a house: to the nearest free spot within 3 m, else left out
        q = stop.boundary.interpolate(stop.boundary.project(p)); q = Point(q.x + (q.x - x) * .1, q.y + (q.y - y) * .1)
        if q.distance(p) > 3 or stop.contains(q) or not G.OUT.contains(q): gone += 1; continue
        p = q; moved += 1
    if G.PATH.buffer(-.9).contains(p): q = G.PATH.boundary.interpolate(G.PATH.boundary.project(p)); p = Point(q.x, q.y); moved += 1
    if not G.OUT.buffer(-.4).contains(p): gone += 1; continue
    placed.append([round(p.x, 2), round(p.y, 2), round(float(G.hat(p.x, p.y)[0]) + G.KERB - .05, 2), h, r, s])
(HERE / 'data/trees_placed.json').write_text(json.dumps(placed)); print(len(placed), 'trees, moved', moved, 'left out', gone)
free = G.OUT - G.U([G.ROAD.buffer(.5), G.SETT.buffer(.5), G.BODY.buffer(.4), G.PARK.buffer(.5), G.CHURCH.buffer(1.5), *[f.buffer(.6) for f in G.FLIGHT1[:1]], *[Point(q[0], q[1]).buffer(.8) for q in placed]]); free = [q for q in shapely.get_parts(free) if q.area > .3]
(HERE / 'data/posts_ok.json').write_text(json.dumps([[[[round(c, 2) for c in p] for p in r.coords] for r in [q.exterior, *q.interiors]] for q in free])); print('ground for lamp and wire posts', len(free), 'pieces', round(sum(q.area for q in free)), 'm2')
# the posts of the delivered tram wires (parts/props/tram_estrela.glb) stop whoever walks: data/wire_posts.json
sys.path.append(str(HERE)); import look, numpy as np
V = np.concatenate([q[0] for q in look.L.load(HERE.parent / 'props/tram_estrela.glb')]).reshape(-1, 3); low = V[V[:, 2] - G.hat(V[:, 0], V[:, 1]) < .6]; feet = [c.centroid for c in shapely.get_parts(shapely.MultiPoint(low[:, :2]).buffer(.4))]
ok = shapely.union_all([q.buffer(.05) for q in free]); bad = [(round(c.x, 1), round(c.y, 1)) for c in feet if not ok.contains(c)]; print(len(feet), 'wire posts, not on allowed ground:', bad); z = lambda c: float(G.hat(c.x, c.y)[0]) + G.KERB
(HERE / 'data/wire_posts.json').write_text(json.dumps([[round(c.x, 2), round(c.y, 2), .14, round(z(c) - .5, 2), round(z(c) + 5, 2)] for c in feet]))
