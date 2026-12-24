# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The river side's stone work: courses and coping of the dry dock, the small dock's railing, outlet arch and planted rafts (photo p701), and east of the river steps rock armour, a low pale wall and a paved edge (p731, p741)."""
from base import *
import shapely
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
    for a, b in [] if FAR else [*zip(RING[1:-1], RING[2:]), (RING[-1], RING[-1] + (RING[0] - RING[-1]) * .97)]:                                        # east side to north-west corner, then the whole west side, along the steps too (photo p737)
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
    for i in range(12): box(m, -172.3 + i * .35, -171.94 + i * .35, -757.15, -755.95, -9.2, -6.72 - i * .18, 'stone', back=True, tint=tuple(np.array((.72, .69, .60)) * R.uniform(.85, 1.08) * (1 if i < 9 else .6)))      # stair down to the water in the corner (photo p737)
    for i in range(12): box(m, -130.65 - i * .35, -130.29 - i * .35, -759.5, -758.3, -9.2, -7.05 - i * .16, 'stone', back=True, tint=tuple(np.array((.72, .69, .60)) * R.uniform(.85, 1.08) * (1 if i < 9 else .6)))      # and one in the other corner (photo p728)
    rafts(m)
LINE, SOUTH, FOOT, NORTH, HEAD = -190.6, -802.3, -798.2, -757., -753.8      # as in seam.py, sunk()
FENCE = (-773., -800., 1.35)      # first y, last y, step: the north end laid out by eye from photo p737
def edge(m):
    """West of the small dock the square ends at an upright pale wall, 0.2 to 1.4 m high (laser), with dark steel panels as high as a man on its edge; the walk beside the water lies below, with steps down from the road (photo p737; the steps are worked out from the laser's steep 4 m there)."""
    ys = np.array([HEAD, NORTH, *range(-758, -797, -2), FOOT, SOUTH]); ys = ys if FAR else np.sort(np.r_[ys, (ys[1:] + ys[:-1]) / 2])[::-1]; hi, lo = (tiles.heights(FLAT_, [(LINE + s * .02, max(y, SOUTH + .01)) for y in ys]) for s in (-1, 1)); assert np.isfinite(hi + lo).all() and (hi > lo - .02).all(), (hi - lo).round(2); n = np.array((-1., 0.))      # at the ground's own cuts, so no cobble comes through the coping
    for a, b, ha, hb, la, lb in zip(ys, ys[1:], hi, hi[1:], lo, lo[1:]):
        if max(ha - la, hb - lb) < .02: continue
        m.add([(LINE, b, lb - .2), (LINE, a, la - .2), (LINE, a, ha), (LINE, b, hb)], [[0, 1, 2, 3]], 'concrete', tint=(.86, .85, .80))
        if max(ha - la, hb - lb) > .1: WALLS.extend(((LINE, b, LINE, a, min(la, lb) - .1, max(ha, hb) + 2), (LINE, a, LINE, b, min(la, lb) - .1, max(ha, hb) + 2)))
        if not FAR: slab(m, np.array((LINE, a - .006)), np.array((LINE, b + .006)), n, -.05, .34, ha + .02, hb + .02, .16, tuple(np.array((.88, .86, .79)) * R.uniform(.94, 1.04)))
    if FAR: return
    y0, y1, w = FENCE; ps = np.arange(y0, y1, -w); x = LINE - .14
    for y, z in zip(ps, np.interp(-(ps - w / 2), -ys, hi)): box(m, x - .03, x + .03, y - w + .05, y - .05, z - .1, z + 2.05, 'dark', back=True)
    k = 7; deep = (FOOT - SOUTH) / k; ends = [-178 + (SOUTH + i * deep + 759.2) * 1.3 / 46.2 - .02 for i in range(k + 1)]; X = [np.linspace(LINE + .01, e, 9) for e in ends]; f = tiles.heights(FLAT_, [(x, max(SOUTH + i * deep, SOUTH + .01)) for i in range(k + 1) for x in X[i].clip(LINE + .05, ends[i] - .04)]).reshape(k + 1, 9); assert np.isfinite(f).all()      # a tread as high as the slope at its upper edge: the slope, which the feet use, stays hidden
    for i in range(k):
        for j in range(8): y = SOUTH + i * deep; slab(m, np.array((X[i][j] + .004, y)), np.array((X[i][j + 1] - .004, y)), np.array((0., 1.)), 0, deep + .03, f[i][j] + .01, f[i][j + 1] + .01, .4, tuple(np.array((.84, .82, .75)) * R.uniform(.93, 1.05)))
