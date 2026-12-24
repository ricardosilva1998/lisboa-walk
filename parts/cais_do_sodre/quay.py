# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The river side's stone work: courses and coping of the dry dock, the small dock's railing, outlet arch and planted rafts (photo p701), and east of the river steps rock armour, a low pale wall and a paved edge (p731, p741)."""
from base import *
import ground, tiles
R = np.random.default_rng(741)
G = ground.G; FLAT_ = G['T0'].astype(float); SANDY = G['K0'] == ground.KINDS.index('sand')
def slab(m, a, b, n, w0, w1, za, zb, deep, tint, mat='stone'):
    """A stone from a to b, from w0 to w1 across (towards n), its top at za / zb, deep downwards."""
    q = [a + n * w0, b + n * w0, b + n * w1, a + n * w1]; top = (za, zb, zb, za); v = [(*p, h - deep) for p, h in zip(q, top)] + [(*p, h) for p, h in zip(q, top)]
    f = [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; flip = np.cross(q[1] - q[0], q[3] - q[0]) < 0; m.add(v, [r[::-1] for r in f] if flip else f, mat, tint=tint)
def run_(pts, size):
    """Cut a line of rows (x, y, ...) into pieces of about size."""
    for a, b in zip(pts, pts[1:]):
        k = max(1, round(float(np.hypot(*(b - a)[:2])) / size))
        for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k
def dock(m):
    p, z, inward, floor_, rings = ground.dock_rings(); P = np.c_[p, z, inward, floor_(p)]      # x, y, rim, inward x, y, floor
    for a, b in run_(np.concatenate([P[:-1:L(1, 6)], P[-1:]]), L(1.5, 99)):                                                     # coping round the rim, one stone each
        d = b[:2] - a[:2]; d /= np.hypot(*d); n = np.array((-d[1], d[0])); g = .012 if not FAR else 0
        slab(m, a[:2] + d * g, b[:2] - d * g, n, -.50, .12, a[2] + .09, b[2] + .09, .28, tuple(np.array((.92, .89, .81)) * R.uniform(.9, 1.06)))
    a, b = p[-1], p[0]; d = b - a; l = np.hypot(*d); d /= l; n = np.array((-d[1], d[0]))      # stone sill across the head of the ramp: the grass ends at it
    n = -n if n @ (p.mean(0) - a) > 0 else n; k = round(l / L(1.2, 9))
    for i in range(k):
        q, e = a + d * l * i / k, a + d * l * (i + 1) / k; h = tiles.heights(FLAT_, [q + n * .2, e + n * .2]); h = np.where(np.isfinite(h), h, -6.5)
        slab(m, q + d * .012, e - d * .012, n, -.15, 1.5, h[0] + .025, h[1] + .025, .5, tuple(np.array((.82, .80, .73)) * R.uniform(.9, 1.06)))
    if FAR: return
    for d_, top, bottom in ((0, 9, -7.25), (1.1, -7.25, -8.0), (2.1, -8.0, -9.)):      # coursed stone on the three walls
        for a, b in run_(P, 1.15):
            qa, qb = a[:2] + a[3:5] * d_, b[:2] + b[3:5] * d_; d = qb - qa; l = np.hypot(*d)
            if l < .1: continue
            d /= l; n = np.array((-d[1], d[0])); ta, tb = (max(min(top, c[2]), c[5]) for c in (a, b)); lo = max(bottom, min(a[5], b[5])); hi = max(ta, tb); course = 0
            while hi - course * .38 > lo + .08:
                z1 = hi - course * .38; z0 = max(lo, z1 - .365); s = (course % 2) * .5 * l
                for u0, u1 in ((0, s), (s, l)):
                    if u1 - u0 > .1:
                        za, zb = (min(z1, ta + (tb - ta) * u / l) for u in (u0, u1))
                        if min(za, zb) - z0 > .05: m.add([(*(qa + d * u + n * .05), h) for u, h in ((u0 + .012, z0), (u1 - .012, z0), (u1 - .012, zb), (u0 + .012, za))], [[0, 1, 2, 3]], 'stone', tint=tuple(np.array((.74, .70, .60)) * R.uniform(.72, 1.12) * (1 if z0 > -8.3 else .72)))
                course += 1
RING = np.array([(-179.3, -805.4), (-123.8, -805.4), (-123.8, -759.9), (-130.3, -759.9), (-130.3, -756.), (-172.3, -756.), (-172.3, -759.2), (-178., -759.2)])      # the small dock's water (ground.water)
def basin(m):
    c = RING.mean(0)
    for a, b in [] if FAR else zip(RING[1:-1], RING[2:]):                                        # south side to north-west corner; the slip is on the west
        d = b - a; l = np.hypot(*d); d /= l; out = np.array((d[1], -d[0])); out = out if out @ ((a + b) / 2 - c) > 0 else -out; k = max(1, round(l / 1.8)); pts = [a + d * l * i / k + out * .35 for i in range(k + 1)]; h = tiles.heights(FLAT_, [q + out * .15 for q in pts]); h = np.where(np.isfinite(h), h, -6.6)
        line = [np.array((*q, z)) for q, z in zip(pts, h)]
        for up, r in ((1.05, .028), (.15, .018)): tube(m, [q + (0, 0, up) for q in line], r, 'iron', L(5, 3))
        if FAR: continue
        for q in line: tube(m, [q - (0, 0, .1), q + (0, 0, 1.12)], .03, 'iron', 5)
        for q, e in zip(line, line[1:]): [tube(m, [q + (e - q) * t + (0, 0, .15), q + (e - q) * t + (0, 0, 1.05)], .009, 'iron', 3) for t in np.arange(1, 12) / 12]
    x, y, z, r = -166., -756.02, -8.82, 1.25                                       # outlet in the north wall
    ang = np.linspace(0, math.pi, L(13, 3)); m.add([(x + r * math.cos(t), y - .06, z - .02 + r * .8 * math.sin(t)) for t in ang[::-1]], [list(range(len(ang)))], 'room')
    for t0, t1 in zip(ang, ang[1:]):
        v = [(x + q * math.cos(t), y - o, z - .02 + q * .8 * math.sin(t)) for o in (.0, .18) for q, t in ((r, t0), (r + .42, t0), (r + .42, t1 - .012), (r, t1 - .012))]; m.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]], 'stone', tint=(.80, .77, .68))
    rafts(m)
