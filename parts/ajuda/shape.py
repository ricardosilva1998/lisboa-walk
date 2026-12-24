# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small mesh kit in the palace's own axes: x = u, y = v, z up. A Face is one stretch of wall: s along it, o out of it, z up; its free side lies on the right of the way from a to b (round a building counter-clockwise)."""
import math, numpy as np, mapbox_earcut, land
from shapely import Polygon
SIZE = dict(aj_stone=3., aj_rust=2.4, aj_white=4., aj_tile=2.6, aj_earth=5., aj_grass=3., aj_hedge=.8, aj_field=3., aj_sett=3., aj_road=4., aj_asphalt=2.4, aj_park=4., aj_soil=3., aj_pink=4., aj_wall=4., aj_flag=2., aj_court=2.4)
class Bag:
    """Triangles by material. turn: palace axes -> our metres."""
    def __init__(s, turn=True): s.d, s.turn = {}, turn
    def tri(s, mat, P, N=None, tint=(1, 1, 1), uv=None):
        P = np.asarray(P, float).reshape(-1, 3, 3)
        if not len(P): return
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-8; N = np.repeat((n / np.maximum(l, 1e-12)[:, None])[:, None], 3, 1) if N is None else np.asarray(N, float).reshape(-1, 3, 3); s.d.setdefault(mat, []).append((P[ok], N[ok], np.broadcast_to(np.asarray(tint, float), P.shape)[ok], None if uv is None else np.asarray(uv, float).reshape(-1, 3, 2)[ok]))
    def quad(s, mat, a, b, c, d, tint=(1, 1, 1), uv=None): s.tri(mat, [a, b, c, a, c, d], None, tint, None if uv is None else [uv[i] for i in (0, 1, 2, 0, 2, 3)])
    def poly(s, mat, ring, holes=(), put=lambda q: q, tint=(1, 1, 1), flip=False):
        """A flat outline with holes; put: (n, 2) -> (n, 3)."""
        r = [np.asarray(q, float) for q in (ring, *holes)]; r = [q[:-1] if len(q) > 3 and np.allclose(q[0], q[-1]) else q for q in r]; v = np.concatenate(r); i = mapbox_earcut.triangulate_float64(v, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3)
        e, f = v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]; neg = (e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0] < 0) != flip; i[neg] = i[neg][:, ::-1]; s.tri(mat, put(v)[i], None, tint)
    def box(s, mat, x0, x1, y0, y1, z0, z1, tint=(1, 1, 1), bottom=False):
        p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; [s.quad(mat, (*p[i], z0), (*p[(i + 1) % 4], z0), (*p[(i + 1) % 4], z1), (*p[i], z1), tint) for i in range(4)]; s.quad(mat, *[(*q, z1) for q in p], tint); bottom and s.quad(mat, *[(*q, z0) for q in p[::-1]], tint)
    def lathe(s, mat, prof, c, n=12, tint=(1, 1, 1), soft=True, turn=0., sq=1.):
        """Turned shape, profile [(radius, z)] from below round c = (x, y, z)."""
        p = np.array(prof, float); w = turn + np.arange(n + 1) * math.tau / n; R = p[:, :1]; X = np.stack([c[0] + R * np.cos(w) * sq, c[1] + R * np.sin(w) * sq, np.broadcast_to(c[2] + p[:, 1:], (len(p), n + 1))], -1); g = np.gradient(p, axis=0); N = np.stack([np.cos(w) * g[:, 1:], np.sin(w) * g[:, 1:], np.broadcast_to(-g[:, :1], (len(p), n + 1))], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[:-1, :-1], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 3, 3); s.tri(mat, q(X), q(N) if soft else None, tint)
    def mesh(s, mat, v, f, n=None, tint=(1, 1, 1)): s.tri(mat, np.asarray(v)[f], None if n is None else np.asarray(n)[f], tint)
    def count(s): return sum(len(q[0]) for l in s.d.values() for q in l)
    def items(s, name):
        out = []
        for m, l in s.d.items():
            P, N, C = (np.concatenate([q[i] for q in l]) for i in range(3)); d = np.where(np.abs(N[:, :1, 2:]) > .7, 1, 0)[..., 0]; t = np.stack([-N[:, 0, 1], N[:, 0, 0]], -1); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; Q = P[..., :2] - (0 if s.turn else (-5070., 900.)); along = np.einsum('ijk,ik->ij', Q, t); uv = np.where(d[..., None] > 0, Q, np.stack([along, P[..., 2]], -1)) / SIZE.get(m, 3.)
            own = np.concatenate([np.full((len(q[0]), 3, 2), np.nan) if q[3] is None else q[3] for q in l]); uv = np.where(np.isnan(own), uv, own)
            if s.turn: x, y = land.W(P[..., 0], P[..., 1]); P = np.stack([x, y, P[..., 2]], -1); N = np.stack([N[..., 0] * land.A_ - N[..., 1] * land.B_, N[..., 0] * land.B_ + N[..., 1] * land.A_, N[..., 2]], -1)
            out.append(dict(name=m if m.startswith('ajuda_') else f'{name}_{m[3:]}', mat=m, P=P, N=N, uv=uv, tint=None if np.allclose(C, 1) else C))
        return out
