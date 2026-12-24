# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cascais line train, CP series 3250: cab trailer, motor car, trailer, cab trailer turned round. Three levels, moving parts as own objects.
Frame of a car: +Y its front, x > 0 its right side, z 0 on top of the rail, origin in the middle of the car. A side is built once for x > 0 with h along the car and turned round for the other side, so lettering is never mirrored. Measures, look and running it: TRAIN.md
    uv run --with numpy --with pillow python parts/vehicles/tex_train.py      first, once
    python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/train.py -- [--quick] [--shots front3,side4]      builds, checks, writes out/train.glb (--quick: does not) and pictures into cache/train/new"""
import math, os, pathlib, sys, traceback
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, tex_train as X
from kit import lathe, quads, rbox, rrect, thin, tube, unit
from surf import Curve, View, fillet, normal, resample, rmax, spline, inside

HW, FLOOR, GAP, LINING, CREST = 1.525, 1.261, .52, 1.455, 3.72
LEN = dict(cab=19.25, motor=19.00, trailer=19.00); CARS = ('cab', 'motor', 'trailer', 'cab')
DOORS = dict(cab=((2.50, 8.55, 16.95),) * 2, motor=((2.30, 8.30, 16.70), (2.30, 10.70, 16.70))); DOORS['trailer'] = DOORS['motor']      # middles from the front end: right side, left side
FRAME_W, OPEN_W, Z_OPEN, Z_LEAF, Z_FRAME, SLIDE = 1.28, 1.12, 1.215, 3.08, 3.17, .45      # opening of .90 with the leaves slid away
PIVOTS = dict(cab=(6.525, -5.775), motor=(6.15, -6.15), trailer=(6.15, -6.15)); BASE, RADIUS, TREAD = 2.50, dict(cab=.425, motor=.525, trailer=.425), .885
NOSE = .62                                  # length of the yellow shell on the side
LOD = [0]
def Q(*v): return v[LOD[0]]
RND = np.random.default_rng(3250)

# ---------- faces: a material name is a field of the big picture, a plain colour in it, or a material of its own
def grain(v, n, mat):
    """Pixels in the field of a material for a piece that has no place of its own: 300 to the metre, or the whole field if the piece is larger"""
    w, h = X.REG[mat][2:]; a = np.abs(n).argmax(1); u = np.where(a == 1, v[:, 0], v[:, 1]); t = np.where(a == 2, v[:, 0], -v[:, 2]); q = np.c_[u, t] - (u.min(), t.min()); L = np.maximum(q.max(0), 1e-6); s = np.minimum(300, np.array([w - 8, h - 8]) / L); return q * s + 4 + RND.uniform(0, 1, 2) * (np.array([w - 8, h - 8]) - L * s)
class Mesh(kit.Mesh):
    def add(s, v, f, mat, n=None, uv=None, **k):
        """uv: pixels from the upper left corner of the field"""
        v = np.asarray(v, float).reshape(-1, 3)
        if n is None:
            f = [q for q in f if np.linalg.norm(sum(np.cross(v[q[i]] - v[q[0]], v[q[i + 1]] - v[q[0]]) for i in range(1, len(q) - 1))) > 1e-10]; v, f, n, u = kit.facet(v, f, uv=None if uv is None else np.asarray(uv, float)); uv = None if uv is None else u
        if mat in X.CELL: uv = np.tile(X.cell(mat), (len(v), 1)); mat = 'train_skin'
        elif mat in X.REG: x, y, w, h = X.REG[mat]; uv = np.clip(grain(v, np.asarray(n, float), mat) if uv is None else uv, 1.5, (w - 1.5, h - 1.5)); uv = np.c_[(x + uv[:, 0]) / X.W, 1 - (y + uv[:, 1]) / X.H]; mat = 'train_skin'
        return super().add(v, f, mat, n, uv, **k)
def turned(s): return np.diag([s, s, 1., 1.])
def moved(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def box(M, x, y, z, mat, r=.006): M.put(rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), Q(r, 0, 0), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)), mat)
def rod(M, pts, r, mat, k=8): M.put(tube(pts, r, Q(k, 4, 3)), mat)
def run(M, prof, h0, h1, mat, v=None):
    """Profile [(x, z)] drawn along the car. Going up on the outside it faces outwards. v: pixel row of each point"""
    p = np.array(prof, float); k = max(1, math.ceil((h1 - h0) / 10.1)); e = np.linspace(h0, h1, k + 1); long = mat in X.REG
    if long and v is None: v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[::-1], axis=0), axis=1))][::-1] * X.PX
    for a, b in zip(e, e[1:]):
        V = np.r_[np.c_[p[:, 0], np.full(len(p), a), p[:, 1]], np.c_[p[:, 0], np.full(len(p), b), p[:, 1]]]; F = [(i, len(p) + i, len(p) + i + 1, i + 1) for i in range(len(p) - 1)]; uv = None
        if long: w = X.REG[mat][2]; L = min((b - a) * X.PX, w - 4); u = RND.uniform(2, max(w - L - 2, 2.01)); uv = np.r_[np.c_[np.full(len(p), u), v], np.c_[np.full(len(p), u + L), v]]
        M.add(V, F, mat, uv=uv)
def ribs(path, pitch, depth):
    """Points of a ribbed sheet along an outline [(x, z)]: groove, crown, groove. Returns them and their place along the outline"""
    p = resample(path, .002); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = round(s[-1] / pitch); pitch = s[-1] / n
    a = np.array([(k + e) * pitch for k in range(n) for e in (0, .2, .8)] + [n * pitch]); a = np.minimum(a, s[-1]); q = np.stack([np.interp(a, s, p[:, i]) for i in (0, 1)], -1); m = np.stack([np.interp(a, s, t[:, i]) for i in (0, 1)], -1); q -= np.c_[m[:, 1], -m[:, 0]] * np.where(np.arange(len(a)) % 3 == 0, depth, 0)[:, None]; return q, a
def sheet(M, P, holes, at, n, mat, uv=None):
    """Flat sheet from an outline and holes, 2D; at places points in space, uv gives pixels"""
    R = [np.asarray(P, float), *(np.asarray(h, float) for h in holes)]; A = np.concatenate(R); E, k = [], 0
    for r in R: E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]; k += len(r)
    d = kit.delaunay_2d_cdt([kit.Vector(q) for q in A], E, [], 0, 1e-7); t = np.array([[d[3][i][0] for i in q] for q in d[2]]); c = A[t].mean(1); ok = inside(R[0], c)
    for h in R[1:]: ok &= ~inside(h, c)
    M.add(at(A), t[ok], mat, np.tile(np.array(n, float), (len(A), 1)), None if uv is None else uv(A))
def wall(M, P, holes, x, mat, uv=None, face=1): sheet(M, P, holes, lambda q: np.c_[np.full(len(q), x), q], (face, 0, 0), mat, uv)      # sheet in a side, P in (h, z)
def loft(M, rings, mat, uv=None, shut=True):
    """Skin through closed lines with the same number of points, each a counter-clockwise line seen from outside, from the outer to the inner or deeper one"""
    R = np.array(rings, float); a, b = R.shape[:2]; F = [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b if shut else b - 1)]
    if mat in X.REG and uv is None: w, h = X.REG[mat][2:]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[0], axis=0), axis=1))]; t = np.r_[0, np.cumsum([np.linalg.norm(q - p, axis=1).max() for p, q in zip(R, R[1:])])]; uv = np.array([(2 + u * min(X.PX, (w - 4) / s[-1]), 2 + v * min(X.PX, (h - 4) / t[-1])) for v in t for u in s])
    M.add(R.reshape(-1, 3), F, mat, uv=uv)
def rim(M, rings, mat): loft(M, [np.c_[np.full(len(r), x), r] for r, x in rings], mat)      # the same in a side: [(line in (h, z), x)]
def rect(h0, h1, z0, z1, r=.02, top=None, n=4): return fillet([(h0, z0), (h1, z0), (h1, z1), (h0, z1)], np.array([r, r, top or r, top or r]), Q(n, 2, 2))
def disc(M, c, r, mat, out=(0, 1, 0), dome=.25, k=20, side=None): R = np.array(kit.Vector(unit(out)).to_track_quat('X', 'Z').to_matrix()); v, f, n = lathe([(r, 0), (r * .72, r * dome * .55), (0, r * dome)] if LOD[0] == 0 else [(r, 0), (0, r * dome)], Q(k, 8, 6)); v, f, n, _ = kit.facet(v, f); f = [q[::-1] for q in f] if n[:, 0].sum() < 0 else f; M.add(v, f, mat, n * (1 if n[:, 0].sum() > 0 else -1), None if side is None else (v[:, 1:] / r * .47 + .5) * (.5, 1) + (side, 0), R=R, at=c)      # side: half of the picture of the lenses

# ---------- shape: section of the body and the round front. Nose at y 0, y back to negative
ZT = Curve([(0, CREST), (.5, 3.685), (.97, 3.60), (1.26, 3.50), (1.41, 3.43), (1.60, 3.33)], .05)      # top of the section over the half width
LEAN = Curve([(.60, .02), (1.17, .02), (1.45, .004), (1.75, 0), (3.10, 0), (3.20, .008), (3.39, .083), (3.52, .140), (3.62, .195), (3.74, .29), (3.9, .45)], .04)      # how far the front lies back
def section(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); x = np.abs(x); return rmax(x - HW, (z - ZT(x)) * .97, .26)
def front(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); return rmax(section(p), (y + .12 * x * x + LEAN(z)) * .96, .22)
def hit(F, o, d, far=3.):
    """Where rays from a point inside leave the body"""
    o, d = np.broadcast_arrays(np.asarray(o, float), unit(d)); a, b = np.zeros(len(d)), np.full(len(d), far)
    for _ in range(40): m = (a + b) / 2; i = F(o + m[:, None] * d) < 0; a, b = np.where(i, m, a), np.where(i, b, m)
    return o + a[:, None] * d
def outline(z0, inset=0., y=0.):
    """Section from height z0 on the side up to the middle of the roof, (x, z)"""
    a = np.radians(np.r_[np.linspace(0, 60, 240), np.linspace(60, 90, 60)[1:]]); o = (0, y, 2.6); p = hit(section, o, np.c_[np.cos(a), 0 * a, np.sin(a)]); p[-1, 0] = 0; q = np.r_[[(HW, z0)], p[p[:, 2] > z0 + .001][:, [0, 2]]]
    if inset: t = unit(np.gradient(q, axis=0)); q = q - np.c_[t[:, 1], -t[:, 0]] * inset
    return q
def fr(x, z, back=0.): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); x, z = x.ravel(), z.ravel(); p = hit(front, np.c_[x, np.full(len(x), -1.2), z], np.tile([0, 1., 0], (len(x), 1))); p[:, 1] -= back; return p      # points of the front seen from ahead
def unroll(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); d = np.maximum(-y - .30, 0); return np.c_[(X.FRONT_W - (np.abs(x) + d * np.clip((np.abs(x) - 1.30) / .2, 0, 1)) * np.sign(x + 1e-9)) * X.FRONT_PX, (X.FRONT_TOP - z - d * np.clip((z - 3.3) / .3, 0, 1)) * X.FRONT_PX]

# ---------- sides
def bays(a, b, ends):
    """Windows of a piece of side: next to a door the wall stays shut, the leaf slides into it"""
    a, b = a + (.52 if ends[0] else .10), b - (.52 if ends[1] else .10); n = max(1, round((b - a) / 1.42)); w = (b - a + .14) / n; return [(a + i * w, a + (i + 1) * w - .14) for i in range(n)] if b - a > .35 else []
Z_PANE = 2.115, 2.865
def windows(M, a, b, ends):
    W = bays(a, b, ends); z0, z1 = Z_PANE; hs = [a, *(v for w in W for v in w), b]
    if LOD[0] == 2: run(M, [(HW, X.Z_SILL), (HW, X.Z_HEAD)], a, b, 'glass_far', [160, 4]); return
    g = np.linspace(a, b, max(2, int((b - a) / Q(.33, 3)))); p = np.array([(HW - .006, h, z) for z in (X.Z_SILL, (X.Z_SILL + X.Z_HEAD) / 2, X.Z_HEAD) for h in g]); h, z = p[:, 1], p[:, 2]
    M.add(p, quads(3, len(g)), 'train_glass', unit(np.c_[np.ones(len(p)), .006 * np.sin(4.3 * h + 2.1 * z) + .003 * np.sin(11 * h - 4 * z), .005 * np.sin(3.1 * h + 5 * z + 1) + .003 * np.sin(9 * h + 2)]))      # panes are never quite flat: the picture in them wavers
    holes = [rect(u, v, z0, z1, .035) for u, v in W]; full = [(a, X.Z_SILL), (b, X.Z_SILL), (b, X.Z_HEAD), (a, X.Z_HEAD)]; wall(M, full, holes, HW - .013, 'mask'); a_, b_ = a - .05 * ends[0], b + .05 * ends[1]; wall(M, [(a_, FLOOR), (b_, FLOOR), (b_, z1 + .02), (a_, z1 + .02)], holes, LINING, 'wall', face=-1); run(M, [(LINING, 2.985), (LINING, z1 + .02)], a_, b_, 'blue')
    for q in holes: rim(M, [(q, HW - .013), (q, LINING)], 'wall')
    if LOD[0]: return
    for u, v in zip(W, W[1:]): c = (u[1] + v[0]) / 2; wall(M, rect(c - .006, c + .006, X.Z_SILL, X.Z_HEAD, .001), [], HW - .0045, 'gap')
def hopper(M, h):      # small window that opens, in the upper half of a pane (photo 15)
    q = [rect(h - e, h + e, 2.665 - f, 2.665 + f, .012) for e, f in ((.312, .110), (.285, .083))]; rim(M, [(q[0], HW - .007), (q[0], HW + .006), (q[1], HW + .006), (q[1], HW - .0065)], 'seal'); wall(M, q[0], [q[1]], HW - .0065, 'seal', face=-1)
def frame(M, c):
    """Door frame standing on the side, sill, box over the door inside, lamp over it outside"""
    e = OPEN_W / 2; O, I = rect(c - FRAME_W / 2, c + FRAME_W / 2, X.Z_LOW + .002, Z_FRAME, .02, .13), rect(c - e, c + e, Z_OPEN, Z_LEAF, .012, .075); k = lambda q, d: q + unit(np.array([c, 2.2]) - q) * d
    rim(M, [(O, HW - .014), (O, HW + .010), (k(O, .008), HW + .014), (k(I, -.008), HW + .014), (I, HW + .009), (I, HW - .014)] if not LOD[0] else [(O, HW - .014), (O, HW + .012), (I, HW + .012), (I, HW - .014)], 'metal')
    box(M, (LINING - .20, LINING + .008), (c - .64, c + .64), (2.93, 3.11), 'white', .02); M.add([(LINING - .012, c - e, Z_OPEN + .002), (HW + .002, c - e, Z_OPEN + .002), (HW + .002, c + e, Z_OPEN + .002), (LINING - .012, c + e, Z_OPEN + .002)], [(0, 1, 2, 3)], 'tread', np.tile([0, 0, 1.], (4, 1))); wall(M, [(c - e, Z_OPEN), (c + e, Z_OPEN), (c + e, FLOOR), (c - e, FLOOR)], [], LINING, 'tread')
    for s in (-1, 1): h = c + s * e; M.add([(LINING - .012, h, FLOOR), (LINING + .010, h, FLOOR), (LINING + .010, h, 2.95), (LINING - .012, h, 2.95)], [(0, 1, 2, 3)], 'white', np.tile([0, -s, 0.], (4, 1)))
    box(M, (HW - .03, HW + .034), (c - .055, c + .055), (3.212, 3.232), 'black', .003); M.put(kit.pillow((.050, .085, .060), 4, 2, (HW + .004, c, 3.258)) if not LOD[0] else rbox((.05, .085, .06), 0, (HW + .004, c, 3.258)), 'amber')
def leaves(cs, d):
    """The leaves of one side that slide the same way (d along h), as one piece about the middle of the car"""
    M = Mesh()
    for i, c in enumerate(cs):
        a, b = sorted((c, c + d * .580)); x = HW - .022; w0, w1 = sorted((c + d * .150, c + d * .490)); z0, z1 = Z_OPEN + .003, Z_LEAF + .010; reg = 'leaf' if (i + (d > 0)) % 2 else 'leaf_b'; uv = lambda q: np.c_[(q[:, 0] - a) / (b - a) * 224, (z1 - q[:, 1]) / (z1 - z0) * 756]; W = rect(w0, w1, 2.050, 2.870, .075); P = [(a, z0), (b, z0), (b, z1), (a, z1)]
        wall(M, P, [W], x, reg, uv); wall(M, P, [W], x - .035, reg, uv, -1); wall(M, W, [], x - .006, 'train_glass')
        if LOD[0]: rim(M, [(W, x), (W, x - .035)], 'seal'); wall(M, *[[(min(c, c + d * .045), z0), (max(c, c + d * .045), z0), (max(c, c + d * .045), z1), (min(c, c + d * .045), z1)], []], x + .002, 'rubber'); continue
        m = np.array([(w0 + w1) / 2, 2.46]); g = lambda e: W + unit(W - m) * e; rim(M, [(g(.020), x - .001), (g(.018), x + .006), (g(.002), x + .006), (W, x - .0065)], 'seal'); rim(M, [(W, x - .006), (W, x - .035)], 'seal')
        box(M, (x - .036, x + .007), sorted((c + d * .001, c + d * .046)), (z0, z1), 'rubber', .006); [box(M, (x - .001, x + .0035), sorted((c + d * u, c + d * v)), z, 'steel', 0) for u, v, z in ((.052, .555, (1.300, 1.312)), (.052, .064, (1.312, 3.07)))]      # kick plate, edge strip
        M.add([(x - .035, a, z0), (x, a, z0), (x, b, z0), (x - .035, b, z0)], [(0, 1, 2, 3)], 'seal', np.tile([0, 0, -1.], (4, 1)))
    return M
def pieces(kind, s):
    """[(from, to, door at its ends)] of the ribbed side in h, door middles in h. The piece behind the yellow corner is left out"""
    L = LEN[kind]; c = sorted(s * (L / 2 - d) for d in DOORS[kind][s < 0]); e = FRAME_W / 2 - .03; ends = [-L / 2, *(v for q in c for v in (q - e, q + e)), L / 2]; p = [(a, b, (i > 0, i < len(c))) for i, (a, b) in enumerate(zip(ends[::2], ends[1::2]))]
    if kind == 'cab': p.pop(-1 if s > 0 else 0)
    return p, c
BELT = [(HW - .007, X.Z_BELT), (HW + .009, X.Z_BELT + .004), (HW + .009, X.Z_BELT + .026), (HW + .003, X.Z_BELT + .030), (HW + .003, X.Z_BELT + .068), (HW + .013, X.Z_BELT + .072), (HW + .013, X.Z_SILL - .006), (HW - .014, X.Z_SILL)]
HEAD = [(HW - .014, X.Z_HEAD), (HW + .010, X.Z_HEAD + .004), (HW + .010, X.Z_HEAD + .024), (HW, X.Z_HEAD + .030), (HW, X.Z_GUT), (HW - .012, X.Z_GUT + .001)]
def low(M, a, b, mat='low'):
    if LOD[0]: p, z = np.array([(HW, X.Z_LOW), (HW, X.Z_BELT)]), np.array([X.Z_LOW, X.Z_BELT])
    else: p, t = ribs([(HW, X.Z_LOW), (HW, X.Z_BELT)], X.RIB, .005); z = X.Z_LOW + t
    if mat == 'low': run(M, p, a, b, 'low', (X.Z_BELT - z) * X.PX)
    else: k = len(p); V = np.r_[np.c_[p[:, 0], np.full(k, a), p[:, 1]], np.c_[p[:, 0], np.full(k, b), p[:, 1]]]; v = (X.Z_BELT - z) * 260; M.add(V, [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)], mat, uv=np.r_[np.c_[np.full(k, 2), v], np.c_[np.full(k, 1146), v]])
def side(M, kind, s):
    o = Mesh(); L = LEN[kind]; P, C = pieces(kind, s); y0, y1 = (-L / 2, L / 2) if kind != 'cab' else (-L / 2, L / 2 - NOSE); h0, h1 = sorted((s * y0, s * y1)); gut = ribs(outline(X.Z_GUT), X.RIB_ROOF, .010); arc = gut[1][-1]; row = lambda t: (1 - t / arc) * 352
    run(o, [(HW - .035, 1.10), (HW - .035, X.Z_SOLE), (HW, X.Z_SOLE)], h0, h1, 'under'); run(o, [(HW, X.Z_SOLE), (HW, X.Z_LOW - .012), (HW + .006, X.Z_LOW - .008), (HW + .006, X.Z_LOW - .001), (HW - .008, X.Z_LOW)] if not LOD[0] else [(HW, X.Z_SOLE), (HW, X.Z_LOW)], h0, h1, 'sole')
    if LOD[0]: j = np.unique(np.r_[0, 3 * np.round(np.linspace(2, (len(gut[0]) - 1) / 3, Q(0, 9, 5))).astype(int)]); q = outline(X.Z_GUT); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; G, T = np.stack([np.interp(gut[1][j], t, q[:, i]) for i in (0, 1)], -1), gut[1][j]; cut = 1
    else: G, T = gut; cut = 6      # two ribs under the shoulder stop at the door frames
    run(o, G[cut:], h0, h1, 'roof', row(T[cut:]))
    for a, b, e in P:
        run(o, G[:cut + 1], a, b, 'roof', row(T[:cut + 1])); long = b - a > 4.5; mark = 4.42 if long and kind != 'cab' else 0; low(o, a + mark, b)
        if mark: low(o, a, a + mark, 'scrawl1' if (kind == 'motor') == (s > 0) else 'scrawl2')
        if LOD[0] < 2: run(o, BELT if not LOD[0] else [BELT[0], (HW + .010, X.Z_BELT + .01), (HW + .010, X.Z_SILL - .01), BELT[-1]], a, b, 'metal'); run(o, HEAD if not LOD[0] else [HEAD[0], HEAD[-2]], a, b, 'metal')
        else: run(o, [(HW, X.Z_BELT), (HW, X.Z_SILL)], a, b, 'metal'); run(o, [(HW, X.Z_HEAD), (HW, X.Z_GUT)], a, b, 'metal')
        windows(o, a, b, e)
        if LOD[0]: continue
        w = bays(a, b, e); q = w[0 if s > 0 else -1] if long else None
        if q: hopper(o, (q[0] + q[1]) / 2)
        [box(o, (HW - .004, HW + .006), (h - .035, h + .035), (z - .035, z + .035), 'steel', .003) for h, z in ((a + .10, X.Z_BELT - .07), (b - .10, X.Z_BELT - .07), (b - .75, X.Z_LOW + .07))]
    if LOD[0] == 2:
        if kind == 'cab': a, b = sorted(s * (L / 2 - v) for v in (NOSE, 1.89)); u, v = sorted(s * (L / 2 - v) for v in (.80, 1.21)); low(o, a, b); run(o, [(HW, X.Z_BELT), (HW, X.Z_GUT)], a, b, 'drive', [288, 2]); run(o, G[:cut + 1], a, b, 'roof', row(T[:cut + 1])); wall(o, [(u, 2.05), (v, 2.05), (v, 2.87), (u, 2.87)], [], HW + .006, 'glass_far', lambda q: q * 0 + 40)
        for c in C: wall(o, rect(c - FRAME_W / 2, c + FRAME_W / 2, X.Z_LOW, Z_FRAME, .02, .13), [], HW + .004, 'metal'); [(wall(o, [(c + u, Z_OPEN), (c + u + .54, Z_OPEN), (c + u + .54, Z_LEAF), (c + u, Z_LEAF)], [], HW + .007, 'leaf', lambda q, u=u: np.c_[(q[:, 0] - c - u) / .54 * 224, (Z_LEAF - q[:, 1]) / 1.865 * 756]), wall(o, [(c + u + .10, 2.05), (c + u + .44, 2.05), (c + u + .44, 2.87), (c + u + .10, 2.87)], [], HW + .010, 'glass_far', lambda q: q * 0 + 40)) for u in (-.56, .02)]
        M.join(o, turned(s)); return
    for c in C: frame(o, c); wall(o, [(c - FRAME_W / 2 + .03, 2.95), (c + FRAME_W / 2 - .03, 2.95), (c + FRAME_W / 2 - .03, 3.0), (c - FRAME_W / 2 + .03, 3.0)], [], LINING, 'white', face=-1); [wall(o, [(h, FLOOR), (h + .62, FLOOR), (h + .62, X.Z_BELT), (h, X.Z_BELT)], [], LINING + .002, 'gap') for h in (c - FRAME_W / 2 - .59, c + FRAME_W / 2 - .03)]      # back of the lining, seen through the slit of the door pocket
    plate = lambda n, h, w, z, x=HW + .0035: (lambda k: wall(o, [(h - w / 2, z - k), (h + w / 2, z - k), (h + w / 2, z + k), (h - w / 2, z + k)], [], x, n, lambda q: np.c_[(q[:, 0] - h + w / 2) / w * X.REG[n][2], (z + k - q[:, 1]) / 2 / k * X.REG[n][3]]))(w * X.REG[n][3] / X.REG[n][2] / 2)
    if kind == 'cab': d = lambda v: s * (L / 2 - v); plate('plate1', d(5.55), 1.02, 3.060); plate('plate2', d(12.75), 2.31, 3.060); wall(o, [(d(12.75) - .5, 1.25), (d(12.75) + .5, 1.25), (d(12.75) + .5, 1.41), (d(12.75) - .5, 1.41)], [], HW + .003, 'metal'); corner(o, s, L)
    else: plate('plate3', s * (L / 2 - 6.0), 1.02, 3.060)
    M.join(o, turned(s))
def corner(o, s, L):
    """Behind the yellow corner: smooth yellow panel with the driver's window, ribbed panels under it. s: h runs forwards on the right side, backwards on the left"""
    d = lambda v: s * (L / 2 - v); a, b = sorted((d(NOSE), d(2.50 - FRAME_W / 2 + .03))); w = rect(*sorted((d(.80), d(1.21))), 2.05, 2.87, .08); m = w.mean(0); g = lambda e: w + unit(w - m) * e; z1 = X.Z_GUT - .02
    wall(o, [(a, X.Z_BELT + .02), (b, X.Z_BELT + .02), (b, z1), (a, z1)], [w], HW, 'drive', lambda q: np.c_[(q[:, 0] - a) / (b - a) * 362, (z1 - q[:, 1]) / 1 * 290]); rim(o, [(g(.030), HW - .001), (g(.027), HW + .007), (g(.003), HW + .007), (w, HW - .010)] if not LOD[0] else [(g(.03), HW + .003), (w, HW - .010)], 'seal'); wall(o, w, [], HW - .009, 'train_glass'); rim(o, [(w, HW - .009), (w, LINING)], 'black'); a_, b_ = sorted((d(NOSE), d(1.95))); wall(o, [(a_, FLOOR), (b_, FLOOR), (b_, 3.0), (a_, 3.0)], [w], LINING, 'dark_in', face=-1)
    run(o, [(HW, z1), (HW + .006, z1 + .003), (HW + .006, X.Z_GUT - .003), (HW - .012, X.Z_GUT + .001)], a, b, 'metal'); run(o, [(HW - .007, X.Z_BELT), (HW + .007, X.Z_BELT + .003), (HW + .007, X.Z_BELT + .017), (HW, X.Z_BELT + .02)], a, b, 'metal'); q, t = ribs(outline(X.Z_GUT), X.RIB_ROOF, .010); run(o, q[:7], a, b, 'roof', (1 - t[:7] / t[-1]) * 352)
    p, r = sorted((d(1.29), d(1.37))); low(o, a, p); low(o, r, b); box(o, (HW - .014, HW + .003), (p, r), (X.Z_LOW, X.Z_BELT), 'metal', 0)
    box(o, (HW - .005, HW + .085), sorted((d(.70), d(.985))), (2.43, 2.87), 'black', .012); [box(o, (HW - .005, HW + .06), sorted((d(.655), d(.72))), (z, z + .05), 'black', .004) for z in (2.50, 2.76)]      # mirror folded over the front part of the window
    box(o, (HW - .005, HW + .014), sorted((d(1.66), d(1.72))), (2.72, 2.78), 'black', .004); box(o, (HW - .004, HW + .018), sorted((d(1.66), d(1.76))), (1.74, 1.86), 'steel', .006)

