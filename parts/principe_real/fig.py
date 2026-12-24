# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The great Moreton Bay fig (Ficus macrophylla) of Jardim do Príncipe Real -> glb/fig.glb, glb/fig_far.glb. Origin at the trunk's foot (-691, 549), z 0 = ground there; the roots follow the laser's ground.
Build, needs no Blender:  uv run -q --with numpy --with pillow python parts/principe_real/fig.py [tex]
Pictures with Blender:    /usr/bin/lockf -k parts/principe_real/cache/.blender.lock python3 tools/slot.py blender -b --factory-startup -P parts/principe_real/fig.py -- --shot [157 167 168]
Shapes: photos 157, 167, 168; the crown's surface from data/scan.npz: it lies mostly east and north of the trunk. Helpers: cedar.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cedar; from cedar import *
AT = (-691., 549.); LEAF, BARK = (.034, .056, .021), np.array([.245, .215, .176])
VIEWS = {'157': ((-2.0, 7.2, 1.6), (.6, 0, 2.15), 28, 1280, 853, .5), '167': ((4.6, -4.4, 1.6), (-.9, 4.2, 2.35), 28, 1280, 853, .5), '168': ((-2.5, -11.5, 1.6), (-.2, 0, 3.0), 30, 1280, 853, .5), 'crown': ((16, -30, 1.7), (4, 0, 6.5), 28, 1280, 853, 0)}
MID = np.array([4.3, 3.4]); SPREAD = (10.0, 9.0)                                     # middle and half width of the crown, from the laser
# direction (degrees, 0 = east), reach, height at its end, height of the fork, thickness. The level one: photo 157 left; the two that rise like a V: 168
LIMBS = [(-62, 6.8, 7.6, 2.9, .33), (-14, 9.2, 10.2, 2.3, .45), (27, 11.0, 5.4, 2.9, .42), (58, 5.0, 12.6, 4.3, .42), (82, 10.0, 10.2, 3.3, .39), (118, 7.0, 10.6, 3.5, .35), (152, 4.6, 12.0, 3.8, .33), (190, 5.6, 9.4, 2.3, .44)]

def ficus(X, r):
    """Twig ends of a Moreton Bay fig (0.95 m = 512 px): stout pale twigs, at each tip a loose rosette of stiff oval leaves 15 to 22 cm long with a pale midrib; every fifth shows its rusty underside (photos 157, 168)"""
    c = X.Cell(512, 480); T_ = []
    def blade(p, a, L, W, col, rust):
        d, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); t = np.linspace(0, 1, 9); w = W / 2 * np.sin(np.pi * t ** 1.12) ** .72; w[0] = 1.4; s = p + d * L * .14; m = [s + d * L * .86 * k for k in t]; c.line(p, s, 3.4, (1.5, 1.35, .7)); col = np.asarray(col)
        for g, k in ((1, 1.18), (-1, .80)): c.poly([*m, *[m[i] + n * w[i] * g for i in range(8, -1, -1)]], col * k)
        c.line(m[0], m[-2], 2.6, col * ([1.25, 1.3, 1.2] if rust else [2.0, 1.75, 1.6]))
    def twig(q, a, n, step, w):
        q = np.asarray(q, float)
        for k in range(n): p = q + step * np.array([np.cos(a), np.sin(a)]); c.line(q, p, w * (1 - .4 * k / n), X.STEM * 1.1); q = p; a += r.normal(0, .12)
        T_.append((q, a))
    twig((0, 240), 0, 7, 46, 8); [twig((x, 240 + r.uniform(-6, 6)), g * r.uniform(.55, 1.05), 4, r.uniform(30, 44), 6) for x, g in ((60, 1), (95, -1), (165, 1), (205, -1), (270, 1), (290, -1))]
    B = [(q + 9 * np.array([np.cos(b), np.sin(b)]), b, r.uniform(78, 122) * (1 - .10 * abs(k - 4) / 4), k) for q, a in T_ for k in range(9) for b in [a + (k - 4) * .52 + r.normal(0, .14)]]
    for p, b, L, k in sorted(B, key=lambda q: -abs(q[3] - 4) + r.uniform(0, 2)):
        e = p + L * np.array([np.cos(b), np.sin(b)])
        if not (22 < e[1] < 458 and 4 < e[0] < 490): continue
        rust = r.random() < .16; blade(p, b, L, L * r.uniform(.38, .47), r.uniform(.8, 1.15) * np.array([2.05, .95, .66]) if rust else r.uniform(.60, 1.30) * np.array([.98, 1, .95]), rust)
    return c.out()

