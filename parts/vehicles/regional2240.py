# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Regional electric train, CP series 2240: end car with cab, middle car with pantograph, end car turned round; ribbed steel, yellow front. Frame of a car and names as in train.py (+Y its front, x > 0 its right side, z 0 top of the rail, a side built once for x > 0 and turned round), tools, seats, bogies, roof boxes from train.py and train2.py with the sizes below. Measures, look and state: REGIONAL.md
    uv run --with numpy --with pillow python parts/vehicles/tex_regional2240.py      first, once
    python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/regional2240.py -- [--quick] [--shots p1,side]      builds, checks, writes out/regional.glb (--quick: does not) and pictures into cache/regional/new"""
import json, math, pathlib, sys, traceback
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, tex_regional2240 as X, train2 as S, train as T
from kit import lathe, quads, rbox, thin, unit
from surf import Curve, normal, rmax, spline
from train import LOD, Mesh, Q, box, disc, loft, moved, rect, rim, rod, sheet, strip, turned, wall
OUT, NEW = HERE / 'out/regional.glb', HERE / 'cache/regional/new'

HW, FLOOR, GAP, LINING, CREST = 1.605, 1.25, .45, 1.50, 3.90
LEN = dict(cab=23.345, middle=22.88); CARS = ('cab', 'middle', 'cab'); TOTAL = 70.47
DOORS = dict(cab=(7.97, 15.52), middle=(11.72,))      # middles from the front end, the same on both sides
PORTAL = dict(cab=((7.10, 9.13), (14.52, 16.43)), middle=((10.88, 12.52),))      # steel round each door, from window to window
WINDOWS = dict(cab=((.45, 7.08, .53, 6.57, (1.31, 1.91, 2.39, 3.52, 5.10)), (9.15, 14.50, 9.20, 14.45, (10.95, 12.72)), (16.45, 23.20, 16.50, 23.15, (18.15, 19.80, 21.50))), middle=((.41, 10.86, .46, 10.45, (2.10, 3.75, 5.40, 7.05, 8.75)), (12.54, 22.45, 13.18, 22.40, (15.0, 16.85, 18.70, 20.55))))      # black frame from, to; glass from, to; joints
PIVOTS = dict(cab=(8.27, -8.63), middle=(8.19, -8.19)); BASE, RADIUS, TREAD = 2.70, dict(cab=.46, middle=.46), .885
Z_FRAME, Z_GLASS, LEAF, Z_LEAF, STEP = (2.03, 2.96), (2.07, 2.915), .585, (1.00, 3.03), 1.755      # window heights, half a leaf, its foot and top, outer edge of the step
ZT = Curve([(0, CREST), (.5, 3.875), (.94, 3.81), (1.2, 3.745), (1.7, 3.60)], .05); ZS = Curve([(0, 3.92), (.5, 3.905), (.94, 3.865), (1.2, 3.81), (1.7, 3.66)], .05)      # top of the steel body, of the yellow shell
LEAN = Curve([(1.1, .13), (1.30, .07), (1.45, .025), (1.65, 0), (1.85, .005), (2.03, .035), (2.4, .05), (3.15, .055), (3.4, .06), (3.6, .085), (3.9, .17)], .03)
SHELL = 1.640; XS = 1.32                    # half width of the yellow shell, seam between front panel and corner
def ax(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); return np.abs(x), y, z
def section(p): x, y, z = ax(p); return rmax(x - HW, (z - ZT(x)) * .97, .5)
def cap(p): x, y, z = ax(p); return rmax(x - SHELL, (z - ZS(x)) * .97, .45)
def front(p): x, y, z = ax(p); return rmax(cap(p), (y + .028 * x * x + LEAN(z)) * .97, .34)
def unroll(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); d = np.maximum(-y - .15, 0); a = np.abs(x); return np.c_[(X.FRONT_W - (a + .5 * d * np.clip((a - 1.3) / .3, 0, 1)) * np.sign(x + 1e-9)) * X.FRONT_PX, (X.FRONT_TOP - z - .35 * d * np.clip((z - 3.3) / .4, 0, 1)) * X.FRONT_PX]
def doors(kind, s): return sorted(s * (LEN[kind] / 2 - d) for d in DOORS[kind])
for M_ in (T, S):      # the shared tools read these from their own module; the other trains, run on their own, are not touched
    for k, v in dict(X=X, HW=HW, FLOOR=FLOOR, GAP=GAP, LINING=LINING, CREST=CREST, LEN=LEN, CARS=CARS, DOORS=DOORS, PIVOTS=PIVOTS, BASE=BASE, RADIUS=RADIUS, TREAD=TREAD, ZT=ZT, section=section, front=front, unroll=unroll, doors=doors).items(): setattr(M_, k, v)
fr, outline, hit, band = T.fr, T.outline, T.hit, S.band
def flat(M, q, mat, n, uv=None):
    """One flat face that looks along n. It starts at the corner where Mesh.add, which judges a face by four of its corners, cannot mistake its side"""
    q = np.array(q, float); k = len(q); way = lambda i: np.cross(q[(i + 2) % k] - q[i], q[i - 1] - q[(i + 1) % k]) @ n; new = sum(np.cross(q[i], q[(i + 1) % k]) for i in range(k)) @ n; i = max(range(k), key=lambda i: way(i) * np.sign(new)); M.add(q, [tuple((i + j) % k for j in range(k))], mat, np.tile(np.array(n, float), (k, 1)), uv)

# ---------- sides, built for x > 0, h along the car
SKIRT = np.array([(1.605, 1.20), (1.595, 1.05), (1.57, .90), (1.53, .78), (1.46, .66)])
def low_profile():
    """Ribbed sheet with its moulding at the foot and the belt at the top, z 1.20 to 2.03"""
    if LOD[0]: return [(HW, X.Z_MOULD), (HW, X.Z_BELT)]
    p = [(HW - .004, X.Z_MOULD), (HW + .012, X.Z_MOULD + .010), (HW + .016, X.Z_MOULD + .030), (HW + .010, X.Z_MOULD + .054), (HW, X.Z_MOULD + .060)]
    for k in range(X.RIBS): z = X.RIB0 + k * X.RIB; p += [(HW, z - .017), (HW + .008, z - .009), (HW + .010, z + .003), (HW, z + .015)]
    return p[:-1] + [(HW, 1.956), (HW + .010, 1.961), (HW + .012, 2.022), (HW, X.Z_BELT)]
def skirt_profile(foot):
    """The curved lower sheet from height foot up, and the pixel row of each point"""
    p = np.c_[np.interp(np.linspace(0, 1, 291), np.linspace(0, 1, 5), SKIRT[:, 0]), np.interp(np.linspace(0, 1, 291), np.linspace(0, 1, 5), SKIRT[:, 1])]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = unit(np.gradient(p, axis=0)); n = np.c_[-t[:, 1], t[:, 0]]; end = np.interp(-foot, -p[:, 1], s); at = [0., .034]
    if LOD[0] == 0:
        for k in range(13): c = .055 + k * X.RIB_L; at += [c - .015, c - .003, c + .009, c + .017]
    else: at = [*np.linspace(0, end, Q(0, 5, 3))]
    at = np.array([a for a in at if a < end - .004] + [end]); up = np.array([[0, .010, .008, 0][(i - 2) % 4] if LOD[0] == 0 and 2 <= i < len(at) - 1 else 0 for i in range(len(at))]); q = np.stack([np.interp(at, s, p[:, i]) + up * np.interp(at, s, n[:, i]) for i in (0, 1)], -1); return np.r_[q[::-1], [(HW - .006, X.Z_MOULD + .025)]], np.r_[at[::-1] * X.PX, 0]      # its top tucked behind the ribbed sheet
def roof_profile():
    """Section of the ribbed roof from the band up to the middle, and the length along it"""
    q = outline(X.Z_GUT)
    if LOD[0] == 0: m = np.searchsorted(-q[:, 0], -.88); r, t = T.ribs(q[:m + 1], .040, .009); q = np.r_[r, thin(np.c_[q[m:], 0 * q[m:, 0]], .002, .6)[1:, :2]]; t = np.r_[t, t[-1] + np.cumsum(np.linalg.norm(np.diff(q[len(r) - 1:], axis=0), axis=1))]
    else: q = thin(np.c_[q, 0 * q[:, 0]], Q(0, .006, .02), .6)[:, :2]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    q[0] = HW, X.Z_GUT; return q, t
def shut(M, prof, h, k, mat, deep=.03):
    """Closes the end of a profiled sheet at h, looks along k"""
    p = np.array(prof, float); n = len(p); M.add(np.r_[np.c_[p[:, 0], np.full(n, h), p[:, 1]], np.c_[p[:, 0] - deep, np.full(n, h), p[:, 1]]], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat, np.tile([0, k, 0.], (2 * n, 1)))
def well(c): return c - .66, c + .66
def side(M, kind, s):
    o = Mesh(); L = LEN[kind]; C = doors(kind, s); cab = kind == 'cab'; at = lambda v: s * (L / 2 - v); srt = lambda a, b: tuple(sorted((at(a), at(b)))); P = sorted(srt(*q) for q in PORTAL[kind]); full = srt(.38 if cab else 0, L); near = LOD[0] == 0
    # ribbed sheet, yellow band and skirt between the doors, roof
    cut = [full[0], *(v for q in P for v in q), full[1]]; low, bz = low_profile(), [(HW, 2.960), (HW + .012, 2.965), (HW + .014, 2.990), (HW + .006, 2.997), (HW + .012, 3.004), (HW + .010, 3.028), (HW, 3.033), (HW, X.Z_GUT)] if near else [(HW, 2.96), (HW, X.Z_GUT)]
    for a, b in zip(cut[::2], cut[1::2]): band(o, low, a, b, 'rib', [(X.Z_BELT - z) * X.PX for _, z in low]); band(o, bz, a, b, 'band', [(X.Z_GUT - z) * X.PX for _, z in bz]); [shut(o, p, h, k, 'steel') for p in (low, bz) for h, k in ((a, -1), (b, 1)) if LOD[0] == 0]
    ways = [(.38, 7.31, .665), (8.63, 14.86, .665), (16.18, 17.4, .665), (17.4, L, .76)] if cab else [(0, 1.25, .665), (1.25, 5.0, 1.02), (5.0, 11.06, .665), (12.38, L - 5.0, .665), (L - 5.0, L - 1.25, 1.02), (L - 1.25, L, .665)]
    for a, b, foot in ways:
        a, b = srt(a, b); q, v = skirt_profile(foot); band(o, q, a, b, 'skirt', v); 
        if LOD[0] == 2: continue
        i = q[np.linspace(0, len(q) - 1, 6).astype(int)] - (.022, 0); strip(o, np.c_[i[:, 0], np.full(6, a), i[:, 1]], np.c_[i[:, 0], np.full(6, b), i[:, 1]], 'under', (-5, (a + b) / 2, 1.3)); strip(o, [(q[0, 0], a, q[0, 1]), (q[0, 0], b, q[0, 1])], [(i[0, 0], a, i[0, 1]), (i[0, 0], b, i[0, 1])], 'under', (q[0, 0], (a + b) / 2, -5))
        for h, k in ((a, -1), (b, 1)): shut(o, q, h, k, 'arm_dark')      # its ends
        if near:
            for h in np.arange(a + .55, b - .2, 1.93):      # curved hinges
                for d in (0, .34): z = np.linspace(1.12, max(foot + .02, .70), 5); x = np.interp(-z, -SKIRT[:, 1], SKIRT[:, 0]) + .013; [strip(o, np.c_[x, np.full(5, h + d - .012), z], np.c_[x, np.full(5, h + d + .012), z], 'arm_dark', (9, h + d, 1)), [strip(o, np.c_[x, np.full(5, h + d + e_), z], np.c_[x - .012, np.full(5, h + d + e_), z], 'arm_dark', (1.5, h + d + 9 * e_, 1)) for e_ in (-.012, .012)]]
    q, t = roof_profile()
    band(o, np.r_[[(HW - .003, X.Z_GUT - .02)], q], *srt(1.0 if cab else 0, L), 'roof', np.r_[0, t / t[-1] * 296])      # its foot tucked behind the band: no slit at the joint
    if near: band(o, [(HW - .002, X.Z_GUT - .010), (HW + .010, X.Z_GUT - .006), (HW + .010, X.Z_GUT + .004), (HW - .004, X.Z_GUT + .010)], *full, 'metal', [40, 34, 30, 20]); rod(o, [(1.02, at(3.9 if cab else 1.0), 3.79), (1.02, at(L - .3), 3.79)], .014, 'arm_dark', 5)
    # windows: steel behind their frames, frames with panes, lining
    W = [(srt(a, b), srt(c, d), sorted(at(j) for j in J), a) for a, b, c, d, J in WINDOWS[kind]]
    for a, b in zip(cut[::2], cut[1::2]): F = [np.array([(w[0][0], 2.034), (w[0][1], 2.034), (w[0][1], 2.956), (w[0][0], 2.956)]) for w in W if a - .1 < w[0][0] < b]; wall(o, [(a, 2.03), (b, 2.03), (b, 2.96), (a, 2.96)], F, HW, 'metal', lambda q: np.c_[(q[:, 0] - a) * 400 % 4000, 4 + (q[:, 1] - 2.03) * 50])
    for w in W: window(o, *w[:3], cab and w[3] < 1, s)
    if LOD[0] < 2:
        G = [w[1] for w in W]; hole = lambda a, b: rect(a, b, *Z_GLASS, Q(.05, .03, 0)); D = [rect(c - .56, c + .56, FLOOR + .02, 3.0, .02) for c in C]; x0, x1 = srt(2.86 if cab else .06, L - .06); inner = [hole(max(a, x0 + .02), min(b, x1 - .02)) for a, b in G]
        wall(o, [(x0, FLOOR), (x1, FLOOR), (x1, 3.22), (x0, 3.22)], inner + D, LINING, 'wall', face=-1); [rim(o, [(q, HW - .067), (q, LINING)], 'dark_in') for q in D]
        if cab: x0, x1 = srt(.50, 2.85); a, b = next(g for g, w in zip(G, W) if w[3] < 1); wall(o, [(x0, FLOOR), (x1, FLOOR), (x1, 3.22), (x0, 3.22)], [hole(max(a, x0 + .02), min(b, x1 - .02))], LINING, 'dark_in', face=-1); box(o, (LINING - .02, HW - .001), srt(2.82, 2.905), (2.035, 2.955), 'inkblack', 0)      # end of the cab's back wall at the pane
    for c in C: door(o, c, next(q for q in P if q[0] < c < q[1]))
    # small things on the band: black grilles beside the doors, box with the destination, number
    v = lambda h, w, z0, z1, m, t=.02: box(o, (HW - .004, HW + t), (h - w / 2, h + w / 2), (z0, z1), m, .004)
    if LOD[0] < 2:
        for a, b in P: [(v(h, .10, 3.075, 3.205, 'steel', .016), wall(o, [(h - .048, 3.077), (h + .048, 3.077), (h + .048, 3.203), (h - .048, 3.203)], [], HW + .017, 'louvre', lambda q: np.c_[(q[:, 0] - h + .048) / .096 * 280, (3.203 - q[:, 1]) / .126 * 94])) for h in (a - .10, b + .10) if full[0] + 1 < h < full[1] - 1]
        for d in ((11.8,) if cab else (5.4, 17.5)): v(at(d), 1.20, 3.045, 3.245, 'inkblack', .028); wall(o, [(at(d) - .56, 3.07), (at(d) + .56, 3.07), (at(d) + .56, 3.22), (at(d) - .56, 3.22)], [], HW + .0285, 'glass_far')
        h = at(4.2 if cab else 9.0); wall(o, [(h - .42, 3.085), (h + .42, 3.085), (h + .42, 3.185), (h - .42, 3.185)], [], HW + .002, 'plate', lambda q: np.c_[(q[:, 0] - h + .42) / .84 * 420, (3.185 - q[:, 1]) * 500])
        for a, b in P:      # cut corners of the black fields beside the doors
            for h, k in ((a, -1), (b, 1)): x = HW + .0145; q = [(x, h, 2.958), (x, h + k * .125, 2.958), (x, h + k * .008, 2.80), (x, h, 2.80)]; flat(o, q, 'metal', (1, 0, 0)); strip(o, q[1:3], [(HW + .01, *q_[1:]) for q_ in q[1:3]], 'metal', (HW, h + k, 2.0))
    if cab: mirror(o, at)
    M.join(o, turned(s))
def window(o, F, G, J, film, s):
    if LOD[0] == 2: wall(o, [(F[0] - .02, 2.02), (F[1] + .02, 2.02), (F[1] + .02, 2.97), (F[0] - .02, 2.97)], [], HW + .004, 'glass_far', lambda q: 20 + (q - q.min(0)) * 20); return
    O, I = rect(*F, 2.031, 2.959, Q(.03, .02)), rect(*G, *Z_GLASS, Q(.05, .03, 0)); e = np.array([(F[0], 2.031), (F[1], 2.031), (F[1], 2.959), (F[0], 2.959)]); rim(o, [(e, HW - .002), (e, HW + .012)], 'inkblack'); wall(o, e, [I], HW + .012, 'inkblack'); rim(o, [(I, HW + .012), (I, HW + .003)], 'inkblack'); rim(o, [(I, HW + .003), (I, LINING)], 'dark_in' if film else 'wall')
    E = [G[0], *J, G[1]]; r = np.random.default_rng(int(abs(G[0]) * 100) + 7)      # each pane mirrors the platform a little differently
    for a, b in zip(E, E[1:]):
        k = Q(4, 2); h, z = np.meshgrid(np.linspace(a, b, k), np.linspace(*Z_GLASS, k), indexing='ij'); n = np.c_[np.ones(k * k), r.normal(0, .004) + r.normal(0, .002, k * k), r.normal(0, .004) + r.normal(0, .002, k * k)]; o.add(np.c_[np.full(k * k, HW + .003), h.ravel(), z.ravel()], quads(k, k), 'train_glass', unit(n))
    for j in J: box(o, (HW - .02, HW + .007), (j - .009, j + .009), Z_GLASS, 'seal', 0)
    if film: h = min((F[0], G[0]), (G[1], F[1]), key=lambda q: abs(q[1] - q[0] - .51)); wall(o, [(h[0] + .005, 2.034), (h[1] - .005, 2.034), (h[1] - .005, 2.956), (h[0] + .005, 2.956)], [], HW + .0135, 'film', lambda q: np.c_[(q[:, 0] - h[0]) / .51 * 206, (2.96 - q[:, 1]) * 400])
    if film and LOD[0] == 0: j = sorted(J, key=lambda v: abs(v - (G[0] if s < 0 else G[1]))); a, b = sorted(j[:2]); [box(o, (HW - .010, HW + .010), h_, z_, 'inkblack', .002) for h_, z_ in (((a, a + .035), (2.10, 2.88)), ((b - .035, b), (2.10, 2.88)), ((a, b), (2.085, 2.12)), ((a, b), (2.86, 2.895)))]      # driver's window
def door(o, c, P):
    """Steel portal, yellow leaf set back in it, dark well with the yellow step under the leaf"""
    e, (z0, z1), a, b = LEAF, Z_LEAF, *well(c); x = HW - .028; near = LOD[0] == 0; O = [(P[0], 1.20), (a, 1.20), (c - e, 1.20), (c - e, z1), (c + e, z1), (c + e, 1.20), (b, 1.20), (P[1], 1.20), (P[1], X.Z_GUT), (P[0], X.Z_GUT)]; m = lambda q: np.c_[(q[:, 0] - P[0]) * 400, 3 + (X.Z_GUT - q[:, 1]) * 26]
    wall(o, O, [], HW, 'metal', m); strip(o, [(HW, c - e, 1.20), (HW, c - e, z1), (HW, c + e, z1), (HW, c + e, 1.20)], [(x - .01, c - e, 1.20), (x - .01, c - e, z1), (x - .01, c + e, z1), (x - .01, c + e, 1.20)], 'seal', (HW, c, 2)); uv = lambda q: np.c_[(q[:, 0] - c + e) / (2 * e) * 386, (z1 - q[:, 1]) / (z1 - z0) * 670]
    leaf = [(c - e - .002, z0), (c + e + .002, z0), (c + e + .002, z1 + .002), (c - e - .002, z1 + .002)]
    if LOD[0] == 2: wall(o, leaf, [], x, 'leaf', uv); wall(o, [(c - .33, 2.08), (c + .33, 2.08), (c + .33, 2.91), (c - .33, 2.91)], [], x + .008, 'glass_far', lambda q: 60 + (q - q.min(0)) * 30)
    else:
        w = rect(c - .35, c + .35, 2.06, 2.93, Q(.17, .15), n=8); g = lambda d: w + unit(w - w.mean(0)) * d; wall(o, leaf, [w], x, 'leaf', uv); wall(o, leaf, [w], x - .04, 'arm', face=-1); rim(o, [(w, x), (w, x - .04)], 'seal'); k = np.random.default_rng(int(abs(c) * 10)).normal(0, .005, 2); sheet(o, w, [], lambda q: np.c_[np.full(len(q), x - .008), q], unit([1, *k]), 'train_glass')
        if near: rim(o, [(g(.026), x - .001), (g(.023), x + .006), (g(.004), x + .006), (w, x - .009)], 'stick'); box(o, (x - .002, x + .012), (c + .47, c + .50), (1.95, 2.25), 'steel', .003); box(o, (HW - .004, HW + .012), (c + .70, c + .78), (2.02, 2.16), 'silver', .006); disc(o, (HW + .012, c + .74, 2.09), .014, 'red', (1, 0, 0), .3, 8); [box(o, (HW - .002, HW + .010), (h - .012, h + .012), (1.20, 3.10), 'steel', .003) for h in (c - e - .03, c + e + .03)]
    for h in (c - e - .0375, c + e + .0375): box(o, (1.40, HW + .002), (h - .0375, h + .0375), (.70, 1.205), 'steel', 0)      # posts down to the step
    t = 1.33; y = (c - e, c + e); strip(o, [(t, a, .66), (t, b, .66)], [(t, a, 1.28), (t, b, 1.28)], 'well', (9, c, 1)); flat(o, [(t, y[0], z0), (x, y[0], z0), (x, y[1], z0), (t, y[1], z0)], 'under', (0, 0, -1)); [strip(o, [(t, h, .66), (t, h, 1.21)], [(HW - .03, h, .66), (HW - .03, h, 1.21)], 'well', (1.5, c, 1)) for h in (a, b)]
    box(o, (t - .01, STEP), (c - .645, c + .645), (.662, .700), 'step', .006)
    if near: [box(o, (1.36, 1.44), (c + u - .02, c + u + .02), (.60, .67), 'arm_dark', 0) for u in (-.5, .5)]
def mirror(o, at):
    """Black box beside the driver's window"""
    y = sorted((at(.44), at(1.16))); q = np.array([(HW + .010, 0), (HW + .10, .06), (HW + .13, .16), (HW + .13, .46), (HW + .010, .66)]) if LOD[0] < 2 else np.array([(HW, 0), (HW + .13, .16), (HW + .13, .46), (HW, .66)]); h = at(.44) + (q[:, 1] if at(1.16) > at(.44) else -q[:, 1]); z0, z1 = 2.44, 2.92; n = len(q); V = np.r_[np.c_[q[:, 0], h, np.full(n, z0)], np.c_[q[:, 0], h, np.full(n, z1)]]; o.add(V, S_out([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)] + [tuple(range(n)), tuple(range(n, 2 * n))], V), 'black')
