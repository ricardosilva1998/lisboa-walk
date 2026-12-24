# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Red suburban train, CP series 2300/2400 (Sintra and Azambuja lines): motor car with cab, two trailers, motor car turned round. Frame of a car, levels, names and moving parts as in train.py, whose tools, couplers, bogies, roof boxes, seats and checks are used here with the sizes below. Measures, look and running it: TRAIN2.md
    uv run --with numpy --with pillow python parts/vehicles/tex_train2.py      first, once
    python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/train2.py -- [--quick] [--shots p5,p8,side]      builds, checks, writes out/train2.glb (--quick: does not) and pictures into cache/train2/new"""
import collections, json, math, os, pathlib, sys, traceback
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, tex_train2 as X, train as T
from kit import lathe, quads, rbox, thin, tube, unit
from surf import Curve, View, fillet, normal, resample, rmax, spline
from train import FINE, LOD, Mesh, Q, box, disc, loft, moved, rect, rim, ring, rod, sheet, strip, turned, wall

HW, FLOOR, GAP, LINING, CREST = 1.46, 1.25, .50, 1.35, 3.88
LEN = dict(cab=23.35, trailer=23.40); CARS = ('cab', 'trailer', 'trailer', 'cab')
DOORS = dict(cab=((5.46, 11.98, 18.50),) * 2, trailer=((5.20, 11.70, 18.20),) * 2)      # middles from the front end: right side, left side
OPEN, SILL, Z_LEAF, SLIDE, LEAF_X = .65, 1.24, 3.12, .57, HW - .060      # half opening, its foot and top, way of a leaf, outer face of the leaves
PIVOTS = dict(cab=(7.925, -8.575), trailer=(8.25, -8.25)); BASE, RADIUS, TREAD = 2.60, dict(cab=.46, trailer=.43), .885
WIN_W, WIN_STEP, WIN_AT, Z_WIN = 1.07, 1.295, 1.42, (2.047, 3.060)      # windows: width, pitch, first one from the middle of a door; heights, all over the silver frame
SEAM = Curve([(1.0, .69), (1.40, .70), (1.5, .75), (1.8, .90), (2.1, 1.08), (2.3, 1.18), (2.5, 1.25), (2.8, 1.34), (3.1, 1.42), (3.4, 1.50), (3.6, 1.56), (3.75, 1.60), (3.9, 1.62)], .03); STRIP = .055      # rear edge of the red shell at each height, from the nose; width of the blue-grey strip behind it
ZT = Curve([(0, CREST), (.5, 3.86), (1.0, 3.79), (1.3, 3.72), (1.6, 3.62)], .05)
LEAN = Curve([(1.0, .0), (1.6, 0), (1.86, .005), (1.93, .03), (1.99, .15), (2.05, .245), (2.15, .315), (2.3, .385), (2.5, .48), (2.8, .63), (3.1, .76), (3.5, .915), (3.9, 1.06)], .012)      # how far the front lies back
def section(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); x = np.abs(x); return rmax(x - HW, (z - ZT(x)) * .97, .15)
def front(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); return rmax(section(p), (y + .06 * x * x + LEAN(z)) * .93, .34)
def unroll(p): x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); d = np.maximum(-y - .15, 0); return np.c_[(X.FRONT_W - (np.abs(x) + .3 * d * np.clip((np.abs(x) - 1.2) / .25, 0, 1)) * np.sign(x + 1e-9)) * X.FRONT_PX, (X.FRONT_TOP - z - .35 * d * np.clip((z - 3.65) / .1, 0, 1)) * X.FRONT_PX]
UNDER = dict(      # distance from the front end from, to; x from, to; z from, to; field of the picture. Photo 08 shows the left side of the motor car; the rest is a guess
    cab=((6.6, 9.6, -1.34, -.50, .36, 1.10, 'guard'), (11.0, 11.9, -1.32, -.60, .40, 1.10, 'under'), (12.2, 13.3, -1.34, -.50, .36, 1.10, 'guard'), (13.8, 15.8, -1.34, -.50, .40, 1.10, 'guard'), (6.6, 8.4, .50, 1.34, .40, 1.10, 'guard'), (8.8, 11.6, .55, 1.34, .42, 1.10, 'under'), (12.2, 15.6, .50, 1.34, .38, 1.10, 'guard')),
    trailer=((6.4, 8.4, .50, 1.32, .50, 1.10, 'guard'), (9.4, 10.6, .60, 1.30, .55, 1.10, 'under'), (12.6, 15.4, .50, 1.32, .46, 1.10, 'guard'), (7.2, 10.0, -1.32, -.50, .48, 1.10, 'guard'), (11.0, 12.2, -1.30, -.60, .55, 1.10, 'under'), (13.4, 16.0, -1.32, -.50, .52, 1.10, 'guard')))
for k, v in dict(X=X, HW=HW, FLOOR=FLOOR, GAP=GAP, LINING=LINING, CREST=CREST, LEN=LEN, CARS=CARS, DOORS=DOORS, PIVOTS=PIVOTS, BASE=BASE, RADIUS=RADIUS, TREAD=TREAD, ZT=ZT, section=section, front=front, unroll=unroll).items(): setattr(T, k, v)      # the shared tools read these from their own module; train.py run on its own is not touched
fr, outline, hit = T.fr, T.outline, T.hit

# ---------- sides, built for x > 0, h along the car
def band(M, prof, a, b, mat, v):
    """Profile [(x, z)] going up, drawn along the car from a to b (each a number or one per point); v: pixel row of each point"""
    p = np.array(prof, float); n = len(p); a, b = np.broadcast_to(a, n), np.broadcast_to(b, n); w = X.REG[mat][2]; px = X.RPX[mat]; most = (w - 6) / px; k = max(1, math.ceil((b.max() - a.min()) / most)); e = np.linspace(a.min(), b.max(), k + 1)
    for i in range(k):
        A, B = np.maximum(a, e[i]) if i else a, np.minimum(b, e[i + 1]) if i < k - 1 else b; u = T.RND.uniform(2, max(w - (e[1] - e[0]) * px - 3, 2.01)); f = lambda q: np.c_[u + (q - e[i]) * px, np.broadcast_to(v, n)]
        M.add(np.r_[np.c_[p[:, 0], A, p[:, 1]], np.c_[p[:, 0], B, p[:, 1]]], [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)], mat, uv=np.r_[f(A), f(B)])
def doors(kind, s): return sorted(s * (LEN[kind] / 2 - d) for d in DOORS[kind][s < 0])
def windows(kind, s):
    """Outer edges [(from, to)] of the windows in h"""
    D = DOORS[kind][s < 0]; first = lambda c: [(c + WIN_AT + i * WIN_STEP, c + WIN_AT + i * WIN_STEP + WIN_W) for i in range(3)]; w = first(D[0]) + first(D[1]) + first(D[2])[:2] + ([(D[0] - WIN_AT - i * WIN_STEP - WIN_W, D[0] - WIN_AT - i * WIN_STEP) for i in range(2)] if kind == 'trailer' else [(D[0] - 2.40, D[0] - WIN_AT + .05)]); return sorted(tuple(sorted(s * (LEN[kind] / 2 - v) for v in q)) for q in w)
CAB_WIN = 1.86, 2.40, 2.49, 3.26            # driver's window: from the nose from, to; heights
def low_profile():
    """Flat sheet with eight round beads, standing out 13 mm"""
    if LOD[0]: return [(HW, X.Z_LOW), (HW, 1.5), (HW, X.Z_BELT)]      # 1.5: the seam behind the red shell bends there
    p = [(HW, X.Z_LOW)]
    for k in range(X.RIBS): z = X.RIB0 + k * X.RIB; p += [(HW, z - .019), (HW + .011, z - .010), (HW + .013, z + .006), (HW, z + .019)]
    return p[:-1] + [(HW + .006, X.Z_BELT - .012), (HW + .006, X.Z_BELT - .002), (HW, X.Z_BELT)]
def pieces(kind, s): return None, doors(kind, s)      # as the shared checks ask for it
def side(M, kind, s):
    o = Mesh(); L = LEN[kind]; C = doors(kind, s); cab = kind == 'cab'; at = lambda v: s * (L / 2 - v); far = -s * L / 2; F = lambda z: at(SEAM(np.asarray(z, float)) + STRIP - .05) if cab else np.full(np.shape(z), s * L / 2)      # F: front end of the steel at a height
    def span(prof, a, b, mat, v): z = np.array(prof, float)[:, 1]; a, b = (F(z) if a is None else a), (F(z) if b is None else b); band(o, prof, a, b, mat, v)      # None: the slanting front end
    lo, hi = (far, None) if s > 0 else (None, far); r = lambda z: (X.Z_LOW - np.asarray(z)) * X.PX
    band(o, [(HW - .03, X.Z_SOLE + .10), (HW - .03, X.Z_SOLE), (HW, X.Z_SOLE)], *sorted((far, at(.80) if cab else -far)), 'sole', [84, 90, 90]); p = [(HW, X.Z_SOLE), (HW, X.Z_LOW - .012), (HW + .004, X.Z_LOW - .008), (HW + .004, X.Z_LOW - .001), (HW, X.Z_LOW)] if not LOD[0] else [(HW, X.Z_SOLE), (HW, X.Z_LOW)]; band(o, p, *sorted((far, at(.80) if cab else -far)), 'sole', [r(z) for _, z in p])
    # roof from the gutter to the middle
    q = outline(X.Z_GUT); q = thin(np.c_[q, 0 * q[:, 0]], Q(.002, .006, .02), .6)[:, :2]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; span(q, lo, hi, 'roof', (1 - t / t[-1]) * 306 + 2)
    if not LOD[0]: span([(HW - .002, X.Z_GUT - .012), (HW + .008, X.Z_GUT - .006), (HW + .008, X.Z_GUT + .004), (HW - .012, X.Z_GUT + .012)], lo, hi, 'metal', [40, 34, 30, 20])
    W = windows(kind, s); e = [None if s < 0 else far, *(v for c in C for v in (c - X.RED_W, c + X.RED_W)), far if s < 0 else None]; P = low_profile(); v = [(X.Z_BELT - z) * X.PX for _, z in P]; lv = {}
    for i, (a, b) in enumerate(zip(e[::2], e[1::2])):      # steel between the red fields
        span(P, a, b, 'low', v); z = np.array([X.Z_BELT, 2.3, 2.6, 3.0, 3.35, X.Z_GUT]) if a is None or b is None else np.array([X.Z_BELT, X.Z_GUT]); left = np.c_[F(z), z] if a is None else [(a, X.Z_BELT), (a, X.Z_GUT)]; right = np.c_[F(z), z] if b is None else [(b, X.Z_BELT), (b, X.Z_GUT)]; O = np.r_[right, np.array(left)[::-1]]; h0, h1 = O[:, 0].min(), O[:, 0].max(); w = [q for q in W if h0 < q[0] < h1]; w = [rect(*q, *Z_WIN, Q(.10, .055, 0)) for q in w]
        if cab and (a is None or b is None): w.append(rect(*sorted((at(CAB_WIN[0]), at(CAB_WIN[1]))), *CAB_WIN[2:], Q(.07, .04, 0)))
        u0 = T.RND.uniform(2, 4090 - (h1 - h0) * 200); wall(o, O, w if LOD[0] < 2 else [], HW, 'plain', lambda q: np.c_[u0 + (q[:, 0] - h0) * 200, (X.Z_GUT - q[:, 1]) * 200])
        if LOD[0] < 2:
            end = at(2.86 if cab else .06); x0 = next((c + OPEN + .01 for c in C if abs(c + X.RED_W - h0) < .02), h0 if a is not None else end); x1 = next((c - OPEN - .01 for c in C if abs(c - X.RED_W - h1) < .02), h1 if b is not None else end); inner = [q for q in w if x0 < q[:, 0].mean() < x1]
            wall(o, [(x0, FLOOR), (x1, FLOOR), (x1, 3.22), (x0, 3.22)], [inset(q, Q(.050, .045)) for q in inner], LINING, 'wall', face=-1)
            if cab and (a is None or b is None): x0, x1 = sorted((at(2.85), at(1.30))); wall(o, [(x0, FLOOR), (x1, FLOOR), (x1, 3.40), (x0, 3.40)], [inset(q, Q(.050, .045)) for q in w if x0 < q[:, 0].mean() < x1], LINING, 'dark_in', face=-1)
        for q in w if LOD[0] < 2 else []: pane(o, q, 'dark_in' if q[:, 1].max() > 3.2 else 'wall')
        if LOD[0] == 2: [wall(o, [(a_ + .04, Z_WIN[0] + .04), (b_ - .04, Z_WIN[0] + .04), (b_ - .04, Z_WIN[1] - .04), (a_ + .04, Z_WIN[1] - .04)], [], HW + .008, 'glass_far', lambda q: 60 + q * 0 + (q - q.min(0)) * 30) for a_, b_ in W if h0 < a_ < h1]
    if LOD[0] == 2 and cab: wall(o, rect(*sorted((at(1.90), at(2.36))), 2.53, 3.22, .06), [], HW + .008, 'glass_far', lambda q: 60 + (q - q.min(0)) * 30)
    if not LOD[0]:      # moulding along the car, broken by the red fields' door frames
        m = [(HW, 3.106), (HW + .007, 3.110), (HW + .007, 3.120), (HW, 3.124)]; g = [None if s < 0 else far, *(v for c in C for v in (c - X.DOOR_W, c + X.DOOR_W)), far if s < 0 else None]
        for a, b in zip(g[::2], g[1::2]):
            cut = sorted(at(v) for v in CAB_WIN[:2]) if cab and (a is None or b is None) else None      # the driver's window stands in its way
            for a_, b_ in ([(a, cut[0]), (cut[1], b)] if cut else [(a, b)]): span(m, a_, b_, 'metal', [40, 36, 32, 28])
        for h in louvres(kind, s): wall(o, [(h - .34, 3.262), (h + .34, 3.262), (h + .34, 3.488), (h - .34, 3.488)], [], HW + .005, 'louvre', lambda q: np.c_[(q[:, 0] - h + .34) / .68 * 280, (3.488 - q[:, 1]) / .226 * 94]); box(o, (HW - .004, HW + .0045), (h - .35, h + .35), (3.252, 3.498), 'silver', 0)
        plate = lambda n, h, w, z: wall(o, [(h - w / 2, z - w / 16.8), (h + w / 2, z - w / 16.8), (h + w / 2, z + w / 16.8), (h - w / 2, z + w / 16.8)], [], HW + .003, n, lambda q: np.c_[(q[:, 0] - h + w / 2) / w * 420, (z + w / 16.8 - q[:, 1]) / w * 420]); plate('plate1', at(8.6), .80, 3.52); plate('plate2', at(L - 1.6), .80, 3.52)
    if not LOD[0]: [box(o, (HW - .004, HW + .015), sorted((e_, e_ - np.sign(e_) * .035)), (X.Z_LOW + .01, X.Z_BELT + .004), 'steel', 0) for e_ in ([far] if cab else [far, -far])]
    for i, c in enumerate(C): door(o, c, ('red', 'red_b')[(i + (kind == 'cab') + (s > 0)) % 3 == 0])
    if cab: mirror(o, at, s)
    M.join(o, turned(s))
def inset(q, d): m = np.array(q).mean(0); q = np.array(q); return q - np.sign(q - m) * np.minimum(d, np.abs(q - m) * .5)
def louvres(kind, s): L = LEN[kind]; D = DOORS[kind][s < 0]; return [s * (L / 2 - v) for v in ((D[0] - 1.96, D[1] - 1.70, D[1] + 1.80, L - .75) if kind == 'cab' else (.75, L - .75))]
def pane(o, q, reveal):
    """Silver frame standing out of the side, black rubber, glass, and the reveal down to the lining"""
    if LOD[0]: rim(o, [(q, HW), (inset(q, .045), HW - .004)], 'silver'); g = inset(q, .045); wall(o, g, [], HW - .004, 'train_glass'); rim(o, [(g, HW - .004), (g, LINING)], reveal); return
    rim(o, [(q, HW), (inset(q, .004), HW + .009), (inset(q, .036), HW + .009), (inset(q, .038), HW + .002)], 'silver'); g = inset(q, .050); rim(o, [(inset(q, .038), HW + .002), (g, HW - .008)], 'seal'); lo, hi = g.min(0), g.max(0); k = 4; n = np.linspace(lo[0], hi[0], k); wall(o, g, [], HW - .008, 'train_glass'); rim(o, [(g, HW - .008), (g, LINING)], reveal)
    if reveal == 'wall' and int(abs(lo[0]) * 7) % 3 == 0: z = 2.74; box(o, (HW - .010, HW + .004), (lo[0], hi[0]), (z - .014, z + .014), 'silver', 0)      # some have a flap that opens
def door(o, c, reg):
    """Red field, door frame, sill, step under it, lamp over it"""
    d, e = X.DOOR_W, OPEN; w = X.RED_W; zb, zg = X.Z_BELT, X.Z_GUT; uv = lambda q: np.c_[(q[:, 0] - c + w) * 200, (zg - q[:, 1]) * 200]; P = low_profile(); v = [(zb - z) * X.PX for _, z in P]
    wall(o, [(c - w, zb), (c - d + .01, zb), (c - d + .01, X.Z_DOOR - .01), (c + d - .01, X.Z_DOOR - .01), (c + d - .01, zb), (c + w, zb), (c + w, zg), (c - w, zg)], [], HW, reg, uv); [band(o, P, a, b, 'lowred_b' if reg == 'red_b' else 'lowred', v) for a, b in ((c - w, c - d + .01), (c + d - .01, c + w))]
    if LOD[0] == 2:
        wall(o, [(c - d, X.Z_LOW), (c + d, X.Z_LOW), (c + d, X.Z_DOOR), (c - d, X.Z_DOOR)], [], HW + .004, 'metal', lambda q: np.c_[(q[:, 0] - c + 1) * 300, 4 + (X.Z_DOOR - q[:, 1]) * 25])
        for a in (-e, .01): wall(o, [(c + a, SILL), (c + a + .64, SILL), (c + a + .64, Z_LEAF), (c + a, Z_LEAF)], [], HW + .007, 'leaf', lambda q: np.c_[(q[:, 0] - c - a) * 400, (Z_LEAF - q[:, 1]) * 400]); wall(o, [(c + a + .13, 2.05), (c + a + .51, 2.05), (c + a + .51, 3.0), (c + a + .13, 3.0)], [], HW + .010, 'glass_far', lambda q: 60 + (q - q.min(0)) * 30)
        box(o, (HW - .02, HW + .29), (c - .73, c + .73), (.960, .995), 'step', 0); return
    I = rect(c - e, c + e, SILL, Z_LEAF, .012, .07); O = rect(c - d, c + d, X.Z_LOW - .036, X.Z_DOOR, .008, .035); k = lambda q, f: q + unit(np.array([c, 2.2]) - q) * f; rim(o, [(O, HW - .012), (O, HW + .012), (k(O, .008), HW + .016), (k(I, -.010), HW + .016), (I, HW + .010), (I, LEAF_X + .008)] if not LOD[0] else [(O, HW - .012), (O, HW + .014), (I, HW + .014), (I, LEAF_X + .004)], 'metal')
    for a, b in ((c - e - .02, c - e + .012), (c + e - .012, c + e + .02)): box(o, (LINING - .004, LINING + .012), (a, b), (FLOOR, 3.17), 'rubber', 0)      # edge of the lining
    box(o, (LINING - .20, LINING + .006), (c - .72, c + .72), (3.08, 3.30), 'white', .02); o.add([(LINING - .014, c - e, SILL + .003), (HW + .002, c - e, SILL + .003), (HW + .002, c + e, SILL + .003), (LINING - .014, c + e, SILL + .003)], [(0, 1, 2, 3)], 'tread', np.tile([0, 0, 1.], (4, 1))); wall(o, [(c - e, SILL), (c + e, SILL), (c + e, FLOOR), (c - e, FLOOR)], [], LINING, 'tread')
    box(o, (HW - .02, HW + .30), (c - .73, c + .73), (.960, .995), 'step', .006)
    if LOD[0]: return
    for u in (-.55, .55): box(o, (HW - .16, HW + .20), (c + u - .02, c + u + .02), (.910, .964), 'arm_dark', 0)
    for u in (-.80, .80): box(o, (HW - .004, HW + .014), (c + u - .025, c + u + .025), (2.10, 2.16), 'chrome', .006)
    box(o, (HW - .004, HW + .045), (c - .045, c + .045), (3.305, 3.40), 'black', .008); box(o, (HW + .040, HW + .050), (c - .026, c + .026), (3.325, 3.38), 'amber', 0)
def mirror(o, at, s):
    if LOD[0] == 2: box(o, (HW + .03, HW + .14), sorted((at(1.26), at(1.55))), (2.43, 2.93), 'black'); return
    box(o, (HW + .045, HW + .135), sorted((at(1.24), at(1.55))), (2.43, 2.93), 'black', .02); [box(o, (HW - .005, HW + .06), sorted((at(1.40), at(1.48))), (z, z + .05), 'black', .004) for z in (2.50, 2.83)]; rod(o, [(HW + .07, at(1.42), 2.44), (HW + .06, at(1.45), 2.30), (HW - .004, at(1.50), 2.30)], .014, 'black', 6); box(o, (HW - .004, HW + .03), sorted((at(1.46), at(1.56))), (2.24, 2.33), 'black', .005)
def leaves(cs, d):
    """The leaves of one side that slide the same way (d along h), as one piece about the middle of the car"""
    M = Mesh()
    for i, c in enumerate(cs):
        a, b = sorted((c, c + d * .665)); x = LEAF_X; w0, w1 = sorted((c + d * .125, c + d * .505)); z0, z1 = SILL + .006, Z_LEAF + .012; reg = 'leaf' if (i + (d > 0)) % 2 else 'leaf_b'; uv = lambda q: np.c_[(q[:, 0] - a) / (b - a) * 260, (z1 - q[:, 1]) / (z1 - z0) * 752]; W = rect(w0, w1, 2.05, 3.00, Q(.085, .05)); P = [(a, z0), (b, z0), (b, z1), (a, z1)]
        wall(M, P, [W], x, reg, uv); wall(M, P, [W], x - .034, reg, uv, -1); wall(M, W, [], x - .006, 'train_glass'); edge = sorted((c, c + d * .035))
        if LOD[0]: rim(M, [(W, x), (W, x - .034)], 'seal'); wall(M, [(edge[0], z0), (edge[1], z0), (edge[1], z1), (edge[0], z1)], [], x + .002, 'rubber'); continue
        m = W.mean(0); g = lambda e: W + unit(W - m) * e; rim(M, [(g(.020), x - .001), (g(.018), x + .006), (g(.002), x + .006), (W, x - .0065)], 'seal'); rim(M, [(W, x - .006), (W, x - .034)], 'seal'); box(M, (x - .034, x + .006), edge, (z0, z1), 'rubber', .006); box(M, (x - .001, x + .010), sorted((c + d * .050, c + d * .075)), (1.95, 2.35), 'silver', .003)
        M.add([(x - .034, a, z0), (x, a, z0), (x, b, z0), (x - .034, b, z0)], [(0, 1, 2, 3)], 'seal', np.tile([0, 0, -1.], (4, 1)))
    return M

# ---------- cab end
def frame_line(x, zb, zt, r, rt):
    """Half outline round the panes, (x, z) from the middle of the top over the side to the middle of the foot; always the same number of points"""
    top = lambda u: zt - .132 * u * u; n = (9, 5, 7, 9, 5) if LOD[0] == 0 else (4, 2, 3, 5, 2) if LOD[0] == 1 else (4, 2, 2, 3, 2); arc = lambda a, b, c, k: (lambda s: (1 - s) ** 2 * a + 2 * s * (1 - s) * b + s ** 2 * c)(np.linspace(0, 1, k)[:, None]) if k > 2 else np.array([a, c]); u = (x - rt) * (1 - (1 - np.linspace(0, 1, n[0])) ** 1.7); A = np.c_[u, top(u)]
    c = np.array([x, top(x)]); B = arc(A[-1], c, c - (0, rt), n[1]); D = arc(np.array([x, zb + r]), np.array([x, zb]), np.array([x - r, zb]), n[3]); S = np.linspace(B[-1], D[0], n[2]); E = np.linspace(D[-1], (0, zb), n[4]); return np.r_[A, B[1:], S[1:], D[1:], E[1:]]
def fan(way, P):
    """Closed line of points as a fan from the point that gives the least area: that one does not fold over itself"""
    F = [[(way[k], way[(k + j) % len(way)], way[(k + j + 1) % len(way)]) for j in range(1, len(way) - 1)] for k in range(len(way))]; return min(F, key=lambda f: sum(np.linalg.norm(np.cross(P[v] - P[u], P[w] - P[u])) for u, v, w in f))
class Shell(kit.Body):
    def fill(s, L, view, holes=(), *a, **k):
        """Body.fill drops the flat triangle between a rim edge and a point it added just inside; three.js then shows the sky through it. Close each one with a fan along the open edges, turned as its neighbours are. turn keeps how every triangle faces: some stand so steep that Mesh.add turns them the wrong way by their normals, so nose() sets it again"""
        P, tri = super().fill(L, view, holes, *a, **k); tri = [tuple(q) for q in tri.tolist()]; key = lambda a, b: (min(a, b), max(a, b)); used = collections.Counter(key(q[i], q[i - 1]) for q in tri for i in range(3)); rim, m = set(), 0
        for q in (L, *holes): rim |= {key(m + i, m + (i + 1) % len(q)) for i in range(len(q))}; m += len(q)
        near = collections.defaultdict(list); [(near[a].append(b), near[b].append(a)) for (a, b), c in used.items() if c == 1 and (a, b) not in rim]
        for a, b in rim:
            if used[a, b]: continue
            way = [a]
            while way[-1] != b: way.append(next(q for q in near[way[-1]] if q not in way[-2:]))
            same = any((q[i - 1], q[i]) == (a, way[1]) for q in tri for i in range(3)); f = fan(way[::-1] if same else way, P); tri += f
        s.turn = {frozenset(q): q for q in tri}; return P, np.array(tri)
def nose():
    """Cab end about the middle of the nose at rail height: red shell with its ledge, raised frame, dark field with the panes and the sign, lamps, bumper, plough. Built for x > 0 and mirrored"""
    M, Y, o = Mesh(), Mesh(), Mesh(); fine = FINE[LOD[0]]; tol, far = fine['tol'], fine['longest']; line = lambda p: thin(p, tol * .8, far * .8, turn=Q(8, 16, 40)); near = LOD[0] == 0
    R1, R2, G, I, K = frame_line(1.392, 1.945, 3.755, .52, .05), frame_line(1.362, 1.958, 3.748, .50, .05), frame_line(1.325, 1.972, 3.744, .47, .05), frame_line(1.255, 1.985, 3.740, .43, .05), frame_line(1.142, 2.050, 3.685, .36, .03)
    P = lambda q, d: fr(q[:, 0], q[:, 1], d); red = lambda A, B: loft(Y, [A, B], 'front', unroll(np.r_[A, B]), shut=False)
    # smooth shell from the seam to the outer ridge, with a hole for the lamps
    a = np.radians(np.linspace(0, 80, 200)); c = (0, -1.58, 3.0); top = hit(front, c, np.c_[0 * a, np.sin(a), np.cos(a)]); r1 = P(R1, 0); top = np.r_[top[top[:, 2] > r1[0, 2] + .004], r1[:1]]; a = np.radians(np.linspace(0, 90, 160)); foot = hit(front, (.8, -float(SEAM(1.40)), 1.40), np.c_[np.sin(a), np.cos(a), 0 * a]); foot = np.r_[fr(np.linspace(0, .79, 30), 1.40), foot]
    up = outline(1.40); up = np.c_[up[:, 0], -SEAM(up[:, 1]), up[:, 1]]; foot[-1] = up[0]; top[0] = up[-1]; seam = line(fr(np.zeros(60), np.linspace(1.945, 1.40, 60))); E = [line(top), r1, seam, line(foot), line(up)]; loop = np.concatenate([e[:-1] for e in E]); loop[np.abs(loop[:, 0]) < 1e-6, 0] = 0
    out = fillet([(.335, 1.495), (1.0, 1.495), (1.0, 1.797), (.335, 1.797)], .075, Q(6, 3, 2)); lamp = thin(fr(*resample(np.vstack([out, out[:1]]), .01)[:-1].T), tol, far, closed=True, turn=Q(16, 40, 90)); B = Shell(front, **fine); at = Y.count; hole = B.panel(Y, 'front', View((.62, .70, .36), c=(.8, -.6, 2.4)), loop, holes=[lamp] if near else [], uvmap=lambda p, n: unroll(p), turn=False)
    Y.f = [tuple(at + i for i in B.turn.get(frozenset(i - at for i in q), [i - at for i in q])) for q in Y.f]
    b = np.c_[up[:, 0], up[:, 1] - STRIP, up[:, 2]]; j = [int(np.abs(np.linalg.norm(up - q, axis=1)).argmin()) for q in line(up)]; n = np.c_[normal(section, np.c_[up[:, 0], 0 * up[:, 0], up[:, 2]])]; lift = lambda q, d: q + n[j] * d; loft(o, [lift(up[j], .000), lift(up[j], .015), lift(b[j], .015), lift(b[j], -.002)], 'strip', shut=False)
    if not near: s = frame_line(1.392, 1.945, 3.755, .52, .05); s[:, 0] *= 1.035; s[:, 1] += np.where(s[:, 1] > 2.8, .09, -.05); red(P(s, .06), r1)      # skirt behind the coarse shell
    # ridge, channel, raised frame, step down to the panes
    r2, i, k = P(R2, -.002), P(I, -.052), P(K, -.047); red(r1, r2)
    if LOD[0] == 2: red(r2, i)
    else: g = P(G, .035); red(r2, g); red(g, i)
    red(i, k); e = P(K, .018); red(k, e); f = lambda q, d: fr(q[:, 0], q[:, 1], d); up_ = np.array([0, .93, .37])
    # red panel under the panes
    ZF = 2.50; edge = K[np.argmax(K[:, 1] < ZF) - 1:]; zs = np.r_[2.050, np.linspace(2.075, ZF, Q(7, 4, 2))] if LOD[0] < 2 else np.array([2.05, ZF]); rows = []
    for z in zs: xm = np.interp(z, *(lambda q: (q[:, 1] + 1e-9 * np.arange(len(q)), q[:, 0]))(edge[::-1][Q(4, 1, 1):])) if z > 2.051 else .782; xm += Q(.015, .04, 0); rows.append(fr(np.linspace(0, xm, Q(7, 4, 2)), z, .016))
    V = np.concatenate(rows)
    if LOD[0] < 2: Y.add(V, quads(len(rows), len(rows[0])), 'front', normal(front, V + (0, .016, 0)), unroll(V))
    else: q = np.r_[[(0, ZF), (1.142, ZF)], K[K[:, 1] < ZF - .01]]; sheet(Y, q, [], lambda q: f(q, .012), up_, 'front', lambda q: unroll(f(q, .012)))
    if near: x = np.linspace(0, 1.137, 9); Y.add(np.r_[fr(x, 2.316, .010), fr(x, 2.325, .010)], quads(2, 9), 'gap', np.tile(up_, (18, 1))); [disc(Y, fr(u, 2.34, .012)[0], .009, 'gap', up_, .3, 6) for u in (.35, 1.08)]
    # dark field: two panes, sign
    field = np.r_[[(0, ZF)], [(v, ZF) for v in (.3, .6, .9)], [(1.142, ZF)], K[K[:, 1] > ZF][::-1]]
    if LOD[0] == 2: field[field[:, 1] < ZF + .001, 1] -= .02; sheet(o, field, [], lambda q: f(q, .016), up_, 'mask'); sheet(o, np.array([(.093, 2.53), (1.09, 2.53), (1.09, 3.29), (.093, 3.29)]), [], lambda q: f(q, -.014), up_, 'glass_far', lambda q: 60 + (q - q.min(0)) * 30); sheet(o, np.array([(0, 3.40), (.43, 3.40), (.43, 3.61), (0, 3.61)]), [], lambda q: f(q, -.014), up_, 'black')
    else:
        pn, sg = fillet([(.095, 2.530), (1.092, 2.530), (1.092, 3.295), (.095, 3.295)], .035, Q(4, 2, 2)), np.array([(0, 3.393), *fillet([(0, 3.393), (.462, 3.393), (.462, 3.625), (0, 3.625)], np.array([0, .035, .035, 0]), Q(4, 2, 2))[1:-1], (0, 3.625)]); field = np.r_[field, sg[::-1]]; dense = lambda q: np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, math.ceil(np.linalg.norm(b - a) / .16)) + 1)[:-1, None] for a, b in zip(q, np.roll(q, -1, 0))])
        sheet(o, field, [dense(pn) if near else pn], lambda q: f(q, .016), up_, 'mask'); pn = (dense(pn) if near else pn)[::-1]; A = [f(pn, .016), f(inset(pn, .012), .016), f(inset(pn, .016), .034)]; loft(o, [A[0], A[0] + (0, .004, .0), A[1] + (0, .004, 0), A[2]] if near else [A[0], A[2]], 'seal'); g = inset(pn, .016); sheet(o, g, [], lambda q: f(q, .034), up_, 'train_glass'); z0, z1 = 2.93, 3.285; o.add(np.r_[fr([.115, 1.075], z0, .041), fr([.115, 1.075], z1, .041)], quads(2, 2), 'blind', np.tile(up_, (4, 1)), [(4, 290), (236, 290), (4, 4), (236, 4)])
        q = sg[::-1]; loft(o, [f(q, .016), f(q, .008), f(inset(q, .0) * (.965, 1) + (0, 0), .008), f(np.c_[np.minimum(q[:, 0], .435), np.clip(q[:, 1], 3.412, 3.606)], .032)] if near else [f(q, .016), f(np.c_[np.minimum(q[:, 0], .435), np.clip(q[:, 1], 3.412, 3.606)], .028)], 'black', shut=False)
    if near:      # lamps: gap, red frame, dark box with three round lamps
        h = hole[1][::-1]; mid = np.array([.6675, 0, 1.646]); sc = lambda q, dx, dz: q - (np.sign(q - mid) * np.minimum((dx, 9, dz), np.abs(q - mid)) * (1, 0, 1)); f2 = lambda q, d: fr(q[:, 0], q[:, 2], d); a1 = sc(h, .007, .007); w = sc(h, .040, .038); strip(o, h, f2(h, .012), 'gap', (.667, 4, 1.65), True); strip(o, f2(h, .012), f2(a1, .012), 'gap', (.667, 4, 1.65), True); loft(Y, [f2(a1, .012), f2(a1, .001), f2(w, .001), f2(w, .012)], 'front', unroll(np.r_[a1, a1, w, w])); bk = np.c_[w[:, 0], np.full(len(w), -.115), w[:, 2]]; strip(o, f2(w, .012), bk, 'lampback', (.667, 4, 1.65), True); sheet(o, bk[:, [0, 2]], [], lambda q: np.c_[q[:, 0], np.full(len(q), -.115), q[:, 1]], (0, 1, 0), 'lampback')
        for u, z, rr, mt in ((.858, 1.646, .078, 'lamp_head'), (.665, 1.640, .060, 'lamp_tail'), (.505, 1.640, .060, 'amber')): c = np.array([u, -.085, z]); disc(o, c, rr, mt, dome=.18, k=16, side=.5 * (mt == 'lamp_tail') if mt != 'amber' else None); v, fa, nn = lathe([(rr + .013, -.030), (rr + .013, .008), (rr - .002, .012), (rr - .006, .0)], Q(20, 8), axis=1); v, fa, nn, _ = kit.facet(v, fa); good = sum(nn[list(q)].sum(0) @ (v[list(q)].mean(0) * (1, 0, 1)) for q in fa[:Q(20, 8)]) > 0; o.add(v, fa, 'chrome', nn if good else -nn, at=c)
    if LOD[0] < 2:      # inside of the cab
        o.add([(0, -.75, 2.46), (1.30, -.85, 2.46), (LINING, -1.4, 2.46), (0, -1.4, 2.46)], [(0, 1, 2, 3)], 'dash', np.tile([0, 0, 1.], (4, 1))); o.add([(0, -1.4, 2.46), (LINING, -1.4, 2.46), (LINING, -1.4, FLOOR), (0, -1.4, FLOOR)], [(0, 1, 2, 3)], 'dash', np.tile([0, -1., 0], (4, 1))); o.add([(0, -1.39, 1.3), (LINING, -1.39, 1.3), (LINING, -1.39, 2.45), (0, -1.39, 2.45)], [(0, 1, 2, 3)], 'gap', np.tile([0, 1., 0], (4, 1))); q = fr(np.linspace(0, 1.13, 5), 2.51, .036); strip(o, q, np.c_[q[:, 0], q[:, 1] - .20, np.full(5, 2.46)], 'dash', (0, -.6, 6)); q = fr(np.linspace(0, 1.13, 5), 3.40, .036); strip(o, q, np.c_[q[:, 0] * 1.05, np.full(5, -2.84), np.full(5, 3.42)], 'dark_in', (0, -1.5, 0)); u, v = np.array([1.11, q[-1, 1] + .02, 3.405]), LINING + .01; o.add([u, (v, q[-1, 1] - .78, 3.405), (v, -2.85, 3.425), (1.10, -2.85, 3.425)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 0, -1.], (4, 1)))      # corner of the ceiling beside the pane
        w_ = [np.array([fr(x_, z, .038)[0] for z in (2.46, 2.8, 3.1, 3.42)]) for x_ in (1.066, 1.12)]; strip(o, *w_, 'dark_in', (1.1, 6, 6)); q = w_[1]; strip(o, q, np.c_[np.full(4, LINING), q[:, 1] - .80, q[:, 2]], 'dark_in', (0, -1.8, 2.9)); o.add([(0, -1.4, FLOOR), (LINING, -1.4, FLOOR), (LINING, -2.84, FLOOR), (0, -2.84, FLOOR)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 0, 1.], (4, 1))); o.add([(0, -2.84, FLOOR), (LINING, -2.84, FLOOR), (LINING, -2.84, 3.43), (0, -2.84, 3.43)], [(0, 1, 2, 3)], 'dark_in', np.tile([0, 1., 0], (4, 1)))
    if not near: q = [(.375, 1.535), (.96, 1.535), (.96, 1.757), (.375, 1.757)]; sheet(o, q, [], lambda q: fr(q[:, 0], q[:, 1], -.008), (0, 1, 0), 'lampback'); disc(o, (.858, -.032, 1.646), .078, 'lamp_head', side=0); disc(o, (.665, -.026, 1.64), .06, 'lamp_tail' if LOD[0] == 1 else 'red_far', side=.5 if LOD[0] == 1 else None); disc(o, (.505, -.018, 1.64), .06, 'amber')
    # bumper round the corner, wall under it, plough
    a = np.radians(np.linspace(8, 90, Q(9, 5, 3))); ring_ = lambda d, z, x0, y1: (lambda F: np.r_[hit(F, [(x0, -y1, z)], [(0, 1., 0)]), hit(F, (.80, -y1, z), np.c_[np.sin(a), np.cos(a), 0 * a])])(lambda p: front(p) - d)
    t0, t1, l0, l1 = ring_(.0, 1.402, .700, .86), ring_(.045, 1.400, .700, .86), ring_(.045, 1.222, .700, .86), ring_(-.05, 1.222, .700, .86); w0 = ring_(-.05, .915, .640, .86); w1 = l1.copy(); w1[0] = w0[0] + (0, 0, .307); w1[0, 1] = l1[0, 1]; w0[0, 1] = w1[0, 1]
    loft(o, [t0, t1, l0, l1], 'slate', shut=False); loft(o, [w1, w0], 'apron', shut=False)
    if LOD[0] < 2: q = np.array([t0[0] - (0, .10, 0), t1[0], l0[0], l1[0] - (0, .10, 0)]); o.add(q, [(0, 1, 2, 3)], 'slate', np.tile([-1., 0, 0], (4, 1))); q = np.array([w1[0], w0[0], w0[0] - (0, .5, 0), w1[0] - (0, .5, 0)]); o.add(q, [(0, 1, 2, 3)], 'apron', np.tile([-1., 0, 0], (4, 1)))
    p = np.array; A, B_, C0, C1 = p([0, -.07, .275]), p([1.168, -.285, .441]), p([0, -.055, .47]), p([.365, -.075, .490]); i = int(np.abs(w0[:, 0] - 1.24).argmin()); H_ = p([w0[-1, 0], -1.05, .80]); uv = lambda q: np.c_[20 + (q[:, 0] + np.maximum(-q[:, 1] - .3, 0)) * 440, 160 - (q[:, 2] - .27) * 230]
    F = [p([A, B_, C1]), p([A, C1, C0]), p([C1, B_, w0[i]]), *(p([C1, w0[k + 1], w0[k]]) for k in range(i)), *(p([B_, w0[k], w0[k + 1]]) for k in range(i, len(w0) - 1)), p([B_, H_, w0[-1]])]; D = w0[0]
    for q in F: c_ = np.cross(q[1] - q[0], q[2] - q[0]); c_ = unit(c_ * np.sign(c_ @ (.5, 1, .1))); o.add(q, [(0, 1, 2)], 'apron', np.tile(c_, (3, 1)), uv(q)); LOD[0] == 2 or o.add(q - c_ * .012, [(0, 1, 2)], 'under', np.tile(-c_, (3, 1)))
    if LOD[0] < 2: k = len(w0); [o.add(np.r_[u, v] - np.tile(np.c_[np.linspace(0, .012, k), np.full(k, .012), np.zeros(k)], (2, 1)), quads(2, k), 'under', np.tile([-.3, -1., 0], (2 * k, 1))) for u, v in ((w1, w0), (t1, l0))]
    back = lambda q: q - (0, .30, 0); [strip(o, [u, v], [back(u), back(v)], 'under', e) for u, v, e in ((C0, C1, (0, -.2, 2)), (C1, D, (-1, -.2, 1.2)))]
    o.add([(HW - .09, -.795, .99), (HW, -.795, .99), (HW, -.795, 1.24), (HW - .09, -.795, 1.24)], [(0, 1, 2, 3)], 'under', np.tile([0, 1., 0], (4, 1))); o.add([(0, -.70, .30), (1.40, -.70, .60), (1.40, -.70, 1.45), (0, -.70, 1.45)], [(0, 1, 2, 3)], 'gap', np.tile([0, 1., 0], (4, 1))); o.add([(0, -.71, .30), (1.40, -.71, .60), (1.40, -.71, 1.45), (0, -.71, 1.45)], [(0, 1, 2, 3)], 'under', np.tile([0, -1., 0], (4, 1))); q = line(foot); strip(o, q, np.c_[q[:, 0] * .985, np.minimum(q[:, 1], -.70 + 0 * q[:, 1]), np.full(len(q), 1.402)], 'dredge', (0, -.3, -3))
    for S in (Y, o):
        m = Mesh(); m.join(S, mirror=True); u = m.uv[-1]; x0, y0, w, h = X.REG['front']; k = (2 * x0 + w - 1) / X.W; f_ = (u[:, 0] < (x0 + w + 1) / X.W) & (u[:, 1] < 1 - (y0 - 1) / X.H) & (u[:, 1] > 1 - (y0 + h + 1) / X.H); m.uv[-1] = np.c_[np.where(f_, k - u[:, 0], u[:, 0]), u[:, 1]]; M.join(S).join(m)
    c = Mesh(); T.coupler(c); M.join(c, moved(0, 0, .075))
    if LOD[0] == 2: return M
    x = np.array([.435, .145, -.145, -.435]); q = np.r_[fr(x, 3.412, .030), fr(x, 3.606, .030)]; M.add(q, quads(2, 4), 'sign_front', np.tile(up_, (8, 1)), np.r_[np.c_[np.linspace(0, 1, 4), np.full(4, .752)], np.c_[np.linspace(0, 1, 4), np.full(4, .998)]])
    for a_, b_ in ((-.10, -.24), (.36, .20)):      # wipers stand on the lower edge, viewer's x to the right
        p0, p1 = fr(a_, 2.515, -.020)[0], fr(b_, 3.20, -.012)[0]; mid = p0 + (p1 - p0) * .52; rod(M, [p0 - (0, .03, 0), p0], .016, 'black', 6); rod(M, [p0, mid], .007, 'chrome', 5); rod(M, [mid - (p1 - p0) * .12, p1], .009, 'black', 5)
    if near: M.put(lathe([(0, .02), (.06, .02), (.075, -.02)], 10, axis=1), 'black', at=(-.28, -.685, 1.17)); [rod(M, spline([(x_, -.70, 1.22), (x_ * .9, -.35, .80), (x_ * .7, -.25, .58), (x_ * .4, -.70, .62)], 4), .024, 'hose', 6) for x_ in (-.55, -.42, .40, .52)]
    return M

# ---------- roof, underneath, inside
def roof(M, kind):
    d = lambda v: LEN[kind] / 2 - v; Z = 3.86
    T.hood(M, d(14.0), d(11.2), .74, .57, Z, 4.43, .40, .30, [(d(13.7), d(12.65)), (d(12.55), d(11.5))], fan=True)
    if kind == 'cab':
        T.hood(M, d(3.8), d(2.0), .58, .47, Z + .02, 4.17, .12, .12, [(d(3.6), d(2.95)), (d(2.85), d(2.2))]); pantograph(M, d(19.6))
        if LOD[0] < 2: box(M, (-1.02, -.84), (d(2.5), d(2.2)), (3.72, 3.93), 'arm_dark', .02); rod(M, [(-.93, d(2.35), 3.92), (-.93, d(2.35), 4.24)], .018, 'arm_dark', 6)
    if LOD[0]: return
    for v in (5.0, 9.0, 16.4) if kind == 'cab' else (3.4, 8.2, 17.0, 20.6): M.put(lathe([(.10, -.06), (.10, .03), (.16, .035), (.17, .055), (.10, .09), (0, .10)][::-1], 9, axis=2), 'vent', at=(0, d(v), CREST))
    for s in (-1, 1): rod(M, [(s * 1.10, d(LEN[kind] - .4), 3.785), (s * 1.10, d(2.0 if kind == 'cab' else .4), 3.785)], .012, 'arm_dark', 5)
def pantograph(M, y):
    """Single arm for 25 kV, raised to a wire at 5.50 (estimate as for the Cascais train): lower arm leans back, the upper one spreads to the head (photos 05, 08)"""
    Z, K, H = 4.12, 4.95, 5.47; P = lambda x, a, z: np.array([x, y + a, z], float); ins = [(0, .34), (.05, .34), (.05, .30), (.115, .275), (.06, .24), (.115, .205), (.06, .17), (.115, .135), (.06, .10), (.115, .065), (.06, .03), (.06, -.06)] if not LOD[0] else [(0, .34), (.09, .34), (.09, -.06)]
    for x, a in ((-.5, -.7), (.5, -.7), (-.5, .7), (.5, .7)): M.put(lathe(ins, Q(8, 6, 4), axis=2), 'insulator', at=P(x, a, Z - .33))
    for a in (-.7, .7): box(M, (-.58, .58), (y + a - .035, y + a + .035), (Z - .02, Z + .05), 'arm_dark', .005)
    for x in (-.30, .30): box(M, (x - .03, x + .03), (y - .75, y + .75), (Z + .03, Z + .09), 'arm_dark', .005)
    rod(M, [P(-.34, .45, Z + .12), P(.34, .45, Z + .12)], .05, 'arm_dark'); rod(M, [P(0, .45, Z + .12), P(0, -.95, K)], np.array([.055, .040]), 'arm_dark', 8); rod(M, [P(-.12, -.95, K), P(.12, -.95, K)], .045, 'arm_dark', 8)
    for s in (-1, 1): rod(M, [P(s * .08, -.95, K), P(s * .50, .10, H - .03)], .017, 'arm_dark', 6)
    rod(M, [P(.10, .42, Z + .10), P(.05, -.93, K - .02)], .014, 'arm_dark', 5); rod(M, [P(-.52, .10, H - .03), P(.52, .10, H - .03)], .014, 'arm_dark', 5)
    for a in (-.08, .28): x = [(-.80, -.20), (-.72, -.06), (-.60, 0), (.60, 0), (.72, -.06), (.80, -.20)]; rod(M, [P(u, a, H - .02 + v) for u, v in x], .013, 'arm_dark', 5); box(M, (-.58, .58), (y + a - .022, y + a + .022), (H - .012, H + .022), 'carbon', .003)
    [box(M, (x - .012, x + .012), (y - .08, y + .28), (H - .035, H - .014), 'arm_dark', 0) for x in (-.5, .5)]
    if LOD[0] == 2: return
    for a, x in ((-1.35, .35), (-1.75, .35), (-1.35, -.35), (-1.75, -.35)): M.put(lathe(ins, Q(8, 6, 4), axis=2), 'insulator', at=P(x, a, Z - .33))      # switch gear behind it
    for x in (-.35, .35): box(M, (x - .03, x + .03), (y - 1.85, y - 1.25), (Z - .02, Z + .04), 'copper', 0)
    rod(M, [P(.35, -1.3, Z + .02), P(.30, -.74, Z + .05)], .015, 'copper', 5)
def underneath(M, kind):
    L = LEN[kind]; d = lambda v: L / 2 - v; h = np.linspace(-L / 2 + .004, L / 2 - (.86 if kind == 'cab' else .004), 7); w = HW - .03
    for a, b in zip(h, h[1:]): M.add([(-w, a, 1.098), (w, a, 1.098), (w, b, 1.098), (-w, b, 1.098)], [(0, 1, 2, 3)], 'under', np.tile([0, 0, -1.], (4, 1)))
    for a, b, x0, x1, z0, z1, m in UNDER[kind]:
        box(M, (x0, x1), (d(b), d(a)), (z0, z1), m, .015)
        if LOD[0]: continue
        s = np.sign(x0 + x1); x = max(abs(x0), abs(x1)); k = max(1, int((b - a) / .62)); w_ = (b - a) / k      # lids with clasps on the outer side
        for i in range(k): u, v = sorted((s * (d(a) - i * w_ - .035), s * (d(a) - (i + 1) * w_ + .035))); o = Mesh(); box(o, (x - .004, x + .010), (u, v), (z0 + .05, z1 - .14), m, .008); box(o, (x + .004, x + .020), ((u + v) / 2 - .03, (u + v) / 2 + .03), (z1 - .20, z1 - .15), 'rust', 0); M.join(o, turned(s))
    if LOD[0]: return
    for x, z in ((.30, 1.078), (-.30, 1.076)): rod(M, [(x, d(6.0), z), (x, d(L - 5.4), z)], .020, 'rust', 6)
    for x in (-.95, .95) if kind == 'trailer' else (-.95,): M.put(lathe([(0, -.55), (.17, -.53), (.215, -.44), (.215, .44), (.17, .53), (0, .55)][::-1], 10, axis=1), 'under', at=(x, d(10.3 if x < 0 else 8.9), .74)); [box(M, (x - .02, x + .02), (d(10.3 if x < 0 else 8.9) + k - .02, d(10.3 if x < 0 else 8.9) + k + .02), (.93, 1.10), 'under', 0) for k in (-.3, .3)]
def room(M, kind):
    """Passenger room between the end walls; the cab lies in front of it"""
    L = LEN[kind]; y0, y1 = -L / 2 + .06, L / 2 - (2.88 if kind == 'cab' else .06); n = math.ceil((y1 - y0) / Q(1.4, 6)); e = np.linspace(y0, y1, n + 1)
    for a, b in zip(e, e[1:]): [M.add([(0, a, FLOOR), (s * LINING, a, FLOOR), (s * LINING, b, FLOOR), (0, b, FLOOR)], [(0, 1, 2, 3)], 'floor', np.tile([0, 0, 1.], (4, 1)), [(0, 0), (0, 192), (264, 192), (264, 0)]) for s in (-1, 1)]
    for y, s in ((y0, 1), (y1, -1)): M.add([(-LINING, y, FLOOR), (LINING, y, FLOOR), (LINING, y, 3.22), (.9, y, 3.48), (-.9, y, 3.48), (-LINING, y, 3.22)], [tuple(range(6))], 'wall', np.tile([0, s, 0.], (6, 1))); q = y + s * .006; M.add([(-.40, q, FLOOR), (.40, q, FLOOR), (.40, q, 3.20), (-.40, q, 3.20)], [(0, 1, 2, 3)], 'arm', np.tile([0, s, 0.], (4, 1)))
    for s in (-1, 1):
        o = Mesh(); h0, h1 = sorted((s * y0, s * y1)); T.run(o, [(0, 3.485), (.9, 3.46), (LINING, 3.21)], h0, h1, 'white'); k = math.ceil((h1 - h0) / Q(1.4, 6)); w = (h1 - h0) / k
        for i in range(k): rod(o, [(.62, h0 + i * w + .03, 3.445), (.62, h0 + (i + 1) * w - .03, 3.445)], .026, 'lamp_inside', 4)
        C = doors(kind, s); D = [h0, *(v for c in C for v in (c - .95, c + .95)), h1]
        for a, b in zip(D[::2], D[1::2]):
            m = int((b - a - .1) / .88); t = (b - a - .88 * m) / 2
            for i in range(m):
                for x, l in ((1.115, 0), (.66, 1)): keep = LOD[0]; LOD[0] = max(l, keep); T.seat(o, x, a + t + .88 * i + .44, 1 if i % 2 else -1); LOD[0] = keep      # simpler seats away from the windows
        if not LOD[0]:
            for c in C:
                for f in (-1, 1): rod(o, [(.56, c + f * .86, FLOOR), (.56, c + f * .86, 3.47)], .017, 'post', 5); box(o, (.56, LINING), (c + f * .86 - .012, c + f * .86 + .012), (FLOOR + .02, FLOOR + .95), 'wall', 0); rod(o, [(.56, c + f * .86, 2.25), (LINING, c + f * .86, 2.25)], .013, 'post', 4)
        M.join(o, turned(s))
def body(kind):
    M = Mesh(); L = LEN[kind]; [side(M, kind, s) for s in (1, -1)]; T.tail(M, -L / 2, -1); roof(M, kind); underneath(M, kind)
    if kind == 'cab': M.join(nose(), moved(0, L / 2))
    else: T.tail(M, L / 2, 1)
    if LOD[0] < 2: room(M, kind)
    return M
def logo(M, q, n): M.add(q, [(0, 1, 2, 3)], 'train_brand', np.tile(np.array(n, float), (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)])      # corners: lower left, then round to the left
def brand(kind, end):
    """The operator's signs: over every door, and on the front of a motor car (end), in the frame of the car"""
    M = Mesh()
    if LOD[0] < 2:
        for s in (1, -1):
            o = Mesh(); [logo(o, [(HW + .003, h - .245, 3.238), (HW + .003, h + .245, 3.238), (HW + .003, h + .245, 3.483), (HW + .003, h - .245, 3.483)], (1, 0, 0)) for h in (c + .54 for c in doors(kind, s))]; M.join(o, turned(s))
    if end: d = Q(.010, .008, .002); q = np.concatenate([fr([1.03, .51], z, d) for z in (2.055, 2.315)])[[0, 1, 3, 2]]; logo(M, q + (0, LEN[kind] / 2, 0), (0, .93, .37))
    return M