G0 = ground(*AT); G = SCAN['ground']
def floor(x, y):
    """Height of the ground from the trunk's foot, between the metre points of the laser"""
    a, b = np.asarray(x) + AT[0] + 860, np.asarray(y) + AT[1] - 360; i, j = np.floor(b).astype(int), np.floor(a).astype(int); u, v = a - j, b - i; return (G[i, j] * (1 - u) + G[i, j + 1] * u) * (1 - v) + (G[i + 1, j] * (1 - u) + G[i + 1, j + 1] * u) * v - G0
def surface():
    p = height(*AT, 20); p = p[(p[:, 2] > 4) & (p[:, 2] < 16.5)]
    def H(x, y): w = np.exp(-((np.atleast_1d(x)[:, None] - p[:, 0]) ** 2 + (np.atleast_1d(y)[:, None] - p[:, 1]) ** 2) / 5); m = (w * p[:, 2]).sum(1) / (w.sum(1) + 1e-9); u = w * (p[:, 2] > m[:, None]); return np.clip((u * p[:, 2]).sum(1) / np.maximum(u.sum(1), 1e-9), 8.5, 15.5)
    return H
def clouds(rng, n, k=1.):
    """Clouds of leaves on the crown's surface, its sides coming down to 4 or 5 m, thin inside. Centres, radii"""
    H = surface(); a, q = trees.spiral(rng, n); m = MID + np.stack([np.cos(a) * SPREAD[0], np.sin(a) * SPREAD[1]], 1) * (q * (1 + .09 * np.sin(3 * a + 1)))[:, None]; s = rng.uniform(1.25, 2.0, n) * k; t = H(*m.T) - .7 * s - np.maximum(0, q - .72) * 6.; c = np.c_[m, t]
    b = np.arange(n // 2) * 2 * tau / n + rng.normal(0, .08, n // 2); e = MID + np.stack([np.cos(b) * SPREAD[0], np.sin(b) * SPREAD[1]], 1) * rng.uniform(.80, .99, (len(b), 1)); c = np.r_[c, np.c_[e, rng.uniform(4.9, 8.4, len(b))]]; s = np.r_[s, rng.uniform(1.1, 1.7, len(b)) * k]
    L = np.array(LIMBS); a = np.radians(L[:, 0]); c = np.r_[c, np.c_[np.cos(a) * L[:, 1], np.sin(a) * L[:, 1], L[:, 2] + .5]]; s = np.r_[s, np.full(len(L), 1.5 * k)]; return c, np.c_[s, s, s * .72]

def stems(rng):
    """Ten stems grown together, eight of them end in a limb. Points and radii"""
    out = []; full = [*LIMBS, None, None]
    for i, L in enumerate(full):
        a = math.radians(-70 + 36 * i); ph = rng.uniform(0, 6, 4); h, r0 = (L[3], L[4]) if L else (3.3, .36); P, R = [], []; b1 = math.radians(L[0]) if L else a
        for z in np.r_[-.3, 0, .3, np.arange(.8, h, .6)]: q = .80 + .16 * math.exp(-max(z, 0) / .5) - .07 * min(z, 2) + .04 * math.sin(2 * z + ph[0]); b = a + (b1 - a) * .25 * max(z, 0) / h; P.append((q * math.cos(b), q * math.sin(b), z)); R.append(r0 * (.98 + .30 * math.exp(-max(z, 0) / .5)))
        if not L: P += [(P[-1][0] * .7, P[-1][1] * .7, h + .5), (P[-1][0] * .35, P[-1][1] * .35, h + 1.)]; R += [.28, .12]; out.append((np.array(P), np.array(R))); continue
        P = np.array(P); p0 = P[-1]; end = np.array([L[1] * math.cos(b1), L[1] * math.sin(b1), L[2]]); s = np.arange(1, round(np.linalg.norm(end - p0) / .55) + 1) / round(np.linalg.norm(end - p0) / .55); rise = (end[2] - p0[2]) / L[1]; c1 = p0 + [0, 0, .9 if rise < .5 else 1.6]; q = ((1 - s) ** 2)[:, None] * p0 + (2 * s * (1 - s))[:, None] * (c1 * .75 + (p0 + end) / 2 * .25) + (s ** 2)[:, None] * end      # up out of the trunk, then over
        side = unit(np.cross(end - p0, Z)); k = np.minimum(1, s * 3) * L[1]; q = q + (k * (.045 * np.sin(7 * s + ph[1]) + .02 * np.sin(15 * s + ph[2])))[:, None] * side + (k * .032 * np.sin(8.5 * s + ph[3]))[:, None] * Z; P = np.r_[P, q]; R = np.r_[R, np.maximum(r0 * (1.0 - .84 * s ** .85) * (1 + .07 * np.sin(11 * s + ph[0])), .05)]
        for _ in range(2): P[3:-1] = .5 * P[3:-1] + .25 * (P[2:-2] + P[4:])
        out.append((P, R))
    return out
def wall(xy, h, w):
    """A buttress root as a wall over the ground: round top, wider at the foot, both ends closed. xy: its line, h: height over the ground, w: half width at each point"""
    xy = np.asarray(xy); d = unit(np.gradient(xy, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1); prof = np.array([(-2.1, -.3), (-1.35, .16), (-.86, .56), (-.44, .88), (0, 1), (.44, .88), (.86, .56), (1.35, .16), (2.1, -.3)]); off = prof[:, 0][None] * w[:, None]; zz = np.where(prof[:, 1] < 0, -.25, prof[:, 1] * h[:, None]); P = np.dstack([xy[:, None, 0] + n[:, None, 0] * off, xy[:, None, 1] + n[:, None, 1] * off, zz + floor(*xy.T)[:, None]])
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 4], axis=0), axis=1))] / 1.8; uv = np.dstack(np.broadcast_arrays(u[:, None], np.linspace(0, max(.3, (2 * h.max() + w.max()) / 1.8), 9)[None])); f = lambda a: np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], 2).reshape(-1, 4, a.shape[-1]); tri = lambda a: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]]); return tri(f(P)), tri(f(uv))
def roots(rng=None):
    """Sixteen buttresses that come down from the stems, wind over the ground and fork (photos 157, 167). Triangles, and for solid() where they stand higher than a step: x, y, height"""
    rng = np.random.default_rng(16); W, line = [], []
    for i in range(16):
        a = i * tau / 16 + rng.normal(0, .10); far = rng.uniform(4.6, 8.2); ph = rng.uniform(0, 6, 3); r = np.r_[.45, .7, .95, 1.2, 1.5, np.arange(1.9, far - .5, .42), far - .45, far - .18, far - .04, far]; bend = lambda q, p: .25 * np.sin(1.05 * q + p[0]) * np.minimum(1, (q - .4) / 1.6) + .12 * np.sin(2.3 * q + p[1]) * np.minimum(1, (q - .4) / 2)
        tall = rng.uniform(.45, 1.15); hh = lambda q, p: tall * (.60 * np.exp(-np.maximum(q - 1, 0) / 3.4) + 2.1 * np.exp(-np.maximum(q - .6, 0) / .46)) * (1 + .14 * np.sin(2.2 * q + p[2])); end = lambda q, f: np.clip((f - q) / 2.4, 0, 1) ** .62; th = a + bend(r, ph); xy = np.c_[r * np.cos(th), r * np.sin(th)]; h = hh(r, ph) * end(r, far) + .02; w = (.12 + .17 * np.exp(-(r - .5) / 1.3)) * (.12 + .88 * end(r, far)); W.append(wall(xy, h, w)); line.append(np.c_[xy, h])
        for g in ((-1, 1) if i % 3 == 0 else (rng.choice((-1, 1)),)):               # forks
            j = int(rng.integers(5, 8)); q0 = r[j]; f2 = min(8.2, q0 + rng.uniform(2.2, 4.4)); q = np.r_[np.arange(q0 - .2, f2 - .5, .45), f2 - .4, f2 - .16, f2 - .04, f2]; pp = rng.uniform(0, 6, 3); t2 = np.interp(q, r, th) + g * .50 * (1 - np.exp(-(q - q0 + .2) / 1.3)) + .09 * np.sin(1.7 * q + pp[0]) * np.minimum(1, q - q0 + .2); go = np.minimum(1, .35 + (q - q0 + .2) / .7); xy = np.c_[q * np.cos(t2), q * np.sin(t2)]; h2 = hh(q, ph) * .80 * end(q, f2) * go + .015; W.append(wall(xy, h2, (.10 + .04 * np.exp(-(q - q0))) * (.12 + .88 * end(q, f2)) * go)); line.append(np.c_[xy, h2])
    P, uv = (np.concatenate(k) for k in zip(*W)); q = P.reshape(-1, 3); zf = q[:, 2] - floor(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); shade = (.42 + .58 * np.clip(zf / np.interp(r, (1, 2.5, 6), (.9, .42, .22)), 0, 1)) * (1 + .20 * noise(q, 1.8, 2) + .10 * noise(q, 7., 3)); c = rel(BARK)[None] * np.array([.94, .93, .90]) * shade[:, None]; line = np.concatenate(line); return solid('trees_nettle', P, uv, np.clip(c, 0, 1).reshape(P.shape), 70), line[(line[:, 2] > .3) & (np.hypot(line[:, 0], line[:, 1]) > 1.5)]