def S_out(F, V):
    """Faces of a convex piece turned outwards"""
    c = np.asarray(V).mean(0); out = []
    for f in F: q = np.asarray(V)[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); out.append(f if n @ (q.mean(0) - c) > 0 else f[::-1])
    return out

# ---------- cab end, about the middle of the nose at rail height; x > 0 and mirrored
def XL(): return Q([0, .18, .36, .53, .65, .77, .89, 1.01, 1.13, 1.24, XS], [0, .36, .53, .89, 1.24, XS], [0, .7, 1.24, XS])
def ZL(): return Q([1.28, 1.37, 1.47, 1.56, 1.65, 1.75, 1.86, 1.976, 2.03], [1.28, 1.37, 1.56, 1.75, 2.03], [1.28, 1.65, 2.03])
def skin(M, P, holes=()):
    """Piece of the front seen from ahead, outline and holes in (x, z)"""
    n0 = M.count; sheet(M, P, holes, lambda q: fr(q[:, 0], q[:, 1]), (0, 1, 0), 'front', lambda q: unroll(fr(q[:, 0], q[:, 1]))); M.n[-1] = normal(front, M.v[-1])
def shell(Y, o):
    near = LOD[0] == 0; xl, zl = XL(), ZL(); lamps = LOD[0] < 2; cell = (.53, 1.24, 1.37, 1.75)
    p = np.array([fr(x, zl) for x in xl]); q = p.reshape(-1, 3); n = len(zl); F = [f for f in quads(len(xl), n) if not (lamps and cell[0] < q[list(f)][:, 0].mean() < cell[1] and cell[2] < q[list(f)][:, 2].mean() < cell[3])]; Y.add(q, F, 'front', normal(front, q), unroll(q))
    if lamps:
        a = [v for v in xl if cell[0] <= v <= cell[1]]; b = [v for v in zl if cell[2] <= v <= cell[3]]; P = [(v, b[0]) for v in a] + [(a[-1], v) for v in b[1:]] + [(v, b[-1]) for v in a[::-1][1:]] + [(a[0], v) for v in b[::-1][1:-1]]; k = Q(28, 12); w = -np.arange(k) * 2 * np.pi / k; u = np.c_[np.cos(w), np.sin(w)]; skin(Y, P, [(x, z) + u[::-1] * d for x, z, r, d in X.LAMPS.values()])
        for name, (x, z, r, d) in X.LAMPS.items():
            R = [(d, 0), (d * .95, .005), (r * 1.14, .040), (r * 1.03, .064)] if near else [(d, 0), (r * 1.03, .064)]; at = lambda e, b: fr(*((x, z) + u * e).T, b); loft(Y, [at(e, b) for e, b in R], 'front', np.concatenate([unroll(at(e, 0)) for e, _ in R])); c = fr(x, z, .056)[0]; no = normal(front, fr(x, z))[0]; disc(o, c, r * Q(1.06, 1.14, 1), dict(head='lamp_head', amber='amber', red='lamp_tail')[name], no, .30 if name != 'head' else .16, 18, None if name == 'amber' else .5 * (name == 'red'))
    else: [disc(o, fr(x, z, -.004)[0], r, dict(head='lamp_head', amber='amber', red='lamp_tail')[k], normal(front, fr(x, z))[0], side=None if k == 'amber' else .5 * (k == 'red')) for k, (x, z, r, d) in X.LAMPS.items()]
    # frame of the big window; every line runs from the middle of the top over the side to the middle of the foot
    zr = Q([3.15, 3.06, 3.02, 2.75, 2.4, 2.11, 2.07, 2.03], [3.15, 3.02, 2.5, 2.09, 2.03], [3.15, 2.5, 2.03]); W0 = np.array([(x, 3.15) for x in xl] + [(XS, z) for z in zr[1:-1]] + [(x, 2.03) for x in xl[::-1]]); m = len(xl)
    def ring(w, z0, z1, r):
        q = np.c_[W0[:, 0] * (w - r) / 1.24, np.clip(W0[:, 1], z0, z1)]; q[m:-m] = np.c_[np.full(len(q) - 2 * m, w), np.interp(W0[m:-m, 1], [min(W0[m:-m, 1]), max(W0[m:-m, 1])], [z0 + r, z1 - r]) if len(q) - 2 * m > 1 else (z0 + z1) / 2]; k = r * .293; q[m - 1] = w - k, z1 - k; q[-m] = w - k, z0 + k; return q
    pt = lambda q, d: fr(q[:, 0], q[:, 1], d); R0, R1, R2, G = ring(1.278, 2.043, 3.050, .05), ring(1.262, 2.056, 3.036, .05), ring(1.215, 2.075, 3.010, .04), ring(1.150, 2.125, 2.955, .04)
    a = np.r_[pt(W0, 0), pt(R0, 0)]; k = len(W0); Y.add(a, quads(2, k), 'front', normal(front, a), unroll(a)); r = [(R0, 0), (R1, .014), (R2, .105)] if near else [(R0, 0), (R2, .105)]; loft(Y, [pt(q, d) for q, d in r], 'front', np.concatenate([unroll(pt(q, 0)) for q, _ in r]), shut=False); loft(o, [pt(R2, .105), pt(G, .108), pt(G, .118)], 'inkblack', shut=False); lamps and loft(o, [pt(G, .1185), pt(ring(1.25, 2.05, 3.05, .04), .1185)], 'dark_in', shut=False)      # the same border from inside
    top, bot = G[:m], G[-m:][::-1]
    if lamps: g = np.r_[pt(top, .117), pt(bot, .117)]; sheet(o, G, [], lambda q: pt(q, .117), (0, 1, .02), 'train_glass_front'); M_ = o.n[-1]; M_[:] = normal(front, fr(o.v[-1][:, 0], np.clip(o.v[-1][:, 2], 2.2, 2.9)))
    else: sheet(o, G, [], lambda q: pt(q, .117), (0, 1, .02), 'glass_far', lambda q: 20 + (q - q.min(0)) * 40)
    y = float(fr(.415, 2.5, .112)[0, 1]); box(o, (.385, .445), (y - .03, y + .022), (2.11, 2.97), 'inkblack', 0)
    # corner and dome: columns from the front panel's edge to the back edge of the shell
    A = np.r_[W0[:m], np.tile([XS, 3.15], (Q(11, 6, 4), 1)), W0[m:m + len(zr) - 2], [(XS, z) for z in zl[::-1]]]; na, nd = m, Q(11, 6, 4); E = []
    th = np.radians(np.linspace(90, 25, na + nd - Q(6, 3, 2)))
    for t in th: E.append(hit(cap, (0, -(1.43 + .29 * (math.degrees(t) - 25) / 65), 2.6), [[math.cos(t), 0, math.sin(t)]])[0])
    for h, z in Q([(1.425, 3.29), (1.40, 3.235), (1.35, 3.21), (1.24, 3.205), (.80, 3.205), (.45, 3.205)], [(1.41, 3.24), (1.24, 3.205), (.45, 3.205)], [(1.41, 3.215), (.45, 3.205)]): E.append(hit(cap, (0, -h, z), [[1., 0, 0]])[0])
    for x, z in A[na + nd:]: E.append(hit(cap, (0, -.43, min(z, 3.195)), [[1., 0, 0]])[0])
    E = np.array(E); assert len(E) == len(A), (len(E), len(A)); P0 = fr(*A.T); zo = np.where(E[:, 2] > 3.21, 2.6, np.where(E[:, 2] > 3.2, Q(2.6, 2.6, 2.75), np.minimum(A[:, 1], 3.0))); O = np.c_[0 * zo, np.full(len(zo), -1.3), zo]; d0, d1 = unit(P0 - O), unit(E - O); w = np.arccos(np.clip((d0 * d1).sum(1), -1, 1))[:, None]; rows = []
    for t in np.linspace(0, 1, Q(17, 8, 4)): rows.append(hit(front, O, (np.sin((1 - t) * w) * d0 + np.sin(t * w) * d1) / np.sin(w)))
    rows[0], rows[-1] = P0, E; V = np.concatenate(rows); V[np.abs(V[:, 0]) < 1e-6, 0] = 0; Y.add(V, quads(len(rows), len(A)), 'front', normal(front, V), unroll(V))
    t = np.gradient(E, axis=0); nc = normal(cap, E * (1, 0, 1)); back = E - nc * np.where(E[:, 2:] > 3.21, .13, .055); f = E - rows[-2]; nn = unit(np.cross(t, nc)); nn *= np.sign((nn * f).sum(1))[:, None]; o.add(np.r_[E, back], quads(2, len(E)), 'edge', np.r_[nn, nn])
    return E
