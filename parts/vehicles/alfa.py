# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Alfa Pendular, CP series 4000, 6 cars: one end car and one middle car, used again along the train. Three levels. Measures, look, layout: ALFA.md
Frame of a car: +Y its front, z 0 on top of the rail, origin in the middle between its two joints. d: metres back from the front joint, or from the tip of the nose. Both sides are mirrored; lettering is put on each side by itself.
    uv run --with numpy --with pillow python parts/vehicles/tex_alfa.py      first, once
    python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/alfa.py -- [--quick] [--shots p10,p06]      builds, checks, writes out/alfa.glb (--quick: does not) and pictures into cache/alfa/new"""
import json, math, os, pathlib, sys, traceback
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, train as T, tex_alfa as X
from kit import lathe, quads, rbox, rrect, tube, unit
from surf import fillet, normal, resample, spline, inside

LEN = dict(end=27.65, mid=25.90, bar=25.90); CARS = ('end', 'mid', 'bar', 'mid', 'mid', 'end'); GAP = .15      # joint to joint; half of the gap between two bodies
PIVOTS = dict(end=(5.15, 24.15), mid=(3.45, 22.45), bar=(3.45, 22.45)); RADIUS, FLOOR, CAP = .445, 1.25, 3.2
FOOT, HEAD, HEM = .75, 2.946, .71; DOOR = (.55, 1.52); FRAME, RIM = (.47, 1.60), .40       # heights of the lime border and foot of the black frame; both along the car, end of the black rim, from the joint
WIN = dict(end=[7.10 + 2.05 * i for i in range(8)], mid=[5.60 + 2.05 * i for i in range(8)], bar=[5.60 + 2.05 * i for i in range(4, 8)])      # bar: car 3, no door and no windows in its front half
WIRE = 5.50
LOD = T.LOD; T.X = X; T.BASE = 2.70; T.FLOOR = FLOOR
Q = T.Q
Mesh = T.Mesh
box, rod, disc, moved, turned = T.box, T.rod, T.disc, T.moved, T.turned

# ---------- the skin: everything for x > 0, h = -d along the car, places and normals from the shape in tex_alfa
def flat_n(p, F): return normal(F, p, .004)
def lift(h, z, off=0.): z = np.asarray(z, float); return np.c_[X.SIDE(z) - .0 + off, np.broadcast_to(h, z.shape), z]
def side_n(z): t = (X.SIDE(np.asarray(z) + .01) - X.SIDE(np.asarray(z) - .01)) / .02; return unit(np.c_[np.ones(len(t)), 0 * t, -t])
def strip(M, z0, z1, a, b, reg, off=0.):
    """Piece of the side between two heights, d from a to b"""
    z = np.linspace(z0, z1, 2 if z1 - z0 < .15 else Q(6, 4, 2) if reg == 'low' else Q(4, 2, 2)); top = dict(low=X.Z_BAND, sill=X.Z_LOW, band=X.Z_LINE, up=X.Z_UP)[reg]; w = X.REG[reg][2]; k = math.ceil((b - a) / 13.4); e = np.linspace(a, b, k + 1)
    for u, v in zip(e, e[1:]): L = (v - u) * X.PX; o = T.RND.uniform(2, max(w - L - 2, 2.1)); r = (top - z) * X.PX; V = np.r_[lift(-u, z, off), lift(-v, z, off)]; n = len(z); M.add(V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], reg, np.r_[side_n(z), side_n(z)], np.r_[np.c_[np.full(n, o), r], np.c_[np.full(n, o + L), r]])
def hull(M, P, holes, mat, off=0., uv=None, face=1):
    """Sheet on the side cut from an outline and holes in (d, z)"""
    def at(q): return lift(-q[:, 0], q[:, 1], off)
    R = [np.asarray(P, float), *(np.asarray(h, float) for h in holes)]; A = np.concatenate(R); E, k = [], 0
    for r in R: E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]; k += len(r)
    c_ = kit.delaunay_2d_cdt([kit.Vector(q) for q in A], E, [], 0, 1e-7); t = np.array([[c_[3][i][0] for i in q] for q in c_[2]]); c = A[t].mean(1); ok = inside(R[0], c)
    for h in R[1:]: ok &= ~inside(h, c)
    t = t[ok][:, ::face]; M.add(at(A), t, mat, side_n(A[:, 1]) * face, None if uv is None else uv(A))
def rim(M, q, a, b, mat):
    """Edge of a hole between two depths, seen from inside the hole"""
    q = np.asarray(q); V = np.r_[lift(-q[:, 0], q[:, 1], a), lift(-q[:, 0], q[:, 1], b)]; k = len(q); m = q.mean(0); n = np.c_[np.zeros(k), q[:, 0] - m[0], m[1] - q[:, 1]]; n = unit(n); M.add(V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mat, np.r_[n, n])
def rect(a, b, z0, z1, r, n=5): return fillet([(a, z0), (b, z0), (b, z1), (a, z1)], r, Q(n, 3, 2))
def ladder(P, dz=.45): return np.vstack([np.c_[np.interp(np.arange(0, 1, 1 / max(1, math.ceil(np.linalg.norm(q - p) / dz))), [0, 1], [p[0], q[0]]), np.interp(np.arange(0, 1, 1 / max(1, math.ceil(np.linalg.norm(q - p) / dz))), [0, 1], [p[1], q[1]])] for p, q in zip(np.asarray(P, float), np.roll(np.asarray(P, float), -1, 0))])      # points along straight edges, so a tall sheet follows the bow of the side

def band(M, a, b, wins, inner=True):
    """Black band with its windows. Panes sit a finger deep in a dark rubber edge"""
    W, z = X.WINDOW, X; L = X.REG['band'][2]; o = T.RND.uniform(2, max(L - (b - a) * X.PX - 2, 2.1)) if (b - a) * X.PX < L - 4 else 2.; uv = lambda q: np.c_[(o + (q[:, 0] - a) * X.PX) % (L - 2), (X.Z_LINE - q[:, 1]) * X.PX]
    e = [a, *[w - .30 for w in wins], b] if wins else [a, b]
    if LOD[0] == 2: strip(M, X.Z_BAND, X.Z_LINE, a, b, 'band'); [hull(M, [(w, W['z0']), (w + W['w'], W['z0']), (w + W['w'], W['z1']), (w, W['z1'])], [], 'glass_far', .006, lambda q: np.c_[q[:, 0] * 0 + 50, q[:, 1] * 0 + 100]) for w in wins]; return
    for i, (u, v) in enumerate(zip(e, e[1:])):
        if v - u < .01: continue
        H = [rect(w, w + W['w'], W['z0'], W['z1'], W['r']) for w in wins if u < w < v]; o2 = T.RND.uniform(2, L - (v - u) * X.PX - 2); hull(M, ladder([(u, X.Z_BAND), (v, X.Z_BAND), (v, X.Z_LINE), (u, X.Z_LINE)], .36), H, 'band', 0, lambda q, u=u, o2=o2: np.c_[o2 + (q[:, 0] - u) * X.PX, (X.Z_LINE - q[:, 1]) * X.PX])
        for q in H:
            m = q.mean(0); g = m + (q - m) * (1 - .034 / np.abs(q - m).max(0)); rim(M, q, 0, -.012, 'seal'); [hull(M, q, [g], 'seal', e, None, k) for e, k in ((-.010, 1), (-.0112, -1))] if not LOD[0] else None; hull(M, q, [], 'train_glass', -.012)
            rim(M, q, -.012, -.10, 'lining')
    if inner: hull(M, ladder([(a, FLOOR), (b, FLOOR), (b, 2.98), (a, 2.98)], .6), [rect(w, w + W['w'], W['z0'], W['z1'], W['r']) for w in wins], 'lining', -.10, None, -1)
def door(M, a, s):
    """Plug door beside a joint. a: joint, s: +1 the car lies behind it, -1 before it. Black frame and leaf with the lime border hang below the sill (FOOT: lower edge of the lime), step box under it"""
    D = lambda v: a + s * v; u0, u1 = sorted((D(FRAME[0]), D(FRAME[1]))); d0, d1 = sorted((D(DOOR[0]), D(DOOR[1]))); z0, z1 = FOOT, HEAD; uv = lambda q: np.c_[(q[:, 0] - d0) / (d1 - d0) * 330, (z1 - q[:, 1]) / (z1 - z0) * 640]; w = rect((d0 + d1) / 2 - .21, (d0 + d1) / 2 + .21, 1.93, 2.49, .10)
    if LOD[0] == 2: hull(M, [(u0, HEM), (u1, HEM), (u1, 1.5), (u1, 3.05), (u0, 3.05), (u0, 1.5)], [], 'mask'); hull(M, [(d0, z0), (d1, z0), (d1, 1.5), (d1, z1), (d0, z1), (d0, 1.5)], [], 'door', .006, uv); hull(M, w, [], 'glass_far', .010, lambda q: q * 0 + 40)
    else:
        leaf = rect(d0, d1, z0, z1, .06); leaf = ladder(leaf, Q(.45, .5, 0)); hull(M, ladder(fillet([(u0 - .012, HEM), (u1 + .012, HEM), (u1 + .012, 3.05), (u0 - .012, 3.05)], np.array([0, 0, .07, .07]), Q(5, 3, 1)), .3), [leaf], 'mask', .003); rim(M, leaf, .003, -.016, 'gap'); hull(M, leaf, [w], 'door', -.014, uv); rim(M, w, -.014, -.030, 'seal'); hull(M, w, [], 'train_glass', -.028); rim(M, w, -.030, -.10, 'dark_in'); hull(M, w, [], 'dark_in', -.10)
    strip(M, 2.975, X.Z_UP, u0, u1, 'up'); r0, r1 = sorted((D(RIM), D(FRAME[0]))); [strip(M, *z, r0, r1, n) for n, *z in (('sill', X.Z_SILL, X.Z_LOW), ('low', X.Z_LOW, X.Z_BAND), ('band', X.Z_BAND, X.Z_LINE), ('up', X.Z_LINE, X.Z_UP))] if LOD[0] < 2 else None
    x = 1.39
    if LOD[0] == 2: M.add([(x, -u0, .31), (x, -u1, .31), (x, -u1, HEM), (x, -u0, HEM)], [(3, 2, 1, 0)], 'step', np.tile([1., 0, 0], (4, 1))); return
    box(M, (x - .30, x), (-u1, -u0), (.31, HEM + .005), 'guard', .012)
    for y, k in ((-u1 - .012, -1), (.012 - u0, 1)): q = [(1.2, y, HEM), (X.SIDE(HEM), y, HEM), (X.SIDE(.97), y, .97), (1.2, y, .97)]; M.add(q, [(0, 1, 2, 3)[::-k]], 'black', np.tile([0., k, 0], (4, 1)))      # closes the frame where it hangs free of the car
    if LOD[0]: return
    c = (d0 + d1) / 2; [box(M, (x - .01, x + .004), (-c + v - .06, -c + v + .06), (.475, .535), 'gap', 0) for v in (-.28, .28)]; box(M, (x - .01, x + .012), sorted((-D(1.60), -D(1.55))), (.47, .63), 'red', .004)      # two locks, red side light
    g = D(.435); rod(M, [(X.SIDE(z) + .030, -g, z) for z in (1.25, 1.55, 1.85)], .016, 'steel', 6); [box(M, (X.SIDE(z) - .01, X.SIDE(z) + .03), (-g - .012, -g + .012), (z - .012, z + .012), 'steel', 0) for z in (1.27, 1.83)]
    box(M, (X.SIDE(3.0) - .02, X.SIDE(3.0) + .012), (-d1, -d0), (3.0, 3.02), 'black', 0)
def roof(M, a, b, P=None):
    """From the shoulder to the middle of the roof, straight along the car. P: goes on from these points of the nose"""
    ring = P; x = np.r_[np.linspace(0, 1.0, Q(6, 4, 3)), Q([1.12, 1.2, 1.265, 1.30, 1.32], [1.14, 1.25, 1.31], [1.2])]; F = lambda p: X.section(p * (1, 0, 1) + (0, 20, 0)); P = T.hit(F, (0, 0, 2.4), np.c_[x, 0 * x, X.TOP(x) - 2.4]); P = np.r_[P, [(X.SIDE(X.Z_UP), 0, X.Z_UP)]] if ring is None else ring; N = normal(F, P); N[0] = 0, 0, 1; v = row(P)
    e = np.linspace(a, b, math.ceil((b - a) / 13.4) + 1); n = len(P)
    for u, w in zip(e, e[1:]): L = (w - u) * X.PX; o = T.RND.uniform(2, max(X.W - L - 2, 2.1)); M.add(np.r_[P + (0, -u, 0), P + (0, -w, 0)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'roof', np.r_[N, N], np.r_[np.c_[np.full(n, o), v], np.c_[np.full(n, o + L), v]])
def row(P): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.c_[(t := np.linspace(0, 1.4, 300)), X.TOP(t)], axis=0), axis=1))]; return np.minimum(np.interp(np.abs(P[:, 0]), t, s) + np.maximum(3.33 - P[:, 2], 0) * (np.abs(P[:, 0]) > 1.2), 1.52) / 1.53 * 296 + 2
def nose_uv(M, P, F, N):
    """Faces of the nose take the picture of the front (inside x 1.16) or of the side"""
    c = P[np.array(F)].mean(1); high = c[:, 2] > 3.43; fr = (np.abs(c[:, 0]) < 1.16) & (c[:, 1] < 3.21) & ~high
    for k, reg in ((fr, 'front'), (~fr & ~high, 'nose'), (high, 'roof')):
        if k.any(): uv = np.c_[X.along(P[:, 2]) * X.FRONT_PX, np.abs(P[:, 0]) * X.FRONT_PX] if reg == 'front' else np.c_[P[:, 1] * X.PX + 40, row(P)] if reg == 'roof' else np.c_[P[:, 1] * X.NOSE_PX, (X.NOSE_TOP - P[:, 2]) * X.NOSE_PX]; i, j = np.unique(np.array(F)[k], return_inverse=True); M.add(P[i] * (1, -1, 1), [tuple(q) for q in j.reshape(-1, np.array(F).shape[1])], reg, N[i] * (1, -1, 1), uv[i])
def nose(M):
    """Cap in front of d 3.2 as rays from a point inside, then the shoulder with the box behind the cab up to d 7.6. Row j0 runs along the edge of the roof"""
    na, ne = Q(38, 18, 7), Q(46, 22, 9); O = np.array([0, CAP, 1.9]); az = np.radians(np.linspace(0, 90, na)); foot = .72
    j0 = Q(30, 14, 6); rise = math.atan2(X.Z_UP - O[2], float(X.SIDE(X.Z_UP))); A, E = np.meshgrid(az, np.arange(ne), indexing='ij'); lo = np.full(na, -1.4); hi = np.zeros(na); ray = lambda a, e: np.c_[np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e)]
    for _ in range(34): m = (lo + hi) / 2; z = T.hit(X.body, O, ray(az, m), 6.)[:, 2]; lo, hi = np.where(z < foot, m, lo), np.where(z < foot, hi, m)
    up = lambda lo: np.where(E < j0, lo + (rise - lo) * E / j0, rise + (np.pi / 2 - rise) * (E - j0) / (ne - 1 - j0)); el = up(lo[:, None]); P = T.hit(X.body, O, ray(A.ravel(), el.ravel()), 6.); P[:, 0] = np.where(A.ravel() == 0, 0, P[:, 0]); P[E.ravel() == ne - 1] = P[ne - 1]; N = normal(X.body, P); N[A.ravel() == 0, 0] = 0; F = np.array([(i * ne + j, i * ne + j + 1, (i + 1) * ne + j + 1, (i + 1) * ne + j) for i in range(na - 1) for j in range(ne - 1)]); off = lambda a, b: np.abs(X.body((P[F[:, a]] + P[F[:, b]]) / 2)); F = np.where((off(0, 2) < off(1, 3))[:, None], F[:, [0, 1, 2, 0, 2, 3]], F[:, [0, 1, 3, 1, 2, 3]]).reshape(-1, 3); nose_uv(M, P, F, unit(N))      # each field is cut along the way that lies closer to the shape: the edge beside the windscreen runs across the net
    edge = P.reshape(na, ne, 3)[:, 0]; k = len(edge); inn = edge * (.93, 1, 1) + np.c_[np.zeros(k), np.minimum(.10, CAP - edge[:, 1]), np.zeros(k)]; M.add(np.r_[edge, inn] * (1, -1, 1), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'gap', np.tile([0, 0, -1.], (2 * k, 1)))
    end = P.reshape(na, ne, 3)[-1]; ds = np.r_[np.linspace(CAP, 5.4, Q(8, 5, 3)), np.linspace(5.4, 7.6, Q(7, 4, 2))[1:]]; el = el[-1]
    E = np.arange(ne); el = up(math.atan2(X.Z_SILL - O[2], float(X.SIDE(X.Z_SILL)))); G = np.stack([T.hit(X.body, (0, d, 1.9), np.c_[np.cos(el), 0 * el, np.sin(el)], 6.) if d > CAP else end for d in ds]); G[:, -1, 0] = 0; G[ds > 5.39, j0] = np.c_[np.full((ds > 5.39).sum(), X.SIDE(X.Z_UP)), ds[ds > 5.39], np.full((ds > 5.39).sum(), X.Z_UP)]; k = int(np.argmin(np.abs(ds - 5.4))); G[k, :j0, 0] = X.SIDE(G[k, :j0, 2]); f = lambda p: X.section(p); n = unit(normal(f, G.reshape(-1, 3))).reshape(G.shape); n[:, -1, 0] = 0; m = np.argmin(np.abs(ds - 5.4))
    FF = [(i * ne + j, i * ne + j + 1, (i + 1) * ne + j + 1, (i + 1) * ne + j) for i in range(m) for j in range(j0)]; nose_uv(M, G.reshape(-1, 3), FF, n.reshape(-1, 3))
    FF = [(i * ne + j, i * ne + j + 1, (i + 1) * ne + j + 1, (i + 1) * ne + j) for i in range(len(ds) - 1) for j in range(j0, ne - 1)]; p = G.reshape(-1, 3); M.add(p * (1, -1, 1), FF, 'roof', n.reshape(-1, 3) * (1, -1, 1), np.c_[p[:, 1] * X.PX + 40, row(p)])
    return G[-1, j0:][::-1] * (1, 0, 1)
def panes(M):
    """What lies on the front: lamps under their glass, wipers, mirror, handrails, apron"""
    front = lambda x, z, off=0.: (lambda p: p + normal(X.body, p) * off)(T.hit(X.body, np.c_[np.asarray(x, float), np.full(len(np.atleast_1d(x)), 3.0), np.asarray(z, float)], np.tile([0, -1., 0], (len(np.atleast_1d(x)), 1)), 4.)) * (1, -1, 1)
    q = fillet(np.array([(.405, 1.560), (.66, 1.585), (.84, 1.64), (.928, 1.71), (.90, 1.755), (.80, 1.775), (.435, 1.785)]), np.array([.02, .1, .1, .03, .05, .1, .02]), Q(5, 3, 2)); q = resample(np.vstack([q, q[:1]]), Q(.05, .12, .3))[:-1]; A = np.vstack([q, *( [[(x, z)] for x in (.5, .6, .7, .8) for z in (1.65, 1.71)] if LOD[0] < 2 else [])]); c = kit.delaunay_2d_cdt([kit.Vector(a) for a in A], [(i, (i + 1) % len(q)) for i in range(len(q))], [], 0, 1e-7); t = np.array([[c[3][i][0] for i in f] for f in c[2]]); t = t[inside(q, A[t].mean(1))]
    P = front(A[:, 0], A[:, 1], .004); M.add(P, t, 'lamp', normal(X.body, P * (1, -1, 1)) * (1, -1, 1), np.c_[(A[:, 0] - .39) * 600 + 6, (1.80 - A[:, 1]) * 700 + 4])
    if LOD[0] < 2:
        L = resample(np.vstack([q, q[:1]]), .06); k = len(L); a, b = front(L[:, 0], L[:, 1], .001), front(*((L - q.mean(0)) * .965 + q.mean(0)).T, .009); M.add(np.r_[a, b], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'seal', np.tile(unit([0, .8, .6]), (2 * k, 1)))
    # mirror at the driver's window
    P = fillet(np.array([(1.30, 2.11), (1.43, 2.00), (2.04, 2.16), (1.98, 2.54), (1.76, 2.56)]), .07, Q(4, 2, 1)); m = P.mean(0); T.loft(M, [np.c_[np.full(len(P), x), -(m + (P - m) * k)[:, 0], (m + (P - m) * k)[:, 1]] for x, k in Q([(1.26, .92), (1.32, 1), (1.42, 1), (1.47, .95), (1.49, .80)], [(1.26, .95), (1.40, 1), (1.48, .85)], [(1.26, 1), (1.47, .9)])][::-1], 'mask'); q = m + (P - m) * .84
    M.add(np.c_[np.full(len(q), 1.49 if LOD[0] == 0 else 1.475), -q[:, 0], q[:, 1]][::-1], [tuple(range(len(q)))], 'mask', np.tile([1., 0, 0], (len(q), 1))); M.add(np.c_[np.full(len(q), 1.27), -q[:, 0], q[:, 1]], [tuple(range(len(q)))], 'mask', np.tile([-1., 0, 0], (len(q), 1)))
    if LOD[0]: 
        if LOD[0] == 1: [rod(M, [(X.SIDE(z) + .02, -d, z) for z in (1.10, 2.36)], .015, 'steel', 4) for d in (3.36, 4.16)]
        return
    for d in (3.36, 4.16): rod(M, [(X.SIDE(z) + (.0 if i in (0, 5) else .035), -d, z) for i, z in enumerate((1.09, 1.12, 1.5, 1.9, 2.34, 2.37))], .014, 'steel', 7)
    box(M, (1.36, 1.425), (-4.16, -3.30), (2.955, 2.985), 'steel', .004)
def wipers(M):
    f = lambda x, z, off: ((lambda p: p + normal(X.body, p) * off)(T.hit(X.body, np.array([[x, 3.0, z]]), np.array([[0, -1., 0]]), 4.)) * (1, -1, 1))[0]
    for x in (-.40, .46):      # viewer's left is x > 0: the arms lean to the same side
        s = -1; a = f(s * x, 2.01, .035); m = f(s * (x + .33 if x < 0 else x - .16), 2.50, .045); M.put(lathe([(.045, 0), (.045, .03), (.02, .05), (0, .05)][::-1], 10, axis=2), 'black', at=f(s * x, 2.01, .0))
        for o in (-.018, .018): rod(M, [a + (o, 0, 0), m + (o, 0, 0)], .008, 'black', 5)
        rod(M, [f(s * (x + .33 - .17 if x < 0 else x - .10), 2.22, .022), m + (0, 0, .0), f(s * (x + .33 + .17 if x < 0 else x - .26), 2.76, .022)], .010, 'black', 5)
def apron(M):
    """Dark plough under the nose, set back"""
    zs = np.array(Q([.86, .74, .62, .50, .40, .34, .315], [.86, .62, .42, .315], [.96, .34])); K = Q(22, 12, 6); R = []
    for z in zs:
        w = 1.30 - .20 * ((.86 - z) / .55) ** 2; back = 2.95 - (.86 - z) * 1.1; F = lambda p: X.rmax(np.abs(p[..., 0]) - w + X.SLIM(np.clip(p[..., 1], 0, 6)) * .5, .34 + .28 * (.62 - z) * (z < .62) + .26 * p[..., 0] ** 2 - p[..., 1], .35); a = np.radians(np.linspace(0, 90, K)); P = T.hit(F, (0, back, z), np.c_[np.sin(a), -np.cos(a), 0 * a], 4.); P[0, 0] = 0; R.append(P)
    R = np.array(R); k = len(zs); M.add(R.reshape(-1, 3) * (1, -1, 1), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(k - 1) for j in range(K - 1)], 'apron'); lo = R[-1]; inn = lo * (.9, 1, 1) + np.c_[np.zeros(K), np.minimum(.12, lo[-1, 1] - lo[:, 1]), np.zeros(K)]; M.add(np.r_[lo, inn] * (1, -1, 1), [(i, i + 1, K + i + 1, K + i) for i in range(K - 1)], 'gap', np.tile([0, 0, -1.], (2 * K, 1)))
    e = R[:, -1]; M.add(np.r_[e, e * (0, 1, 1)] * (1, -1, 1), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'gap', np.tile([0, -1., 0], (2 * k, 1)))
def skirts(M, a, b):
    """Lids and grilles under the sill between the bogies, leaning inwards to the foot; ends cut at a slant"""
    n = max(1, round((b - a) / X.SKIRTS)); e = np.linspace(a, b, n + 1); P = [(1.395, .955), (1.375, .62), (1.27, .45)]; s = (0, .335, .535)
    for u, v in zip(e, e[1:]):
        t = lambda z, d, o: d + o * (.955 - z) * .55; V = [(x, -t(z, u, int(u == a)), z) for x, z in P] + [(x, -t(z, v, -int(v == b)), z) for x, z in P]; uv = [(2 + (-y - u) / (v - u) * 1714, 4 + s[i % 3] / .535 * 174) for i, (_, y, _) in enumerate(V)]; M.add(V, [(3, 4, 1, 0), (4, 5, 2, 1)], 'skirt', None, uv)
    for d, o, k in ((a, 1, 1), (b, -1, -1)): q = [(x, -(d + o * (.955 - z) * .55), z) for x, z in P] + [(0, -(d + o * (.955 - z) * .55), z) for x, z in P]; M.add(q, [(0, 1, 4, 3), (1, 2, 5, 4)], 'under', np.tile([0, k, 0.], (6, 1)))
    M.add([(x, -(d + o * .505 * .55), .45) for d, o in ((a, 1), (b, -1)) for x in (1.27, 0)], [(0, 1, 3, 2)], 'under', np.tile([0, 0, -1.], (4, 1)))
def tail(M, y, s):
    """End of a car behind the black rim: wall, folded gangway, hoses. Looks along s"""
    z = np.r_[.99, np.linspace(1.1, 3.25, 7)]; p = np.c_[X.SIDE(z), z]; x = np.array([1.30, 1.1, .8, .4, 0]); p = np.r_[p, np.c_[x, X.TOP(x)]]; P = np.r_[p, (p * (-1, 1))[::-1][1:]]; T.sheet(M, P, [], lambda q: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]], (0, s, 0), 'frame')
    n = Q(6, 2, 1); q = rrect(1.50, 2.30, .14, Q(4, 2, 2)); L = GAP + .001; rows = [(L * i / n, (i % 2) * -.04 if n > 1 else 0) for i in range(n + 1)]; R = [np.c_[q[:, 0] * (1 + e / .75), np.full(len(q), y + s * d), 2.28 + q[:, 1] * (1 + e / 1.15)] for d, e in rows]; T.loft(M, R if s < 0 else R[::-1], 'bellows'); M.add(R[-1], [tuple(range(len(q)))], 'gap', np.tile([0, s, 0.], (len(q), 1)))
    if LOD[0]: return
    box(M, (-.10, .10), sorted((y - s * .5, y + s * (GAP - .002))), (.90, 1.05), 'guard', .01)
    for x in (-1.12, -1.0, 1.0, 1.12): rod(M, spline([(x, y - s * .02, 2.9), (x * 1.02, y + s * .10, 2.4), (x, y + s * .11, 1.6), (x * .98, y - s * .02, 1.1)], 4), .022, 'hose', 6)
def seats(M, a, b):
    n = int((b - a) / .98)
    if LOD[0]: [box(M, (.36, 1.24), (-a - .98 * i - .62, -a - .98 * i - .50), (FLOOR, FLOOR + 1.15), 'shell' if i < n / 2 else 'cloth', 0) for i in range(n)]; return
    for i in range(n):
        d = a + .98 * i + .5; s = 1 if i < n / 2 else -1
        for x in (1.03, .57):
            R = np.array([[1, 0, 0], [0, 1, .20 * s], [0, -.20 * s, 1]]); M.put(rbox((.43, .11, .74), 0), 'shell', R=R, at=(x, -d - s * .22, FLOOR + .80)); M.put(rbox((.38, .05, .66), 0), 'cloth', R=R, at=(x, -d - s * .15, FLOOR + .80)); box(M, (x - .20, x + .20), (-d - .27, -d + .27), (FLOOR, FLOOR + .46), 'cloth', 0)
def room(M, a, b):
    """Inside, seen dimly through the panes: floor, ceiling with a line of light, racks, seats"""
    f = lambda x0, x1, z, k, mat: M.add([(x0, -a, z), (x1, -a, z), (x1, -b, z), (x0, -b, z)], [(0, 1, 2, 3)], mat, np.tile([0, 0, k], (4, 1)))
    f(0, 1.36, FLOOR, 1., 'floor'); f(0, .9, 3.10, -1., 'wall'); f(.52, .66, 3.09, -1., 'light'); M.add([(.9, -a, 3.10), (.9, -b, 3.10), (1.30, -b, 2.95), (1.30, -a, 2.95)], [(0, 1, 2, 3)], 'wall', np.tile(unit([-.35, 0, -1]), (4, 1)))
    for d, k in ((a, -1), (b, 1)): M.add([(0, -d, FLOOR), (1.36, -d, FLOOR), (1.30, -d, 2.95), (.9, -d, 3.10), (0, -d, 3.10)], [(0, 1, 2, 3, 4)[::k]], 'wall', np.tile([0, k, 0], (5, 1)))
    seats(M, a + .5, b - .5)
    if not LOD[0]: box(M, (.98, 1.29), (-b + .3, -a - .3), (2.62, 2.65), 'post', 0)
def roof_gear(M, kind):
    L = LEN[kind]; a = 7.7 if kind == 'end' else .6
    for x, w in ((.30, .05), (.52, .03), (-.34, .04)): box(M, (x - w, x + w), (-L + .7, -a), (3.52, 3.585), 'vent', 0)
    if LOD[0]: return
    for d, x in ((a + 1.3, .72), (a + 6.0, .72), (a + 10.6, .72), (L - 2.4, -.1)): M.put(lathe([(.16, -.06), (.16, .02), (.12, .06), (0, .075)][::-1], 14, axis=2), 'vent', at=(x, -d, float(X.TOP(abs(x)))))
    box(M, (-.55, .55), (-L + 1.1, -L + 2.0), (3.50, 3.64), 'frame', .03)      # flat hood near the rear end (photos 3, 8)
def body(kind):
    """One car about the middle between its joints"""
    M, S = Mesh(), Mesh(); L = LEN[kind]; W = WIN[kind]; end = kind == 'end'; a0, b0 = X.NOSE_END - .05 if end else RIM if kind == 'bar' else FRAME[1], L - FRAME[1]; doors = [(L, -1)] + [(0, 1)] * (kind == 'mid')
    for reg, z0, z1 in (('sill', X.Z_SILL, X.Z_LOW), ('low', X.Z_LOW, X.Z_BAND), ('up', X.Z_LINE, X.Z_UP)): strip(S, z0, z1, a0, b0, reg)
    if end: z = np.array([X.Z_BAND, 2.25, X.Z_LINE]); S.add(np.r_[lift(-a0, z), lift(-6., z)], [(i, i + 1, 4 + i, 3 + i) for i in range(2)], 'low', np.r_[side_n(z), side_n(z)], np.r_[np.c_[np.full(3, 900.), (z - 1.9) * 200 + 4], np.c_[np.full(3, 1080.), (z - 1.9) * 200 + 4]])      # silver behind the big sign
    band(S, 6. if end else a0, b0, W)
    for a, s in doors: door(S, a, s)
    for a, s in [(L, -1)] + [(0, 1)] * (not end): u0, u1 = sorted((a + s * GAP, a + s * (RIM if LOD[0] < 2 else FRAME[0]))); z = np.linspace(.98, X.Z_UP, Q(9, 5, 3)); n = len(z); S.add(np.r_[lift(-u0, z), lift(-u1, z)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'mask', np.r_[side_n(z), side_n(z)]); x = X.SIDE(.98); box(S, (x - .25, x - .01), (-u1, -u0), (.55, .985), 'black', 0) if LOD[0] < 2 else None
    if end: roof(S, 7.6, L - GAP, nose(S)); panes(S); apron(S)
    else: roof(S, GAP, L - GAP)
    skirts(S, *((7.28, 22.2) if end else (5.65, 20.25)))
    x = 1.41; d0 = 3.0 if end else GAP; S.add([(0, -d0, .965), (x, -d0, .965), (x, -L + GAP, .965), (0, -L + GAP, .965)], [(0, 1, 2, 3)], 'under', np.tile([0, 0, -1.], (4, 1)))
    if LOD[0] < 2: room(S, 5.5 if end else FRAME[1], b0)
    M.both(S); tail(M, -L + GAP, -1); roof_gear(M, kind) if LOD[0] < 2 else [box(M, (-1.1, 1.1), (-d - 1.75, -d + 1.75), (.12, .97), 'guard', 0) for d in PIVOTS[kind]]
    if not end: tail(M, -GAP, 1)
    elif LOD[0] == 0: wipers(M); rod(M, [(.10, -.36, .74), (.13, -.26, .66), (.16, -.22, .58)], .014, 'steel', 6)
    o = Mesh(); o.join(M, moved(0, L / 2)); return o
def bogie():
    """Bogie of the Cascais train with a base of 2.70, and what is seen here: dampers along the side, their brackets, steps of the axle boxes; wheels in place, nothing turns"""
    M = Mesh(); M.join(T.bogie(RADIUS)); real = LOD[0]; LOD[0] = real and 2; [M.join(T.wheelset(RADIUS), moved(0, e, RADIUS)) for e in (T.BASE / 2, -T.BASE / 2)]; [rod(M, [(-1.12, e, RADIUS), (1.12, e, RADIUS)], .08, 'guard') for e in (T.BASE / 2, -T.BASE / 2)] if real else None; LOD[0] = real      # far wheels already in the middle level: skirts and frames hide most of them
    if LOD[0]: return M
    for s in (1, -1):
        o = Mesh(); rod(o, [(1.30, .55, .46), (1.31, -.20, .62)], .070, 'guard', 10); rod(o, [(1.31, -.20, .62), (1.32, -.62, .72)], .038, 'arm_dark', 8); box(o, (1.18, 1.38), (-.72, -.52), (.62, .97), 'guard', .012); box(o, (1.10, 1.36), (.45, .62), (.38, .54), 'guard', .012); box(o, (1.20, 1.40), (-.75, .35), (.86, .95), 'guard', .01)
        for y in (.85, 1.02): box(o, (1.28, 1.32), (y - .03, y + .03), (.30, .86), 'guard', .005)
        [rod(o, [(1.30, .85, z), (1.30, 1.02, z)], .014, 'guard', 6) for z in (.34, .82)]; box(o, (1.05, 1.32), (.80, 1.07), (.80, .86), 'guard', 0)
        M.join(o, turned(s))
    return M

# ---------- roof of the two cars with a pantograph
def insulator(M, x, y, z0, z1, mat='insulator', r=.11): n = Q(5, 0, 0); p = [(.05, z1)] + [q for i in range(n) for z in [z1 - (z1 - z0) * (i + .5) / n] for q in ((.055, z + .02), (r, z - .005), (.055, z - .02))] + [(.06, z0)]; M.put(lathe(p if n else [(0, z1), (.08, z1), (.08, z0)], Q(12, 6, 4), axis=2), mat, at=(x, y, 0))
def current(up):
    """Single-arm pantograph and its gear (photos 3, 4), about the front joint of its car; up: raised to the wire, or folded"""
    M = Mesh(); y0 = -3.35; Z = 4.02; R = 3.50
    box(M, (-.95, .95), (-5.6, -.75), (3.42, 3.60), 'frame', .02)
    if LOD[0] == 2: box(M, (-.58, .58), (y0 - .95, y0 + .95), (3.60, Z + .08), 'frame', 0)
    else:
        for x in (-.55, .55):
            for y in (y0 - .75, y0 + .75): insulator(M, x, y, 3.58, Z)
        for x in (-.55, .55): box(M, (x - .04, x + .04), (y0 - .95, y0 + .95), (Z, Z + .08), 'frame', .006)
        for y in (y0 - .85, y0 + .6): box(M, (-.58, .58), (y - .05, y + .05), (Z, Z + .08), 'frame', .006)
    k = np.array([0, y0 - 1.05, 4.82]) if up else np.array([0, y0 - 1.05, Z + .18]); f = np.array([0, y0 + .57, Z + .06]); h = np.array([0, y0 + .75, WIRE - .07]) if up else np.array([0, y0 + .85, Z + .34]); rod(M, [f, k + (k - f) * .03], .050, 'frame', 8); rod(M, [f + (.04, -.06, 0), k + (.05, -.10, -.10)], .018, 'arm_dark', 5); [rod(M, [k + (s * .06, 0, .02), h + (s * .38, 0, -.03)], .022, 'frame', 6) for s in (-1, 1)]; rod(M, [k + (x, 0, 0) for x in Q((-.30, -.05, .05, .30), (-.30, .30), (-.30, .30))], .028, 'frame', 6)
    for a in (-.17, .17): rod(M, [h + (x, a, z) for x, z in ((-.82, -.20), (-.74, -.06), (-.60, 0), (.60, 0), (.74, -.06), (.82, -.20))], .016, 'copper', 6); box(M, (-.58, .58), (h[1] + a - .025, h[1] + a + .025), (h[2] + .008, h[2] + .045), 'carbon', .003)
    for x in (-.40, .40): rod(M, [h + (x, -.17, 0), h + (x, .17, 0)], .014, 'frame', 5)
    if LOD[0] == 2: return M
    insulator(M, 0, -1.65, 3.58, 4.02, 'insulator', .19); insulator(M, .50, -1.15, 3.58, 3.88); box(M, (.32, .68), (-1.32, -.98), (3.86, 4.12), 'frame', .03); insulator(M, -.45, -1.1, 3.58, 3.95); insulator(M, .35, -5.2, 3.58, 4.02); insulator(M, -.35, -5.2, 3.58, 3.95)
    if LOD[0]: return M
    for q in ([(.50, -1.15, 4.10), (.3, -1.4, 4.06), (0, -1.65, 4.04)], [(0, -1.65, 4.04), (.2, -2.0, 3.95), (.5, -2.5, 4.04)], [(.55, -4.3, 4.06), (.5, -4.8, 3.86), (.35, -5.2, 4.04)]): rod(M, spline(q, 6), .016, 'hose', 6)
    p = np.linspace((-.5, -2.35, 4.0), (-.62, -4.4, 3.62), 9); rod(M, [p[0], p[-1]], .022, 'insulator_red', 6); [M.put(lathe([(.02, -.012), (.075, 0), (.02, .012)][::-1], 10, axis=1), 'insulator_red', at=c) for c in p[1:-1]]
    for y in (-3.0, -4.6): rod(M, [(1.0, y - .32, 3.44), (1.0, y - .30, 3.56), (1.0, y + .30, 3.56), (1.0, y + .32, 3.44)], .020, 'arm_dark', 6)
    return M
def cooler():
    """Flat machine box on car 3 and the red cable along the roof (photo 9)"""
    M = Mesh(); box(M, (-.80, .80), (-11.4, -6.6), (3.45, 3.92), 'box', .05); box(M, (-.62, .62), (-18.5, -11.38), (3.48, 3.64), 'frame', .02)
    for s in (-1, 1): M.add([(s * .803, y, z) for y, z in ((-11.2, 3.62), (-7.4, 3.62), (-7.4, 3.86), (-11.2, 3.86))][::s], [(0, 1, 2, 3)], 'grille', np.tile([s, 0, 0.], (4, 1)))
    rod(M, [(.92, -5.4, 3.58), (.92, -25.3, 3.58)], .028, 'insulator_red', Q(6, 4, 3)); return M

# ---------- signs: laid on each side so that they read from left to right
def sign(M, d, z, w, h, s, mat, uv, off):
    """s: +1 the right side of the car (x > 0), where the viewer's left lies towards the rear; d, z: middle"""
    n = Q(3, 3, 2); zs = np.linspace(z + h / 2, z - h / 2, n); V, U = [], []
    for i, zz in enumerate(zs):
        for j in (0, 1): V.append((s * (float(X.SIDE(zz)) + off), -(d + s * (.5 - j) * w), zz)); U.append((uv[0] + (uv[2] - uv[0]) * j, uv[1] + (uv[3] - uv[1]) * i / (n - 1)))
    N = side_n(np.repeat(zs, 2)) * (s, 1, 1); M.add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], mat, N, U)
