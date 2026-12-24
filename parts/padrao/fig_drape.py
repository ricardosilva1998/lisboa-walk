# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The figures that wear simulated cloth (drape.py): their own pose and what they hold; the garment itself falls in drape.py.
Henrique: simulated cloth from the shoulders to the belt, a carved skirt under it (skirt: flat planes, sawtooth folds), then collar, belt, cuffs, hat, hands, shoe and caravel; closed hollows are filled (flood)."""
import os
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
import fig_west_front as W
from fig_west_front import *
from fig_west_front import MARKS, HEAD
from hair import bob
from fig_east_front import board, drum, bare, fields
import drape, sculpt

def off_arms(G, P, r=.12):
    """True for the cloth points that are no sleeve: farther than r from both arms and hands."""
    J = G.J; return np.min([drape.near(P, J(a + t), J(b + t))[0] for t in 'LR' for a, b in (('upper', 'fore'), ('fore', 'hand'))] + [np.linalg.norm(P - G.tip(t), axis=1) for t in 'LR'], 0) > r
# the skirt's outline seen from above, corner by corner from the front over his right (west), the back and his left: straight between the corners, so the stone falls in flat planes
SKIRT = {.83: [(-.03, -.235), (-.15, -.21), (-.20, -.02), (-.19, .14), (-.08, .236), (.08, .236), (.19, .14), (.20, -.03), (.10, -.14)],      # the lap: one flat plane from the belt to the knee
    .66: [(-.05, -.34), (-.175, -.31), (-.225, -.06), (-.21, .15), (-.09, .238), (.09, .238), (.205, .13), (.22, -.04), (.11, -.17)],      # the knee
    .50: [(-.05, -.325), (-.18, -.30), (-.235, -.06), (-.225, .165), (-.09, .242), (.09, .242), (.21, .14), (.23, -.04), (.115, -.19)],
    .0: [(-.05, -.30), (-.215, -.295), (-.30, -.05), (-.28, .20), (-.11, .28), (.10, .28), (.235, .19), (.265, -.04), (.15, -.26)]}
# folds: degrees from the front over his right where a valley starts and where it meets the hem, the height it starts, its width in degrees (minus: the steep side lies on the other side), its depth
FOLD = ((346, 353, .72, -42, .04), (46, 41, .50, 22, .018), (102, 60, .90, 46, .09), (134, 94, .88, 25, .062), (160, 128, .86, 37, .08), (182, 184, .84, 30, .03), (228, 222, .84, -30, .03), (262, 256, .80, -28, .035), (292, 288, .74, -26, .04), (318, 322, .70, -22, .035))
def skirt(G, top, hem=.03, n=300, m=70):
    """The skirt as one closed body (points, triangles): top = its outline at the belt (points seen from above) and its height. Every fold is a sawtooth of two flat planes: a steep one (.45 of the width) and a long one. It ends in a thick hem that runs along the ramp at `hem`, set back under it a plain foot down into the ramp."""
    P, zt = top; o = np.array([0, -.02]); az = np.radians(np.arange(n) * 360 / n); d = np.stack([-np.sin(az), -np.cos(az)], 1); zs = np.array(sorted(SKIRT)); K = np.array([SKIRT[z] for z in zs], float)
    H = ConvexHull(P).equations; e = np.stack([unit(k - o) for k in K[-1]]); g = e @ H[:, :2].T; h = -(H[:, 2] + H[:, :2] @ o) / np.where(g > 1e-6, g, np.nan); K = np.concatenate([K, [o + e * np.nanmin(h, 1)[:, None]]]); zs = np.r_[zs, zt]
    def radius(z):      # straight from the middle to the outline at one height
        c = np.array([[np.interp(z, zs, K[:, i, j]) for j in (0, 1)] for i in range(K.shape[1])]) - o; a, b = c, np.roll(c, -1, 0); x = lambda p, q: p[..., 0] * q[..., 1] - p[..., 1] * q[..., 0]; w = b - a
        t = x(a[None], w[None]) / (x(d[:, None], w[None]) + 1e-12); u = x(a[None], d[:, None]) / (x(d[:, None], w[None]) + 1e-12); t[(u < -1e-6) | (u > 1 + 1e-6) | (t < 0)] = np.inf; return t.min(1)
    low = lambda r: np.array([G.ground(*(o + r[i] * d[i])) for i in range(n)]); r0 = radius(.05); deg = np.degrees(az); foot = np.abs((deg - 24 + 180) % 360 - 180); zh = low(r0) + hem + .05 * smooth(26, 8, foot); R, Z = [], []      # over the forward shoe the hem rises
    for t in np.linspace(0, 1, m):
        z = zt + (zh - zt) * t; Zr = np.array([radius(v) for v in np.linspace(z.min(), z.max(), 9)]) if t else radius(zt)[None].repeat(9, 0); f = (z - z.min()) / max(np.ptp(z), 1e-9) * 8; i = np.clip(f.astype(int), 0, 7); r = Zr[i, np.arange(n)] * (1 - f + i) + Zr[i + 1, np.arange(n)] * (f - i)
        for a0, a1, s, w, dp in FOLD:
            q = np.clip((s - z) / (s - zh), 0, 1); u = ((deg - a0 - ((a1 - a0 + 180) % 360 - 180) * q + 180) % 360 - 180) / w; r = r - dp * smooth(0, .25, q) * np.where(u > 0, np.clip(1 - u, 0, 1), np.clip(1 + u / .45, 0, 1))
        R.append(r + .014 * (zh + .05 > z) + .04 * np.clip(1 - np.abs(deg - 74) / 17, 0, 1) * np.clip(1 - (z - zh) / .15, 0, 1) ** 2); Z.append(z)      # thick hem; on his right its corner curls out over the ramp
    R += [R[-1] - .018, R[-1] - .028]; Z += [zh, zh - .16]; R, Z = np.array(R), np.array(Z); m = len(R); v = np.concatenate([o + R[..., None] * d, Z[..., None]], 2).reshape(-1, 3); v = np.vstack([v, [*o, zt], [*o, Z[-1].min()]]); i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1)
    f = np.vstack([tri(np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)), np.stack([j[0], i[0], np.full(n, m * n)], 1), np.stack([i[-1], j[-1], np.full(n, m * n + 1)], 1)]); return v, f if volume(v, f) > 0 else f[:, ::-1]
def flood(G):
    """Closed hollows (between body and cloth, inside a sleeve behind its cuff) become stone."""
    for g in [G.F] + [q[2] for q in G.fine]:
        lab, _ = nd.label(g.d > 0); out = np.unique(np.concatenate([lab[i].ravel() for i in (np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1], np.s_[:, :, 0], np.s_[:, :, -1])])); g.d[(lab > 0) & ~np.isin(lab, out)] = -g.h
def brim(o, x, d, n, r=.237, t=.012, sag=-.035, a0=.125, turn=65., bead=.008):
    """A wide thin hat brim: a disc round o in the plane of x (the wearer's left) and d, n = its upper side; dished by sag towards n (minus: towards the face), a thicker rolled rim (bead), and beyond a0 on the left turned up by `turn` degrees."""
    f4 = np.float32; o, x, d, n = (np.asarray(v, float) for v in (o, x, d, n)); cs, sn = f4(np.cos(np.radians(turn))), f4(np.sin(np.radians(turn)))
    def fn(X, Y, Z):
        g = lambda v: (X - f4(o[0])) * f4(v[0]) + (Y - f4(o[1])) * f4(v[1]) + (Z - f4(o[2])) * f4(v[2]); a, b, c = g(x), g(d), g(n); c = c - f4(sag / r / r) * (a * a + b * b); th = lambda p: f4(t) + f4(bead) * smooth(r - .045, r - .008, p)
        p1 = np.hypot(a, b); q1 = np.maximum(np.maximum(np.abs(c) - th(p1), p1 - f4(r)), a - f4(a0 + t * .5)); a2 = f4(a0) + (a - f4(a0)) * cs + c * sn; c2 = c * cs - (a - f4(a0)) * sn; p2 = np.hypot(a2, b)
        return np.minimum(q1, np.maximum(np.maximum(np.abs(c2) - th(p2), p2 - f4(r)), f4(a0 - t * .5) - a2))
    return o - (r + .08), o + (r + .08), fn
def band(c, ax, r, w, t, squash=1.):
    """A flat band with square edges round an axis (collar, belt, cuff): r = its middle radius, w = half height along the axis, t = half thickness; squash = depth / width of an oval one."""
    f4 = np.float32; c = np.asarray(c, float); ax = unit(ax); x = unit(np.cross(ax, (0, 1, .01))); y = np.cross(ax, x); e = r + t + w
    def fn(X, Y, Z): g = lambda v: (X - f4(c[0])) * f4(v[0]) + (Y - f4(c[1])) * f4(v[1]) + (Z - f4(c[2])) * f4(v[2]); return np.maximum(np.abs(np.hypot(g(x), g(y) / f4(squash)) - f4(r)) * f4(squash) - f4(t), np.abs(g(ax)) - f4(w))
    return c - e, c + e, fn
def caravel(G, c, q=.90):
    """The caravel, c = the middle of its deck, bow towards -y: a hull with overlapping planks, high stern and bow, bowsprit; three masts with their tops, before each a tall sail blown out forward: from the front a triangle, from both sides a crescent (photos 14, 27, 1), a cross raised on its cheeks; ropes."""
    f, s = A(0, -1, 0), A(1, 0, 0); P = lambda a, b=0., h=0.: c + q * (f * a + s * b + UP * h); m = 31
    a = np.linspace(-.21, .21, 33); t = a / .21; w = .072 * np.clip(1 - np.clip(t, 0, 1) ** 2.6, .06, 1) * (1 - .30 * np.clip(-t, 0, 1) ** 2); dk = .012 + .045 * np.clip(-t - .15, 0, 1) ** 1.3 + .035 * np.clip(t, 0, 1) ** 2; kl = -.112 + .085 * np.clip(t, 0, 1) ** 3.2 + .035 * np.clip(-t, 0, 1) ** 3
    th = np.linspace(-1, 1, m); pl = .016 * (1 - (np.abs(th) * 3.6 + .4) % 1) * (np.abs(th) > .18); sec = np.array([[P(a[i] + (.03 * abs(x) ** 2 if t[i] > .6 else 0) * (t[i] - .6) / .4, np.sign(x) * (w[i] * np.sin(abs(x) * np.pi / 2) ** .75 + p), kl[i] + (dk[i] - kl[i]) * (1 - np.cos(abs(x) * np.pi / 2)) ** .9) for x, p in zip(th, pl)] for i in range(len(a))])      # planks step outwards towards the deck
    i = np.arange(sec.shape[0] * m).reshape(-1, m); j = np.roll(i, -1, 1); F = np.vstack([tri(np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)), *[[(e[0], e[k], e[k + 1]) if e is i[0] else (e[0], e[k + 1], e[k]) for k in range(1, m - 1)] for e in (i[0], i[-1])]]); V = sec.reshape(-1, 3); G.solid(V, F if volume(V, F) > 0 else F[:, ::-1], .002)
    for b in (1, -1): G.T([P(a[k], b * (w[k] + .002), dk[k]) for k in range(0, 33, 4)], .0085 * q, k=.002)      # the rail
    G.T([P(.19, 0, .035), P(.285, 0, .085)], [.012 * q, .009 * q], k=.002); G.T([P(a[k] + .004, 0, kl[k]) for k in (24, 27, 29, 31, 32)] + [P(.215, 0, .05)], .009 * q, k=.002)      # bowsprit, stem
    tops = []
    for am, hm, (a0, h0), (a1, h1), wd, sw in ((.085, .335, (.165, .035), (-.035, .37), .088, .10), (-.03, .30, (.055, .025), (-.14, .335), .092, .10), (-.135, .235, (-.055, .035), (-.215, .27), .074, .085)):
        top = P(am, 0, hm); tops.append(top); G.T([P(am, 0, 0), top], .0105 * q, k=.002); drum(G, top - UP * .035 * q, top - UP * .006 * q, [.012 * q, .021 * q], .001)      # mast and top
        S = []
        for u in np.linspace(0, 1, 13):
            ca = (1 - u) ** 2 * a0 + 2 * u * (1 - u) * (a0 + .015) + u * u * a1; ch = (1 - u) ** 2 * h0 + 2 * u * (1 - u) * (h0 + .72 * (h1 - h0)) + u * u * h1; ww = wd * (1 - u) ** .75 + .010; ss = sw * (1 - u) ** .6 + .012
            S.append([P(ca - ss * abs(x) ** 1.8, ww * np.sin(x * np.pi / 2), ch - .012 * x * x * (1 - u)) for x in np.linspace(-1, 1, 11)])
        S = np.array(S); board(G, S, .017 * q, .002); G.T([x for x in S[::3, 5]], .0085 * q, k=.002)
        N = lambda i, j: unit(np.cross(S[i + 1, j] - S[i - 1, j], S[i, j + 1] - S[i, j - 1]))
        for j in (2, 8) if am > -.1 else ():      # the cross on both cheeks of the sail
            g = N(5, j); g = g * np.sign(g @ s * (j - 5)) * .010 * q; G.T([S[3, j] + g, S[5, j] + g, S[7, j] + g], .011 * q, k=.001); G.T([S[5, j - 1] + g, S[5, j] + g, S[5, j + 1] + g], .011 * q, k=.001)
    for p, r in ((tops[0], P(.27, 0, .08)), (tops[2], P(-.20, 0, .05)), (tops[0], tops[1])): G.T([p - UP * .012 * q, r], .0075 * q, k=.001)      # ropes