def hood(o):
    """Black hood over the shell with the destination sign; returns the sign's pane for both halves"""
    near = LOD[0] == 0; deep = Q(-.05, -.05, -.12); f = np.array(Q([0, .2, .4, .6, .8, .92, .985, 1], [0, .4, .8, 1], [0, .5, 1])); wide = Curve([(3.0, .835), (3.145, .845), (3.56, .888), (3.65, .90), (3.83, .94), (4.2, .94)], .02); out = Q(.040, .040, .070); on = lambda p, d=out: p + normal(front, p) * d; up = lambda x, z, d=out: on(fr(x, z), d); xs = f * wide(3.56); first = up(xs, 3.56); a0 = np.arctan2(.96, fr(xs, 3.56)[:, 1] + 1.3); a1 = 1.86; rows, low = [first], [up(xs, 3.56, deep)]
    for t in np.linspace(0, 1, Q(15, 7, 5))[1:]:
        a = a0 + (a1 - a0) * t; p = hit(front, np.c_[xs, np.full(len(xs), -1.3), np.full(len(xs), 2.6)], np.c_[0 * a, np.cos(a), np.sin(a)]); x = f * wide(p[:, 2]); p = hit(front, np.c_[x, np.full(len(xs), -1.3), np.full(len(xs), 2.6)], np.c_[0 * a, np.cos(a), np.sin(a)]); rows.append(on(p)); low.append(on(p, deep))
    R, B = np.array(rows), np.array(low)
    if near: R[:, -1] -= normal(front, R[:, -1]) * .012      # rounded edge
    V = R.reshape(-1, 3); o.add(V, quads(*R.shape[:2]), 'black', normal(front, V), np.c_[V[:, 0] * 200 + 4, np.repeat(np.linspace(10, 290, len(R)), len(xs))]); strip(o, R[:, -1], B[:, -1], 'black', (9, -.6, 3.4)); strip(o, R[-1], B[-1], 'black', (0, -99, 3.9))
    # frame of the sign
    zs = Q([3.52, 3.40, 3.28, 3.19], [3.35], []); bx = f[::-1] * wide(3.145); outer = np.r_[np.c_[xs, np.full(len(xs), 3.56)], np.array([(float(wide(z)), z) for z in zs]).reshape(-1, 2), np.c_[bx, np.full(len(bx), 3.145)]]; inner = np.r_[np.c_[f * .755, np.full(len(f), 3.492)], np.array([(.755, z) for z in np.linspace(3.492, 3.283, len(zs) + 2)[1:-1]]).reshape(-1, 2), np.c_[f[::-1] * .755, np.full(len(f), 3.283)]]
    P = up(*outer.T); P[:len(xs)] = R[0]; i = lambda d: up(*inner.T, d); pr = [P, i(.046), i(.034), i(.004)] if near else [P, i(.040), i(.004)]; loft(o, pr, 'black', np.concatenate([np.c_[outer[:, 0] * 200 + 6, 200 + (3.56 - outer[:, 1]) * 200]] * len(pr)), shut=False); m = len(xs) - 1; strip(o, P[m:len(xs) + len(zs) + 1], up(*outer[m:len(xs) + len(zs) + 1].T, deep), 'black', (9, -.1, 3.3)); strip(o, P[-len(xs):], up(*outer[-len(xs):].T, deep), 'black', (0, .2, -9))
    if near:
        for x, z in [(u, v) for v in (3.522, 3.225) for u in (.12, .36, .60, .80)]: disc(o, up(x, z, .043)[0], .007, 'arm_dark', dome=.5, k=6)