# ---------- cab end
FINE = dict(tol=.0010, deg=3.2, longest=.22, gap=0, bev=0, depth=0), dict(tol=.004, deg=9., longest=.5, gap=0, bev=0, depth=0), dict(tol=.016, deg=24., longest=1.2, gap=0, bev=0, depth=0)
def strip(M, A, B, mat, eye, shut=False):
    """Faces between two lines, looking towards a point"""
    A, B = np.asarray(A, float), np.asarray(B, float); k = len(A); F = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k if shut else k - 1)]; V = np.r_[A, B]; c = V[F[len(F) // 2][0]]; q = [V[j] for j in F[len(F) // 2]]; n = np.cross(q[2] - q[0], q[3] - q[1])
    M.add(V, F if n @ (np.asarray(eye, float) - np.mean(q, 0)) > 0 else [f[::-1] for f in F], mat, uv=unroll(V) if mat == 'front' else None)
def nose():
    """Cab end about the middle of the nose at rail height: yellow shell, black band with the sign, windscreen, lamps, apron. Built for x > 0 and mirrored; what is not alike on both sides comes after that"""
    M, Y, o = Mesh(), Mesh(), Mesh(); fine = FINE[LOD[0]]; tol, far = fine['tol'], fine['longest']; line = lambda p: thin(p, tol * .8, far * .8, turn=Q(8, 16, 40)); seg = lambda q, r=0, n=5: line(fr(*resample(fillet(q, [0, *([r] * (len(q) - 2)), 0], n) if r else np.array(q, float), .008).T)); seam = lambda z0, z1: line(fr(0 * np.linspace(z0, z1, 60), np.linspace(z0, z1, 60)))
    a = np.radians(np.linspace(0, 80, 200)); top = hit(front, (0, -NOSE, 2.9), np.c_[0 * a, np.sin(a), np.cos(a)]); top = np.r_[top[top[:, 2] > 3.622], fr(0, 3.62)]; a = np.radians(np.linspace(0, 90, 160)); foot = hit(front, (.8, -NOSE, 1.17), np.c_[np.sin(a), np.cos(a), 0 * a]); foot = np.r_[fr(np.linspace(.35, .79, 20), 1.17), foot]; up = outline(1.17); up = np.c_[up[:, 0], np.full(len(up), -NOSE), up[:, 1]]
    H = 1.385; hole = seg([(0, 3.18), (H, 3.18), (H, 1.95), (0, 1.95)], .055); dome = seg([(0, 3.62), (.18, 3.62), (.29, 3.39), (0, 3.39)], .07); notch = seg([(0, 1.55), (.23, 1.55), (.35, 1.17)], .015); E = [line(top), dome, seam(3.39, 3.18), hole, seam(1.95, 1.55), notch, line(foot), line(up)]; loop = np.concatenate([e[:-1] for e in E]); loop[np.abs(loop[:, 0]) < 1e-6, 0] = 0
    lamp = thin(fr(*resample(np.vstack([(q := fillet([(.69, 1.426), (1.153, 1.426), (1.153, 1.66), (.69, 1.66)], .045, Q(6, 3, 2))), q[:1]]), .01)[:-1].T), tol, far, closed=True, turn=Q(16, 40, 90)); B = kit.Body(front, **fine); V = View((.62, .70, .36), c=(.8, -.5, 2.4)); I = B.panel(Y, 'front', V, loop, holes=[lamp] if LOD[0] < 2 else [], uvmap=lambda p, n: unroll(p), turn=False)
    ahead = lambda p, d: p - (0, d, 0); zs = np.r_[1.95, np.linspace(2.08, 3.18, Q(7, 3, 2))]; xs = np.linspace(0, H + .004, Q(12, 5, 3)); D = Q(.055, .055, .002)
    grid = lambda z0, z1, d0, d1, mat, x=xs, T=o: (lambda p: T.add(p, quads(2, len(x)), mat, normal(front, np.r_[fr(x, max(z0, 1.9)), fr(x, z1)]) if mat != 'front' else None, unroll(p) if mat == 'front' else None))(np.r_[fr(x, z0, d0), fr(x, z1, d1)])
    # the black field: slope under the glass, glass, band
    x = xs * H / xs[-1]; strip(Y, fr(x, 1.95), fr(x, 2.08, D), 'front', (0, 3, 6)); LOD[0] == 2 or strip(Y, fr(H, zs), fr(H, np.maximum(zs, 1.951), D * np.clip((zs - 1.95) / .13, 0, 1)), 'front', (0, 1, 2.5))
    if LOD[0] == 2: grid(2.08, 2.80, 0, 0, 'glass_far'); grid(2.78, 3.18, 0, 0, 'mask'); f = lambda q: fr(*np.array(q).T); o.add(f([(0, 3.62), (.18, 3.62), (.29, 3.39), (0, 3.39)]), [(0, 1, 2, 3)], 'mask', np.tile([0, .8, .6], (4, 1))); q = [1.95, 3.18]; strip(o, fr([1.36, 1.36], q, .01), [(HW - .012, -.63, z) for z in q], 'yellow', (9, 4, 2.5)); q = f([(0, 1.55), (.23, 1.55), (.35, 1.17), (0, 1.17)]); Y.add(q, [(0, 1, 2, 3)], 'front', np.tile([0, 1., 0], (4, 1)), unroll(q)); box(o, (.80, 1.14), (-.20, -.10), (1.465, 1.655), 'lampback'); disc(o, (.88, -.095, 1.56), .06, 'lamp_head', side=0); disc(o, (1.04, -.095, 1.56), .06, 'red_far')
    else:
        grid(2.08, 2.80, D, D, 'train_glass'); pane = [[(0, 2.12), (.30, 2.12), (.30, 2.73), (0, 2.73)], [(.60, 2.12), (1.31, 2.12), (1.31, 2.73), (.60, 2.73)]]; at = lambda q: fr(q[:, 0], q[:, 1], D + .010); dense = lambda q: resample(np.vstack([q, q[:1]]), .12)[:-1]; rest = np.array([(0, 2.12), (.30, 2.12), (.30, 2.73), (0, 2.73), (0, 2.80), *[(v, 2.80) for v in (.3, .6, .95, 1.31, 1.40)], *[(v, 2.06) for v in (1.40, 1.31, .95, .6, .3)], (0, 2.06)]), [dense(np.array(pane[1]))]; sheet(o, *rest, at, (0, 1, 0), 'mask'); sheet(o, *rest, lambda q: at(q) - (0, .004, 0), (0, -1, 0), 'dark_in')
        slot = [(0, 2.975), (.505, 2.975), (.505, 3.10), (0, 3.10)]; f = lambda q: fr(q[:, 0], q[:, 1], .012); sheet(o, np.array([(0, 3.10), (.25, 3.10), (.505, 3.10), (.505, 2.975), (.25, 2.975), (0, 2.975), (0, 2.78), *[(v, 2.78) for v in (.25, .505, .8, 1.1, 1.39)], *[(v, 3.185) for v in (1.39, 1.1, .8, .505, .25)], (0, 3.185)]), [], f, (0, 1, 0), 'mask'); strip(o, fr(xs, 2.78, .012), fr(xs, 2.78, D + .004), 'mask', (0, 1, 1)); e = fr(*np.array(slot, float).T, .012); [strip(o, e[[i, i + 1]], ahead(e[[i, i + 1]], .022), 'mask', (0, 1, 3.04)) for i in range(3)]
        # lamp in the dome, lamp pair in its hollow
        d = dome[[0, *range(1, len(dome) - 1), -1]]; k = d * (.93, 1, .87) + (0, 0, 3.505 * .13); q = np.c_[k[:, 0], k[:, 2]]; k = fr(*q.T, .004); strip(o, d, k, 'seal', (0, 9, 6)); strip(o, k, ahead(k, .07) * (.97, 1, 1), 'lampback', (0, 1, 3.5)); sheet(o, np.array([(0, 3.63), (.19, 3.63), (.30, 3.38), (0, 3.38)]), [], lambda q: fr(q[:, 0], q[:, 1], .070), (0, .9, .4), 'lampback'); sheet(o, q, [], lambda q: fr(q[:, 0], q[:, 1], .004), (0, .9, .4), 'train_glass'); disc(o, fr(.10, 3.49, .090)[0], .055, 'lamp_head', (0, .82, .57), side=0)
        h = I[1]; b = np.c_[.795 + (h[:, 0] - .69) * .350 / .463, np.full(len(h), -.178), 1.465 + (h[:, 2] - 1.426) * .190 / .234]; strip(Y, h, b, 'front', (.9, .4, 1.56), True); sheet(o, b[:, [0, 2]], [], lambda q: np.c_[q[:, 0], np.full(len(q), -.178), q[:, 1]], (0, 1, 0), 'lampback')
        for u, m in ((.88, 'lamp_head'), (1.045, 'lamp_tail')):
            c = np.array([u, -.177, 1.560]); disc(o, c, .064, m, dome=.12, side=.5 * (m == 'lamp_tail')); kit.Mesh.join(o, ring(c, .066, .012))
        box(o, (.956, .969), (-.18, -.170), (1.47, 1.65), 'black', 0) if not LOD[0] else None
        # deep cut over the coupler
        n0, n1 = fr(np.array([0, .23]), 1.55), np.array([(0, -.24, 1.17), (.23, -.24, 1.17)]); strip(Y, n0, n1, 'front', (0, 2, 2.5)); Y.add([n0[1], fr(.35, 1.17)[0], n1[1]], [(0, 1, 2)], 'front', uv=unroll(np.array([n0[1], fr(.35, 1.17)[0], n1[1]])))
        k = line(foot); strip(o, k, k * (.985, 1, 1) - (0, .03, 0), 'gap', (0, -1, 0))
        # inside of the cab
        c = np.array([(1.375, -.34), (1.43, -.45), (LINING, -NOSE - .004)]); strip(o, np.c_[c, np.full(3, 1.9)], np.c_[c, np.full(3, 2.95)], 'dark_in', (0, -.8, 2.4)); strip(o, [(1.44, -NOSE, 1.02), (1.44, -NOSE, 1.215)], [(HW, -NOSE, 1.02), (HW, -NOSE, 1.215)], 'gap', (1.5, 5, 1))
        o.add([(0, -.06, 2.93), (1.38, -.27, 2.93), (1.46, -1.44, 2.93), (0, -1.44, 2.93)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 0, -1.], (4, 1))); box(o, (0, 1.22), (-.75, -.30), (1.55, 1.985), 'dash', .03); q = fr(xs, 2.07, D + .012); strip(o, q, np.c_[np.minimum(q[:, 0], 1.375), np.full(len(q), -.70), np.full(len(q), 1.987)], 'dash', (0, -.4, 5)); o.add([(0, -.25, FLOOR), (1.44, -.25, FLOOR), (1.44, -1.5, FLOOR), (0, -1.5, FLOOR)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 0, 1.], (4, 1))); o.add([(0, -1.44, FLOOR), (LINING, -1.44, FLOOR), (LINING, -1.44, 2.95), (0, -1.44, 2.95)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 1., 0], (4, 1)))
    # apron
    A = kit.Body(lambda p: front(p) + .014, **fine); a = np.radians(np.linspace(0, 90, 80)); s = lambda z, F=A.F: np.r_[hit(F, np.c_[np.linspace(.42, .79, 14), np.full(14, -NOSE), np.full(14, z)], np.tile([0, 1., 0], (14, 1))), hit(F, (.8, -NOSE, z), np.c_[np.sin(a), np.cos(a), 0 * a])]; hi = s(1.178); lo = hi.copy(); lo[:, 2] = np.where(lo[:, 0] < .47, .68, .68 + .27 * np.clip((lo[:, 0] - .47) / 1.02, 0, 1)) + .05 * np.clip((-lo[:, 1] - .40) / .22, 0, 1); lo = A.snap(lo); lo[-1, 1] = hi[-1, 1]
    L = np.concatenate([line(hi)[:-1], line(np.linspace(hi[-1], lo[-1], 20))[:-1], line(lo[::-1])[:-1], line(np.linspace(lo[0], hi[0], 20))[:-1]]); A.panel(o, 'apron', View((.6, .8, 0), c=(.8, -.5, 1)), L, uvmap=lambda p, n: np.c_[unroll(p)[:, 0], (1.19 - p[:, 2]) * X.FRONT_PX], turn=False)
    if LOD[0] < 2: q = line(lo); strip(o, q, q * (.97, 1, 1) - (0, .04, 0), 'under', (0, -1, 0)); box(o, (.40, .425), (-.55, float(hi[0, 1]) - .004), (.68, 1.17), 'under', .004)
    for T in (Y, o): m = Mesh(); m.join(T, mirror=True); u = m.uv[-1]; x0 = X.REG['front'][0] / X.W; k = 2 * X.FRONT_W * X.FRONT_PX / X.W + 2 * x0; f = (u[:, 1] <= 1 - 872 / X.H + 1e-6) & (u[:, 1] >= 1 - 1980 / X.H) & (u[:, 0] < 1134 / X.W); m.uv[-1] = np.c_[np.where(f, k - u[:, 0], u[:, 0]), u[:, 1]]; M.join(T).join(m)
    patch = lambda T, x0, x1, z0, z1, mat, d, uv: (lambda q: T.add(np.r_[fr(q, z0, d), fr(q, z1, d)], quads(2, len(q)), mat, np.tile([0, 1., 0], (2 * len(q), 1)), np.r_[np.c_[np.linspace(uv[0], uv[2], len(q)), np.full(len(q), uv[3])], np.c_[np.linspace(uv[0], uv[2], len(q)), np.full(len(q), uv[1])]]))(np.linspace(x0, x1, Q(7, 4, 2)))      # x from the viewer's left to the right
    patch(M, -.648, -1.233, 2.917, 3.126, 'digits', Q(.0105, .008, -.02), (0, 0, 420, 150))
    if LOD[0] < 2: patch(M, .507, -.507, 2.973, 3.102, 'sign_front', .034, (0, 1, 1, 0))
    coupler(M)
    if LOD[0] == 2: return M
    for a, b in ((-.345, .310), (.655, 1.285)): patch(M, b, a, 2.36 + .07 * (a > 0), 2.935, 'blind', .20, (0, 0, 296, 200))      # sun blinds let down behind two panes (photo 2)
    for x, e in ((.93, 1.22), (.10, .36), (-.86, -.58)):      # wipers hang from the top, pushed to one side
        for w in Q((-.014, .014), (0,)): rod(M, [fr(x + w, 2.775, .02)[0], fr((x + e) / 2 + w, 2.66, .012)[0], fr(e + (x - e) * .10 + w, 2.55, .028)[0]], .005, 'black', 6)
        rod(M, [fr(e + (x - e) * .22, 2.72, .030)[0], fr(e, 2.30, .034)[0]], .007, 'black', 5); rod(M, [fr(x, 2.775, .06)[0], fr(x, 2.775, .008)[0]], .018, 'black', 8)
    for x0, x1, z0, z1 in ((-.507, -.453, 2.12, 2.79), (.453, .507, 2.12, 2.79), (1.325, 1.387, 2.12, 2.79), (-1.387, -1.325, 2.12, 2.79), (-1.387, 1.387, 2.078, 2.132)): x = np.linspace(x0, x1, Q(13, 5) if x1 - x0 > 1 else 2); p = np.r_[fr(x, z0, D - .006), fr(x, z1, D - .006)]; M.add(p, quads(2, len(x)), 'mask', normal(front, p))      # bars of the glass, one black with the band above
    return M
