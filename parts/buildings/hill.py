# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Far backdrop west of the row: Carmo's roofless apse and arches, its bell tower, the long yellow barracks. World coordinates.
Placed by solving the cameras of photos 298, 123 and 180 and every skyline point together (3 px in all three). Cheap on purpose: never seen closer than 60 m."""
import math, random, numpy as np
from mesh import Mesh, prism
r = random.Random(1389); OLD, PALE_, YEL = (1.0, .98, .95), (1.0, .96, .86), (1.0, .92, .74)

def slab(m, a, b, z0, z1, mat='stone', tint=(1, 1, 1), uv=None):
    """Vertical wall from plan point a to b, front on the right-hand side of a to b reversed (towards +X when b lies north of a)."""
    m.add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [[0, 1, 2, 3]], mat, tint=tint, uv=uv)
def pierced(m, a, b, z0, z1, holes, mat='plaster', tint=(1, 1, 1), deep=.55, frame=None):
    """Wall a-b with real openings [(u, width, z0, z1, head rise, sash)...]: jambs, soffit and sill, then a dark room or a white window behind."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([d[1], -d[0]]); P = lambda s, z, o=0.: (*(a + d * s - n * o), z); s0 = 0; Q = lambda q, t, mt=None: m.add(q, [list(range(len(q)))], mt or mat, tint=t); k = lambda f, t=tint: tuple(c * f for c in t)
    for u, w, h0, h1, rise, sash in sorted(holes):
        c = u * L; R = w / 2; zt = h1 - rise; arch = [(c - R * math.cos(v), zt + rise * math.sin(v)) for v in np.linspace(0, math.pi, 9)]; O = [(c - R, h0)] + arch + [(c + R, h0), (c - R, h0)]
        Q([P(s0, z0), P(c - R, z0), P(c - R, z1), P(s0, z1)], tint); Q([P(c - R, z0), P(c + R, z0), P(c + R, h0), P(c - R, h0)], tint); s0 = c + R
        m.add([P(*q) for q in arch] + [P(q[0], z1) for q in arch], [[i, i + 1, 10 + i, 9 + i] for i in range(8)], mat, tint=tint)
        m.add([P(*q) for q in O] + [P(*q, deep) for q in O], [[i, 12 + i, 13 + i, i + 1] for i in range(11)], mat, tint=[k(.86 if 0 < i < 10 else 1.0) for i in range(12)] + [k(.42)] * 12)      # reveal, darker inwards and under the arch
        if frame: g = .2; G_ = [(c + (x - c) * (R + g) / R, h0 - g if i in (0, 10) else zt + (z - zt) * (rise + g) / rise) for i, (x, z) in enumerate(O[:11])]; m.add([P(*q, -.04) for q in O[:11]] + [P(*q, -.04) for q in G_], [[11 + i, i, i + 1, 12 + i] for i in range(10)], 'matte', tint=frame)
        if not sash: Q([P(*q, deep) for q in O[:11]][::-1], [(.05, .048, .045)] * 2 + [(.012, .012, .014)] * 9, 'matte'); continue
        Q([P(*q, .2) for q in O[:11]][::-1], (.56, .57, .56), 'matte'); H = zt - h0 - .08
        for i in range(2):
            for j in range(3): y0, y1 = c - R + .06 + i * (R - .03), c - .03 + i * (R - .03); q0, q1 = h0 + .08 + j * H / 3, h0 + (j + 1) * H / 3; Q([P(y0, q0, .19), P(y1, q0, .19), P(y1, q1, .19), P(y0, q1, .19)], (.045, .05, .055), 'matte')
    Q([P(s0, z0), P(L, z0), P(L, z1), P(s0, z1)], tint)
def block(m, cx, cy, w, d, z0, z1, mat, tint, yaw=0.0, holes={}, frame=None):
    c, s = math.cos(yaw), math.sin(yaw); p = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])): pierced(m, a, b, z0, z1, holes[i], mat, tint, frame=frame) if i in holes else slab(m, a, b, z0, z1, mat, tint)
    m.add([(*q, z1) for q in p], [[0, 1, 2, 3]], mat, tint=tint); return p