def bumper(o):
    """Bare steel bumper with its moulding, gap for the coupler in the middle, dark wall behind"""
    k = Q(18, 9, 5); near = LOD[0] == 0; a = np.linspace(0, 1, k); f = fr(np.linspace(0, 1.25, k), 1.30); c = hit(front, np.tile([.9, -.5, 1.30], (k, 1)), np.c_[np.sin(np.linspace(.62, 1.50, k)), np.cos(np.linspace(.62, 1.50, k)), 0 * a]); P = np.r_[f[f[:, 0] < c[0, 0] - .02], c]; e = hit(cap, (0, -.44, 1.3), [[1., 0, 0]]); P = np.r_[P, e]; P = thin(P, Q(.0015, .005, .02), .4); n = normal(front, P); n[:, 2] = 0; n = unit(n); full = lambda z, d: np.c_[(P - n * np.asarray(d).reshape(-1, 1))[:, :2], np.full(len(P), z)]
    d = lambda v: v * (n[:, 0] ** 2 + .35 * n[:, 1] ** 2); R = [full(1.300, .10), full(1.272, .10), full(1.268, -.004), full(1.255, -.012), full(1.215, -.012), full(1.200, .0), full(1.198, d(.045))] if near else [full(1.300, .10), full(1.27, .10), full(1.265, -.010), full(1.198, -.008), full(1.198, d(.045))]
    loft(o, R, 'metal', np.concatenate([np.c_[np.arange(len(P)) * 14 + 4., np.full(len(P), 8 + 7. * i)] for i in range(len(R))]), shut=False)
    shut(o, [q[-1][[0, 2]] for q in R[1:]], P[-1, 1], -1, 'metal', .10); g = .37; P = np.r_[fr(g, 1.30), P[P[:, 0] > g + .03]]; n = normal(front, P); n[:, 2] = 0; n = unit(n); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; lev = Q([(1.200, .045), (1.13, .070), (1.0, .082), (.90, .098), (.80, .135), (.72, .180), (.665, .235), (.655, .30)], [(1.200, .045), (1.05, .078), (.82, .125), (.66, .24)], [(1.200, .045), (.9, .10), (.66, .22)]); R = [full(z, d(v)) for z, v in lev]; uv = np.concatenate([np.c_[4 + s / s[-1] * 690, np.full(len(P), 3 + (1.2 - z) * 420)] for z, _ in lev]); loft(o, R, 'bump', uv, shut=False); R = np.array(R)
    strip(o, R[:, 0], R[:, 0] * (1, 0, 1) - (0, .60, 0), 'under', (0, -.2, 1)); strip(o, R[-1], R[-1] * (.96, 1, 1) - (0, .25, -.02), 'under', (0, -.3, -9)); q = R[:, -1]; strip(o, q, q * (0, 1, 1) + (1.30, 0, 0), 'under', (1.4, -9, 1))      # inner cheek, foot, back
    flat(o, [(1.30, -.385, .665), (1.462, -.385, .665), (1.53, -.385, .78), (1.57, -.385, .90), (1.595, -.385, 1.05), (1.605, -.385, 1.28), (1.30, -.385, 1.28)], 'under', (0, 1, 0)); flat(o, [(0, -.60, .42), (1.40, -.60, .42), (1.40, -.60, 1.31), (0, -.60, 1.31)], 'gap', (0, 1, 0)); flat(o, [(0, -.602, .42), (1.40, -.602, .42), (1.40, -.602, 1.31), (0, -.602, 1.31)], 'under', (0, -1, 0)); flat(o, [(0, -.15, 1.297), (1.2, -.19, 1.297), (1.2, -.62, 1.297), (0, -.62, 1.297)], 'under', (0, 0, -1))