def ring(c, r, w, out=(0, 1, 0)):
    M = Mesh(); R = np.array(kit.Vector(unit(out)).to_track_quat('X', 'Z').to_matrix()); v, f, n = lathe([(r - .003, .002), (r, .008), (r + w, .008), (r + w, -.002)], Q(22, 8, 6)); v, f, n, _ = kit.facet(v, f); good = sum(n[list(q)].sum(0)[0] for q in f) > 0; M.add(v, f, 'seal', n if good else -n, R=R, at=c); return M
def coupler(M):
    """Automatic coupler under the notch: lid, face with cone and funnel, white blocks, hoses and lever (photos 1, 2, 7)"""
    top = np.array([(-.42, -.35), (.42, -.35), (.42, .13), (.27, .265), (-.27, .265), (-.42, .13)]); v, f, n = kit.prism(top, 1.150, 1.195, Q(.008, 0, 0)); M.add(v, f, 'coupler', n); box(M, (-.245, .245), (-.35, .255), (.895, 1.155), 'coupler', .012); box(M, (-.15, .15), (-1.9, -.30), (.90, 1.09), 'under', .01)
    for s in (-1, 1): box(M, sorted((s * .252, s * .380)), (.13, .268), (.910, 1.165), 'block', .014); box(M, sorted((s * .250, s * .40)), (-.32, .14), (.95, 1.155), 'coupler', .01)
    if LOD[0] == 2: return
    v, f, n = lathe([(.000, .455), (.030, .450), (.052, .405), (.075, .30), (.082, .24)], Q(16, 8), axis=1); M.put((v, f, n), 'coupler', at=(.105, 0, 1.025)); v, f, n = lathe([(.030, .16), (.062, .262), (.088, .300), (.096, .285), (.096, .23)], Q(18, 8), axis=1); M.put((v, f, n), 'coupler', at=(-.105, 0, 1.025)); disc(M, (-.105, .175, 1.025), .045, 'gap', dome=0)
    if LOD[0]: return
    box(M, (-.24, .24), (.10, .235), (.845, .900), 'coupler', .01); [M.put(lathe([(0, .012), (.013, .012), (.015, .0), (.015, -.01)], 6, axis=1), 'steel', at=(x, .256, z)) for x in (-.215, .215) for z in (.93, 1.12)]
    for x0, x1, z, r, y in ((-.33, -.10, .44, .021, .05), (-.26, .14, .36, .024, .13), (.08, .36, .47, .021, .06), (.20, .52, .40, .024, .0), (-.50, -.24, .52, .017, -.05)): rod(M, spline([(x0, y - .16, .93), (x0 + .01, y - .02, .78), (x0 + (x1 - x0) * .25, y + .05, z + .05), ((x0 + x1) / 2, y + .06, z), (x1 - (x1 - x0) * .22, y + .03, z + .07), (x1, y - .06, .80), (x1, y - .20, .96)], 4), r, 'hose', 7)
    rod(M, [(-.20, .08, .87), (-.34, .20, .84), (-.62, .30, .79)], .012, 'steel', 6); rod(M, [(.02, .16, .87), (.03, .18, .62), (.02, .17, .55)], .010, 'rust', 6)

