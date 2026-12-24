# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Intercidades as it stands in Santa Apolónia: CP's red electric engine 5611 with five Corail coaches, two of 1st class (violet) and three of 2nd (green). One coach model, used five times. Three levels. Measures, look, layout: INTERCIDADES.md
Frame of a car: +Y its front, x > 0 its right side, h along it from its middle, z 0 on top of the rail. A side is built for x > 0 and turned round for the other one, so lettering is never mirrored; the real engine is alike in the same way.
    uv run --with numpy --with pillow python parts/vehicles/tex_engine5600.py      first, once
    python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/engine5600.py -- [--quick] [--shots p02,p06]      builds, checks, writes out/intercidades.glb (--quick: does not) and pictures into cache/engine5600/new"""
import json, math, pathlib, sys, traceback
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, train as T, alfa as A, tex_engine5600 as X
from kit import lathe, quads, rbox, rrect, tube, unit
from surf import fillet, normal, spline
T.X = X; T.BASE = 2.56; T.FLOOR = A.FLOOR = 1.25; A.RADIUS = .46      # after alfa, which sets its own
WIRE = 5.50; OUT = HERE / 'out/intercidades.glb'; NEW = HERE / 'cache/engine5600/new'
LEN = dict(engine=20.44, coach=26.40); CARS = ('engine', 'first', 'first', 'second', 'second', 'second'); PIVOT = dict(engine=5.25, coach=9.20); RADIUS = .625      # over the buffers; wheels of the engine
LOD, Q, Mesh = T.LOD, T.Q, T.Mesh; box, rod, disc, moved, turned, run, wall, sheet, loft = T.box, T.rod, T.disc, T.moved, T.turned, T.run, T.wall, T.sheet, T.loft
MIRROR = np.diag([1., -1, 1, 1])
def ends(M, o): M.join(o); M.join(o, turned(-1), mirror=True)      # the same at the other end of this side (h -> -h)
def flat(M, q, mat, n, uv=None): M.add(q, [tuple(range(len(q)))], mat, np.tile(np.array(n, float), (len(q), 1)), uv)

# ================================================= the engine
VENTS = [(-6.42, -5.23), (-5.08, -3.92), (-3.76, -2.60), (-2.45, -1.34), (-1.19, -.05), (.08, 1.23), (1.38, 3.80), (3.95, 5.10), (5.23, 6.32)]; WIDE = 6      # panels in the slope, the wide one has louvres
def sec(z): z = np.atleast_1d(np.asarray(z, float)); return T.hit(X.section, np.c_[0 * z, 0 * z, z], np.tile([1., 0, 0], (len(z), 1)))[:, 0]
def strip(M, P, a, b, reg, v):
    """Piece of the straight body between a and b, P: (x, z) going up; its place in the picture is exact along the car"""
    P = np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]]; N = normal(X.section, P); n = len(P); w = X.REG[reg][2]; u = lambda h: (h + X.H_RED) / 2 / X.H_RED * (w - 4) + 2
    M.add(np.r_[P + (0, a, 0), P + (0, b, 0)], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], reg, np.r_[N, N], np.r_[np.c_[np.full(n, u(a)), v], np.c_[np.full(n, u(b)), v]])
def crown(n): x = np.linspace(1.10, 0, n); t = X.section; z = T.hit(t, np.tile([0, 0, 3.0], (n, 1)), np.c_[x, 0 * x, np.full(n, .98)]); z[-1, 0] = 0; return z[z[:, 2] > 3.79][:, [0, 2]]
def side(M):
    """Between the cabs: thin silver side, sloping panels, edge of the roof, dark sole"""
    a = X.H_RED; z = np.array(Q([X.Z_RED, 2.0, 2.6, 3.1, 3.255, 3.28, 3.30, 3.32, 3.345], [X.Z_RED, 2.4, 3.26, 3.30, 3.345], [X.Z_RED, 3.30])); strip(M, np.c_[sec(z), z], -a, a, 'flank', np.clip((X.Z_EDGE - z) / (X.Z_EDGE - X.Z_RED) * 300, 2, 298))
    z0, z1 = (3.345, 3.79) if LOD[0] < 2 else (3.30, 3.79); n = unit([.5, 0, .30]); at = lambda q, d=0.: np.c_[sec(q[:, 1]), q[:, 0], q[:, 1]] + n * d; P = lambda u, v: np.array([(u, 3.375), (v, 3.375), (v, 3.765), (u, 3.765)]); H = [P(*p) for p in VENTS]
    if LOD[0] == 2: sheet(M, [(-a, z0), (a, z0), (a, z1), (-a, z1)], [], at, n, 'silver')
    else: sheet(M, [(-a, z0), (a, z0), (a, z1), (-a, z1)], H, at, n, 'silver')
    for i, q in enumerate(H):
        reg = 'louvre' if i == WIDE else 'vent'; w, h = X.REG[reg][2:]; d = Q(-.028, -.028, .006); sheet(M, q, [], lambda p: at(p, d), n, reg, lambda p, q=q: np.c_[(p[:, 0] - q[0, 0]) / (q[1, 0] - q[0, 0]) * w, (3.765 - p[:, 1]) / .39 * h])
        if LOD[0] < 2: loft(M, [at(q), at(q, d)], 'dark')
    c = np.r_[[(sec(3.79)[0], 3.79)], crown(Q(8, 5, 2))]; strip(M, c, -a, a, 'eroof', np.linspace(126, 4, len(c)))
    b = 9.24; low = [(-b, .845), (-8.58, .845), (-7.62, .985), (-7.0, 1.055), (7.0, 1.055), (7.62, .985), (8.58, .845), (b, .845)]; uv = lambda q: np.c_[(q[:, 0] + 9.25) / 18.5 * X.W, (X.Z_RED + .005 - q[:, 1]) * 300]; x = 1.479
    top = [(b, 1.485), (-b, 1.485)]; steps = [T.rect(*sorted((s * 7.09, s * 7.58)), 1.195, 1.350, .015) for s in (-1, 1)]; oval = lambda h, zc, r, k=16: np.array([(h + r * .78 * math.cos(t), zc + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]); O = [oval(s * 8.50, 1.105, .115) for s in (-1, 1)] + [oval(s * 2.28, 1.345, .095) for s in (-1, 1)]; holes = Q(steps + O, steps, [])
    wall(M, low + top, holes, x, 'esole', uv); L = np.array(low); k = len(L); M.add(np.r_[np.c_[np.full(k, x), L], np.c_[np.full(k, x - .25), L]], [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)], 'under'); [flat(M, [(x, s * b, .845), (x, s * b, 1.485), (1.0, s * b, 1.485), (1.0, s * b, .845)][::s], 'dark', (0, s, 0)) for s in (-1, 1)]
    for q in holes: T.rim(M, [(q, x), (q, x - .10)], 'black'); wall(M, q, [], x - .10, 'black')
    if LOD[0]: return
    for s in (-1, 1): box(M, (x - .10, x - .005), sorted((s * 7.09, s * 7.58)), (1.195, 1.215), 'plate', 0)
    for h, zc, r in ((8.50, 1.105, .115), (-8.50, 1.105, .115), (2.28, 1.345, .095), (-2.28, 1.345, .095)): rod(M, [(x - .1, h, zc + r * .6), (x - .03, h, zc + r * .5), (x - .03, h, zc - r * .5), (x - .1, h, zc - r * .6)], .016, 'steel', 6)
    M.add([(x + .001, -X.H_RED, X.Z_RED + .003), (x + .001, X.H_RED, X.Z_RED + .003), (1.45, X.H_RED, X.Z_RED + .012), (1.45, -X.H_RED, X.Z_RED + .012)], [(0, 1, 2, 3)], 'dark', np.tile(unit([.4, 0, 1.]), (4, 1)))
H0 = 8.2
def cab():
    """Red end for x > 0, h > 0: rows by height, one of them right on the edge of the front, columns from the middle round the corner to the side"""
    M = Mesh(); zs = np.array(Q([1.405, 1.47, 1.6, 1.8, 1.95, 2.015, 2.029, 2.035, 2.041, 2.06, 2.2, 2.4, 2.6, 2.8, 3.0, 3.15, 3.24, 3.27, 3.285, 3.30, 3.315, 3.345, 3.45, 3.6, 3.72, 3.80], [1.405, 1.7, 2.02, 2.035, 2.05, 2.4, 2.8, 3.15, 3.27, 3.30, 3.34, 3.6, 3.80], [1.405, 2.035, 3.0, 3.30, 3.80])); nf, nc, ns = Q((9, 13, 5), (6, 7, 3), (2, 3, 2)); nz = len(zs); R = []
    for z in zs:
        s = sec(z)[0]; ac = math.atan2(s, float(X.FRONT(z)) - .096 * s * s - H0); a = np.r_[np.linspace(0, .80, nf) * ac, np.linspace(.80, 1.22, nc)[1:] * ac, np.linspace(1.22 * ac, math.pi / 2, ns)[1:]]; p = T.hit(X.body, (0, H0, z), np.c_[np.sin(a), np.cos(a), 0 * a], 4.); p[0, 0] = 0; R.append(np.r_[p, [(s, 7.27, z), (s, X.H_RED, z)]])
    R = np.array(R); nk = R.shape[1]; split = nf - 1 + (nc - 1) // 2; N = normal(X.body, R.reshape(-1, 3)).reshape(R.shape); N[:, 0, 0] = 0
    def uv(p, reg):
        if reg == 'front': return np.c_[X.along(p[:, 2]) * X.FRONT_PX, np.abs(p[:, 0]) * X.FRONT_PX]
        if reg == 'cab': return np.c_[(p[:, 1] - X.CAB[0]) * X.REG['cab'][2] / (X.CAB[1] - X.CAB[0]), (X.CAB[2] - p[:, 2]) * X.PX]
        if reg == 'slope': return np.c_[(p[:, 1] - X.SLOPE_H[0]) / (X.SLOPE_H[1] - X.SLOPE_H[0]) * X.REG['slope'][2], 64 + (3.80 - p[:, 2]) / .50 * 122]
    j0 = int(np.argmin(np.abs(zs - 3.30))); idx = lambda i, j: i * nk + j; V, Nn = R.reshape(-1, 3), N.reshape(-1, 3)
    for reg, I, J in (('front', range(nz - 1), range(split)), ('cab', range(j0), range(split, nk - 1)), ('slope', range(j0, nz - 1), range(split, nk - 1))):
        F = np.array([(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in I for j in J]); u, k = np.unique(F, return_inverse=True); M.add(V[u], [tuple(q) for q in k.reshape(-1, 4)], reg, Nn[u], uv(V[u], reg))
    # roof: from the uppermost row inwards to a line in the middle
    top = R[-1]; w = np.clip((top[:, 1] - H0) / (top[0, 1] - H0), None, 1); C = np.c_[0 * w, np.where(w > 0, H0 + (top[0, 1] - .55 - H0) * w, top[:, 1])]; t = np.array(Q([0, .06, .13, .22, .4, .7, 1], [0, .12, .3, 1], [0, .25, 1])); P = [top]
    for k in t[1:]: q = top[:, :2] * (1 - k) + C * k; p = T.hit(X.body, np.c_[q, np.full(nk, 3.0)], np.tile([0, 0, 1.], (nk, 1))); P.append(p)
    P = np.array(P); N = normal(X.body, P.reshape(-1, 3)); m = len(t); N[P.reshape(-1, 3)[:, 0] < 1e-6, 0] = 0; V = P.reshape(-1, 3); g = lambda p, reg, i: np.c_[np.clip((p[:, 1] - X.SLOPE_H[0]) / (X.SLOPE_H[1] - X.SLOPE_H[0]) * X.REG['slope'][2], 4, 1036), 64 - 60 * t[i]] if reg == 'slope' else np.c_[(p[:, 1] + X.H_RED) * 300 % 3900, 4 + p[:, 0] * 110]
    for reg, J in (('slope', range(nk - 2)), ('eroof', range(nk - 2, nk - 1))): F = np.array([(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in range(m - 1) for j in J]); u, k = np.unique(F, return_inverse=True); M.add(V[u], [tuple(q) for q in k.reshape(-1, 4)], reg, N[u], g(V[u], reg, u // nk))
    e = R[0]; inn = e * (.9, 1, 1) - np.c_[0 * e[:, 0], np.where(e[:, 1] > H0, .12, 0), 0 * e[:, 0]]; M.add(np.r_[e, inn], [(i, i + 1, nk + i + 1, nk + i) for i in range(nk - 1)], 'gap', np.tile([0, 0, -1.], (2 * nk, 1)))      # lower edge
    return M
def rails(M):
    """What stands on the side of a cab: handrails by the door, handles, frame of the window, gutter over them"""
    if LOD[0] == 2: return
    x = lambda z: float(X.SX(z))
    for h in (6.885, 7.835):
        for d in Q((-.028, .028), (0,)): rod(M, [(x(1.5) + .004, h + d, 1.235), (x(1.5) + .004, h + d, 1.485)], .013, 'dark', 6); rod(M, [(x(1.5) + .004, h + d, 1.48), (x(2.76) + .004, h + d, 2.76)], .013, 'red', 6)
    if LOD[0]: return
    for z in (1.90, 2.40): rod(M, [(x(z) - .004, 7.555, z), (x(z) + .012, 7.58, z), (x(z) + .012, 7.70, z), (x(z) - .004, 7.715, z)], .012, 'steel', 6)
    q = fillet(X.WINDOW, np.array([.10, .08, .10, .10]), 6); m = q.mean(0); q = m + (q - m) * 1.10; M.put(tube(np.c_[[x(z) for z in q[:, 1]], q], .012, 6, closed=True), 'red'); rod(M, [(sec(3.29)[0] + .004, 6.66, 3.292), (sec(3.29)[0] + .004, 8.20, 3.292)], .008, 'dark', 5)
def skirt(M):
    """Dark apron under the cab: from the wheel along the sole, round the corner to the plough in front"""
    A_ = np.array([(1.462, 7.62, .985), (1.462, 8.10, .915), (1.462, 8.58, .845), (1.462, 9.00, .845), (1.45, 9.20, .845), (1.38, 9.36, .845), (1.20, 9.46, .845), (.80, 9.52, .845), (.40, 9.55, .845), (0, 9.56, .845)]); B = np.array([(1.33, 7.98, .52), (1.30, 8.24, .40), (1.27, 8.60, .33), (1.24, 9.00, .27), (1.20, 9.18, .24), (1.10, 9.32, .22), (.92, 9.42, .21), (.65, 9.48, .205), (.33, 9.51, .20), (0, 9.52, .20)]); t = Q((0, .25, .5, .75, 1), (0, .5, 1), (0, 1))
    if LOD[0] == 2: A_, B = A_[[0, 2, 4, 6, 9]], B[[0, 2, 4, 6, 9]]
    n = len(A_); out = unit(np.c_[A_[:, 0], np.where(A_[:, 1] > 9, (A_[:, 1] - 9) * 2.5, 0), 0 * A_[:, 0]]); G = [A_ * (1 - k) + B * k + out * .07 * math.sin(math.pi * k) for k in t]; V = np.concatenate(G); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(t) - 1) for j in range(n - 1)]; M.add(V, F, 'box')
    inn = B * (.92, 1, 1) - (0, .1, 0); M.add(np.r_[B, inn], [(j, j + n, j + n + 1, j + 1) for j in range(n - 1)], 'gap', np.tile([0, 0, -1.], (2 * n, 1))); e = np.array([g[0] for g in G]); k = len(e); M.add(np.r_[e, e * (0, 1, 1)], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'under', np.tile([0, -1., 0], (2 * k, 1)))
def bay(M):
    """Long box under the middle of the engine, between the bogies"""
    a, b = 2.42, 2.95; P = [(1.445, 1.06, a), (1.445, .84, a), (1.36, .50, a + .12), (1.22, .34, b - .1)]; V = [(x, s * h, z) for s in (-1, 1) for x, z, h in P]; M.add(V, [(i + 1, 5 + i, 4 + i, i) for i in range(3)], 'box')
    for s in (-1, 1): q = [(x, s * h, z) for x, z, h in P] + [(0, s * h, z) for x, z, h in P[::-1]]; M.add(q, [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], 'under', np.tile([0, s * .9, -.3], (8, 1)))
    flat(M, [(0, -b + .1, .34), (1.22, -b + .1, .34), (1.22, b - .1, .34), (0, b - .1, .34)], 'under', (0, 0, -1)); k = [(0, -9.2, 1.06), (1.40, -9.2, 1.06), (1.40, 9.2, 1.06), (0, 9.2, 1.06)]; flat(M, k, 'under', (0, 0, -1))
    if not LOD[0]: [box(M, (1.44, 1.449), (h - .004, h + .004), (.85, 1.05), 'gap', 0) for h in (-1.1, 0, 1.1)]
def face(x, z, off=0.):
    """Points on the front, and how it lies there"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); p = T.hit(X.body, np.c_[np.abs(x.ravel()), np.full(x.size, H0), z.ravel()], np.tile([0, 1., 0], (x.size, 1))); p[:, 0] = x.ravel(); n = normal(X.body, p); return p + n * off, n