def bu(x0, y0, x1, y1): return x0 / 1024, 1 - y0 / 512, x1 / 1024, 1 - y1 / 512
PLACES = dict(end=(((23.80, 24.95),), ((23.80, 24.95),)), mid=(((2.45, 3.60), (21.95, 23.05)), ((4.75, 3.20), (21.95, 23.05))), bar=(((2.70, None), (23.30, 22.20)), ((2.70, None), (21.95, 23.05))))      # right side, left side: (railway's sign, big digit)
DIGITS = {1:[[[-.046,.605],[-.046,.0],[.056,.0],[.056,.713],[-.046,.713],[-.147,.639],[-.147,.53]]],2:[[[-.208,.0],[.198,.0],[.198,.102],[-.074,.102],[.155,.39],[.174,.418],[.192,.464],[.197,.536],[.189,.576],[.175,.613],[.153,.645],[.124,.673],[.073,.703],[.034,.715],[-.01,.719],[-.049,.715],[-.086,.704],[-.119,.686],[-.148,.661],[-.173,.63],[-.191,.595],[-.203,.556],[-.208,.514],[-.106,.514],[-.095,.557],[-.072,.589],[-.041,.61],[-.002,.616],[.04,.608],[.071,.586],[.09,.553],[.096,.512],[.092,.483],[.074,.45],[-.208,.096]]],3:[[[-.064,.322],[.012,.318],[.057,.293],[.071,.277],[.084,.246],[.089,.209],[.084,.173],[.071,.143],[.041,.114],[.013,.101],[-.019,.096],[-.048,.1],[-.08,.114],[-.103,.138],[-.125,.177],[-.227,.177],[-.201,.098],[-.18,.067],[-.14,.03],[-.094,.006],[-.043,-.005],[.02,-.002],[.061,.01],[.097,.028],[.144,.069],[.167,.103],[.182,.143],[.191,.212],[.181,.277],[.154,.327],[.107,.369],[.152,.409],[.172,.446],[.183,.505],[.175,.574],[.161,.609],[.127,.656],[.096,.683],[.04,.709],[-.003,.717],[-.046,.717],[-.082,.71],[-.115,.697],[-.145,.676],[-.184,.635],[-.216,.568],[-.223,.53],[-.121,.53],[-.111,.56],[-.09,.59],[-.055,.611],[-.023,.616],[.027,.605],[.064,.572],[.076,.545],[.081,.514],[.07,.465],[.044,.435],[.017,.42],[-.016,.413],[-.064,.413]]],4:[[[-.228,.106],[.069,.106],[.069,.0],[.171,.0],[.171,.106],[.228,.106],[.228,.202],[.171,.202],[.171,.407],[.069,.407],[.069,.202],[-.117,.202],[.124,.713],[.01,.713],[-.228,.202]]],5:[[[-.19,.327],[-.094,.327],[-.064,.366],[-.022,.384],[.027,.384],[.064,.368],[.079,.353],[.091,.328],[.101,.264],[.096,.172],[.087,.142],[.07,.119],[.048,.105],[.027,.098],[.001,.096],[-.037,.102],[-.079,.129],[-.101,.179],[-.203,.179],[-.193,.134],[-.177,.095],[-.142,.049],[-.097,.018],[-.047,.0],[.005,-.006],[.055,.001],[.108,.025],[.147,.056],[.184,.109],[.199,.167],[.201,.301],[.187,.378],[.167,.413],[.137,.447],[.103,.47],[.068,.482],[.03,.488],[-.011,.486],[-.055,.473],[-.094,.449],[-.094,.611],[.189,.611],[.189,.713],[-.19,.713]]],6:[[[.131,.72],[-.025,.413],[.012,.423],[.08,.42],[.125,.403],[.163,.372],[.192,.329],[.208,.279],[.212,.199],[.205,.156],[.189,.113],[.167,.074],[.137,.043],[.105,.02],[.066,.003],[.028,-.004],[-.025,-.006],[-.061,.0],[-.1,.016],[-.132,.038],[-.158,.064],[-.183,.106],[-.198,.149],[-.203,.188],[-.188,.284],[-.158,.366],[.016,.72]],[[.111,.198],[.108,.251],[.096,.287],[.067,.317],[.033,.331],[-.012,.335],[-.045,.323],[-.075,.295],[-.097,.25],[-.098,.192],[-.087,.148],[-.066,.121],[-.029,.103],[.028,.1],[.067,.116],[.097,.15]]]}      # outlines of the big numbers, metres from the middle of the foot, so no patch shows on the band
def digit(M, i, d, s, off):
    o = Mesh(); q = [ladder([(d - s * x, 1.897 + z) for x, z in c][::-s], .2) for c in DIGITS[i]]; hull(o, q[0], q[1:], 'silver', off); M.join(o, mirror=s < 0)