def nose():
    M, Y, o = Mesh(), Mesh(), Mesh(); near = LOD[0] == 0; shell(Y, o); hood(o); bumper(o)
    if LOD[0] < 2:      # inside of the cab: floor, ceiling, wall with the door to the saloon, pillar beside the pane
        b = -2.84; y0 = -.20; flat(o, [(0, y0, FLOOR), (LINING, -.5, FLOOR), (LINING, b, FLOOR), (0, b, FLOOR)], 'dark_in', (0, 0, 1)); flat(o, [(0, -.10, 3.04), (1.25, -.10, 3.04), (LINING + .1, -.45, 3.04), (LINING + .1, b, 3.04), (0, b, 3.04)], 'dark_in', (0, 0, -1)); flat(o, [(0, b, FLOOR), (LINING, b, FLOOR), (LINING, b, 3.05), (0, b, 3.05)], 'dark_in', (0, 1, 0)); G = fr([1.149, 1.149], [2.0, 3.045], .119); strip(o, G, [(LINING, -.505, 2.0), (LINING, -.505, 3.045)], 'dark_in', (0, -2, 2.5)); flat(o, [(0, -.10, 2.10), (1.16, -.14, 2.10), (HW - .02, -.50, 2.06), (LINING, -.80, 2.06), (0, -.80, 2.06)], 'arm_dark', (0, 0, 1)); flat(o, [(0, -.80, 2.06), (LINING, -.80, 2.06), (LINING, -.80, FLOOR), (0, -.80, FLOOR)], 'arm_dark', (0, -1, 0)); e_ = np.array([(0, -.10, 2.10), (1.16, -.14, 2.10), (HW - .02, -.50, 2.06)]); strip(o, e_, e_ - (0, .02, .16), 'arm_dark', (0, 9, 2.0))      # its front edge, seen from below through the windscreen
    for K in (Y, o):
        m = Mesh(); m.join(K, mirror=True); u = m.uv[-1]; x0, y0, w, h = X.REG['front']; k = (2 * x0 + w) / X.W; f = (u[:, 0] < (x0 + w + 1) / X.W) & (u[:, 1] < 1 - (y0 - 1) / X.H); m.uv[-1] = np.c_[np.where(f, k - u[:, 0], u[:, 0]), u[:, 1]]; M.join(K).join(m)
    c = Mesh(); T.coupler(c); M.join(c, moved(0, -.02, .055))
    if LOD[0] == 2: q = fr([.75, -.75, -.75, .75], [3.285, 3.285, 3.49, 3.49], -.03); M.add(q, [(0, 1, 2, 3)], 'black', np.tile([0, 1., 0], (4, 1))); return M
    x = np.linspace(.757, -.757, 7); q = np.r_[fr(x, 3.281, -.008), fr(x, 3.494, -.008)]; M.add(q, quads(2, 7), 'sign_front', np.tile([0, .99, .1], (14, 1)), np.r_[np.c_[np.linspace(0, 1, 7), np.full(7, .754)], np.c_[np.linspace(0, 1, 7), np.full(7, .996)]])
    # driver's desk (viewer's right), door to the saloon and cupboards behind, seat
    box(M, (-1.14, -.51), (-.62, -.28), (2.05, 2.29), 'dash', .03); box(M, (-1.05, -.60), (-.70, -.60), (2.05, 2.20), 'inkblack', .02); [flat(M, [(-a, -2.83, 1.6), (-b_, -2.83, 1.6), (-b_, -2.83, 2.95), (-a, -2.83, 2.95)], 'pale', (0, 1, 0)) for a, b_ in ((-1.10, -.45), (-.13, .20))]; box(M, (-1.02, -.58), (-1.62, -1.50), (1.70, 2.62), 'stick', .05); box(M, (-1.02, -.58), (-1.62, -1.10), (1.62, 1.74), 'stick', .04); box(M, (-.86, -.74), (-1.5, -1.3), (FLOOR, 1.64), 'arm_dark', 0)
    p = lambda vx, z, d: fr(-vx, z, d)[0]      # wipers hang from the top, x as the viewer sees it
    for A, B in ((((-.725, 3.035), (-.45, 2.63)), ((-.38, 2.95), (-.38, 2.31))), (((.783, 3.035), (.689, 2.54)), ((.687, 2.87), (.687, 2.22)))):
        a, b = p(*A[0], .02), p(*A[1], .055); rod(M, [a, b], .008, 'arm_dark', 5); rod(M, [a + (-.05, -.01, -.01), b + (-.03, 0, .02)], .005, 'arm_dark', 4) if near else None; rod(M, [b, p(B[0][0], A[1][1], .085)], .006, 'arm_dark', 4); rod(M, [p(*B[0], .100), p(*B[1], .100)], .009, 'inkblack', 5); disc(M, a, .022, 'arm_dark', dome=.4, k=8)
    if near:
        for s in (-1, 1): q = [(s * .315 - .05, .249, 1.07), (s * .315 + .05, .249, 1.07), (s * .315 + .05, .249, 1.17), (s * .315 - .05, .249, 1.17)]; flat(M, q if s else q, 'warn', (0, 1, 0), [(96, 96), (0, 96), (0, 0), (96, 0)])
        for x_, z in ((-.52, .52), (-.40, .40), (.38, .45), (.50, .55)): rod(M, spline([(x_, -.62, 1.10), (x_ * .95, -.25, .80), (x_ * .8, -.10, z), (x_ * .5, -.35, z + .06), (x_ * .4, -.62, .80)], 4), .023, 'hose', 6)
    return M