def patch(M, x0, x1, z0, z1, reg, off, uv, mat=None):
    """Picture on the front: x0 on the viewer's left (larger x), uv: left, top, right, bottom in pixels"""
    k = Q(5, 3, 2); x = np.linspace(x0, x1, k); p, n = face(np.r_[x, x], np.r_[np.full(k, z1), np.full(k, z0)], off); u = np.linspace(uv[0], uv[2], k); M.add(p, [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)], reg, n, np.r_[np.c_[u, np.full(k, uv[1])], np.c_[u, np.full(k, uv[3])]])
def coil(M, x, y, z0, z1, r, n, mat='spring', w=.018):
    if LOD[0]: M.put(lathe([(r, z0), (r, z1)][::-1], Q(8, 7, 5), axis=2), 'axle', at=(x, y, 0)); return
    t = np.linspace(0, 2 * math.pi * n, n * 7 + 1); M.put(tube(np.c_[x + r * np.cos(t), y + r * np.sin(t), np.linspace(z0, z1, len(t))], w, 4), mat); M.put(lathe([(r * .55, z0), (r * .55, z1)][::-1], 8, axis=2), 'gap', at=(x, y, 0))
def buffer(M, x, y, z, stem, r, wide=0):
    """Round plate, or a wide one with rounded corners, its face at y"""
    e = Q(20, 10, 6); M.put(lathe([(0, 0), (r * .6, -.008), (r * .93, -.026), (r, -.040), (r, -.058), (.10, -.075), (.10, -stem * .55), (.125, -stem * .55), (.125, -stem)] if not wide else [(.10, -.05), (.10, -stem * .5), (.13, -stem * .5), (.13, -stem)], e, axis=1), 'box', at=(x, y, z))
    if wide: q = np.array(rrect(wide, r * 2, .07, Q(4, 2, 1))); k = len(q); s = (.92, 1, 1); loft(M, [np.c_[x + q[:, 0] * u, np.full(k, y - d), z + q[:, 1] * u] for u, d in ((.90, 0), (1, .025), (1, .055))], 'box'); [flat(M, np.c_[x + q[:, 0] * u, np.full(k, y - d), z + q[:, 1] * u][::o], 'box', (0, o, 0)) for u, d, o in ((.90, 0, 1), (1, .055, -1))]