def marks(i, kind):
    M = Mesh(); e = Q(.0025, .006, .010)
    for s in (1, -1):
        for c, g in PLACES[kind][s < 0]:
            if g: digit(M, i, g, s, e) if LOD[0] < 2 else sign(M, g, 2.25, .54, .70, s, 'digits', (150 * (i - 1) + 1, 0, 150 * i - 1, 200), e)
            if g and LOD[0] < 2: sign(M, c, 2.02, .66, .07, s, 'words', (4, 9, 216, 51) if i < 3 else (224, 9, 436, 51), e)
        if LOD[0] == 0: sign(M, 10.5, 1.30, 1.10, .085, s, 'plate', (34, 3, 406, 37), e)
        if LOD[0] == 0 and kind == 'end': sign(M, 3.77, 2.20, .20, .15, s, 'one', (8, 1, 112, 89), e)
    if kind != 'bar': sign(M, 6.36 if kind == 'end' else 4.72, 2.20, .44, .60, 1, 'oval', (1, 1, 109, 145), e)
    if kind == 'end' and LOD[0] < 2: q = np.array([(-.60, 3.085), (-.93, 3.075), (-.93, 3.165), (-.60, 3.175)]); p = T.hit(X.body, np.c_[q[:, 0], np.full(4, 3.1), q[:, 1]], np.tile([0, -1., 0], (4, 1)), 4.); n = normal(X.body, p); M.add((p + n * .006) * (1, -1, 1), [(0, 1, 2, 3)], 'unit', n * (1, -1, 1), [(25, 86), (275, 86), (275, 4), (25, 4)])
    o = Mesh(); o.join(M, moved(0, LEN[kind] / 2)); return o
