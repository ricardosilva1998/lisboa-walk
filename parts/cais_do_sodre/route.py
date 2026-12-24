# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The free way on foot from the front door to platform 3 round every wall and post -> data/route.json, walked by station.mjs. After new walk.json files.
uv run -q --with numpy --with shapely --with scipy python parts/cais_do_sodre/route.py"""
import json, math, pathlib, numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from shapely.geometry import LineString, Point
HERE = pathlib.Path(__file__).resolve().parent; W = lambda s, t: (-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t); S, Z = .15, -6.3; X0, Y0, X1, Y1 = -880, -715, -655, -600
g = []
for n in ('cais_do_sodre', 'cais_platforms'):
    j = json.loads((HERE.parent / n / 'data/walk.json').read_text()); g += [LineString([q[:2], q[2:4]]) for q in j['walls'] if q[4] < Z + 1.6 and q[5] > Z + .3] + [Point(q[:2]).buffer(max(q[2], .01)) for q in j['posts'] if q[3] < Z + 1.6 and q[4] > Z + .3]
T = shapely.STRtree(g); nx, ny = int((X1 - X0) / S), int((Y1 - Y0) / S); P = np.stack(np.meshgrid(X0 + S * np.arange(nx), Y0 + S * np.arange(ny), indexing='ij'), -1).reshape(-1, 2)
D = np.full(len(P), 1.); pts = shapely.points(P); i, k = T.query(pts, predicate='dwithin', distance=1.); np.minimum.at(D, i, shapely.distance(pts[i], np.array(g)[k])); ok = D > .24      # .2: the page's narrow body, for the gates
A, B, C = [], [], []; ix = np.arange(len(P)).reshape(nx, ny)
for a, b, l in ((ix[1:], ix[:-1], 1), (ix[:, 1:], ix[:, :-1], 1), (ix[1:, 1:], ix[:-1, :-1], 2 ** .5), (ix[1:, :-1], ix[:-1, 1:], 2 ** .5)):
    a, b = a.ravel(), b.ravel(); m = ok[a] & ok[b]; a, b = a[m], b[m]; A.append(a); B.append(b); C.append(l * S * (1 + 3 * np.clip(.8 - D[a], 0, 1)))      # keeps off the walls where there is room
M = coo_matrix((np.concatenate(C), (np.concatenate(A), np.concatenate(B))), (len(P),) * 2).tocsr(); at = lambda p: int(np.argmin(np.hypot(*(P - p).T) + 9 * ~ok))
goal = [W(-5, -9), W(12, 3), W(110, 5)]; start = (-661.2, -689.2); out = [list(start)]
for b in goal:
    dist, prev = dijkstra(M, directed=False, indices=at(out[-1]), return_predecessors=True); e = at(b); assert np.isfinite(dist[e]), ('no way to', b); p = [e]
    while prev[p[-1]] >= 0: p.append(prev[p[-1]])
    q = P[p[::-1]]; i = 0
    while i < len(q) - 1:
        lim = lambda k: min(.75 * D[p[::-1]][i:k + 1].min(), .5)
        n = i + 1
        for k in range(min(len(q) - 1, i + 260), i, -8):
            if not len(T.query(LineString([q[i], q[k]]), predicate='dwithin', distance=max(.24, lim(k)))): n = k; break
        out.append(q[n].round(2).tolist()); i = n
(HERE / 'data/route.json').write_text(json.dumps(out)); print(len(out), 'points', out)
