# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees from the laser -> data/trees.json [x, y, foot, height, radius, kind]; kinds: broad, poplar, palm (photos 1715 1763 1804).   ./run.sh trees.py"""
import sys; sys.path[:0] = ['tools']; import guard
import json, math
import numpy as np, shapely
from scipy.ndimage import maximum_filter
from shapely.geometry import LineString, Point, Polygon
from study import HERE, STEP, X0, Y0, scan
import floors as F, osm
def find():
    top, g = scan('top'), scan('ground'); solid = [Polygon(osm.line(i)).buffer(3) for i, w in osm.W.items() if any(k in w.get('tags', {}) for k in ('building', 'man_made')) and w['tags'].get('man_made') != 'pier' and len(osm.line(i)) > 3]
    solid += [Polygon(osm.line(m['ref'])).buffer(2) for r in osm.R.values() if 'building' in r.get('tags', {}) for m in r['members'] if m['type'] == 'way' and m['ref'] in osm.W and len(osm.line(m['ref'])) > 3 and m['role'] != 'inner'] + [Polygon([(-5905, -258), (-5735, -258), (-5735, -375), (-5905, -375)]), LineString([p[:2] for p in F.DECK]).buffer(5), LineString(F.RAMP).buffer(4), F.WATERSIDE.buffer(4), Polygon([(-5505, -270), (-5320, -308), (-5325, -318), (-5510, -280)])]
    solid = shapely.union_all([s for s in solid if s.is_valid and s.distance(F.OUT) < 5]); out = []; h = np.nan_to_num(top - g); pk = (h == maximum_filter(h, 5)) & (h > 2) & (h < 22)
    for i, j in sorted(zip(*np.nonzero(pk)), key=lambda q: -h[q]):
        x, y = X0 + j*STEP, Y0 + i*STEP; p = Point(x, y)
        if not F.LAND.buffer(-1.2).contains(p) or solid.contains(p): continue
        f = F.height(x, y, -4)
        if f is None or f[1] in ('ballast', 'platform', 'sett', 'deck', 'steps', 'asphalt', 'cycle', 'concrete', 'slab') or f[1] == 'basalt': continue
        if math.dist((x, y), (-5567, -389)) < 11: continue      # the terrace's parasols
        w = h[max(0, i - 6):i + 7, max(0, j - 6):j + 7]; r = math.sqrt((w > .45*h[i, j]).sum()*STEP**2/math.pi); H = float(h[i, j])
        if r < 1.1 and H > 5: continue      # masts
        park = f[1] in ('lawn', 'path') and x > -5460; kind = 'palm' if park and H < 6.5 else 'poplar' if x > -5520 and H > 9 and r < 3.2 else 'broad'; r = min(r, {'palm': 2.6, 'poplar': 2.4, 'broad': 4.6}[kind])
        if any(math.dist((x, y), q[:2]) < .8*(r + q[4]) + .6 for q in out): continue
        out.append([round(x, 1), round(y, 1), round(f[0], 2), round(min(H, 15), 1), round(max(r, 1.3), 2), kind])
    return out
if __name__ == '__main__':
    T = find(); (HERE / 'data/trees.json').write_text(json.dumps(T)); print(len(T), {k: sum(t[5] == k for t in T) for k in ('broad', 'poplar', 'palm')}, 'height', np.percentile([t[3] for t in T], [5, 50, 95]), 'radius', np.percentile([t[4] for t in T], [5, 50, 95]))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f = plt.figure(figsize=(20, 7)); a = f.add_axes([.02, .04, .97, .95]); a.plot(*F.OUT.exterior.xy, 'r', lw=.6); [a.add_patch(plt.Circle(t[:2], t[4], color=dict(broad='g', poplar='b', palm='orange')[t[5]])) for t in T]; a.set_aspect('equal'); f.savefig(HERE / 'cache/trees.png', dpi=80)
