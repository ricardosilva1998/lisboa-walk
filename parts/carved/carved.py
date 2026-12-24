# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved stone for every place: capitals, bases, columns, balusters, consoles, hoods and gables, frames, urns, scrolls, garlands, cartouches, clock faces.
Plain numpy, no Blender. Every call returns a Piece; put it into the Mesh of parts/buildings/mesh.py with  m.join(piece, (o, y, z)),  or take triangles with  piece.tris().
Frame: o = metres out of the wall, y = to the right seen from the front, z = up. Free pieces (column, baluster, urn) stand on z = 0 round their own axis; wall pieces have their back at o = 0.
lod: 0 near (up to about 25 m), 1 middle (to 80 m), 2 far. mat, tint: material name and colour of the place; hollows are darkened in the vertex colours, because the page draws no fine shade.
Sections of mouldings are lists of (r away from the opening, o out of the wall[, tone])."""
import math
import numpy as np
TAU = math.tau; PI = math.pi
MAT = 'plaster'; TINT = (.70, .65, .575)          # carved pieces show no joints; both can be given per call


class Piece:
    """Same lists as Mesh in parts/buildings/mesh.py, so that Mesh.join() takes it."""
    def __init__(s, mat=MAT, tint=TINT): s.v, s.f, s.m, s.s, s.uv, s.t = [], [], [], [], {}, []; s.mat, s.tint = mat, tint
    def add(s, v, faces, tone=1., smooth=False, mat=None, tint=None):
        n = len(s.v); v = np.asarray(v, float).reshape(-1, 3); s.v += [tuple(p) for p in v.tolist()]; t = np.broadcast_to(np.asarray(tone, float).ravel(), (len(v),)); c = tint or s.tint
        s.t += [(c[0] * a, c[1] * a * (1 - .02 * (1 - a)), c[2] * a * (1 - .05 * (1 - a))) for a in t.tolist()]; s.f += [[n + i for i in f] for f in faces]; s.m += [mat or s.mat] * len(faces); s.s += [smooth] * len(faces); return s
    def join(s, o, d=(0, 0, 0), turn=0., scale=1.):
        """o turned by turn (degrees, about the upright axis), scaled, then moved by d."""
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn)); n = len(s.v); v = np.asarray(o.v, float).reshape(-1, 3) * scale; s.v += [tuple(p) for p in np.c_[c * v[:, 0] - k * v[:, 1] + d[0], k * v[:, 0] + c * v[:, 1] + d[1], v[:, 2] + d[2]].tolist()]
        s.t += o.t; s.m += o.m; s.s += o.s; s.f += [[n + i for i in f] for f in o.f]; return s
    def mirror(s):
        """Left for right."""
        q = Piece(s.mat, s.tint); q.v = [(o, -y, z) for o, y, z in s.v]; q.f = [f[::-1] for f in s.f]; q.m, q.s, q.t = [*s.m], [*s.s], [*s.t]; return q
    def tris(s):
        """(vertices, triangles, colours) as arrays, for places that are not built in Blender."""
        return np.array(s.v), np.array([(f[0], f[i], f[i + 1]) for f in s.f for i in range(1, len(f) - 1)]), np.array(s.t)
    def normals(s):
        """(n, 3, 3): one direction a corner of every triangle of tris(); rounded faces run into each other, flat ones stay sharp."""
        v, t, _ = s.tris(); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); r = np.repeat(np.array(s.s, bool), [len(f) - 2 for f in s.f]); a = np.zeros_like(v)
        for i in range(3): np.add.at(a, t[r, i], n[r])
        q = np.repeat(n[:, None], 3, 1); q[r] = a[t[r]]; bad = np.linalg.norm(q, axis=2) < 1e-12; q[bad] = (1, 0, 0); return q / np.linalg.norm(q, axis=2, keepdims=True)
    def count(s): return sum(len(f) - 2 for f in s.f)


unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
_look = lambda kw: {k: kw[k] for k in ('mat', 'tint') if k in kw}


def grid(m, P, out, tone=1., smooth=True):
    """Sheet of points P[i, j]; its front looks along out: one direction, or a function of the points that gives one each."""
    P = np.asarray(P, float); a, b = P.shape[:2]; n = np.cross(P[1:, 1:] - P[:-1, :-1], P[:-1, 1:] - P[1:, :-1]); c = (P[1:, 1:] + P[:-1, :-1]) / 2; turn = float((n * (out(c) if callable(out) else np.asarray(out, float))).sum()) < 0
    F = [[i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1] for i in range(a - 1) for j in range(b - 1)]; return m.add(P, [f[::-1] for f in F] if turn else F, np.broadcast_to(np.asarray(tone, float), (a, b)), smooth)
def turned(m, prof, n, tone=1., smooth=True, start=0., cap=True):
    """Turned shape from (radius, z), bottom to top. n = 4 with start = 45 gives square blocks (radius to the corner)."""
    a = np.radians(start) + np.arange(n) * TAU / n; k = len(prof); m.add([(r * math.cos(w), r * math.sin(w), z) for r, z in prof for w in a], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)], np.repeat(np.broadcast_to(tone, (k,)), n), smooth)
    if cap and prof[-1][0] > .004: m.add([(prof[-1][0] * math.cos(w), prof[-1][0] * math.sin(w), prof[-1][1]) for w in a], [list(range(n))])
    return m
def block(m, o0, o1, y0, y1, z0, z1, tone=1.):
    v = [(o, y, z) for z in (z0, z1) for o, y in ((o0, y0), (o1, y0), (o1, y1), (o0, y1))]; return m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], tone)
def knob(m, c, r, seg=8, ring=5, tone=1.):
    r = np.broadcast_to(r, 3); a, w = np.meshgrid(np.linspace(.03, PI - .03, ring), np.arange(seg + 1) * TAU / seg, indexing='ij'); P = np.stack([c[0] + r[0] * np.sin(a) * np.cos(w), c[1] + r[1] * np.sin(a) * np.sin(w), c[2] - r[2] * np.cos(a)], -1); return grid(m, P, lambda q: q - np.asarray(c), tone)
def curve(pts, n=4):
    """Smooth line through points (Catmull-Rom), n steps between two of them."""
    p = np.asarray(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = (np.arange(n) / n)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
def _mitre(p, closed):
    e = unit(np.roll(p, -1, 0) - p); b = np.roll(e, 1, 0)
    if not closed: e[-1] = b[-1]; b[0] = e[0]
    t = unit(e + b); return np.c_[t[:, 1], -t[:, 0]] / np.maximum((t * e).sum(1), .45)[:, None]
def _runs(p, closed):
    """The line cut at its corners (over 32 degrees), as lists of point numbers: a curve is shaded round, a corner stays sharp."""
    n = len(p); e = unit(np.roll(p, -1, 0) - p); c = [i for i in range(n) if (closed or 0 < i < n - 1) and (e[i] * e[i - 1]).sum() < .85]
    if closed: return [[(a + j) % n for j in range((b - a - 1) % n + 2)] for a, b in zip(c, c[1:] + c[:1])] if c else [[*range(n), 0]]
    c = [0, *c, n - 1]; return [list(range(a, b + 1)) for a, b in zip(c, c[1:])]
def _strips(m, P, p, closed, g, flip):
    """Each fillet of a moulding P[along, across] as its own strip."""
    for q in _runs(p, closed):
        for j in range(P.shape[1] - 1): i = np.arange(len(q) - 1) * 2; f = np.c_[i, i + 1, i + 3, i + 2]; m.add(P[q][:, [j, j + 1]], (f[:, ::-1] if flip else f).tolist(), np.tile(g[[j, j + 1]], len(q)), len(q) > 2)
    return m
def sweep(m, pts, sec, closed=False, ends=True, tone=1.):
    """Moulding along the line pts (y, z) on the wall. sec: (r, o[, tone]); r counts to the right of the way the line runs, so away from an opening whose outline runs anticlockwise."""
    p = np.asarray(pts, float); q = _mitre(p, closed); n, k = len(p), len(sec); r, o = np.array([c[:2] for c in sec], float).T; g = np.array([c[2] if len(c) > 2 else 1. for c in sec]) * tone
    P = np.concatenate([np.broadcast_to(o[None, :, None], (n, k, 1)), p[:, None] + q[:, None] * r[None, :, None]], 2); _strips(m, P, p, closed, g, False)
    if ends and not closed: m.add(P[0], [list(range(k))[::-1]], g); m.add(P[-1], [list(range(k))], g)
    return m
def ledge(m, plan, prof, closed=False, tone=1.):
    """Moulding along a plan line (o, y) with the building on its left. prof: (out, z[, tone]) from bottom to top."""
    p = np.asarray(plan, float); q = _mitre(p, closed); n, k = len(p), len(prof); d, z = np.array([c[:2] for c in prof], float).T; g = np.array([c[2] if len(c) > 2 else 1. for c in prof]) * tone
    P = np.concatenate([p[:, None] + q[:, None] * d[None, :, None], np.broadcast_to(z[None, :, None], (n, k, 1))], 2); return _strips(m, P, p, closed, g, True)

def capped(m, plan, prof):
    """Ledge along the street with closed ends (only straight ends)."""
    ledge(m, plan, prof)
    for (o, y), (o1, y1), s in ((plan[0], plan[1], -1), (plan[-1], plan[-2], 1)):
        if o == o1: q = [(o + e, y, z) for e, z, *_ in prof]; m.add(q, [list(range(len(q)))[::-s]], .7)
    return m


# --- sections: sizes 0..1, scaled by sec() ---
SEC = dict(
    architrave=[(0, 0, .6), (0, .45), (.30, .50), (.31, .72, .8), (.62, .76), (.64, .86, .7), (.74, 1.), (.94, 1.), (1, .80), (1, 0, .5)],                               # frame round an opening
    fillet=[(0, 0, .6), (0, 1), (1, 1), (1, 0, .5)],
    roll=[(0, 0, .6), (.05, .55), (.25, .92), (.5, 1), (.75, .92), (.95, .55), (1, 0, .5)],
    hood=[(0, 0, .40), (0, .16, .50), (.16, .20, .55), (.22, .34, .55), (.36, .40, .60), (.40, .78, .50), (.42, .82, .85), (.66, .84), (.70, .90, .9), (.84, 1.), (1, 1.), (1, 0, .9)])          # gable moulding: r upwards, its soffit deep in shade
sec = lambda name, wide, deep, at=0.: [(a * wide, at + b * deep, *c) for a, b, *c in SEC[name]]
CORNICE = [(0, 0, .55), (.10, .04, .60), (.16, .16, .62), (.30, .24, .62), (.34, .36, .55), (.78, .40, .48), (.80, .43, .9), (.80, .66), (.84, .70, .85), (.92, .82), (1, .94), (1, 1), (0, 1.02, .9)]          # (out, up): bed moulding, soffit in shade, corona, cyma
cornice = lambda out, high, z=0., lod=0: [(a * out, z + b * high, *c) for a, b, *c in (CORNICE if lod < 2 else [CORNICE[i] for i in (0, 5, 11, 12)])]


# --- scroll and leaf: everything else is made of these ---
def volute(R, turns=2.25, eye=.17, hand=1, back=None, lod=0, rise=.18, arm=0., **kw):
    """Flat spiral with a thin raised rim, middle at (0, 0, 0), facing out of the wall. The band comes in at its top from the side -hand, arm metres long. back: depth of the roll behind it."""
    if lod == 2:                                                     # a drum with a dark ring
        m = Piece(**_look(kw)); w = np.arange(7) * TAU / 6; back = R * .9 if back is None else back; return grid(m, [[(o, R * k * math.sin(q), R * k * math.cos(q)) for q in w] for k, o in ((1, -back), (1, .06 * R), (.45, .02 * R), (.01, .16 * R))], lambda c: c * (0, 1, 1) + (R, 0, 0), np.array([.6, 1, .5, 1])[:, None])
    m = Piece(**_look(kw)); f = lod == 0; turns = turns if f else 1.6; n = 11 if f else 8; e = eye * R; k = math.log(R / e) / ((turns - .5) * TAU); na = (4 if f else 1) if arm else 0; back = R * .9 if back is None else back
    a = np.r_[np.zeros(na), np.linspace(0, turns * TAU, round(turns * n) + 1)]; x = np.r_[np.linspace(-arm, 0, na, endpoint=False), np.zeros(len(a) - na)]; r = np.maximum(R * np.exp(-k * a), e); q = np.maximum(R * np.exp(-k * (a + TAU)), e * .7); up = rise * R * (1 - q / R) * (x >= 0)
    c = np.array([(0, .07, 1), (.14, .10, 1), (.30, .04, .8), (.40, -.05, .50), (1, -.05, .62)] if f else [(0, .06, 1), (.35, .02, .8), (1, 0, .35)]); rr = r[:, None] + (q - r)[:, None] * c[:, 0]
    at = lambda rad, dep: np.stack(np.broadcast_arrays(dep, hand * (x[:, None] + rad * np.sin(a)[:, None]), rad * np.cos(a)[:, None]), -1); grid(m, at(rr, c[:, 1] * R * np.clip(rr / R * 1.7, .35, 1) + up[:, None]), (1, 0, 0), c[:, 2])
    b = np.arange(9 if f else 6) * TAU / (8 if f else 5); top = rise * R * (1 - .7 * eye); grid(m, np.array([[(top + h * R, e * s * math.sin(w), e * s * math.cos(w)) for w in b] for s, h in ((1.08, -.22), (.95, .07), (.5, .12), (.01, .13))[0 if f else 1:]]), (1, 0, 0), np.array([.5, 1, 1, 1])[0 if f else 1:, None])
    if back:
        j = slice(0, na + n + 1); lip = float(c[0, 1]) * R; s = r[j, None] * ((1, .90, .96) if f else (1, .95)); d = np.array((lip, -back * .35, -back) if f else (lip, -back)); mid = lambda q: q * (0, 1, 1)
        P = np.stack(np.broadcast_arrays(d + up[j, None] * (np.arange(len(d)) == 0), hand * (x[j, None] + s * np.sin(a)[j, None]), s * np.cos(a)[j, None]), -1); grid(m, P, mid, np.array((1, .55, .6) if f else (.95, .55)))
        if arm: i = slice(0, na + 1); w = np.array([[(o, hand * y, z) for o in (-.05 * R, -back)] for y, z in zip(x[i], q[i])]); grid(m, w, (0, 0, -1), .5); grid(m, np.array([[(lip, hand * x[0], r[0]), (-back, hand * x[0], r[0])], w[0]]), (0, -hand, 0), .5, False)          # underside and end of the band
    return m
def leaf(m, path, out, wide, lod=0, lobes=4, fold=.30, ragged=.34, tip=True, tone=1., back=False, blunt=0.):
    """Acanthus leaf along the points path (foot to tip), lying on a ground that looks along out: notched edge, raised halves, hollow rib. A tip that turns down gets its own front. back: for a leaf that stands free, seen from behind and below. blunt: 0 ends in a point, .3 in a broad lip."""
    n = (3 * lobes + 1 if lod == 0 else 4); P = curve(path, 6); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, 1, n); P = np.stack([np.interp(u * s[-1], s, P[:, i]) for i in range(3)], 1); T = unit(np.gradient(P, axis=0)); out = unit(out); side = unit(np.cross(out, T)); side[np.abs(side).sum(1) < 1e-6] = unit(np.cross(out, T[0])); N = unit(np.cross(T, side))
    w = wide / 2 * np.clip(np.sin(PI * np.clip(.13 + (.87 - blunt) * u ** .85, 0, 1)), .05, 1) ** .75; f = lod == 0
    if f: w = w * (1 - ragged * (np.arange(n) % 3 == 0) * (u > .02)); c = np.array([-1, -.55, -.14, 0, .14, .55, 1]); h = np.array([.10, 1, .42, .12, .42, 1, .10]); g = np.array([.80, 1, .72, .5, .72, 1, .80]); ends = (np.arange(n) % 3 == 0)[:, None]; g = np.where(ends, g * .72, g); h = np.where(ends, h * .62, h)
    else: c = np.array([-1, 0, 1]); h = np.array([0., 1, 0]); g = np.array([.62, 1, .62])
    Q = P[:, None] + side[:, None] * (w[:, None] * c)[..., None] + N[:, None] * (fold * w[:, None] * h)[..., None]; i = int(np.argmax((P - P[0]) @ T[0])) if tip else n - 1; i = max(i, 1); g = np.broadcast_to(g, Q.shape[:2]) * np.linspace(.70, 1, n)[:, None] * tone
    grid(m, Q[:i + 1], out, g[:i + 1])
    if i < n - 1: mean = N[i:].sum(0); grid(m, Q[i:] + N[i:, None] * wide * .015, mean, g[i:]); grid(m, Q[i:], -mean, g[i:] * .8)          # the tip is thin: both sides
    if back: j = np.arange(0, i + 1); grid(m, (P[:, None] + side[:, None] * (w[:, None] * (-.62, 0, .62))[..., None] - N[:, None] * wide * .05)[j], -(N[j[len(j) // 2]]), .45 * tone)
    return m


# --- orders ---
def _eggs(m, rad, z, h, n, lod):
    if lod: return turned(m, [(rad * .96, z), (rad * 1.08, z + h)], 8, (.6, .9), cap=False)
    a = np.linspace(0, TAU, n * 4 + 1); b = np.linspace(0, 1, 4); w = np.abs(np.sin(a * n / 2)) ** .6; P = np.array([[((rad * (.94 + .12 * v) + .10 * rad * k * math.sin(PI * (.25 + .7 * v))) * math.cos(q), (rad * (.94 + .12 * v) + .10 * rad * k * math.sin(PI * (.25 + .7 * v))) * math.sin(q), z + h * v) for q, k in zip(a, w)] for v in b]); return grid(m, P, lambda q: q * (1, 1, 0), .42 + .58 * w[None] * np.array([.8, 1, 1, .9])[:, None])
def _abacus(m, half, z0, z1, hollow, lod, cut=.10):
    """Slab with hollowed sides and blunt corners."""
    t = np.linspace(-1, 1, 7 if lod == 0 else 3); L = [(half * (1 - hollow * (1 - q * q)), half * (1 - cut) * q) for q in t]; ring = [(c * o - s * y, s * o + c * y) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)) for o, y in L]; h = z1 - z0
    pr = [(-.16 * half, z0, .5), (-.06 * half, z0 + .30 * h, .7), (-.05 * half, z0 + .52 * h, .8), (0, z0 + .60 * h), (0, z1)] if lod == 0 else [(-.12 * half, z0, .55), (0, z0 + .5 * h), (0, z1)]
    ledge(m, ring, pr, True); n = len(ring); fan = [[i, (i + 1) % n, n] for i in range(n)]; m.add([*[(*p, z1) for p in ring], (0, 0, z1)], fan); m.add([*[(o * .86, y * .86, z0) for o, y in ring], (0, 0, z0)], [f[::-1] for f in fan], .45); return m
def capital(kind, r, h=None, lod=0, half=False, **kw):
    """Capital on a shaft whose top radius is r, foot at z 0. kind: tuscan, ionic, composite (a pair of scrolls on every side over leaves), corinthian (two rows of leaves, scrolls at the corners). h: height, else by the rule. half: for a column against a wall, nothing at the back."""
    h = h or r * dict(tuscan=1.0, ionic=1.05, composite=2.3, corinthian=2.35)[kind]; m = Piece(**_look(kw)); f = lod == 0; n = (24, 12, 8)[lod]
    if kind == 'tuscan':
        turned(m, [(r, 0), (r * 1.10, h * .02), (r * 1.10, h * .10), (r, h * .13), (r, h * .42), (r * 1.06, h * .45), (r * 1.06, h * .50), (r * 1.14, h * .54), (r * 1.25, h * .62), (r * 1.31, h * .70)] if lod < 2 else [(r, 0), (r, h * .45), (r * 1.31, h * .7)], n, cap=False); ledge(m, [(s * r * 1.36, t * r * 1.36) for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [(-.4 * r, h * .70, .45), (0, h * .70, .7), (0, h * .92), (.05 * r, h * .94), (.05 * r, h), (-1.36 * r, h)], True); return m
    if lod == 2:                                                     # a bell, a slab and dark hollows: read as a capital from 80 m on
        q = 1.55 * r; turned(m, [(r * 1.05, 0), (r * 1.10, h * .45), (r * 1.50, h * .85)], 6, (.75, .55, .8), cap=False); return block(m, -q, q, -q, q, h * .84, h)
    turned(m, [(r * .98, -.02 * h), (r * 1.10, 0), (r * 1.13, h * .025), (r * 1.10, h * .05), (r * 1.0, h * .06)], n, cap=False); faces = (0, 90, -90) if half else (0, 90, 180, 270)
    if kind in ('ionic', 'composite'):
        # measured on photo 626 (Sao Paulo, shaft radius .255): scroll .27 across, middles .37 apart, slab .81 wide, capital .71 high
        R, at, zc, front, slab = r * .53, r * .80, h * (.50 if kind == 'ionic' else .755), r * 1.30, (h * .80 if kind == 'ionic' else h * .90); top = zc + R
        turned(m, [(r * .98, h * .05), (r * 1.0, h * .5), (r * 1.12, top - .2 * R)], n, (.62, .5, .5), cap=False); _eggs(m, r * 1.13, top - R * .75, R * .42, 12, lod); s = Piece(m.mat, m.tint)
        for g in (1, -1):
            v = volute(R, hand=g, back=r * .62, lod=lod, arm=at * 1.07, mat=m.mat, tint=m.tint); w = Piece(m.mat, m.tint).join(v, (0, 0, 0), g * 16); s.join(w, (front, g * at, zc))          # turned a little to the corner, as the slab's corners stand forward
        if kind == 'composite':
            leaf(s, [(r * 1.02, 0, h * .06), (r * 1.10, 0, h * .30), (r * 1.26, 0, h * .50), (r * 1.52, 0, h * .60), (r * 1.64, 0, h * .50)], (1, 0, .1), r * .86, lod, 4, ragged=.22, back=True, blunt=.24)
            for g in (1, -1): leaf(s, [(r * 1.10, g * r * .12, h * .40), (r * 1.26, g * r * .34, h * .50), (r * 1.34, g * r * .62, h * .46), (r * 1.30, g * r * .74, h * .36)], (1, g * .25, 0), r * .34, lod, 2, tip=False, back=True)          # leaves that swing out under the scrolls
        for a in faces: m.join(s, turn=a)
        if kind == 'composite':
            for a in (45, -45) + (() if half else (135, 225)): k = Piece(m.mat, m.tint); leaf(k, [(r * 1.02, 0, h * .06), (r * 1.08, 0, h * .28), (r * 1.22, 0, h * .44), (r * 1.45, 0, h * .50), (r * 1.54, 0, h * .41)], (1, 0, .1), r * .80, lod, 3, ragged=.22, back=True, blunt=.24); m.join(k, turn=a)
        _abacus(m, r * 1.60, slab, h, .10, lod); flower = .16 * r
    else:
        turned(m, [(r * .98, h * .05), (r * .98, h * .60), (r * 1.12, h * .76), (r * 1.34, h * .85)], n, (.6, .5, .45, .45), cap=False)
        for z1, off, w in ((.36, 0, .78), (.62, 22.5, .74)):
            k = Piece(m.mat, m.tint); q = r * (1.0 if off else 1.03); leaf(k, [(q, 0, h * .05), (q * 1.06, 0, h * z1 * .55), (q * 1.20, 0, h * z1 * .92), (q * 1.44, 0, h * z1), (q * 1.52, 0, h * (z1 - .07))], (1, 0, .1), r * w, lod, 3, back=True)
            for a in np.arange(8) * 45 + off:
                if not half or math.cos(math.radians(a)) > -.3: m.join(k, turn=a)
        for a in (45, -45) + (() if half else (135, 225)):                 # two flat scrolls back to back, seen from both sides of the corner
            for g in (1, -1): k = Piece(m.mat, m.tint).join(volute(r * .36, 1.9, hand=-g, back=r * .07, lod=lod, rise=.05, arm=r * .50, mat=m.mat, tint=m.tint), turn=g * 90); m.join(Piece(m.mat, m.tint).join(k, (r * 1.50, g * r * .05, h * .725)), turn=a)
            k = Piece(m.mat, m.tint); leaf(k, [(r * 1.02, 0, h * .45), (r * 1.14, 0, h * .62), (r * 1.36, 0, h * .80), (r * 1.62, 0, h * .865)], (1, 0, -.4), r * .36, 1, tip=False); m.join(k, turn=a)          # the stalk behind them
        for a in faces:
            for g in (1, -1): k = Piece(m.mat, m.tint).join(volute(r * .22, 1.8, hand=-g, back=r * .25, lod=1, arm=r * .8, mat=m.mat, tint=m.tint), (r * 1.24, g * r * .25, h * .765)); m.join(k, turn=a)
        _abacus(m, r * 1.72, h * .87, h, .18, lod); flower = .19 * r
    if f:
        for a in faces: k = Piece(m.mat, m.tint); rosette(k, r * (1.44 if kind != 'corinthian' else 1.42), 0, h * .925, flower, 5); m.join(k, turn=a)
    return m
def flat_capital(w, h, d, scrolls=2, lod=0, **kw):
    """Composite capital of a flat pillar w wide that stands d out of the wall: a row of scrolls side by side, egg band, two rows of leaves. Foot at z 0, middle at y 0. scrolls: 2 for a single pillar, 3 for a broad one (Estrela, photo 460)."""
    m = Piece(**_look(kw)); f = lod == 0; W = w / 2 + h * .13; plan = lambda e: [(0, -w / 2 - e), (d + e, -w / 2 - e), (d + e, w / 2 + e), (0, w / 2 + e)]
    if lod == 2: ledge(m, plan(0), [(.02 * h, 0, .75), (.03 * h, .45 * h, .40), (.13 * h, .84 * h, .45), (.13 * h, .92 * h), (.13 * h, h)]); return m.add([(o, y, h) for o, y in plan(.13 * h)], [[0, 1, 2, 3]])
    ledge(m, plan(0), [(0, 0), (.035 * h, .01 * h), (.035 * h, .05 * h), (0, .07 * h, .5), (0, .55 * h, .24), (.05 * h, .88 * h, .20)]); ledge(m, plan(0), [(.02 * h, .90 * h, .3), (.08 * h, .915 * h, .6), (.085 * h, .945 * h), (.13 * h, .96 * h), (.13 * h, h)]); m.add([(o, y, h) for o, y in plan(.13 * h)], [[0, 1, 2, 3]]); m.add([(o, y, .901 * h) for o, y in plan(.07 * h)], [[3, 2, 1, 0]], .3)
    R = min(h * .205, W / scrolls * .62); at = np.linspace(-(W - R * .95), W - R * .95, scrolls); zc = .925 * h - R
    for i, y in enumerate(at):
        g = 1 if i > (scrolls - 1) / 2 else -1; end = i in (0, scrolls - 1); m.join(volute(R, 2.0, hand=g, back=d + h * .06, lod=lod, arm=R * .9 if end else 0, mat=m.mat, tint=m.tint), (d + h * .09, y, zc))
    for a, b in zip(at, at[1:]):          # eggs hang between the scrolls, a flower sits above them on the slab
        k = max(2, round((b - a - 1.7 * R) / (h * .085))) if f else 0; [knob(m, (d + h * .06, a + R * .85 + (b - a - 1.7 * R) * (j + .5) / k, zc + R * .25), (h * .05, h * .038, h * .05), 6, 4) for j in range(k)]; f and rosette(m, d + h * .10, (a + b) / 2, h * .94, h * .085, 5)
    n = max(2, round(w / (h * .36))); lw = w / n
    for row, z1, q, c in ((0, .40, .86, (np.arange(n) + .5) * lw - w / 2), (1, .64, .66, np.arange(1, n) * lw - w / 2)):
        for y in c: leaf(m, [(d + h * .005, y, h * .06), (d + h * .025, y, h * z1 * .6), (d + h * .08, y, h * z1 * .94), (d + h * .17, y, h * z1), (d + h * .21, y, h * (z1 - .10))], (1, 0, .1), lw * q, lod, 3, ragged=.20, back=f, blunt=.24, tone=1. if row == 0 else .92)
    if f:
        for g in (1, -1): leaf(m, [(d * .55, g * (w / 2 + h * .005), h * .06), (d * .55, g * (w / 2 + h * .03), h * .26), (d * .55, g * (w / 2 + h * .10), h * .40), (d * .55, g * (w / 2 + h * .17), h * .40), (d * .55, g * (w / 2 + h * .19), h * .32)], (0, g, .1), min(d * .95, lw), 1, back=True, blunt=.24)
    return m
def rosette(m, o, y, z, r, petals=6):
    for i in range(petals): a = TAU * i / petals + PI / 2; leaf(m, [(o, y, z), (o + r * .35, y + r * .55 * math.cos(a), z + r * .55 * math.sin(a)), (o + r * .10, y + r * math.cos(a), z + r * math.sin(a))], (1, 0, 0), r * .85, 1, tip=False)
    return knob(m, (o + r * .30, y, z), (r * .22, r * .24, r * .24), 6, 4)
BASES = dict(attic=[(1.36, .16), (1.40, .22), (1.40, .32), (1.34, .40), (1.18, .43), (1.13, .50), (1.13, .58), (1.19, .63), (1.23, .69), (1.21, .76), (1.12, .80), (1.10, .86), (1.0, .98)], tuscan=[(1.34, .28), (1.40, .36), (1.41, .46), (1.34, .56), (1.12, .60), (1.12, .72), (1.0, .85)])
def base(kind, r, h=None, lod=0, **kw):
    """Base with its square block. r: radius of the shaft."""
    h = h or r; m = Piece(**_look(kw)); q = r * 1.42; z = BASES[kind][0][1] * h; block(m, -q, q, -q, q, 0, z); p = [BASES[kind][i] for i in (0, -4, -1)] if lod == 2 else BASES[kind] if lod == 0 else BASES[kind][::3] + [BASES[kind][-1]]; return turned(m, [(r * a, h * b) for a, b in p], (24, 14, 6)[lod], [.62 if a < 1.15 and b < .7 else 1. for a, b in p], cap=False)
def column(kind, r, h, foot='attic', lod=0, half=False, **kw):
    """Whole column h metres high: base, shaft that swells and thins to .85, capital. r: radius at the foot."""
    m = base(foot, r, lod=lod, **kw); q = r * .85; c = capital(kind, q, lod=lod, half=half, **kw); hc = max(p[2] for p in c.v); z0 = r * (.98 if foot == 'attic' else .85); t = np.linspace(0, 1, (9, 5, 2)[lod]); turned(m, [(r - (r - q) * max(0, a - .3) ** 1.6 / .7 ** 1.6, z0 + (h - hc - z0) * a) for a in t], (24, 14, 6)[lod], cap=False); return m.join(c, (0, 0, h - hc))


# --- balusters, brackets, vases ---
BALUSTER = [(.62, .10), (.80, .115), (.80, .145), (.58, .17), (.50, .20), (.66, .25), (.92, .32), (1.0, .385), (.95, .45), (.74, .55), (.52, .66), (.44, .74), (.46, .775), (.68, .795), (.68, .825), (.50, .85), (.60, .875), (.76, .90)]
def block_cornice(plan, out, high, z=0., step=.7, size=(.24, .20), teeth=0., lod=0, closed=False, **kw):
    """Cornice on small blocks along a plan line (o, y) with the building on its left, z .. z + high. step: distance of the blocks, size: their width and height; teeth: distance of the small teeth below them (0: none)."""
    m = Piece(**_look(kw)); w, h = size; a, b = (.34, .56) if teeth else (.16, .44); prof = [(0, 0, .6), (.06, .10, .75), (.06, .13, .7), (.10, .14, .55), (.10, a, .5), (.16, a + .02, .7), (.16, b, .5), (.86, b + .01, .42), (.86, b + .04, .9), (.88, .74), (.92, .78, .8), (1, .94), (1, 1), (0, 1.01, .9)]
    ledge(m, plan, [(o * out, z + e * high, *c) for o, e, *c in (prof if lod == 0 else [(0, 0, .6), (.10, .14, .55), (.16, b, .5), (.86, b + .01, .45), (.88, .74), (1, .94), (0, 1.01, .9)])], closed)
    if lod == 2: return m
    P = np.asarray(plan, float); P = np.vstack([P, P[:1]]) if closed else P
    for p, q in zip(P, P[1:]):
        L = math.dist(p, q); d = (q - p) / L; n = np.array([d[1], -d[0]])
        def row(k, x0, x1, z0, z1, wide, tone):
            for i in range(k): c = p + d * (L * (i + .5) / k); m.add([(*(c + n * o + d * s * wide / 2), e) for e in (z0, z1) for o, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 2, 1, 0]], tone)
        row(max(1, round(L / step)), .10 * out, .76 * out, z + (b + .01) * high - h, z + (b + .01) * high, w, [.6, .7, .7, .6, .85, .95, .95, .85])
        teeth and lod == 0 and row(max(1, round(L / teeth)), .08 * out, .20 * out, z + .17 * high, z + a * high, teeth * .6, [.7, .8, .8, .7, .9, 1, 1, .9])
    return m
def pedestal(wide, deep, h, panel=True, lod=0, **kw):
    """Square block under columns with foot, top moulding and a sunk field in front and at the sides. Middle of the foot at (0, 0, 0)."""
    m = Piece(**_look(kw)); a, b = deep / 2, wide / 2; e = h * .06; plan = [(a, -b), (a, b), (-a, b), (-a, -b)]; pr = [(e, 0), (e, h * .14), (e * .3, h * .17, .7), (0, h * .19, .8), (0, h * .84), (e * .4, h * .86, .7), (e, h * .91), (e, h)] if lod < 2 else [(0, 0), (0, h)]
    ledge(m, plan, pr, True); m.add([(o + math.copysign(pr[-1][0], o), y + math.copysign(pr[-1][0], y), h) for o, y in plan], [[0, 1, 2, 3]]); m.add([(o + math.copysign(pr[0][0], o), y + math.copysign(pr[0][0], y), 0) for o, y in plan], [[3, 2, 1, 0]], .5)
    if panel and lod == 0:
        for turn, w, d in ((0, wide, a), (90, deep, b), (-90, deep, b)): q = Piece(m.mat, m.tint); sweep(q, [(y, z + h * .27) for y, z in rect(w * .82, h * .49)], [(-.025, .002, .6), (-.02, .018), (.02, .018), (.025, .002, .6)], True); m.join(Piece(m.mat, m.tint).join(q, (d, 0, 0)), turn=turn)
    return m
def roundel(r, deep=.08, lod=0, **kw):
    """Plain round boss in a ring, middle at (0, 0)."""
    m = Piece(**_look(kw)); n = (20, 12, 8)[lod]; a = np.arange(n + 1) * TAU / n; return grid(m, [[(o * deep, r * k * math.cos(q), r * k * math.sin(q)) for q in a] for k, o in ((1, 0), (.96, .8), (.80, 1), (.76, .45), (.70, .5), (.4, .85), (.01, 1))[:: 1 if lod == 0 else 2]], (1, 0, 0), np.array([.55, .9, 1, .6, .75, 1, 1])[:: 1 if lod == 0 else 2, None])
def baluster(h, r=None, lod=0, **kw):
    """Turned stone post between two square blocks: slim neck, full belly low down, sharp rings. r: radius of the belly."""
    r = r or h * .125; m = Piece(**_look(kw)); q = r * .92
    if lod == 2: return block(m, -q * .75, q * .75, -q * .75, q * .75, 0, h, .85)
    p = BALUSTER if lod == 0 else [BALUSTER[i] for i in (0, 4, 7, 11, 14, 17)]; turned(m, [(r * a, h * b) for a, b in p], (12, 6)[lod], [.62 if a < .56 else 1. for a, b in p], cap=False); block(m, -q, q, -q, q, 0, h * .10); return block(m, -q, q, -q, q, h * .90, h)
def balustrade(L, h=.95, step=.27, wide=.30, posts=(0, 1), solid=(), lod=0, **kw):
    """Along +y from 0 to L, middle line at o = 0. posts: places of the square piers, as shares of L; solid: numbers of the fields that are closed. Far away the posts become one calm grey field instead of flickering."""
    m = Piece(**_look(kw)); b = wide / 2; foot, rail = h * .16, h * .15; w = wide * 1.15; line = [(b, 0), (b, L)]
    for z0, z1, e in ((0, foot, .02), (h - rail, h, .05)):
        s = [(b - .02, z0, .6), (b + e, z0 + .02, .8), (b + e, z1 - .03), (b, z1)] if lod < 2 else [(b, z0), (b, z1)]
        P = np.array([[(o, y, z) for o, z, *_ in s] + [(-o, y, z) for o, z, *_ in s[::-1]] for y in (0, L)]); k = P.shape[1]; g = [*(c[2] if len(c) > 2 else 1. for c in s)]; m.add(P, [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k)] + [list(range(k)), list(range(k, 2 * k))[::-1]], np.tile(g + g[::-1], 2))
    at = [L * p for p in posts]; z0, z1 = foot, h - rail
    for y in at: y = min(max(y, w / 2), L - w / 2); block(m, -w / 2, w / 2, y - w / 2, y + w / 2, 0, h + .015); lod == 0 and block(m, w / 2, w / 2 + .015, y - w * .3, y + w * .3, foot + .05, h - rail - .05, 1.)
    one = baluster(z1 - z0, min(step * .40, wide * .42), lod, **kw); ends = sorted(min(max(y, w / 2), L - w / 2) for y in at) or [0, L]
    ends = ([0] if ends[0] > w else []) + ends + ([L] if ends[-1] < L - w else [])
    for i, (a, c) in enumerate(zip(ends, ends[1:])):
        a, c = a + w / 2 * (a > 0), c - w / 2 * (c < L)
        if i in solid or lod == 2: block(m, -b * .5, b * .5, a, c, z0, z1, 1. if i in solid else .62); continue
        n = max(1, round((c - a) / step)); [m.join(one, (0, a + (c - a) * (j + .5) / n, z0)) for j in range(n)]
    return m
def console(w, d, h, lod=0, front=True, slab=True, **kw):
    """Bracket under a ledge or balcony: S-shaped, big scroll at the top, small one at the foot. Top at z = 0, back at o = 0; w wide, d deep, h high."""
    m = Piece(**_look(kw)); f = lod == 0; R, q = min(h * .27, d * .42), min(h * .15, d * .24); S = curve([(d * .97, -h * .10), (d, -R), (d * .86, -R * 1.85), (d * .52, -h * .60), (q * 1.55, -h * .76), (q * 2.05, -h * .90), (q * 1.2, -h)], 4 if f else 2 if lod == 1 else 1); S = np.vstack([[(d * .85, 0)], S if lod < 2 else S[[1, 3, 5]], [(0, -h)]])
    c = np.array([-1, -.80, -.72, -.25, 0, .25, .72, .80, 1]) if f else np.array([-1, 1]); dip = np.array([0, 0, -.045, -.030, 0, -.030, -.045, 0, 0]) if f else np.zeros(2); T = unit(np.gradient(S, axis=0)); N = np.c_[-T[:, 1], T[:, 0]]; e = np.clip(np.linspace(0, 4, len(S)), 0, 1) * np.clip(np.linspace(4, 0, len(S)), 0, 1)
    P = np.stack([np.broadcast_to((S[:, None, 0] + N[:, None, 0] * dip * w * e[:, None]), (len(S), len(c))), np.broadcast_to(c * w / 2, (len(S), len(c))), S[:, None, 1] + N[:, None, 1] * dip * w * e[:, None]], -1); grid(m, P, (1, 0, -.3), 1 + dip / .045 * .45)
    for g in (1, -1):
        y = g * w / 2; grid(m, np.array([[(0, y, z), (o, y, z)] for o, z in S]), (0, g, 0), (.55, .85), False)
        if lod < 2: m.join(volute(R * .92, 2.0, hand=-g, back=R * .1, lod=lod, rise=.10, mat=m.mat, tint=m.tint), (d - R, y + g * R * .05, -R), 90 * g); f and m.join(volute(q * .74, 1.6, hand=-g, back=q * .1, lod=1, rise=.1, mat=m.mat, tint=m.tint), (q * 1.05, y + g * q * .05, -h + q), 90 * g)
    if front and f: i = np.linspace(len(S) * .22, len(S) * .72, 7).astype(int); L = S[i] + N[i] * w * .02; leaf(m, [(o, 0, z) for o, z in L], (1, 0, -.6), w * .80, 0, 3, fold=.22, tip=False)
    return block(m, 0, d * 1.06, -w * .56, w * .56, -.001, h * .06) if slab else block(m, 0, d * .86, -w * .5, w * .5, -.01 * h, 0)
URN = [(.55, 0), (.55, .035), (.36, .06), (.28, .10), (.26, .13), (.44, .155), (.44, .18), (.36, .20), (.62, .27), (.88, .37), (1.0, .47), (1.02, .52), (.90, .56), (.62, .585), (.50, .62), (.52, .655), (.74, .68), (.76, .70), (.60, .715)]
def urn(h, r=None, top='flame', lod=0, **kw):
    """Vase on a roof edge: foot, ribbed belly, neck. top: flame, ball, point, or None (open bowl)."""
    r = r or h * .20; m = Piece(**_look(kw)); f = lod == 0; k = 1. if top else 1.36; p = URN if f else [URN[i] for i in ((0, 3, 7, 9, 11, 13, 15, 17) if lod == 1 else (0, 3, 9, 11, 14, 17))]; n = (16, 8, 5)[lod]; turned(m, [(r * a, h * b * k) for a, b in p], n, [.60 if a < .42 or .55 < b < .67 else 1. for a, b in p])
    if f: a = np.arange(49) * TAU / 48; w = np.abs(np.sin(6 * a)) ** .7; q = np.array([(.38, .205, 0), (.66, .275, .7), (.91, .37, 1), (1.02, .45, .9), (1.03, .50, 0)]); d = r * (q[:, :1] + .10 * q[:, 2:] * w); grid(m, np.stack([d * np.cos(a), d * np.sin(a), np.broadcast_to(q[:, 1:2] * h * k, d.shape)], -1), lambda c: c * (1, 1, 0), 1 - .45 * q[:, 2:] * (1 - w))          # ribbed belly
    if top == 'flame':
        z0, zh = h * .70, h * .30; turned(m, [(r * .34, z0), (r * .50, z0 + zh * .25), (r * .34, z0 + zh * .62), (r * .03, z0 + zh * .97)], (8, 6, 5)[lod], (.45, .5, .55, 1), cap=False)
        for row, (a0, b, q) in enumerate(((0, .0, .62), (.5, .20, .56), (0, .42, .40)) if lod < 2 else ()):
            for i in range(5): a = TAU * (i + a0 + .13 * math.sin(7 * i + row)) / 5; c, s = math.cos(a), math.sin(a); t = 1 + .12 * math.sin(3.1 * i + 2 * row); leaf(m, [(r * x * c, r * x * s, z0 + zh * z) for x, z in ((q * .55, b), (q * 1.05, b + .16), (q * .92, b + .34 * t), (q * 1.02 * t, b + .52 * t))], (c, s, 0), r * .52, 1, tip=False, back=True)
    elif top == 'ball': knob(m, (0, 0, h * .85), h * .15, n, (7, 5, 4)[lod])
    elif top == 'point': turned(m, [(r * .30, h * .70), (r * .20, h * .78), (.004, h)], n, cap=False)
    return m

def flame(m, r, z0, h, lod=0, seed=3):
    """Stone fire on a vase: rows of thick tongues that swing sideways and turn out at the tip, round a dark core. r: half width at its widest."""
    g = np.random.default_rng(seed); turned(m, [(r * .42, z0), (r * .62, z0 + h * .30), (r * .40, z0 + h * .62), (r * .10, z0 + h * .92)], (10, 7, 5)[lod], (.55, .5, .6, .9) if lod < 2 else (.6, .9, .7, 1), cap=False); k = (7, 5, 3)[lod]; sec_ = np.arange(5 if lod == 0 else 4) * TAU / (4 if lod == 0 else 3)
    for row, (n, foot, q0, q1, long, wide) in enumerate(((8, .0, .42, 1.0, .42, .52), (7, .15, .54, .86, .40, .46), (6, .33, .48, .64, .38, .42), (4, .55, .26, .34, .42, .36))[:(4, 4, 1)[lod]]):
        for i in range((n, n, 4)[lod]):
            a = TAU * (i + .5 * (row % 2) + g.uniform(-.12, .12)) / (n, n, 4)[lod]; t = np.linspace(0, 1, k); le = long * g.uniform(.88, 1.12); sw = g.choice((-1, 1)) * .16 * np.sin(t * TAU * .95) * r; rad = r * (q0 + (q1 - q0) * np.sin(PI / 2 * np.clip(t * 1.05, 0, 1)) ** 1.5 + .10 * np.sin(TAU * t)); z = z0 + h * (foot + le * t)
            c, s = math.cos(a), math.sin(a); C = np.c_[rad * c - sw * s, rad * s + sw * c, z]; w = r * wide * np.maximum(np.sin(PI * np.clip(.16 + .80 * t ** .8, 0, 1)), .12) * .5
            P = C[:, None] + w[:, None, None] * (np.cos(sec_)[:, None] * (-s, c, 0) + .75 * np.sin(sec_)[:, None] * (c, s, 0))[None]; grid(m, P, lambda q, L=C: q - ((L[1:] + L[:-1]) / 2)[:, None], np.linspace(.62, 1, k)[:, None])
    return m
TORCH = [(.115, 0), (.115, .012), (.085, .03), (.052, .075), (.052, .095), (.080, .108), (.084, .128), (.068, .146), (.060, .150), (.076, .172), (.082, .265), (.104, .345), (.128, .42), (.132, .465), (.112, .492), (.072, .52), (.048, .56), (.043, .60), (.058, .635), (.070, .645), (.070, .652), (.084, .660), (.088, .678), (.080, .690), (.062, .697), (.058, .705)]
def torch(h, lod=0, **kw):
    """Tall square flame vase with a scroll on every corner, bunch of fruit between them, leaves at the foot (Estrela, photo 527). Corners point along o and y: turn by 45 for a flat side to the front."""
    m = Piece(**_look(kw)); p = TORCH if lod == 0 else [TORCH[i] for i in ((0, 1, 3, 5, 6, 8, 10, 12, 13, 15, 17, 19, 22, 23, 25) if lod == 1 else (0, 3, 6, 8, 13, 17, 22, 25))]; prof = [(r * h * 1.18, z * h) for r, z in p]
    cut = .22; ring = [(1, -cut), (1, cut), (cut, 1), (-cut, 1), (-1, cut), (-1, -cut), (-cut, -1), (cut, -1)]; ring = [(o, y) for o, y in ring] if lod < 2 else [(1, 0), (0, 1), (-1, 0), (0, -1)]; k = len(ring); tone = [.6 if r < .062 else 1. for r, z in p]
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])): m.add([(r0 * o, r0 * y, z0) for o, y in ring] + [(r1 * o, r1 * y, z1) for o, y in ring], [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], np.repeat(tone[j:j + 2], k))
    flame(m, h * .125, h * .70, h * .30, lod)
    if lod < 2:
        c = console(h * .062, h * .118, h * .24, 1, front=False, slab=False, mat=m.mat, tint=m.tint); q = Piece(m.mat, m.tint).join(c, (h * .072, 0, h * .490))
        for a in (0, 90, 180, 270): m.join(q, turn=a)
        for a in (45, 135, 225, 315):
            b = Piece(m.mat, m.tint); o = h * .128; knob(b, (o, 0, h * .452), (h * .028, h * .034, h * .028), 7, 5); knob(b, (o, 0, h * .486), (h * .026, h * .048, h * .013), 6, 4)
            for y, z in ((-.034, .425), (.034, .425), (0, .412)) if lod == 0 else (): knob(b, (o - h * .008, h * y, h * z), h * .018, 6, 4)
            leaf(b, [(h * .074, 0, h * .172), (h * .082, 0, h * .22), (h * .096, 0, h * .262), (h * .112, 0, h * .264), (h * .118, 0, h * .242)], (1, 0, .1), h * .075, lod, 3, ragged=.2, back=lod == 0, blunt=.2); m.join(b, turn=a)
    return m
def bud(h, r=None, ribs=12, point=True, lod=0, **kw):
    """Ribbed bud or closed flame on a short neck, for blocks on gables and piers. point: drawn out to a tip, else round. Foot at z 0."""
    m = Piece(**_look(kw)); r = r or h * .23; q = np.array([(.42, 0, 0), (.30, .06, 0), (.26, .16, 0), (.45, .20, .3), (.85, .30, 1), (1, .42, 1), (.88, .56, .9), (.52, .72, .6), (.18, .88, .2), (.02, 1, 0)] if point else [(.42, 0, 0), (.30, .08, 0), (.28, .20, 0), (.60, .26, .4), (.95, .42, 1), (1, .60, 1), (.80, .80, .9), (.42, .94, .5), (.02, 1, 0)]); q = q if lod == 0 else q[[0, 2, 4, 5, 7, -1]] if lod == 1 else q[[1, 2, 5, -1]]
    n = ribs * 4 if lod == 0 else (10, 6)[lod - 1]; a = np.arange(n + 1) * TAU / n; w = np.abs(np.sin(ribs * a / 2)) ** .7 if lod == 0 else np.ones(n + 1); d = r * q[:, :1] * (1 - .16 * q[:, 2:] * (1 - w)); return grid(m, np.stack([d * np.cos(a), d * np.sin(a), np.broadcast_to(q[:, 1:2] * h, d.shape)], -1), lambda c: c * (1, 1, 0) + (0, 0, .001), 1 - .5 * q[:, 2:] * (1 - w))
def foliage(w, h, lod=0, seed=2, **kw):
    """Leaf scroll that grows from its inner lower corner (0, 0) to the right: a big coil and a small one with leaves on their outside. Use mirror() for the other side."""
    m = Piece(**_look(kw)); g = np.random.default_rng(seed)
    if lod == 2: return grid(m, [[(.01, 0, 0), (.01, w, 0)], [(.08, w * .1, h * .5), (.08, w * .9, h * .5)], [(.01, w * .1, h), (.01, w * .9, h)]], (1, 0, 0), np.array([[.4], [.9], [.5]]))
    for y, z, R, hand, a0, a1, k in ((w * .46, h * .56, min(w, h) * .37, 1, -200, 90, 10), (w * .80, h * .17, min(w, h) * .17, -1, -90, 170, 6)):
        m.join(volute(R, 1.9, hand=hand, back=.02, lod=lod, rise=.25, mat=m.mat, tint=m.tint), (.04, y, z))
        for t in np.radians(np.linspace(a0, a1, k if lod == 0 else k // 2)):
            e, f = np.array([math.sin(t), math.cos(t)]), hand * np.array([math.cos(t), -math.sin(t)]); c = np.array([y, z]) + e * R * .92; l = R * g.uniform(.65, .95); leaf(m, [(.05, *c), (.11, *(c + e * l * .45 + f * l * .35)), (.05, *(c + e * l * .75 + f * l * .85))], (1, 0, 0), R * .80, lod, 2, ragged=.25, tip=False)
    for y0, z0, y1, z1, q in ((0, .02 * h, w * .25, h * .16, .20), (w * .55, h * .10, w * .75, h * .04, .16), (w * .72, h * .55, w * .92, h * .85, .22), (w * .70, h * .60, w * .72, h * .95, .18)): leaf(m, [(.03, y0, z0), (.10, (y0 + y1) / 2, (z0 + z1) / 2 + .04 * h), (.04, y1, z1)], (1, 0, 0), h * q, lod, 3, tip=False)
    return m

# --- openings and gables ---
def hood_line(kind, w, h, n=8):
    """Line (y, z) of a gable w wide and h high, from the right end over the top to the left: straight, round, arc (piece of a circle), ogee (swings up to a point), bow (low bow with turned-up ends)."""
    if kind == 'straight': half = [(1, 0), (0, 1)]
    elif kind == 'round': a = np.linspace(0, PI / 2, n + 1); half = list(zip(np.cos(a), np.sin(a)))
    elif kind == 'arc': R = (w * w / 4 + h * h) / 2 / h; q = math.asin(min(1, w / 2 / R)); half = [(R * math.sin(a) / (w / 2), (R * math.cos(a) - R + h) / h) for a in np.linspace(q, 0, n + 1)]
    elif kind == 'ogee': half = curve([(1, 0), (.80, .035), (.56, .17), (.34, .42), (.15, .74), (0, 1)], max(1, n // 4)).tolist()
    elif kind == 'bow': half = curve([(1, 0), (.88, .03), (.74, .20), (.56, .55), (.32, .88), (0, 1)], max(1, n // 4)).tolist()
    else: raise ValueError(kind)
    if n < 4 and len(half) > 5: half = [half[i] for i in (0, 2, 3, 5)]          # far: only the turning points
    return [(w / 2 * a, h * b) for a, b in half] + [(-w / 2 * a, h * b) for a, b in half[-2::-1]]
def gable(kind, w, h, deep=.32, thick=.24, field=.05, gap=0., lod=0, **kw):
    """Gable or hood: moulding along its upper edge, its soffit in shade, and the field below it. Foot of the moulding at z = 0. gap: broken gable, width left open in the middle. field: how far the field stands out, None: no field."""
    m = Piece(**_look(kw)); L = hood_line(kind, w, h, (12, 8, 3)[lod]); s = sec('hood', thick, deep) if lod < 2 else [(0, 0, .5), (0, deep, .6), (thick, deep), (thick, 0)]
    if not gap: sweep(m, L, s); lines = [L]
    else:
        right = [p for p in L if p[0] > gap / 2 + 1e-6]; i = len(right); a, b = L[i - 1], L[i]; t = (a[0] - gap / 2) / (a[0] - b[0]); right.append((gap / 2, a[1] + (b[1] - a[1]) * t)); left = [(-y, z) for y, z in right[::-1]]; sweep(m, right, s); sweep(m, left, s); lines = [right, left]
    if field is not None:
        for q in lines: grid(m, [[(field, y, 0), (field, y, z + thick * .2)] for y, z in q], (1, 0, 0), (.95, .62), False)
    return m
def rect(w, h): return [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)]
def arched(w, h, rise=None, n=12):
    """Outline of an opening, h high up to the start of the arch; rise: height of the arch, half the width if not given."""
    rise = w / 2 if rise is None else rise; a = np.linspace(0, PI, n + 1); return [(w / 2, 0)] + [(w / 2 * math.cos(q), h + rise * math.sin(q)) for q in a] + [(-w / 2, 0)]
def frame(line, wide=.24, deep=.10, kind='architrave', ears=0., closed=False, lod=0, **kw):
    """Moulded frame round an opening (rect, arched or any outline that runs anticlockwise). ears: the upper corners step out by this much, only for a square frame (rect)."""
    m = Piece(**_look(kw)); L = list(line)
    if ears: (a, z0), (_, z1), (b, _), _ = L; k = z1 - ears * 2.2; L = [(a, z0), (a, k), (a + ears, k), (a + ears, z1), (b - ears, z1), (b - ears, k), (b, k), (b, z0)]
    if lod == 2 and not closed and len(L) > 8: L = [L[0], *L[1:-2:3], *L[-2:]]          # far: every third point of an arch
    return sweep(m, L, sec(kind if lod < 2 else 'fillet', wide, deep), closed)
def pilaster(w, h, d=.12, cap='tuscan', foot=.45, lod=0, **kw):
    """Flat pilaster with base and capital. cap: tuscan (mouldings) or ionic, composite, corinthian, of which the front half is used."""
    m = Piece(**_look(kw)); hc = w * dict(tuscan=.42, ionic=.52, composite=1.15, corinthian=1.18)[cap]; plan = lambda e: [(0, -w / 2 - e), (d + e, -w / 2 - e), (d + e, w / 2 + e), (0, w / 2 + e)]; block(m, 0, d, -w / 2, w / 2, 0, h - (0 if cap == 'tuscan' else hc)); block(m, 0, d + w * .10, -w * .60, w * .60, 0, foot * .55)
    ledge(m, plan(0), [(w * .10, foot * .55), (w * .10, foot * .66), (w * .06, foot * .74, .6), (w * .07, foot * .84), (0, foot, .7)] if lod < 2 else [(w * .10, foot * .55), (0, foot)])
    if cap == 'tuscan': z = h - hc; ledge(m, plan(0), [(0, z, .7), (w * .06, z + hc * .06), (w * .06, z + hc * .14), (.004, z + hc * .18, .6), (.004, z + hc * .50, .8), (w * .07, z + hc * .56, .7), (w * .09, z + hc * .70), (w * .15, z + hc * .78), (w * .15, z + hc)] if lod < 2 else [(0, z), (w * .15, h)]); return block(m, 0, d + w * .15, -w * .65, w * .65, h - hc * .2, h)
    c = capital(cap, w / 2, hc, lod, True, **kw); v = np.array(c.v); v[:, 0] = np.where(v[:, 0] > 0, v[:, 0] * .55 + d - w * .27, 0.); c.v = [tuple(p) for p in v.tolist()]; block(m, 0, d * .9, -w * .46, w * .46, h - hc, h - hc * .1, .6); return m.join(c, (0, 0, h - hc))

def _pair(A, B):
    """Two polylines cut at the same shares of their length."""
    A, B = np.asarray(A, float), np.asarray(B, float); S = [np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] for q in (A, B)]; S = [q / q[-1] if q[-1] > 0 else np.linspace(0, 1, len(q)) for q in S]; t = np.unique(np.round(np.concatenate(S), 5)); return [np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])] for s, q in zip(S, (A, B))]
def plate(inner, outer, o=.05, back=0., closed=False, lod=0, **kw):
    """Flat raised layer between two outlines, each a list of matching stretches [(y, z), ...] that run anticlockwise: frames whose outer edge has another shape than the opening. back: how deep its edges reach."""
    m = Piece(**_look(kw)); Q = [_pair(a, b) for a, b in zip(inner, outer)]; I, U = (np.vstack([q[i] if j == 0 else q[i][1:] for j, q in enumerate(Q)]) for i in (0, 1)); at = lambda L, d: np.c_[np.full(len(L), d), L]
    f = [[i, i + 1] for i in range(len(I) - 1)]; k = len(I)
    for a, b, g in ((at(U, o), at(I, o), (1, 1)), (at(I, o), at(I, back), (.9, .5)), (at(U, back), at(U, o), (.5, 1))): m.add(np.vstack([a, b]), [[i, j, k + j, k + i] for i, j in f], np.repeat(g, k))
    if not closed:
        for i, s in ((0, 1), (-1, -1)): m.add([(back, *I[i]), (back, *U[i]), (o, *U[i]), (o, *I[i])], [[0, 1, 2, 3][::s]], .8)
    return m
def keystone(h, top, foot, deep=.2, at=0., lod=0, **kw):
    """Wedge over an opening with upright flutes, foot at z 0. top, foot: its widths. at: where its back stands."""
    m = Piece(**_look(kw)); t = np.linspace(-.5, .5, 9) if lod == 0 else np.array([-.5, .5]); dip = np.array([0, 0, -1, 0, 0, 0, -1, 0, 0]) * deep * .22 if lod == 0 else np.zeros(2); rows = [(0, foot, .55), (h * .82, foot + (top - foot) * .82, 1), (h, top, 1)]
    P = np.array([np.c_[at + deep * d + dip * (d < 1.05), t * w, np.full(len(t), z)] for z, w, d in rows]); g = np.where(dip < 0, .55, 1.); grid(m, P, (1, 0, 0), np.broadcast_to(g, P.shape[:2]), False); L = [np.array([[(0, s * w / 2, z), (at + deep * d, s * w / 2, z)] for z, w, d in rows]) for s in (1, -1)]
    for s, q in zip((1, -1), L): grid(m, q, (0, s, 0), .75, False)
    return m.add([(0, -foot / 2, 0), (at + deep * .55, -foot / 2, 0), (at + deep * .55, foot / 2, 0), (0, foot / 2, 0)], [[3, 2, 1, 0]], .5)
def shelf(w, deep=.32, high=.14, lod=0, brackets=0, drop=.4, wide=.26, **kw):
    """Sill or shelf w wide with moulded edge, its top at z 0. brackets: distance of two hanging leaf brackets from the middle (0: none), drop: their height."""
    m = Piece(**_look(kw)); pl = [(0, -w / 2), (deep, -w / 2), (deep, w / 2), (0, w / 2)]; pr = [(-deep * .5, -high, .5), (-deep * .30, -high, .6), (-deep * .22, -high * .72, .7), (-.02, -high * .60, .7), (0, -high * .55), (0, -high * .06), (-.01, 0)] if lod == 0 else [(-deep * .4, -high, .5), (0, -high * .55), (0, 0)]
    ledge(m, [(0, -w / 2 + .001), (deep, -w / 2 + .001), (deep, w / 2 - .001), (0, w / 2 - .001)], [(a * min(1, .5), z, *c) for a, z, *c in pr]); m.add([(o, y, 0) for o, y in pl], [[0, 1, 2, 3]]); m.add([(o * .75, y * .96, -high) for o, y in pl], [[3, 2, 1, 0]], .4)
    for g in (1, -1) if brackets and lod < 2 else ():
        t = np.array([0, .35, .75, 1]); e = deep * .62 * (1 - t) ** .7 + .012; b = wide / 2 * (1 - t ** 1.6) + .01; y = g * brackets; P = np.array([[(0, y - q, -high - drop * k), (o * .8, y - q, -high - drop * k), (o, y, -high - drop * k), (o * .8, y + q, -high - drop * k), (0, y + q, -high - drop * k)] for k, o, q in zip(t, e, b)]); grid(m, P, lambda c, y=y: c * (1, 1, 0) - (0, y, 0), np.array([[.7], [.6], [.7], [.8]]), False)
        lod == 0 and leaf(m, [(o + .015, y, -high - drop * k) for k, o in zip(t[::-1], e[::-1])], (1, 0, -.4), wide * .9, 0, 2, tip=False, blunt=.3)
    return m

# --- ornament on the wall ---
def scroll(pts, r, wide=None, deep=.10, hand=1, lod=0, **kw):
    """Band along pts (y, z) that ends in a volute of radius r at its last point; the band comes in there from the side -hand. For gable tops, buttresses and window sides."""
    m = Piece(**_look(kw)); wide = wide or r * .50; c = np.asarray(pts[-1], float); m.join(volute(r, lod=lod, hand=hand, back=deep, arm=r * .3 if len(pts) > 1 else 0, mat=m.mat, tint=m.tint), (deep, *c))
    if len(pts) > 1: L = curve([*pts[:-1], (c[0] - hand * r * .8, c[1] + r * .97 - wide * .5), (c[0], c[1] + r - wide * .5)], (5, 3, 1)[lod]); L = L if hand > 0 else L[::-1]; sweep(m, L, [(-wide / 2, 0, .5), (-wide / 2, deep), (wide / 2, deep), (wide / 2, 0, .5)] if lod == 2 else [(-wide / 2, 0, .5), (-wide / 2, deep), (-wide * .32, deep * 1.1), (-wide * .2, deep * .9, .6), (wide * .2, deep * .9, .6), (wide * .32, deep * 1.1), (wide / 2, deep), (wide / 2, 0, .5)])
    return m
def shell(r, ribs=7, lod=0, **kw):
    """Scallop, hinge at (0, 0), opening upwards."""
    if lod == 2: a = np.linspace(0, PI, 6); return grid(Piece(**_look(kw)), [[(o * r, k * r * math.cos(q), k * r * math.sin(q)) for q in a] for k, o in ((.1, .25), (1, .22), (1.01, 0))], (1, 0, .01), np.array([[.6], [.9], [.7]]))
    m = Piece(**_look(kw)); n = (ribs * 4 if lod == 0 else ribs * 2) + 1; a = np.linspace(-.08, PI + .08, n); w = np.abs(np.sin(np.linspace(0, ribs * PI, n))); t = np.array([.10, .45, .80, 1., 1.02]); H = np.array([.16, .30, .30, .20, 0]); R = r * t[:, None] * (.93 + .07 * w) * (.86 + .14 * np.sin(a)); P = np.stack([r * (H[:, None] + .10 * t[:, None] * w * (H[:, None] > 0)), R * np.cos(a), R * np.sin(a)], -1); grid(m, P, (1, 0, 0), .50 + .50 * w); return knob(m, (r * .16, 0, r * .02), (r * .12, r * .16, r * .14), 6, 4)
def garland(w, sag, r=.09, lod=0, bows=True, seed=1, **kw):
    """Festoon between two points w apart at z = 0: leaves that overlap towards the middle, fruit between them, thickest at the lowest point."""
    m = Piece(**_look(kw)); g = np.random.default_rng(seed); t = np.linspace(-1, 1, 41); L = np.c_[t * w / 2, -sag * (1 - t * t)]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; at = lambda q: np.array([np.interp(q * s[-1], s, L[:, i]) for i in (0, 1)]); fat = lambda q: r * (.55 + .45 * math.sin(PI * q))
    n = max(5, round(s[-1] / (r * (1.05 if lod == 0 else 1.9)))); q = np.linspace(0, 1, n + 1); C = np.array([at(a) for a in q]); D = unit(np.gradient(C, axis=0)); up = np.c_[-D[:, 1], D[:, 0]]; b = np.linspace(-PI / 2, PI / 2, 5 if lod == 0 else 4); f = np.array([fat(a) for a in q])
    grid(m, np.stack([f[:, None] * .85 * np.cos(b), C[:, None, 0] + up[:, None, 0] * f[:, None] * .8 * np.sin(b), C[:, None, 1] + up[:, None, 1] * f[:, None] * .8 * np.sin(b)], -1), (1, 0, 0), .45 if lod < 2 else .8)
    for i in range(n if lod < 2 else 0):
        a = q[i]; k = 1 if a < .5 else -1; p, d, u, e = C[i], D[i] * k, up[i], f[i]
        for j in ((-1, 1, 0) if lod == 0 else (0,)): c = p + u * j * e * .55; v = unit(d + u * j * .75); l = e * g.uniform(1.7, 2.2); o = e * (.72 if j else .95); leaf(m, [(o * .8, *c), (o + e * .22, *(c + v * l * .5)), (o + e * .02, *(c + v * l))], (1, *(u * j * .4)), e * (1.0 if j else 1.1), 1, tip=False, tone=g.uniform(.85, 1.))
        if lod == 0 and i % 2: c = p + u * g.uniform(-.5, .5) * e; knob(m, (e * 1.02, *c), e * g.uniform(.30, .42), 6, 5)
    if bows and lod < 2:
        for y in (-w / 2, w / 2): rosette(m, r * .3, y, 0, r * 1.05, 6); g_ = 1 if y > 0 else -1; [leaf(m, [(r * .3, y, -r * .4), (r * .42, y + g_ * r * x * .7, -r * 2.2), (r * .25, y + g_ * r * x, -r * z)], (1, 0, 0), r * .9, 1, tip=False) for x, z in ((.1, 5.0), (.9, 3.8))]
    return m
def cartouche(w, h, lod=0, **kw):
    """Blank swelling shield in a rolled frame with a shell on top; middle at (0, 0). Arms on it come from statues (parts/statues/crest.py)."""
    if lod == 2: a = np.arange(9) * TAU / 8; return grid(Piece(**_look(kw)), [[(o, w * .42 * k * math.cos(q), h * .44 * k * math.sin(q)) for q in a] for k, o in ((1, 0), (.92, .15 * w), (.66, .08 * w), (.01, .17 * w))], (1, 0, 0), np.array([[.6], [1], [.6], [1]]))
    m = Piece(**_look(kw)); n = (28, 14, 8)[lod]; a = np.arange(n + 1) * TAU / n; k = 1 - .10 * np.cos(2 * a + PI) * (np.sin(a) < 0); O = lambda s: (w * .34 * s * np.cos(a) * k, h * .36 * s * np.sin(a)); d = min(w, h)
    grid(m, np.array([np.c_[np.full(n + 1, d * z), *O(s)] for s, z in ((1.0, .02), (.88, .10), (.55, .16), (.01, .18))]), (1, 0, 0), np.array([.45, .95, 1, 1])[:, None]); y, z = O(1.06); sweep(m, list(zip(y[:-1], z[:-1])), [(-.03 * d, 0, .5), (-.03 * d, .11 * d), (.02 * d, .16 * d), (.07 * d, .13 * d), (.09 * d, 0, .5)], True)
    if lod < 2:
        for g in (1, -1): m.join(volute(d * .13, 2.0, hand=g, back=d * .12, lod=lod, arm=d * .10, mat=m.mat, tint=m.tint), (d * .12, g * w * .36, h * .30)); v = volute(d * .11, 1.8, hand=-g, back=d * .12, lod=lod, arm=d * .08, mat=m.mat, tint=m.tint); v.v = [(o, -y, -z) for o, y, z in v.v]; m.join(v, (d * .12, g * w * .30, -h * .33))
        m.join(shell(d * .17, 5, lod, mat=m.mat, tint=m.tint), (d * .04, 0, h * .36))
    return m
STROKES = {'I': [(0, 0, 0, 1, 1)], 'V': [(-.42, 1, 0, 0, 1), (.42, 1, 0, 0, .4)], 'X': [(-.42, 1, .42, 0, 1), (.42, 1, -.42, 0, .4)]}; WIDTH = dict(I=.42, V=.95, X=.95)
HOURS = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
def clock(r, time=(10, 9), ring=.16, hood=None, lod=0, face=(.72, .70, .65), ink=(.018, .017, .016), **kw):
    """Stone dial of radius r with Roman figures, half-hour marks, hands that stand off the face, and a raised ring. Middle at (0, 0). hood: half width of the wall; then the ledge of the wall runs in from both sides and bends over the dial in one arch (photo 662).
    Figures are thin shapes, no picture: sharp at every distance."""
    m = Piece(**_look(kw)); dark = Piece(m.mat, ink); n = (40, 24, 8)[lod]; a = np.arange(n) * TAU / n; m.add([(.02, r * math.cos(q), r * math.sin(q)) for q in a], [list(range(n))], tint=face); w = ring * r; sweep(m, [(r * math.cos(q), r * math.sin(q)) for q in a], sec('roll', w, w * .75) if lod < 2 else [(0, .02), (0, w * .75), (w, 0)], True)
    def quad(p, q, half, o=.026): p, q = np.asarray(p, float), np.asarray(q, float); d = unit(q - p); s = np.array([-d[1], d[0]]); h0, h1 = np.broadcast_to(half, 2); c = [p - s * h0, q - s * h1, q + s * h1, p + s * h0]; m.add([(o, *k) for k in c], [[0, 1, 2, 3]], tint=ink) if h1 > 1e-6 else m.add([(o, *k) for k in (c[0], q, c[3])], [[0, 1, 2]], tint=ink)
    if lod < 2:
        r0, r1 = r * .62, r * .90; fw = (r1 - r0) * .62
        for i, name in enumerate(HOURS):
            q = PI / 2 - TAU * i / 12; e, s = np.array([math.cos(q), math.sin(q)]), np.array([math.sin(q), -math.cos(q)]); wide = sum(WIDTH[c] for c in name); x = -wide / 2
            for c in name:
                for x0, y0, x1, y1, bold in STROKES[c]: P = [e * (r0 + (r1 - r0) * v) + s * fw * (x + WIDTH[c] / 2 + u) * .62 for u, v in ((x0, y0), (x1, y1))]; quad(P[1], P[0], fw * .085 * bold) if y0 > y1 else quad(P[0], P[1], fw * .085 * bold)
                x += WIDTH[c]
            q -= TAU / 24; e = np.array([math.cos(q), math.sin(q)]); quad(e * r * .70, e * r * .77, (0.001, r * .018)); quad(e * r * .77, e * r * .84, (r * .018, 0))
        if lod == 0:
            for k in (.585, .935): sweep(dark, [(r * k * math.cos(q), r * k * math.sin(q)) for q in a], [(0, .0262), (r * .008, .0262)], True)
    else: grid(m, [[(.022, r * k * math.cos(q), r * k * math.sin(q)) for q in np.arange(9) * TAU / 8] for k in (.62, .90)], (1, 0, 0), 1., False); m.t[-18:] = [tuple(.55 * c for c in face)] * 18          # the figures melt into a grey ring
    if time and lod < 2:
        H, M = time; o = .026 + r * .05
        for l, q, h in ((.50, (H % 12 + M / 60) / 12, .050), (.80, M / 60, .034)): q = PI / 2 - TAU * q; e = np.array([math.cos(q), math.sin(q)]); quad(-e * r * .16, e * r * l * .72, (r * h * .45, r * h), o); quad(e * r * l * .72, e * r * l, (r * h, 0), o)
        knob(dark, (o, 0, 0), (.02, r * .05, r * .05), 8, 4)
    m.join(dark)
    if hood:
        R = r + w * 1.9; t = np.linspace(.12, PI - .12, (15, 9, 5)[lod]); z = R * math.sin(.12); L = [(hood, z), *[(R * math.cos(q), R * math.sin(q)) for q in t], (-hood, z)]; sweep(m, L, sec('hood' if lod < 2 else 'fillet', w * .9, w * 1.3))
    return m