def pillars(S):
    """Where on two limbs the air roots hang that have reached the ground"""
    return [P[np.argmin(abs(np.hypot(P[:, 0], P[:, 1]) - s) + 9 * (P[:, 2] < 2.6))] for k, s in ((2, 2.3), (1, 3.3)) for P in [S[k][0]]]
def solids(at, z):
    """Posts a visitor bumps into beyond the trunk: high roots and the two pillars. at, z: where the page puts the tree"""
    return [dict(x=at[0] + x, y=at[1] + y, r=r, z0=z + float(floor(x, y)) - .3, z1=z + float(floor(x, y)) + h) for x, y, h, r in [*[(*q, .16) for q in roots()[1]], *[(p[0], p[1], 3., .22) for p in pillars(stems(np.random.default_rng(1859)))]]]
def near():
    rng = np.random.default_rng(1859); M = trees.Wood(); S = stems(rng); bones = []
    def bough(P, R, sides, tile=1.8, lump=0., col=1., keep=9): M.tint = rel(BARK * col, rng.uniform(.93, 1.06)); ph = rng.uniform(0, 6, 3); P, R = T.spline(np.asarray(P), np.asarray(R), keep, 3); c = tau * R.max() / tile; T.tube(M, P, R, sides, tile, max(1, round(c)) if sides > 6 else max(.1, c), 0, rng.random(), (lambda th, d: 1 + lump * (np.sin(2 * th + ph[0] + .8 * d) + .6 * np.sin(3 * th + ph[1] - 1.1 * d))) if lump else None)
    bough([(0, 0, -.3), (0, 0, 1.5), (0, 0, 3.), (.05, 0, 3.9)], [.80, .74, .62, .2], 10, col=.55)
    for P, R in S: bough(P, R, 13, lump=.055); bones.append(P[P[:, 2] > 3.2] if len(P) > 12 else P[:0])
    c, r = clouds(rng, 46); W = np.concatenate(bones); thick = np.concatenate([R[P[:, 2] > 3.2] if len(P) > 12 else R[:0] for P, R in S])
    for i in np.argsort(np.linalg.norm(c[:, None] - W[None], axis=2).min(1)):       # one bough to each cloud of leaves, from the nearest wood that is lower
        d = np.linalg.norm(W - c[i], axis=1) + 1.6 * np.maximum(0, W[:, 2] - c[i, 2] + .4); j = d.argmin(); B = np.r_[[W[j]], trees.crook(rng, W[j], c[i], rng.uniform(-.05, .10), .055, .6)]; r0 = min(.62 * thick[j], .05 + .022 * d[j]); R = np.linspace(r0, .022, len(B)); bough(B, R, 6 if r0 > .1 else 4, keep=11); W, thick = np.r_[W, B[1:]], np.r_[thick, R[1:]]
        for _ in range(3): e = c[i] + unit(rng.normal(0, 1, 3) * [1, 1, .6]) * r[i] * .8; t = np.r_[[B[-2]], trees.crook(rng, B[-2], e, 0, .07, .6)]; T.tube(M, t, np.linspace(.02, .008, len(t)), 3, 1.8, .1, 0, rng.random()); W, thick = np.r_[W, t[1:]], np.r_[thick, np.full(len(t) - 1, .012)]
    # air roots: two bundles that have reached the ground, vines on the trunk, tufts that hang from the limbs (photos 157, 167)
    def rope(p, z1, r0, wob, sides=5, tip=1.): n = max(4, round((p[2] - z1) / .42)); t = np.linspace(0, 1, n + 1); ph = rng.uniform(0, 6, 2); q = np.c_[p[0] + wob * np.sin(5 * t + ph[0]) * t ** .5, p[1] + wob * np.sin(6 * t + ph[1]) * t ** .5, p[2] + (z1 - p[2]) * t]; bough(q, r0 * (1 - (1 - tip) * t), sides, col=.88, keep=14)
    for p in pillars(S):
        for a in range(5): e = rng.normal(0, .10, 2); rope(p + [*e, 0], floor(*(p[:2] + e)) - .1, rng.uniform(.035, .085), .13)
    for a in range(9):
        b = rng.uniform(0, tau); z = np.linspace(rng.uniform(2.6, 3.6), 0, 9); w = b + .30 * np.sin(1.5 * z + rng.uniform(0, 6)); q = 1.09 + .24 * np.exp(-z / .5) - .06 * np.minimum(z, 2); bough(np.c_[q * np.cos(w), q * np.sin(w), z], np.full(9, rng.uniform(.035, .075)), 5, col=.95, keep=14)
    for k, s in ((2, 1.7), (2, 4.6), (4, 3.2), (0, 3.0), (7, 2.6), (1, 5.2), (5, 3.4)):
        P, R = S[k]; j = int(np.argmin(abs(np.hypot(P[:, 0], P[:, 1]) - s) + 9 * (P[:, 2] < 2.6))); L_ = rng.uniform(1., 1.9)
        for a in range(6): e = rng.normal(0, .075, 2); rope(P[j] + [*e, 0], max(1.9, P[j, 2] - L_ * rng.uniform(.6, 1.05)), rng.uniform(.012, .028), .05, 3, .3)
    def shade(v, n):
        """Darker where stems meet"""
        out = np.ones(len(v)); i = np.flatnonzero((v[:, 2] < 4.4) & (np.hypot(v[:, 0], v[:, 1]) < 1.9)); p = v[i] + n[i] * .10; d = np.full(len(i), 9.)
        for P, R in S:
            for a, b, ra, rb in zip(P[:14], P[1:14], R, R[1:]): t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - ra - t * (rb - ra))
        out[i] = .34 + .66 * np.clip((d + .02) / .11, 0, 1) ** .8; return out
    Q = Quads(); trees.crown(Q, rng, (c, r), 7., 9900, .92, LEAF, W, 6.5, up=.25, radial=.40, inside=.12, gaps=.12, holes=1.6, droop=.15, dry=.02, shade=.3, snap=.6, grow=1.1); k = np.linspace(0, tau, 25); q = np.array([0, 1.2, 2.2, 3.4, 4.6]); X, Y = np.outer(q, np.cos(k)), np.outer(q, np.sin(k)); P = np.dstack([X, Y, floor(X, Y) + (.30 * np.exp(-(q / 1.9) ** 2) - .05 * (q > 4))[:, None]]); f = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3); t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    return dict(wood=join([wood(M, 'trees_nettle', 70., shade), roots()[0]]), leaves=[leaves(Q, 'trees_leaf_fig')], earth=[solid('soil', t, t[..., :2] / 1.5, np.broadcast_to([.95, .86, .74], t.shape), 60)])
