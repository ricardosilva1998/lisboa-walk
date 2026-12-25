# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground, walls and places of things for near.js, from the city's own ground (ground.py), the map and the city's tree list.
Writes data/floor.json, data/walk.json and shots/05-plan.jpg. uv run -q --with numpy --with shapely --with matplotlib --with pillow python parts/saldanha/floor.py"""
import json, math, pathlib
import numpy as np, shapely
from shapely import LineString, Point, Polygon, STRtree
from shapely.ops import nearest_points
HERE = pathlib.Path(__file__).resolve().parent; J = lambda p: json.loads((HERE / p).read_text()); AT = (200, 2250, 70)
B = math.radians(341.9)
def xy(lat, lon): e, n = (lon + 9.13937) * 111320 * math.cos(math.radians(38.713798)), (lat - 38.713798) * 111000; return e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B)
KIND = {'asphalt': 'asphalt', 'green': 'green', 'steps': 'steps', 'stone': 'kerb'}      # all else is stone paving
def main():
    plan, shape, city = J('data/plan.json'), J('data/shape.json'), J('data/city.json'); P = Polygon(plan['outline']); own = {k: Polygon(v['ring']) for k, v in plan['own'].items()}; houses = shapely.union_all(list(own.values())); hidden = houses.buffer(-.35)
    d = np.load(HERE / 'cache/city-ground.npz'); T, K, names = d['t'], d['k'], d['names']; out = {}
    for t, k in zip(T, K):
        name = KIND.get(str(names[k]), 'paving'); q = Polygon(t[:, :2]); m = Point(t[:, :2].mean(0))
        if q.area < 1e-4:
            if P.buffer(-.01).covers(LineString(t[:, :2])) and not hidden.covers(m): out.setdefault('kerb', []).append(t)
            continue
        if hidden.covers(q): continue
        if P.covers(q): out.setdefault(name, []).append(t); continue
        g = q & P; n = np.cross(t[1] - t[0], t[2] - t[0]); lift = lambda x, y: t[0][2] - (n[0] * (x - t[0][0]) + n[1] * (y - t[0][1])) / n[2]
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type != 'Polygon' or part.area < 1e-3: continue
            for w in shapely.constrained_delaunay_triangles(part).geoms:
                c = shapely.geometry.polygon.orient(w, 1).exterior.coords[:3]; out.setdefault(name, []).append(np.array([(x, y, lift(x, y)) for x, y in c]))
    mesh = {}
    for k, v in out.items():
        v = np.round((np.array(v) - AT) * 1000).astype(int); a, i = np.unique(v.reshape(-1, 3), axis=0, return_inverse=True); f = i.reshape(-1, 3); e = a[f].astype(float); up = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])[:, 2]; flip = (up < 0) & (k != 'kerb'); f[flip] = f[flip][:, ::-1]; mesh[k] = dict(p=a.ravel().tolist(), i=f.ravel().tolist()); print(k, len(f), 'triangles', round(float(np.abs(up).sum() / 2e6)), 'm2')
    flat = [(k, t) for k, v in out.items() if k != 'kerb' for t in v]; tree = STRtree([Polygon(t[:, :2]) for _, t in flat])
    def level(x, y):
        best = None
        for i in tree.query(Point(x, y), 'intersects'):
            t = flat[i][1]; n = np.cross(t[1] - t[0], t[2] - t[0]); z = t[0][2] - (n[0] * (x - t[0][0]) + n[1] * (y - t[0][1])) / n[2]; best = max(best or -1e9, float(z)), flat[i][0]; best = best if isinstance(best, float) else best[0]
        return best
    road = shapely.union_all([Polygon(t[:, :2]).buffer(.02) for t in out['asphalt']]).buffer(-.02); green = shapely.union_all([Polygon(t[:, :2]).buffer(.02) for t in out['green']]); walkable = P - road - houses
    things = json.loads((HERE.parents[0] / 'props/cache/street_things.json').read_text())['elements']; P2 = P.buffer(-1); placed = {}
    for e in things:
        if 'lat' not in e: continue
        p = xy(e['lat'], e['lon']); t = e['tags']
        if not P2.contains(Point(p)): continue
        what = 'shelter' if t.get('shelter') == 'yes' and t.get('highway') == 'bus_stop' else t.get('amenity') or t.get('highway') or t.get('railway') or t.get('barrier') or t.get('shop') or t.get('emergency') or 'other'; placed.setdefault(what, []).append([round(p[0], 2), round(p[1], 2)])
    print({k: len(v) for k, v in placed.items()}); print({k: v for k, v in placed.items() if len(v) < 14})
    # trees: the city's list inside the outline, moved off the road and away from walls
    trees = []
    for x, y, s in city['trees']:
        p = Point(x, y)
        if not P.contains(p) or houses.buffer(1.2).contains(p): continue
        if road.contains(p) or road.distance(p) < .5: q = nearest_points(walkable.buffer(-.6), p)[0]; p = q if q.distance(p) < 2.5 else None
        if p is None or any(math.dist((p.x, p.y), t[:2]) < 2 for t in trees): continue
        z = level(p.x, p.y)
        if z is not None: trees.append([round(p.x, 2), round(p.y, 2), round(z, 2), s])
    heights = np.load(HERE / 'cache/grid.npz'); over = np.nan_to_num(heights['s'] - heights['g'])
    for t in trees: j, i = int(round(t[1] - 1420)), int(round(t[0] + 420)); h = float(np.percentile(over[j - 2:j + 3, i - 2:i + 3], 85)); t.append(round(min(max(h, 5.), 17.), 1))      # the scan is older than the young rows: at least 5 m
    R = np.random.default_rng(4); beds = green.buffer(-.55); shrubs = []; x0, y0, x1, y1 = beds.bounds
    for x in np.arange(x0, x1, 1.5):
        for y in np.arange(y0, y1, 1.5):
            q = Point(x + R.uniform(-.5, .5), y + R.uniform(-.5, .5))
            if R.random() < .72 and beds.contains(q) and all(math.dist((q.x, q.y), t[:2]) > .8 for t in trees): z = level(q.x, q.y); shrubs.append([round(q.x, 2), round(q.y, 2), round(z, 2)])
    print(len(shrubs), 'shrubs')
    # lamps: along the kerbs of the big roads every 28 m, half a metre behind the kerb, clear of trees and shelters; the arm looks to the road
    lamps = []; big = road.buffer(-3).buffer(3); busy = [Point(t[:2]) for t in trees] + [Point(q) for q in placed.get('shelter', [])]
    for ring in [r for g in getattr(big, 'geoms', [big]) for r in (g.exterior, *g.interiors)]:
        for s in np.arange(8, ring.length - 6, 14):
            a, b = ring.interpolate(s - .5), ring.interpolate(s + .5); L = a.distance(b); u = ((b.x - a.x) / L, (b.y - a.y) / L); p = ring.interpolate(s)
            for g in (1, -1):
                q = Point(p.x + g * u[1] * .6, p.y - g * u[0] * .6)
                if walkable.buffer(-.3).contains(q) and all(math.dist((q.x, q.y), l[:2]) > 26 for l in lamps) and all(q.distance(o) > 2.2 for o in busy) and houses.distance(q) > 2.5: lamps.append([round(q.x, 2), round(q.y, 2), round(level(q.x, q.y), 2), round(math.atan2(-g * -u[0], -g * u[1]), 3)]); break
    def set_(p, gap):      # [x, y, z, direction to the nearest road], pushed out of the road
        q = Point(p); q = q if walkable.contains(q) and road.distance(q) > gap else nearest_points(walkable.difference(road.buffer(gap)), q)[0]; e = nearest_points(road, q)[0]; return [round(q.x, 2), round(q.y, 2), round(level(q.x, q.y), 2), round(math.atan2(e.y - q.y, e.x - q.x), 3)]
    things = {k: [set_(p, g) for p in placed.get(m, [])] for k, m, g in (('bench', 'bench', .8), ('shelter', 'shelter', 1.6), ('metro', 'subway_entrance', .6), ('bin', 'waste_basket', .6), ('hydrant', 'fire_hydrant', .4), ('bikes', 'bicycle_rental', 1), ('hoop', 'bicycle_parking', .6), ('charger', 'charging_station', .5), ('kiosk', 'kiosk', 2.6))}
    walls = []
    for k, b in shape.items():
        for l in b['lots']:
            if l['d'] == 0: walls += [[*a, *e, b['low'], round(b['base'] + l['top'], 1)] for a, e in [(p['pts'][i + 1], p['pts'][i]) for p in l['paths'] for i in range(len(p['pts']) - 1)] + [(e, a) for a, e in l['backs']]]
    print(len(trees), 'trees', len(lamps), 'lamps', len(walls), 'walls'); (HERE / 'data/floor.json').write_text(json.dumps(dict(at=AT, mesh=mesh, trees=trees, shrubs=shrubs, lamps=lamps, things=things), separators=(',', ':'))); (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=walls), separators=(',', ':')))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
    C = dict(asphalt='#555', paving='#e8e4da', green='#9c7', steps='#c84'); f, a = plt.subplots(figsize=(12, 16)); a.add_collection(PolyCollection([t[:, :2] for _, t in flat], facecolors=[C[k] for k, _ in flat]))
    for k, q in own.items(): a.fill(*q.exterior.xy, '#c9b', ec='k', lw=.4); a.text(q.centroid.x, q.centroid.y, k, fontsize=6, ha='center')
    a.plot(*zip(*[t[:2] for t in trees]), 'g.', ms=6); a.quiver([l[0] for l in lamps], [l[1] for l in lamps], [math.cos(l[3]) for l in lamps], [math.sin(l[3]) for l in lamps], color='r', scale=60, width=.002)
    for k, v in placed.items():
        for x, y in v: a.text(x, y, k[:9], fontsize=5, color='b')
    b = P.bounds; a.set_xlim(b[0], b[2]); a.set_ylim(b[1], b[3]); a.set_aspect('equal'); a.grid(alpha=.3); f.tight_layout(); f.savefig(HERE / 'shots/05-plan.jpg', dpi=100)
main()
