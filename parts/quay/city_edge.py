# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the quay meets the SIMPLE city (no detailed neighbour online): steps at the border, city ground lying over our floor, holes just outside. Drawn as far/tiles.js does: a triangle goes when its middle is inside an outline.
uv run -q --with numpy --with pillow --with "shapely>=2.1" python parts/quay/city_edge.py [far folder] [more places that go online with it ...]"""
import json, pathlib, sys
import numpy as np, shapely
from shapely import Polygon
R = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'far'), str(R / 'parts/quay/cache')]
from edges import Ground, edge, read
from at import at, tris
FAR = pathlib.Path(sys.argv[1] if sys.argv[1:] else R / 'far'); near = lambda a, z: min(a, key=lambda v: abs(v - z))
ENDS = dict(quay=((357.9, -871.4), (689.58, -898.45)), quay_east=((688.73, -895.57), (1695.78, -348.53))); line = lambda f: Polygon(json.loads((R / f'parts/{f}/place.json').read_text())['outline'])
ON = json.loads((R / 'app/places.json').read_text()); gone = shapely.union_all([line(n).buffer(0) for n in {*ON, 'quay', 'quay_east', 'sul_sueste', *sys.argv[2:]} if 'outline' in json.loads((R / f'parts/{n}/place.json').read_text())])
for n in ('quay', 'quay_east'):
    o = line(n); others = gone.difference(o.buffer(.02)); T = read(FAR, o.bounds); T = T[~shapely.contains_xy(gone, *T[:, :, :2].mean(1).T)]
    city = Ground(T); F = [m for m in tris(str(R / f'parts/{n}/dock.glb')) if 'floor' in m[0] or 'coping' in m[0]]
    c = shapely.get_coordinates(o.exterior); i, j = (int(np.hypot(*(c - p).T).argmin()) for p in ENDS[n]); land = shapely.LineString(c[i : j + 1])      # as edge.js bends it in the page: 3 m wide, up to 1 m, towards the height 30 cm outside
    for _, P in F:
        for v in P.reshape(-1, 3):
            p = shapely.Point(v[0], -v[2]); d = land.distance(p)
            if d >= 3: continue
            t = land.project(p); a, b = (np.array(land.interpolate(q).coords[0]) for q in (t, t + .05 if t < land.length - .06 else t - .05)); u = (b - a) / np.hypot(*(b - a)); w = np.array([u[1], -u[0]]) * .3; w = w if not o.contains(shapely.Point(a + w)) else -w
            g = [z for z in city.at(*(a + w)) if z <= v[1] + 1.5]
            if g and abs(max(g) - v[1]) <= 1: v[1] += (max(g) - v[1]) * (1 - d / 3)
    step, over, hole, k = [], [], [], 0
    for a, q in edge(o.exterior.coords, 1):
        w = (q - a) / np.hypot(*(q - a)); mine = at(F, *(a - w * .1))
        if not mine or others.distance(shapely.Point(a)) < .5: continue
        z = mine[-1][0]; k += 1; c = city.at(*q); c = near(c, z) if c else None
        if c is None or c < z - 2: hole.append((a, next((d for d in np.arange(.1, 12, .1) if any(v > z - 2 for v in city.at(*(a + w * d)))), 99)))
        elif abs(c - z) > .05: step.append((a, c - z))
        i = next((d for d in np.arange(2.9, 0, -.1) if (m := at(F, *(a - w * d))) and any(v > m[-1][0] for v in city.at(*(a - w * d)))), 0)
        if i: over.append((a, i))
    say = lambda t, r: print(f'  {t}: {len(r)}', ' '.join(f'{v:+.2f}@({p[0]:.0f},{p[1]:.0f})' for p, v in sorted(r, key=lambda s: -abs(s[1]))[:12]))
    print(n, k, 'points of land edge beside the simple city'); say(f'steps over 5 cm, {sum(abs(v) > .15 for _, v in step)} over 15 cm (city minus quay)', step); say('city ground over our floor, how far in', over); say('no city ground outside, how wide', hole)
