# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our piece of the map (OpenStreetMap, ODbL) with laser heights (DGT): uv run -q --with numpy --with shapely --with rasterio --with pyproj --with pillow python parts/duque/study.py  ->  data/map.json, cache/laser.npz (ground and top, 50 cm)"""
import json, pathlib, sys; import numpy as np, shapely
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; sys.path[:0] = [str(R / 'tools'), str(R / 'far')]
from height import height; import osm
X0, X1, Y0, Y1 = -350, -90, -60, 100
if __name__ == '__main__':
    nodes, ways = {}, {}
    for f in [*(R / 'far/cache').glob('osm-*.json')]:
        for e in json.loads(f.read_text())['elements']:
            if e['type'] == 'node': nodes[e['id']] = (e['lat'], e['lon'], e.get('tags', {}))
            elif e['type'] == 'way': ways[e['id']] = e
    I = list(nodes); XY = osm.xy(*np.array([nodes[i][:2] for i in I]).T); at = {i: (round(float(x), 2), round(float(y), 2)) for i, x, y in zip(I, *XY)}
    out = dict(ways={}, nodes=[]); zone = shapely.box(X0, Y0, X1, Y1)
    for i, w in ways.items():
        p = [at[n] for n in w['nodes'] if n in at]; t = w.get('tags', {})
        if len(p) > 1 and t and shapely.LineString(p).intersects(zone) and len(p) < 400: out['ways'][str(i)] = dict(tags=t, p=p)
    out['nodes'] = [dict(tags=nodes[i][2], p=at[i]) for i in I if nodes[i][2] and X0 < at[i][0] < X1 and Y0 < at[i][1] < Y1]
    ask = {}      # all points in one call: the reader opens every scan tile each time
    for i, w in out['ways'].items():
        if 'building' in w['tags'] and len(w['p']) > 3 and shapely.Polygon(w['p']).intersects(zone):
            g = shapely.Polygon(w['p']).buffer(0); x, y = np.meshgrid(np.arange(g.bounds[0], g.bounds[2], .7), np.arange(g.bounds[1], g.bounds[3], .7)); k = shapely.contains_xy(g.buffer(-1), x, y); ask[i, 'roof'] = np.c_[x[k], y[k]]
            ask[i, 'foot'] = shapely.get_coordinates(shapely.segmentize(g.buffer(1.2).boundary, 2))
    gx, gy = np.meshgrid(np.arange(X0, X1 + .1, .5), np.arange(Y0, Y1 + .1, .5)); ask['grid', 'grid'] = np.c_[gx.ravel(), gy.ravel()]
    n = np.cumsum([0] + [len(v) for v in ask.values()]); low, high = height(*np.concatenate(list(ask.values())).T)
    for (i, what), a, b in zip(ask, n, n[1:]):
        if i == 'grid': np.savez_compressed(W / 'cache/laser.npz', ground=low[a:b].reshape(gx.shape).astype('f4'), top=high[a:b].reshape(gx.shape).astype('f4'), x0=X0, y0=Y0, step=.5)
        elif b > a: out['ways'][i][what] = [round(float(v), 1) for v in (np.nanpercentile(high[a:b], (10, 50, 95)) if what == 'roof' else np.nanpercentile(low[a:b], (2, 98)))]
    (W / 'data').mkdir(exist_ok=True); (W / 'data/map.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); print(len(out['ways']), 'ways', len(out['nodes']), 'nodes')