# ---------- roof, underneath, ends
def roof(M, kind):
    d = lambda v: LEN[kind] / 2 - v; Z = 3.87
    if kind == 'cab':
        T.hood(M, d(2.55), d(.58), .50, .35, 3.78, 4.21, .20, .30); T.hood(M, d(16.4), d(10.4), .96, .70, Z, 4.298, 1.0, .55, [(d(15.7), d(14.4)), (d(14.2), d(12.9)), (d(12.7), d(11.6))], fan=True); a = .84
        if LOD[0] == 2: return
        rod(M, [(a, d(1.60), 3.80), (a, d(1.60), 3.98), (a, d(1.61), 4.36)], np.array([.035, .028, .018]), 'inkblack', 7)
        T.hood(M, d(21.6), d(19.4), .55, .50, Z + .02, 4.02, .05, .05)
    else:
        T.hood(M, d(15.4), d(9.4), .96, .70, Z, 4.298, .55, 1.0, [(d(14.2), d(12.9)), (d(12.7), d(11.4)), (d(11.2), d(10.1))], fan=True); S.pantograph(M, d(5.6)); LOD[0] < 2 and T.hood(M, d(3.0), d(1.0), .55, .50, Z + .02, 4.02, .05, .05); LOD[0] < 2 and T.hood(M, d(21.2), d(17.8), .55, .48, Z + .02, 4.06, .08, .08)
    if LOD[0]: return
    for v in (5.2, 8.6, 17.8) if kind == 'cab' else (8.6, 16.6): M.put(lathe([(.10, -.06), (.10, .03), (.16, .035), (.17, .055), (.10, .09), (0, .10)][::-1], 9, axis=2), 'vent', at=(.5, d(v), 3.86))
def underneath(M, kind):
    L = LEN[kind]; d = lambda v: L / 2 - v; h = np.linspace(-L / 2 + .004, L / 2 - (.60 if kind == 'cab' else .004), 7); w = HW - .04
    for a, b in zip(h, h[1:]): flat(M, [(-w, a, 1.098), (w, a, 1.098), (w, b, 1.098), (-w, b, 1.098)], 'under', (0, 0, -1))
    for a, b, x0, x1, z in ((6.6, 9.2, -1.25, -.4, .42), (9.6, 12.4, -1.25, -.3, .38), (12.9, 15.6, -1.25, -.45, .45), (6.8, 10.4, .45, 1.25, .44), (11.0, 13.2, .4, 1.25, .38), (13.6, 15.8, .5, 1.25, .5)): box(M, (x0, x1), (d(b), d(a)), (z, 1.10), 'guard', .015)
    if LOD[0] == 2: [box(M, (-1.18, 1.18), (y - 1.85, y + 1.85), (.12, 1.10), 'under', 0) for y in PIVOTS[kind]]
def tail(M, y, s):
    """Car end from train.py, its wall black from the roof line down to the foot of the skirt; the half bellows and the rails come through"""
    i, out = len(M.uv), s * Q(.003, .003, .001); T.tail(M, y, s); M.uv[i][:] = X.cell('rubber')      # its own pale wall black too: nothing can flicker
    low = np.r_[[(HW, 1.30)], SKIRT[SKIRT[:, 1] > .7], [(1.50, .74)]]; top = roof_profile()[0][::-1]; mirror_ = lambda q: (q * (-1, 1))[::-1]
    P = np.r_[top, low, mirror_(low), mirror_(top)[:-1]]; sheet(M, P, [], lambda q: np.c_[q[:, 0], np.full(len(q), y + out), q[:, 1]], (0, s, 0), 'rubber')
    if LOD[0] < 2: e_ = np.r_[P, P[:1]]; n = np.c_[-np.gradient(e_[:, 1]), 0 * e_[:, 0], np.gradient(e_[:, 0])]; n *= np.sign((n[:, [0, 2]] * (e_ - (0, 2.2))).sum()); a = np.c_[e_[:, 0], np.full(len(e_), y), e_[:, 1]]; M.add(np.r_[a, a + (0, out, 0)], quads(2, len(e_)), 'rubber', np.r_[unit(n), unit(n)])      # its rim: 3 mm
    q = np.r_[low, mirror_(low)]; flat(M, np.c_[q[:, 0], np.full(len(q), y - s * .003), q[:, 1]], 'under', (0, -s, 0))
def body(kind):
    M = Mesh(); L = LEN[kind]; [side(M, kind, s) for s in (1, -1)]; tail(M, -L / 2, -1); roof(M, kind); underneath(M, kind)
    if kind == 'cab': M.join(nose(), moved(0, L / 2))
    else: tail(M, L / 2, 1)
    if LOD[0] < 2: S.room(M, kind)
    return M
def bogie(R):
    M = T.bogie(R); [M.join(T.wheelset(R), moved(0, y, R)) for y in (BASE / 2, -BASE / 2)]; return M
