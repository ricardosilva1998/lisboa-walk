# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lamp posts, benches and tree pits as plain arrays (see trees.Mesh). Local origin at paving level, z up."""
import numpy as np
from trees import Mesh, tube, unit
from textures import BENCH
pi = np.pi
def lathe(M, prof, n, mat=0, flute=None, z_uv=1.0, c=(0, 0), off=0., umul=None, vs=None):
    """prof: (r, z) from bottom to top. Sharp corners come from doubled points. UV in metres; vs = (start, whole): v runs once over `whole` metres of surface, beginning at `start` (iron_foot.webp)."""
    prof = np.array(prof, float); th = np.linspace(0, 2 * pi, n + 1) + off; V, UV = [], []; d = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; ru = umul or max(1, round(2 * pi * prof[:, 0].max()))
    for (r, z), s in zip(prof, d):
        q = np.full(n + 1, r) * (flute(th, z) if flute else 1); V.append(np.c_[c[0] + q * np.cos(th), c[1] + q * np.sin(th), np.full(n + 1, z)]); UV.append(np.c_[(th - off) / 2 / pi * ru, np.full(n + 1, (vs[0] + s) / vs[1] if vs else s * z_uv)])
    k = n + 1; F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(n) if prof[i, 0] + prof[i + 1, 0] > 1e-4]; M.add(np.concatenate(V), F, np.concatenate(UV), mat)
def bar(M, a, b, w, t, mat=0, side=None):
    """Flat bar from a to b, w wide, t thick."""
    a, b = np.array(a, float), np.array(b, float); d = unit(b - a); s = unit(np.cross(d, [0, 0, 1.]) if side is None else np.array(side, float)); s = np.array([1., 0, 0]) if np.linalg.norm(s) < .5 else unit(s - d * (s @ d)); u = np.cross(d, s); L = np.linalg.norm(b - a)
    o = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; V, F, UV = [], [], []
    for i in range(4):
        p, q = o[i], o[(i + 1) % 4]; e = lambda k: s * k[0] * w / 2 + u * k[1] * t / 2; n = len(V); V += [a + e(p), a + e(q), b + e(q), b + e(p)]; F.append((n, n + 1, n + 2, n + 3)); g = .1 * i; UV += [(g, 0), (g + w, 0), (g + w, L), (g, L)]
    n = len(V); V += [a + s * x * w / 2 + u * y * t / 2 for x, y in o] + [b + s * x * w / 2 + u * y * t / 2 for x, y in o]; F += [(n + 3, n + 2, n + 1, n), (n + 4, n + 5, n + 6, n + 7)]; UV += [(x * w / 2 + .5, y * t / 2) for x, y in o] * 2; M.add(V, F, UV, mat)