# ---------- ends between the cars, roof, underneath
def tail(M, y, s):
    """End of a car with half of the bellows, looks along s"""
    p = np.r_[[(HW, 1.0)], thin(np.c_[outline(1.1), np.zeros(len(outline(1.1)))], Q(.002, .006, .02), 1.5)[:, :2]]; P = np.r_[p, (p * (-1, 1))[::-1][1:]]; way = [(-.55, 1.26), (.55, 1.26), (.55, 3.24), (-.55, 3.24)]; sheet(M, P, [], lambda q: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]], (0, s, 0), 'metal', lambda q: np.c_[20 + (q[:, 0] + 1.6) * 380, (3.8 - q[:, 1]) * 33])
    n = Q(6, 2, 1); q = rrect(1.30, 2.24, .10, Q(4, 2, 2)); L = GAP / 2 + .002; rows = [(L * i / n / 1, (i % 2) * -.05 if n > 1 else 0) for i in range(n + 1)]; R = [np.c_[q[:, 0] * (1 + e / .65), np.full(len(q), y + s * d), 2.26 + q[:, 1] * (1 + e / 1.12)] for d, e in rows]; loft(M, R if s < 0 else R[::-1], 'bellows')
    M.add(R[-1], [tuple(range(len(q)))], 'gap', np.tile([0, s, 0.], (len(q), 1))); b = Mesh(); k = len(P); I = P * (.95, 1); I[:, 1] = np.minimum(P[:, 1], 3.60); b.add(np.r_[np.c_[P[:, 0], np.full(k, y - s * .002), P[:, 1]], np.c_[I[:, 0], np.full(k, y - s * .002), I[:, 1]]], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'metal', np.tile([0, -s, 0.], (2 * k, 1))); M.join(b)      # dark end of the half bellows, for curves; back of the end wall where it stands out over the ribs
    if LOD[0]: return
    box(M, (-.09, .09), sorted((y - s * .5, y + s * (GAP / 2 - .001))), (.93, 1.09), 'coupler', .01); [rod(M, spline([(x, y - s * .02, 1.03), (x, y + s * .12, .82), (x * .95, y + s * GAP / 2, .74)], 5), .020, 'hose') for x in (-.62, -.40, .40, .62)]
    for x in (-1.36, 1.36): rod(M, [(x, y - s * .002, 1.35), (x, y + s * .06, 1.38), (x, y + s * .06, 2.30), (x, y - s * .002, 2.33)], .013, 'steel', 6)