def hose(M, x, y, z, out, mat): rod(M, spline([(x, y - .10, z), (x, y + .03, z - .02), (x + out * .04, y + .08, z - .20), (x + out * .10, y + .05, z - .38), (x + out * .24, y - .04, z - .46)], 3), .019, 'hose', 6); box(M, (x - .025, x + .025), (y - .06, y + .035), (z - .035, z + .035), mat, .006); rod(M, [(x, y, z + .02), (x, y + .01, z + .13)], .009, mat, 5)
def screw(M, y, z):
    """Hook and screw coupling hanging from it"""
    box(M, (-.035, .035), (y - .16, y + .10), (z - .05, z + .05), 'beam', .012); disc(M, (0, y + .10, z + .02), .055, 'beam', (0, 1, 0), .5, 10)
    if LOD[0]: return
    for s in (-1, 1): rod(M, [(s * .06, y + .06, z + .01), (s * .055, y + .10, z - .17), (s * .045, y + .08, z - .36)], .016, 'spring', 6)
    rod(M, [(-.10, y + .06, z + .01), (.10, y + .06, z + .01)], .022, 'spring', 7); rod(M, [(-.09, y + .08, z - .36), (.09, y + .08, z - .36)], .024, 'spring', 7); rod(M, [(0, y + .08, z - .36), (0, y + .05, z - .60)], .017, 'spring', 6); rod(M, [(.02, y + .09, z - .40), (-.10, y + .11, z - .56)], .011, 'tap_red', 5)
def front():
    """Across the whole front (h > 0): lamps, number, sockets, handles, wipers, buffer beam and what hangs on it. The viewer's left is x > 0"""
    M = Mesh(); w, h = X.REG['lamp'][2:]; e = Q(.004, .006, .012)
    for s in (1, -1): patch(M, s * (1.03 if s > 0 else .345), s * (.345 if s > 0 else 1.03), 1.585, 1.858, 'lamp', e, (w - 2, 1, 2, h - 1) if s > 0 else (2, 1, w - 2, h - 1))
    w, h = X.REG['top'][2:]; patch(M, .262, -.262, 3.435, 3.745, 'top', e, (1, 1, w - 1, h - 1)); w, h = X.REG['front_no'][2:]; patch(M, -.585, -1.015, 1.440, 1.556, 'front_no', e, (2, 2, w - 2, h - 2)) if LOD[0] < 2 else None
    box(M, (-1.28, 1.28), (8.9, 9.36), (.82, 1.42), 'black', 0); box(M, (-1.36, 1.36), (9.30, 9.60), (.82, 1.235), 'box', .012)      # dark gap under the shell, beam
    for s in (-1, 1): buffer(M, s * .975, 10.22, 1.055, .64, .24); box(M, sorted((s * .52, s * 1.36)), (9.38, 9.86), (1.250, 1.282), 'dark', .006)
    if LOD[0] == 2: return M
    screw(M, 9.62, 1.05)
    for s in (-1, 1):      # brackets with their window, steps hanging under them
        o = Mesh(); q = [(9.32, .855), (9.93, .855), (9.93, 1.25), (9.32, 1.25)]; g = T.rect(9.66, 9.86, .93, 1.14, .03); wall(o, q, [g], 1.385, 'box'); T.rim(o, [(g, 1.385), (g, 1.32)], 'dark'); wall(o, g, [], 1.32, 'gap'); loft(o, [np.c_[np.full(4, x), np.array(q)] for x in (1.31, 1.385)], 'box'); box(o, (1.20, 1.319), (9.32, 9.93), (.856, 1.249), 'box', 0); box(o, (1.10, 1.36), (9.60, 9.86), (.44, .47), 'dark', 0); [box(o, (x - .02, x + .02), (9.62, 9.84), (.45, .86), 'dark', 0) for x in (1.12, 1.34)]; M.join(o, None, mirror=s < 0)
    if LOD[0]: [rod(M, [face(s * .885, 2.62, .012)[0][0], face(s * .725, 3.265, .012)[0][0]], .016, 'frame', 4) for s in (-1, 1)]; return M
    box(M, (-.23, .23), (9.595, 9.625), (.90, 1.215), 'beam', .008); [disc(M, (x, 9.622, z), .018, 'plate', (0, 1, 0), .6, 6) for x in (-.19, .19) for z in (.93, 1.01, 1.10, 1.18)]
    for s in (-1, 1):
        rod(M, [face(s * x, z, o)[0][0] for x, z, o in ((1.035, 2.375, -.005), (1.01, 2.385, .055), (.76, 2.385, .055), (.735, 2.375, -.005))], .014, 'red', 7)
        q = [face(s * 1.29, z, o)[0][0] for z, o in ((1.975, -.005), (1.95, .06), (1.70, .075), (1.655, -.005))]; rod(M, spline(q, 4), .014, 'red', 7)
        f = lambda x, z, o: face(s * x, z, o)[0][0]; a, m = f(.930, 2.545, .060), f(.800, 2.965, .070); rod(M, [f(.930, 2.545, -.005), a], .030, 'black', 8); [rod(M, [a + (o, 0, 0), m + (o, 0, 0)], .010, 'frame', 5) for o in (-.018, .018)]; rod(M, [f(.880, 2.665, .024), f(.725, 3.265, .024)], .015, 'black', 6); rod(M, [f(.880, 2.665, .040), f(.725, 3.265, .040)], .007, 'frame', 4); rod(M, [m, f(.803, 2.965, .024)], .013, 'frame', 5)      # big wiper across the outer part of the pane
        for x, mat in ((.50, 'tap_red'), (.63, 'tap_yellow')): hose(M, s * x, 9.66, .86, -s * .6, mat)
    p, n = face(0, 2.35); p, n = p[0], n[0]
    for x, mat, r in ((.10, 'red', .045), (-.05, 'red', .055)): q = face(x, 2.35)[0][0]; rod(M, [q - n * .02, q + n * .075], r, mat, 12); rod(M, [q + n * .070, q + n * .085], r * 1.18, mat, 12)
    x = -1.36; box(M, (x - .06, x + .06), (9.50, 9.60), (1.40, 1.72), 'red', .02); rod(M, [(x, 9.52, 1.60), (-1.22, 9.42, 1.60)], .022, 'red', 6); rod(M, spline([(x, 9.55, 1.41), (x - .01, 9.57, 1.15), (x, 9.62, .80), (x + .05, 9.55, .52), (x + .25, 9.45, .50)], 5), .022, 'hose', 7); M.add([(x + .03, 9.602, 1.51), (x - .03, 9.602, 1.51), (x, 9.602, 1.57)], [(0, 1, 2)], 'yellow', np.tile([0, 1., 0], (3, 1)))      # heating cable with its warning sign
    rod(M, spline([(-.22, 9.58, .92), (-.26, 9.72, .72), (-.42, 9.70, .52), (-.66, 9.58, .56)], 5), .017, 'hose', 6); return M
