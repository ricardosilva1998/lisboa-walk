# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map and laser heights of this place, cut once. uv run -q --with rasterio --with pyproj --with numpy python parts/sao_domingos/study.py
-> data/osm.json (outlines and points in layout.json metres, OpenStreetMap, ODbL), cache/scan.npz (ground, top; 0.5 m, our z)"""
import glob, json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; F = HERE / 'cache/scan.npz'
X0, X1, Y0, Y1, STEP = -150, 210, 40, 560, .5
def read(kind='top'): return np.load(F)[kind]
def at(a, x, y): return a[np.clip(np.round((np.asarray(y) - Y0) / STEP).astype(int), 0, a.shape[0] - 1), np.clip(np.round((np.asarray(x) - X0) / STEP).astype(int), 0, a.shape[1] - 1)]
def osm():
    sys.path.insert(0, str(ROOT / 'city')); import map as M
    skip = ('source', 'name:', 'wiki', 'old_', 'contact', 'opening', 'check', 'survey', 'addr:post', 'addr:city', 'phone', 'website', 'email', 'fax', 'payment', 'image'); P, W, T, R = {}, {}, {}, {}
    for f in sorted(glob.glob(str(ROOT / 'far/cache/osm-*.json'))):
        for e in json.loads(pathlib.Path(f).read_text())['elements']:
            t = {k: v for k, v in e.get('tags', {}).items() if not k.startswith(skip)}
            if e['type'] == 'node':
                p = M.xy(e['lat'], e['lon'])
                if X0 - 60 < p[0] < X1 + 60 and Y0 - 60 < p[1] < Y1 + 60: P[e['id']] = [round(v, 2) for v in p]; T.update({e['id']: t} if t else {})
            elif e['type'] == 'way': W[e['id']] = (t, e['nodes'])
            elif 'members' in e: R[e['id']] = (t, [(m['role'], m['ref']) for m in e['members'] if m['type'] == 'way'])
    ok = lambda p: X0 < p[0] < X1 and Y0 < p[1] < Y1; out = dict(ways=[], nodes=[], rel=[])
    for i, (t, n) in W.items():
        p = [P[k] for k in n if k in P]
        if any(map(ok, p)): out['ways'].append(dict(id=i, tags=t, p=p, closed=n[0] == n[-1]))
    here = {w['id'] for w in out['ways']}; out['rel'] = [dict(id=i, tags=t, m=m) for i, (t, m) in R.items() if any(r in here for _, r in m)]
    out['nodes'] = [dict(id=i, tags=t, p=P[i]) for i, t in T.items() if ok(P[i])]
    (HERE / 'data/osm.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('{"id"', '\n{"id"')); print({k: len(v) for k, v in out.items()})
if __name__ == '__main__':
    osm(); sys.path.insert(0, str(ROOT / 'tools')); import height as h
    real = glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, t = h.height(x.ravel(), y.ravel())
    np.savez_compressed(F, ground=g.reshape(x.shape).astype('f4'), top=t.reshape(x.shape).astype('f4')); print(x.shape, 'missing', np.isnan(t).mean())
