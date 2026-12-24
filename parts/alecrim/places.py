# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where trees, lamps, tram poles and bollards stand -> data/places.json {thing: [[x, y, z, degrees, scale]...]}. After place.py.
Trees: OpenStreetMap points (limes on the square, stone pines and palms in the garden of Largo do Barão de Quintela). Lamps, poles, bollards: rules along the kerbs, no map has them.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/places.py"""
import json, math, pathlib, re, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import place as P
import tiles
from osm import load
G = np.load(HERE / 'cache/ground.npz'); T, K, N = G['T'].astype(float), G['K'], tiles.INDEX['kinds']; flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3; T, K = T[flat], K[flat]; Q = shapely.polygons(T[:, :, :2]); TREE = shapely.STRtree(Q)
area = lambda *k: unary_union(list(Q[np.isin(K, [N.index(q) for q in k])])).buffer(.02).buffer(-.02)
SQUARE = Polygon([(-629, -487), (-650, -468), (-683, -468), (-690, -487), (-675, -502), (-650, -525), (-636, -512)]).buffer(4); FOUNTAIN = (-656.1, -493.0); KIOSK = (-636.3, -498.0); STATUE = (-466., -331.)
def at(x, y):
    r = [(float(np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], T[i][:, 2]) @ [x, y, 1]), N[K[i]]) for i in TREE.query(Point(x, y), predicate='intersects')]; return max(r) if r else (None, None)
def walls_():
    """Wall lanterns up Rua do Alecrim (geo-098, 389, 1402): at the joint between two houses, some 25 m apart on each side, 4.7 m over the pavement."""
    A = load(); way = unary_union([A[4][w] for w, t in A[3].items() if w in A[4] and t.get('name') == 'Rua do Alecrim']); r = []
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a) / math.dist(a, b); o = np.array([d[1], -d[0]]); p = a + d * .35
        if way.distance(Point(p + o * 6)) < 4.5 and abs(d @ (.4, .917)) > .9 and p[1] > -540 and all(math.dist(p, q[:2]) > 24 or (np.array(q[5]) @ o) < 0 for q in r): r.append([*p.round(2).tolist(), round(f['z'][0] + 4.7, 2), round(math.degrees(math.atan2(o[1], o[0])) % 360, 1), 1, o.tolist()])
    return [q[:5] for q in r]
def main():
    R = np.random.default_rng(1755); out = Polygon(json.loads((HERE / 'place.json').read_text())['outline']).buffer(-.8); houses = unary_union([g for t, g in load()[-1].values() if 'building' in t and g.area > 15 and t['building'] != 'roof']); road = area('asphalt', 'sett', 'tram'); lines = [l for l in np.split(G['rails'], G['cuts'][:-1]) if len(l) > 1]; tracks = shapely.STRtree([LineString(l[:, :2]) for l in lines])
    [shapely.prepare(g) for g in (out, houses, road)]; S = {}; taken = [(*FOUNTAIN, 4.5), (*KIOSK, 1.1), (*STATUE, 2.2)]
    def put(what, x, y, w=0., k=1., room=1.2, wall=.6):
        p = Point(x, y); z, kind = at(x, y)
        if z is None or not out.contains(p) or houses.distance(p) < wall or road.distance(p) < .30 or kind in ('steps', 'stone') or any(math.hypot(x - a, y - b) < room + r for a, b, r in taken) or len(tracks.query(p, predicate='dwithin', distance=1.45)): return False
        S.setdefault(what, []).append([round(x, 2), round(y, 2), round(z, 2), round(w % 360, 1), round(k, 2)]); taken.append((x, y, .3)); return True
    from plan import ROW      # nine limes at the south-west edge of the square stand in cais_do_sodre
    taken += [(x, y, .3) for x, y, *_ in ROW]; lost = []
    for line in (HERE / 'cache/study.txt').read_text().splitlines():
        if m := re.match(r"node \d+ \((-?[\d.]+),(-?[\d.]+)\) (.*'natural': 'tree'.*)", line):
            x, y = float(m[1]), float(m[2])
            if not out.contains(Point(x, y)) or any(math.hypot(x - a[0], y - a[1]) < 1.5 for a in ROW): continue
            for dx, dy in ((0, 0), (1.1, -.9), (-1.1, .9), (1.2, .8), (-1.2, -.8)) if 'Phoenix' in m[3] else ((0, 0),):      # one node stands for three palms
                kind = 'pine' if 'Pinus' in m[3] else 'washingtonia' if 'Phoenix' in m[3] else 'nettle'
                if not put(kind, x + dx, y + dy, R.uniform(0, 360), R.uniform(.62, .78) if kind == 'pine' else R.uniform(.55, .75) if kind == 'washingtonia' else R.uniform(.84, 1.02), room=.9, wall=1.6): lost.append((kind, x, y, at(x, y)))
    kerb = road.buffer(.75); rings = [g for p in getattr(kerb, 'geoms', [kerb]) for g in (p.exterior, *p.interiors) if g.length > 30]
    def along(what, step, where, turn=0., **kw):
        for g in rings:
            for s in np.arange(step / 2, g.length, step):
                p, q = g.interpolate(s), g.interpolate(min(s + .5, g.length))
                if where.contains(p): put(what, p.x, p.y, math.degrees(math.atan2(q.y - p.y, q.x - p.x)) + turn, **kw)
    import star                                                      # pairs left and right of the square's middle line (627, 655, 670), the far half mirrored
    for u in (6.7, -3.5, -20.9, -31.1):
        for v in (-4.4, 4.4):
            x, y = star.S + star.U * u + star.V * v; put('lamp_post', x, y, 0, room=1.0) or lost.append(('lamp_post', round(x, 1), round(y, 1), at(x, y)))
    along('lamp_post', 27, box(-503, -356, -430, -270), room=6)      # Largo do Barão de Quintela
    S['lamp_wall'] = walls_()
    for l in [l for l, on in zip(lines, np.load(HERE / 'cache/ground.npz')['live']) if on]:                                    # green tram poles where the footway is wide enough
        g = LineString(l[:, :2])
        for s in np.arange(6, g.length, 24):
            p, q = g.interpolate(s), g.interpolate(min(s + .5, g.length)); a = math.atan2(q.y - p.y, q.x - p.x)
            for o in (2.4, 3.2, 4.2, -2.4, -3.3, -4.4, 5.4, -5.4):
                if put('tram_pole', p.x - math.sin(a) * o, p.y + math.cos(a) * o, math.degrees(a) + (180 if o < 0 else 0), room=9., wall=.35): break
    along('bollard', 2.2, SQUARE.union(box(-790, -480, -560, -350)), room=.45, wall=.9)
    assert not any(tracks.query(Point(q[0], q[1]), predicate='dwithin', distance=1.4).size for v in S.values() for q in v)
    lawn = max(getattr(area('green'), 'geoms', [area('green')]), key=lambda g: g.area); g = LineString(lawn.buffer(-.25).exterior.coords); fence = []      # low iron fence round the garden, photos 1402, 1438
    for d in np.linspace(0, g.length, round(g.length / 1.5) + 1): p = g.interpolate(d); fence.append([round(p.x, 2), round(p.y, 2), round(float(tiles.heights(T, [(p.x, p.y)])[0]), 2)])
    print('garden', round(lawn.area), 'm2, fence', round(g.length), 'm'); assert np.isfinite(fence).all(); (HERE / 'data/fence.json').write_text(json.dumps(fence))
    (HERE / 'data/places.json').write_text(json.dumps(S, separators=(',', ':'))); print({k: len(v) for k, v in S.items()}, 'not placed', lost)
if __name__ == '__main__': main()