def scroll(M, a, b, bulge, turns, r0, r1, n=26, curl=.07, rad=.011, plane=None, ends=(1, 1)):
    """S or C scroll in the vertical plane through a and b, with spiral ends."""
    a, b = np.array(a, float), np.array(b, float); x = unit((b - a) * [1, 1, 0]) if plane is None else np.array(plane, float); up = np.array([0, 0, 1.]); mid = (a + b) / 2 + up * bulge; t = np.linspace(0, 1, n)[:, None]; P = [(1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t ** 2 * b][0]
    def spiral(p, d, s):
        q = []; ang = np.arctan2(d @ up, d @ x); c = p + (x * np.cos(ang + s * pi / 2) + up * np.sin(ang + s * pi / 2)) * curl
        for k in range(1, 13): h = ang - s * pi / 2 + s * k * turns * 2 * pi / 12; rr = curl * (1 - .72 * k / 12); q.append(c + (x * np.cos(h) + up * np.sin(h)) * rr)
        return q
    if ends[1]: P = np.r_[P, spiral(P[-1], unit(P[-1] - P[-2]), r1)]
    if ends[0]: P = np.r_[spiral(P[0], unit(P[0] - P[1]), r0)[::-1], P]
    R = np.full(len(P), rad); R[:3] *= .7; R[-3:] *= .7; tube(M, P, R, 5, 1., .1)

def lantern(M, rng, cx, z0, rot):
    """Eight-sided tapering lantern, photo 23: glass 0.88 m tall, 0.46 m wide below, 0.70 m above, rim of small points, domed roof, crown on top."""
    n = 8; th = np.arange(n) * 2 * pi / n + rot; rb, rt, h = .225, .345, .88; c = np.array([cx, 0, 0]); p = lambda r, a, z: c + [r * np.cos(a), r * np.sin(a), z]; zt = z0 + h
    for i in range(n):
        a, b = th[i], th[i] + 2 * pi / n; m = (a + b) / 2; V = [p(rb, a, z0), p(rb, b, z0), p(rt, b, zt), p(rt, a, zt)]; M.add(V, [(0, 1, 2, 3)], [(i * .37 % 1, 0), (i * .37 % 1 + .5, 0), (i * .37 % 1 + .5, 1), (i * .37 % 1, 1)], 1)
        bar(M, p(rb + .006, a, z0 - .01), p(rt + .006, a, zt + .01), .026, .022, 0, (-np.sin(a), np.cos(a), 0))
        k = np.cos(pi / n); bar(M, p(rb * k + .003, m, z0), p(rt * k + .003, m, zt), .012, .010, 0, (-np.sin(m), np.cos(m), 0))
        for q, w in ((0., .030), (.24, .009), (.975, .045)): r = rb + (rt - rb) * q; bar(M, p(r + .004, a, z0 + h * q), p(r + .004, b, z0 + h * q), .014 if w > .02 else .008, w, 0)
        # crown points on the rim
        for j in range(3):
            s0, s1 = a + (b - a) * (j + .16) / 3, a + (b - a) * (j + .84) / 3; q0, q1 = p(rt + .030, s0, zt + .015), p(rt + .030, s1, zt + .015); r = (rt + .030) * (np.cos(pi / n) / np.cos(((s0 + s1) / 2 - a) - pi / n)) + .012; sm = (s0 + s1) / 2; hh = .085 if j == 1 else .060
            V = [q0, q1, p(r, sm + .036, zt + .015 + hh * .5), p(r + .008, sm, zt + .015 + hh), p(r, sm - .036, zt + .015 + hh * .5)]; M.add(V, [(0, 1, 2, 3, 4)], [(0, 0), (.06, 0), (.06, .04), (.03, .07), (0, .04)])
        # cage below: ribs that swing in to a drop
        t = np.linspace(0, 1, 6); P = [p(rb * (1 - q) ** .55 + .018 * (q > .99), a, z0 - .17 * q ** 1.4) for q in t]; tube(M, P, [.009] * 6, 4, 1., .06)
    for i in range(4):
        a = i * pi / 2 + rot + pi / 8; r = np.array([np.cos(a), np.sin(a), 0]); scroll(M, c + r * .05 + [0, 0, z0 - .15], c + r * .215 + [0, 0, z0 - .02], -.05, 1., 1, -1, n=6, curl=.032, rad=.008, plane=r, ends=(0, 1))
    lathe(M, [(rt + .012, zt - .03), (rt + .036, zt), (rt + .036, zt + .022), (rt + .008, zt + .03), (.325, zt + .060), (.290, zt + .115), (.235, zt + .160), (.165, zt + .190), (.100, zt + .205), (.088, zt + .215), (.070, zt + .245), (.075, zt + .262), (.112, zt + .275), (.112, zt + .292), (.05, zt + .30), (0, zt + .30)], 20, 0, lambda q, z: 1 + (.018 * np.cos(8 * (q - rot)) if zt + .05 < z < zt + .2 else 0), c=(cx, 0), off=rot)
    for i in range(7):                                         # crown: seven leaves that stand up, widen and curl out
        a = i * 2 * pi / 7 + rot; o = lambda q, r, z, w: p(r, a, zt + z) + np.array([-np.sin(a), np.cos(a), 0]) * w * q; prof = ((.070, .28, .034), (.090, .33, .022), (.108, .385, .030), (.130, .425, .034), (.165, .445, .022), (.178, .430, .010))
        for t in (0, .009): V = [o(q, r - t, z + t * .4, w) for r, z, w in prof for q in (-1, 1)]; M.add(V, [(2 * r, 2 * r + 1, 2 * r + 3, 2 * r + 2) if not t else (2 * r + 2, 2 * r + 3, 2 * r + 1, 2 * r) for r in range(5)], [(q * .03, r * .03) for r in range(6) for q in (0, 1)])
    lathe(M, [(0, z0 - .225), (.022, z0 - .21), (.028, z0 - .19), (.012, z0 - .168), (.03, z0 - .155)], 8, 0, c=(cx, 0))
    # inside: white-painted reflector under the cap, frosted lamp on a stub, dusty floor plate
    lathe(M, [(.10, zt - .10), (.27, zt - .035), (.27, zt - .02)], 12, 2, c=(cx, 0)); lathe(M, [(.028, zt - .16), (.028, zt - .05)], 8, 0, c=(cx, 0)); lathe(M, [(0, zt - .40), (.040, zt - .385), (.062, zt - .32), (.058, zt - .24), (.03, zt - .16)], 10, 2, c=(cx, 0)); lathe(M, [(0, z0 + .012), (rb * .97, z0 + .012)], 8, 0, c=(cx, 0), off=rot)

def ornate(rng):
    M = Mesh(); fl = lambda th, z: 1 - .055 * np.clip(np.cos(16 * th), -.2, 1) * (.32 < z < 1.53)
    lathe(M, [(.385, -.07), (.380, .010), (.355, .085), (.345, .098), (.275, .102), (.268, .108), (.262, .150), (.252, .160), (.246, .162), (.236, .185), (.212, .222), (.190, .262), (.182, .285), (.176, .290), (.172, .300)], 32, 3, vs=(0, 2.))   # chamfered plinth disc, ring, bell; material 3: the same paint with street dirt
    lathe(M, [(.168, .285), (.170, .302), (.174, .312), (.170, .330), (.158, 1.50), (.160, 1.53), (.162, 1.545)], 64, 3, fl, vs=(.5, 2.))
    lathe(M, [(.158, 1.54), (.170, 1.55), (.172, 1.565), (.164, 1.572), (.166, 1.578), (.192, 1.592), (.200, 1.620), (.196, 1.650), (.178, 1.668), (.166, 1.672), (.166, 1.690), (.178, 1.700), (.178, 1.716), (.150, 1.726), (.140, 1.735), (.138, 2.02), (.158, 2.035), (.160, 2.055), (.146, 2.07), (.130, 2.09), (.120, 3.4), (.104, 4.8), (.092, 5.62), (.118, 5.635), (.118, 5.665), (.090, 5.68), (.086, 5.98), (.112, 6.0), (.122, 6.04), (.112, 6.08), (.070, 6.10), (.052, 6.14), (.046, 6.9), (.066, 6.92), (.066, 6.95), (.040, 6.97), (.030, 7.32), (.05, 7.35), (.054, 7.38), (.03, 7.41), (.014, 7.44), (.030, 7.50), (.036, 7.54), (.014, 7.59), (.0, 7.70)], 20)
    # acanthus collar: two staggered rows of folded leaves that curl out at the tip
    for row, (z, h, k) in enumerate(((1.70, .20, 8), (1.80, .25, 8))):
        for i in range(k):
            a = (i + .5 * row) * 2 * pi / k; r0 = .140; rad, tan, up = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]), np.array([0, 0, 1.]); V, UV = [], []
            for t, w, o in ((0, .040, .006), (.16, .054, .016), (.24, .040, .014), (.42, .062, .022), (.50, .044, .020), (.68, .056, .032), (.76, .036, .034), (.92, .034, .056), (.95, .020, .074), (.88, .010, .084)):
                for s in (-1, -.5, 0, .5, 1): V.append(rad * (r0 + o + (.014 if s == 0 else .002 if abs(s) < 1 else -.006)) + tan * s * w * (1 if abs(s) < 1 else .92) + up * (z + h * t - .02 * abs(s) * (t > .3))); UV.append((s * w + .1, h * t))
            M.add(V, [(5 * r + c, 5 * r + c + 1, 5 * r + c + 6, 5 * r + c + 5) for r in range(9) for c in range(4)], UV)
    def leaf(at, d, n, L, w):                                  # cast leaf on a scroll: folded along the middle, tip curling away
        at, d, n = np.array(at, float), unit(np.array(d, float)), unit(np.array(n, float)); y = np.array([0, 1., 0]); V = [at + d * L * t + n * L * o + y * w * e * q + n * w * .25 * (q == 0) for t, o, e in ((0, 0, .35), (.25, .08, 1), (.45, .10, .75), (.62, .16, .95), (.85, .32, .55), (.95, .48, .12)) for q in (-1, 0, 1)]
        M.add(V, [(3 * r + c, 3 * r + c + 1, 3 * r + c + 4, 3 * r + c + 3) for r in range(5) for c in range(2)], [(.05 * q + .05, .05 * r) for r in range(6) for q in range(3)])
    for s in (-1, 1):                                          # heavy arm that climbs outwards, leafed scrolls, tulip drops, lanterns
        X, Z = (s, 0, 0), .56 * s; tube(M, [(s * .05, 0, 5.80), (s * .20, 0, 5.90), (s * .38, 0, 5.99), (Z, 0, 6.05), (s * .66, 0, 6.06)], [.044, .040, .036, .034, .022], 8, 1., .2); lathe(M, [(0, 6.03), (.03, 6.035), (.036, 6.06), (.03, 6.085), (0, 6.09)], 8, 0, c=(s * .68, 0))
        scroll(M, (s * .10, 0, 5.50), (s * .47, 0, 5.92), -.16, 1.15, s, -s, curl=.085, rad=.024, plane=X); scroll(M, (s * .09, 0, 5.30), (s * .27, 0, 5.56), -.10, 1.05, s, -s, n=12, curl=.060, rad=.019, plane=X); scroll(M, (s * .07, 0, 6.42), (s * .32, 0, 6.04), -.12, 1.0, -s, s, n=12, curl=.055, rad=.017, plane=X)
        for q in ((.18, 5.52, .5, -.9, .19, .045), (.30, 5.66, .8, -.5, .17, .045), (.42, 5.84, .9, -.4, .16, .040), (.14, 5.36, .7, -.7, .15, .038), (.20, 6.20, .6, .8, .15, .036), (.50, 6.02, .7, -.7, .13, .036)): leaf((s * q[0], 0, q[1]), (s * q[2], 0, q[3]), (s * .7, 0, .7), q[4], q[5])
        for x, z, k in ((.55, 6.0, 1.15), (.30, 5.60, .85)):  # tulip drops
            lathe(M, [(.012 * k, z - .02 * k), (.014 * k, z - .08 * k), (.030 * k, z - .10 * k), (.044 * k, z - .14 * k), (.038 * k, z - .19 * k), (.046 * k, z - .235 * k), (.030 * k, z - .235 * k), (.014 * k, z - .27 * k), (0, z - .29 * k)][::-1], 8, 0, c=(s * x, 0))
            for w in np.arange(4) * pi / 2 + .4: g = np.array([np.cos(w), np.sin(w), 0]); t = np.array([-np.sin(w), np.cos(w), 0]); o = np.array([s * x, 0, z]); V = [o + g * k * r + t * k * e * q + [0, 0, -k * h] for r, h, e in ((.040, .13, .020), (.050, .20, .024), (.075, .26, .008)) for q in (-1, 1)]; M.add(V, [(0, 1, 3, 2), (2, 3, 5, 4)], [(.01 * i, .02 * i) for i in range(6)])
        lathe(M, [(.022, 6.05), (.036, 6.075), (.036, 6.10), (.020, 6.115), (.018, 6.16)], 10, 0, c=(Z, 0)); lantern(M, rng, Z, 6.34, .12 * s)
    # floodlight added later: dark box about 0.35 x 0.25 m, 0.8 m under the lanterns, glass tilted down to the square (photo 23)
    bar(M, (0, -.02, 5.44), (0, .22, 5.44), .05, .03); bar(M, (0, .20, 5.44), (0, .28, 5.50), .05, .012); ca, sa = np.cos(.5), np.sin(.5); T = lambda q: np.c_[np.array(q)[:, 0], np.array(q)[:, 1] * ca - np.array(q)[:, 2] * sa, np.array(q)[:, 1] * sa + np.array(q)[:, 2] * ca] + [0, .40, 5.52]
    x, y, z = .175, .125, .045; o = [(-x, -y), (x, -y), (x, y), (-x, y)]; ring = lambda k, h: [(u * k, v * k, h) for u, v in o]; R = [ring(.88, -z), ring(1, -z), ring(1, z * .3), ring(.80, z), ring(.88, -z + .012)]
    def band(a, b, m=0, flip=False): V = T(a + b); F = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]; M.add(V, [f[::-1] for f in F] if flip else F, [(u + .5, v + .5 + .05 * (k > 3)) for k, (u, v) in enumerate(o + o)], m)
    band(R[1], R[2]); band(R[2], R[3]); band(R[0], R[1], 0, False); band(R[4], R[0]); M.add(T(R[3]), [(0, 1, 2, 3)], [(u + .5, v + .5) for u, v in o]); M.add(T(R[4]), [(3, 2, 1, 0)], [(0, 0), (.3, 0), (.3, .3), (0, .3)], 1)
    M.add(T([(.8 * u, .8 * v, z * .5) for u, v in o]), [(3, 2, 1, 0)], [(u + .5, v + .5) for u, v in o], 0); M.add(T([(.06 * np.cos(q), .06 * np.sin(q), z * .3) for q in np.arange(8) * pi / 4]), [tuple(range(8))[::-1]], [(.5, .5)] * 8, 2)
    return M

