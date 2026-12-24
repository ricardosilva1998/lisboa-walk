# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline and heights of our ground: cache/ground.npz, place.json. Ground is cut out against the neighbours' own outlines, so the seams are theirs exactly.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio --with trimesh python parts/sul_sueste/plan.py"""
import json, pathlib, sys
import numpy as np, shapely
from scipy.ndimage import median_filter, gaussian_filter
from shapely.geometry import Polygon, LineString
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE.parent / 'cais_do_sodre'), str(ROOT / 'far'), str(ROOT / 'tools')]
import tiles
from height import height
def theirs(p, name='comercio/ground.glb'):
    """Heights of the neighbour's own floor just across the line."""
    import trimesh
    t = np.concatenate([g.triangles for g in trimesh.load(HERE.parent / name, force='scene').dump()]); t = np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1); t = t[(t[..., 2].max(1) < -5.5) & (t[..., 0].max(1) > 95) & (t[..., 1].min(1) < -795)]; h = np.array([tiles.heights(t, p + np.array(d)) for d in ((-.04, 0), (0, .04), (-.04, .04))]); return np.where(np.isfinite(h).any(0), np.nanmax(np.where(np.isfinite(h), h, -99), 0), np.nan)
line = np.array(json.loads((HERE / 'border_river.json').read_text())['line'])
mine = Polygon([*line[:, :2].tolist(), (354.9, -896), (357.9, -871.4), (343.1, -859), (330, -855), (330, -812), (161, -806), (138, -806), (138, -821.9), (106.2, -821.9), (106.2, -825.2)])
for n in ('comercio', 'cebolas', 'quay'):
    p = Polygon(json.loads((HERE.parent / n / 'place.json').read_text())['outline']).buffer(0); print(n, 'overlap', round(mine.intersection(p).area, 1), 'gap to it', round(mine.distance(p), 2)); mine = mine.difference(p)
mine = max(getattr(mine, 'geoms', [mine]), key=lambda a: a.area); mine = Polygon(mine.exterior); ring = [[round(a, 3) for a in p] for p in mine.exterior.coords[:-1]]; print('area', round(mine.area), 'points', len(ring), ring)
X, Y = np.arange(98, 368, 2.), np.arange(-934, -798, 2.); gx, gy = np.meshgrid(X, Y); h = height(gx.ravel(), gy.ravel()); h = np.asarray(h[0], float).reshape(gx.shape)
ok = np.isfinite(h) & (h > -7.6) & (h < -6.2); print('scan ok', ok.mean().round(2), 'median', np.nanmedian(h[ok]).round(2)); f = np.where(ok, h, 0); w = ok.astype(float); s = 2.0
z = (gaussian_filter(f, s) + -6.93 * .02) / (gaussian_filter(w, s) + .02); z = np.clip(median_filter(z, 5), -7.15, -6.4)      # smooth paving under trees, cars and walls of the scan
T, K, *_ = tiles.read((90, -940, 370, -795)); b = shapely.segmentize(mine.exterior, 2.); pts = np.array(b.coords)[:-1]; zb = np.full(len(pts), np.nan); river = LineString(line[:, :2])
city = tiles.heights(T, pts); dr = np.array([river.distance(shapely.Point(p)) for p in pts]); on = dr < .05
for i in np.where(on)[0]: t = river.project(shapely.Point(pts[i])); l = np.r_[0, np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))]; zb[i] = np.interp(t, l, line[:, 2])
scan = np.array([z[np.argmin(abs(Y - p[1])), np.argmin(abs(X - p[0]))] for p in pts]); sq = theirs(pts); hit = ~on & np.isfinite(sq); zb[hit] = sq[hit]; print('edge points on Praca do Comercio', hit.sum(), 'their height minus city', np.round(np.nanpercentile((sq - city)[hit], (0, 50, 100)), 2) if hit.any() else '')
good = np.isnan(zb) & np.isfinite(city) & (abs(city - scan) < .35); zb[good] = city[good]; rest = np.isnan(zb); zb[rest] = scan[rest]
for i in np.where((pts[:, 0] > 345) & (pts[:, 1] < -900))[0]:      # single dips of the simple city beside the river team's floor
    m = (zb[i - 1] + zb[(i + 1) % len(zb)]) / 2; print('dip evened at', pts[i].round(1), zb[i].round(2), '->', m.round(2)) if m - zb[i] > .08 else None; zb[i] = m if m - zb[i] > .08 else zb[i]
print('edge points: river', on.sum(), 'simple city', good.sum(), 'scan', rest.sum(), 'city minus scan', np.nanpercentile((city - scan)[~on], (0, 25, 50, 75, 100)).round(2))
D = json.loads((HERE / 'place_data.json').read_text()); L = D['lawns']; lawns = [Polygon(r).buffer(0) for r in [L['west_wedge'], *L['middle'], *L['east']]]; green = shapely.union_all(lawns); taxi = [Polygon(r).buffer(0) for r in D['taxi']]
road = shapely.union_all([LineString(r).buffer(3.6) for r in D['roads']] + [Polygon([(106.2, -821.8), (106.2, -806), (330, -806), (330, -819.5), (228, -819.5), (138, -821.8)])] + taxi).buffer(.8).buffer(-.8).difference(green.buffer(.3)).intersection(mine)
body = shapely.union_all([Polygon(D['bodies'][k]['ring']).buffer(0) for k in ('station_outline', 'terminal_outline')]); slabs = shapely.union_all([Polygon([(112, -842), (180, -842), (230, -838), (262, -846), (330, -842), (330, -868), (112, -867)])]).difference(road).difference(green).difference(body.buffer(3.2)).intersection(mine).buffer(-.05)
rings = lambda g, k: [[k, [[round(a, 2) for a in p] for p in r.coords[:-1]]] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 2 for r in (q.exterior, *q.interiors)]
(HERE / 'cache').mkdir(exist_ok=True); (HERE / 'cache/areas.json').write_text(json.dumps(rings(road.simplify(.05), 'road') + rings(slabs.simplify(.05), 'slabs') + [r for g in lawns for r in rings(g.intersection(mine), 'grass')])); np.savez_compressed(HERE / 'cache/ground.npz', X=X, Y=Y, z=z, ring=np.array(ring), edge=np.c_[pts, zb])
(HERE / 'place.json').write_text(json.dumps({'name': 'Sul e Sueste', 'add': 'addSulSueste', 'outline': ring, 'hide': [], 'noCars': [], 'files': ['sul_sueste/far', 'sul_sueste/floor', 'sul_sueste/part']}, ensure_ascii=False))
