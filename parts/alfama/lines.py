# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What lies on the streets: tram rails, kerb stones, zebra crossings of white setts, stairs. Used by floors.py."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from study import HERE
LIFT = .008                                                          # above the setts
class Height:
    """Height of the street surface under any point (highest triangle)."""
    def __init__(s, T): s.T = T; s.P = shapely.polygons(T[:, :, :2]); s.tree = shapely.STRtree(s.P); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s.a, s.b = -n[:, 0]/n[:, 2], -n[:, 1]/n[:, 2]
    def __call__(s, q):
        q = np.atleast_2d(q); i, j = s.tree.query(shapely.points(q), predicate='intersects'); z = np.full(len(q), np.nan); v = s.T[j, 0, 2] + s.a[j]*(q[i, 0] - s.T[j, 0, 0]) + s.b[j]*(q[i, 1] - s.T[j, 0, 1]); np.fmax.at(z, i, v); return z
def even(p, d): p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, s[-1], max(2, round(s[-1]/d) + 1)); return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], q
def smooth(p, n=3):
    for _ in range(n): p[1:-1] = (p[:-2] + 2*p[1:-1] + p[2:])/4
    return p
def ribbon(P, S, o0, o1, H, lift, v0=0., v1=1.):
    """Strip along a line between two offsets to its left, lying on the ground: triangles and uv in metres."""
    t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; out = []
    A, B = P + n*o0, P + n*o1; za, zb = H(A), H(B); ok = np.isfinite(za) & np.isfinite(zb); A, B = np.c_[A, za + lift], np.c_[B, zb + lift]; T, U = [], []
    for i in np.flatnonzero(ok[:-1] & ok[1:]): q = (A[i], A[i+1], B[i+1], B[i]); u = ((S[i], o0), (S[i+1], o0), (S[i+1], o1), (S[i], o1)); T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; U += [(u[0], u[1], u[2]), (u[0], u[2], u[3])]
    return np.array(T).reshape(-1, 3, 3), np.array(U).reshape(-1, 3, 2)
def rails(O, H, D, F):
    W = O.buffer(.5); count = 0
    for w in D['ways']:
        if w['tags'].get('railway') != 'tram': continue
        g = LineString(w['p']).intersection(W)
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type != 'LineString' or l.length < 1: continue
            P, S = even(l.coords, .8); P = smooth(P); count += l.length
            for side in (-1, 1):                                     # gauge 0.90 m: head outside, groove, guard lip inside
                for a, b, m in ((.450, .505, 'steel'), (.418, .450, 'groove'), (.400, .418, 'steel')): lo, hi = sorted((side*a, side*b)); t, u = ribbon(P, S, lo, hi, H, LIFT if m == 'steel' else LIFT*.6); F(t, m, u)
    print('track', round(count), 'm')
def kerbs(T, K, F, H):
    """Flat stone 0.3 m wide on the pavement along every edge of setts and pavement, lying on the slope of the pavement."""
    key = lambda p: (round(float(p[0])*50), round(float(p[1])*50)); E = {}
    for t, k in zip(T, K):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(frozenset((key(t[a]), key(t[b]))), []).append((k, t[a], t[b]))
    nxt = {}; pts = {}
    for e in E.values():
        s = [q for q in e if q[0] == 'sett']; o = [q for q in e if q[0] == 'cubes']
        if len(s) == 1 and len(o) == 1 and abs(s[0][1][2] - o[0][2][2]) < .4:      # the pavement lies to the right of the edge, seen from the setts
            a, b = s[0][1], s[0][2]; pts[key(a)], pts[key(b)] = a[:2], b[:2]; nxt.setdefault(key(a), []).append(key(b))
    heads = [k for k in nxt if k not in {q for v in nxt.values() for q in v}]; n = m = 0
    while nxt:
        k = next((h for h in heads if h in nxt), None) or next(iter(nxt)); line = [k]
        while k in nxt: q = nxt[k].pop(); nxt.pop(k) if not nxt[k] else None; k = q; line.append(k)
        p = np.array([pts[q] for q in line], float); L = np.hypot(*np.diff(p, axis=0).T).sum()
        if L < .8: continue
        p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .05]]; P = np.concatenate([np.linspace(a, b, max(1, round(np.hypot(*(b - a))/.7)), endpoint=False) for a, b in zip(p, p[1:])] + [p[-1:]]); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        if len(P) < 2: continue
        Q, U = ribbon(P, S, -.32, -.02, lambda q: np.fmin(H(q) + .06, np.fmax.reduce([H(q + d) for d in ((0, 0), (.12, 0), (-.12, 0), (0, .12), (0, -.12))])), .018)      # the highest round about: on curved ground the pavement came through the kerb
        if len(Q):
            a, b, u, v, z, w = Q[1::2, 2], Q[1::2, 1], U[1::2, 2], U[1::2, 1], np.array((0, 0, .09)), np.array((0, .09)); F(Q, 'kerb', U); n += 1; m += L      # and its front towards the road: on a level lane one looked under the stone
            F(np.concatenate([np.stack([a, b, b - z], 1), np.stack([a, b - z, a - z], 1)]), 'kerb', np.concatenate([np.stack([u, v, v + w], 1), np.stack([u, v + w, u + w], 1)]))
    print('kerbs', n, 'lines', round(m), 'm')