RAFTS = ((12, 3.3, 9.), (13.7, 5.6, 6.), (16, 1.0, 7.), (15.5, -1.6, 7.), (17.5, -4.2, 6.), (19, -6.8, 7.), (22, -9.0, 7.), (23.5, -11.4, 7.), (25.5, -13.8, 7.), (27.5, -16.2, 7.), (29, -18.7, 7.), (30, -21.2, 6.), (48, -9, 5.), (48.5, -5, 6.), (48.5, -1, 6.), (48, 3, 6.), (47, 7, 6.), (45.5, 11, 6.), (44, 15, 7.), (43, 19, 7.), (42, 23, 7.))      # photo p701 laid flat from cam 'rafts': metres ahead, to the right, length
STRAW = (.50, .43, .27), (.36, .36, .21), (.22, .32, .12), (.44, .33, .22)      # dry, grey-green, a fresh cushion, reddish
def rafts(m):
    """Pale floating boards under a low matted growth; side by side, each a little askew (photo p701)."""
    r_ = np.random.default_rng(701); f = np.array((.766, .643)); tints = np.array(((.56, .46, .34), (.46, .42, .27), (.27, .40, .16), (.50, .38, .27)))      # grey-brown with some fresh green; on 'lichen', for the file holds no tint above 1
    for d, side, ln in RAFTS:
        o = np.array((-177., -801.)) + f * d + np.array((f[1], -f[0])) * side; w = math.radians(42 + r_.uniform(-9, 9)); u, v_ = np.array((math.sin(w), math.cos(w))), np.array((math.cos(w), -math.sin(w))); a, b = o - u * ln / 2, o + u * ln / 2
        assert all(-178 < p[0] < -124.2 and -805 < p[1] < -756.4 for p in (a, b)), (d, side, a, b)      # inside the water
        slab(m, a, b, v_, -.62, .62, -8.74, -8.74, .12, (.80, .77, .68)); at = lambda s, t, h: (*(o + u * s + v_ * t), -8.74 + h)
        if FAR: m.add([at(s * ln / 2, t, .01) for s, t in ((-1, -.5), (1, -.5), (1, .5), (-1, .5))], [[0, 3, 2, 1]], 'lichen', tint=(.50, .46, .30)); continue
        n = round(ln / .5); S, T_ = np.linspace(-ln / 2 + .12, ln / 2 - r_.uniform(.1, .9), n + 1), np.array((-.6, -.3, 0, .3, .6)); grow = .5 + .5 * np.sin(S * r_.uniform(1., 1.8) + r_.uniform(0, 6)); kind = lambda k: tints[(int(r_.integers(4)) if r_.random() < .35 else int(k * 1.99))] * r_.uniform(.6, 1.15)
        H = np.array([[(.03 if abs(t) > .5 or i in (0, n) else .03 + .09 * grow[i] * r_.uniform(.3, 1.3)) for t in T_] for i in range(n + 1)])
        V = [at(s + r_.uniform(-.13, .13), t + r_.uniform(-.1, .06) * np.sign(t), H[i, j]) for i, s in enumerate(S) for j, t in enumerate(T_)]
        m.add(V, [q for i in range(n) for j in range(4) for k in [5 * i + j] for q in ((k, k + 5, k + 6), (k, k + 6, k + 1))], 'lichen', tint=[tuple(kind(grow[i]) * (.75 if H[i, j] < .05 else 1)) for i in range(n + 1) for j in range(5)])
        for _ in range(int(ln * (90 if d < 35 else 34))):      # tufts of thin blades, leaning every way: low, dense and dry (photo p701)
            i = int(r_.integers(n + 1)); c = o + u * (S[i] + r_.uniform(-.25, .25)) + v_ * r_.uniform(-.6, .6); h = (.07 + .13 * grow[i]) * r_.uniform(.6, 1.3); tint = np.array(STRAW[int(r_.integers(4)) if r_.random() < .3 else int(grow[i] * 1.99)]) * r_.uniform(.75, 1.2)
            for _ in range(5): g = r_.uniform(0, math.tau); e = np.array((math.cos(g), math.sin(g))) * (.010 if d < 35 else .018); p = c + r_.normal(0, .05, 2); q = p + r_.normal(0, .6, 2) * h; m.add([(*(p - e), -8.73), (*(p + e), -8.73), (*q, -8.70 + h * r_.uniform(.7, 1.2))], [[0, 1, 2], [0, 2, 1]], 'straw', tint=tuple(np.clip(tint * r_.uniform(.8, 1.2), 0, 1)))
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
POSTS = []
def slope(m):
    """The river steps, instead of ground.py's: planks of weathered concrete, mid grey and not white (photos p731, p732)."""
    S = G['slope']; x, z = S[:, 0], S[:, 2]; z = np.where(np.isfinite(z), z, np.nanmedian(z)); zz = np.interp(x, x[::12], z[::12]); i = np.unique(np.r_[0:len(x):L(2, 21), len(x) - 1]); x, z, zz = x[i], z[i], zz[i]; P = ground.PROFILE      # the last one always: without it the steps ended at x -220 in the light version and for the feet
    at = lambda y, d: [(a, y, (b if y > ground.TOP + .1 else c) if d is None else c + d) for a, b, c in zip(x, z, zz)]; seat = (.80, .79, .75)
    look = [('slabs', (1, 1, 1)), ('stone', seat), ('planed', (.66, .63, .58)), ('stone', seat), ('planed', (.62, .59, .54)), ('planed', (.40, .40, .35)), ('wet', (.26, .30, .20)), ('wet', (.18, .22, .15))]
    for i, (mat, tint) in enumerate(look): strip(m, at(*P[i + 1]), at(*P[i]), mat, tint=tint)
    if FAR: return
    for y, d, w in ((-823.2, 0, .42), (-825.9, -.60, .42)): [ground.box_(m, a + .004, b - .004, y - .03, y + w, c + d - .10, c + d + .02, 'stone', (.84, .83, .79)) for a, b, c in zip(x, x[1:], zz)]      # coping of the two seats
    for y in (-828.9, -832.6): d = np.interp(-y, [825.9, 831.2, 837.0], [.97, 1.66, 2.52]); [ground.box_(m, a + .003, b - .003, y - .13, y + .13, c - d - .1, c - d + .035, 'stone', (.86, .84, .79)) for a, b, c in zip(x, x[1:], zz)]      # pale guide strips
