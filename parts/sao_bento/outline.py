# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground: hand-drawn open ground plus the houses we build -> place.json (outline), data/borders.json (every way in or out with its heights), data/footprints.json (houses with foot and roof from the laser). Stops when we touch another place.
uv run -q --python 3.13 --with shapely --with numpy python parts/sao_bento/outline.py"""
import sys; sys.path.insert(0, 'tools'); import guard
import json, pathlib, numpy as np, shapely
from shapely.geometry import Polygon
import scan
HERE = pathlib.Path(__file__).resolve().parent; M = json.loads((HERE / 'data/map.json').read_text())
OPEN = [(-1412.2, 317.2), (-1398.5, 306.1), (-1348.6, 266.1), (-1268.8, 346.2), (-1261.9, 356.3), (-1254.1, 364.3), (-1256.4, 366.5), (-1225.8, 398.8), (-1186.6, 439.4), (-1175.3, 428.6), (-1172, 433), (-1146, 433),
        (-1146, 425), (-1129.5, 421), (-1129.5, 398), (-1140, 390), (-1140, 200), (-1134.3, 201), (-1134.3, 197), (-1143, 196), (-1139, 178), (-1139, 168), (-1160, 130), (-1166, 90), (-1200, 90), (-1207, 96), (-1248, 140), (-1243, 113.5), (-1279, 113.5), (-1300, 118), (-1313, 107), (-1334, 120), (-1394, 176), (-1398, 184), (-1392, 195), (-1380, 208), (-1350, 228), (-1345, 240), (-1362, 256), (-1378, 266), (-1392, 267), (-1402.5, 274.5), (-1396, 284), (-1403, 289), (-1416, 302), (-1420.5, 308)]
WAYS = {  # way: two ends of the seam, who is on the other side
 'Calçada da Estrela, up to the Basílica': [(-1412.2, 317.2), (-1420, 308.55), 'estrela'], 'Rua Almeida Brandão': [(-1392, 267), (-1402.5, 274.5), 'simple city'], 'Rua Miguel Lupi': [(-1398, 184), (-1392, 195), 'simple city'], 'Rua Miguel Lupi, garden side': [(-1395.9, 179.8), (-1398, 184), 'simple city'],
 'Rua das Francesinhas': [(-1313, 107), (-1334, 120), 'simple city'], 'Avenida Dom Carlos I': [(-1247, 113.5), (-1279, 113.5), 'simple city'], 'Calçada da Estrela and Rua de São Bento, south': [(-1166, 90), (-1200, 90), 'simple city'],
 'Travessa da Peixeira': [(-1139, 178.1), (-1139, 169.2), 'simple city'], 'Travessa da Arrochela': [(-1134.3, 201), (-1134.3, 197), 'simple city'], 'Rua Nova da Piedade': [(-1129.5, 414), (-1129.5, 401.3), 'simple city'], 'Rua de São Bento, north': [(-1169, 433), (-1147, 433), 'simple city']}
AGREED = {'Calçada da Estrela, up to the Basílica': [(-1412.2, 317.2, 38.59), (-1414.8, 314.3, 38.44), (-1416.1, 312.9, 38.39), (-1417.4, 311.4, 38.33), (-1420, 308.55, 38.65), (-1421.09, 308.61, 38.74), (-1427, 306.5, 39.34), (-1432.8, 304.37, 39.82)]}  # x, y, z fixed with the neighbour, straight between; the ground is built from these, not from the laser
HOUSES = '''475523752 475523721 475523722 475523723 475523724 476964738 475523725 475523726 475523727 475523728 476964735 1322921090 475523729 271704594 272457890 476964748 475523730 272457892 271704595 475523731 475523732 475877354 475877349 475877350 475877351
 270742312 270742197 270742263 270742311 270742397 270742386 270742379 270742349 271704587 475877344 475877343 271704591 476164482 129382997 129382998 129382999 129383000 1746632 476164473 476164474 476164475 475877372 475877373 475523840 476162236 475487282 1566332177'''.split()
area = lambda i: Polygon(*(lambda r: (r[0], r[1:]))(next(M['areas'][k + i]['rings'][0] for k in 'wr' if k + i in M['areas'])))
if __name__ == '__main__':
    H = {i: area(i) for i in HOUSES}; P = area('6456903'); u = shapely.unary_union([Polygon(OPEN).buffer(0), P, *H.values()])
    u = max(shapely.get_parts(u.buffer(.6, join_style=2).buffer(-.6, join_style=2)), key=lambda g: g.area); u = shapely.set_precision(Polygon(u.exterior).simplify(.05), .01); assert u.is_valid and u.geom_type == 'Polygon'
    for f in sorted(HERE.parent.glob('*/place.json')):      # one ground, one owner. The vehicles' "place" is the whole tram line and owns no ground
        if f.parent.name in ('sao_bento', 'vehicles'): continue
        o = json.loads(f.read_text())['outline']; a = u.intersection(Polygon(o).buffer(0)).area; assert a < 1, (f, a)
    z = np.load(HERE / 'cache/scan.npz'); xs, ys = np.meshgrid(np.arange(scan.X0, scan.X1 + 1.), np.arange(scan.Y0, scan.Y1 + 1.)); rows = {}
    for i, g in H.items():
        e = g.exterior; q = [e.interpolate(s) for s in np.arange(0, e.length, 2)]; foot = scan.at('ground', [p.x for p in q], [p.y for p in q]); m = shapely.contains_xy(g.buffer(-1.5), xs, ys); t = z['top'][m]
        rows[i] = {'xy': [[round(a, 2), round(b, 2)] for a, b in e.coords[:-1]], 'foot': [round(float(foot.min()), 1), round(float(foot.max()), 1)], 'roof': round(float(np.median(t)), 1), 'ridge': round(float(np.percentile(t, 95)), 1), 'm2': round(g.area)}
        assert u.contains(g.representative_point()) and rows[i]['roof'] - rows[i]['foot'][0] > 0, i
    ways = {}
    for n, (a, b, who) in WAYS.items():
        x, y = np.linspace(a, b, 5).T; ways[n] = {'from': a, 'to': b, 'z': [round(float(v), 2) for v in scan.at('ground', x, y)], 'other side': who, **({'agreed': AGREED[n]} if n in AGREED else {})}
        d = max(u.exterior.distance(shapely.Point(*p)) for p in (a, b)); d < 2.5 or print("OFF THE OUTLINE", n, [u.exterior.distance(shapely.Point(*p)) for p in (a, b)])
    J = lambda f, o: (HERE / f).write_text(json.dumps(o, ensure_ascii=False, indent=None if 'footprints' in f else 1))
    (HERE / 'place.json').write_text(json.dumps({'name': 'Palácio de São Bento', 'add': 'addSaoBento', 'outline': [[round(x, 2), round(y, 2)] for x, y in list(u.exterior.coords)[:-1]]}, ensure_ascii=False)); J('data/borders.json', ways); J('data/footprints.json', rows)
    print(round(u.area), 'm2', len(u.exterior.coords), 'points', len(H), 'houses'); [print(n, w['z']) for n, w in ways.items()]