T.pieces = pieces      # read by the shared check
def facing(col, tol=.002, views=100, rays=2500):
    """kit.facing with every eye outside: its ring passes between the side and the lining of a car this long"""
    from mathutils.bvhtree import BVHTree; V, F, who = [], [], []
    for o in col.objects:
        n = len(V); V += [o.matrix_world @ p.co for p in o.data.vertices]
        for p in o.data.polygons:
            m = o.data.materials[p.material_index]
            if m.surface_render_method != 'BLENDED': F.append(tuple(i + n for i in p.vertices)); who.append((o.name, not m.use_backface_culling))
    P = np.array(V); lo, hi = P.min(0), P.max(0); mid, half = (lo + hi) / 2, (hi - lo) / 2; tree = BVHTree.FromPolygons(V, F); r = np.random.default_rng(1); hits, bad = 0, {}
    for i in range(views):
        a = i * 2.39996; away, z = ((1.0, 1.6), (2.0, 1.7), (3.0, 1.0), (2.0, 2.8))[i % 4]; e = mid[:2] + (half[:2] + away) * (math.cos(a), math.sin(a)); e[0] = math.copysign(max(abs(e[0]), 1.8), e[0]) if abs(e[1] - mid[1]) < half[1] + .3 else e[0]; eye = kit.Vector((*e, z))
        for q in r.uniform(lo, hi, (rays, 3)).tolist():
            d = (kit.Vector(q) - eye).normalized(); at, n, f, _ = tree.ray_cast(eye, d)
            if f is None: continue
            hits += 1
            if n @ d > .02 and not who[f][1]: bad.setdefault(who[f][0], []).append(at)
    share = sum(map(len, bad.values())) / hits; print('FACING', col.name, round(share, 5)); assert share <= tol, f'{col.name}: faces seen from behind {share:.4f} {[(k, len(b), np.median(np.abs(b), 0).round(2).tolist()) for k, b in bad.items()]}'; return []