def pot(M, x, y, z0, z1, r=.11):
    """Insulator with three skirts"""
    M.put(lathe([(.05, z1)] + [q for i in range(3) for z in [z1 - (z1 - z0) * (i + .5) / 3] for q in ((.055, z + .022), (r, z - .006), (.055, z - .022))] + [(.06, z0)] if not LOD[0] else [(0, z1), (.08, z1), (.08, z0)], Q(9, 6, 4), axis=2), 'insulator', at=(x, y, 0))
def panto(up):
    """Single-arm pantograph about its middle (photos 2, 6, 10): raised to the wire or folded, its head then lies towards +Y"""
    M = Mesh(); Z = 4.10; k = np.array([0, -1.55 if up else -1.70, 4.80 if up else Z + .16]); f = np.array([0, .15 if up else .20, Z + .07]); h = np.array([0, -.10, WIRE - .07]) if up else np.array([0, .75, Z + .22])
    if LOD[0] == 2: box(M, (-.55, .55), (-.9, .9), (3.93, Z + .06), 'frame', 0)
    else:
        for x in (-.55, .55):
            for y in (-.8, .8): pot(M, x, y, 3.88, Z)
            box(M, (x - .035, x + .035), (-1.0, 1.0), (Z, Z + .07), 'arm_dark', .006)
        for y in (-.7, .2, .75): box(M, (-.57, .57), (y - .045, y + .045), (Z + .01, Z + .065), 'arm_dark', .006)
    rod(M, [f, k + (k - f) * .03], .045, 'arm_dark', Q(8, 6, 3)); rod(M, [k + (x, 0, 0) for x in (-.30, .30)], .026, 'arm_dark', 6) if LOD[0] < 2 else None; [rod(M, [k + (s * .07, 0, .02), h + (s * .38, 0, -.03)], .018, 'arm_dark', Q(6, 6, 3)) for s in (-1, 1)]
    for a in (-.17, .17): rod(M, [h + (x, a, z) for x, z in ((-.82, -.20), (-.74, -.06), (-.60, 0), (.60, 0), (.74, -.06), (.82, -.20))], .015, 'arm_dark', 5); box(M, (-.58, .58), (h[1] + a - .025, h[1] + a + .025), (h[2] + .008, h[2] + .045), 'carbon', .003)
    for x in (-.40, .40): rod(M, [h + (x, -.17, 0), h + (x, .17, 0)], .014, 'arm_dark', 5)
    if not LOD[0]: rod(M, [f + (.05, -.10, 0), k + (.06, .10, -.10)], .016, 'arm_dark', 5); [rod(M, [(x, -.75, Z + .075), (x, .22, Z + .075)], .034, 'frame', 7) for x in (-.25, .25)]; rod(M, spline([(.5, -.9, Z + .04), (.7, -1.2, 4.05), (.80, -1.5, 4.15)], 5), .014, 'copper', 5)
    return M
def roof_gear(M):
    """High-voltage line along the roof on its insulators, flat boxes, two pantographs: the front one folded, the one towards the coaches up"""
    M.join(panto(False), moved(0, 5.75)); M.join(panto(True), moved(0, -5.45))
    if LOD[0] == 2: return
    ys = (-3.3, -2.2, -1.1, 0, 1.1, 2.2, 3.3)
    for y in ys: pot(M, .80, y, 3.90, 4.13, .075)
    rod(M, [(.80, -4.0, 4.15), (.80, 4.3, 4.15)], .020, 'insulator_red', 6); box(M, (-.55, .30), (-1.6, 1.6), (3.92, 4.03), 'dark', .02); box(M, (-.75, -.25), (2.0, 3.2), (3.92, 4.10), 'dark', .03); [rod(M, [(-.98, y, 3.90), (-.98, y, 3.965)], .012, 'frame', 4) for y in ys] if not LOD[0] else None; rod(M, [(-.98, -3.4, 3.965), (-.98, 3.4, 3.965)], .012, 'frame', 5) if not LOD[0] else None
def engine():
    M, S = Mesh(), Mesh(); side(S); o = cab(); rails(o); skirt(o); ends(S, o); bay(S); M.join(S); M.join(S, turned(-1)); f = front(); M.join(f); M.join(f, turned(-1)); roof_gear(M)
    if LOD[0] == 2: [box(M, (-1.12, 1.12), (y - 2.1, y + 2.1), (.10, 1.06), 'guard', 0) for y in (-PIVOT['engine'], PIVOT['engine'])]
    return M
def engine_bogie():
    """Bogie with a base of 3.00 and wheels of 1.25 m: long beam outside the wheels, a pair of tall coils in the middle, a coil beside each axle box, damper"""
    M = Mesh(); R = RADIUS; real = LOD[0]; LOD[0] = min(real, 1); [M.join(T.wheelset(R), moved(0, e, R)) for e in (1.5, -1.5)]; LOD[0] = real
    for s in (1, -1):
        o = Mesh(); y = [(-2.30, .50), (-1.95, .40), (-1.05, .40), (-.85, .30), (.85, .30), (1.05, .40), (1.95, .40), (2.30, .50), (2.30, .62), (1.95, .60), (.95, .60), (.80, .50), (-.80, .50), (-.95, .60), (-1.95, .60), (-2.30, .62)]; k = len(y); wall(o, y, [], 1.27, 'guard'); wall(o, y, [], 1.04, 'under', face=-1); V = np.array([(x, a, b) for x in (1.04, 1.27) for a, b in y]); o.add(V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'guard')
        for e in (-1.5, 1.5):
            box(o, (1.0, 1.30), (e - .17, e + .17), (R - .20, R + .19), 'axle', .03); disc(o, (1.30, e, R), .13, 'axle', (1, 0, 0), .25, 14)
            for u in (-.40, .40): coil(o, 1.17, e + u, .59, .99, .085, 5); box(o, (1.05, 1.28), (e + u - .11, e + u + .11), (.98, 1.055), 'guard', 0)
        for u in (-.17, .17): coil(o, 1.24, u, .49, 1.04, .125, 6, w=.024)
        box(o, (1.08, 1.40), (-.36, .36), (.44, .50), 'guard', .01); box(o, (.9, 1.38), (-.40, .40), (1.03, 1.07), 'guard', 0)
        rod(o, [(1.36, .42, .86), (1.36, 1.02, .86)], .050, 'guard', 9); rod(o, [(1.36, 1.0, .86), (1.36, 1.28, .86)], .026, 'steel', 6); box(o, (1.28, 1.42), (.40, .52), (.76, 1.06), 'guard', .01); box(o, (1.16, 1.41), (1.22, 1.34), (.60, .95), 'guard', .01); rod(o, [(1.38, -.62, .44), (1.38, -.62, 1.06)], .038, 'guard', 8); box(o, (1.2, 1.40), (-.68, -.56), (.40, .47), 'guard', 0)
        if not LOD[0]: rod(o, spline([(1.34, 1.62, .60), (1.36, 1.78, .35), (1.34, 1.98, .34), (1.28, 2.12, .60), (1.22, 2.14, 1.05)], 5), .014, 'hose', 6); box(o, (1.0, 1.40), (1.95, 2.28), (.70, .73), 'plate', 0); box(o, (1.0, 1.36), (1.98, 2.25), (.40, .43), 'guard', 0); [box(o, (1.32, 1.36), (y_ - .02, y_ + .02), (.41, 1.06), 'guard', 0) for y_ in (2.0, 2.24)]      # ladder under the door
        M.join(o, turned(s))
    [box(M, (-1.06, 1.06), (e - .12, e + .12), z, 'under', 0) for e, z in ((-.55, (.42, .85)), (.55, (.42, .85)), (0, (.60, 1.057)), (2.2, (.52, .60)), (-2.2, (.52, .60)))]; [rod(M, [(-1.05, e, R), (1.05, e, R)], .09, 'under', 6) for e in (-1.5, 1.5)]; return M

