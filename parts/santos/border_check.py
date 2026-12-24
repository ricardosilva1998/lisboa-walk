# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground against Cais do Sodré's exact border heights (their data/border-west.json): steps over 10 cm.     ./run.sh border_check.py"""
import json, numpy as np, shapely, floors
R = json.loads((floors.ROOT/'parts/cais_do_sodre/data/border-west.json').read_text())['border']; o = []
for x, y, z, _, kind in R:
    if z is None or floors.OUT.exterior.distance(shapely.Point(x, y)) > .15: continue
    h = next((h for e in ((-.08, 0), (0, .08), (0, -.08), (.08, 0), (-.2, 0), (0, .2)) if (h := floors.height(x + e[0], y + e[1]))), None)
    if h: o.append((round(x, 1), round(y, 1), round(float(h[0] - z), 2), str(h[1]), kind))
bad = [q for q in o if abs(q[2]) > .1]; print('compared', len(o), 'points, over 5 cm', sum(abs(q[2]) > .05 for q in o), 'over 10 cm', len(bad), bad)
# against the simple city: our ground 6 cm inside the line, the triangles it still draws 6 cm outside
import outline
q, m, c = outline.simple(floors.OUT); T = floors.tiles.read(floors.OUT.buffer(60).bounds)[0]; e = T.mean(1); T = T[~shapely.contains_xy(floors.OUT, e[:, 0], e[:, 1])]; N = shapely.union_all(list(outline.theirs().values())).buffer(1); W = floors.sea().buffer(4); l = floors.OUT.exterior; o = []
s = np.arange(0, l.length, .5); p = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); d = shapely.get_coordinates(shapely.line_interpolate_point(l, (s + .05) % l.length)) - p; n = np.c_[d[:, 1], -d[:, 0]]/np.hypot(*d.T)[:, None]*.06; n = np.where(shapely.contains_xy(floors.OUT, *(p + n).T)[:, None], -n, n); z = floors.tiles.heights(T, p + n)
kept = shapely.union_all([shapely.Polygon(r) for r in json.loads((floors.HERE/'data/kept_houses.json').read_text())]).buffer(.3); shapely.prepare(kept)
for (x, y), (a, b), h in zip(p, p - n, z):
    g = shapely.Point(x, y); r = floors.height(a, b)
    if r and np.isfinite(h) and not N.contains(g) and not W.contains(g) and not kept.contains(g): o.append((round(float(x), 1), round(float(y), 1), round(float(r[0] - h), 2), str(r[1])))
v = np.array([abs(k[2]) for k in o]); print('simple city: compared', len(o), 'points; over 5 cm', int((v > .05).sum()), 'over 10 cm', int((v > .1).sum()), 'over 15 cm', int((v > .15).sum()), sorted([k for k in o if abs(k[2]) > .1], key=lambda k: -abs(k[2]))[:10])