def finish(G, fin, tris, want, share=.62):
    """G.finish with its triangles where they count: a first light mesh of three times the number, then sculpt.thin with a weight per corner: want = [(centre, radius, weight)] (face, ship, hands). Closed hollows and slivers (under 5 % of a mesh) are left out before."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; old = sculpt.slim
    def slim(v, t, n):
        v, t = sculpt.tidy(v, t); e = t[:, [0, 1, 1, 2]].reshape(-1, 2); _, l = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(v),) * 2)); m = np.bincount(l[t[:, 0]]); t = t[m[l[t[:, 0]]] > .05 * len(t)]
        if n == 2500 and len(t) > 30000: return old(v, t, n)      # the coarse shape the neighbours get
        v, t = old(v, t, 3 * n); w = np.ones(len(v))
        for c, r, k in want: w = np.maximum(w, 1 + (k - 1) * smooth(r * 1.15, r * .85, np.linalg.norm(v - c, axis=1)))
        return sculpt.thin(v, t, n, w)
    sculpt.slim = slim
    try: return fin(tris, share)
    finally: sculpt.slim = old
def torso(G, old, zb, o=(0., .04)):
    """The gown above the belt as carved stone: the fallen cloth is cut back to a core of flat planes (two in front that meet in the long front edge, diagonals, sides, back; less deep towards the shoulders) and the core fills it. The sleeves are left alone."""
    from functools import reduce
    f4 = np.float32; J = G.J; a = np.radians([-18, 18, 62, 90, 135, 168, 192, 225, 270, 298]); zs = [zb - .03, 1.14, 1.31]      # degrees: 0 = front, 90 = his left
    D = np.array([[.17, .17, .19, .185, .20, .195, .195, .20, .185, .19], [.195, .195, .205, .19, .20, .19, .19, .20, .19, .205], [.165, .165, .175, .17, .16, .135, .135, .16, .17, .175]])
    core = lambda X, Y, Z: reduce(np.maximum, [f4(np.sin(t)) * (X - f4(o[0])) - f4(np.cos(t)) * (Y - f4(o[1])) - np.interp(Z, zs, d).astype(f4) for t, d in zip(a, D.T)])
    def arms(X, Y, Z):
        r = []
        for p, q, w in ((J('upperL'), J('foreL'), .105), (J('foreL'), J('handL'), .105), (J('upperR'), J('foreR'), .105), (J('foreR'), J('handR'), .09)):
            e = q - p; t = np.clip(((X - f4(p[0])) * f4(e[0]) + (Y - f4(p[1])) * f4(e[1]) + (Z - f4(p[2])) * f4(e[2])) / f4(e @ e), 0, 1); r.append(f4(w) - np.sqrt((X - f4(p[0]) - t * f4(e[0])) ** 2 + (Y - f4(p[1]) - t * f4(e[1])) ** 2 + (Z - f4(p[2]) - t * f4(e[2])) ** 2))
        return reduce(np.maximum, r)
    lo, hi = A(-.27, -.22, zb - .03), A(.27, .30, 1.31); bare(G, old, (lo, hi, lambda X, Y, Z: reduce(np.maximum, [-core(X, Y, Z), arms(X, Y, Z), Z - f4(1.31), f4(zb) - Z])))
    G.add((lo, hi, lambda X, Y, Z: reduce(np.maximum, [core(X, Y, Z), Z - f4(1.30), f4(zb - .03) - Z])), .004)
LIFT = .032      # 15 cm on the monument
def pose(G):
    M = MARKS['henrique']; G.size(4.65, 0); g = G.ground; hip = A(0, .03, G.top - .765); c = A(-.01, -.295, 1.02); an = G.see(M['ankleR'], -.65); hd = G.see(M['head'], 0) + UP * LIFT; old = sculpt.person
    def tall(*a, **k):      # the same body with a longer neck: what hangs on the head bone rises by LIFT, the neck stretches
        m, b, w = old(*a, **k); on = lambda n: n == 'head' or bool(n) and on(b.bones[n][2]); m[0][0][:, 2] += LIFT * b.W[:, [i for i, n in enumerate(b.names) if on(n)]].sum(1)
        for e in m[1:]: e[0][:, 2] += LIFT
        return m, b, w
    sculpt.person = tall; hR, pR = unit((.21, -.95, -.13)), A(.55, .05, .80); hL, pL = unit((-.08, -.28, -1)), A(-1, 0, 0)
    wR, wL = A(-.115, -.205, .918), A(.222, -.075, .80)
    G.body(hip, stance(0., (0, -1, .04)), {-1: arm(wR, (-.4, 1, -.4), hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL, (.9, .6, -.3), hL, pL, (0, 0, 0), (0, 0))}, {-1: (an, (0, -1, .25), (0, -1, .40)), 1: ((.13, .15, g(.13, .15) + .15), (.1, -1, .1), (.25, -1, .3))}, grow=1.15,
        reach=[c + A(.13, -.29, .36), c + A(-.13, .2, -.13), hd + A(.27, .3, -.3), hd + A(-.27, -.27, .3), (-.34, -.4, .1), (.34, .32, -.3)], balls=[(c + UP * .10, .27), (wL + A(0, -.03, -.09), .13), (hd + A(0, .02, .01), .28)]); sculpt.person = old; G.fine.pop(0); G.skin.pop(1); H0 = G.H; G.H = lambda p: H0(p) + UP * LIFT      # one ball holds head and hat; face, hair and hat follow the raised head
    for w, h in ((wR, hR), (wL, hL)): G.E(w + h * .10, .092, .002, sub=True)      # the body's own soft hands make room for blocks
    return M, c, (wR, hR, pR), (wL, hL, pL)
def chip(G, pts, k=.002, sub=False):
    """A convex piece of stone with flat faces and hard edges through some points (a nose, a brow, a chin, a knuckle)."""
    P = np.asarray(pts, float); E = ConvexHull(P).equations.astype(np.float32); return G.add((P.min(0), P.max(0), lambda X, Y, Z: (X[..., None] * E[:, 0] + Y[..., None] * E[:, 1] + Z[..., None] * E[:, 2] + E[:, 3]).max(-1)), k, sub=sub)
def ribbon(G, pts, w, th, nrm, n=4, k=.003):
    """A thick band of cloth with square edges along a line: w = half width, th = thickness, nrm = its flat side at each point."""
    S = sculpt.spline(np.column_stack([np.asarray(pts, float), np.broadcast_to(w, len(pts)), np.asarray(nrm, float)]), n); P, W, N = S[:, :3], S[:, 3:4], S[:, 4:7]; a = np.cross(np.gradient(P, axis=0), N); a /= np.linalg.norm(a, axis=1, keepdims=True); return board(G, np.stack([P - a * W, P, P + a * W], 1), th, k)
def face(G):
    """The carved face, planes with hard edges (own invention in the statue's manner): heavy knit brow over deep sockets with hooded lids, a long straight nose with wings and nostrils, a moustache that droops round a firm closed mouth, cheekbones over hollow cheeks, a square chin and jaw, ears. Head frame: x his left, y back, z up from between the eyes."""
    hd = lambda q, s=1: [G.H((s * x, y, z)) for x, y, z in q]; R = G.Rh
    for s in (1, -1):
        G.E(G.H((s * .033, -.012, -.002)), (.021, .014, .0125), .003, R, sub=True); G.E(G.H((s * .033, .004, -.001)), (.0155, .0105, .0095), .002, R)      # socket and eyeball
        chip(G, hd(((.015, -.008, .003), (.033, -.012, .0065), (.051, -.004, .003), (.015, -.005, .012), (.033, -.007, .014), (.051, .000, .011), (.015, .006, .006), (.051, .009, .006)), s), .0015); G.T(hd(((.017, -.005, -.009), (.033, -.008, -.012), (.049, -.002, -.009)), s), .0036, k=.002)      # upper lid as a hood, lower lid
        chip(G, hd(((.003, -.032, .008), (.030, -.030, .014), (.056, .004, .011), (.003, -.028, .026), (.030, -.025, .031), (.057, .009, .026), (.003, -.010, .010), (.054, .018, .013), (.003, -.010, .028), (.054, .020, .026)), s), .002)      # brow: a bar with a hard lower edge, lower towards the nose
        G.E(G.H((s * .0155, -.028, -.035)), (.0075, .0105, .0085), .003, R)      # wing of the nose
        G.T(hd(((.002, -.031, -.048), (.016, -.027, -.053), (.030, -.019, -.063), (.036, -.016, -.079)), s), [.0075, .0095, .009, .005], k=.0015)      # moustache
        chip(G, hd(((.036, -.013, -.016), (.058, -.004, -.012), (.070, .030, -.010), (.064, .030, -.030), (.050, .002, -.034), (.036, -.008, -.032), (.040, .020, -.020), (.055, .035, -.020)), s), .003); G.E(G.H((s * .052, -.012, -.060)), (.014, .018, .024), .006, R, sub=True)      # cheekbone, hollow cheek
        G.T(hd(((.018, -.010, -.106), (.034, .008, -.098), (.045, .024, -.089), (.055, .047, -.079), (.059, .068, -.071), (.061, .078, -.045)), s), .015, k=.010)      # jaw: a broad edge, grown out of the cheek
        G.E(G.H((s * .084, .090, -.012)), (.007, .015, .025), .003, R); G.E(G.H((s * .093, .086, -.010)), (.006, .010, .018), .002, R, sub=True)      # ear: a plate with its hollow
    chip(G, hd([(s * x, y, z) for s in (1, -1) for x, y, z in ((.0065, -.027, .014), (.006, -.050, -.031), (.007, -.047, -.040), (.017, -.022, -.041), (.012, -.012, .012), (.017, -.010, -.041))]), .0015)      # nose: straight ridge, flat sides, flat underside
    for s in (1, -1): G.E(G.H((s * .0085, -.034, -.043)), (.0045, .007, .005), .002, R, sub=True)      # nostrils, seen from below
    G.E(G.H((0, -.027, -.071)), (.017, .009, .006), .003, R); G.T(hd(((-.024, -.021, -.066), (0, -.033, -.0645), (.024, -.021, -.066))), .0035, k=.002, sub=True); G.E(G.H((0, -.036, -.084)), (.016, .009, .007), .004, R, sub=True)      # lower lip, the closed mouth, the hollow under it
    chip(G, hd([(s * x, y, z) for s in (1, -1) for x, y, z in ((.015, -.031, -.092), (.018, -.029, -.110), (.022, -.004, -.116), (.022, -.004, -.088))]), .007)      # square chin
def head(G):
    """Stern carved face, hair in thick strands from under the hat to behind the ear, the wide hat on the back of the head: thick dished brim with a rolled rim, the ribbon in sharp upright folds over the crown."""
    face(G); hd = lambda q, s=1: [G.H((s * x, y, z)) for x, y, z in q]
    old = [g.d.copy() for g in fields(G)]; bob(G, .085, .115, ear=(62, 100), n=14, comb=2., out=.010, notch=.022, seed=3); bare(G, old, ell(G.H((0, -.06, .04)), (.13, .12, .20)))      # a clear forehead
    for s in (1, -1):
        for a in (112, 125, 138, 151, 164, 177)[:6 if s > 0 else 5]: q = np.linspace(0, 1, 5); w = np.radians(a - 8 * q); G.T(hd([(.101 * np.sin(v), .092 - .125 * np.cos(v), .05 - (.115 + .0006 * (a - 112)) * u) for u, v in zip(q, w)], s), [.009, .013, .014, .0135, .008], k=.001)      # strands swept down and forward
    R = G.Rh; x = R[:, 0]; n = unit(R @ A(0, .77, .64)); d = unit(R @ A(0, -.64, .77)); o = G.H(HEAD) + n * .03 - d * .02; c, w = np.cos(.45), np.sin(.45); x, n = x * c - n * w, n * c + x * w; ax = np.stack([x, d, n], 1)      # n = the upper side of the brim, d = up along it; the whole hat leans over to his left: from the west one looks under it, from the east on its crest (photos 27 and 1)
    G.add(brim(o, x, d, n, .245, t=.013, a0=.135, turn=45., bead=.011), .002); G.E(o, (.122, .125, .082), .006, R=ax); G.add(band(o - n * .012, n, .116, .02, .012), .002)
    P = []
    for i, t in enumerate(np.linspace(-.105, .105, 7)): z = .082 * np.sqrt(1 - (t / .125) ** 2); P += [(t, z + h) for h in ((-.012, .02, .052) if i % 2 == 0 else (.052, .02, -.012))]
    board(G, [[o + d * t + n * z + x * (e - .035) for e in (-.03, .03)] for t, z in P], .017, .002)      # the crest: one ribbon folded up and down in square turns over the crown
    e = unit(unit(d * (1, 1, 0)) - x * .8); p = o + x * .158 - d * .05 + n * .045; board(G, [[p - e * w - UP * z + x * (.01 + .1 * z) for w in (-.035, 0, .035)] for z in (0., .06, .115)], .022)      # the short end of the cloth hangs from the brim at his left (photos 1 and 14)
    return o, x, d, n
def hand(G, w, h, p, s, bends, thumb, k=.0012):
    """A carved hand with bones: wrist with its knob, a flat back, four knuckles, four fingers of three joints each, a thumb of two. w = wrist, h = way of the hand, p = out of the palm, s = towards the thumb; bends = per finger from the index (knuckle, middle, end joint) in radians and its spread; thumb = its three points after the root, as (along h, along s, along p)."""
    h, s = unit(h), unit(s); p = unit(p - h * (h @ p)); s = unit(np.cross(np.cross(h, s), h)); L = G.layer(w - .25, w + .25); way = lambda b, f: (h * np.cos(f) + s * np.sin(f)) * np.cos(b) + p * np.sin(b)
    L.add(tube([w - h * .05, w - h * .005, w + h * .04, w + h * .09], [.031, .031, .044, .050], [.023, .022, .021, .017], p), .003); L.E(w - h * .005 - s * .028 - p * .008, .010, .005)      # wrist, back of the hand, the knob of the wrist
    for i, (q, (b1, b2, b3, f)) in enumerate(zip((.039, .013, -.013, -.039), bends)):
        l = (.94, 1., .95, .80)[i]; a = w + h * .088 + s * q - p * .002; P = [a]
        for b, m in ((b1, .050), (b1 + b2, .033), (b1 + b2 + b3, .026)): P.append(P[-1] + way(b, f) * m * l)
        L.E(a - p * .005, (.0125, .014, .008), .004, np.stack([s, h, p], 1))      # knuckle
        for j, r in enumerate((.0132, .0122, .0112)): L.add(tube([P[j], P[j + 1]], [r, r - .0008], [r - .0006, r - .0016], p), k); L.E(P[j + 1], r, k)      # each joint a little thicker than the bone
    t0 = w + h * .012 + s * .026 + p * .006; T = [t0] + [w + h * a + s * b + p * c for a, b, c in thumb]; L.add(tube(T[:2], [.019, .016], [.016, .014], p), .004)
    for j, r in enumerate((.0155, .014)): L.add(tube([T[j + 1], T[j + 2]], [r, r - .001]), k); L.E(T[j + 1], r + .0008, k)
    return G.merge(L, .002)
def hands(G, HR, HL):
    """Right: palm up under the keel, the fingers closed round it from below, the forefinger along it, the thumb up the hull's side. Left: flat on the robe at the hip, fingers down and a little apart, the thumb forward."""
    (w, h, p), (w2, h2, p2) = HR, HL; h, p = unit((.40, -.87, -.28)), unit((.5, -.1, .85)); hand(G, w + p * .012, h, p, np.cross(h, p), ((.35, .45, .3, .08), (.9, 1.1, .6, .0), (1., 1.15, .6, -.06), (1.05, 1.2, .6, -.14)), ((.050, .046, .028), (.078, .043, .058), (.095, .035, .080)))
    hand(G, w2, h2, p2, np.cross(p2, h2), ((.12, .28, .2, .13), (.18, .34, .22, .03), (.22, .36, .22, -.07), (.28, .4, .25, -.2)), ((.050, .052, .012), (.088, .062, .022), (.118, .058, .034)))

def henrique(G):
    """Prince Henry at the tip: long stiff belted gown over the forward right knee, standing collar, wide sleeves with turned-back cuffs, the caravel on his right hand, the left hand on the robe at the hip, the wide flat hat with its left side turned up, cloth knotted on the crown and a long tail to the right shoulder."""
    M, c, HR, HL = pose(G); J = G.J; f = A(0, -1, 0)
    if os.environ.get('HE_POSE'): print({k: G.px(p).round(0).tolist() for k, p in dict(wristR=J('handR'), kneeR=J('shinR'), ankleR=J('footR'), toeR=G.toe('R'), head=G.H(HEAD)).items()}, {k: J(k).round(3).tolist() for k in ('foreR', 'handR', 'handL', 'shinR', 'footR', 'spine')}); raise SystemExit
    old = [g.d.copy() for g in fields(G)]; drape.dress(G, hem=.90, grow=.07, sleeves=.95, flare=0., ease=.04, fall=dict(bend=.6, chisel=16)); raw = np.load(drape.HERE / 'cache/drape_henrique_out.npz')['raw'].astype(float)
    N = J('neck'); up = unit(J('head') - N); bare(G, old, ell(N + up * .10, (.10, .10, .095))); ring(G, N - up * .03, up, .09, .022, .025, .01); L = G.layer(N - .16, N + .2); L.add(band(N + up * .028, up, .056, .03, .008), .002); L.E(N + up * .05 + f * .058, (.011, .03, .036), .002, sub=True); G.merge(L, .003)      # the neck stands free of the cloth; the gown closes round its foot; a small standing collar, open in front
    zb = J('spine')[2] + .02; p = raw[off_arms(G, raw, .13) & (np.abs(raw[:, 2] - zb) < .02) & (np.abs(raw[:, 0]) < .195)][:, :2]; p = p[ConvexHull(p).vertices]; m = p.mean(0); print('  belt:', p.min(0).round(3), p.max(0).round(3))
    bare(G, old, (A(-.26, -.24, zb - .3), A(.26, .30, zb), lambda X, Y, Z: np.maximum((np.sqrt((X / np.float32(.225)) ** 2 + ((Y - np.float32(.04)) / np.float32(.25)) ** 2) - 1) * np.float32(.2), Z - np.float32(zb - .01))))      # the ragged end of the cloth under the belt goes
    torso(G, old, zb)
    G.solid(*skirt(G, (p, zb)), .003)
    u = unit(p - m) if p.ndim == 1 else (p - m) / np.linalg.norm(p - m, axis=1)[:, None]; E = ConvexHull(p + u * .016).equations.astype(np.float32); G.add((np.r_[p.min(0) - .02, zb - .025], np.r_[p.max(0) + .02, zb + .025], lambda X, Y, Z: np.maximum((X[..., None] * E[:, 0] + Y[..., None] * E[:, 1] + E[:, 2]).max(-1), np.abs(Z - np.float32(zb)) - np.float32(.016))), .002)      # belt: a flat band that stands out over the cloth
    en = J('foreR') + .42 * (J('handR') - J('foreR')); G.T([J('upperR') + A(.02, 0, -.03), J('foreR') + A(0, .01, -.005), en], [.092, .090, .088], k=.03)      # his right sleeve: one calm shape over the creases of the fallen cloth
    E = J('foreR'); au, af = unit(J('upperR') - E), unit(J('handR') - E); b = unit(au + af); sd = unit(A(-1, 0, 0) - b * b[0])
    for t, r in ((-.115, .022), (-.05, .028), (.02, .020), (.085, .026)):      # four thick folds fan from the inside of the bend over the sleeve's outer side to its back, deep hollows between them
        ph = np.radians([30, 58, 86, 114, 142]); G.T(G.hug(np.array([E + (np.cos(v) * b + np.sin(v) * sd) * .095 + (au * -t if t < 0 else af * t) * (1 - np.cos(v)) * .55 for v in ph]), -.009), [r * .5, r * 1.2, r * 1.4, r * 1.25, r * .7], k=.004)
    for q in (((-28, 1.24), (-22, 1.10), (-14, .985)), ((30, 1.22), (22, 1.10), (15, .985)), ((160, 1.26), (168, 1.10), (174, .985)), ((-155, 1.22), (-165, 1.08), (-172, .985))): G.carve([G.polar(a, z) for a, z in q], .05, .02, (.3, 0))      # a few folds drawn towards the belt
    for t, (w, h, q) in zip('RL', (HR, HL)):      # turned-back cuffs: a broad square-cut piece round the end of the sleeve, wider towards the hand
        el, wr = J('fore' + t), J('hand' + t); a = unit(wr - el); en = el + .95 * (wr - el); p = raw[(np.linalg.norm(raw - en, axis=1) < .17) & ((raw - en) @ a > -.035)]; v = p.mean(0); v = v + a * ((en - v) @ a); u = p - v; rc = float(np.clip(np.quantile(np.linalg.norm(u - (u @ a)[:, None] * a, axis=1), .9) + (.018 if t == 'R' else .008), .07, .112 if t == 'R' else .09)); print(f'  cuff {t}: radius {rc:.3f}, {np.linalg.norm(v - en):.3f} off the arm')
        v = en + (v - en) * min(1, .03 / max(np.linalg.norm(v - en), 1e-6)); drum(G, v - a * (.15 if t == 'R' else .115), v + a * .006, [rc + .003, rc + .016] if t == 'R' else [rc - .010, rc + .008], .002); G.E(v + a * .012, (rc - .008, rc - .008, .026), .002, sub=True, R=np.stack([unit(np.cross(a, UP)), np.cross(a, unit(np.cross(a, UP))), a], 1)); 
    if os.environ.get('HE_ROBE'): return      # scratch look at the garment alone
    hands(G, HR, HL); o, x, d, n = head(G)
    tl = [o - d * .225 + n * .01, (-.03, .235, 1.46 + LIFT), (-.075, .232, 1.385 + LIFT / 2), (-.125, .16, 1.355), *G.hug([(-.15, .06, 1.38), (-.135, -.08, 1.36), (-.115, -.2, 1.22), (-.105, -.22, 1.08)], .010, J('chest'))]; ribbon(G, tl, [.03, .032, .034, .034, .034, .036, .036, .036], .024, [n, f, f, UP, UP, f, f, f])      # the tail of the hat: from the brim down behind the neck, over the right shoulder and down the chest
    an, toe = J('footR'), G.toe('R'); ft = unit(toe - an); G.E(toe, .055, .003, sub=True); G.T([an - UP * .03, (an + toe) / 2 - UP * .008, toe, toe + ft * .05], [.046, .046, .036, .012], [.05, .036, .024, .010], UP, k=.008); G.T([A(p[0], p[1], G.ground(p[0], p[1]) + .012) for p in (an, (an + toe) / 2, toe)], [.044, .044, .034], [.03, .03, .024], UP, k=.004)      # the sole down to the ramp; the forward shoe is long and pointed; the other foot is inside the stone
    caravel(G, c); flood(G); G.mark('head', M['head'], G.H(HEAD)); G.mark('ankle R', M['ankleR'], J('footR')); G.mark('hand R', M['hands'], G.fist('R'))
    fin = G.finish; G.finish = lambda tris=14000: finish(G, fin, tris, [(G.H((0, -.01, -.03)), .10, 34.), (o, .27, 5.), (c - UP * .02, .17, 22.), (c + A(0, -.06, .16), .13, 9.), (HR[0] + A(.04, -.09, -.02), .10, 22.), (HL[0] + HL[1] * .1, .11, 16.)])
henrique.tris = 21500      # leaves about 19,250 once the parts under the ramp and behind the seams are gone (limit 21,000)