# ================================================= the coach
HW, BODY, RING, OPEN, CORR = 1.4125, 13.12, 12.95, (10.47, 11.65), 10.47; CROWN = 4.05
WINS = [8.94 - 1.98 * i + .02 for i in range(10)]; PANE = (2.02, 2.885, 1.34); HOPPER = (0, 4, 5, 9)      # middles, height of the panes, width; those with a flap in their upper part
def arch(n): a = np.linspace(0, math.pi / 2, n); return np.c_[(HW - .008) * np.cos(a) ** .9, X.C_GUT + .01 + (CROWN - X.C_GUT - .01) * np.sin(a) ** .9]
def gutter(M, a, b):
    q = arch(400); g, t = T.ribs(q, .068, .010); arc = t[-1]
    if LOD[0]: j = np.unique(np.round(np.linspace(0, len(q) - 1, Q(0, 9, 5))).astype(int)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g, t = q[j], s[j]
    g[-1, 0] = 0; run(M, g, a, b, 'croof', (1 - t / arc) * 174 + 3)
def flute(M, a, b):
    z = np.array([X.C_LOW, X.C_BAND]); p, t = (np.array([(HW, v) for v in z]), z - X.C_LOW) if LOD[0] else T.ribs([(HW, z[0]), (HW, z[1])], .071, .007); run(M, p, a, b, 'low', 203 - t / (z[1] - z[0]) * 200)
def coach_side(M, k):
    """One long side, x > 0. k: 'first' or 'second'"""
    col = dict(first='violet', second='lime')[k]; pan = dict(first=('panel_v', 'panel_v'), second=('panel_g', 'panel_b'))[k]; leaf = dict(first='leaf_v', second='leaf_g')[k]; a = CORR; z0, z1 = PANE[:2]; w = PANE[2] / 2; full = [(-a, X.C_BAND + .022), (a, X.C_BAND + .022), (a, X.C_HEAD - .012), (-a, X.C_HEAD - .012)]; P = [T.rect(h - w, h + w, z0, z1, .075) for h in WINS]
    gutter(M, -RING, RING); flute(M, -a, a); run(M, [(HW, X.C_SOLE), (HW, X.C_LOW), (HW - .012, X.C_LOW + .002)], -a, a, 'csole'); run(M, [(HW, X.C_HEAD), (HW, X.C_GUT), (HW - .008, X.C_GUT + .012)], -a, a, 'corn', [48, 4, 2]); run(M, [(HW - .012, X.C_BAND - .002), (HW, X.C_BAND), (HW, X.C_BAND + .022)], -a, a, col); run(M, [(HW, X.C_HEAD - .012), (HW, X.C_HEAD)], -a, a, col)
    uv = lambda q: np.c_[(q[:, 0] * 80) % 150 + 6, (X.C_HEAD - q[:, 1]) * 280 + 2]; end = a - .32
    if LOD[0] == 2: run(M, [(HW, full[0][1]), (HW, full[2][1])], -a, a, 'band'); [flat(M, [(HW + .006, h - w, z0), (HW + .006, h + w, z0), (HW + .006, h + w, z1), (HW + .006, h - w, z1)], 'glass_far', (1, 0, 0)) for h in WINS]
    else:
        zz = np.array([-end, *[(u + v) / 2 for u, v in zip(WINS[::-1], WINS[::-1][1:])], end])
        for i, (u, v) in enumerate(zip(zz, zz[1:])): q = P[len(P) - 1 - i]; wall(M, [(u, full[0][1]), (v, full[0][1]), (v, full[2][1]), (u, full[2][1])], [q], HW, 'band', lambda p, u=u: np.c_[(p[:, 0] - u) * 70 + 4, (X.C_HEAD - p[:, 1]) * 280 + 2])
    for s in (-1, 1): u, v = sorted((s * end, s * a)); run(M, [(HW + .001 * (LOD[0] == 2), full[0][1]), (HW + .001 * (LOD[0] == 2), full[2][1])], u, v, col)      # field in the colour of the class between the last window and the door
    if LOD[0] < 2:
        for i, q in enumerate(P):
            m = q.mean(0); g = lambda d: m + (q - m) * (1 + d / np.abs(q - m).max(0)); T.rim(M, Q([(g(.030), HW - .002), (g(.028), HW + .012), (g(.006), HW + .012), (q, HW - .016)], [(g(.030), HW - .001), (g(.030), HW + .008), (q, HW + .008), (q, HW - .016)], 0), 'sash'); wall(M, q, [], HW - .014, 'train_glass'); T.rim(M, [(q, HW - .014), (q, HW - .12)], 'lining')
            if i in HOPPER: box(M, (HW - .02, HW + .010), (m[0] - w, m[0] + w), (2.615, 2.660), 'sash', .006)
        wall(M, [(-a, 1.25), (a, 1.25), (a, 2.98), (-a, 2.98)], P, HW - .12, 'lining', face=-1); flat(M, [(1.24, -a, 2.944), (1.33, -a, 2.944), (1.33, a, 2.944), (1.24, a, 2.944)], 'lining', (0, 0, -1))
    # doors with the leaf set back between grey posts, panel beyond them, steel ring round the end
    for s in (-1, 1):
        S = lambda *v: sorted(s * x for x in v); u, v = S(*OPEN); x = HW; d = .16; zb, zt = .80, 2.985; f = pan[s > 0]; pw = X.REG[f][2]; lw, lh = X.REG[leaf][2:]; lz = (1.03, 2.95)
        o = Mesh(); p0, p1 = S(OPEN[1], RING); wall(o, [(p0, .75), (p1, .75), (p1, X.C_GUT), (p0, X.C_GUT)], [], x, f, lambda q: np.c_[(q[:, 0] - p0) * 300, (X.C_GUT - q[:, 1]) * 300]); M.join(o)
        run(M, [(x, zt), (x, X.C_GUT), (x - .008, X.C_GUT + .012)], u, v, 'corn', [20, 4, 2]); run(M, [(HW, X.C_GUT), (HW - .008, X.C_GUT + .012)], p0, p1, 'corn', [4, 2])
        if LOD[0] == 2: wall(M, [(u, zb), (v, zb), (v, zt), (u, zt)], [], x, 'dark_in'); c = s * (OPEN[0] + .41); wall(M, [(c - .37, lz[0]), (c + .37, lz[0]), (c + .37, lz[1]), (c - .37, lz[1])], [], x + .006, leaf, lambda q: np.c_[(q[:, 0] - c + .37) / .74 * lw, (lz[1] - q[:, 1]) / (lz[1] - lz[0]) * lh])
        else:
            c = s * (OPEN[0] + .41); wall(M, [(c - .37, lz[0]), (c + .37, lz[0]), (c + .37, lz[1]), (c - .37, lz[1])], [], x - d, leaf, lambda q: np.c_[((q[:, 0] - c + .37) if s > 0 else (c + .37 - q[:, 0])) / .74 * lw, (lz[1] - q[:, 1]) / (lz[1] - lz[0]) * lh])
            wall(M, [(u, zb), (v, zb), (v, lz[0]), (u, lz[0])], [], x - d, 'plate'); wall(M, [(u, lz[1]), (v, lz[1]), (v, zt), (u, zt)], [], x - d, 'ring'); q0, q1 = S(OPEN[0] + .78, OPEN[1]); wall(M, [(q0, lz[0]), (q1, lz[0]), (q1, lz[1]), (q0, lz[1])], [], x - d, 'plate'); q0, q1 = S(OPEN[0], OPEN[0] + .04); wall(M, [(q0, lz[0]), (q1, lz[0]), (q1, lz[1]), (q0, lz[1])], [], x - d, 'plate')
            for h, k_ in ((u, 1), (v, -1)): flat(M, [(x - d, h, zb), (x, h, zb), (x, h, zt), (x - d, h, zt)][::-k_], 'ring', (0, k_, 0))
            flat(M, [(x - d, u, zt), (x, u, zt), (x, v, zt), (x - d, v, zt)], 'ring', (0, 0, -1)); flat(M, [(x - d, u, zb), (x - d, v, zb), (x, v, zb), (x, u, zb)], 'plate', (0, 0, 1)); flat(M, [(x - d, u, zb), (x, u, zb), (x, v, zb), (x - d, v, zb)], 'under', (0, 0, -1))
            b0, b1 = S(OPEN[1] - .30, OPEN[1] - .02); box(M, (x - d - .01, x - .02), (b0, b1), (lz[0], zt), 'plate', .03)      # rounded post that carries the long handle
            h = s * (OPEN[1] - .20); rod(M, [(x - .03, h, 1.35), (x + .012, h, 1.40), (x + .012, h, 2.30), (x - .03, h, 2.35)], .014, 'steel', 7); box(M, (x - d, x + .10), S(OPEN[0] + .12, OPEN[1] - .16), (.655, .680), 'yellow', .006); [box(M, (x - d, x - d + .03), (h_ - .02, h_ + .02), (.66, .82), 'under', 0) for h_ in S(OPEN[0] + .2, OPEN[1] - .25)]
        u, v = S(CORR - .012, CORR + .012); box(M, (x - .02, x + .006), (u, v), (X.C_SOLE, zt), 'ring', 0) if not LOD[0] else None
        box(M, (x - .3, x - .003), S(OPEN[1] + .003, BODY - .01), (.752, 1.09), 'under', 0); c = s * (a - .004); flat(M, [(x, c, zb), (x - d, c, zb), (x - d, c, X.C_SOLE), (x, c, X.C_SOLE)], 'under', (0, -s, 0))
    # steel ring: a little proud of the side and the roof
    n = Q(12, 7, 5); q = np.r_[[(HW, .75)], [(HW, 2.0)] if LOD[0] < 2 else np.zeros((0, 2)), arch(n)]; t = unit(np.gradient(q, axis=0)); g = q + np.c_[t[:, 1], -t[:, 0]] * .022; i_ = q - np.c_[t[:, 1], -t[:, 0]] * .03; g[-1, 0] = i_[-1, 0] = 0; k_ = len(q)
    for s in (-1, 1):
        R = [np.c_[p[:, 0], np.full(k_, s * h), p[:, 1]] for p, h in ((q, RING - .005), (g, RING), (g, BODY - .03), (q, BODY), (i_, BODY), (i_, BODY - .045))]; R = R if LOD[0] < 2 else [R[0], R[3]]; R[0][:, 1] = s * RING; M.add(np.concatenate(R), [f_[::s] for i in range(len(R) - 1) for j in range(k_ - 1) for f_ in [(i * k_ + j, (i + 1) * k_ + j, (i + 1) * k_ + j + 1, i * k_ + j + 1)]], 'ring')
    # apron between the bogies
    k_ = 7.42; p = [(1.20, .66), (1.33, .73), (1.385, .86), (1.40, 1.095)]; run(M, p if not LOD[0] else [p[0], p[2], p[3]], -k_, k_, 'skirt', np.array([80, 60, 36, 4] if not LOD[0] else [80, 36, 4])); [flat(M, [(0, s * k_, z) for z in (1.09, .66)] + [(x_, s * k_, z) for x_, z in p], 'under', (0, s, 0)) for s in (-1, 1)]; flat(M, [(0, -k_, .66), (1.20, -k_, .66), (1.20, k_, .66), (0, k_, .66)], 'under', (0, 0, -1)); [flat(M, [(0, u, 1.09), (w_, u, 1.09), (w_, v, 1.09), (0, v, 1.09)], 'under', (0, 0, -1)) for u, v, w_ in ((-a, a, HW), (a, BODY - .04, 1.25), (.04 - BODY, -a, 1.25))]
    if LOD[0]: return
    for h in (-5.2, -1.2, 4.6): box(M, (1.36, 1.412), (h - .17, h + .17), (1.0, 1.085), 'gap', .004)      # hollows in the apron
    [box(M, (HW - .004, HW + .014), (h - .022, h + .022), (z - .05, z + .05), 'rust', .003) for h, z in ((8.55, 1.75), (9.15, 1.75), (9.8, 1.72), (-8.9, 1.74), (8.75, 1.42))]
def coach_end(M):
    """End wall at h = BODY: steel sheet, gangway of black rubber, red doors, lamps, buffers. The viewer's left is x > 0"""
    y = BODY - Q(.035, .035, .001); q = np.r_[[(HW, 1.0)], [(HW, 2.0)], arch(Q(12, 7, 5))]; P = np.r_[q, (q * (-1, 1))[::-1][1:]]; sheet(M, P, [], lambda p: np.c_[p[:, 0], np.full(len(p), y), p[:, 1]], (0, 1, 0), 'endwall', lambda p: np.c_[(p[:, 1] - .95) * 250, np.abs(p[:, 0]) * 250])
    if LOD[0] == 2:
        w, h = X.REG['gate'][2:]; box(M, (-.84, .84), (y - .01, LEN['coach'] / 2), (1.08, 3.40), 'leather', 0); [sheet(M, [(0, 1.22), (s * .67, 1.22), (s * .67, 3.17), (0, 3.17)][::-s], [], lambda p: np.c_[p[:, 0], np.full(len(p), LEN["coach"] / 2 + .006), p[:, 1]], (0, 1, 0), 'gate', lambda p: np.c_[np.abs(p[:, 0]) / .67 * (w - 4) + 2, (3.17 - p[:, 1]) / 1.95 * (h - 4) + 2]) for s in (-1, 1)]; [(box(M, (s * .975 - .31, s * .975 + .31), (y - .1, LEN['coach'] / 2), (.875, 1.235), 'beam', 0), flat(M, [(s * 1.02 + u, y + .02, 2.07 + v) for u, v in ((.08, -.08), (-.08, -.08), (-.08, .08), (.08, .08))], 'redlamp', (0, 1, 0))) for s in (-1, 1)]; return
    f = LEN['coach'] / 2 + .012; w0, w1, z0, z1 = .67, .84, 1.08, 3.33; ring = lambda x, z, r, h, z0=z0: np.c_[(p := np.array(rrect(2 * x, z - z0, r, Q(4, 2, 1))))[:, 0], np.full(len(p), h), p[:, 1] + (z + z0) / 2]
    n = Q(4, 2, 1); hs = np.linspace(y - .01, f, n * 2 + 1); L = [ring(w1 + .02 * (i % 2 == 0), z1 + .04 * (i % 2 == 0), .06, h) for i, h in enumerate(hs)][::-1]; loft(M, L, 'leather'); loft(M, [ring(w1 + .02, z1 + .04, .06, f), ring(w0, z1 - .14, .05, f - .004, 1.18), ring(w0, z1 - .14, .05, y + .02, 1.18)][::-1], 'leather')
    g = ring(w0, z1 - .14, .05, y + .02, 1.18); w, h = X.REG['gate'][2:]; sheet(M, g[:, [0, 2]], [], lambda p: np.c_[p[:, 0], np.full(len(p), y + .02), p[:, 1]], (0, 1, 0), 'leather')
    for s in (-1, 1): sheet(M, [(0, 1.22), (s * w0, 1.22), (s * w0, 3.17), (0, 3.17)][::-s], [], lambda p: np.c_[p[:, 0], np.full(len(p), y + .026), p[:, 1]], (0, 1, 0), 'gate', lambda p: np.c_[np.abs(p[:, 0]) / w0 * (w - 4) + 2, (3.17 - p[:, 1]) / 1.95 * (h - 4) + 2])
    box(M, (-.93, .93), (y - .005, f - .02), (3.40, 3.43), 'leather', .01); box(M, (-1.30, 1.30), (y - .10, y + .005), (.88, 1.30), 'beam', 0)
    for s in (-1, 1):
        buffer(M, s * .975, LEN['coach'] / 2, 1.055, .28, .18, .62); c = (s * 1.02, y, 2.07); disc(M, (c[0], y + .02, c[2]), .078, 'redlamp', (0, 1, 0), .15, 14)
        if LOD[0] < 2: M.put(lathe([(.078, .0), (.078, .030), (.098, .036), (.120, .030), (.125, -.01)], Q(18, 8, 6), axis=1), 'ring', at=c)
        if not LOD[0]: box(M, sorted((s * .95, s * 1.12)), (y - .005, y + .03), (1.43, 1.50), 'steel', .004); hose(M, s * .42, y + .03, .90, s * .5, 'tap_red' if s > 0 else 'tap_yellow')
    screw(M, y - .05, 1.05)
def coach_roof(M):
    for h in (-8.6, 0, 8.6) if LOD[0] < 2 else (): M.put(lathe([(.17, -.06), (.17, .03), (.12, .06), (0, .07)][::-1], Q(14, 8, 0), axis=2), 'arm_dark', at=(0, h, CROWN - .01))
    if LOD[0]: return
    for s in (-1, 1): box(M, (.30, .52), (s * 11.6 - .16, s * 11.6 + .16), (3.90, 4.12), 'guard', .02)
def coach(k):
    M, S = Mesh(), Mesh(); coach_side(S, k)
    if LOD[0] < 2: A.room(S, -CORR + .10, CORR - .10)
    M.join(S); M.join(S, turned(-1)); e = Mesh(); coach_end(e); M.join(e); M.join(e, turned(-1)); coach_roof(M)
    if LOD[0] == 2: [box(M, (-1.12, 1.12), (y - 1.75, y + 1.75), (.12, 1.09), 'guard', 0) for y in (-PIVOT['coach'], PIVOT['coach'])]
    else: box(M, (-.75, .75), (-5.6, -1.9), (.42, .70), 'under', .02); box(M, (-.80, .80), (1.2, 4.6), (.38, .70), 'guard', .02)
    return M
def coach_bogie():
    """The Cascais train's bogie on a base of 2.56 with what shows on these coaches: a wide bellows spring in the middle, upright dampers, a cable"""
    M = Mesh(); M.join(T.bogie(.46)); real, R = LOD[0], .46
    if real:      # light wheels, 16 corners, one of them on the rail
        for e in (T.BASE / 2, -T.BASE / 2):
            rod(M, [(-1.12, e, R), (1.12, e, R)], .08, 'guard')
            for x in (-.915, .915): a = np.arange(16) * math.pi / 8 - math.pi / 2; c = lambda r, d: np.c_[np.full(16, x + d), e + r * np.cos(a), R + r * np.sin(a)]; k = range(16); M.add(np.r_[c(R, -.06), c(R, .06)], [(i, (i + 1) % 16, (i + 1) % 16 + 16, i + 16) for i in k], 'tread', np.tile(c(1, 0) - (x, e, R), (2, 1))); [flat(M, c(R, d), 'wheel', (d, 0, 0)) for d in (-.06, .06)]
    else: LOD[0] = 1; [M.join(T.wheelset(R), moved(0, e, R)) for e in (T.BASE / 2, -T.BASE / 2)]; LOD[0] = real
    if LOD[0]: return M
    for s in (1, -1):
        o = Mesh(); o.put(lathe([(.15, .55), (.21, .58), (.21, .70), *[(.19 + .025 * (i % 2), .72 + i * .045) for i in range(7)], (.23, 1.02), (.23, 1.085)][::-1], 16, axis=2), 'arm_dark', at=(1.12, -.05, 0)); rod(o, [(1.38, .30, .42), (1.38, .24, 1.05)], .036, 'guard', 8); box(o, (1.05, 1.40), (.25, .35), (.42, .49), 'guard', 0); box(o, (1.05, 1.40), (.19, .29), (.98, 1.05), 'guard', 0); rod(o, spline([(1.05, -.72, .98), (1.30, -.75, .92), (1.36, -.82, .60), (1.34, -1.0, .42), (1.05, -1.20, .46)], 4), .013, 'hose', 6); M.join(o, turned(s))
    return M

# ================================================= signs
BU = lambda x0, y0, x1, y1: (x0 / 1024, 1 - y0 / 512, x1 / 1024, 1 - y1 / 512)
def label(M, x, h, z, w, t, mat, uv, dx=0.):
    """Picture on a side, x > 0; uv as given to add(); dx: how much further out its foot lies"""
    a, b = h - w / 2, h + w / 2; M.add([(x + dx, a, z - t / 2), (x + dx, b, z - t / 2), (x, b, z + t / 2), (x, a, z + t / 2)], [(0, 1, 2, 3)], mat, np.tile(unit([1, 0, dx / t]), (4, 1)), [(uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1])])