RAFTS = ((12, 3.3, 9.), (13.7, 5.6, 6.), (16, 1.0, 7.), (15.5, -1.6, 7.), (17.5, -4.2, 6.), (19, -6.8, 7.), (22, -9.0, 7.), (23.5, -11.4, 7.), (25.5, -13.8, 7.), (27.5, -16.2, 7.), (29, -18.7, 7.), (30, -21.2, 6.), (48, -9, 5.), (48.5, -5, 6.), (48.5, -1, 6.), (48, 3, 6.), (47, 7, 6.), (45.5, 11, 6.), (44, 15, 7.), (43, 19, 7.), (42, 23, 7.))      # photo p701 laid flat from cam 'rafts': metres ahead, to the right, length
def rafts(m):
    """Pale floating boards under a low matted growth; side by side, each a little askew (photo p701)."""
    r_ = np.random.default_rng(701); f = np.array((.766, .643)); tints = np.array(((3.6, 1.75, 2.1), (3.0, 1.75, 1.7), (1.5, 1.25, 1.0), (2.9, 1.15, 1.5)))
    for d, side, ln in RAFTS:
        o = np.array((-177., -801.)) + f * d + np.array((f[1], -f[0])) * side; w = math.radians(42 + r_.uniform(-9, 9)); u, v_ = np.array((math.sin(w), math.cos(w))), np.array((math.cos(w), -math.sin(w))); a, b = o - u * ln / 2, o + u * ln / 2
        assert all(-178 < p[0] < -124.2 and -805 < p[1] < -756.4 for p in (a, b)), (d, side, a, b)      # inside the water
        slab(m, a, b, v_, -.62, .62, -8.74, -8.74, .12, (.80, .77, .68)); at = lambda s, t, h: (*(o + u * s + v_ * t), -8.74 + h)
        if FAR: m.add([at(s * ln / 2, t, .01) for s, t in ((-1, -.5), (1, -.5), (1, .5), (-1, .5))], [[0, 3, 2, 1]], 'grass', tint=(1.6, 1.2, .9)); continue
        n = round(ln / .5); S, T_ = np.linspace(-ln / 2 + .12, ln / 2 - r_.uniform(.1, .9), n + 1), np.array((-.6, -.3, 0, .3, .6)); grow = .5 + .5 * np.sin(S * r_.uniform(1., 1.8) + r_.uniform(0, 6)); kind = lambda k: tints[(int(r_.integers(4)) if r_.random() < .35 else int(k * 1.99))] * r_.uniform(.6, 1.15)
        H = np.array([[(.03 if abs(t) > .5 or i in (0, n) else .04 + .17 * grow[i] * r_.uniform(.1, 1.5)) for t in T_] for i in range(n + 1)])
        V = [at(s + r_.uniform(-.13, .13), t + r_.uniform(-.1, .06) * np.sign(t), H[i, j]) for i, s in enumerate(S) for j, t in enumerate(T_)]
        m.add(V, [q for i in range(n) for j in range(4) for k in [5 * i + j] for q in ((k, k + 5, k + 6), (k, k + 6, k + 1))], 'grass', tint=[tuple(kind(grow[i]) * (.75 if H[i, j] < .05 else 1)) for i in range(n + 1) for j in range(5)])
        for _ in range(int(ln * (84 if d < 35 else 26))):      # stalks out of the mat, leaning every way
            i = int(r_.integers(n + 1)); c = o + u * (S[i] + r_.uniform(-.25, .25)) + v_ * r_.uniform(-.6, .6); g = r_.uniform(0, math.tau); e = np.array((math.cos(g), math.sin(g))) * (.018 if d < 35 else .035); h = (.10 + .26 * grow[i]) * r_.uniform(.5, 1.25); lean = r_.normal(0, .55, 2) * h
            m.add([(*(c - e), -8.72), (*(c + e), -8.72), (*(c + lean), -8.72 + h)], [[0, 1, 2]], 'grass', tint=tuple(kind(grow[i]) * r_.uniform(.7, 1.5)))
