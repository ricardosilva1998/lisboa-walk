# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do the rails lie on the line the Cascais train follows (parts/vehicles/rail.json)?     ./run.sh rail_check.py"""
import json, sys, numpy as np, shapely, floors, build
from shapely.geometry import LineString
R = json.loads((floors.ROOT/'parts/vehicles/rail.json').read_text()); river = build.river; worst = 0
tops = []      # our rail tops, from the same call as the build
for w in floors.RAIL:
    for q in river.lines(LineString(w['p']).intersection(build.OUT)): P = river.cut(q, 9); tops.append((q, P, floors.bed))
for k in ('out', 'up'):      # both tracks from Cais do Sodré westwards
    l = LineString(np.array(R[k])[:, :2]); s = np.arange(0, l.length, 5.); p = shapely.line_interpolate_point(l, s); xy = shapely.get_coordinates(p); inside = shapely.contains(build.OUT.buffer(-3), p)
    d = np.min([shapely.distance(p, q) for q, *_ in tops], 0)[inside]; print(k, inside.sum()*5, 'm inside; aside: median %.2f, 95%% %.2f, most %.2f' % tuple(np.percentile(d, (50, 95, 100))), 'at', xy[inside][d.argmax()].round())
    n = [min(range(len(tops)), key=lambda i: tops[i][0].distance(g)) for g in p[inside]]; ours = np.array([float(np.ravel(tops[i][2](g.x, g.y))[0]) for i, g in zip(n, p[inside])])
    z = np.interp(s, np.arange(len(R['z'][k]))*20., R['z'][k])
    e = ours + .2 - z[inside]; print('   rail top ours minus theirs: min %.2f median %.2f max %.2f' % (e.min(), np.median(e), e.max()), 'worst at', xy[inside][np.abs(e).argmax()].round()); worst = max(worst, d.max(), np.abs(e).max())
g = [(floors.height(*q.interpolate(t).coords[0]), q.interpolate(t)) for q, *_ in tops for t in np.arange(1, q.length, 2.)]; o = np.array([h[0] - floors.bed(p.x, p.y) - .06 if h[1] == 'ballast' else -1 for h, p in g if h]).ravel(); P = [p for h, p in g if h]; print('ground over the sleepers: worst %.2f, %d of %d' % (o.max(), (o > 0).sum(), len(o)), [(round(P[i].x), round(P[i].y), round(float(o[i]), 2)) for i in np.flatnonzero(o > 0)]); worst = max(worst, .31 if o.max() > .02 else 0)
print('worst %.2f m' % worst); sys.exit(worst > .3)      # more and the wheels float or sink