def modern(rng):
    """Photos 187, 188: tapered steel tube, short straight arm over the road (+X), flat lens-shaped head."""
    M = Mesh(); H = 9.0
    lathe(M, [(.094, -.07), (.094, .02), (.090, .03), (.088, 2.6), (.074, 5.6), (.060, 8.6)], 18); q = np.linspace(0, pi / 2, 6); tube(M, [(0, 0, 8.6), (0, 0, 8.8)] + [(.10 - .10 * np.cos(t), 0, H - .10 + .10 * np.sin(t)) for t in q] + [(.5, 0, H + .008), (1.0, 0, H + .022), (1.22, 0, H + .028)], [.060, .058] + [.055] * 6 + [.046, .038, .036], 18, 1., 1)   # one bent tube: photos 187 and 188 show a tight corner, no cap
    a = .098; hz = np.linspace(-.42, .42, 7); V = [(a * np.cos(t), a * np.sin(t), z) for z in (.55, 1.0) for t in hz]; M.add(V, [(j, j + 1, j + 8, j + 7) for j in range(6)], [(t * .1 + .3, z) for z in (0, .45) for t in hz])   # hatch
    for z in (.55, 1.0): M.add([(r * np.cos(t), r * np.sin(t), z) for r in (.08, a) for t in hz], [(j, j + 1, j + 8, j + 7) for j in range(6)], [(t * .1, r) for r in (0, .02) for t in hz])
    for s in (0, 6): t = hz[s]; M.add([(r * np.cos(t), r * np.sin(t), z) for r in (.08, a) for z in (.55, 1.0)], [(0, 1, 3, 2)], [(0, 0), (0, .45), (.02, .45), (.02, 0)])
    c = (1.47, 0); z = H + .015; lathe(M, [(.262, z - .052), (.292, z - .040), (.300, z - .020), (.290, z + .004), (.24, z + .040), (.15, z + .068), (.06, z + .080), (0, z + .082)], 28, c=c); lathe(M, [(0, z - .085), (.12, z - .080), (.21, z - .064), (.262, z - .046)], 28, 1, c=c); lathe(M, [(.0, z - .030), (.255, z - .030)], 14, 2, c=c)
    return M