def hood(M, y0, y1, w0, w1, z0, z1, f=.30, r=.30, grille=(), mat='box', fan=False):
    """Roof box with sloping sides: half width w0 at its foot and w1 at its top, f and r: how far the ends lean in (front, rear). grille: (from, to) along the car on both sides"""
    c = lambda x, y, z: np.array([x, y, z], float); a = [c(-w0, y1, z0), c(w0, y1, z0), c(w0, y0, z0), c(-w0, y0, z0)]; b = [c(-w1, y1 - f, z1), c(w1, y1 - f, z1), c(w1, y0 + r, z1), c(-w1, y0 + r, z1)]
    for i in range(4): j = (i + 1) % 4; q = np.array([a[j], a[i], b[i], b[j]]); n = unit(np.cross(q[1] - q[0], q[2] - q[0])); n = n * np.sign(n @ (q.mean(0) - ((y0 + y1) / 2 * np.array([0, 1, 0]) + (0, 0, z0)))); k = 636 if i % 2 else 210; o = 0 if mat == 'box_scrawl' and i % 2 else 200; M.add(q, [(0, 1, 2, 3)], mat if i % 2 else 'box', np.tile(n, (4, 1)), [(k, o + 197), (2, o + 197), (2, o + 2), (k, o + 2)])
    M.add(b, [(0, 1, 2, 3)], 'box', np.tile([0, 0, 1.], (4, 1)), [(638 * (q[1] - y0 - r) / (y1 - f - y0 - r), 2 + 196 * (q[0] > 0)) for q in b]); run(M, [(w0 + .02, z0 - .17), (w0 + .02, z0 + .012), (w0 - .03, z0 + .02)], y0 - .02, y1 + .02, 'arm_dark'); m = Mesh(); run(m, [(w0 + .02, z0 - .17), (w0 + .02, z0 + .012), (w0 - .03, z0 + .02)], -y1 - .02, -y0 + .02, 'arm_dark'); M.join(m, turned(-1)); [M.add([(-w0 - .02, y, z0 - .17), (w0 + .02, y, z0 - .17), (w0 + .02, y, z0 + .015), (-w0 - .02, y, z0 + .015)], [(0, 1, 2, 3)], 'arm_dark', np.tile([0, k, 0.], (4, 1))) for y, k in ((y1 + .02, 1), (y0 - .02, -1))]
    if LOD[0] == 2: return
    t = np.array([w1 - w0, 0, z1 - z0]); no = unit([z1 - z0, 0, w0 - w1])
    for s in (-1, 1):
        for u, v in grille:
            q = np.array([(w0, u, z0) + t * .16, (w0, v, z0) + t * .16, (w0, v, z0) + t * .86, (w0, u, z0) + t * .86]) + no * .006; M.add(q * (s, 1, 1), [(0, 1, 2, 3)], 'grille', np.tile(no * (s, 1, 1), (4, 1)), [(0, 200), (330, 200), (330, 0), (0, 0)])
    if fan: y = (y0 + r + y1 - f) / 2; M.add([(-.38, y - .38, z1 + .004), (.38, y - .38, z1 + .004), (.38, y + .38, z1 + .004), (-.38, y + .38, z1 + .004)], [(0, 1, 2, 3)], 'fan', np.tile([0, 0, 1.], (4, 1)), [(0, 200), (200, 200), (200, 0), (0, 0)]); M.put(lathe([(.39, -.004), (.395, .022), (.43, .022), (.44, -.004)], Q(26, 10), axis=2), 'vent', at=(0, y, z1))
def roof(M, kind):
    L = LEN[kind]; d = lambda v: L / 2 - v; duct = lambda a, b: box(M, (-.42, .42), (d(b), d(a)), (CREST - .06, CREST + .045), 'vent', .015); caps = ()
    if kind == 'cab': hood(M, d(2.20), d(.80), .75, .57, 3.77, 4.12, .24, .20, [(d(1.95), d(1.10))], fan=True); hood(M, d(9.70), d(5.40), .78, .62, 3.77, 4.28, .42, .42, [(d(9.1), d(7.75)), (d(7.65), d(6.30))], mat='box_scrawl'); duct(2.24, 5.36); duct(9.74, 18.8); caps = 2.95, 12.6, 16.4
    if kind == 'motor': hood(M, d(12.6), d(8.30), .78, .62, 3.77, 4.28, .42, .42, [(d(12.0), d(10.6)), (d(10.5), d(9.0))]); hood(M, d(17.3), d(13.9), .72, .66, 3.77, 4.16, .10, .10, [(d(17.1), d(16.1)), (d(16.05), d(15.15)), (d(15.1), d(14.1))]); duct(12.64, 13.86); pantograph(M, d(3.4)); box(M, (-.35, .35), (d(6.9), d(6.1)), (CREST - .06, 4.02), 'box', .02); caps = 18.0,
    if kind == 'trailer': hood(M, d(7.30), d(3.00), .78, .62, 3.77, 4.28, .42, .42, [(d(6.7), d(5.3)), (d(5.2), d(3.8))]); hood(M, d(16.2), d(11.9), .78, .62, 3.77, 4.28, .42, .42, [(d(15.6), d(14.2)), (d(14.1), d(12.6))], mat='box_scrawl'); duct(7.34, 11.86); caps = 1.6, 9.6, 17.6
    if LOD[0]: return
    for v in caps: M.put(lathe([(.10, -.06), (.10, .055), (.17, .062), (.185, .085), (.10, .125), (0, .135)][::-1], 14, axis=2), 'vent', at=(0, d(v), CREST + .03))
    if kind == 'cab': box(M, (.62, .72), (d(.94), d(.80)), (3.62, 3.80), 'black', .01); rod(M, [(.67, d(.87), 3.78), (.67, d(.89), 4.16)], .008, 'black', 5); box(M, (-.80, -.70), (d(1.05), d(.92)), (3.60, 3.76), 'black', .01)
    for s in (-1, 1): rod(M, [(s * .90, d(L - .4), 3.632), (s * .90, d(2.6 if kind == 'cab' else .4), 3.632)], .013, 'copper', 5)
