# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk from the canopy to the boat? Floors minus walls and posts, body .3 m, joined pieces, steps in height. No Blender:
uv run -q --with numpy --with shapely [--with pillow] python parts/cais_ferry/walk.check.py [--map]"""
import importlib, sys
import dry, build, fframe as F, ft_pier, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
mods = [importlib.import_module(n) for n in build.ALL]; G = [q for m in mods for q, _ in getattr(m, 'ground', list)()]
for q in G: assert sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0, ('floor piece turned over', q)
OUTSIDE = [(-2, F.LAND, F.FLOOR), (60, F.LAND, F.FLOOR), (60, 62, F.FLOOR), (-2, 62, F.FLOOR)]                       # the town's ground before the door, as wide as the canopy
WALLS, POSTS = [w for m in mods for w in m.WALLS], [p for m in mods for p in m.POSTS]
def free(door=()):
    """Every floor piece less what stops a body that stands on it: walls between .3 and 1.6 m over that very piece."""
    P = []
    for q in G + [OUTSIDE]:
        lo, hi = min(p[2] for p in q), max(p[2] for p in q); on = lambda z0, z1: z0 < lo + 1.6 and z1 > hi + .3 if hi - lo < 1 else z1 > lo + .3      # the long gangway: any wall beside it
        P.append(Polygon([p[:2] for p in q]).buffer(.01).difference(unary_union([LineString([a, b]).buffer(.3) for a, b, z0, z1 in [*WALLS, *door] if on(z0, z1)] + [Point(s, t).buffer(r + .3) for s, t, r, z0, z1 in POSTS if on(z0, z1)])))
    return unary_union(P)
one = free(); parts = sorted(getattr(one, 'geoms', [one]), key=lambda g: -g.area); start = next(p for p in parts if p.distance(Point(20.9, 40)) < .01); print('floor joined', round(start.area), 'm2'); [print('  closed off', round(g.area, 1), 'm2 at s, t', [round(v, 1) for v in g.representative_point().coords[0]]) for g in parts if g is not start and g.area > .5]
WAY = [(20.9, 40), (20.9, 29), (20.9, 22), (22, 15), (60, 14.2), (82, 13.5), (84.75, 12.5), (84.75, 9), (88, 6), (98, 4.2), (103.2, 4), (103.2, -5), (103.2, -26), (103.2, -40.5), (103.5, -43), (113.7, -43.8), (113.7, -47.9)]; line = LineString(WAY); out = line.difference(start.buffer(.001)); print('way', round(line.length), 'm, blocked', round(out.length, 2), 'm', out.wkt[:200] if out.length > .01 else ''); assert out.length < .01
top = lambda p: max((-(n[0] * (p.x - a[0]) + n[1] * (p.y - a[1])) / n[2] + a[2] for q in G if Polygon([v[:2] for v in q]).buffer(1e-6).contains(p) for a in [np.array(q[0])] for n in [np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))]), default=None)
Z = [(line.interpolate(d), d) for d in np.arange(16, line.length, .1)]; Z = [(top(p), d) for p, d in Z]; assert all(z is not None for z, _ in Z), [d for z, d in Z if z is None][:5]; jump = max(abs(a[0] - b[0]) for a, b in zip(Z, Z[1:])); print('from', round(Z[0][0], 2), 'to', round(Z[-1][0], 2), 'largest step in 10 cm', round(jump, 3)); assert jump < .05
for n, p in {'corridor east end': (11, 14), 'hall bench side': (88, 3.4), 'pontoon west': (92.6, -47.1), 'pontoon east strip': (134, -47.), 'behind the hut': (129.6, -43)}.items(): assert start.distance(Point(p)) < .35, n
shut = free(ft_pier.SEA_DOOR); print('shut without boat:', 'boarding edge closed' if not any(g.contains(Point(113.7, -48.4)) and g.contains(Point(103.5, -43)) for g in getattr(shut, 'geoms', [shut])) else 'OPEN')
deck = Polygon([(80, -60), (150, -60), (150, -48.12), (80, -48.12)]); assert start.intersection(deck).difference(Polygon([(F.OPEN0 - .4, -49), (F.OPEN1 + .4, -49), (F.OPEN1 + .4, -48), (F.OPEN0 - .4, -48)])).area < .05, 'one can fall into the river'
if '--map' in sys.argv:
    from PIL import Image, ImageDraw
    k = 8; im = Image.new('RGB', (150 * k, 115 * k), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((145 - p[0]) * k, (63 - p[1]) * k); [d.polygon([at(c) for c in g.exterior.coords], (120, 190, 130) if g is start else (240, 200, 60)) or [d.polygon([at(c) for c in i.coords], 'white') for i in g.interiors] for g in parts]; d.line([at(p) for p in WAY], (200, 30, 30), 2); im.save(F.HERE / 'cache/walk.png')
assert not start.contains(Point(87.8, F.MIDT)) and not start.contains(Point(60, F.MIDT)), 'the check sees no walls'      # it once did
build.walk(mods)                                                                                        # data/walk.json: all checks passed