def box_uv(M, lo, hi, bev, regions, rng, sub=10, mat=0, wob=.0025, chip=0.):
    """Worn stone block with rounded, slightly irregular edges. regions: face -> (u0, v0) metres in the bench atlas."""
    lo, hi = np.array(lo, float), np.array(hi, float); nx = max(2, sub); t = lambda a, b, n: np.r_[a, a + bev * .35, a + bev, np.linspace(a + bev, b - bev, n + 1)[1:-1], b - bev, b - bev * .35, b]
    ax = [t(lo[0], hi[0], nx), t(lo[1], hi[1], 3), t(lo[2], hi[2], 2)]; S = BENCH['S']; ph = rng.uniform(0, 6, 12)
    def shape(P):
        q = np.clip(P, lo + bev, hi - bev); d = P - q; n = np.linalg.norm(d, axis=1, keepdims=True); out = q + np.where(n > 1e-9, d / np.maximum(n, 1e-9) * bev, 0)
        w = np.sin(P[:, 0] * 7 + ph[0]) * np.sin(P[:, 1] * 9 + ph[1] + P[:, 2] * 8) + .6 * np.sin(P[:, 0] * 23 + ph[2] + 11 * P[:, 2]) ; edge = ((np.abs(d) > bev * .3).sum(1) > 1) * 1.; k = np.sin(P[:, 0] * 41 + ph[3] + 5 * P[:, 1]) + np.sin(P[:, 0] * 67 + ph[4]) + np.sin(P[:, 1] * 53 + ph[5]) * np.sin(P[:, 2] * 47 + ph[6]); return out + unit(d) * (w * wob * (.4 + edge) - edge * chip * np.clip(k - .8, 0, 1.2))[:, None]
    for f, (u0, v0) in regions.items():
        k = 'xyz'.index(f[1]); i, j = [q for q in range(3) if q != k]; A, B = ax[i], ax[j]; g = np.array([[(a, b) for a in A] for b in B]).reshape(-1, 2); P = np.zeros((len(g), 3)); P[:, i], P[:, j] = g.T; P[:, k] = hi[k] if f[0] == '+' else lo[k]; m = len(A)
        F = [(r * m + c, r * m + c + 1, (r + 1) * m + c + 1, (r + 1) * m + c) for r in range(len(B) - 1) for c in range(m - 1)]; flip = (f[0] == '+') == (k == 1); F = [q[::-1] for q in F] if flip else F
        UV = np.c_[(u0 + g[:, 0] - lo[i]) / S, 1 - (v0 + (hi[j] - g[:, 1])) / S]; M.add(shape(P), F, UV, mat)