def pantograph(M, y):
    """Diamond frame, raised to a wire at 5.50 (height: estimate). Tapering lower arms, thin crossed upper tubes, ladder head (photo 10)"""
    Z, K, H = 4.06, 4.72, 5.47; P = lambda x, a, z: np.array([x, y + a, z], float)
    for a in (-.80, .80):
        for x in (-.56, .56): M.put(lathe([(0, .30), (.05, .30), (.05, .26), (.115, .235), (.06, .20), (.115, .165), (.06, .13), (.12, .09), (.06, .05), (.06, -.06)] if not LOD[0] else [(0, .3), (.09, .3), (.09, -.06)], Q(12, 6, 4), axis=2), 'insulator', at=P(x, a, Z - .33))
    for x in (-.56, .56): box(M, (x - .035, x + .035), (y - 1.0, y + 1.0), (Z - .03, Z + .05), 'arm_dark', .006)
    for a in (-.50, .50): rod(M, [P(-.62, a, Z + .06), P(.62, a, Z + .06)], .035, 'arm_dark'); [rod(M, [P(x, a, Z + .06), P(x * .92, a * 2.55, K)], np.array([.050, .024]), 'arm_dark', 6) for x in (-.56, .56)]; rod(M, [P(-.60, a * 2.55, K), P(.60, a * 2.55, K)], .020, 'arm_dark', 6)
    for a in (-1, 1):
        for x in (-.515, .515): rod(M, [P(x, a * 1.275, K), P(x * .9, a * .14, H - .03)], .015, 'arm_dark', 6)
        if LOD[0] < 2: rod(M, [P(-.515, a * 1.275, K), P(.40, a * .22, H - .15)], .011, 'arm_dark', 5)
        x = [(-.86, -.13), (-.76, -.03), (-.62, 0), (.62, 0), (.76, -.03), (.86, -.13)]; rod(M, [P(u, a * .14, H - .02 + v) for u, v in x], .013, 'arm_dark', 5); box(M, (-.60, .60), (y + a * .14 - .022, y + a * .14 + .022), (H - .012, H + .022), 'carbon', .003)
    if LOD[0]: return
    for x in np.linspace(-.56, .56, 9): box(M, (x - .010, x + .010), (y - .14, y + .14), (H - .035, H - .012), 'arm_dark', 0)
    for x in (-.30, .30): rod(M, [P(x, -.72, Z + .10), P(x, .72, Z + .10)], .034, 'arm_dark', 7); rod(M, spline([P(x, .85, Z), P(x * 1.4, 1.3, 3.86), P(x, 1.9, 3.70)], 5), .012, 'copper', 5)
UNDER = dict(      # distance from the front end from, to; x from, to; z from, to; field of the picture
    cab=((5.9, 7.2, .45, 1.32, .58, 1.10, 'guard'), (7.8, 9.0, .60, 1.28, .52, 1.10, 'under'), (9.5, 10.2, -1.30, -.55, .50, 1.10, 'guard'), (6.2, 8.4, -1.30, -.60, .55, 1.10, 'under'), (10.6, 11.6, .50, 1.30, .60, 1.10, 'under'), (11.0, 12.4, -1.28, -.50, .62, 1.10, 'under'), (12.1, 12.8, .55, 1.25, .55, 1.10, 'guard')),
    motor=((5.6, 7.9, .35, 1.36, .42, 1.10, 'guard'), (8.1, 10.5, .42, 1.34, .48, 1.10, 'under'), (10.8, 13.2, .35, 1.36, .42, 1.10, 'guard'), (5.6, 8.6, -1.36, -.35, .44, 1.10, 'under'), (8.8, 10.2, -1.34, -.45, .50, 1.10, 'guard'), (10.4, 13.2, -1.36, -.35, .42, 1.10, 'under')),
    trailer=((5.9, 8.0, .45, 1.32, .55, 1.10, 'under'), (8.5, 9.4, .60, 1.28, .50, 1.10, 'guard'), (10.2, 12.2, .45, 1.32, .58, 1.10, 'under'), (6.4, 7.6, -1.30, -.55, .50, 1.10, 'guard'), (8.2, 10.8, -1.32, -.50, .56, 1.10, 'under'), (11.4, 12.6, -1.28, -.55, .55, 1.10, 'guard')))
def underneath(M, kind):
    L = LEN[kind]; d = lambda v: L / 2 - v; e = L / 2 - (NOSE if kind == 'cab' else .004); n = 6; h = np.linspace(-L / 2 + .004, e, n)
    for a, b in zip(h, h[1:]): M.add([(-HW + .035, a, 1.098), (HW - .035, a, 1.098), (HW - .035, b, 1.098), (-HW + .035, b, 1.098)], [(0, 1, 2, 3)], 'under', np.tile([0, 0, -1.], (4, 1)))
    for a, b, x0, x1, z0, z1, m in UNDER[kind]:
        box(M, (x0, x1), (d(b), d(a)), (z0, z1), m, .015)
        if LOD[0]: continue
        s = np.sign(x0 + x1); x = max(abs(x0), abs(x1)); k = max(1, int((b - a) / .62)); w = (b - a) / k      # lids with a rim and clasps on the outer side
        for i in range(k): u, v = sorted((s * (d(a) - i * w - .035), s * (d(a) - (i + 1) * w + .035))); o = Mesh(); box(o, (x - .004, x + .010), (u, v), (z0 + .05, z1 - .14), m, .008); box(o, (x + .004, x + .020), ((u + v) / 2 - .03, (u + v) / 2 + .03), (z1 - .20, z1 - .15), 'rust', 0); M.join(o, turned(s))
    if kind != 'motor':
        for s in (-1, 1): x = s * 1.02; rod(M, [(x, d(4.95), 1.08), (x, d(7.4), .52), (x, d(11.2), .52), (x, d(13.7), 1.08)], .045, 'guard', 6); [box(M, sorted((x - .03, x + .03)), (d(v) - .04, d(v) + .04), (.50, 1.10), 'guard', .005) for v in (7.4, 11.2)]
    if LOD[0]: return
    for x, z in ((.30, 1.078), (.36, 1.080), (-.30, 1.076)): rod(M, [(x, d(4.9), z), (x, d(13.6), z)], .020, 'rust', 6)
    for a, x in ((5.4, 0), (10.0, .1)): M.put(lathe([(0, -.55), (.13, -.53), (.165, -.44), (.165, .44), (.13, .53), (0, .55)], 14, axis=1), 'under', at=(x, d(a) - .5, .80)); [box(M, (x - .02, x + .02), (d(a) - .5 + k - .02, d(a) - .5 + k + .02), (.94, 1.10), 'under', 0) for k in (-.3, .3)]
def wheelset(R):
    M = Mesh(); P = [(.06, .055), (.095, .055), (.10, .030), (R - .10, .012), (R - .075, .048), (R - .004, .046), (R + .001, -.010), (R + .012, -.032), (R + .028, -.042), (R + .028, -.058), (R - .06, -.070), (R - .08, -.030), (.06, -.030)]; P = Q(P, [P[i] for i in (0, 3, 5, 6, 8, 9, 11, 12)], [(0, .05), (R, .045), (R, -.06), (0, -.06)])
    v, f, n = kit.facet(*lathe(P, Q(20, 16, 8))[:2])[:3]; c = np.array([v[list(q)].mean(0) for q in f]); out = sum(np.array([n[q[0]] for q in f])[np.abs(c[:, 0] - .05) < .01][:, 0]); n = n * np.sign(out or 1)
    for m, keep in (('wheel', False), ('tread', True)): F = [q for q, k in zip(f, c) if (abs(np.hypot(*v[list(q)][:, 1:].T).mean() - R) < .012 and -.03 < k[0] < .044) == keep]; [M.join(p, np.block([[np.diag([s, s, 1.]), np.array([[s * TREAD], [0], [0]])], [np.zeros((1, 3)), 1]])) for s in (1, -1) if F for p in [Mesh().add(v, F, m, n)]]
    if LOD[0] < 2: rod(M, [(-1.03, 0, 0), (1.03, 0, 0)], .075, 'axle', 10)
    if not LOD[0]: [rod(M, [(x - .05, 0, 0), (x + .05, 0, 0)], .26, 'axle', 10) for x in (-.35, .35)]
    return M
def bogie(R):
    """Frame about its pivot at rail height; wheels stay free. No photo shows it whole: beams, boxes and springs after photos 1, 9 and 15, wheel base an estimate"""
    M = Mesh(); A = BASE / 2; E = A + R + .11      # E: end beam, just clear of the wheels
    for s in (-1, 1):
        o = Mesh(); y = [(-E - .02, .74), (-E + .10, .70), (-.80, .70), (-.55, .58), (.55, .58), (.80, .70), (E - .10, .70), (E + .02, .74), (E + .02, .86), (.95, .86), (.60, .80), (-.60, .80), (-.95, .86), (-E - .02, .86)]; k = len(y); V = np.array([(x, a, b) for x in (1.035, 1.165) for a, b in y]); wall(o, y, [], 1.165, 'guard'); wall(o, y, [], 1.035, 'under', face=-1); c = V.mean(0); F = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]; q = V[list(F[0])]; n = np.cross(q[2] - q[0], q[3] - q[1]); o.add(V, F if n[2] < 0 else [f[::-1] for f in F], 'guard')
        for e in (-A, A):
            box(o, (1.02, 1.20), (e - .15, e + .15), (R - .16, Q(R + .15, .72, .72)), 'axle', .02); [box(o, (1.05, 1.15), (e + u - .045, e + u + .045), (R - .10, .72), 'axle', 0) for u in (-.20, .20)] if not LOD[0] else None
            if not LOD[0]:
                disc(o, (1.20, e, R), .095, 'axle', (1, 0, 0), .25, 14); [o.put(lathe([(.062 + .012 * (j % 2), z) for j, z in enumerate(np.linspace(0, .22, 6))][::-1], 8, axis=2), 'under', at=(1.10, e + u, .52)) for u in (-.36, .36)]; [box(o, (1.03, 1.17), (e + u - .085, e + u + .085), (.495, .522), 'axle', 0) for u in (-.36, .36)]; box(o, (1.06, 1.14), (e - .44, e + .44), (.47, .50), 'axle', .006)
        for u in (-.24, .24): o.put(lathe([(.105 + .014 * (j % 2), z) for j, z in enumerate(np.linspace(0, .28, Q(7, 2, 2)))][::-1], Q(9, 6, 4), axis=2), 'under', at=(1.10, u, .60))
        box(o, (1.0, 1.22), (-.42, .42), (.86, .93), 'guard', .012); box(o, (1.160, 1.205), (-.95, -.45), (.40, .84), 'guard', .008); box(o, (1.160, 1.205), (.45, .95), (.40, .84), 'guard', .008)
        if not LOD[0]: rod(o, [(1.24, -.10, .90), (1.24, .62, .62)], [.035, .026], 'under', 8); rod(o, [(1.14, E - .06, .74), (1.14, E + .06, .30)], .022, 'guard', 6); [box(o, (.90, 1.10), (e - .05, e + .05), (R + .02, .76), 'under', 0) for e in (-E, E)]
        M.join(o, turned(s))
    for y in (-.32, .32): box(M, (-1.05, 1.05), (y - .10, y + .10), (.60, .78), 'under', 0)
    box(M, (-1.10, 1.10), (-.22, .22), (.80, .94), 'under', 0)
    if LOD[0] < 2: [box(M, (-1.05, 1.05), (e - .05, e + .05), (.72, .82), 'under', 0) for e in (-E, E)]; M.put(lathe([(0, .10), (.16, .10), (.20, .02), (.20, -.06)], Q(14, 6), axis=2), 'under', at=(0, 0, .997))
    if not LOD[0]: [box(M, (s * .885 - .05, s * .885 + .05), (e - .03, e + .03), (R - .15, .78), 'axle', 0) for s in (-1, 1) for e in (-A + R + .06, A - R - .06)]; [box(M, sorted((s * .93, s * 1.05)), (e - .03, e + .03), (.74, .78), 'under', 0) for s in (-1, 1) for e in (-A + R + .06, A - R - .06)]
    return M

