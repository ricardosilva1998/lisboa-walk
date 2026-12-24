# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights from the laser scan (tools/height.py): one 1 m grid over the zone -> cache/laser.npz (x, y, ground, surface), then a table.
uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/sao_carlos/laser.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'tools')); import guard
import numpy as np, shapely
from shapely.geometry import Polygon
F = HERE/'cache/laser.npz'
if not F.exists():
    from height import height
    x, y = np.meshgrid(np.arange(-500, -99, 1.), np.arange(-640, -249, 1.))
    g, s = height(x.ravel(), y.ravel()); np.savez_compressed(F, x=x, y=y, g=g.reshape(x.shape).astype('f4'), s=s.reshape(x.shape).astype('f4'))
z = np.load(F); x, y, G, S = z['x'], z['y'], z['g'], z['s']
m = json.loads((HERE/'cache/map.json').read_text())
def at(px, py, r=2, A=G):
    i, j = int(round(py + 640)), int(round(px + 500)); return float(np.nanmedian(A[max(i-r, 0):i+r+1, max(j-r, 0):j+r+1]))
if __name__ == '__main__':
    print('STREETS: ground along the centre line, every ~20 m')
    for w in m['ways']:
        n = w['tags'].get('name', w['tags'].get('highway', ''))
        if w['tags'].get('highway') not in ('residential', 'tertiary', 'pedestrian', 'steps'): continue
        l = shapely.LineString(w['line']); k = max(1, int(l.length//20)); ps = [l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, k+1)]
        if any(-430 < a < -200 and -610 < b < -290 for a, b in ps): print(w['id'], n, ' '.join(f'({a:.0f},{b:.0f}):{at(a, b, 1):.1f}' for a, b in ps if -499 < a < -171 and -639 < b < -251))
    print('HOUSES: id, area, ground round it (min, max), roof median, 90 %, 99 %')
    rows = {}
    for h in m['houses']:
        P = shapely.make_valid(shapely.unary_union([shapely.make_valid(Polygon(r)) for r in h['rings']]))
        if not (-497 < P.centroid.x < -172 and -610 < P.centroid.y < -270): continue
        i = shapely.contains_xy(P.buffer(-1.2), x, y) & np.isfinite(S)
        ring = shapely.contains_xy(P.buffer(3), x, y) & ~shapely.contains_xy(P.buffer(1), x, y) & (S - G < .5)
        if i.sum() < 5: continue
        gr = G[ring] if ring.sum() > 3 else np.array([np.nan]); q = np.percentile(S[i], [25, 50, 90, 99])
        rows[h['id']] = [round(float(v), 1) for v in (np.nanpercentile(gr, 3), np.nanpercentile(gr, 97), *q)]
        print(h['id'], h['c'], h['m2'], h['tags'].get('name', '')[:30], rows[h['id']])
    (HERE/'data/heights.json').write_text(json.dumps(rows))