WHITE, GREY = BU(16, 16, 474, 390), BU(536, 16, 994, 390)
def both(o): M = Mesh(); M.join(o); M.join(o, turned(-1)); return M
def marks():
    """Numbers of the two cabs: 2 leads, as in photo 2"""
    M = Mesh(); e = Q(.003, .006, .010)
    for s, h, reg in ((1, 6.90, 'two'), (1, -6.90, 'one'), (-1, -6.90, 'two'), (-1, 6.90, 'one')): o = Mesh(); label(o, float(X.SX(2.90)) + e, h, 2.865, .09, .12, reg, (3, 3, 87, 117), .0035); M.join(o, turned(s))
    return M
def engine_brand(): o = Mesh(); e = Q(.003, .007, .012); label(o, float(X.SX(2.42)) + e, -8.375, 2.226, .77, .397, 'train_brand', WHITE, .012); return both(o)
def maker(): o = Mesh(); label(o, 1.479 + Q(.003, .006, .012), -8.99, 1.345, .40, .20, 'train_brand', BU(16, 392, 274, 500)); return both(o)
def coach_brand(): o = Mesh(); label(o, HW + Q(.010, .008, .012), 7.0, 1.606, .82, .407, 'train_brand', GREY); return both(o)

# ================================================= the whole train
def place():
    y, out = 0., []
    for k in CARS: L = LEN.get(k, LEN['coach']); out.append((y - L / 2, L)); y -= L
    return out