kit.facing = facing
def rays(n=60000):
    """What corners() looks along: name, eyes, targets, and how near the middle of the car a ray may get before it meets something.
    front: from ahead through the round of the red frame. seam: from the platform at the joint of red shell, grey band and steel, a third of them square on from (3.5, -1.1, 2.52); there also the dark inside may not show"""
    r = np.random.default_rng(4); k = r.choice([-1, 1], n); out = [('front', np.c_[r.uniform(-4, 4, n), r.uniform(.6, 6, n), r.uniform(1.2, 3.4, n)], np.c_[r.uniform(1.0, 1.44, n) * k, r.uniform(-1.35, -.45, n), r.uniform(2.9, 3.8, n)], np.zeros(n))]
    z = r.uniform(1.45, 3.4, n); u = outline(1.40); x = np.interp(z, u[:, 1], u[:, 0]); eye = np.c_[HW + r.uniform(1, 3.5, n), r.uniform(-4, 2, n), r.uniform(1.6, 2.9, n)]; eye[::3] = 3.5, -1.1, 2.52
    return out + [('seam', eye * np.c_[k, k * k, k * k], np.c_[x * k, -SEAM(z) - r.uniform(-.02, STRIP + .04, n), z], x - .04)]
def corners(C):
    """Both sides, all levels: no ray may meet the back of a face first, as three.js shows the sky there. Rays into a pane do not count: what lies behind glass is for facing(). Both ends share one mesh"""
    from mathutils.bvhtree import BVHTree; bad = []
    for lod, c in enumerate(C):
        o = c.objects[f'body_1_{lod}']; F = o.data.polygons; pane = [o.data.materials[p.material_index].name == 'train_glass' for p in F]; tree = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in F])
        assert c.objects[f'body_4_{lod}'].data is o.data
        for name, eye, to, least in rays():
            k = 0
            for e, t, x in zip(eye.tolist(), to.tolist(), least.tolist()):
                d = (kit.Vector(t) - kit.Vector(e)).normalized(); at, m, f, _ = tree.ray_cast(kit.Vector(e), d)
                if f is not None and not pane[f] and m @ d > .02 or x and (f is None or abs(at.x) < x): k += 1; at_ = at and tuple(round(v, 2) for v in at)
            print('CORNERS', name, 'level', lod, k, 'of', len(eye)); k > 3 * (name == 'front') and bad.append(f'{name}, level {lod}: {k} rays go through, one to {at_}')      # front: up to 3 of 60,000 are seams under a millimetre
    assert not bad, bad