def brand(i, kind):
    M = Mesh(); e = Q(.003, .007, .012)
    for s in (1, -1):
        for c, g in PLACES[kind][s < 0]: sign(M, c, 2.28, .60, .48, s, 'train_brand', bu(12, 12, 392, 312), e)
        if kind == 'end': y = 250 * (s > 0); sign(M, 5.36, 2.25, 1.28, .74, s, 'train_brand', bu(561, y + 1, 969, y + 236), e); sign(M, 5.87, 1.70, 1.60, .125, s, 'train_brand', bu(12, 398, 548, 440) if s < 0 else bu(12, 458, 548, 500), e)
    if kind == 'end': q = np.array([(.17, 1.565), (-.17, 1.565), (-.17, 1.765), (.17, 1.765)]); p = T.hit(X.body, np.c_[q[:, 0], np.full(4, 3.1), q[:, 1]], np.tile([0, -1., 0], (4, 1)), 4.); n = normal(X.body, p); u = bu(12, 12, 392, 312); M.add((p + n * .006) * (1, -1, 1), [(0, 1, 2, 3)], 'train_brand', n * (1, -1, 1), [(u[0], u[3]), (u[2], u[3]), (u[2], u[1]), (u[0], u[1])])
    o = Mesh(); o.join(M, moved(0, LEN[kind] / 2)); return o