def brand(kind):
    """The operator's signs: on every door leaf, and on the front, in the frame of the car"""
    M = Mesh()
    for s in (1, -1):
        o = Mesh()
        for c in doors(kind, s): x = HW - .028 + Q(.002, .004, .010); S.logo(o, [(x, c - .36, 1.577), (x, c + .36, 1.577), (x, c + .36, 1.937), (x, c - .36, 1.937)], (1, 0, 0))
        M.join(o, turned(s))
    if kind == 'cab': x = np.linspace(1.337, .897, 5); e = -Q(.003, .006, .012); q = np.r_[fr(x, 3.221, e), fr(x, 3.441, e)]; M.add(q + (0, LEN[kind] / 2, 0), quads(2, 5), 'train_brand', normal(front, fr(np.r_[x, x], q[:, 2])), np.r_[np.c_[np.linspace(0, 1, 5), np.zeros(5)], np.c_[np.linspace(0, 1, 5), np.ones(5)]])
    return M

# ---------- one level of the whole train
def build(col, lod):
    LOD[0] = lod; kit.COARSE[0] = lod > 0; T.RND = np.random.default_rng(2240); up = kit.empty(f'train_LOD{lod}', col, (0, 0, 0)); have = {}
    def obj(make, key, name, at, parent): o = make().obj(name, col, at, parent, ground=None) if key not in have else kit.Mesh().obj(name, col, at, parent, share=have[key]); have.setdefault(key, o); return o
    for i, (kind, y) in enumerate(zip(CARS, T.place()), 1):
        car = kit.empty(f'car{i}_{lod}', col, (0, y, 0)); car.parent = up; car.rotation_euler[2] = math.pi * (i == 3); car['length'] = LEN[kind]
        obj(lambda: body(kind), ('body', kind), f'body_{i}_{lod}', (0, 0, 0), car); obj(lambda: brand(kind), ('brand', kind), f'brand_cp_{i}_{lod}', (0, 0, 0), car)
        for p, y in enumerate(PIVOTS[kind], 1):
            if lod < 2: obj(lambda: bogie(RADIUS[kind]), 'bogie', f'bogie_{i}{p}_{lod}', (0, y, 0), car)
    return up

# ---------- materials, checks, file, pictures
def materials():
    m = kit.mat; s = m('train_skin', tex='regional2240_c.webp', nrm='regional2240_n.webp', orm='regional2240_orm.webp', k=X.SLOPE); t = s.node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])
    m('train_glass', (.010, .034, .029), .02, alpha=.62, two=True); m('train_glass_front', (.003, .006, .010), .03, alpha=.72, two=True, ior=1.33); m('train_brand', tex='regional2240_brand_c.webp', rough=.35, clip=True)
    for n, c, r, e, st in (('head', (.42, .43, .43), .10, (1, .86, .62), 6), ('tail', (.26, .008, .008), .14, (1, .02, .012), 1.5), ('inside', (.62, .62, .58), .35, (1, .93, .80), .9)): m('lamp_' + n, c, r, emit=e, tex=None if n == 'inside' else 'train_lamp_c.webp')['lit_strength'] = float(st)
    s = m('sign_front', tex='regional2240_sign_c.webp', rough=.25); t = s.node_tree; i = t.nodes['Principled BSDF'].inputs; t.links.new(next(q for q in t.nodes if q.type == 'TEX_IMAGE').outputs[0], i['Emission Color']); i['Emission Strength'].default_value = s['lit_strength'] = .35; s['rows'] = list(X.SIGNS)
MOST, CALLS = (130000, 30000, 4000), (30, 30, 14)
def eyes(n=12000):
    """What visitors look along: beside the train 1 to 3.5 m from it on both sides, close together at the ends and joints, a third square on; and in front of both ends"""
    r = np.random.default_rng(5); out = []; J = [0, -LEN['cab'] - GAP / 2, -LEN['cab'] - LEN['middle'] - 1.5 * GAP, -TOTAL]; k = r.choice([-1, 1], n)
    for name, y in (('nose', J[0]), ('gap 1', J[1]), ('gap 2', J[2]), ('rear', J[3]), ('sides', None)): h = y + r.uniform(-3.2, 3.2, n) if y is not None else r.uniform(-TOTAL, 0, n); e = np.c_[k * (HW + r.uniform(1, 3.5, n)), h, r.choice([1.6, 2.52, 2.52, 2.9], n)]; t = np.c_[k * r.uniform(.3, 1.7, n), h + r.normal(0, 1.8, n), r.uniform(.5, 4.2, n)]; t[::3, 1] = e[::3, 1]; out.append((name, e, t))
    for name, y, s in (('lip', 0, -1), ('lip back', -TOTAL, 1)): e = np.c_[k * (HW + r.uniform(1, 2.2, n)), y + s * r.uniform(1.9, 3.6, n), r.choice([2.52, 2.9], n)]; out.append((name, e, np.c_[k * r.uniform(.8, 1.6, n), y + s * r.uniform(1.2, 1.5, n), r.uniform(3.4, 3.95, n)]))      # from behind the cab forward and up, under the edge of the yellow shell
    for name, y, s in (('front', 0, 1), ('back', -TOTAL, -1)): e = np.c_[r.uniform(-4.5, 4.5, n), y + s * r.uniform(1, 7, n), r.choice([1.6, 2.52, 2.9], n)]; out.append((name, e, np.c_[r.uniform(-1.66, 1.66, n), y - s * r.uniform(0, 1.6, n), r.uniform(.5, 4.2, n)]))
    return out
def corners(C):
    """All levels: no ray may meet the back of a face, as three.js shows the sky there. A pane is looked through"""
    from mathutils.bvhtree import BVHTree; bad = []
    for lod, c in enumerate(C):
        V, F, pane, who = [], [], [], []
        for o in c.objects:
            if o.type == 'MESH' and o.name[:5] != 'brand': k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles(); tri = o.data.loop_triangles; F += [tuple(i + k for i in p.vertices) for p in tri]; pane += [o.data.materials[p.material_index].name[:11] == 'train_glass' for p in tri]; who += [o.name] * len(tri)      # triangles as the browser draws them: a twisted face has no one direction
        tree = BVHTree.FromPolygons(V, F)
        for name, E, G in eyes():
            k, at_ = 0, []
            for e, t in zip(E.tolist(), G.tolist()):
                p, d = kit.Vector(e), (kit.Vector(t) - kit.Vector(e)).normalized()
                for _ in range(8):
                    at, m, f, _d = tree.ray_cast(p, d)
                    if f is None or not pane[f]: break
                    p = at + d * 1e-4
                if f is not None and not pane[f] and m @ d > .01: k += 1; at_.append((*(round(v, 2) for v in at), who[f]))
            print('CORNERS', name, 'level', lod, k, 'of', len(E), at_[:3]); k > (4, 4, 12)[lod] and bad.append(f'{name}, level {lod}: {k} rays, {at_[:3]}')      # up to 4 of 12,000: seams under a millimetre; the far level is only seen from afar
    assert not bad, bad
def check(col, lod):
    from types import SimpleNamespace as Part
    bpy.context.view_layer.update(); me = {o.name: o for o in col.objects if o.type == 'MESH'}; at = lambda n: np.array([me[n].matrix_world @ v.co for v in me[n].data.vertices]); tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in me.items()}; bad = []; ok = lambda c, t: c or bad.append(t); V = np.concatenate([at(n) for n in me]); calls = sum(len(o.data.materials) for o in me.values())
    print(f'LEVEL {lod} box', V.min(0).round(3), V.max(0).round(3), 'TRIANGLES', sum(tri.values()), 'DRAW CALLS', calls, tri); ok(sum(tri.values()) <= MOST[lod], f'{sum(tri.values())} triangles'); ok(calls <= CALLS[lod], f'{calls} draw calls')
    N = V[V[:, 2] > 1.3]; ok(abs(N[:, 1].max()) < .02 and abs(N[:, 1].min() + TOTAL) < .02, f'length {N[:, 1].max():.3f} to {N[:, 1].min():.3f}'); ok(5.45 < V[:, 2].max() < 5.53, f'pantograph at {V[:, 2].max():.3f}'); low = np.abs(V[V[:, 2] < .95][:, 0]).max(); ok(low <= 1.77, f'{low:.3f} from the middle below the platform'); ok(np.abs(V[:, 0]).max() < 1.83, 'width')
    for n, w in ((f'body_1_{lod}', SHELL), (f'body_2_{lod}', HW)): B = at(n); b = np.abs(B[(B[:, 2] > 1.1) & (B[:, 2] < 2.1)][:, 0]).max(); ok(abs(b - w) < .03, f'{n} half width {b:.3f}')
    ok(not [n for n, o in me.items() if (n[:5] == 'brand') != any(m.name == 'train_brand' for m in o.data.materials)], 'brand picture outside brand_*'); print('MATERIALS', sorted({m.name for o in me.values() for m in o.data.materials}))
    if lod < 2:
        for n in me:
            if n[:5] == 'bogie': q = at(n); r = q[np.abs(np.abs(q[:, 0]) - .915) < .03]; ok(abs(r[:, 2].min()) < .008, f'{n}: wheels stand at {r[:, 2].min():.4f}')
    for i in (1, 2):
        c = Part(name=f'car {i} level {lod}', objects=[o for o in me.values() if o.name.split('_')[-2][0] == str(i)]); l = kit.loose(c, (.012, .02, .05)[lod]); print('LOOSE', c.name, *l, sep='\n  '); ok(not l, f'{len(l)} loose pieces in car {i}')
    assert not bad, f'level {lod}\n' + '\n'.join(bad)