def lancet(m, a, b, u, w, z0, z1, off=.12, tint=(.035, .035, .04), deep=False):
    """Dark pointed window painted just in front of the wall a-b at fraction u."""
    a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([d[1], -d[0]]); c = a + (b - a) * u + n * off; k = [(-w / 2, z0), (w / 2, z0), (w / 2, z1 - w * .9), (w * .28, z1 - w * .3), (0, z1), (-w * .28, z1 - w * .3), (-w / 2, z1 - w * .9)]
    if not deep: return m.add([(*(c + d * t), z) for t, z in k], [list(range(7))], 'matte', tint=tint)
    mid = np.array((.10 * w, (z0 + z1) / 2)); far = [tuple(mid + (np.array(q) - mid) * (.62, .90)) for q in k]      # roofless inside: a splayed jamb round the back wall, which gets light from above
    m.add([(*(c + d * t), z) for t, z in k + far], [[i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i] for i in range(7)], 'matte', tint=[(.20, .185, .165)] * 7 + [(.075, .07, .065)] * 7)
    m.add([(*(c + d * t), z) for t, z in far], [list(range(7))], 'matte', tint=[tuple(v * (.045 + .075 * (z - z0) / (z1 - z0)) for v in (1, .95, .88)) for t, z in far])
def ragged(m, a, b, z0, z1, tint, k=.16):
    """Wall whose top has lost a few courses here and there."""
    a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n = max(2, round(L / .8)); lv = [z1 + (0 if r.random() < .6 else -r.uniform(.2, k * 5)) + r.uniform(-.05, .05) for _ in range(n)]; P = lambda t, z: (*(a + (b - a) * t), z)
    for i, z in enumerate(lv): m.add([P(i / n, z0), P((i + 1) / n, z0), P((i + 1) / n, z), P(i / n, z)], [[0, 1, 2, 3]], 'masonry', tint=[tuple(c * .80 for c in tint)] * 2 + [tuple(c * 1.03 for c in tint)] * 2)
def shade(t, a=.94, b=1.06): k = r.uniform(a, b); return tuple(c * k for c in t)
def apse(m, cx, cy, R, z0, z1, tint=OLD, two=True):
    """Half polygon facing the square, a stepped buttress on every corner, two tiers of lancets."""
    w = np.radians([-105, -65, -23, 19, 61, 103]); p = [(cx + R * math.cos(k), cy + R * math.sin(k)) for k in w]
    for a, b in zip(p, p[1:]):
        t = shade(tint); ragged(m, a, b, z0, z1, t); tiers = [(z1 - 16.5, z1 - 10.4, 1.9), (z1 - 5.5, z1 - 2.4, 1.5)] if two else [(z1 - 9.7, z1 - 2.6, 1.25)]
        for q0, q1, ww in tiers: lancet(m, a, b, .5, ww + .55, q0 - .25, q1 + .4, .05, shade((.40, .38, .35))); lancet(m, a, b, .5, ww, q0, q1, .10, deep=True)
        a, b = np.array(a), np.array(b); n = np.array([(b - a)[1], -(b - a)[0]]) / np.linalg.norm(b - a) * .16
        for zc in ((z1 - 7.1, z1 - .55) if two else (z1 - 1.5, z1 - .4)):
            slab(m, tuple(a + n), tuple(b + n), zc, zc + .28, 'masonry', tuple(c * 1.12 for c in t)); slab(m, tuple(a + n * .5), tuple(b + n * .5), zc - .22, zc, 'masonry', tuple(c * .55 for c in t))
            e = np.linspace(0, 1, 9); q = [a + n * .3 + (b - a) * u for u in e]; dn = [r.uniform(.5, 2.4) for _ in e]; m.add([(*p_, zc - .2) for p_ in q] + [(*p_, zc - .2 - h) for p_, h in zip(q, dn)], [[9 + i, 10 + i, i + 1, i] for i in range(8)], 'masonry', tint=[tuple(c * .62 for c in t)] * 9 + [t] * 9)      # rain dirt running down from the ledge
    for k, a in zip(w, p):
        for d, wd, zt in ((1.5, 1.15, z1 - (6.9 if two else 1.6)), (.95, .95, z1 + r.uniform(-.25, .2))): block(m, a[0] + d * .3 * math.cos(k), a[1] + d * .3 * math.sin(k), d, wd, z0, zt, 'masonry', shade(tint, 1.0, 1.12), k)