# ---------- one level of the whole train
def place():
    y, out = 0., []
    for k in CARS: out.append(y - LEN[k] / 2); y -= LEN[k]
    return out
def build(col, lod):
    LOD[0] = lod; kit.COARSE[0] = lod > 0; T.RND = np.random.default_rng(4008); up = kit.empty(f'train_LOD{lod}', col, (0, 0, 0)); have = {}
    def obj(make, key, name, at, parent):
        o = make().obj(name, col, at, parent, ground=None) if key not in have else kit.Mesh().obj(name, col, at, parent, share=have[key]); have.setdefault(key, o); return o
    signs = Mesh()
    for i, (kind, y) in enumerate(zip(CARS, place()), 1):
        L = LEN[kind]; car = kit.empty(f'car{i}_{lod}', col, (0, y, 0)); car.parent = up; car.rotation_euler[2] = math.pi * (i > 3); car['length'] = L; n = lambda q: f'{q}_{i}_{lod}'      # cars 4 to 6 stand the other way round
        if lod == 2:      # far away: one mesh for each car, one for all signs
            m = body(kind); m.join(marks(i, kind)); m.join(current(i == 3), moved(0, L / 2)) if i in (3, 4) else None; m.join(cooler(), moved(0, L / 2)) if i == 3 else None; m.obj(n('body'), col, (0, 0, 0), car, ground=None); signs.join(brand(i, kind), moved(0, y) @ turned(-1 if i > 3 else 1)); continue
        obj(lambda: body(kind), ('body', kind), n('body'), (0, 0, 0), car); obj(lambda: marks(i, kind), ('marks', i), n('marks'), (0, 0, 0), car); obj(lambda: brand(i, kind), ('brand', kind), n('brand_cp'), (0, 0, 0), car)
        for p, d in enumerate(PIVOTS[kind], 1): obj(bogie, 'bogie', f'bogie_{i}{p}_{lod}', (0, L / 2 - d, 0), car)
        if i in (3, 4): obj(lambda: current(i == 3), ('current', i), n('pantograph'), (0, L / 2, 0), car)
        if i == 3: obj(cooler, 'cooler', n('cooler'), (0, L / 2, 0), car)
    if lod == 2: signs.obj('brand_cp_2', col, (0, 0, 0), up, ground=None)
    return up