# ---------- one level of the whole train
def build(col, lod):
    LOD[0] = lod; kit.COARSE[0] = lod > 0; T.RND = np.random.default_rng(2300); up = kit.empty(f'train_LOD{lod}', col, (0, 0, 0)); have = {}
    def obj(make, key, name, at, parent, turn=0):
        o = make().obj(name, col, at, parent, ground=None) if key not in have else kit.Mesh().obj(name, col, at, parent, share=have[key]); have.setdefault(key, o); o.rotation_euler[2] = turn; return o
    for i, (kind, y) in enumerate(zip(CARS, T.place()), 1):
        car = kit.empty(f'car{i}_{lod}', col, (0, y, 0)); car.parent = up; car.rotation_euler[2] = math.pi * (i == 4); car['length'] = LEN[kind]; n = lambda q: f'{q}_{i}_{lod}'; obj(lambda: body(kind), ('body', kind), n('body'), (0, 0, 0), car); cab = kind == 'cab'
        if lod < 2 or cab: obj(lambda: brand(kind, cab), ('brand', kind), f'brand_cp_{lod}' if i == 1 else f'brand_cp_rear_{lod}' if i == 4 else f'brand_cp_side_{i}_{lod}', (0, 0, 0), car)
        for p, y in enumerate(PIVOTS[kind], 1):
            if lod == 2: continue
            g = obj(lambda: T.bogie(RADIUS[kind]), ('bogie', cab), f'bogie_{i}{p}_{lod}', (0, y, 0), car)
            for w, e in enumerate((BASE / 2, -BASE / 2), 1): o = obj(lambda: T.wheelset(RADIUS[kind]), ('wheel', cab), f'wheel_{i}{p}{w}_{lod}', (0, e, RADIUS[kind]), g); o['wheel_radius'] = RADIUS[kind]
        if lod == 2: continue
        for s in (1, -1):
            cs = doors(kind, s)
            for d in (1, -1): o = obj(lambda: leaves(cs, d), ('door', cab, s if cab else 0, d), f'door_{"right" if s > 0 else "left"}_{"a" if d > 0 else "b"}_{i}_{lod}', (0, 0, 0), car, 0 if s > 0 else math.pi); o['open_metres'] = SLIDE * d * s
    return up

