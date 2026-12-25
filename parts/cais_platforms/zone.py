# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the platforms lie in the town: which ground of the simple city goes, and what of it we draw again round our own.
The page hides ground by whole triangles, by their middles. So: every simple triangle that touches our zone (outside the main place) goes, and the parts of it outside the zone come back as our strip.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_platforms/zone.py   -> data/zone.json {outline, strip: [[kind, 9 numbers]...]}, place.json"""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'cais_do_sodre'))
import plan, tiles
W, ZONE = plan.W, plan.RAILS                                                                            # platforms, tracks, yard: frame.py NORTH, SOUTH, STOP
back = lambda x, y: (-(x + 757) * .9425 + (y + 662) * .334, (x + 757) * .334 + (y + 662) * .9425)
WAYS = [Polygon([W(*p) for p in q]) for q in ([(-34.75, -5.9), (-22.3, -5.9), (-24.05, 3.92), (-34.2, 4.47)], [(-34.5, -26.), (-22.3, -26.), (-20., -28.3), (-20., -43.02), (-34.1, -42.97)])]      # side ways out (pf_exits.py)
def ways():
    """Adds the side ways out to place.json as it stands, without fetching the city's ground again."""
    f = HERE / 'place.json'; d = json.loads(f.read_text()); ring = lambda q: [[round(x, 3), round(y, 3)] for x, y in unary_union([Polygon(q), *WAYS]).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').simplify(.01).exterior.coords[:-1]]
    old = d['outline']; d['outline'] = ring(old); d['noCars'] = [d['outline'] if q == old else q for q in d['noCars']]; d['floors'][0] = ring(d['floors'][0]); assert Polygon(d['outline']).is_valid and Polygon(d['floors'][0]).is_valid; f.write_text(json.dumps(d, ensure_ascii=False)); print('outline', len(old), 'to', len(d['outline']), 'points, area', round(Polygon(old).area), 'to', round(Polygon(d['outline']).area))
def main():
    M = np.load(ROOT / 'far/cache/mesh.npz'); X, K = M['X'].astype(float), M['K']; kinds = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = ZONE.buffer(60).bounds
    q = (X[:, :, 0].max(1) > b[0]) & (X[:, :, 0].min(1) < b[2]) & (X[:, :, 1].max(1) > b[1]) & (X[:, :, 1].min(1) < b[3]); X, K = X[q], K[q]
    main_ = plan.region()[0]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); flat = np.abs(n[:, 2]) > 1e-6; P = shapely.make_valid(shapely.polygons(X[:, :, :2])); m = X[:, :, :2].mean(1)
    ours = flat & ~shapely.contains_xy(main_, *m.T) & (shapely.area(shapely.intersection(P, ZONE)) > .01); area = unary_union([ZONE, *P[ours]]).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); area = Polygon(max(getattr(area, 'geoms', [area]), key=lambda g: g.area).exterior)
    gone = flat & ~shapely.contains_xy(main_, *m.T) & shapely.contains_xy(area, *m.T)                        # all that disappears, also small ones that only lie between
    T, k = plan.split(X[gone], K[gone].astype(int), ZONE); up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < 0; T[up] = T[up][:, ::-1]
    rest = ~flat & ~shapely.contains_xy(main_, *m.T) & shapely.contains_xy(area, *m.T) & ~shapely.contains_xy(ZONE, *m.T); T, k = np.concatenate([T, X[rest]]), np.concatenate([k, K[rest]])      # kerb faces
    s, t = back(*T.reshape(-1, 3)[:, :2].T); z = T.reshape(-1, 3)[:, 2]; near = shapely.distance(ZONE.exterior, shapely.points(T.reshape(-1, 3)[:, :2])) < .05
    print('strip', len(T), {kinds[i]: int((k == i).sum()) for i in np.unique(k)}, 'area', round(area.area), 'zone', round(ZONE.area))
    for name, w in (('north', t > 20), ('south', (t < -10) & (s < 249)), ('west', s > 249)):
        for a in range(-10, 260, 20): h = z[w & near & (s >= a) & (s < a + 20)]; len(h) and print(name, a, 'z', h.min().round(2), h.max().round(2))
    hid, H = {}, tiles.read(area.bounds)[2]
    for h, p in H.items():
        for u in p:
            if area.contains(Point(u)): hid.setdefault(h, []).append([round(float(v), 1) for v in back(*u)])
    print('simple houses that go (middle in s, t):', hid)
    cabin = tiles.houses({'w430378205'}, area.bounds)['w430378205']; T, k = np.concatenate([T, cabin]), np.concatenate([k, np.full(len(cabin), len(kinds))]); kinds.append('house')      # a cabin beside the tracks, taken over as it is
    line = [[round(x, 3), round(y, 3)] for x, y in area.exterior.simplify(.02).coords[:-1]]; assert Polygon(line).is_valid
    miss = flat & ~shapely.contains_xy(main_, *m.T); assert (shapely.contains_xy(Polygon(line), *m[miss].T) == gone[miss]).all()
    (HERE / 'data/zone.json').write_text(json.dumps(dict(strip=[[kinds[a], *[round(float(v), 3) for v in q.ravel()]] for a, q in zip(k, T)]), separators=(',', ':')))
    import station_world; V = unary_union([plan.NAVE, Polygon([station_world.world(*q) for q in ((-.8, -9.6), (-.8, 9.6), (-21.3, 9.6), (-21.3, -9.6))]), *WAYS]).buffer(.05); assert V.geom_type == 'Polygon'      # floors inside the main place that are ours: entrance hall and concourse
    whole = unary_union([Polygon(line), V]).buffer(.06, join_style='mitre').buffer(-.06, join_style='mitre'); assert whole.geom_type == 'Polygon' and not whole.interiors; line = [[round(x, 3), round(y, 3)] for x, y in whole.simplify(.01).exterior.coords[:-1]]      # the halls belong to the outline: the page shows only the two nearest outlines in full, and the river terminal took our turn inside the station
    (HERE / 'place.json').write_text(json.dumps(dict(name='Cais do Sodré platforms', add='addCaisPlatforms', outline=line, floors=[[[round(x, 3), round(y, 3)] for x, y in V.exterior.simplify(.01).coords[:-1]]], hide=[], noCars=[line], files=[f'cais_platforms/{n}' for n in ('far', 'room', 'floor', 'part', 'halls')]), ensure_ascii=False)); print('outline', len(line), 'points')
if __name__ == '__main__': ways() if '--ways' in sys.argv else main()