def bench(rng):
    """Photos 23, 176: long limestone block along X, tree end at -X; the recessed base sticks out at the other end."""
    M = Mesh(); L, W, H, B = (BENCH[k] for k in 'L W H BH'.split())
    box_uv(M, (0, -W / 2, B), (L, W / 2, B + H), .009, {'+z': (.05, .01), '-y': (.05, .85), '+y': (.05, 1.35), '-x': (.05, 1.85), '+x': (1.0, 1.85), '-z': (.05, 2.36)}, rng, 30, chip=.008)
    box_uv(M, (-.02, -W / 2 + .13, -.07), (L + .30, W / 2 - .13, B + .002), .010, {'+z': (.0, .10), '-y': (.0, 2.40), '+y': (.0, 2.55), '-x': (2.0, 2.40), '+x': (2.0, 2.60)}, rng, 8)
    return M

def slab(M, x0, x1, y0, y1, z, mat, scale, rng, edge=.010, rot=False, low=.10, tilt=.0012):
    """Paving slab proud of the ground, edges rolled down below it."""
    dz = rng.normal(0, tilt * .5, 4); a, b = [x0, x0 + edge * .35, x0 + edge, x1 - edge, x1 - edge * .35, x1], [y0, y0 + edge * .35, y0 + edge, y1 - edge, y1 - edge * .35, y1]; drop = [z + low, .0015, 0, 0, .0015, z + low]; V, UV = [], []; o = rng.uniform(0, 1, 2)
    for j, y in enumerate(b):
        for i, x in enumerate(a): s, t = i / 5, j / 5; V.append((x, y, z - max(drop[i], drop[j]) + dz[0] * (1 - s) * (1 - t) + dz[1] * s * (1 - t) + dz[2] * (1 - s) * t + dz[3] * s * t)); UV.append(((y if rot else x) / scale + o[0], (x if rot else y) / scale + o[1]))
    M.add(V, [(6 * j + i, 6 * j + i + 1, 6 * j + i + 7, 6 * j + i + 6) for j in range(5) for i in range(5)], UV, mat)