# ---------- materials, file, pictures
def materials():
    m = kit.mat; s = m('train_skin', tex='train2_c.webp', nrm='train2_n.webp', orm='train2_orm.webp', k=X.SLOPE); t = s.node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])
    m('train_glass', (.012, .013, .012), .02, alpha=.60, two=True); m('train_brand', tex='train2_brand_c.webp', rough=.35, clip=True)
    for n, c, r, e, st in (('head', (.42, .43, .43), .10, (1, .86, .62), 6), ('tail', (.26, .008, .008), .14, (1, .02, .012), 1.5), ('inside', (.62, .62, .58), .35, (1, .93, .80), .9)): m('lamp_' + n, c, r, emit=e, tex=None if n == 'inside' else 'train_lamp_c.webp')['lit_strength'] = float(st)
    s = m('sign_front', tex='train2_sign_c.webp', rough=.4); t = s.node_tree; i = t.nodes['Principled BSDF'].inputs; t.links.new(next(q for q in t.nodes if q.type == 'TEX_IMAGE').outputs[0], i['Emission Color']); i['Emission Strength'].default_value = s['lit_strength'] = .35; s['rows'] = list(X.SIGNS)
def write():
    """glb with every lamp dark; how strong each one burns is in userData.lit_strength"""
    import struct; lamps = [m for m in bpy.data.materials if m.name[:5] == 'lamp_']
    for m in lamps: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.
    f = HERE / 'out/train2.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n])
    for m in g['materials']:
        if m['name'][:5] == 'lamp_': m['emissiveFactor'] = [0, 0, 0]; m.get('extensions', {}).pop('KHR_materials_emissive_strength', 0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:]); kit.pack(f)
    for m in lamps: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.
    print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 4.5e6
