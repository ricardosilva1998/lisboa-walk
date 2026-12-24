# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights inside each house outline: ground (median just outside), eaves (median 1 to 2.2 m inside the edge), top (95 %), tree tops.   run.sh ../arte_antiga/measure.py <place> x0 y0 x1 y1"""
import sys; from area import *
from shapely.geometry import Polygon, Point; import shapely
p = sys.argv[1]; (W, T, R), g, s = load(p); b = BOX[p]; v = tuple(map(float, sys.argv[2:6])) or b
X, Y = np.meshgrid(np.arange(b[0], b[2] + .1), np.arange(b[1], b[3] + .1)); P = shapely.points(X, Y)
def rings():
    for i, w in W.items():
        if 'building' in w['tags'] and w['pts'][0] == w['pts'][-1] and len(w['pts']) > 3: yield i, Polygon(w['pts']).buffer(0), w['tags']
    from shapely.ops import polygonize
    for i, e in R.items():
        if 'building' in e['tags']:
            for q in polygonize([W[m]['pts'] for m, r in e['members'] if m in W and r != 'inner']): yield f'r{i}', q, e['tags']
def heights(q):
    x0, y0, x1, y1 = (int(a) for a in q.buffer(4).bounds); sl = np.s_[max(0, y0 - b[1]):y1 - b[1] + 2, max(0, x0 - b[0]):x1 - b[0] + 2]; P_, g_, s_ = P[sl], g[sl], s[sl]; d = shapely.distance(P_, q.exterior); m = shapely.contains(q, P_)
    med = lambda k, h, f=50: round(float(np.nanpercentile(h[k], f)), 1) if k.any() else None
    o = ~m & (d > 1) & (d < 4); return med(o, g_, 5), med(o, g_, 95), med(m & (d > 1) & (d < 2.6), s_), med(m, s_), med(m, s_, 97)
if __name__ == '__main__':
    print('id | middle | m2 | ground low high | eaves | middle | top')
    for i, q, t in sorted(rings(), key=lambda a: a[1].centroid.x):
        c = q.centroid
        if v[0] < c.x < v[2] and v[1] < c.y < v[3] and q.area > 25: print(i, f'{c.x:.0f},{c.y:.0f} {q.area:.0f}', *heights(q), t.get('name', '')[:30], t.get('building:levels', ''))