# ---------- materials, file, checks, pictures
def materials():
    m = kit.mat; s = m('train_skin', tex='alfa_c.webp', nrm='alfa_n.webp', orm='alfa_orm.webp', k=X.SLOPE); t = s.node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])      # red of the picture is the shade inside, only for the browser
    m('train_glass', (.010, .022, .022), .03, alpha=.72, two=True); m('train_brand', tex='alfa_brand_c.webp', rough=.28, clip=True)
MOST, CALLS = (159000, 34500, 3130), (76, 76, 8)      # not above the Cascais train
def check(col, lod):
    from types import SimpleNamespace as Part
    bpy.context.view_layer.update(); me = {o.name: o for o in col.objects if o.type == 'MESH'}; at = lambda n: np.array([me[n].matrix_world @ v.co for v in me[n].data.vertices]); tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in me.items()}; bad = []; ok = lambda c, t: c or bad.append(t); V = np.concatenate([at(n) for n in me]); calls = sum(len(o.data.materials) for o in me.values())
    print(f'LEVEL {lod} box', V.min(0).round(3), V.max(0).round(3), 'TRIANGLES', sum(tri.values()), 'DRAW CALLS', calls, {n: t for n, t in tri.items() if '_1_' in n or '_2_' in n or '_3_' in n or n[:7] == 'bogie_1'}); ok(sum(tri.values()) <= MOST[lod], f'{sum(tri.values())} triangles'); ok(calls <= CALLS[lod], f'{calls} draw calls')
    ok(abs(V[:, 1].max()) < (.03, .03, .08)[lod] and abs(V[:, 1].min() + 158.9) < (.03, .03, .08)[lod], f'length {V[:, 1].max():.3f} to {V[:, 1].min():.3f}'); B = at(f'body_2_{lod}'); z = B[:, 2]; w = np.abs(B[(z > 1.1) & (z < 1.9)][:, 0]).max(); ok(1.45 < w < 1.52, f'half width {w:.3f}'); ok(z.min() > .25 or lod == 2, f'body hangs to {z.min():.3f}')
    ok(not [n for n, o in me.items() if (n[:5] == 'brand') != any(m.name == 'train_brand' for m in o.data.materials)], 'brand picture outside brand_*'); ok({m.name for o in me.values() for m in o.data.materials} <= {'train_skin', 'train_glass', 'train_brand'}, 'unknown material')
    if lod < 2: q = at(f'bogie_11_{lod}'); r = q[np.abs(np.abs(q[:, 0]) - .915) < .03]; ok(abs(r[:, 2].min()) < .008, f'wheels stand at {r[:, 2].min():.4f}')
    for i in (1, 2, 3):
        c = Part(name=f'car {i} level {lod}', objects=[o for o in me.values() if o.name.split('_')[-2][0] == str(i) and o.name[:5] != 'brand']); l = kit.loose(c, (.012, .02, .04)[lod]); print('LOOSE', c.name, *l, sep='\n  '); ok(not l, f'{len(l)} loose pieces in car {i}')
        if lod == 2 or i == 3: continue      # below: 24 eyes, the next one would stand inside the long car
        try: print('FACING', *kit.facing(c, views=24, rays=10000), sep='\n  ')
        except AssertionError as x: bad.append(str(x))
    assert not bad, f'level {lod}\n' + '\n'.join(bad)
