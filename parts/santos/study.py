# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where we are, our map cut out once and laser heights -> data/osm.json, cache/scan.npz.     ./run.sh study.py
The shared shape kit of parts/terreiro_do_trigo (kit.py, simple.py) asks this file for HERE, ROOT and the frame, so it works for our folder: import `kit` through `shared` below."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
X0, X1, Y0, Y1, STEP = -1660, -730, -780, -240, 1.
for p in (ROOT / 'tools', ROOT / 'parts/terreiro_do_trigo'):
    if str(p) not in sys.path: sys.path.append(str(p))      # behind our own folder: our floors.py, build.py win
def scan(kind='top'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y):      # bilinear
    i, j = np.clip((np.asarray(y, float) - Y0) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(x, float) - X0) / STEP, 0, a.shape[1] - 1.001); k, l = i.astype(int), j.astype(int); u, v = i - k, j - l
    return a[k, l]*(1-u)*(1-v) + a[k+1, l]*u*(1-v) + a[k, l+1]*(1-u)*v + a[k+1, l+1]*u*v
if __name__ == '__main__':
    import guard; from osm import N, W, R, T, line; from height import height
    drop = ('source', 'name:', 'wiki', 'old_', 'contact', 'opening', 'check', 'phone', 'website', 'email', 'addr:post', 'addr:city', 'payment'); tags = lambda t: {k: v for k, v in t.items() if not k.startswith(drop)}; inside = lambda x, y: X0 < x < X1 and Y0 < y < Y1
    ways = [dict(id=i, tags=tags(w['tags']), p=np.round(line(i), 2).tolist(), closed=w['nodes'][0] == w['nodes'][-1]) for i, w in W.items() if w.get('tags') and any(inside(*q) for q in line(i))]
    nodes = [dict(id=i, tags=tags(t), p=np.round(N[i], 2).tolist()) for i, t in T.items() if i in N and inside(*N[i])]
    (HERE / 'data/osm.json').write_text(json.dumps(dict(ways=ways, nodes=nodes), ensure_ascii=False).replace('{"id"', '\n{"id"')); print(len(ways), 'ways', len(nodes), 'nodes')
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, t = height(x.ravel(), y.ravel()); np.savez_compressed(HERE / 'cache/scan.npz', ground=g.reshape(x.shape).astype('f4'), top=t.reshape(x.shape).astype('f4')); print(x.shape, 'missing', np.isnan(g).mean().round(3))