def build(col, lod):
    LOD[0] = lod; kit.COARSE[0] = lod > 0; T.RND = np.random.default_rng(5611); up = kit.empty(f'train_LOD{lod}', col, (0, 0, 0)); have = {}
    def obj(make, key, name, at, parent):
        o = make().obj(name, col, at, parent, ground=None) if key not in have else kit.Mesh().obj(name, col, at, parent, share=have[key]); have.setdefault(key, o); return o
    signs = Mesh()
    for i, (kind, (y, L)) in enumerate(zip(CARS, place()), 1):
        car = kit.empty(f'car{i}_{lod}', col, (0, y, 0)); car.parent = up; car['length'] = L; n = lambda q: f'{q}_{i}_{lod}'; e = kind == 'engine'
        obj(engine if e else lambda: coach(kind), kind, n('body'), (0, 0, 0), car)
        if lod == 2: signs.join(engine_brand() if e else coach_brand(), moved(0, y)); continue
        if e: obj(marks, 'marks', n('marks'), (0, 0, 0), car); obj(maker, 'maker', n('brand_maker'), (0, 0, 0), car)
        obj(engine_brand if e else coach_brand, 'sign' + e * '_e', n('brand_cp'), (0, 0, 0), car); p = PIVOT['engine' if e else 'coach']
        for j, h in enumerate((p, -p), 1): obj(engine_bogie if e else coach_bogie, 'bogie' + e * '_e', f'bogie_{i}{j}_{lod}', (0, h, 0), car)
    if lod == 2: signs.obj('brand_cp_2', col, (0, 0, 0), up, ground=None)
    return up
def materials():
    m = kit.mat; s = m('train_skin', tex='engine5600_c.webp', nrm='engine5600_n.webp', orm='engine5600_orm.webp', k=X.SLOPE); t = s.node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])      # red of the picture is the shade inside, only for the browser
    m('train_glass', (.012, .018, .018), .03, alpha=.66, two=True); m('train_brand', tex='engine5600_brand_c.webp', rough=.35, clip=True)