# ---------- inside
def seat(M, x, y, s):
    """Seat, the passenger looks along s (photos 11, 12): moulded shell, cloth, blue hoop, arm"""
    z = FLOOR; R = np.array([[1, 0, 0], [0, 1, -.16 * s], [0, .16 * s, 1]])
    if LOD[0]: M.put(rbox((.44, .10, .74), 0), 'shell', R=R, at=(x, y - s * .24, z + .76)); box(M, (x - .21, x + .21), (y - .20, y + .22), (z, z + .46), 'cloth', 0); M.put(rbox((.40, .04, .66), 0), 'cloth', R=R, at=(x, y - s * .185, z + .78)); return
    M.put(rbox((.445, .055, .76), .024), 'shell', R=R, at=(x, y - s * .245, z + .77)); M.put(rbox((.400, .060, .66), .026), 'cloth', R=R, at=(x, y - s * .205, z + .80)); box(M, (x - .205, x + .205), (y - .21, y + .22), (z + .395, z + .47), 'cloth', 0); box(M, (x - .215, x + .215), (y - .22, y + .21), (z + .345, z + .397), 'shell', 0); box(M, (x - .045, x + .045), (y - .07, y + .07), (z, z + .35), 'leg', 0)
    e = y - s * .245 - s * .06; M.put(tube([(x - .12, e, z + 1.12), (x - .125, e - s * .012, z + 1.20), (x - .08, e - s * .02, z + 1.255), (x + .08, e - s * .02, z + 1.255), (x + .125, e - s * .012, z + 1.20), (x + .12, e, z + 1.12)], .0125, 4, caps=False), 'blue')
def room(M, kind):
    """Passenger room between the end walls; the cab lies in front of it"""
    L = LEN[kind]; y0, y1 = -L / 2 + .06, L / 2 - (1.50 if kind == 'cab' else .06); n = math.ceil((y1 - y0) / Q(1.25, 5)); e = np.linspace(y0, y1, n + 1)
    for a, b in zip(e, e[1:]): [M.add([(0, a, FLOOR), (s * LINING, a, FLOOR), (s * LINING, b, FLOOR), (0, b, FLOOR)], [(0, 1, 2, 3)], 'floor', np.tile([0, 0, 1.], (4, 1)), [(0, 0), (0, 192), (330, 192), (330, 0)]) for s in (-1, 1)]
    for y, s in ((y0, 1), (y1, -1)): M.add([(-LINING, y, FLOOR), (LINING, y, FLOOR), (LINING, y, 2.985), (1.35, y, 3.20), (.62, y, 3.45), (-.62, y, 3.45), (-1.35, y, 3.20), (-LINING, y, 2.985)], [tuple(range(8))], 'wall', np.tile([0, s, 0.], (8, 1))); q = y + s * .004; M.add([(-.40, q, FLOOR), (.40, q, FLOOR), (.40, q, 3.20), (-.40, q, 3.20)], [(0, 1, 2, 3)], 'arm', np.tile([0, s, 0.], (4, 1))); q = y + s * .008; M.add([(-.22, q, 2.1), (.22, q, 2.1), (.22, q, 2.95), (-.22, q, 2.95)], [(0, 1, 2, 3)], 'glass_far', np.tile([0, s, 0.], (4, 1)))
    for s in (-1, 1):
        o = Mesh(); h0, h1 = sorted((s * y0, s * y1)); run(o, [(0, 3.465), (.555, 3.465)], h0, h1, 'arm_dark'); run(o, [(.555, 3.465), (.56, 3.445), (.62, 3.445)], h0, h1, 'blue'); run(o, [(.62, 3.445), (1.08, 3.36), (1.36, 3.17), (LINING, 2.985)] if LOD[0] else [(.62, 3.445), (.84, 3.42), (1.08, 3.36), (1.25, 3.27), (1.38, 3.14), (LINING, 2.985)], h0, h1, 'white')
        k = math.ceil((h1 - h0) / Q(1.25, 6)); w = (h1 - h0) / k
        for i in range(k): rod(o, [(.90, h0 + i * w + .03, 3.375), (.90, h0 + (i + 1) * w - .03, 3.375)], .024, 'lamp_inside', 6)
        P, C = pieces(kind, s)
        for a, b, ends in P:
            a, b = max(a, h0), min(b, h1); u, v = a + (.18 if ends[0] else .05), b - (.18 if ends[1] else .05); m = int((v - u + .06) / .80)
            if m < 1: continue
            t = (v - u - .80 * m) / 2
            for i in range(m): [seat(o, x, u + t + .80 * i + .42, 1 if i < m / 2 else -1) for x in (1.205, .745)]
            if LOD[0]: continue
            box(o, (1.03, LINING), (a + .06, b - .06), (2.925, 2.937), 'teal', 0); rod(o, [(1.03, a + .06, 2.935), (1.03, b - .06, 2.935)], .012, 'steel', 5); [box(o, (1.02, LINING), (h - .018, h + .018), (2.90, 2.955), 'blue', 0) for h in np.linspace(a + .12, b - .12, max(2, round((b - a) / 1.42) + 1))]
            for h, q in ((a, ends[0]), (b, ends[1])):      # glass screen beside a door
                if q: c = h + (.05 if h == a else -.05); g = np.array([(LINING, FLOOR + .35), (.62, FLOOR + .35), (.62, FLOOR + 1.05), (.70, FLOOR + 1.35), (.90, FLOOR + 1.56), (LINING, FLOOR + 1.64)]); [sheet(o, g, [], lambda p, y=c + f * .003: np.c_[p[:, 0], np.full(len(p), y), p[:, 1]], (0, f, 0), 'train_glass') for f in (1, -1)]; rod(o, [(.62, c, FLOOR), (.62, c, 3.42)], .017, 'steel', 7); box(o, (.60, LINING), (c - .012, c + .012), (FLOOR + .30, FLOOR + .36), 'post', .004)
        if not LOD[0]: [(wall(o, [(c + f * .60 - .10, 2.35), (c + f * .60 + .10, 2.35), (c + f * .60 + .10, 2.50), (c + f * .60 - .10, 2.50)], [], LINING - .003, 'notice', lambda q, m=c + f * .60: np.c_[(m + .10 - q[:, 0]) * 1000, (2.50 - q[:, 1]) * 1000], -1)) for c in C for f in (1,)]
        M.join(o, turned(s))
def body(kind):
    M = Mesh(); L = LEN[kind]; [side(M, kind, s) for s in (1, -1)]; tail(M, -L / 2, -1); roof(M, kind); underneath(M, kind)
    if kind == 'cab': M.join(nose(), moved(0, L / 2))
    else: tail(M, L / 2, 1)
    if LOD[0] < 2: room(M, kind)
    return M
def brand():
    """The operator's sign on the black band, viewer's left, in the frame of the nose"""
    M = Mesh(); x = np.linspace(1.195, .720, Q(7, 4, 2)); t = np.linspace(0, 1, len(x)); d = Q(.0095, .006, .001); M.add(np.r_[fr(x, 2.905, d), fr(x, 3.125, d)], quads(2, len(x)), 'train_brand', np.tile([0, 1., 0], (2 * len(x), 1)), np.r_[np.c_[t, 0 * t], np.c_[t, 0 * t + 1]]); return M

# ---------- one level of the whole train
def place():
    """Middle of each car behind the nose of the first"""
    y, out = 0., []
    for k in CARS: out.append(y - LEN[k] / 2); y -= LEN[k] + GAP
    return out
def build(col, lod):
    global RND
    LOD[0] = lod; kit.COARSE[0] = lod > 0; RND = np.random.default_rng(3250); up = kit.empty(f'train_LOD{lod}', col, (0, 0, 0)); have = {}
    def obj(make, key, name, at, parent, turn=0):
        o = make().obj(name, col, at, parent, ground=None) if key not in have else kit.Mesh().obj(name, col, at, parent, share=have[key]); have.setdefault(key, o); o.rotation_euler[2] = turn; return o
    for i, (kind, y) in enumerate(zip(CARS, place()), 1):
        L = LEN[kind]; car = kit.empty(f'car{i}_{lod}', col, (0, y, 0)); car.parent = up; car.rotation_euler[2] = math.pi * (i == 4); car['length'] = L; n = lambda q: f'{q}_{i}_{lod}'; obj(lambda: body(kind), ('body', kind), n('body'), (0, 0, 0), car)
        if kind == 'cab': b = obj(brand, 'brand', f'brand_cp_{lod}' if i == 1 else f'brand_cp_rear_{lod}', (0, L / 2, 0), car)
        for p, y in enumerate(PIVOTS[kind], 1):
            g = obj(lambda: bogie(RADIUS[kind]), ('bogie', kind == 'motor'), f'bogie_{i}{p}_{lod}', (0, y, 0), car) if lod < 2 else None
            for w, e in enumerate((BASE / 2, -BASE / 2), 1):
                if lod < 2: o = obj(lambda: wheelset(RADIUS[kind]), ('wheel', kind == 'motor'), f'wheel_{i}{p}{w}_{lod}', (0, e, RADIUS[kind]), g); o['wheel_radius'] = RADIUS[kind]
        if lod == 2: continue
        for s in (1, -1):
            cs = pieces(kind, s)[1]
            for d in (1, -1): o = obj(lambda: leaves(cs, d), ('door', kind == 'cab', s if kind == 'cab' else 0, d), f'door_{"right" if s > 0 else "left"}_{"a" if d > 0 else "b"}_{i}_{lod}', (0, 0, 0), car, 0 if s > 0 else math.pi); o['open_metres'] = SLIDE * d * s
    return up