def dome(M, r_in, r_out, z_in, z_out, mat, rng, n=28, square=None, scale=1., sink=.0):
    """Ring of soil or grit around the trunk, wavy inner rim, square or round outside, gently domed. Uses world-size UV."""
    th = np.linspace(0, 2 * pi, n + 1); ph = rng.uniform(0, 6, 4); wav = 1 + .10 * np.sin(2 * th + ph[0]) + .06 * np.sin(5 * th + ph[1]) + .04 * np.sin(9 * th + ph[2]); wav[-1] = wav[0]; V, UV = [], []; K = 7
    for k in range(K):
        t = k / (K - 1); out = r_out / np.maximum(np.abs(np.cos(th)), np.abs(np.sin(th))) if square else r_out * wav; r = r_in * (wav if square else 1) * (1 - t) + out * t; z = z_in + (z_out - z_in) * t ** .8 + .0008 * np.sin(6 * th + 5 * t + ph[3]) * np.sin(pi * t)
        P = np.c_[r * np.cos(th), r * np.sin(th), z]; V.append(P); UV.append(P[:, :2] / scale + .5)
    q = n + 1; M.add(np.concatenate(V), [(k * q + j, (k + 1) * q + j, (k + 1) * q + j + 1, k * q + j + 1) for k in range(K - 1) for j in range(n)], np.concatenate(UV), mat)
