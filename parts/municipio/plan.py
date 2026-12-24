# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map lines and laser heights of the square into cache/ (plan.json, laser.npz), for look-ups while building. uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/municipio/plan.py"""
import json, pathlib, sys, math, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[1] / 'tools'), str(HERE.parents[1] / 'far'), str(HERE.parents[1] / 'city')]
from height import height; from osm import xy
X0, X1, Y0, Y1 = -330, -60, -780, -530
if __name__ == '__main__':
    N, W, R = {}, {}, {}
    for f in sorted((HERE.parents[1] / 'far/cache').glob('osm-*.json')):
        for e in json.loads(f.read_text())['elements']:
            {'node': N, 'way': W, 'relation': R}[e['type']][e['id']] = e if 'tags' in e or e['type'] != 'way' else {**e, **{k: v for k, v in W.get(e['id'], {}).items() if k == 'tags'}} if e['type'] == 'way' else e
    pt = lambda n: tuple(round(float(v), 2) for v in xy(N[n]['lat'], N[n]['lon'])); line = lambda w: [pt(n) for n in w['nodes'] if n in N]; near = lambda L: any(X0 < x < X1 and Y0 < y < Y1 for x, y in L); out = []
    for i, w in W.items():
        L = line(w)
        if w.get('tags') and near(L): out.append([f'w{i}', w['tags'], [L]])
    for i, r in R.items():
        if r.get('tags', {}).get('type') == 'multipolygon':
            L = [line(W[m['ref']]) for m in r['members'] if m['type'] == 'way' and m['ref'] in W]
            if any(map(near, L)): out.append([f'r{i}', r['tags'], L])
    for i, n in N.items():
        if n.get('tags') and near([pt(i)]): out.append([f'n{i}', n['tags'], [[pt(i)]]])
    (HERE / 'cache').mkdir(exist_ok=True); (HERE / 'cache/plan.json').write_text(json.dumps(out)); x, y = np.arange(X0, X1 + .1, .5), np.arange(Y1, Y0 - .1, -.5); gx, gy = np.meshgrid(x, y); g, s = height(gx.ravel(), gy.ravel()); np.savez_compressed(HERE / 'cache/laser.npz', x=x, y=y, g=g.reshape(gx.shape).astype(np.float32), s=s.reshape(gx.shape).astype(np.float32)); print(len(out), gx.shape, np.nanmin(g), np.nanmax(s))
