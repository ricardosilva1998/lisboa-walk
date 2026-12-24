# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One roof a house -> data/roofs.json (shared tool parts/roofs; rows.js alone lays an 11 m deep roof behind every front: on small houses they cross). After fronts.py, before build.py:
uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/mouraria/roofs.py
A house round an open yard keeps its plain body (the cloister of the Coleginho). Ends with a check: no roof wall before or up to 3.2 m behind a front of ours or of Martim Moniz."""
import json, math, pathlib, subprocess, sys
import numpy as np, shapely
from shapely.geometry import Polygon
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parents[1]; OUT = H / 'data/roofs.json'
print(subprocess.run([sys.executable, 'parts/roofs/make.py', 'mouraria', '--out', str(OUT)], cwd=ROOT, check=True, capture_output=True, text=True).stdout)
P = shapely.polygons(np.load(H / 'cache/shell.npz')['T'][:, :, :2].astype(float)); body = shapely.union_all(shapely.make_valid(P[shapely.area(P) > 1e-7])).buffer(.02)
R, yard = [], []
for r in json.loads(OUT.read_text()): (R if Polygon(r['ring']).difference(body).buffer(-.5).area < 15 else yard).append(r)
G = np.load(H / 'cache/ground.npz'); T = G['V'][G['F']].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .3*np.linalg.norm(n, axis=1)]; tree = shapely.STRtree(shapely.polygons(T[:, :, :2]))
for r in R:      # the walls reach the lowest ground round the house, not only that before its fronts
    e = shapely.LinearRing(Polygon(r['ring']).buffer(.25, join_style='mitre').exterior.coords); p = shapely.points([e.interpolate(d).coords[0] for d in np.arange(0, e.length, .5)]); i, j = tree.query(p, 'intersects'); r['foot'] = round(min([r['foot'], *(T[j][:, :, 2].min(1) - .3)]), 2)
fronts = [(p, f['id'], f['a'], f['b']) for p in ('mouraria', 'martim_moniz') for f in json.loads((ROOT / f'parts/{p}/data/houses.json').read_text())]; bad = []
for r in R:
    for i, k in enumerate(r['sides']):
        a, b = r['ring'][i], r['ring'][(i + 1) % len(r['ring'])]; L = math.dist(a, b)
        if k == 'e' or L < 1: continue
        u = ((b[0] - a[0])/L, (b[1] - a[1])/L)
        for p, n, c, d in fronts:
            M = math.dist(c, d); t = sorted((q[0] - a[0])*u[0] + (q[1] - a[1])*u[1] for q in (c, d)); o = [(q[1] - a[1])*u[0] - (q[0] - a[0])*u[1] for q in (c, d)]
            if u[0]*(d[0] - c[0]) + u[1]*(d[1] - c[1]) > .985*M and min(L, t[1]) - max(0, t[0]) > 1.5 and min(map(abs, o)) < 3.2: bad.append((r['id'], i, k, p, n, [round(v, 2) for v in o], round(min(L, t[1]) - max(0, t[0]), 1), 'of', round(L, 1)))
for b in bad: print('WALL AT A FRONT', *b)
shut = {b[0] for b in bad if min(map(abs, b[5])) < 1}; R = [r for r in R if r['id'] not in shut]      # shortcut: these keep their old roof; the next version of the tool splits such a side (parts/roofs/next/README.md)
OUT.write_text('[\n' + ',\n'.join(map(json.dumps, R)) + '\n]\n'); print(len(R), 'roofs; with a yard, left as they were:', [r['id'] for r in yard], '| would wall up a front, left too:', sorted(shut), '|', len(bad) - sum(b[0] in shut for b in bad), 'walls 1 to 3.2 m behind a front')
F = H / 'data/houses.json'; houses = json.loads(F.read_text()); own = {i for r in R for i in r['fronts']}; back = [f.pop('lane') and f['id'] for f in houses if f['id'] not in own and f.get('lane')]
F.write_text(json.dumps(houses)); print('without a roof of their own, they get the back of rows.js:', back)      # fronts.py keeps them inside the houses of the map