def write():
    """glb with every lamp dark; how strong each one burns is in userData.lit_strength"""
    import struct; lamps = [m for m in bpy.data.materials if m.name[:5] == 'lamp_']; power = lambda v: [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', v) for m in lamps]; power(1.)
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format='GLB', export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); b = OUT.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n])
    for m in g['materials']:
        if m['name'][:5] == 'lamp_': m['emissiveFactor'] = [0, 0, 0]; m.get('extensions', {}).pop('KHR_materials_emissive_strength', 0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); OUT.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:]); kit.pack(OUT); power(0.); print('WROTE', OUT, round(OUT.stat().st_size / 1e6, 2), 'MB'); assert OUT.stat().st_size < 4e6
CAMS = HERE / 'cache/regional/work/cams.json'      # solved from the photos; REGIONAL.md has the numbers
SHOTS = {      # eye, at, width of the view in degrees, level; platforms .90 over the rail on both sides, eye 1.62 over them
    'side': ((8.6, -11.8, 2.52), (1.6, -11.8, 2.25), 92, 0), 'front': ((2.6, 7.5, 2.52), (0, 0, 2.3), 42, 0), 'door': ((4.0, -5.2, 2.52), (1.6, -8.2, 2.0), 62, 0), 'near': ((2.75, -2.2, 2.52), (1.6, -5.5, 2.1), 70, 0), 'along': ((3.0, 3.4, 2.52), (1.5, -20, 2.1), 60, 0), 'gap': ((4.4, -21.4, 2.52), (1.2, -23.6, 2.3), 66, 0), 'middle': ((8.6, -35, 2.52), (1.6, -35, 2.3), 92, 0),
    'lip': ((3.6, -2.08, 2.9), (1.2, -1.43, 3.65), 60, 0),
    'rear': ((3.4, -76.5, 2.52), (.2, -70.4, 2.3), 52, 0), 'cab': ((1.0, 2.0, 2.52), (-.2, 0, 2.4), 70, 0), 'level0': ((9.5, 14, 2.52), (0, -8, 2.3), 36, 0), 'level1': ((9.5, 14, 2.52), (0, -8, 2.3), 36, 1), 'level2': ((9.5, 14, 2.52), (0, -8, 2.3), 36, 2), 'far1': ((14, 60, 2.52), (0, -14, 2.4), 16, 1), 'far2': ((14, 60, 2.52), (0, -14, 2.4), 16, 2), 'roof': ((10, 9, 9), (0, -14, 3.2), 50, 0)}
SIZE = {'1': (1920, 1281), '2': (1920, 1080), '5': (1500, 997)}
def shots(names, C):
    """Pictures with the light, sky and colours of tools/render.py on a plain station; faces seen from behind are not drawn, as in three.js. p1, p2, p5: from where photos 01, 02, 05 were taken"""
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; c = s.cycles; c.device = 'GPU'; c.samples = 64; c.time_limit = 45; c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 24; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; sky = t.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; e = math.radians(44); sky.sun_elevation = e; bg.inputs[1].default_value = .06; grey = t.nodes.new('ShaderNodeRGBToBW'); mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; [t.links.new(a, b) for a, b in ((sky.outputs[0], grey.inputs[0]), (sky.outputs[0], mix.inputs[6]), (grey.outputs[0], mix.inputs[7]), (mix.outputs[2], bg.inputs[0]))]
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); s.collection.objects.link(sun); stage = bpy.data.collections.new('stage'); s.collection.children.link(stage); kit.COARSE[0] = False
    def slab(n, c, x, y, z, rough=.85):
        m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i[0].default_value = (*c, 1); i['Roughness'].default_value = rough; q, f, _ = rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), 0, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)); d = bpy.data.meshes.new(n); d.from_pydata(q.tolist(), [], f); d.materials.append(m); o = bpy.data.objects.new(n, d); stage.objects.link(o); return o
    slab('ballast', (.22, .20, .17), (-200, 200), (-400, 200), (-.6, -.17)); [slab('rail', (.20, .15, .12), (k * .868 - .035, k * .868 + .035), (-400, 200), (-.17, 0), .4) for k in (1, -1)]; [slab('sleeper', (.30, .28, .25), (-1.3, 1.3), (y - .13, y + .13), (-.19, -.14)) for y in np.arange(-90, 14, .6)]
    side_ = {k: [slab('platform', (.30, .28, .25), sorted((k * 1.80, k * 9)), (-190, 40), (-.3, .90)), slab('edge', (.48, .46, .42), sorted((k * 1.795, k * 2.3)), (-190, 40), (.86, .903)), slab('line', (.62, .42, .03), sorted((k * 2.3, k * 2.4)), (-190, 40), (.88, .9025))] for k in (1, -1)}; [slab('house', (.50, .46, .39), sorted((k * 20, k * 34)), (-190, 40), (0, 9)) for k in (1, -1)]
    for m in {m for c in C for o in c.objects if o.type == 'MESH' for m in o.data.materials}:
        if m.use_backface_culling: t = m.node_tree; a = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL' and q.is_active_output).inputs[0]; x = t.nodes.new('ShaderNodeMixShader'); t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], x.inputs[0]); t.links.new(a.links[0].from_socket, x.inputs[1]); t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], x.inputs[2]); t.links.new(x.outputs[0], a)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 900; NEW.mkdir(parents=True, exist_ok=True); cams = json.loads(CAMS.read_text()) if CAMS.exists() else {}
    for n in names:
        ph = n[1:] if n[0] == 'p' and n[1:] in cams else None; near_, az = {None: (2, 60), '1': (1, 200), '2': (-1, 330), '5': (0, 210)}[ph]      # platform on one side, none, both; direction of the sun
        if ph: W, H = SIZE[ph]; r.resolution_x, r.resolution_y = 1280, round(1280 * H / W); x, h, z, yaw, tilt, roll, f = cams[ph]; cam.location = (-x, -h, z); lod = 0; cam.data.angle = 2 * math.atan(W / 2000 / f); look = kit.Vector((-math.sin(yaw) * math.cos(tilt), -math.cos(yaw) * math.cos(tilt), math.sin(tilt)))
        else: r.resolution_x, r.resolution_y = 1280, 800; eye, to, wide, lod = SHOTS[n]; cam.location = eye; cam.data.angle = math.radians(wide); look = kit.Vector(to) - kit.Vector(eye); az = 235 if n == 'rear' else az
        cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler(); [setattr(o, 'hide_render', near_ in (0, -k)) for k in side_ for o in side_[k]]; sun.rotation_euler = (math.pi / 2 - e, 0, math.radians(az)); sky.sun_rotation = math.radians(180 - az); sun.hide_render = ph in ('1', '2'); v.exposure = 1.0 if ph in ('1', '2') else -.05
        [setattr(c, 'hide_render', i != lod) for i, c in enumerate(C)]; r.filepath = str(NEW / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', n)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; materials(); C, wrong = [], []
    def go(f, *x):      # one fault does not cost the rest of a run that waited for its turn
        try: f(*x)
        except Exception as e: traceback.print_exc(); wrong.append(f'{f.__name__}: {e}')
    for lod in range(3): c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); C.append(c); go(build, c, lod); go(check, c, lod)
    go(corners, C)
    if '--quick' not in a: go(write)
    if '--shots' in a: go(shots, a[a.index('--shots') + 1].split(','), C)
    assert not wrong, '\n'.join(wrong)