def write():
    f = HERE / 'out/alfa.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); kit.pack(f); print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 4.2e6
SHOTS = dict(      # eye, target, width of the view in degrees, level; train along -Y from 0, platform .70 over the rail (.46 in the picture platform) on its left (viewer's right) and right side
    p10=None, p06=None, p08=None, platform=((4.3, -26.0, 2.08), (1.4, -28.55, 1.62), 62, 0), side=((5.6, -36.5, 2.30), (1.4, -36.5, 2.15), 74, 0), along=((2.7, -14, 2.30), (1.75, -60, 2.2), 62, 0), door=((3.5, -27.0, 2.30), (1.4, -28.1, 2.0), 66, 0), front=((1.2, 7.5, 2.3), (0, 0, 2.1), 42, 0), middle=((12, 34, 2.3), (0, -10, 2.4), 24, 1), far=((22, 95, 2.3), (0, -20, 2.6), 14, 2), joint=((-8.2, -32.5, 2.2), (-1.4, -30.6, 2.35), 62, 0), panto=((7.5, -50, 2.3), (0, -57, 4.4), 50, 0), roof=((9, 9, 9), (0, -9, 3.2), 50, 0), low=((3.6, -3.6, 1.5), (1.2, -6.2, 1.1), 70, 0))
def shots(names, C):
    """Light and colours of tools/render.py; a plain station: ballast, two rails, platforms, a thin roof"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = 96; s.cycles.time_limit = 45; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 24; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; sky = t.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; e = math.radians(48); sky.sun_elevation = e; bg.inputs[1].default_value = .06; g = t.nodes.new('ShaderNodeRGBToBW'); mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; t.links.new(sky.outputs[0], g.inputs[0]); t.links.new(sky.outputs[0], mix.inputs[6]); t.links.new(g.outputs[0], mix.inputs[7]); t.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); s.collection.objects.link(sun); stage = bpy.data.collections.new('stage'); s.collection.children.link(stage)
    def slab(n, c, x, y, z, rough=.85):
        m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i[0].default_value = (*c, 1); i['Roughness'].default_value = rough; q, f, _ = rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), 0, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)); d = bpy.data.meshes.new(n); d.from_pydata(q.tolist(), [], f); d.materials.append(m); o = bpy.data.objects.new(n, d); stage.objects.link(o); return o
    kit.COARSE[0] = False; slab('ground', (.24, .21, .18), (-200, 200), (-400, 200), (-.6, -.30)); slab('track', (.20, .17, .14), (-2.2, 2.2), (-400, 200), (-.3, -.17)); [slab('rail', (.22, .16, .12), (k * .868 - .035, k * .868 + .035), (-400, 200), (-.17, 0), .45) for k in (1, -1, 5.2, 7.2)]; [slab('sleeper', (.30, .28, .25), (-1.3, 1.3), (y - .13, y + .13), (-.19, -.155)) for y in np.arange(-30, 14, .6)]
    far = slab('platform', (.30, .285, .26), (-9, -1.70), (-190, 1.5), (-.3, .70)); near = [slab('platform', (.30, .285, .26), (1.68, 9), (-190, 8), (-.3, .70)), slab('edge', (.50, .48, .44), (1.66, 2.05), (-190, 8), (.66, .705)), slab('line', (.62, .42, .03), (2.05, 2.17), (-190, 8), (.69, .704))]; slab('house', (.55, .50, .42), (-30, -16), (-190, 0), (0, 12)); cams = json.load(open(HERE / 'alfa_cams.json'))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; out = HERE / 'cache/alfa/new'; out.mkdir(parents=True, exist_ok=True); cam.data.clip_end = 900
    for n in names:
        ph = n in ('p10', 'p06', 'p08'); s.render.resolution_x, s.render.resolution_y = (1280, 853) if n == 'p08' else (1280, 960) if ph else (1280, 800); far.hide_render = n in ('p10', 'p08', 'joint'); [setattr(o, 'location', (0, 0, -.24 * (n == 'platform'))) for o in near]; az = dict(p10=210, p06=235, joint=250, p08=250).get(n, 60); sun.rotation_euler = (math.pi / 2 - e, 0, math.radians(az)); sky.sun_rotation = math.radians(180 - az)
        if ph: x, d, z, yaw, tilt, roll, f = cams[str(int(n[1:]))]; cam.location = (-x, -d - .55, z); lod = 0; cam.data.angle = 2 * math.atan(.96 / f); look = kit.Vector((-math.sin(yaw) * math.cos(tilt), -math.cos(yaw) * math.cos(tilt), math.sin(tilt))); cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
        else: eye, to, wide, lod = SHOTS[n]; cam.location = eye; cam.data.angle = math.radians(wide); cam.rotation_euler = (kit.Vector(to) - kit.Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        [setattr(c, 'hide_render', i != lod) for i, c in enumerate(C)]; s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', n)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; materials(); C, wrong = [], []
    def go(f, *x):      # one fault does not cost the rest of a run that waited for its turn
        try: f(*x)
        except Exception as e: traceback.print_exc(); wrong.append(f'{f.__name__}: {e}')
    for lod in range(3): c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); C.append(c); go(build, c, lod); go(check, c, lod)
    if '--quick' not in a: go(write)
    if '--shots' in a: go(shots, a[a.index('--shots') + 1].split(','), C)
    assert not wrong, '\n'.join(wrong)