def bin_(m): lathe(m, [(.27, 0), (.27, .82), (.29, .83), (.29, .90), (.24, .97), (.10, 1.0), (0, 1.0)], (0, 0, 0), 'dark', 14)      # black bin beside every light column (photo p763)
YARD = shapely.Polygon([(-262, -762), (-262, -667), (-190, -667), (-190, -745), (-110, -748), (-110, -765)])
def yard(m):
    """The simple city's ground goes on where our outline ends: brown earth in the yard behind the blue and pink fronts and along the small dock. Our paving 3 cm above it, on its own triangles; the feet stay on the simple ground. After a new build of the simple city run make.py again."""
    if FAR: return
    P = __import__('json').loads((HERE / 'place.json').read_text()); gone = shapely.union_all([shapely.Polygon(q) for q in (P['outline'], *P['hide'])]); T, K, *_ = tiles.read((-262, -765, -110, -667)); c = T.mean(1)[:, :2]; w = math.radians(27); EARTH = 12
    for t in T[(K == EARTH) & ~shapely.contains_xy(gone, c[:, 0], c[:, 1])]:
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if abs(n[2]) < 1e-3: continue
        for g in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.Polygon(t[:, :2]).intersection(YARD))):
            q = np.array(g.exterior.coords)[:3, :2]
            if np.cross(q[1] - q[0], q[2] - q[0]) < 0: q = q[::-1]
            z = t[0, 2] - ((q - t[0, :2]) @ n[:2]) / n[2] + .03; m.add(np.c_[q, z].tolist(), [[0, 1, 2]], 'paving', tint=(.95, .95, .95), uv=(np.c_[q[:, 0] * math.cos(w) + q[:, 1] * math.sin(w), q[:, 1] * math.cos(w) - q[:, 0] * math.sin(w)] / 3.).tolist())
def pieces(b):
    WALLS.clear(); POSTS.clear(); at = [] if FAR else [(x + .52, y, z, 0.) for x, y, z, *_ in __import__('json').loads((HERE / 'data/places.json').read_text())['column']]; at and b.copies('bin', bin_, at, weather=False); POSTS.extend((x, y, .29, z - .3, z + 1) for x, y, z, _ in at)
    FAR or b.piece('quay_yard', yard, cell=0, weather=False, lightmap=False); b.piece('quay_dock', dock, cell=3., lightmap=False); b.piece('quay_basin', basin, cell=0, weather=False, lightmap=False); b.piece('quay_edge', edge, cell=0, weather=False, lightmap=False); b.piece('quay_shore', shore, cell=0, weather=False, lightmap=False); b.piece('quay_toe', toe, cell=0, weather=False, lightmap=False)
