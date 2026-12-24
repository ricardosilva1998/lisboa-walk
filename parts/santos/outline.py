# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our outline against the neighbours' real ones -> data/outline.json, cache/outline.png.     ./run.sh outline.py
North edge: middle of the fronts of Avenida 24 de Julho (their houses are ours); east: cais_do_sodre, cais_platforms (tracks) and cais_ferry (terminal) keep theirs, we end exactly on their line; south: top of the quay wall."""
import json, pathlib
import shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; P = HERE.parent
WEST = [(-1604, -537), (-1612, -440), (-1614, -400), (-1606, -326), (-1575, -326)]      # Cais da Viscondessa, west end of the shed w155614405, across the tracks to the avenue
NORTH = [(-1560, -318), (-1543, -330), (-1541, -275), (-1450, -270), (-1444, -346), (-1360, -374), (-1346, -376), (-1326, -270), (-1300, -270), (-1310, -385), (-1290, -392), (-1210, -426), (-1155, -440), (-1150, -375), (-1095, -372), (-1050, -400), (-1030, -388), (-960, -408), (-955, -430), (-885, -435), (-873, -437), (-862, -440), (-846, -448), (-784, -470), (-784, -560), (-815, -570)]      # Jardim de Santos, Largo Vitorino Damásio, the front houses and Praça Dom Luís inside, up to the line of Cais do Sodré
EAST = [(-838, -605), (-740, -636), (-742, -752)]
SOUTH = [(-908, -738), (-1032, -622), (-1052, -600), (-1068, -612), (-1075, -606), (-1098, -587), (-1262, -574.3), (-1604, -542)]
FOOT = [(-1070.4, -611), (-1066.9, -614.5), (-1058.7, -606.8), (-1031.2, -635), (-1008, -662), (-1012.5, -667.4), (-1006.9, -673.2), (-999.6, -667.5), (-943.1, -725), (-949.2, -729.4), (-947, -731.7), (-941, -727), (-918.5, -750.6), (-905, -737)]      # foot of the paved slope of Cais do Gás, with its two piers (map 1123954099, 1123954100, 1046110460, 714594684, 430399067)
SITES = (98426000, 1539114968); RAMPS = [(-1343, -346, -1329, -320), (-1318, -347, -1300, -326), (-1303, -312, -1274, -262)]      # two fenced building sites and two garage ramps and the end of the pit, where the simple city has a raw pit or hill: ours, laid flat
def flat(): O = {w['id']: w for w in json.loads((HERE / 'data/osm.json').read_text())['ways']}; return [Polygon(O[i]['p']).buffer(1.5) for i in SITES] + [shapely.box(*b) for b in RAMPS]
def theirs(): return {k: Polygon(json.loads((P / k / 'place.json').read_text())['outline']).buffer(0) for k in ('cais_do_sodre', 'cais_platforms', 'cais_ferry', 'rocha')}
def ours():
    g = Polygon(WEST + NORTH + EAST + [(-880, -760)] + SOUTH).union(Polygon(FOOT + [(-908, -735), (-1032, -619), (-1052, -599), (-1066, -610)]).buffer(0)); assert g.is_valid, shapely.is_valid_reason(g)
    g = unary_union([g, *flat()]).difference(unary_union(list(theirs().values())).buffer(.001, join_style='mitre')); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); return snap(Polygon(g.exterior))
def simple(g, r=60):      # the simple city's ground triangles round g, and which of them the page takes away for it: those with their middle inside
    from importlib import util
    s = util.spec_from_file_location('city_tiles', P / 'cais_do_sodre/tiles.py'); t = util.module_from_spec(s); s.loader.exec_module(t); X = t.read(g.buffer(r).bounds)[0]; q = shapely.polygons(X[:, :, :2]); X, q = X[shapely.area(q) > 1e-3], q[shapely.area(q) > 1e-3]; c = X.mean(1); return q, shapely.contains_xy(g, c[:, 0], c[:, 1]), c
def snap(g):      # our edge runs along whole triangles where no neighbour's line fixes it: no hole, nothing drawn twice
    q, m, c = simple(g); u = unary_union(list(theirs().values())); shapely.prepare(u); far = ~shapely.intersects(u, q)
    for _ in range(3):      # the city's pavements lie some metres over its roads: what overlaps ours by more than 1 m2 becomes ours too
        k = ~m & far; k[k] = shapely.area(shapely.intersection(q[k], shapely.union_all(q[m], grid_size=.01))) > 1; m = m | k
    n = shapely.contains_xy(u, c[:, 0], c[:, 1]) & ~m; s = shapely.union_all(q[m], grid_size=.01).union(shapely.union_all(q[n], grid_size=.01).intersection(g)); g = s.union(g.difference(shapely.union_all(q, grid_size=.01).buffer(.02))).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').difference(u.buffer(.001, join_style='mitre')); g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); return Polygon(g.exterior)
def stray(g):      # bits of simple ground in the water in front of our quay: also hidden (place.json "hide")
    from shapely.geometry import box
    import floors      # here, not above: floors needs this file
    q, m, c = simple(g); b = box(-1110, -660, -1020, -590).union(floors.sea().intersection(box(-1604, -700, -1000, -500))); k = ~m & shapely.contains_xy(b, c[:, 0], c[:, 1]) & ~shapely.contains_xy(g, c[:, 0], c[:, 1]); s = shapely.union_all(q[k], grid_size=.01).buffer(.05); return [[[round(a, 2) for a in p] for p in h.exterior.coords[:-1]] for h in getattr(s, 'geoms', [s])]
if __name__ == '__main__':
    from osm import W, line      # here, not above: far/osm.py has the same name
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    g = shapely.set_precision(ours(), .01); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); g = Polygon(g.exterior); assert g.is_valid; print('area', round(g.area), 'm2', 'holes', len(g.interiors)); (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/outline.json').write_text(json.dumps([[round(a, 2) for a in q] for q in g.exterior.coords[:-1]]))
    f, a = plt.subplots(figsize=(20, 11)); C = dict(building='#b06040', railway='#0090c0', highway='#c0a000', man_made='#40a060', barrier='#c080c0')
    for i, w in W.items():
        k = next((k for k in C if k in w.get('tags', {})), None); q = line(i)
        if k and any(-1660 < x < -740 and -850 < y < -250 for x, y in q): a.plot(*zip(*q), color=C[k], lw=.7)
    for (n, q), c in zip(theirs().items(), 'rbm'): a.plot(*q.exterior.xy, c, lw=1.5); a.text(*q.representative_point().coords[0], n, color=c)
    a.fill(*g.exterior.xy, '#00ff0030', ec='g', lw=2); a.set_xlim(-1660, -740); a.set_ylim(-850, -250); a.set_aspect('equal'); a.grid(alpha=.3); a.set_xticks(range(-1650, -740, 50)); f.tight_layout(); f.savefig(HERE / 'cache/outline.png', dpi=80)
