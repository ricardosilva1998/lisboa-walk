# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city has its own parapet (1.2 m, bare) half a metre outside our railings: it stood as a brown wall before the view to the bridge (review, 24 December). A ring of 6 cm round the middle of each of its triangles, sides and top, in place.json's `hide` takes away these and nothing else. After ground.py, and again with a new simple city:
uv run -q --with numpy --with "shapely>=2.1" python parts/santa_catarina/edge.py"""
import json, pathlib, subprocess
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; D = HERE / 'cache/dump/edge-0'; D.parent.mkdir(parents=True, exist_ok=True); PLACE = HERE / 'place.json'
place = json.loads(PLACE.read_text()); place.pop('hide', None); PLACE.write_text(json.dumps(place, ensure_ascii=False))      # looked at with the parapet standing
(D.parent / 'st.json').write_text('[{"at":[-839,-233],"box":[-875,-270,-790,-200]}]')
subprocess.run(['node', 'parts/holes/dump.mjs', '--places', 'santa_catarina', '--stations', str(D.parent / 'st.json'), '--out', str(D.parent / 'edge')], cwd=HERE.parents[1], check=True, capture_output=True, timeout=200)
J = json.loads(D.with_suffix('.json').read_text()); b = np.fromfile(D.with_suffix('.bin'), 'f4'); n = J['triangles']
own = np.fromfile(D.with_suffix('.bin'), 'u4')[9 * n:10 * n]; T = b[:9 * n].reshape(-1, 3, 3).astype(float)[np.array([m['place'] == 'city' for m in J['meshes']])[own]]
out = shapely.Polygon(place['outline']); c = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); size = np.linalg.norm(N, axis=1); d = shapely.distance(out, shapely.points(c[:, :2])); tall = np.ptp(T[:, :, 2], axis=1)
strip = (size > 1e-6) & (d > 0) & (c[:, 1] < -205); side = strip & (d < 1.4) & ((abs(N[:, 2]) < .03 * size) | (abs(N[:, 2]) < .25 * size) & (size < .3) & (T[:, :, 2].min(1) > 35)) & (T[:, :, 2].max(1) > 32) & (tall < 2.6)
q = T[side]; tops = shapely.union_all([shapely.LineString(t[np.argsort(t[:, 2])[-2:], :2]).buffer(.35) for t in q]); high = shapely.STRtree(shapely.points(q[:, :, :2].reshape(-1, 2))); qz = q[:, :, 2].ravel()
def level(t, m):      # lies on the parapet: as high as its upper edge there, and inside its width
    if not tops.contains(shapely.Point(m[:2])): return False
    near = high.query(shapely.Point(m[:2]), 'dwithin', distance=1.6); return len(near) > 0 and m[2] > qz[near].max() - .35
top = strip & (abs(N[:, 2]) > .9 * size) & (d < 2.) & ~side; top[top] = [level(t, m) for t, m in zip(T[top], c[top])]
wall = side | top; other = shapely.STRtree(shapely.points(c[~wall & (size > 1e-6), :2])); rings, spared = [], []
for x, y in np.unique(c[wall, :2].round(3), axis=0):
    r = shapely.box(x - .03, y - .03, x + .03, y + .03); hit = other.query(r, 'intersects')
    if len(hit): spared.append((x, y)); continue
    rings.append(np.round(np.array(r.exterior.coords)[:-1], 3).tolist())
place['hide'] = rings; PLACE.write_text(json.dumps(place, ensure_ascii=False)); print(int(side.sum()), 'sides,', int(top.sum()), 'tops,', len(rings), 'rings; left because something else lies there:', spared, '| heights', T[wall][:, :, 2].min().round(1), T[wall][:, :, 2].max().round(1), '| tops', np.sort(c[top][:, 2]).round(1).tolist())