EDGE = np.array([(-179.5, -819.3), (-145, -819.3), (-130, -820.3), (-115, -821.2), (-85, -821.6), (-72, -823)])      # head of the quay above the beach (plan.SAND)
WALLS = []
def stone_shape():
    g = (1 + 5 ** .5) / 2; V = np.array([v for s in (-1, 1) for t in (-g, g) for v in ((0, s, t), (s, t, 0), (t, 0, s))], float) / math.hypot(1, g)
    F = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if all(np.linalg.norm(V[p] - V[q]) < 1.1 for p, q in ((i, j), (j, k), (i, k)))]
    F = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ V[list(f)].sum(0) > 0 else f[::-1] for f in F]; assert len(F) == 20; return V, [f for f in F if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[2] > -.4]      # nobody sees the undersides
def toe(m):
    """Rocks along the foot of the river steps, at the water (-10), photo p731."""
    if FAR: return
    V, F = stone_shape()
    for x in np.arange(-429.5, -180, .62):
        size = R.uniform(.35, .8); q = V * R.uniform(.65, 1.3, (12, 1)) * (size * 1.2, size, size * .7) + (x + R.uniform(-.2, .2), R.uniform(-840.2, -838.0), -9.82 + R.uniform(-.14, .18))
        m.add(q.tolist(), [list(f) for f in F], 'stone', tint=tuple(np.array((.36, .33, .26)) * R.uniform(.5, 1.1)))
def shore(m):
    sand = FLAT_[SANDY]; land = FLAT_[~SANDY]
    for a, b in run_(EDGE, L(1.6, 99)):
        H = tiles.heights(land, [p + (0, o) for p in (a, b) for o in (.55, 1.0, 1.45)]).reshape(2, 3)
        if not np.isfinite(H).any(1).all(): continue
        h = np.nanmax(H, 1)
        d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0]))
        slab(m, a + d * .008, b - d * .008, n, .10, .62, h[0] + .46, h[1] + .46, .55, tuple(np.array((.95, .92, .84)) * R.uniform(.93, 1.04)))        # low pale wall
        slab(m, a + d * .008, b - d * .008, n, .62, 1.45, h[0] + .025, h[1] + .025, .12, tuple(np.array((.80, .78, .71)) * R.uniform(.9, 1.06)))        # paved edge
    pts, offs = [], []
    for a, b in run_(EDGE, .62):
        for off in (.3, .85, 1.4, 1.95, 2.55, 3.1):
            if R.random() < (.94 if off < 2.6 else .5): pts.append(a + (R.uniform(-.25, .25), -off + R.uniform(-.25, .25))); offs.append(off)
    pts, offs = pts[::L(1, 30)], offs[::L(1, 30)]; h = tiles.heights(sand, pts); top = tiles.heights(land, [(x, np.interp(x, *EDGE.T) + .55) for x, _ in pts]); h = np.maximum(h, np.where(np.isfinite(top), top, -9) - .15 - np.array(offs) * .55)
    V, F = stone_shape()
    for p, z in zip(pts, h):
        if not np.isfinite(z): continue
        size = R.uniform(.28, .62) * L(1, 1.7); w = R.uniform(0, math.tau); M = np.array(((math.cos(w), -math.sin(w), 0), (math.sin(w), math.cos(w), 0), (0, 0, 1)))
        q = (V * R.uniform(.65, 1.3, (12, 1)) * (size * R.uniform(.9, 1.4), size, size * R.uniform(.55, .8))) @ M.T + (p[0], p[1], z + size * .22)
        m.add(q.tolist(), [list(f) for f in F], 'stone', tint=tuple(np.array((.50, .46, .38)) * R.uniform(.55, 1.15) * (.55 if z < -9.6 else 1)))
    for a, b in zip(EDGE, EDGE[1:]): WALLS.append((float(b[0]), float(b[1] - 3.2), float(a[0]), float(a[1] - 3.2), -10.6, -7.6))      # nobody walks into the armour; free side to the river
def pieces(b):
    WALLS.clear()
    b.piece('quay_dock', dock, cell=3., lightmap=False); b.piece('quay_basin', basin, cell=0, weather=False, lightmap=False); b.piece('quay_shore', shore, cell=0, weather=False, lightmap=False); b.piece('quay_toe', toe, cell=0, weather=False, lightmap=False)