SHOTS = {      # eye, at, width of the view in degrees, level, doors open, sun or shade, platforms (-1 left side of the train, 1 right side), exposure
    'p5': ((-3.542, 4.921, 2.499), (-3.1092, 4.0236, 2.4128), 55.9, 0, False, False, (-1, 1), 1.5), 'p8': ((-6.778, 12.027, 1.904), (-6.4016, 11.1008, 1.9252), 49.7, 0, False, False, (1,), 1.5), 'p1': ((13.5, -7.5, 2.5), (0, -16.2, 2.45), 30, 0, False, False, (1,), 1.5), 'p2': ((13.0, 1.5, 2.5), (0, -17.0, 2.5), 46, 0, False, False, (1,), 1.5),
    'along': ((3.3, 3.2, 2.5), (.9, -9, 2.15), 62, 0, False, True, (1,), .3), 'door': ((3.75, -9.9, 2.5), (1.4, -12.1, 2.0), 62, 0, True, True, (1,), .3), 'side': ((8.5, -9, 2.5), (0, -9, 2.35), 62, 0, False, True, (1,), .3), 'joint': ((5.6, -22.6, 2.5), (0, -24.4, 2.3), 62, 0, False, True, (1,), .3),
    'cab': ((3.5, -1.1, 2.5), (1.46, -1.1, 2.4), 60, 0, False, True, (1,), .3), 'cab_b': ((-3.5, -1.1, 2.5), (-1.46, -1.1, 2.4), 60, 0, False, True, (-1,), .3), 'cab1': ((3.5, -1.1, 2.5), (1.46, -1.1, 2.4), 60, 1, False, True, (1,), .3), 'cab2': ((3.5, -1.1, 2.5), (1.46, -1.1, 2.4), 60, 2, False, True, (1,), .3),
    'corner': ((2.3, 2.3, 2.52), (1.2, -.8, 3.6), 30, 0, False, True, (1,), .3), 'corner_b': ((-2.3, 2.3, 2.52), (-1.2, -.8, 3.6), 30, 0, False, True, (1,), .3), 'corner1': ((2.3, 2.3, 2.52), (1.2, -.8, 3.6), 30, 1, False, True, (1,), .3), 'corner2': ((2.3, 2.3, 2.52), (1.2, -.8, 3.6), 30, 2, False, True, (1,), .3),
    'end': ((3.6, -99.5, 2.5), (.6, -92, 2.2), 58, 0, False, True, (1,), .3), 'level1': ((9.5, 12, 2.5), (0, -8, 2.2), 38, 1, False, True, (1,), .3), 'level2': ((16, 48, 2.5), (0, -14, 2.2), 24, 2, False, True, (1,), .3), 'near0': ((9.5, 12, 2.5), (0, -8, 2.2), 38, 0, False, True, (1,), .3), 'far1': ((16, 48, 2.5), (0, -14, 2.2), 24, 1, False, True, (1,), .3)}