ZEBRA = [((686.4, -409.9), (.92, .39), 7.4), ((676.5, -362.5), (.52, -.85), 6.4), ((650.8, -467.4), (.59, -.81), 5.6), ((690.6, -347.4), (.83, -.55), 4.6), ((667.7, -443.4), (.8, -.6), 5.0)]      # middle, direction ACROSS the street, length across it (photos 35, 36, 96, 111)
def zebras(H, F):
    for c, d, L in ZEBRA:
        n = np.array(d)/np.hypot(*d); d = np.array((-n[1], n[0]))      # bars lie along the street, side by side across it (photos 31, 36, 96)
        for k in range(int(L/1.0)): m = np.array(c) + n*(-L/2 + .75 + k*1.0); P, S = even([m - d*1.6, m + d*1.6], .8); F(*(lambda t, u: (t, 'white', u))(*ribbon(P, S, -.26, .26, H, LIFT)))
def stairs(ways, H, F, width=2.4, even_rise=False, trim=False):
    """Real steps over the sloping strips of the simple city: treads at the height of their upper edge. even_rise: shorter treads where the way is steeper, so that no step is too high."""
    for p, n, w in ways:
        P, S = even(p, .25); z = H(P); ok = np.isfinite(z)
        if ok.sum() < 3: print('stairs without ground at', p[0]); continue
        z = np.interp(S, S[ok], z[ok])
        if z[-1] < z[0]: P, z = P[::-1], z[::-1]; S = S[-1] - S[::-1]
        z = np.maximum.accumulate(z)
        if trim:      # no steps where the way is still level: they lay as pale slabs across the lane it starts from
            i, j = np.flatnonzero(z <= z[0] + .1)[-1], np.flatnonzero(z >= z[-1] - .1)[0]
            if j - i > 3: n = n and max(2, round(n*(z[j] - z[i])/(z[-1] - z[0]))); P, z, S = P[i:j+1], z[i:j+1], S[i:j+1] - S[i]
        n = n or max(2, round((z[-1] - z[0])/.16)); q = np.linspace(0, S[-1], n + 1)
        if even_rise and z[-1] - z[0] > .3: q = np.interp(np.linspace(0, 1, n + 1), .15*S/S[-1] + .85*(z - z[0])/(z[-1] - z[0]), S)
        Q = np.c_[np.interp(q, S, P[:, 0]), np.interp(q, S, P[:, 1])]; h = np.interp(q, S, z); t = np.gradient(Q, axis=0); t /= np.hypot(*t.T)[:, None]; e = np.c_[-t[:, 1], t[:, 0]]*w/2
        for i in range(n):
            a, b, c, d = (np.r_[v, h[i+1]] for v in (Q[i] + e[i], Q[i] - e[i], Q[i+1] - e[i+1], Q[i+1] + e[i+1])); lo = np.r_[0, 0, h[i+1] - h[i] + .02]; g = S[-1]/n
            F(np.array([(a, b, c), (a, c, d)]), 'step', np.array([((0, 0), (w, 0), (w, g)), ((0, 0), (w, g), (0, g))]) + np.array([i*.37, i*g]))
            F(np.array([(b, a, a - lo), (b, a - lo, b - lo)]), 'step', np.array([((w, .17), (0, .17), (0, 0)), ((w, .17), (0, 0), (w, 0))]) + np.array([i*.37, i*g]))
            for s, r in ((a, d), (c, b)): F(np.array([(s, r, r - [0, 0, .5]), (s, r - [0, 0, .5], s - [0, 0, .5])]), 'step', np.array([((0, .5), (g, .5), (g, 0)), ((0, .5), (g, 0), (0, 0))]))
