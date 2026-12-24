# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outlines from the map (far/cache, OpenStreetMap, ODbL) and quay heights from the laser (tools/height.py) into map.json, in project metres, so that build.py needs neither.
uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/docas/mapdata.py"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1]/'far'), str(HERE.parents[1]/'tools')]
import osm; from height import height
nodes, P, W, T, L, A = osm.load(); xy = lambda i: [[round(float(a), 2) for a in p] for p in L[i].coords]
coast = [np.array(L[i].coords) for i, t in T.items() if t.get('natural') == 'coastline']
basin = np.array(xy(450048114))[:-1]; i0 = int(np.argmin(np.hypot(*(basin - (-3637.52, -584.27)).T))); basin = np.roll(basin, -i0, 0)       # starts at the east side of the mouth
if np.hypot(*(basin[1] - (-3692.5, -578.19))) < 1: basin = np.r_[basin[:1], basin[:0:-1]]                                              # and runs along the quays to its west side
def outer(p, x):                                                 # the river side of a mole: the coast line on from the mouth to about x
    c = min(coast, key=lambda c: np.hypot(*(c - p).T).min()); k = int(np.argmin(np.hypot(*(c - p).T))); s = 1 if abs(c[min(k + 1, len(c) - 1)][0] - x) < abs(c[max(k - 1, 0)][0] - x) else -1; out = []
    while 0 <= k + s < len(c) and abs(c[k + s][0] - p[0]) < abs(x - p[0]) + 30 and len(out) < 12: k += s; out.append(c[k])
    return np.array(out)
e, w = outer(basin[0], -3537), outer(basin[-1], -3790); print('coast east', e.round(1).tolist(), 'west', w.round(1).tolist())
line = np.vstack([e[::-1], basin, w]); d = np.arange(-6, 12.1, .5); Q = []
for a, b in zip(line, line[1:]):                                 # across every piece: where the slope passes half height, and the level of the quay behind it
    ln = np.hypot(*(b - a)); t = (b - a)/ln; n = np.array((t[1], -t[0])); s = np.linspace(.15, .85, max(3, int(ln/3)))*ln; X = a + s[:, None, None]*t + d[None, :, None]*n
    g = np.nanmedian(height(X[..., 0].ravel(), X[..., 1].ravel())[0].reshape(len(s), -1), 0); top = float(np.median(g[(d > 6) & (d < 9)])); half = (top - 10)/2; k = np.flatnonzero(g > half); Q.append([round(ln, 1), round(float(d[k[0]]) if len(k) else np.nan, 2), round(top, 2)])
print(*[(i, line[i].round().tolist(), q) for i, q in enumerate(Q)], sep='\n')
json.dump({'source': 'OpenStreetMap contributors, ODbL; heights Direcao-Geral do Territorio, CC BY 4.0', 'quay': line.round(2).tolist(), 'edge': Q, 'pontoons': {str(i): xy(i) for i in (155480894, 155480896, 155480898, 155480900, 155480901, 155480903, 155480907)},
  'canopy': xy(1144428929), 'deck': xy(765305758), 'houses': {str(i): xy(i) for i in range(765305458, 765305481)}}, open(HERE/'map.json', 'w'))
# what the simple city must leave out, in the words of far/data/hide.json: hide.json here is only a proposal, the main session copies it
import shapely
i0, i1 = (next(i for i, p in enumerate(line) if abs(p[0] - x) < .3 and p[1] < -560) for x in (-3535.9, -3789.5)); cut = []
for i in range(i0, i1):                                          # the strip of quays() in build.py: 2.8 m outside to 4.2 m inside the middle of the slope, 0.2 m less than its paving
    a, b = line[i], line[i + 1]; t = (b - a)/np.hypot(*(b - a)); n = np.array((t[1], -t[0]))*(Q[i][1] + .7); cut.append(shapely.LineString([a + n, b + n]).buffer(3.5, cap_style='flat')); cut += [shapely.Point(p + n).buffer(3.5, 4) for p, ok in ((a, i > i0), (b, i < i1 - 1)) if ok]
cut = shapely.union_all(cut).buffer(.3).buffer(-.3).simplify(.1); print(cut.geom_type, [round(shapely.Polygon(r).area, 1) for r in cut.interiors]); assert cut.geom_type == 'Polygon' and all(shapely.Polygon(r).area < 30 for r in cut.interiors)
json.dump({'note': 'proposal for far/data/hide.json', 'areas': [{'name': 'quay walls of the Doca de Santo Amaro (parts/docas)', 'outline': [[round(a, 1) for a in p] for p in cut.exterior.coords[:-1]]}], 'left_out': [155480894, 155480896, 155480898, 155480900, 155480901, 155480903, 1144428929], 'houses_left_out': [f'w{i}' for i in range(765305458, 765305481)]}, open(HERE/'hide.json', 'w'))
print('strip', round(cut.area), 'm2', len(cut.exterior.coords), 'corners')
