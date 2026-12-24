# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quay edge, piece 3: cruise quay and Santa Apolonia as far as saldanha's border -> data/dock.json for ../quay/build.py. Lines and heights from parts/river/quay/edge.json.
uv run -q --with shapely --with numpy python parts/quay_east/plan.py"""
import json, pathlib
import numpy as np
from shapely.geometry import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; E = json.load(open(HERE.parents[1] / 'parts/river/quay/edge.json')); xy = lambda l: [tuple(p[:2]) for p in l]
edge = E['cruise']['edge'] + E['santa_apolonia']['edge'][1:2]; cut = lambda a, b, c, d: LineString([a[:2], b[:2]]).intersection(LineString([c[:2], d[:2]])); K = cut(*E['mole_east']['border'][-2:], *E['cruise']['border'][:2])      # the inner corner where the mole's strip (../quay) ends
border = [E['mole_east']['border'][-1], [K.x, K.y, E['cruise']['border'][0][2]], *E['cruise']['border'][1:], E['santa_apolonia']['border'][1]]      # the border is the neighbours' line: never moved
B = LineString(xy(border)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(xy(border)), axis=0).T))]; z = lambda x, y: round(float(np.interp(B.project(Point(x, y)), s, [p[2] for p in border])), 3)
wall = [[round(x, 2), round(y, 2), z(x, y)] for x, y in LineString(xy(edge)).segmentize(8).coords]; back = [[round(x, 2), round(y, 2), z(x, y)] for x, y in B.segmentize(8).coords]
cells = []; i = j = 0      # a ribbon of triangles between the two lines
while i < len(wall) - 1 or j < len(back) - 1:
    a, b = wall[i], back[j]; d = lambda p, q: np.hypot(p[0] - q[0], p[1] - q[1])
    if j == len(back) - 1 or i < len(wall) - 1 and d(wall[i + 1], b) <= d(back[j + 1], a): cells.append([a, wall[i + 1], b]); i += 1
    else: cells.append([a, back[j + 1], b]); j += 1
area = lambda c: sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) / 2
print(len(cells), 'floor pieces', round(sum(map(area, cells))), 'm2 of', round(Polygon(xy(wall) + xy(back)[::-1]).area), '; wall', round(LineString(xy(edge)).length), 'm ; z', min(p[2] for p in wall), max(p[2] for p in wall)); cells = [c for c in cells if area(c) > .001]
r = lambda l: [[round(a, 2), round(b, 2)] for a, b in l]
out = LineString(xy(edge)).offset_curve(-3).simplify(.5); outline = r(xy(border)) + r(out.coords)[::-1]; assert Polygon(outline).is_valid
land = LineString(xy(edge)).offset_curve(.75).simplify(.05).coords
W = LineString(xy(edge)); thin = [(round(p.x), round(p.y), round(W.distance(p), 2)) for p in (B.interpolate(d) for d in range(8, int(B.length), 4)) if W.distance(p) < 2.4]; print('strip thinner than 2.4 m:', thin); assert not any(p[0] < 1600 for p in thin)      # it ran to nothing between x 690 and 1030 once
(HERE / 'data/dock.json').write_text(json.dumps(dict(style='quay', cells=cells, walls=[wall], outline=outline)))
(HERE / 'data/walk.json').write_text(json.dumps(dict(walls=[[*map(lambda v: round(v, 2), (*a, *b)), -9, -5.4] for a, b in zip(land, land[1:])])))
(HERE / 'place.json').write_text(json.dumps(dict(name='Cais: cruise quay and Santa Apolónia', add='addQuayEast', outline=outline, hide=[], noCars=[outline])) + '\n'); print(len(land) - 1, 'walls')