def arch(c, w, z0, spring, n=10):
    """Opening with a round head, counter-clockwise in (s, z)."""
    a = np.linspace(0, math.pi, n + 1); return [(c - w / 2, z0), (c + w / 2, z0), *[(c + w / 2 * math.cos(q), spring + w / 2 * math.sin(q)) for q in a]]
def hole(c, w, z0, z1): return [(c - w / 2, z0), (c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1)]
class Face:
    def __init__(s, bag, a, b): s.m, s.a, b = bag, np.array(a, float), np.array(b, float); s.L = float(np.hypot(*(b - s.a))); s.d = (b - s.a) / s.L; s.n = np.array([s.d[1], -s.d[0]])
    def at(s, S, o, z): return (*(s.a + s.d * S + s.n * o), z)
    def many(s, q, o): q = np.asarray(q, float); return np.c_[s.a + s.d * q[:, :1] + s.n * o, q[:, 1]]
    def wall(s, mat, z0, z1, holes=(), o=0., s0=0., s1=None, tint=(1, 1, 1), deep=.35, inner=None):
        """Wall with openings; deep: how far their sides go in."""
        s1 = s.L if s1 is None else s1; s.m.poly(mat, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], [h[::-1] for h in holes], lambda q: s.many(q, o), tint)
        if deep: [s.m.quad(inner or mat, s.at(*q[:1], o, q[1]), s.at(*q[:1], o - deep, q[1]), s.at(*p[:1], o - deep, p[1]), s.at(*p[:1], o, p[1]), tint) for h in holes for p, q in zip(h, [*h[1:], h[0]])]
    def block(s, mat, s0, s1, o0, o1, z0, z1, tint=(1, 1, 1), under=True, back=False):
        p = lambda S, o, z: s.at(S, o, z); q = s.m.quad; q(mat, p(s0, o1, z0), p(s1, o1, z0), p(s1, o1, z1), p(s0, o1, z1), tint); q(mat, p(s0, o1, z1), p(s1, o1, z1), p(s1, o0, z1), p(s0, o0, z1), tint); q(mat, p(s0, o0, z0), p(s0, o1, z0), p(s0, o1, z1), p(s0, o0, z1), tint); q(mat, p(s1, o1, z0), p(s1, o0, z0), p(s1, o0, z1), p(s1, o1, z1), tint); back and q(mat, p(s1, o0, z0), p(s0, o0, z0), p(s0, o0, z1), p(s1, o0, z1), tint); under and q(mat, p(s0, o0, z0), p(s1, o0, z0), p(s1, o1, z0), p(s0, o1, z0), tint)
    def run(s, mat, prof, m0=1, m1=1, s0=0., s1=None, tint=(1, 1, 1)):
        """Moulding, profile [(o, z)] from below; m0, m1: 1 at an outer corner, -1 at an inner one, 0 plain end."""
        s1 = s.L if s1 is None else s1; [s.m.quad(mat, s.at(s0 - m0 * o0, o0, z0), s.at(s1 + m1 * o0, o0, z0), s.at(s1 + m1 * o1, o1, z1), s.at(s0 - m0 * o1, o1, z1), tint) for (o0, z0), (o1, z1) in zip(prof, prof[1:])]
        for m, S, k in ((m0, s0, 0), (m1, s1, 1)):
            if m == 0: s.m.poly(mat, prof, (), lambda q, S=S: np.array([s.at(S, *p) for p in q]), tint, flip=bool(k))
    def pic(s, mat, s0, s1, z0, z1, uv, o=0., tint=(1, 1, 1)): u0, v0, u1, v1 = uv; s.m.quad(mat, s.at(s0, o, z0), s.at(s1, o, z0), s.at(s1, o, z1), s.at(s0, o, z1), tint, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def hip(bag, mat, ring, holes, z0, slope, most, grid=3., tint=(1, 1, 1)):
    """Roof over an outline: rises from every edge up to `most`."""
    import triangle, shapely
    g = Polygon(ring, holes); d = most / slope; lines = [g.boundary] + [g.buffer(-d * k, join_style='mitre').boundary for k in (.5, 1.)]; c, i = shapely.get_coordinates(shapely.segmentize(shapely.get_parts(shapely.unary_union([l for l in lines if not l.is_empty])), grid), return_index=True); S = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]; v, I = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); r = triangle.triangulate(dict(vertices=v, segments=I[I[:, 0] != I[:, 1]]), 'pQ'); v, f = r['vertices'], r['triangles']; f = f[shapely.contains_xy(g, *v[f].mean(1).T)]
    e, k = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; f = np.where((e[:, 0] * k[:, 1] - e[:, 1] * k[:, 0] < 0)[:, None], f[:, ::-1], f); h = z0 + np.minimum(shapely.distance(g.boundary, shapely.points(v)) * slope, most); bag.tri(mat, np.c_[v, h][f], None, tint)