def shots(names, C):
    """Pictures with the light, sky and colours of tools/render.py"""
    os.environ['CYCLES_CONCURRENT_STATES_MAX'] = '1048576'; s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; c = s.cycles; c.device = 'GPU'; c.samples = 48; c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 24; r.resolution_x, r.resolution_y = 1100, 733; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; up = kit.Vector((.50, .52, .69)).normalized()
    w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; sky = t.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.sun_elevation = math.asin(up.z); sky.sun_rotation = math.atan2(up.x, up.y); bg.inputs[1].default_value = .06; grey = t.nodes.new('ShaderNodeRGBToBW'); mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; [t.links.new(a, b) for a, b in ((sky.outputs[0], grey.inputs[0]), (sky.outputs[0], mix.inputs[6]), (grey.outputs[0], mix.inputs[7]), (mix.outputs[2], bg.inputs[0]))]
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = up.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(sun); stage = bpy.data.collections.new('stage'); s.collection.children.link(stage); P = {1: [], -1: []}
    for n, col, size, at, rough in (('ballast', (.16, .145, .125), (300, 400, .1), (0, -60, -.35), .95), ('rail', (.28, .26, .24), (.07, 300, .16), (.868, -60, -.08), .35), ('rail', 0, (.07, 300, .16), (-.868, -60, -.08), 0), *((n, q, (w_, 150, h), (k * x, -40, z), a) for k in (1, -1) for n, q, w_, h, x, z, a in (('platform', (.36, .34, .31) if k > 0 else 0, 9, 1.2, 6.31, .30, .8), ('edge', (.55, .53, .49) if k > 0 else 0, .30, .012, 1.96, .903, .8))), ('wall', (.42, .40, .36), (.3, 160, 6), (-14, -50, 3), .9), ('wall', 0, (.3, 160, 6), (24, -50, 3), .9)):
        if col: m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i[0].default_value = (*col, 1); i['Roughness'].default_value = rough
        q, f, _ = rbox(size, 0, at); d = bpy.data.meshes.new(n); d.from_pydata(q.tolist(), [], f); d.materials.append(bpy.data.materials[n]); o = bpy.data.objects.new(n, d); stage.objects.link(o); n in ('platform', 'edge') and P[1 if at[0] > 0 else -1].append(o)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; out = HERE / 'cache/train2/new'; out.mkdir(parents=True, exist_ok=True)
    culled = False
    for n in names:
        if n.startswith(('corner', 'cab')) and not culled:
            culled = True
            for m in {m for c in C for o in c.objects if o.type == 'MESH' for m in o.data.materials}:      # as three.js: faces seen from behind are not drawn, from the first such picture on: ask for these last
                if m.use_backface_culling: t = m.node_tree; a = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL' and q.is_active_output).inputs[0]; x = t.nodes.new('ShaderNodeMixShader'); t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], x.inputs[0]); t.links.new(a.links[0].from_socket, x.inputs[1]); t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], x.inputs[2]); t.links.new(x.outputs[0], a)
        eye, to, wide, lod, opened, lit, sides, ev = SHOTS[n]; cam.location = eye; cam.rotation_euler = (kit.Vector(to) - kit.Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(wide); cam.data.clip_end = 600; [setattr(c, 'hide_render', i != lod) for i, c in enumerate(C)]; sun.hide_render = not lit; v.exposure = ev - .05; [setattr(o, 'hide_render', k not in sides) for k in P for o in P[k]]
        go_ = [(o, o['open_metres']) for o in C[lod].objects if opened and 'open_metres' in o and '_right_' in o.name]
        for o, m in go_: o.location.y += m
        r.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', n)
        for o, m in go_: o.location.y -= m
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; materials(); C, wrong = [], []
    def go(f, *x):      # one fault does not cost the rest of a run that waited for its turn
        try: f(*x)
        except Exception as e: traceback.print_exc(); wrong.append(f'{f.__name__}: {e}')
    for lod in range(3): c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); C.append(c); go(build, c, lod); go(T.check, c, lod)
    go(corners, C)
    if '--quick' not in a: go(write)
    if '--shots' in a: go(shots, a[a.index('--shots') + 1].split(','), C)
    assert not wrong, '\n'.join(wrong)
