# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs of our houses: parts/roofs/make.py, then what photos show and its rule cannot know. After houses.py.     python3 parts/alecrim/roofs.py  -> data/roofs.json"""
import json, math, pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; OUT = HERE / 'data/roofs.json'
subprocess.run(['uv', 'run', '-q', '--with', 'numpy', '--with', 'shapely', '--with', 'rasterio', '--with', 'pyproj', 'python', 'parts/roofs/make.py', 'alecrim', '--out', str(OUT)], cwd=ROOT, check=True)
R = json.loads(OUT.read_text()); F = {h['id']: h for h in json.loads((HERE / 'data/houses.json').read_text())}; L = R if isinstance(R, list) else R['roofs']; done = 0
for r in L:
    if r['id'] not in ('w96356477', 'w96356482'): continue      # photos 654, 655, 670: red mansard behind the fountain, a tall white dormer over every window
    r['metal'] = False; r['dorm'] = []; done += 1
    for side, f in enumerate(F[i] for i in r['fronts']):
        a, b = r['ring'][side], r['ring'][side + 1]; n = round(math.dist(f['a'], f['b']) / f['pitch']); w = math.dist(a, b)
        r['dorm'] += [dict(side=side, at=round(w * (k + .5) / n, 2), kind='gable', w=1.25, h=1.8, colour='e4e1d8') for k in range(n)]
assert done == 2; OUT.write_text(json.dumps(R)); subprocess.run(['node', 'parts/roofs/roofs.check.mjs', str(OUT)], cwd=ROOT, check=True)