# materials: 0 slab, 1 grit, 2 soil, 3 iron
def pit_square(rng):
    """1.7 m over all (the paving is only flat that far). Photos 176, 184: dark panel in a limestone surround; plates towards the square, iron grating towards the road (-X), raw hole round the trunk."""
    M = Mesh(); h, f, z = .61, .238, .006                      # z over the paving, which is flat here
    for x0, x1, y0, y1, r in ((-h - f, -.02, h, h + f, 0), (0, h + f, h, h + f, 0), (-h - f, .12, -h - f, -h, 0), (.14, h + f, -h - f, -h, 0), (h, h + f, -h, h, 1), (-h - f, -h, -h, h, 1)): slab(M, x0 + .002, x1 - .002, y0 + .002, y1 - .002, z + rng.uniform(-.001, .001), 0, 1.5, rng, rot=bool(r), low=.045)
    slab(M, -h - f + .05, h + f - .05, -h - f + .05, h + f - .05, 0.0045, 2, 1., rng, tilt=0)                                # dirt that shows in every joint
    g = .33                                                    # half the opening
    for x0, x1, y0, y1 in ((g, h, -h, 0), (g, h, 0, h), (-.02, g, g, h), (-.02, g, -h, -g)): slab(M, x0 + .003, x1 - .003, y0 + .003, y1 - .003, z - .0005, 1, 1., rng, .008, low=.03)
    for y in np.arange(-h + .02, h - .01, .040):               # grating bars run across, cut back round the trunk
        for x0, x1 in (((-h + .02, -g),) if abs(y) < g else ((-h + .02, -.03),)): bar(M, (x0, y, z - .001), (x1, y, z - .001), .013, .004, 3, (0, 1, 0))
    for x in (-h + .015, -g - .01): bar(M, (x, -h + .01, z - .001), (x, h - .01, z - .001), .02, .0045, 3, (1, 0, 0))
    dome(M, .20, g * .985, .032, .0055, 2, rng, square=True); return M
def pit_kerb(rng):
    """Photo 187: 1.7 m over all, a square of rolled grit, flush, with a scooped soil ring round the trunk; limestone surround."""
    M = Mesh(); h, f, z = .64, .208, .006
    for x0, x1, y0, y1, r in ((-h - f, .10, h, h + f, 0), (.12, h + f, h, h + f, 0), (-h - f, -.16, -h - f, -h, 0), (-.14, h + f, -h - f, -h, 0), (h, h + f, -h, .2, 1), (h, h + f, .22, h, 1), (-h - f, -h, -h, h, 1)): slab(M, x0 + .002, x1 - .002, y0 + .002, y1 - .002, z + rng.uniform(-.001, .001), 0, 1.5, rng, rot=bool(r), low=.045)
    slab(M, -h - f + .05, h + f - .05, -h - f + .05, h + f - .05, 0.0045, 2, 1., rng, tilt=0); dome(M, .34, h - .003, .0095, .0065, 1, rng, 36, square=True); dome(M, .12, .40, .034, .0088, 2, rng); return M
if __name__ == '__main__':
    r = np.random.default_rng(1)
    for f in (ornate, modern, bench, pit_square, pit_kerb): m = f(r); v = np.concatenate(m.v); print(f.__name__, m.tris(), v.min(0).round(2), v.max(0).round(2))
