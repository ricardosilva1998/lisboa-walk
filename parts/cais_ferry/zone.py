# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the river terminal lies in the town: which ground of the simple city goes, and what of it we draw again round our own (the page hides ground by whole triangles, by their middles).
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_ferry/zone.py   -> data/zone.json {strip: [[kind, 9 numbers]...]}, place.json"""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'cais_do_sodre')); sys.path.insert(0, str(HERE))
import plan, tiles
import dry                                                                                              # noqa: F401   stands in for Blender
import fframe as F, ft_shore, ft_pier as P
Z = lambda pts: Polygon([F.W(*p) for p in pts])
def zone():
    house = [(-.6, 0), (-.6, F.LAND), *F.TAIL, (0, 0)]; u = np.unique(np.r_[np.linspace(0, ft_shore.RUN[-1], 60), ft_shore.RUN]); shore = [tuple(ft_shore.at(q, -10.5)) for q in u] + [tuple(ft_shore.at(q, 9.4)) for q in u[::-1]]
    decks = [(P.GAL0 - .4, P.GAL1 + .4, F.GEND - .4, 0), (F.GW0 - .3, F.GW1 + .3, -41, F.GEND), F.MAIN, F.STRIP_, (F.OPEN0 - .4, F.OPEN1 + .4, -48.7, -48)]; q = lambda a, b, c, d: Z([(a, c), (b, c), (b, d), (a, d)])
    return unary_union([Z(house).buffer(0), Z(shore).buffer(0)]).buffer(.3, join_style='mitre').buffer(-.3, join_style='mitre'), unary_union([q(*d) for d in decks]).buffer(.05, join_style='mitre')
OSM_PIERS = [[(-.2, 0), (7.5, 0), (7.5, -39.3), (11.8, -39.3), (11.8, -46.1), (17.1, -46.1), (17.1, -48.3), (-28.6, -48.3), (-28.6, -46.1), (-23.6, -46.1), (-23.6, -39.3), (-.2, -39.3)], [(49.9, 0), (57.8, 0), (57.8, -39.3), (71.5, -39.3), (71.5, -46.1), (76.4, -46.1), (76.4, -48.3), (31.4, -48.3), (31.4, -46.1), (36.2, -46.1), (36.2, -39.3), (49.9, -39.3)],
    [(100.2, 0), (108.1, 0), (108.1, -39.), (131.7, -39.), (131.7, -46.1), (136.3, -46.1), (136.3, -48.3), (91., -48.3), (91., -46.1), (95.9, -46.1), (95.9, -39.), (100.2, -39.)], [(165.9, 17.1), (171.8, 10.1), (181.6, -1.7), (181.4, -34.1), (179.1, -34.1), (177.6, -36.1), (173.2, -35.9), (172.7, -48.5), (204.0, -48.7), (204.0, -36.2), (191.2, -36.), (191.2, 1.4), (178.9, 16.2), (172.8, 23.4)]]      # the four piers of the map, a little wider: their simple plates go
def main():
    ZONE, decks = zone(); assert ZONE.geom_type == 'Polygon', ZONE.geom_type; ZONE = Polygon(ZONE.exterior); main_ = plan.region()[0]; own = unary_union([ZONE, *[Z(p) for p in OSM_PIERS]]).buffer(.05, join_style='mitre')
    X, K, H, _ = tiles.read(own.buffer(60).bounds); kinds = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; P_ = shapely.make_valid(shapely.polygons(X[:, :, :2])); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); flat = np.abs(n[:, 2]) > 1e-6; m = X[:, :, :2].mean(1); out = ~shapely.contains_xy(main_, *m.T)
    ours = flat & out & (shapely.area(shapely.intersection(P_, own)) > .01); area = unary_union([own, *P_[ours]]).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); area = Polygon(max(getattr(area, 'geoms', [area]), key=lambda g: g.area).exterior).simplify(.02)
    print('zone', round(ZONE.area), 'with piers', round(own.area), 'area', round(area.area), {kinds[i]: [int((ours & (K == i)).sum()), round(float(shapely.area(P_[ours & (K == i)]).sum()))] for i in np.unique(K[ours])})
    gone = flat & out & shapely.contains_xy(area, *m.T); T, k = plan.split(X[gone].astype(float), K[gone].astype(int), own.union(main_)); up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < 0; T[up] = T[up][:, ::-1]
    rest = ~flat & out & shapely.contains_xy(area, *m.T) & ~shapely.contains_xy(own.buffer(.5), *m.T); T, k = np.concatenate([T, X[rest]]), np.concatenate([k, K[rest]]); s, t = F.back(*T.reshape(-1, 3)[:, :2].T); z = T.reshape(-1, 3)[:, 2]
    print('strip', len(T), {kinds[i]: int((k == i).sum()) for i in np.unique(k)})
    near = shapely.distance(ZONE.exterior, shapely.points(T.reshape(-1, 3)[:, :2])) < .1
    for name, w in (('north', t > 24), ('east', (s < 0) & (t < 26)), ('west end', s > 146)):
        for a in range(-20, 210, 15): h = z[w & near & (s >= a) & (s < a + 15)]; len(h) and print('  seam', name, a, 'z', h.min().round(2), h.max().round(2))
    print('simple houses that go (middle in s, t):', {h: [round(float(v), 1) for v in F.back(*u)] for h, p in H.items() for u in p if area.contains(Point(u))}, '\nbeside:', {h: [round(float(v), 1) for v in F.back(*u)] for h, p in H.items() for u in p if not area.contains(Point(u)) and area.distance(Point(u)) < 25})
    hide = [[[round(x + a, 2), round(y + b, 2)] for a, b in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))] for h in ('222143564', '39658869') for x, y in next((p for q, p in H.items() if q.endswith(h)), [])]; print('hide', len(hide)); assert len(hide) >= 2
    line = [[round(x, 3), round(y, 3)] for x, y in area.exterior.coords[:-1]]; assert Polygon(line).is_valid
    door = Z([(F.DOOR0, F.NORTHW), (F.DOOR1, F.NORTHW), (F.DOOR1, F.LAND), (F.DOOR0, F.LAND)]); ring = lambda g: [[round(x, 3), round(y, 3)] for x, y in g.exterior.coords[:-1]]
    (HERE / 'data/zone.json').write_text(json.dumps(dict(strip=[[kinds[a], *[round(float(v), 3) for v in q.ravel()]] for a, q in zip(k, T)]), separators=(',', ':')))
    (HERE / 'place.json').write_text(json.dumps(dict(name='Cais do Sodré river terminal', add='addCaisFerry', outline=line, floors=[ring(door), ring(decks)], hide=hide, noCars=[line], files=[f'cais_ferry/{n}' for n in ('far', 'floor', 'part')]), ensure_ascii=False)); print('outline', len(line), 'points')
if __name__ == '__main__': main()