def far():
    rng = np.random.default_rng(7); Q = Quads(); Q.lift = .3; bark = rel(BARK); Q.trunk([(0, 0, -.3), (0, 0, .7), (0, 0, 2.6)], [1.75, 1.18, 1.10], 7, bark, step=9)
    for L in LIMBS: a = math.radians(L[0]); d = np.array([math.cos(a), math.sin(a), 0]); Q.trunk([d * .6 + Z * (L[3] - .9), d * L[1] * .45 + Z * (L[3] + (L[2] - L[3]) * .55), d * L[1] + Z * L[2]], [L[4], L[4] * .7, .08], 3, bark, step=9)
    c, r = clouds(rng, 30, 1.25); trees.mid_crown(Q, rng, (c, r), 360, 2.8, np.array(LEAF) * 1.05, 6.5, stand=.3, inside=.08); return dict(far=[leaves(Q, 'trees_leaf_fig')])
def main():
    if 'tex' in sys.argv or not (TEX / 'trees_fig_leaf.webp').exists(): sheet('fig', ficus, 'nettle', 5)
    P = near(); n = save('fig', P, [(f'fig_{k}', k, (0, 0, 0), 0) for k in P]); m = save('fig_far', far(), [('fig_far', 'far', (0, 0, 0), 0)]); v = P['leaves'][0]['v']; print('crown', v.min(0).round(1), v.max(0).round(1)); assert n <= 45000 and m <= 800, (n, m)
if __name__ == '__main__': shot(['fig'], VIEWS, (0, 0), 0, floor) if cedar.bpy and '--shot' in sys.argv else main()