MOST, CALLS, TOTAL = (160000, 40000, 4050), (60, 60, 8), 20.44 + 5 * 26.40
def check(col, lod):
    from types import SimpleNamespace as Part
    bpy.context.view_layer.update(); me = {o.name: o for o in col.objects if o.type == 'MESH'}; at = lambda n: np.array([me[n].matrix_world @ v.co for v in me[n].data.vertices]); tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in me.items()}; bad = []; ok = lambda c, t: c or bad.append(t); V = np.concatenate([at(n) for n in me]); calls = sum(len(o.data.materials) for o in me.values())
    print(f'LEVEL {lod} box', V.min(0).round(3), V.max(0).round(3), 'TRIANGLES', sum(tri.values()), 'DRAW CALLS', calls, {n: t for n, t in tri.items() if '_1_' in n or '_2_' in n or '_4_' in n or n[:7] in ('bogie_1', 'bogie_2')}); ok(sum(tri.values()) <= MOST[lod], f'{sum(tri.values())} triangles'); ok(calls <= CALLS[lod], f'{calls} draw calls')
    ok(abs(V[:, 1].max()) < .02 and abs(V[:, 1].min() + TOTAL) < .03, f'length {V[:, 1].max():.3f} to {V[:, 1].min():.3f}'); ok(5.45 < V[:, 2].max() < 5.53, f'pantograph at {V[:, 2].max():.3f}')
    for n, z0, z1, w in ((f'body_1_{lod}', 1.6, 2.4, 1.475), (f'body_2_{lod}', 1.3, 1.9, HW)): z0, z1 = z0 - .35 * (lod == 2), z1 + .35 * (lod == 2); B = at(n); z = B[:, 2]; b = np.abs(B[(z > z0) & (z < z1)][:, 0]).max(); ok(w - .03 < b < w + .06, f'{n} half width {b:.3f}'); ok(z.min() > .15 or lod == 2, f'{n} hangs to {z.min():.3f}')
    ok(not [n for n, o in me.items() if (n[:5] == 'brand') != any(m.name == 'train_brand' for m in o.data.materials)], 'brand picture outside brand_*'); ok({m.name for o in me.values() for m in o.data.materials} <= {'train_skin', 'train_glass', 'train_brand'}, 'unknown material')
    if lod < 2:
        for n in (f'bogie_11_{lod}', f'bogie_21_{lod}'): q = at(n); r = q[np.abs(np.abs(q[:, 0]) - .915) < (.03, .061)[lod]]; ok(abs(r[:, 2].min()) < .008, f'{n}: wheels stand at {r[:, 2].min():.4f}'); f = np.abs(q[q[:, 2] < .01][:, 0]); ok(.82 < f.min() < .95, f'{n}: wheel {f.min():.3f} from the middle')
    for i in (1, 2, 4):
        c = Part(name=f'car {i} level {lod}', objects=[o for o in me.values() if o.name.split('_')[-2][0] == str(i) and o.name[:5] != 'brand']); l = kit.loose(c, (.012, .02, .04)[lod]); print('LOOSE', c.name, *l, sep='\n  '); ok(not l, f'{len(l)} loose pieces in car {i}')
        if lod == 2 or i == 4: continue
        try: print('FACING', *kit.facing(c, views=24, rays=10000), sep='\n  ')
        except AssertionError as x: bad.append(str(x))
    assert not bad, f'level {lod}\n' + '\n'.join(bad)
def write(): bpy.ops.export_scene.gltf(filepath=str(OUT), export_format='GLB', export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); kit.pack(OUT); print('WROTE', OUT, round(OUT.stat().st_size / 1e6, 2), 'MB'); assert OUT.stat().st_size < 4e6
PHOTO = dict(p01=((1280, 854), 60), p02=((1280, 720), 215), p06=((1280, 960), 60))      # size, where the sun stands
SHOTS = dict(PHOTO,      # eye, target, width of the view in degrees, level; train along -Y from 0, platforms .46 over the rail on both sides, eye 1.62 over them
    side=((9.0, -10.2, 2.08), (1.4, -10.2, 2.2), 92, 0), front=((2.0, 8.5, 2.08), (0, 0, 2.2), 44, 0), coach=((8.0, -86.5, 2.08), (1.4, -86.5, 2.2), 96, 0), door=((3.6, -74.2, 2.08), (1.4, -72.6, 1.95), 66, 0), along=((2.9, -8, 2.08), (1.8, -60, 2.2), 62, 0), gap=((4.4, -22.3, 2.08), (1.0, -20.3, 2.2), 74, 0), window=((2.45, -84.5, 2.08), (1.4, -85.6, 2.3), 70, 0), tail=((4.2, -161, 2.08), (0, -152.4, 2.1), 50, 0),
    window0=((2.95, -84.0, 2.08), (1.4, -86.6, 2.25), 80, 0), window1=((2.95, -84.0, 2.08), (1.4, -86.6, 2.25), 80, 1), grey=((4.6, -5.2, 2.08), (1.4, -10.5, 2.35), 62, 0), cabroof=((5.2, 2.0, 5.0), (.45, -2.0, 3.6), 40, 0),
    middle0=((12, 34, 2.08), (0, -10, 2.4), 24, 0), middle1=((12, 34, 2.08), (0, -10, 2.4), 24, 1), far1=((22, 95, 2.08), (0, -20, 2.6), 14, 1), far2=((22, 95, 2.08), (0, -20, 2.6), 14, 2), panto=((7.5, -10, 2.08), (0, -15.5, 4.5), 54, 0), roof=((9, 9, 9), (0, -9, 3.2), 50, 0))
def shots(names, C):
    """Light and colours of tools/render.py; a plain station: ballast, two rails, platforms, a thin roof"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = 96; s.cycles.time_limit = 45; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 24; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; sky = t.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; e = math.radians(48); sky.sun_elevation = e; bg.inputs[1].default_value = .06; g = t.nodes.new('ShaderNodeRGBToBW'); mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; t.links.new(sky.outputs[0], g.inputs[0]); t.links.new(sky.outputs[0], mix.inputs[6]); t.links.new(g.outputs[0], mix.inputs[7]); t.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); s.collection.objects.link(sun); stage = bpy.data.collections.new('stage'); s.collection.children.link(stage)
    def slab(n, c, x, y, z, rough=.85):
        m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i[0].default_value = (*c, 1); i['Roughness'].default_value = rough; q, f, _ = rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), 0, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)); d = bpy.data.meshes.new(n); d.from_pydata(q.tolist(), [], f); d.materials.append(m); o = bpy.data.objects.new(n, d); stage.objects.link(o); return o
    kit.COARSE[0] = False; slab('ground', (.24, .21, .18), (-200, 200), (-400, 200), (-.6, -.30)); slab('track', (.20, .17, .14), (-2.2, 2.2), (-400, 200), (-.3, -.17)); [slab('rail', (.22, .16, .12), (k * .868 - .035, k * .868 + .035), (-400, 200), (-.17, 0), .45) for k in (1, -1, 5.2, 7.2)]; [slab('sleeper', (.30, .28, .25), (-1.3, 1.3), (y - .13, y + .13), (-.19, -.155)) for y in np.arange(-30, 14, .6)]
    far = slab('platform', (.30, .285, .26), (-9, -1.70), (-190, 1.5), (-.3, .46)); near = [slab('platform', (.30, .285, .26), (1.68, 9), (-190, 8), (-.3, .46)), slab('edge', (.50, .48, .44), (1.66, 2.05), (-190, 8), (.42, .465)), slab('line', (.62, .42, .03), (2.05, 2.17), (-190, 8), (.45, .464))]; slab('house', (.55, .50, .42), (-30, -16), (-190, 0), (0, 12)); cams = json.load(open(HERE / 'engine5600_cams.json'))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; out = NEW; out.mkdir(parents=True, exist_ok=True); cam.data.clip_end = 900
    for n in names:
        ph = n in PHOTO; s.render.resolution_x, s.render.resolution_y = PHOTO.get(n, ((1280, 800), 0))[0]; [setattr(o, 'hide_render', n in ('p01', 'p06')) for o in near]; far.hide_render = n == 'p02'; az = PHOTO[n][1] if ph else dict(tail=100, sidel=250).get(n, 60); sun.rotation_euler = (math.pi / 2 - e, 0, math.radians(az)); sky.sun_rotation = math.radians(180 - az)
        if ph: x, h, z, yaw, tilt, roll, f = cams[str(int(n[1:]))]; cam.location = (x, h - LEN['engine'] / 2, z); lod = 0; cam.data.angle = 2 * math.atan(.96 / f); look = kit.Vector((math.sin(yaw) * math.cos(tilt), -math.cos(yaw) * math.cos(tilt), math.sin(tilt))); cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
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
