# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground against the ground Chiado really walks on (its own near.js, loaded in Node, no browser), every half metre along the shared border.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/seam.py
After a neighbour changed: place.py --raw, seam.py --write (-> data/seam.json, what our side must rise or fall), place.py, seam.py"""
import json, pathlib, subprocess, sys
import numpy as np, shapely
from shapely.geometry import Polygon, Point
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; CH = ROOT / 'parts/chiado'
mine, his = (Polygon(json.loads((p / 'place.json').read_text())['outline']).buffer(0) for p in (HERE, CH)); e = mine.exterior
G = np.load(HERE / 'cache/ground.npz'); T = G['T'].astype(float); T = T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3]; tree = shapely.STRtree(shapely.polygons(T[:, :, :2])); rows = []
for s in np.arange(0, e.length, .5):
    p = np.array(e.interpolate(s).coords[0]); q = np.array(e.interpolate(s + .05).coords[0]) - p; n = np.array([q[1], -q[0]]) / (np.hypot(*q) or 1) * .12
    if his.distance(Point(p)) > .3: continue
    if not mine.contains(Point(p - n)): n = -n
    if not (mine.contains(Point(p - n)) and his.contains(Point(p + n))): continue
    z = [float(np.linalg.solve(np.c_[T[j][:, :2], np.ones(3)], T[j][:, 2]) @ [*(p - n), 1]) for j in tree.query(Point(p - n), predicate='dwithin', distance=.02)]; rows.append([*(p + n), max(z) if z else None])
src = (CH / 'near.check.mjs').read_text(); src = src[:src.index('for (const w of place.walls)')].replace('import.meta.url', json.dumps((CH / 'near.check.mjs').as_uri())).replace("import('./near.js')", f"import({json.dumps((CH / 'near.js').as_uri())})")
src += "\nconst P = " + json.dumps(rows) + "; for (const near of [0, 1]) { if (near) await place.full(new THREE.Vector3(-443, 32, 300)); console.log('RESULT', JSON.stringify(P.map(([x, y]) => place.ground(x, y)?.z ?? null))); } process.exit(0);\n"
(HERE / 'cache/seam.mjs').write_text(src); r = subprocess.run(['node', HERE / 'cache/seam.mjs'], capture_output=True, text=True, cwd=ROOT, timeout=100); got = [json.loads(l[7:]) for l in r.stdout.splitlines() if l.startswith('RESULT')]; assert len(got) == 2, r.stderr[-1500:]
for name, z in zip(('light', 'near'), got):
    d = [(a[2] - b, a) for a, b in zip(rows, z) if b is not None and a[2] is not None]; w = sorted(d, key=lambda v: -abs(v[0])); print(name, len(rows), 'points,', len(rows) - len(d), 'without ground on one side,', sum(abs(v[0]) > .05 for v in w), 'over 5 cm,', sum(abs(v[0]) > .1 for v in w), 'over 10 cm')
    for v, a in w[:14]: print('  ours %+.2f m at %.1f %.1f' % (v, *a[:2]))
    if name == 'near' and '--write' in sys.argv: need = [[*map(float, np.round(a[:2], 2)), round(-v, 3)] for v, a in d]
# Cais do Sodré where the border crosses Rua do Alecrim; along the square it follows a real kerb, that stays
C = np.load(ROOT / 'parts/cais_do_sodre/cache/ground.npz')['T0'].astype(float); C = C[np.abs(np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])[:, 2]) > 1e-3]; ct = shapely.STRtree(shapely.polygons(C[:, :, :2])); sod = Polygon(json.loads((ROOT / 'parts/cais_do_sodre/place.json').read_text())['outline']).buffer(0); d = []
at = lambda X, t, p: max([float(np.linalg.solve(np.c_[X[j][:, :2], np.ones(3)], X[j][:, 2]) @ [*p, 1]) for j in t.query(Point(p), predicate='dwithin', distance=.02)], default=None)
for s in np.arange(0, e.length, .5):
    p = np.array(e.interpolate(s).coords[0])
    if p[0] < -560 or sod.distance(Point(p)) > .3: continue
    q = np.array(e.interpolate(s + .05).coords[0]) - p; n = np.array([q[1], -q[0]]) / (np.hypot(*q) or 1) * .12; n = n if mine.contains(Point(p - n)) else -n; a, b = at(T, tree, p - n), at(C, ct, p + n)
    if a is not None and b is not None and sod.contains(Point(p + n)): d.append((a - b, p + n))
w = sorted(d, key=lambda v: -abs(v[0])); print('cais', len(d), 'points,', sum(abs(v[0]) > .05 for v in w), 'over 5 cm,', sum(abs(v[0]) > .1 for v in w), 'over 10 cm')
for v, a in w[:10]: print('  ours %+.2f m at %.1f %.1f' % (v, *a))
if '--write' in sys.argv: need += [[*map(float, np.round(a, 2)), round(-v, 3)] for v, a in d]; (HERE / 'data/seam.json').write_text(json.dumps(need)); print('written', len(need))