# ---------- materials, file, checks, pictures
def materials():
    m = kit.mat; s = m('train_skin', tex='train_c.webp', nrm='train_n.webp', orm='train_orm.webp', k=X.SLOPE); t = s.node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])      # red of the picture is the shade inside, only for the browser
    m('train_glass', (.012, .011, .008), .02, alpha=.62, two=True); m('train_brand', tex='train_brand_c.webp', rough=.35, clip=True)
    for n, c, r, e, st in (('head', (.42, .43, .43), .10, (1, .86, .62), 6), ('tail', (.26, .008, .008), .14, (1, .02, .012), 1.5), ('inside', (.62, .62, .58), .35, (1, .93, .80), .9)): m('lamp_' + n, c, r, emit=e, tex=None if n == 'inside' else 'train_lamp_c.webp')['lit_strength'] = float(st)
    s = m('sign_front', tex='train_sign_c.webp', rough=.4); t = s.node_tree; i = t.nodes['Principled BSDF'].inputs; t.links.new(next(q for q in t.nodes if q.type == 'TEX_IMAGE').outputs[0], i['Emission Color']); i['Emission Strength'].default_value = s['lit_strength'] = .35
MOST, CALLS = (160000, 40000, 6000), (80, 80, 8)
def check(col, lod):
    """Budget and size; then what moves: wheels on the rail, doors, bogies; loose pieces and faces that look the wrong way"""
    from mathutils.bvhtree import BVHTree; from types import SimpleNamespace as Part
    bpy.context.view_layer.update(); me = {o.name: o for o in col.objects if o.type == 'MESH'}; at = lambda n: np.array([me[n].matrix_world @ v.co for v in me[n].data.vertices]); tree = lambda n: BVHTree.FromPolygons(at(n).tolist(), [tuple(p.vertices) for p in me[n].data.polygons]); tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in me.items()}; bad = []; ok = lambda c, t: c or bad.append(t)
    V = np.concatenate([at(n) for n in me]); calls = sum(len(o.data.materials) for o in me.values()); print(f'LEVEL {lod} box', V.min(0).round(3), V.max(0).round(3), 'TRIANGLES', sum(tri.values()), 'DRAW CALLS', calls, {n: t for n, t in tri.items() if n[:4] != 'door' and n[:5] != 'wheel'}, 'one wheelset', tri.get(f'wheel_111_{lod}'), 'doors', sum(t for n, t in tri.items() if n[:4] == 'door'))
    ok(sum(tri.values()) <= MOST[lod], f'{sum(tri.values())} triangles'); ok(calls <= CALLS[lod], f'{calls} draw calls'); B = at(f'body_1_{lod}'); ok(abs(B[np.abs(B[:, 2] - 1.6) < .5][:, 0].max() - HW - .02) < .025, 'width'); ok(not [n for n, o in me.items() if (n[:5] == 'brand') != any(m.name == 'train_brand' for m in o.data.materials)], 'brand picture outside brand_*')
    if lod < 2:
        for n in me:
            if n[:5] == 'wheel': r = me[n]['wheel_radius']; p = at(n); q = np.array([v.co for v in me[n].data.vertices]); run_ = np.abs(np.abs(q[:, 0]) - TREAD - .03) < .025; ok(abs(p[run_][:, 2].min()) < .006, f'{n} stands at {p[run_][:, 2].min():.4f}')
        for i in (1, 2):
            b = tree(f'body_{i}_{lod}')
            for n in [n for n in me if n[:4] == 'door' and n[-4:] == f'_{i}_{lod}']:
                y = me[n].location.y
                for k in (0, .25, .5, .75, 1): me[n].location.y = y + me[n]['open_metres'] * k; bpy.context.view_layer.update(); h = b.overlap(tree(n)); P = at(f'body_{i}_{lod}'); ok(not h, f'{n} at {k} cuts the body {len(h)} times: {[P[list(me[f"body_{i}_{lod}"].data.polygons[a].vertices)].mean(0).round(2).tolist() for a, _ in h[:3]]}')
                me[n].location.y = y
            for g in (1, 2):      # rims clear of their own bogie
                for w in (1, 2): o = me[f'wheel_{i}{g}{w}_{lod}']; F = [tuple(p.vertices) for p in o.data.polygons if math.hypot(p.center.y, p.center.z) > .3 and abs(p.center.x) > .7]; h = tree(f'bogie_{i}{g}_{lod}').overlap(BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], F)); ok(not h, f'{o.name} rubs on its bogie {len(h)} times')
            for a in (8, -8):
                for g in (1, 2):
                    q = f'bogie_{i}{g}_{lod}'; me[q].rotation_euler[2] = math.radians(a); bpy.context.view_layer.update(); P = at(f'body_{i}_{lod}')
                    for n in (q, f'wheel_{i}{g}1_{lod}', f'wheel_{i}{g}2_{lod}'): h = b.overlap(tree(n)); ok(not h, f'{n} turned {a} cuts the body {len(h)} times: {[P[list(me[f"body_{i}_{lod}"].data.polygons[c].vertices)].mean(0).round(2).tolist() for c, _ in h[:3]]}')
                    me[q].rotation_euler[2] = 0
        bpy.context.view_layer.update()
    for i in (1, 2):
        c = Part(name=f'car {i} level {lod}', objects=[o for o in me.values() if o.name.split('_')[-2][0] == str(i) and o.name[:5] != 'brand' or i == 1 and o.name == f'brand_cp_{lod}'])
        print('LOOSE', c.name, *(l := kit.loose(c, (.008, .012, .03)[lod])), sep='\n  '); ok(not l, f'{len(l)} loose pieces')
        if lod == 2: continue      # some eyes of kit.facing stand inside a car this long, and level 2 is empty inside; tools/h.sh 2 looks from outside: .1 %
        try: print('FACING', *kit.facing(c), sep='\n  ')
        except AssertionError as x: bad.append(str(x))
    assert not bad, f'level {lod}\n' + '\n'.join(bad)
def write():
    """glb with every lamp dark; how strong each one burns is in userData.lit_strength"""
    import json, struct
    lamps = [m for m in bpy.data.materials if m.name[:5] == 'lamp_']
    for m in lamps: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.
    f = HERE / 'out/train.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n])
    for m in g['materials']:
        if m['name'][:5] == 'lamp_': m['emissiveFactor'] = [0, 0, 0]; m.get('extensions', {}).pop('KHR_materials_emissive_strength', 0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:]); kit.pack(f)
    for m in lamps: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.
    print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 6e6
SHOTS = dict(      # eye, target, width of the view in degrees, level, doors open; platform on the right side of the train, 1.10 m over the rail
    front3=((1.9, 3.0, 2.70), (-.05, -.1, 2.05), 62, 0, 0), front10=((3.3, 9.6, 2.75), (0, -1.0, 2.15), 32, 0, 0), side4=((5.5, -4.4, 2.75), (1.5, -4.4, 2.15), 74, 0, 0), door=((4.0, -7.7, 2.75), (1.1, -8.75, 2.25), 62, 0, 1), platform=((3.6, 5.5, 2.75), (1.6, -16, 2.35), 58, 0, 0), roof=((6.5, 9.5, 9.0), (0, -7, 3.6), 46, 0, 0), middle1=((13.5, 36, 2.75), (0, -8, 2.3), 24, 1, 0), far2=((26, 115, 2.75), (0, -20, 2.4), 12, 2, 0),
    long=((-15.0, 13.5, 1.9), (0, -17.5, 2.6), 52, 0, 0), track=((-4.2, 6.5, 1.65), (0, -3.5, 2.0), 52, 0, 0), under=((-4.6, -6.0, 1.5), (0, -5.2, 1.1), 78, 0, 0), joint=((5.0, -16.5, 2.75), (0, -21, 3.0), 62, 0, 0), close=((-.9, 1.9, 1.9), (-.1, 0, 1.5), 62, 0, 0), cab=((3.3, .6, 2.75), (1.2, -1.6, 2.2), 62, 0, 0), seats=((4.4, -11.3, 2.75), (0, -12.2, 2.3), 60, 0, 0), panto=((7, -16, 4.6), (0, -22, 4.4), 40, 0, 0))
def shots(names, C):
    os.environ['CYCLES_CONCURRENT_STATES_MAX'] = '1048576'; s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = 96; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 16; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes.new('ShaderNodeTexGradient'); c = t.nodes.new('ShaderNodeTexCoord'); r = t.nodes.new('ShaderNodeValToRGB'); q = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Generated'], q.inputs[0]); t.links.new(q.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .9; e = r.color_ramp.elements; e[0].position, e[0].color = .0, (.80, .82, .84, 1); e[1].position, e[1].color = .6, (.22, .40, .72, 1); t.nodes.remove(g)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.4; sun.data.angle = .009; sun.rotation_euler = (math.radians(48), 0, math.radians(140)); s.collection.objects.link(sun); stage = bpy.data.collections.new('stage'); s.collection.children.link(stage)
    for n, c, size, at, rough in (('ballast', (.16, .145, .125), (300, 400, .1), (0, -60, -.35), .95), ('rail', (.28, .26, .24), (.07, 300, .16), (.868, -60, -.08), .35), ('rail', 0, (.07, 300, .16), (-.868, -60, -.08), 0), ('platform', (.36, .34, .31), (8, 95, 1.3), (5.705, -40, .45), .8), ('edge', (.55, .53, .49), (.30, 95, .012), (1.86, -40, 1.103), .8), ('wall', (.42, .40, .36), (.3, 120, 5), (-14, -40, 2), .9)):
        if c: m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i[0].default_value = (*c, 1); i['Roughness'].default_value = rough
        v, f, _ = rbox(size, 0, at); d = bpy.data.meshes.new(n); d.from_pydata(v.tolist(), [], f); d.materials.append(bpy.data.materials[n]); stage.objects.link(bpy.data.objects.new(n, d))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; out = HERE / 'cache/train/new'; out.mkdir(parents=True, exist_ok=True)
    for n in names:
        eye, to, wide, lod, opened = SHOTS[n]; cam.location = eye; cam.rotation_euler = (kit.Vector(to) - kit.Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(wide); cam.data.clip_end = 600; [setattr(c, 'hide_render', i != lod) for i, c in enumerate(C)]
        moved_ = [(o, o['open_metres']) for o in C[lod].objects if opened and 'open_metres' in o and '_right_' in o.name]
        for o, m in moved_: o.location.y += m
        s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', n)
        for o, m in moved_: o.location.y -= m
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; materials(); C, wrong = [], []
    def go(f, *x):      # one fault does not cost the rest of a run that waited for its turn
        try: f(*x)
        except Exception as e: traceback.print_exc(); wrong.append(f'{f.__name__}: {e}')
    for lod in range(3): c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); C.append(c); go(build, c, lod); go(check, c, lod)
    if '--quick' not in a: go(write)
    if '--shots' in a: go(shots, a[a.index('--shots') + 1].split(','), C)
    assert not wrong, '\n'.join(wrong)
