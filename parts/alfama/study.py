# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map, ground and laser heights of this place, cut once -> data/osm.json, cache/scan.npz, cache/city.npz (the simple city's own ground, met at the border).
uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/alfama/study.py"""
import glob, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; CITY = HERE / 'cache/r33'; import os      # CITY: the project with another simple city in it, for scripts (castle's tiles()) and the page (city.sh ROOT=): links to everything, far -> the frozen city of r33
X0, X1, Y0, Y1, STEP = 240, 800, -700, -300, .5
if os.environ.get('PLACE') == 'alfama_core': HERE = ROOT / 'parts/alfama_core'; X0, X1, Y0, Y1 = 590, 1030, -720, -360      # the lanes down to the river: the same scripts, another folder
def scan(kind='top'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y):      # bilinear
    i, j = np.clip((np.asarray(y, float) - Y0) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(x, float) - X0) / STEP, 0, a.shape[1] - 1.001); k, l = i.astype(int), j.astype(int); u, v = i - k, j - l
    return a[k, l]*(1-u)*(1-v) + a[k+1, l]*u*(1-v) + a[k, l+1]*(1-u)*v + a[k+1, l+1]*u*v
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'far')); import osm
    nodes, P, wn, T, L, A = osm.load(); inside = lambda x, y: X0 < x < X1 and Y0 < y < Y1; drop = ('source', 'name:', 'wiki', 'old_', 'contact', 'opening', 'check', 'phone', 'website', 'email', 'addr:post', 'addr:city', 'payment')
    tags = lambda t: {k: v for k, v in t.items() if not k.startswith(drop)}
    import shapely
    ways = [dict(id=i, tags=tags(T[i]), p=np.round(L[i].coords, 2).tolist(), closed=wn[i][0] == wn[i][-1]) for i in T if any(inside(*q) for q in L[i].coords)]
    rel = [dict(id=i, tags=tags(t), p=[np.round(g.exterior.coords, 2).tolist()] + [np.round(h.coords, 2).tolist() for h in g.interiors]) for i, (t, m) in A.items() if i[0] == 'r' for g in (m.geoms if hasattr(m, 'geoms') else [m]) if g.geom_type == 'Polygon' and inside(*g.representative_point().coords[0]) and g.area < 2e4]
    nn = [dict(id=i, tags=tags(e['tags']), p=np.round(P[i], 2).tolist()) for i, e in nodes.items() if 'tags' in e and inside(*P[i])]
    (HERE / 'data/osm.json').write_text(json.dumps(dict(ways=ways, areas=rel, nodes=nn), ensure_ascii=False).replace('{"id"', '\n{"id"')); print(len(ways), len(rel), len(nn))
    sys.path.insert(0, str(ROOT / 'tools')); import height as h
    real = glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, t = h.height(x.ravel(), y.ravel())
    np.savez_compressed(HERE / 'cache/scan.npz', ground=g.reshape(x.shape).astype('f4'), top=t.reshape(x.shape).astype('f4')); print(x.shape, 'missing', np.isnan(t).mean(), np.isnan(g).mean())