def bare_arch(m, x, yc, w, zs, zt, th=.75, deep=.9, point=0.0):
    """One roofless nave arch: clean soffit, broken back. Stands across the view, so the sky shows through."""
    a = np.linspace(0, math.pi, 17); f = lambda R, H: [(yc - R * math.cos(t), zs + H * (math.sin(t) ** (1 - .25 * point)) + point * .55 * max(0, 1 - abs(math.cos(t)) * 2.4)) for t in a]
    lo, up = f(w / 2, zt - zs - th), f(w / 2 + th, zt - zs); up = [(y + r.uniform(-.06, .06), z + r.uniform(-.16, .12)) for y, z in up]
    for i in range(16): prism(m, [lo[i], lo[i + 1], up[i + 1], up[i]], x - deep, x, 'masonry', 0, shade(OLD, .85, 1.1))
    for s in (-1, 1): y = yc + s * (w / 2 + th / 2); prism(m, [(y - th / 2, zs - 14), (y + th / 2, zs - 14), (y + th / 2, zs + r.uniform(0, .4)), (y - th / 2, zs + r.uniform(0, .4))], x - deep, x, 'masonry', 0, shade(OLD))
def santa_justa(m):
    """The iron lift (photos 180, 226, 179): place and heights solved on the camera of photo 180, 3 px; painted blue-grey (photo 226); about 1500 triangles."""
    x, y, W, D = -54.1, -177.0, 5.7, 3.67; I = lambda k=1.0: tuple(c * k for c in (.285, .315, .345)); bx = lambda e, z0, z1, k: block(m, x, y, 2 * (W + e), 2 * (D + e), z0, z1, 'matte', I(k))
    def rail(e, z, x0=None, x1=None, y1=None):
        """Lace railing seen from 100 m away: rails and close uprights."""
        c = [(x + W + e, y - D - e), (x + W + e, y + D + e), (x - W - e, y + D + e)] if x0 is None else [(x0, y1), (x1, y1)]
        for a, b in zip(c, c[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L
            for q0, q1 in ((.98, 1.06), (.72, .76), (.06, .12)): slab(m, tuple(a), tuple(b), z + q0, z + q1, 'matte', I(.9))
            for s in np.arange(0, L, .42): slab(m, tuple(a + d * s), tuple(a + d * (s + .07)), z, z + 1, 'matte', I(.8))
    def posts(z0, z1, e, step, w=.12):
        for a, b in (((x + W + e, y - D - e), (x + W + e, y + D + e)), ((x + W + e, y + D + e), (x - W - e, y + D + e))):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; [slab(m, tuple(a + d * s), tuple(a + d * (s + w)), z0, z1, 'matte', I(.75)) for s in np.linspace(0, L - w, round(L / step) + 1)]
    def lattice(z0, z1, e, bays, h, w=.13, k=.95):
        """Crossed bars in every bay of the two faces the square sees."""
        for (a, b), nb in zip((((x + W + e, y - D - e), (x + W + e, y + D + e)), ((x + W + e, y + D + e), (x - W - e, y + D + e))), bays):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; nz = max(1, round((z1 - z0) / h)); P = lambda s, z: (*(a + d * s), z)
            for i in range(nb):
                for j in range(nz): s0, s1, q0, q1 = L * i / nb, L * (i + 1) / nb - w, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; [m.add([P(p, q0), P(p + w, q0), P(r_ + w, q1), P(r_, q1)], [[0, 1, 2, 3]], 'matte', tint=I(k)) for p, r_ in ((s0, s1), (s1, s0))]
    bx(-.45, 0, 30.6, .30); posts(0, 30.6, -.40, 1.9, .34); lattice(0, 27.4, -.41, (3, 5), 2.2); [bx(-.385, zc, zc + .22, .85) for zc in np.arange(2.4, 23, 2.97)]                                        # shaft: dark core behind corner posts and tracery
    for zc in (27.6, 23.4): bx(-.38, zc, zc + .35, .8)
    for a, b, n in (((x + W - .36, y - D + .36), (x + W - .36, y + D - .36), 4), ((x + W - .36, y + D - .36), (x - W + .36, y + D - .36), 6)): [lancet(m, a, b, (i + .5) / n, .8, 28.1, 30.1, .02, (.012, .014, .016)) for i in range(n)]
    bx(1.35, 30.9, 31.35, .9); bx(.5, 30.4, 30.9, .6); bx(-.9, 31.35, 34.6, .16); lattice(33.7, 34.35, 1.29, (6, 9), .65, .07, .8); posts(31.35, 34.4, 1.3, 1.9); rail(1.35, 31.35)                                                  # gallery under the skirt roof
    e0, e1 = [(x + sx * (W + 1.75), y + sy * (D + 1.75), 34.35) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [(x + sx * (W - .1), y + sy * (D - .1), 35.25) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; m.add(e0 + e1, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'matte', tint=I(1.7)); m.add(e0, [[3, 2, 1, 0]], 'matte', tint=I(.35))
    bx(-.1, 35.2, 35.9, 1.15); bx(.35, 35.85, 36.0, 1.0); rail(.35, 36.0); bx(-.35, 36.0, 39.3, .62); posts(36.0, 39.25, -.30, 1.05, .16); lattice(38.35, 39.25, -.31, (6, 10), .9, .07, 1.1); lattice(36.0, 36.8, -.31, (6, 10), .8, .07, .9)                                                                     # machine room
    for a, b, us in (((x + W - .33, y - D + .33), (x + W - .33, y + D - .33), (.3, .7)), ((x + W - .33, y + D - .33), (x - W + .33, y + D - .33), (.24, .31, .38, .45, .62, .69, .76, .83))):
        for u in us: lancet(m, a, b, u, .52, 36.9, 38.3, .03, (.020, .026, .032)); lancet(m, a, b, u, .40, 38.45, 39.0, .03, (.03, .035, .04))
    bx(.30, 39.25, 39.95, 1.35); rail(.30, 39.95)                                                                                                        # viewing deck
    b0, b1, yb = x - W - 1.3, x - W - 24.0, y + 1.5; slab(m, (b0, yb), (b1, yb), 30.75, 31.45, 'matte', I(1.1)); rail(0, 31.45, b0, b1, yb + .02); [slab(m, (s, yb + .01), (s - .1, yb + .01), 31.4, 34.0, 'matte', I(.8)) for s in np.arange(b0, b1, -1.9)]       # footbridge to Carmo
    m.add([(b0, yb + .5, 33.95), (b1, yb + .5, 33.95), (b1, yb - 1.5, 34.5), (b0, yb - 1.5, 34.5)], [[0, 1, 2, 3]], 'matte', tint=I(1.8)); slab(m, (b0, yb + .5), (b1, yb + .5), 33.75, 33.97, 'matte', I(1.0)); s = np.linspace(b0, b1, 9); m.add([(p, yb, 30.8) for p in s] + [(p, yb, 30.75 - .9 * ((k / 4 - 1) ** 2)) for k, p in enumerate(s)], [[i, i + 1, 10 + i, 9 + i] for i in range(8)], 'matte', tint=I(.9))

def make():
    m = Mesh(); apse(m, -105.3, -159.8, 6.9, 22, 54.3); apse(m, -111.2, -150.0, 3.7, 22, 49.5, (1.04, 1.0, .95), False)
    ragged(m, (-127, -166.7), (-107, -166.7), 22, 52, OLD, .4); ragged(m, (-117, -170), (-117, -149), 22, 53.6, OLD, .4); slab(m, (-103, -181), (-103, -166), 22, 44.2, 'masonry', OLD)
    bare_arch(m, -121.7, -164.0, 3.5, 56.8, 61.2, .65); bare_arch(m, -129.5, -161.0, 3.4, 57.2, 62.0, .65, .8, 1); bare_arch(m, -137, -166.4, 3.0, 59.6, 64.2, .5, .8, 1); bare_arch(m, -140, -159.6, 4.2, 60.6, 65.4, .6)
    tx, ty, yaw = -120.5, -140.9, .15                              # bell tower
    for w, z0, z1, t, mt in ((4.8, 22, 57.3, PALE_, 'plaster'), (5.05, 57.3, 57.6, (.80, .76, .68), 'stone'), (4.6, 57.6, 63.0, (.95, .90, .79), 'plaster'), (4.9, 62.85, 63.1, (.80, .76, .68), 'stone'), (5.4, 63.1, 63.45, (.86, .82, .74), 'stone')):      # belfry openings are real holes in the east and north faces
        block(m, tx, ty, w, w, z0, z1, mt, t, yaw, {22: {1: [(.5, 1.15, 53.2, 56.1, .57, True)], 2: [(u, .92, 53.2, 56.1, .46, True) for u in (.3, .7)]}, 57.6: {1: [(.5, .95, 58.5, 61.5, .47, False)], 2: [(u, .76, 58.5, 61.5, .38, False) for u in (.3, .7)]}}.get(z0, {}), (.98, .93, .83))
    c, s = math.cos(yaw), math.sin(yaw); at = lambda x, y: (tx + x * c - y * s, ty + x * s + y * c); sq = lambda h: [at(x, y) for x, y in ((h, -h), (h, h), (-h, h), (-h, -h))]; eave, mid = sq(2.72), sq(1.25)
    m.add([(*p, 63.45) for p in eave] + [(*p, 65.2) for p in mid] + [(tx, ty, 67.3)], [f for i in range(4) for f in ([i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i], [4 + i, 4 + (i + 1) % 4, 8])], 'clay', tint=(1.0, .88, .82))
    for x, y in ((2.5, -2.5), (2.5, 2.5), (-2.5, 2.5)): block(m, *at(x, y), .36, .36, 63.45, 64.0, 'stone', (.85, .81, .74), yaw); p = at(x, y); m.add([(p[0] + .22 * math.cos(v), p[1] + .22 * math.sin(v), 64.0) for v in np.arange(6) * math.tau / 6] + [(*p, 64.8)], [[i, (i + 1) % 6, 6] for i in range(6)], 'stone', tint=(.85, .81, .74))
    for hw, us, z0, z1, ww in ((2.3, (.5,), 58.5, 61.5, .95), (2.4, (.5,), 53.2, 56.1, 1.15)):
        q = [at(hw, -hw), at(hw, hw), at(-hw, hw)]
        for a, e in ((q[0], q[1]), (q[1], q[2])):                  # corner strips
            a, e = np.array(a), np.array(e); d = (e - a) / np.linalg.norm(e - a); n = np.array([d[1], -d[0]]) * .06; zb, zt = (57.6, 62.85) if hw < 2.35 else (22, 57.3)
            for u0, u1 in ((0, .45), (np.linalg.norm(e - a) - .45, np.linalg.norm(e - a))): slab(m, tuple(a + d * u0 + n), tuple(a + d * u1 + n), zb, zt, 'stone', (.84, .80, .73))
    a = np.array((-104.7, -140.6)); d = np.array((-6.5, 18.9)) / 19.99; n = np.array((d[1], -d[0])); W = lambda s, o=0.: tuple(a + d * s + n * o); CV, ST = (1.02, .99, .90), (.92, .87, .76); b0, b1 = .3, 10.6      # convent front with the clock (photos 123 and 180): cream plaster, flat coping, a projecting bay, a lower wing to the right
    win = lambda s, z, w=1.15, h=2.0: (s, w, z, z + h, .16, True); niche = lambda s, z, w=1.3, h=3.2: (s, w, z, z + h, w / 2, False)
    for z0, z1, bay, wing in ((22, 41.9, (niche(3.3, 37.0, 1.5, 4.2),), (win(12.9, 39.4, 1.15, 1.8), win(16.2, 39.4, 1.15, 1.8))), (41.9, 48.0, (win(3.3, 43.3),), (win(12.9, 43.3), win(16.2, 43.3)))):      # one band of openings per floor
        pierced(m, W(b0, .45), W(b1, .45), z0, z1, [((s - b0) / (b1 - b0), *q) for s, *q in bay], 'plaster', CV, frame=(.90, .87, .80)); pierced(m, W(b1), W(19.99), z0, min(z1, 47.2), [((s - b1) / (19.99 - b1), *q) for s, *q in wing], 'plaster', CV, frame=(.90, .87, .80))
    slab(m, W(0), W(b0), 22, 47.2, 'plaster', CV); slab(m, W(b0), W(b0, .45), 22, 48.0, 'plaster', CV); slab(m, W(b1, .45), W(b1), 22, 48.0, 'plaster', CV)                                              # returns of the bay
    for s0, s1, o, za, zb, t in ((b0 - .15, b1 + .15, .62, 47.3, 47.62, ST), (b0 - .3, b1 + .3, .78, 47.62, 48.05, (.92, .88, .80)), (b1, 19.99, .14, 46.8, 47.25, ST), (b1, 19.99, .08, 42.3, 42.55, ST)): slab(m, W(s0, o), W(s1, o), za, zb, 'stone', t)
    m.add([(*W(b0 - .3, .78), 48.05), (*W(b1 + .3, .78), 48.05), (*W(b1 + .3, -.2), 48.05), (*W(b0 - .3, -.2), 48.05)], [[0, 1, 2, 3]], 'stone', tint=(.92, .88, .80))
    c = np.array((-107.0, -133.9)) + n * .57; ring = lambda R, z: [(*(c + d * R * math.cos(w)), z + R * math.sin(w)) for w in np.arange(20) * math.tau / 20]
    m.add(ring(1.3, 44.8), [list(range(20))], 'matte', tint=(.16, .18, .20)); c = c + n * .06; m.add(ring(1.05, 44.8), [list(range(20))], 'stone', tint=(.95, .95, .93)); c = c + n * .05; m.add([(*(c + d * x), 44.8 + z) for x, z in ((-.06, -.05), (.06, -.05), (.05, .8), (-.05, .8))] + [(*(c + d * x), 44.8 + z) for x, z in ((0, -.06), (.62, .16), (.6, .26), (0, .06))], [[0, 1, 2, 3], [4, 5, 6, 7]], 'matte', tint=(.02, .02, .02))
    bar = lambda s0, s1, za, zb, o=.62, t=(.07, .07, .065): slab(m, W(s0, o), W(s1, o), za, zb, 'matte', t); S0 = 7.08      # what gives the front its scale in 123 and 180: hour marks, iron stages beside the clock, a cable, quoins, rain streaks, broken stones over the niche
    for i in range(12): w = i * math.tau / 12; u, v = np.array((math.sin(w), math.cos(w))), np.array((math.cos(w), -math.sin(w))) * .055; m.add([(*(c + d * x), 44.8 + z) for x, z in (u * .72 - v, u * .72 + v, u * .95 + v, u * .95 - v)], [[3, 2, 1, 0]], 'matte', tint=(.05, .05, .05))
    for s0, za in ((S0 - 2.7, 43.6), (S0 + 1.75, 43.0)): [bar(s0 + e, s0 + e + .07, za, 47.2) for e in (0, .85)]; [bar(s0, s0 + .92, z, z + .06) for z in np.arange(za + .3, 47, 1.05)]
    bar(S0 - .28, S0 - .22, 33, 43.7, .5); bar(b1 - .32, b1 - .18, 30, 47.3, .56, (.30, .28, .24))
    for z in np.arange(33.6, 47.2, .62): e = .34 if round(z / .62) % 2 else .55; t = shade((.80, .77, .69)); slab(m, W(b0, .475), W(b0 + e, .475), z, z + .58, 'stone', t); slab(m, W(b1 - e, .475), W(b1, .475), z, z + .58, 'stone', shade((.80, .77, .69)))
    for s0, s1, o, z in ((b0, b1, .46, 47.3), (b1, 19.99, .012, 46.8)):
        for u in np.arange(s0, s1 - .3, .52): e, f = r.uniform(.5, 1.4), r.uniform(.70, .93); m.add([(*W(u, o), z - e), (*W(min(s1, u + .52), o), z - e), (*W(min(s1, u + .52), o), z), (*W(u, o), z)], [[0, 1, 2, 3]], 'plaster', tint=[CV, CV, tuple(v * f for v in CV), tuple(v * f for v in CV)])
    for k_ in range(9): s0 = 1.5 + .42 * k_; za = 41.55 + .25 * math.sin(k_ * .8); slab(m, W(s0, .60), W(s0 + .38, .60), za, za + r.uniform(.25, .75), 'masonry', shade((.80, .78, .74), .8, 1.1))
    A, B = np.array((-105.0, -121.0)), np.array((-125.0, -63.0)); L = np.linalg.norm(B - A); u = (B - A) / L; n = np.array((u[1], -u[0])); z0, z1 = 32.4, 50.4                                             # barracks: one painted sheet, 61 m of the 72
    slab(m, tuple(A), tuple(B), z0, z1, 'hill', uv=[(0, 0), (L / 72, 0), (L / 72, 1), (0, 1)]); Q = lambda s, o=0.0: tuple(A + u * s + n * o)
    for za, zb, o, t in ((z1, z1 + .35, .45, (.95, .88, .72)), (z1 - .5, z1, .25, (.85, .80, .68))): slab(m, Q(0, o), Q(L, o), za, zb, 'stone', t)
    m.add([(*Q(-.3, .5), z1 + .35), (*Q(L + .3, .5), z1 + .35), (*Q(L + .3, -6), z1 + 2.0), (*Q(-.3, -6), z1 + 2.0)], [[0, 1, 2, 3]], 'clay', tint=(.95, .8, .72)); slab(m, Q(0, -14), Q(0, 0), 28, z1 + .3, 'plaster', YEL); slab(m, Q(L, 0), Q(L, -14), 28, z1 + .3, 'plaster', YEL)
    gable = [(25 - x, z1 + z) for x, z in ((-3.5, .55), (-2.9, .65), (-2.55, 1.0), (-2.2, 1.75), (-1.5, 2.35), (-.6, 2.65), (.6, 2.65), (1.5, 2.35), (2.2, 1.75), (2.55, 1.0), (2.9, .65), (3.5, .55))]; m.add([(*Q(s, .75), z) for s, z in gable] + [(*Q(s, .75), z + .30) for s, z in gable], [[i + 1, i, 12 + i, 13 + i][::-1] for i in range(11)], 'stone', tint=(.85, .81, .72)); [slab(m, Q(s0, .72), Q(s0 + .7, .72), z1 - 18, z1 + .5, 'plaster', tuple(c * .88 for c in YEL)) for s0 in (21.4, 27.9)]     # curved gable, coping and corner strips (photo 180)
    m.add([(*Q(s, .5), z) for s, z in ((21.5, z1 - 5), (28.5, z1 - 5), *gable)], [list(range(2 + len(gable)))], 'plaster', tint=YEL)          # gable with the green quatrefoil
    k = [(s + .72 * math.cos(w + c), z + .72 * math.sin(w + c)) for c, s, z in ((-math.pi / 2, 0, -.65), (0, .65, 0), (math.pi / 2, 0, .65), (math.pi, -.65, 0)) for w in np.linspace(-1.5, 1.5, 7)]; m.add([(*Q(25 + a, .6), z1 - .2 + z) for a, z in k], [list(range(28))], 'matte', tint=(.03, .10, .085))
    for x, y0, y1, zt, h, t in ((-86, -160, -137, 28.6, 2.6, (.92, .84, .66)), (-85, -137, -121, 27.4, 2.6, (1, .9, .68)), (-92, -121, -104, 29.5, 2.4, (.98, .92, .78)), (-98, -104, -84, 31.0, 2.6, (1, .9, .7)), (-106, -84, -58, 32.5, 2.8, (.95, .9, .8))):   # houses that climb the slope below
        slab(m, (x, y0), (x, y1), 8, zt, 'plaster', t); slab(m, (x - 9, y0), (x, y0), 8, zt, 'plaster', tuple(c * .9 for c in t)); m.add([(x + .4, y0 - .3, zt), (x + .4, y1 + .3, zt), (x - 5, y1 + .3, zt + h), (x - 5, y0 - .3, zt + h)], [[0, 1, 2, 3]], 'clay', tint=(1, .85, .75))
        for y in np.arange(y0 + 1.4, y1 - 1, 2.7): m.add([(x + .06, y + a_, z) for a_, z in ((-.5, zt - 3), (.5, zt - 3), (.5, zt - 1.1), (-.5, zt - 1.1))], [[0, 1, 2, 3]], 'matte', tint=(.11, .12, .13)); m.add([(x + .04, y + a_, z) for a_, z in ((-.68, zt - 3.2), (.68, zt - 3.2), (.68, zt - .92), (-.68, zt - .92))], [[0, 1, 2, 3]], 'stone', tint=(.8, .77, .7))
    santa_justa(m)
    for i in {i for f, mat in zip(m.f, m.m) if mat == 'plaster' for i in f}: m.t[i] = tuple(a * b for a, b in zip(m.t[i], (.70, .65, .51)))      # flat render instead of the 2.6 m plaster tile; every corner once
    m.m = ['matte' if x == 'plaster' else x for x in m.m]; return m
