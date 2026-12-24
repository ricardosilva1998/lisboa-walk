# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Places for the small-objects session -> data/order_spots.json: `bollards` [x, y, z], `posts` [x, y, z, x and y of the delivered post it replaces].     run.sh spots.py
Bollards: thin black ones, 1.6 m apart, .3 m behind the kerb, both sides of the bend at the opera's corner (photos 221, 44) and on the west side where the street narrows (58). Posts: on the pavement close behind the kerb."""
import json, numpy as np, shapely
from shapely import union_all
from shapely.geometry import Point, box
from floors import HERE, V, zones, STAIRS
from field import Z
z = zones(); of = lambda *n: union_all([q[1] for q in z if q[0] in n]); road, walk = of('sett', 'asphalt'), of('walk', 'kerb', 'band', 'slab')
solid = union_all([*V.HOUSE.values()]); solid = union_all([solid, *[shapely.LineString([w[:2], w[2:4]]) for f in ('walk.json', 'walk-big.json') for w in json.loads((HERE/f).read_text())['walls']]])
flights = union_all([a for *_, a in STAIRS]); up = lambda p: round(float(Z(np.array([p]))[0]) + .08, 2)
old, posts = [], []
for x, y, _ in json.loads((HERE/'cache/tram-posts.json').read_text()):
    if V.OUT.contains(Point(x, y)) and all(np.hypot(x - a, y - b) > 4 for a, b in old): old.append((x, y))
shapely.prepare([walk, road, solid]); good = lambda q: walk.contains(q) and road.distance(q) > .3 and solid.distance(q) > .3 and flights.distance(q) > .6
for x, y in old:
    if good(Point(x, y)) and road.distance(Point(x, y)) < 1.5: posts.append([round(x, 2), round(y, 2), up((x, y)), round(x, 2), round(y, 2)]); continue
    near = sorted((np.hypot(a, b) + 2*max(0, road.distance(Point(x + a, y + b)) - .8), x + a, y + b) for a in np.arange(-9, 9.1, .3) for b in np.arange(-9, 9.1, .3) if good(Point(x + a, y + b)))
    if near: posts.append([round(near[0][1], 2), round(near[0][2], 2), up(near[0][1:]), round(x, 2), round(y, 2)])
    else: print('no pavement near', round(x, 1), round(y, 1))
bollards = []
for area in (box(-385, -400, -340, -318), box(-405, -440, -374, -400)):
    for l in shapely.get_parts(shapely.line_merge(road.buffer(.3).boundary.intersection(walk).intersection(area))):
        for s in np.arange(.8, l.length, 1.6):
            q = l.interpolate(s)
            if solid.distance(q) > 1.3 and flights.distance(q) > 1.5 and all(np.hypot(q.x - p[0], q.y - p[1]) > .8 for p in posts) and all(np.hypot(q.x - b[0], q.y - b[1]) > 1.2 for b in bollards): bollards.append([round(q.x, 2), round(q.y, 2), up((q.x, q.y))])
assert all(road.distance(Point(p[:2])) > .25 for p in posts + bollards)
(HERE/'data/order_spots.json').write_text(json.dumps(dict(bollards=bollards, posts=posts))); print(len(bollards), 'bollards,', len(posts), 'posts')
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    x0, y0, x1, y1, S = -480, -600, -230, -312, 5; im = Image.new('RGB', ((x1 - x0)*S, (y1 - y0)*S), 'white'); d = ImageDraw.Draw(im); f = lambda c: [((p[0] - x0)*S, (y1 - p[1])*S) for p in c]
    for g, c in ((walk, (225, 220, 210)), (road, (150, 150, 155)), (flights, (225, 205, 120)), (union_all([*V.HOUSE.values()]), (235, 200, 180))):
        for p in shapely.get_parts(g):
            if p.geom_type == 'Polygon': d.polygon(f(p.exterior.coords), fill=c); [d.polygon(f(r.coords), fill=(245, 245, 240)) for r in p.interiors]
    for x, y, _ in bollards: a, b = f([(x, y)])[0]; d.ellipse([a - 2, b - 2, a + 2, b + 2], fill=(0, 0, 0))
    for x, y, _, u, v in posts: a, b = f([(x, y), (u, v)]); d.line([a, b], fill=(200, 0, 0), width=2); d.ellipse([a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6], fill=(0, 150, 0))
    im.save(HERE/'cache/spots.png')
