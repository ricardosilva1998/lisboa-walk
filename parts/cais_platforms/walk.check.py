# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk from the front doors to every platform? Level floor minus walls and posts, body .3 m, joined pieces. No Blender:
uv run -q --with numpy --with shapely python parts/cais_platforms/walk.check.py [--map]"""
import importlib, sys
import dry, frame as F, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
mods = [importlib.import_module(n) for n in ('pf_track', 'pf_roof', 'pf_head', 'pf_hall', 'pf_exits', 'pf_vest') if (F.HERE / f'{n}.py').exists()]; import build
W = F.W; P = [Polygon([W(s, lo(s)) for s in np.linspace(-2, F.END, 60)] + [W(s, hi(s)) for s in np.linspace(F.END, -2, 60)]) for _, lo, hi in F.PLATFORMS] + [Polygon([W(a, c), W(b, c), W(b, d), W(a, d)]) for a, b, c, d in F.FLOORS_IN] + [Polygon(q) for m in mods for q in getattr(m, 'FEET', [])]
for m in mods:
    for q in getattr(m, 'FEET', []): assert sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0, (m.__name__, 'floor piece turned over', q)
hit = [LineString([W(*a), W(*b)]).buffer(.3) for m in mods for a, b, z0, z1 in m.WALLS if z0 < F.FLOOR + 1.6 and z1 > F.FLOOR + .3] + [Point(W(s, t)).buffer(r + .3) for m in mods for s, t, r, z0, z1 in m.POSTS]
floor = unary_union([p.buffer(.01) for p in P]); free = floor.difference(unary_union(hit)); parts = sorted(getattr(free, 'geoms', [free]), key=lambda g: -g.area); start = parts[0]
back = lambda p: (round(-(p.x + 757) * .9425 + (p.y + 662) * .334), round((p.x + 757) * .334 + (p.y + 662) * .9425))
print('floor', round(floor.area), 'm2, free', round(free.area), 'joined', round(start.area)); [print('  closed off', round(g.area, 1), 'm2 at s, t', back(g.centroid)) for g in parts[1:15] if g.area > .5]
door = LineString([__import__('station_world').world(-1.6, -8), __import__('station_world').world(-1.6, 8)]); bad = []
for n, p in {'platform 1': W(50, 22.4), 'platform 2': W(60, 8), 'platform 3': W(12, 2.2), 'platform 3 end': W(200, 3), 'platform 4': W(20, -9), 'platform 5': W(60, -15.5), 'platform 6': W(100, -26), 'passage': W(-5, 0), 'concourse': W(-20, -10), 'north side door': W(-27.5, 3.6), 'south side door': W(-25.95, -42.8), 'entrance': W(-68, -14)}.items():
    if start.distance(Point(p)) > .05: bad.append(n)
print('front doors open into the hall:', round(start.intersection(door).length, 1), 'm'); assert not bad, f'not reached: {bad}'
if '--map' in sys.argv:
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = floor.bounds; k = 5; im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), 'white'); d = ImageDraw.Draw(im)
    for g, c in [(q, (230, 120, 110)) for q in getattr(floor, 'geoms', [floor])] + [(q, (120, 190, 130) if q is start else (240, 200, 60)) for q in parts]:
        for r, c_ in [(g.exterior, c)] + [(i, 'white') for i in g.interiors]: d.polygon([((x - x0) * k, (y1 - y) * k) for x, y in r.coords], c_)
    im.save(F.HERE / 'cache/walk.png')
