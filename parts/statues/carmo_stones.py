# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved pieces for the ruin of the Carmo church (photos carmo-357, 269): `knight`, the lying figure of the wall tomb; `arms`, the crowned shield over the blind arch; ten old stones of the museum: `shield1` to `shield6`, `grave1`, `grave2`, `corbel`, `beast`. All signs are invented, no family's arms, no writing.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/carmo_stones.py [look] [names]    (0.6 GB, may run outside the queue)    -> cache/carmo_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
Metres, front towards +x, +y to the viewer's right, z up. knight: origin = middle of the bed's underside, 2.04 m long along y, head towards +y. arms, shields, corbel, beast: origin = middle of the back on the wall. graves: origin = middle under the foot, back at x 0."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, head, rid, stone
from sdf import Field, V, smooth, spline
import arch_out as O
F = np.float32
def closed(f, small=.002): v, q = f.mesh(); return O.main_pieces(v, O.tris(q), small)[:2]
# ---- the lying knight: modelled standing (length = z, front -y), laid down at the end
def knight(vox=.0056):
    f = Field((-.40, -.36, -.06), (.40, .22, 2.0), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    skirt = lambda X, Y, Z, U: -(F(.020) * rid(X * 17 + 1.0 * np.sin(Z * 5)) + F(.006) * rid(X * 41 + Z * 6)) * np.clip((F(1.02) - Z) * 5, 0, 1)
    t([(0, .02, 1.02), (0, .015, .85), (0, .02, .62), (0, .03, .44)], [.182, .205, .222, .235], [.128, .130, .125, .118], .02, 14, fold=skirt); f.d = np.maximum(f.d, F(.45) + F(.012) * np.sin(X * 34) - Z).astype(F)      # long surcoat over the legs, falling to both sides
    for s in (-1, 1): t([(s * .095, .03, .52), (s * .100, .02, .34), (s * .100, .035, .18), (s * .105, .04, .10)], [.066, .064, .050, .048], [.070, .068, .054, .052], .015, 12); t([(s * .105, .045, .115), (s * .115, -.035, .090), (s * .128, -.105, .080), (s * .136, -.140, .084)], [.050, .046, .036, .016], [.044, .038, .030, .018], .012, 10); t([(s * .100 - .05, -.02, .355), (s * .100, -.052, .350), (s * .100 + .05, -.02, .355)], [.018] * 3, k=.008)      # greaves, shoes pointing up
    t([(0, .015, .94), (0, .01, 1.06), (0, .005, 1.22), (0, .012, 1.38), (0, .03, 1.46)], [.178, .170, .200, .190, .100], [.122, .118, .132, .112, .080], .03, 14, fold=lambda X, Y, Z, U: -F(.024) * rid(np.abs(X) * 15 - (Z - F(1.0)) * 2.2))
    t([(-.18, .0, 1.035), (-.09, -.098, 1.02), (0, -.118, 1.012), (.09, -.098, 1.02), (.18, .0, 1.035)], [.022] * 5, [.012] * 5, .006); e((0, -.128, 1.012), (.034, .014, .030), .004)      # belt and buckle
    slv = lambda X, Y, Z, U: -F(.017) * rid(U[1] * 1.0 + U[0] * 9)
    for s in (-1, 1):
        t([(s * .190, .03, 1.385), (s * .240, .035, 1.24), (s * .245, .010, 1.10), (s * .200, -.080, 1.090)], [.068, .066, .064, .058], [.070, .068, .064, .056], .02, 14, fold=slv); t([(s * .205, -.070, 1.09), (s * .125, -.128, 1.13), (s * .040, -.150, 1.175)], [.050, .042, .030], k=.010, n=10, fold=lambda X, Y, Z, U: -F(.008) * rid(U[1] + U[0] * 12)); w0, w1 = V(s * .118, -.130, 1.133), V(s * .072, -.143, 1.160); t([w0, w1], [.050, .064], [.048, .060], .003, 4)      # wide turned cuff
        t([(s * .030, -.152, 1.175), (s * .017, -.160, 1.245), (s * .012, -.166, 1.330)], [.030, .032, .016], [.019, .017, .012], .006, 8, up=V(1, 0, 0))      # hands laid together
        t([(s * .185, .02, 1.42), (s * .215, -.02, 1.34), (s * .195, -.055, 1.26)], [.070, .062, .030], [.040, .040, .020], .012, 12, fold=slv)      # shoulder capes
    for R, z, w in ((.150, 1.425, .046), (.112, 1.468, .040), (.084, 1.505, .030)): t([(R * 1.22 * math.sin(a), .022 - R * math.cos(a), z - .035 * math.cos(a)) for a in np.linspace(0, 6.283, 17)], [w] * 17, [w * .85] * 17, .008, 10, fold=lambda X, Y, Z, U: -F(.008) * rid(U[1] * 1.5 + U[0] * 14))      # hood lying in three rolls round the neck
    t([(0, .03, 1.44), (0, -.010, 1.52), (0, -.015, 1.60)], [.075, .066, .060], k=.02)      # gathered collar cloth, neck
    for s in (-1, 1): t([(s * .17, .08, 1.42), (s * .275, .100, 1.22), (s * .235, .105, .85), (s * .215, .105, .48)], [.06, .070, .060, .050], [.035, .030, .028, .018], .02, 14, up=V(0, -1, 0), fold=lambda X, Y, Z, U: -F(.018) * rid(U[1] * 3 + U[0] * 3))      # mantle spread out under him
    x = .305; y = .104; t([(x, y, 1.02), (x - .012, y, .30)], [.032, .018], [.030, .026], .003, 6); t([(x, y, 1.03), (x + .003, y, 1.17)], [.024, .024], k=.003); e((x + .003, y, 1.195), (.034, .034, .034), .003); t([(x - .070, y, 1.035), (x + .036, y, 1.035)], [.026, .026], k=.003)      # sword lying on the bed beside him
    e((-.02, .05, .015), (.17, .090, .070), .02, disp=lambda X, Y, Z, U: -F(.007) * rid(X * 34 + Z * 21)); e((.130, -.015, .012), (.062, .060, .058), .02); t([(.150, -.05, .005), (.185, -.085, .0)], [.036, .022], k=.012); [t([(.115 + .045 * i, -.040, .035 - .06 * i), (.105 + .045 * i, -.005, .062 - .115 * i)], [.022, .010], [.010, .008], .006) for i in (0, 1)]      # small dog at his feet
    bed = np.maximum(np.maximum(np.abs(X) - F(.345), np.abs(Z - F(.965)) - F(1.02)), np.maximum(Y - F(.20), F(.115) - Y + F(.007) * rid(X * 9 + .6 * np.sin(Z * 7)))); f.d = np.minimum(f.d, bed).astype(F); e((0, .125, 1.735), (.265, .080, .210), .02, disp=lambda X, Y, Z, U: -F(.008) * rid(X * 15 + 1.5 * np.sin(Z * 12)))
    f.d = np.maximum(np.maximum(f.d, Y - F(.20)), np.abs(Z - F(.965)) - F(1.02)).astype(F); return closed(f)
def lay(v): return np.stack([v[:, 2] - .965, -v[:, 0], .20 - v[:, 1]], 1)
# ---- shields and slabs: carved as a height over the wall, h(x, z)
class Relief:
    def __init__(s, w, h, step=.004): s.x, s.z = np.meshgrid(np.arange(-w, w + step, step), np.arange(-h, h + step, step), indexing='ij'); s.h = np.zeros_like(s.x); s.step = step; s.w, s.t = w, h
    def plate(s, d, h, bevel=.02): s.h = np.maximum(s.h, h * np.clip(-d / bevel, 0, 1) ** .5)
    def dome(s, x, z, rx, rz, base, rise): q = 1 - ((s.x - x) / rx) ** 2 - ((s.z - z) / rz) ** 2; s.h = np.where(q > 0, np.maximum(s.h, base + rise * np.sqrt(np.maximum(q, 0))), s.h)
    def dist(s, P, r, n=6):
        Q = spline(np.column_stack([np.array(P, float), np.broadcast_to(r, len(P))]), n) if len(P) > 2 else np.column_stack([np.array(P, float), np.broadcast_to(r, len(P))]); best, R = np.full(s.x.shape, 9.), np.full(s.x.shape, 1e-3)
        for a, b in zip(Q, Q[1:]): e = b[:2] - a[:2]; k = np.clip(((s.x - a[0]) * e[0] + (s.z - a[1]) * e[1]) / (e @ e + 1e-12), 0, 1); d = np.hypot(s.x - a[0] - k * e[0], s.z - a[1] - k * e[1]); m = d < best; best[m] = d[m]; R[m] = (a[2] + k * (b[2] - a[2]))[m]
        return best, R
    def cord(s, P, r, base, rise=1.): d, R = s.dist(P, r); q = 1 - (d / R) ** 2; s.h = np.where(q > 0, np.maximum(s.h, base + rise * R * np.sqrt(np.maximum(q, 0))), s.h)
    def cut(s, P, r, deep): d, R = s.dist(P, r); s.h = np.where(s.h > 0, s.h - deep * np.clip(1 - (d / R) ** 2, 0, 1), s.h)
    def curl(s, x, z, r, way, a0, w, base, turns=1.4): K = np.linspace(0, 1, 9); a = a0 + way * K * turns * 6.283; s.cord([(x + r * (1 - .80 * k) * math.cos(b), z + r * (1 - .80 * k) * math.sin(b)) for k, b in zip(K, a)], w * (1 - .35 * K), base); s.dome(x, z, r * .30, r * .30, base, w)
    def solid(s, vox, back=0., worn=.006, seed=0, deep=.40):
        g = Field((-s.w, -deep, -s.t), (s.w, .012, s.t), vox); X, Y, Z = np.meshgrid(*[np.arange(n) for n in (g.n[0], g.n[2])], [0], indexing='ij'); i = np.clip((g.ax[0] + s.w) / s.step, 0, s.h.shape[0] - 1).astype(int); j = np.clip((g.ax[2] + s.t) / s.step, 0, s.h.shape[1] - 1).astype(int); h = s.h
        for _ in range(2): h = (h + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 5
        h = h[np.ix_(i, j)]; x, z = np.meshgrid(g.ax[0], g.ax[2], indexing='ij'); h = np.where(h > .004, h - worn * (rid(x * 23 + 2 * np.sin(z * 17 + seed)) * rid(z * 19 + 1.7 * np.sin(x * 21 + seed))), -.03); gx, gz = np.gradient(h, g.h); k = 1 / np.sqrt(1 + np.minimum(gx ** 2 + gz ** 2, 9))
        g.d = np.maximum((-h[:, None, :] - g.ax[1][None, :, None]) * k[:, None, :], g.ax[1][None, :, None]).astype(F); return closed(g, .01)
def oval(R, rx, rz, x=0, z=0, p=2.): return (((np.abs(R.x - x) / rx) ** p + (np.abs(R.z - z) / rz) ** p) ** (1 / p) - 1) * min(rx, rz)
def heater(R, w, top, low, z=0.):      # shield with a straight top and a pointed foot
    u = np.clip((R.z - z - low) / (top - low), 0, 1); return np.maximum(np.abs(R.x) - w * np.minimum(1, (u / .62) ** .62), np.maximum(R.z - z - top, low - (R.z - z)))
def helmet(R, z, base, k=1.):
    R.dome(0, z, .085 * k, .105 * k, base, .11); R.dome(0, z - .10 * k, .070 * k, .05 * k, base, .07)
    for q in (-.018, .012): R.cut([(-.07 * k, z + q), (0, z + q - .012), (.07 * k, z + q)], .009, .028)
    R.cut([(0, z - .03), (0, z - .11 * k)], .006, .015)
def crown(R, z, w, base, rise=.16, arches=False):
    q = np.sqrt(np.clip(1 - (R.x / (w * 1.12)) ** 2, 0, 1)); band = np.abs(R.z - z + .10 * w * q) < .16 * w; R.h = np.where(band & (np.abs(R.x) < w), np.maximum(R.h, base + rise * q), R.h)
    for i in range(5): a = (i - 2) * .60; x = w * 1.05 * math.sin(a); c = math.cos(a); R.dome(x, z - .10 * w * c, .075 * w, .075 * w, base + rise * c * .96, .06 * w); R.cord([(x, z + .10 * w), (x * 1.07, z + .34 * w), (x * 1.13, z + .52 * w)], [.085 * w, .13 * w, .05 * w], base + rise * c * .85); [R.cord([(x * 1.07, z + .30 * w), (x * 1.07 + s * .17 * w, z + .42 * w)], [.06 * w, .045 * w], base + rise * c * .82) for s in (-1, 1)]
    if arches:
        for s in (-1, 1): R.cord([(s * .95 * w, z + .45 * w), (s * .72 * w, z + .85 * w), (s * .30 * w, z + .98 * w), (0, z + .90 * w)], .070 * w, base + rise * .5)
        R.cord([(0, z + .5 * w), (0, z + .95 * w)], .07 * w, base + rise); R.dome(0, z + 1.08 * w, .14 * w, .14 * w, base + rise * .4, .12 * w); R.cord([(0, z + 1.15 * w), (0, z + 1.52 * w)], .055 * w, base + rise * .5); R.cord([(-.15 * w, z + 1.36 * w), (.15 * w, z + 1.36 * w)], .055 * w, base + rise * .5)
def arms():      # royal-looking shield over the arch, 1.5 wide, 2.9 high
    R = Relief(.86, 1.50, .007); W = .34
    R.plate(np.minimum(oval(R, .58, .80, 0, -.42, 2.4), oval(R, .40, .22, 0, .28)), .20, .10)
    R.dome(0, -.42, .36, .62, .20, .17); R.cord([(0, .10), (0, -.42), (0, -.98)], [.05, .06, .035], .33); R.cord([(.40 * math.cos(a), -.42 + .66 * math.sin(a)) for a in np.linspace(0, 6.283, 21)], .045, .20)
    for s in (-1, 1):
        S = lambda *P: [(s * x, z) for x, z in P]
        R.curl(s * .56, .16, .20, s, 1.2 if s > 0 else 1.94, .075, .16); R.cord(S((.40, .10), (.62, -.10), (.68, -.42), (.56, -.74), (.34, -.98), (.12, -1.20)), [.05, .085, .095, .090, .075, .05], .13); R.curl(s * .20, -1.16, .15, -s, .2 if s > 0 else 2.94, .06, .14); R.cord(S((.72, -.30), (.80, -.12), (.70, .02)), [.05, .06, .03], .08); R.cord(S((.62, -.66), (.76, -.72), (.72, -.90)), [.05, .055, .03], .08)
    R.dome(0, -1.20, .13, .20, .12, .14); R.dome(0, .30, .30, .12, .16, .16); crown(R, .56, .50, .16, .24, True); return R.solid(.0115, worn=.012, seed=3, deep=.62)
def shield(k):      # k 1 to 6: museum stones, about .8 x 1.25
    R = Relief(.46, .72); b = .085
    def bars(n, z0, z1, tilt=0.): [R.cord([(-.24, z0 + (z1 - z0) * i / (n - 1) - tilt), (.24, z0 + (z1 - z0) * i / (n - 1) + tilt)], .020, b + .035) for i in range(n)]
    def clip(d, keep): R.h = np.where(d < 0, R.h, keep)      # signs stay inside their field
    if k in (1, 5):      # oval cartouche with a rolled rim, helmet and leafy mantling
        d = oval(R, .27, .34, 0, -.14); R.plate(oval(R, .37, .47, 0, -.10, 2.5), b, .03); R.plate(d, b + .045, .04); keep = R.h.copy()
        if k == 1: R.cord([(-.26, -.32), (0, -.06), (.26, -.32)], .032, b + .035); [R.dome(x, z, .035, .035, b + .03, .04) for x, z in ((-.11, .02), (.11, .02), (0, -.34))]
        else: bars(3, -.40, -.24); [R.cord([(x, .10), (x + .03, .0), (x, -.10), (x + .03, -.17)], .022, b + .035) for x in (-.13, 0, .11)]
        clip(d, keep); R.cord([(.29 * math.cos(a), -.14 + .365 * math.sin(a)) for a in np.linspace(0, 6.283, 17)], .030, b + .02)
        for s in (-1, 1): R.curl(s * .32, .22, .085, s, 1.2 if s > 0 else 1.9, .032, b); R.curl(s * .34, -.42, .080, -s, 0 if s > 0 else 3.14, .030, b); R.cord([(s * .06, .34), (s * .18, .42), (s * .27, .34), (s * .33, .40)], [.045, .055, .045, .02], b); R.cord([(s * .10, .27), (s * .24, .26), (s * .37, .08), (s * .39, -.12)], [.03, .045, .04, .02], b - .02)
        helmet(R, .37, b, 1.1); R.curl(0, .555, .075, 1, 0, .035, b - .02); R.dome(0, -.57, .13, .08, .03, .09)
    if k in (2, 6):      # square-headed shield in a frame of scrolls
        w = .25 if k == 2 else .24; d = heater(R, w, .16, -.44); R.plate(np.maximum(np.abs(R.x) - .36, np.abs(R.z + .12) - (.40 if k == 2 else .42)) - .02, b, .03); R.plate(d - .055, b + .03, .03); R.plate(d, b + .06, .03); keep = R.h.copy()
        if k == 2: R.plate(np.maximum(np.abs(R.x) - .10, np.abs(R.z + .17) - .11), b + .10, .02); [R.plate(np.maximum(np.abs(R.x - x) - .032, np.abs(R.z + .03) - .05), b + .11, .01) for x in (-.085, 0, .085)]; R.cut([(0, -.28), (0, -.20)], .035, .05)
        else: [R.plate(np.maximum(np.abs(R.x - x) - .040, np.maximum(R.z - z - .05, -.055 - (R.z - z) + .5 * np.abs(R.x - x))), b + .095, .012) for x, z in ((0, -.10), (-.125, -.10), (.125, -.10), (0, .045), (0, -.27))]
        clip(d, keep)
        for s in (-1, 1): R.curl(s * .33, .26, .090, -s, 3.6 if s > 0 else -.45, .034, b); R.curl(s * .32, -.50, .085, s, -.6 if s > 0 else 3.7, .032, b); R.cord([(s * .38, .14), (s * .42, -.04), (s * .37, -.20), (s * .41, -.38)], [.025, .040, .035, .02], b - .02)
        if k == 2: helmet(R, .33, b, 1.15); [R.cord([(s * .08, .28), (s * .20, .36), (s * .20, .48), (s * .08, .54)], [.03, .045, .04, .02], b) for s in (-1, 1)]; R.dome(0, .54, .06, .10, b, .06)
        else: R.dome(-.03, .40, .12, .16, .05, .10)
    if k == 3:      # leaning kite of stone, barred, long curled foot
        d = np.maximum(np.abs(R.x) - .21, np.maximum(R.z - .20, -.24 - R.z)); body = np.abs(R.x) - np.interp(R.z, [-.66, -.45, -.10, .12, .30, .48, .62], [.03, .13, .24, .34, .24, .12, .02]); R.plate(body, b, .03); R.plate(d, b + .045, .03); keep = R.h.copy(); bars(4, -.16, .13); clip(d, keep)
        for s in (-1, 1): R.cord([(s * .06, .56), (s * .20, .38), (s * .35, .13), (s * .25, -.12), (s * .13, -.42), (s * .03, -.60)], [.03, .042, .048, .042, .036, .025], b - .01)
        R.curl(.11, -.56, .085, 1, 2.6, .034, .05); R.dome(0, .46, .085, .12, b, .08); R.curl(0, .60, .06, 1, 0, .028, .05)
    if k == 4:      # upright slab, high relief, big open crown over a narrow shield
        R.plate(np.maximum(np.abs(R.x) - .34, np.abs(R.z + .08) - .52), .07, .02); d = heater(R, .19, .10, -.40); R.plate(d - .05, .13, .04); R.plate(d, .16, .03); keep = R.h.copy(); [R.dome(x, z, .032, .040, .15, .03) for x, z in ((-.08, 0), (.08, 0), (0, -.12), (-.06, -.24), (.06, -.24))]; clip(d, keep)
        for s in (-1, 1): R.curl(s * .28, .06, .075, s, 1.2 if s > 0 else 1.9, .035, .09); R.curl(s * .27, -.14, .060, -s, 0 if s > 0 else 3.1, .030, .09); R.cord([(s * .02, -.50), (s * .16, -.46), (s * .27, -.34), (s * .29, -.24)], [.045, .05, .045, .025], .08); R.cord([(s * .02, -.55), (s * .20, -.56), (s * .30, -.48)], [.04, .04, .02], .07)
        crown(R, .33, .30, .05, .15)
    return R.solid(.0072, worn=.007, seed=k)
def grave(k):      # leaning gravestones, .68 x 1.45, back flat
    R = Relief(.40, .78); z0 = .38; d = np.minimum(np.maximum(np.abs(R.x) - .33, np.maximum(R.z - z0, -.725 - R.z)), np.hypot(R.x, R.z - z0) - .33) + .012 * np.sin(R.z * 13 + k) * np.sin(R.x * 9 + 2 * k); chip = (.42 - R.x * .9 - (R.z + .02) * .6 if k == 1 else .53 + R.x - (R.z - .10) * .75)
    d = np.maximum(d, -chip); R.plate(d, .15, .022); C = [(.215 * math.cos(a), z0 + .215 * math.sin(a)) for a in np.linspace(0, 6.283, 17)]
    if k == 1: R.cord(C, .022, .142); [R.cord([(-.17 * math.cos(a), z0 - .17 * math.sin(a)), (.17 * math.cos(a), z0 + .17 * math.sin(a))], [.050, .050], .118) for a in (.0, 1.571)]; R.cut([(-.25, .04), (-.25, -.58), (.25, -.58), (.25, .04)], .016, .02)
    else: R.cut(C, .020, .025); [R.dome(.105 * math.cos(a), z0 + .105 * math.sin(a), .058, .058, .135, .035) for a in np.arange(6) * 1.047]; R.dome(0, z0, .05, .05, .14, .035); R.cord([(0, .02), (0, -.52)], .035, .135); R.cord([(-.14, -.12), (.14, -.12)], .035, .135)
    R.h = np.where(d < 0, R.h, 0)      # nothing stands over the broken corner
    v, t = R.solid(.0085, worn=.009, seed=k + 6); return v - V(0, 0, v[:, 2].min()), t
def corbel(vox=.0058):      # bracket with a bearded mask between two rolls
    f = Field((-.30, -.42, -.36), (.30, .012, .34), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; f.d = np.maximum(np.maximum(np.abs(X) - F(.26), np.abs(Z - F(.27)) - F(.05)), -Y - F(.36) + F(.6) * np.abs(Z - F(.29))).astype(F)
    prof = np.interp(Z[0, 0], [-.35, -.15, .10, .24], [.05, .11, .20, .30]).astype(F)[None, None]; f.d = np.minimum(f.d, np.maximum(np.maximum(np.abs(X) - F(.15) - F(.15) * (Z + F(.1)), -Y - prof), np.maximum(-F(.33) - Z, Z - F(.25))) * F(.9)).astype(F)
    for s in (-1, 1): t([(s * .20 - .055, -.25, .155), (s * .20 + .055, -.25, .155)], [.075, .075], k=.006, n=4); t([(s * .20, -.25, .155), (s * .20, -.25, .156)], [.02, .02], k=.004); t([(s * .20, -.18, .09), (s * .17, -.13, -.06), (s * .09, -.08, -.22)], [.05, .05, .03], [.035, .035, .02], .012, 10, fold=lambda X, Y, Z, U: -F(.010) * rid(U[1] * 2.5 + U[0] * 14))
    e((0, -.17, .06), (.105, .130, .130), .015); e((0, -.29, .045), (.026, .036, .040), .012); t([(-.085, -.262, .100), (-.035, -.300, .092), (.0, -.290, .080), (.035, -.300, .092), (.085, -.262, .100)], [.018, .022, .018, .022, .018], k=.008)
    for s in (-1, 1): e((s * .044, -.300, .062), (.022, .022, .015), .006, True); e((s * .046, -.284, .060), (.014, .014, .011), .002); t([(s * .012, -.300, .010), (s * .055, -.285, -.008), (s * .085, -.250, -.045)], [.018, .022, .010], k=.006)
    e((0, -.285, -.020), (.036, .022, .011), .004, True)
    for i in range(5): x = (i - 2) * .042; t([(x, -.255, -.035), (x * 1.05, -.245, -.11), (x * .55, -.19, -.19 + .02 * abs(i - 2))], [.030, .030, .010], k=.008)
    f.d = np.maximum(f.d, Y).astype(F); return closed(f)
def beast(vox=.0056):      # head of a water spout: long snout, open mouth, ears laid back
    f = Field((-.24, -.66, -.24), (.24, .012, .28), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; fur = lambda X, Y, Z, U: -F(.016) * rid(U[1] * 3.5 + U[0] * 7) - F(.006) * rid(U[1] * 8 + U[0] * 15)
    t([(0, .02, -.02), (0, -.12, .01), (0, -.26, .05)], [.150, .155, .125], [.150, .155, .120], .02, 14, fold=fur); e((0, -.33, .075), (.110, .125, .100), .02); t([(0, -.40, .075), (0, -.52, .050), (0, -.600, .045)], [.082, .066, .056], [.056, .046, .042], .02, 10); e((0, -.628, .070), (.036, .024, .024), .006)
    t([(0, -.32, -.030), (0, -.44, -.075), (0, -.545, -.085)], [.075, .056, .040], [.036, .026, .020], .015, 10); t([(0, -.40, -.012), (0, -.52, -.030)], [.052, .046], [.028, .024], .006, True); t([(0, -.36, -.03), (0, -.46, -.045), (0, -.54, -.035)], [.035, .030, .016], [.012, .010, .008], .006)
    for s in (-1, 1): t([(s * .030, -.425, .150), (s * .075, -.375, .158), (s * .105, -.310, .130)], [.018, .026, .018], k=.010); e((s * .066, -.408, .118), (.024, .022, .018), .005, True); e((s * .064, -.398, .117), (.017, .017, .014), .002); t([(s * .085, -.275, .140), (s * .150, -.200, .185), (s * .180, -.110, .195)], [.040, .046, .012], [.020, .020, .010], .010, 10); t([(s * .042, -.575, .008), (s * .040, -.572, -.030)], [.013, .005], k=.003); t([(s * .032, -.525, -.075), (s * .034, -.530, -.040)], [.011, .005], k=.003); e((s * .020, -.640, .070), (.008, .010, .007), .003, True)
    f.d = np.maximum(f.d, Y).astype(F); return closed(f)
MADE = ('knight', 'arms', *(f'shield{i}' for i in range(1, 7)), 'grave1', 'grave2', 'corbel', 'beast')
def build(n, look):
    w = lambda h, z=0.: ((V(.4, -6, -.8), V(0, -.1, z), h), (V(-4, -4, 1.), V(0, -.1, z), h))
    if n == 'knight':
        hd = head('short', .56, False, True, .0, (0, -.090, 1.640)); hv = hd[0]; b = knight(); return finish('carmo_knight', [(lay(b[0]), b[1], 8800, 580), (lay(hv), hd[1], 1700, 120)], look, 1., stone, ((V(0, -6, 2.4), V(0, 0, .2), 2.3), (V(3, -4, 3.), V(.45, 0, .25), 1.2), (V(-4, -3, 1.6), V(-.5, 0, .2), 1.3)))
    P = arms() if n == 'arms' else shield(int(n[-1])) if n[:-1] == 'shield' else grave(int(n[-1])) if n[:-1] == 'grave' else globals()[n]()
    m, h = dict(arms=((3200, 300), 3.1)).get(n, ((1500, 120), 1.55 if n[0] in 'sg' else .85)); finish('carmo_' + n, [(*P, *m)], look, 1., stone, w(h, .72 if n[:-1] == 'grave' else 0.))
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a in MADE] or MADE: build(n, 'look' in sys.argv)
