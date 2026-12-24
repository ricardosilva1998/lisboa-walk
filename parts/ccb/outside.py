# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything outside the CCB's walls that is not a plain block: slopes of the sunken square, raised basin with its shields, tunnel, roads, kerbs, railway, lines on the road. Adds to the Mesh of build.py."""
import json, math
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import garden, heights, plan
from garden import CX, CY, F, R0, R1, lev, road
from mesh import lathe, tube
KERB = .12
def slopes(m):
    """Four grass banks with mitred corners, open where the stairs and the ramp are."""
    for k in range(4):
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; P = lambda u, r, z: (CX + r * c - u * s, CY + r * s + u * c, z)      # u along the side, r outwards
        ua, ub = 10.5, 10.5
        for a, b in ((ub, 1), (ua, -1)):
            q = [P(b * a, R0, F), P(b * a, R1, lev(0)), P(b * R1, R1, lev(0)), P(b * R0, R0, F)]; m.add(q if b > 0 else q[::-1], [[0, 1, 2, 3]], 'lawn')
def fountain(m, far):
    x, y, R, w, rim = garden.FOUNTAIN; n = 48 if far else 192
    wall = [(R - .62, w - .3), (R - .2, rim - .42)]; lathe(m, [*(wall if far else [(R - .9, w - .5), (R - .9, rim - .42)]), (R + .25, rim - .42), (R + .32, rim - .38), (R + .32, rim - .06), (R + .26, rim), (R - .35, rim), (R - .38, rim - .3)], (x, y, 0), 'plain', n); lathe(m, [(0.05, rim - .16), (R - .37, rim - .16)][::-1], (x, y, 0), 'pool', n)
    for q in () if far else (2.2, 4.4, 6.6, 9.0, 11.4, 13.4): lathe(m, [(q + .05, rim - .17), (q + .05, rim - .09), (q - .05, rim - .09), (q - .05, rim - .17)], (x, y, 0), 'metal', 96)      # rings of pipes under the jets (photo 636)
    for a0, a1, b0, b1 in ((-23.46, 23.46, -23.46, -22.74), (-23.46, 23.46, 22.74, 23.46), (-23.46, -22.74, -22.74, 22.74), (22.74, 23.46, -22.74, 22.74)):      # coping of the pool
        v = [(x + p, y + q, h) for h in (F + .56, F + .69) for p, q in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], 'plain')
    r_ = np.random.default_rng(41)
    for side in range(4):
        cs, sn = ((1, 0), (0, 1), (-1, 0), (0, -1))[side]; Q = lambda u, o, h: (x + o * cs - u * sn, y + o * sn + u * cs, h); q = lambda u0, u1, o, h0, h1: [Q(u0, o, h0), Q(u1, o, h0), Q(u1, o, h1), Q(u0, o, h1)]
        for o0, o1, h, mat in ((23.47, 25.5, F + .014, 'slab'), (25.5, 25.62, F + .016, 'stripe')): m.add([Q(-o0, o0, h), Q(-o1, o1, h), Q(o1, o1, h), Q(o0, o0, h)], [[0, 1, 2, 3]], mat)
        if far: continue
        for u in np.arange(-24.9, 24.9, .3): m.add([Q(u, 25.3, F + .018), Q(u, 25.335, F + .018), Q(u + .16, 25.335, F + .018), Q(u + .16, 25.3, F + .018)], [[0, 1, 2, 3]], 'dark')      # drain slots (photo 606)
        for u in np.arange(-22.6, 23, 1.5): m.add([Q(u, 23.463, F + .562), Q(u + .01, 23.463, F + .562), Q(u + .01, 23.463, F + .694), Q(u, 23.463, F + .694)], [[0, 1, 2, 3]], 'dark', tint=(1, 1, 1)); m.add([Q(u, 22.74, F + .694), Q(u, 23.46, F + .694), Q(u + .01, 23.46, F + .694), Q(u + .01, 22.74, F + .694)], [[0, 1, 2, 3]], 'dark')      # joints of the coping
        m.add(q(-23.47, 23.47, 23.464, F, F + .56), [[0, 1, 2, 3]], 'plain', tint=[(.45, .41, .36)] * 4)      # joint, seen between the slabs
        for u in np.arange(-23.47, 23.4, 1.17):
            k = r_.uniform(.86, 1.02); m.add(q(u, min(u + 1.145, 23.47), 23.468, F + .012, F + .56), [[0, 1, 2, 3]], 'plain', tint=[(k, k * .93, k * .89)] * 2 + [(k, k * .96, k * .93)] * 2)
    lean = lambda z: wall[0][0] + (z - wall[0][1]) * (wall[1][0] - wall[0][0]) / (wall[1][1] - wall[0][1])      # the wall leans outwards; grey stone, ochre where the water runs (photos 665, 666)
    for i in range(48):
        t = math.tau * i / 48; c, s = math.cos(t), math.sin(t); P = lambda u, r, z: (x + r * c - u * s, y + r * s + u * c, z)
        k = 5 if far else 12; hw, H, lo = .56, 1.32, rim - 1.78; o = [(hw * math.cos(a), hw + hw * math.sin(a)) for a in np.linspace(math.pi, math.tau, k)] + [(hw, H), (-hw, H)]      # shield with a round foot, its coat of arms in the picture (paint.shield)
        f = [P(u, lean(lo + v) + .15, lo + v) for u, v in o]; col, row = i * 5 % 16 % 4, i * 5 % 16 // 4; uv = [((col + .5 + u / H * .98) / 4, (row + .01 + v / H * .98) / 4) for u, v in o]
        if far: m.add(f, [list(range(len(o)))], 'shield'); continue
        b = [P(u, lean(lo + v) - .02, lo + v) for u, v in o]; m.add(f, [list(range(len(o)))], 'shield', uv=uv); m.add(f + b, [[(j + 1) % len(o), j, len(o) + j, len(o) + (j + 1) % len(o)] for j in range(len(o))], 'shield', uv=[((col + .5) / 4, (row + .02) / 4)] * (2 * len(o)))
        t_ = t + math.tau / 96; c_, s_ = math.cos(t_), math.sin(t_); Q = lambda u, r, z: (x + r * c_ - u * s_, y + r * s_ + u * c_, z); zt = rim - .88; zs = [w, w + .30, w + .75, zt]; hs = [.27, .23, .19, .16]; out_ = [.24, .19, .14, .11]      # console flaring to the foot like a shell (photos 606, 636)
        v = [Q(u, lean(z) + o_, z) for z, h_, o_, e_ in zip(zs, hs, out_, range(4)) for u, o_ in ((-h_, -.02), (-h_ * .82, o_), (h_ * .82, o_), (h_, -.02))]; m.add(v, [[4 * a_ + b_, 4 * a_ + b_ + 1, 4 * a_ + b_ + 5, 4 * a_ + b_ + 4] for a_ in range(3) for b_ in range(3)] + [[12, 13, 14, 15]], 'plain', tint=[(k_, k_ * .96, k_ * .78) for k_ in (.56, .68, .80, .92) for _ in range(4)])
        for q in range(4):      # one bay of the wall, spout to the middle of the next: shield in its middle
            A = [t + math.tau / 48 * (e / 4 - .5) for e in (q, q + 1)]; m.add([(x + r * math.cos(a), y + r * math.sin(a), z) for (r, z) in wall for a in A][:2] + [(x + wall[1][0] * math.cos(a), y + wall[1][0] * math.sin(a), wall[1][1]) for a in A[::-1]], [[0, 1, 2, 3]], 'stain', uv=[((i % 2 + e / 4) / 2, (i // 2 % 2 + v) / 2) for e, v in ((q, .004), (q + 1, .004), (q + 1, .996), (q, .996))])
        t += math.tau / 96; c, s = math.cos(t), math.sin(t); top = rim - .92; r_ = lean(top)      # a thin stone lip over a dark slot between the shields; the water falls close to the wall and splashes (photo 665)
        v = [P(u, r, z) for z in (top + .04, top + .10) for u, r in ((-.21, r_ + .13), (.21, r_ + .13), (.21, r_ - .2), (-.21, r_ - .2))]; m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], 'plain'); m.add([P(u, lean(z) + .012, z) for u, z in ((-.17, top - .13), (.17, top - .13), (.17, top + .04), (-.17, top + .04))], [[0, 1, 2, 3]], 'dark')
        out = np.array([c, s, 0]); v0 = .25 + .5 * (i * 7 % 5) / 4; jet(m, P(0, r_ + .06, top + .02), out * v0, .28, w, 7); hit = P(0, r_ + .06 + v0 * .42, w)
        for e in (-1, 1): jet(m, hit, out * .5 + np.array([-s, c, 0]) * e * .5 + [0, 0, 1.2], .22, w, 5)
    if not far: jets(m)
def jet(m, p, v0, wide, low, n=12, mist=0):
    """Rope of water from p with speed v0 down to the height low: two crossed strips; the picture runs along with the time of flight."""
    p, v0 = np.array(p, float), np.array(v0, float); T = (v0[2] + math.sqrt(max(0, v0[2] ** 2 + 19.62 * (p[2] - low)))) / 9.81; t = np.linspace(0, T, n); q = p + v0 * t[:, None] - np.array([0, 0, 4.905]) * (t ** 2)[:, None]; h = v0 * [1, 1, 0]; h = h / np.linalg.norm(h) if np.linalg.norm(h) > .01 else np.array([1., 0, 0]); o = (p[0] * 7.3 + p[1] * 3.1) % 1
    for side in (np.array([-h[1], h[0], 0]), h):
        rise = (q[:, 2] - p[2]) / max(1e-6, (q[:, 2] - p[2]).max()); g = wide * (np.sqrt(np.clip(1.02 - np.clip(rise, 0, 1) ** 2, 0, 1)) if mist else .16 + 1.1 * (t / T) ** 1.2)[:, None] / 2      # a string is thin at the nozzle and breaks up as it falls; mist closes to a dome
        a, b = q - side * g, q + side * g; m.add([*map(tuple, a), *map(tuple, b)], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'jets', uv=[(mist / 2, o - x) for x in t] + [((mist + 1) / 2, o - x) for x in t])
def jets(m):
    """The play of water in the middle, as in photo 606: a plume of 6.4 m, a crown of arcs round it, and a low ring outside."""
    x, y, R, w, rim = garden.FOUNTAIN; r = np.random.default_rng(5); up = lambda h: math.sqrt(19.62 * h)
    for i in range(9): a = i * 2.39996; k = math.sqrt(i / 9); jet(m, (x + .15 * k * math.cos(a), y + .15 * k * math.sin(a), rim - .1), (.55 * k * math.cos(a), .55 * k * math.sin(a), up((6.7 - 1.0 * k) * r.uniform(.95, 1.03))), 1.3, rim - .16)      # one tall plume in the middle, separate strings arching away from it, mist at the foot
    for i in range(30): a = i * 2.39996; k = .35 + .65 * math.sqrt(i / 30); q = 2.5 * k; jet(m, (x + .4 * math.cos(a), y + .4 * math.sin(a), rim - .1), (q * math.cos(a), q * math.sin(a), up((6.2 - 2.7 * k * k) * r.uniform(.92, 1.04))), 1.15, rim - .16)
    for i in range(30): a = i * 2.39996; k = 3.6 * math.sqrt(i / 30); jet(m, (x + k * math.cos(a), y + k * math.sin(a), rim - .1), (.3 * math.cos(a), .3 * math.sin(a), up((4.6 - .9 * k) * r.uniform(.7, 1.1))), 3.0, rim - .16, 8, 1)
    for n, r0, h, out, wide in ((22, 5.2, 3.4, -.9, 1.0), (34, 9.4, 2.5, -.7, .9)):
        for i in range(n): a = math.tau * i / n; h_ = up(h * r.uniform(.88, 1.06)); jet(m, (x + r0 * math.cos(a), y + r0 * math.sin(a), rim - .1), (out * math.cos(a), out * math.sin(a), h_), wide, rim - .16)

def tunnel(m, far):
    (n0, n1, yn), (s0, s1, ys), a, b = garden.TUNNEL; q = [(s0, ys), (s1, ys), (n1, yn), (n0, yn)]; F_, C_ = [(*p, a) for p in q], [(*p, b) for p in q]
    n = 2 if far else 64; T = [i / n * 1.004 - .002 for i in range(n + 1)]; glow = lambda t: .20 + .80 * max(math.exp(-((t - (k + .5) / 8) * (yn - ys) / 1.9) ** 2) for k in range(8)); warm = lambda g, f=1., t=(1., .97, .90): tuple(g * f * a for a in t)
    L = lambda t, a, z: (s0 + (n0 - s0) * t + (a * 1.016 - .008) * (s1 - s0), ys + (yn - ys) * t, z)
    for t, u in zip(T, T[1:]):
        gt, gu = glow(t), glow(u); q = lambda f, g=None, t=(1., .97, .90): [warm(gt, f, t), warm(gt, g or f, t), warm(gu, g or f, t), warm(gu, f, t)]
        m.add([L(t, 0, a), L(t, 1, a), L(u, 1, a), L(u, 0, a)], [[0, 1, 2, 3]], 'slab', tint=q(.95, t=(1., .90, .76))); m.add([L(t, 0, b), L(t, 1, b), L(u, 1, b), L(u, 0, b)], [[3, 2, 1, 0]], 'plain', tint=q(.62, t=(.86, .97, 1.12)))
        for z0, z1, f0, f1 in ((a, a + .10, .22, .30), (a + .10, a + .5, .55, .85), (a + .5, a + 1.3, .85, 1.), (a + 1.3, b, 1., .62)):      # dirt along the floor
            m.add([L(t, 0, z0), L(t, 0, z1), L(u, 0, z1), L(u, 0, z0)], [[3, 2, 1, 0]], 'tiles', tint=q(f0, f1)); m.add([L(t, 1, z0), L(t, 1, z1), L(u, 1, z1), L(u, 1, z0)], [[0, 1, 2, 3]], 'tiles', tint=q(f0, f1))
    if not far:
        for e in (.02, .955): m.add([L(0, e, a + .006), L(0, e + .025, a + .006), L(1, e + .025, a + .006), L(1, e, a + .006)], [[0, 1, 2, 3]], 'dark')
        for e in (.028, .972): tube(m, [L(0, e, a + .95), L(1, e, a + .95)], .024, 'metal', 8)
    for k in range(8): t = (k + .5) / 8; y = ys + (yn - ys) * t; x = s0 + (n0 - s0) * t + 1.3; m.add([(x - .12, y - .7, b - .03), (x - .12, y + .7, b - .03), (x + .12, y + .7, b - .03), (x + .12, y - .7, b - .03)], [[0, 1, 2, 3]], 'lamp')
def ground(m, edge, far):
    """Roads and pavements as one mesh with clean borders. edge: outline of the blocks as straight pieces ((x, y), (x, y))."""
    P, E, seen = [], [], {}
    def v(x, y):
        k = (round(x, 2), round(y, 2))
        if k not in seen: seen[k] = len(P); P.append(Vector(k))
        return seen[k]
    def line(a, b, step):
        n = max(1, math.ceil(math.dist(a, b) / step)); q = [v(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]; E.extend((i, j) for i, j in zip(q, q[1:]) if i != j)
    st = 14 if far else 6
    for a, b in edge: line(a, b, st)
    o = garden.OUTLINE; poly = np.array(o)
    for a, b in zip(o, o[1:] + o[:1]): line(a, b, st)
    for L in garden.lines():
        for a, b in zip(L, L[1:]): line(a, b, st * 2)
    if not far: [v(x + .37, y + .41) for x in np.arange(garden.X0 + 4, garden.X1, 8) for y in np.arange(-226, 30, 8)]
    V, _, T = delaunay_2d_cdt(P, E, [], 0, 1e-4)[:3]; V = np.array([p[:] for p in V]); T = np.array([t for t in T if len(t) == 3])
    c = V[T].mean(1); a, b = poly, np.roll(poly, -1, 0); cr = (a[:, 1] > c[:, 1, None]) != (b[:, 1] > c[:, 1, None]); inside = (cr & (c[:, 0, None] < a[:, 0] + (c[:, 1, None] - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]))).sum(1) % 2 == 1
    B = np.array([q[:4] for q in plan.B]); free = ~((c[:, 0, None] > B[:, 0]) & (c[:, 0, None] < B[:, 1]) & (c[:, 1, None] > B[:, 2]) & (c[:, 1, None] < B[:, 3])).any(1); T, c = T[inside & free], c[inside & free]
    z = heights.level(V[:, 0], V[:, 1]); kind = [garden.ground(*q) for q in c]; low = {}; names = dict(park='lawn')
    for t, k in zip(T, kind):
        d = KERB if k in ('asphalt', 'ballast', 'sett') else 0
        if np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) < 0: t = t[::-1]
        m.add([(*V[i], z[i] - d) for i in t], [[0, 1, 2]], names.get(k, k))
        for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): low.setdefault((min(i, j), max(i, j)), []).append((d, i, j))
    for (_, _), q in low.items():
        if len(q) == 2 and q[0][0] != q[1][0]:
            d, i, j = max(q); m.add([(*V[j], z[j] - KERB), (*V[i], z[i] - KERB), (*V[i], z[i]), (*V[j], z[j])], [[0, 1, 2, 3]], 'kerb')
    print('ground triangles', len(T))
def strip(m, s0, s1, x0, x1, up, mat, dash=0, step=12):
    """Band along the avenues between two of their lines; dash: painted pieces of that length with gaps twice as long."""
    n = max(1, round((x1 - x0) / (dash * 3 if dash else step))); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + w * i; b = a + (dash or w); q = [(a, road(a, s0)), (b, road(b, s0)), (b, road(b, s1)), (a, road(a, s1))]; m.add([(x, y, float(heights.level(x, y)) - KERB + up) for x, y in q], [[0, 1, 2, 3]], mat)
def avenues(m, far):
    x0, x1 = garden.X0, garden.X1
    for s in (-184.1, -187.6, -205.6, -209.6): strip(m, s - .07, s + .07, x0, x1, .012, 'paint', 4)
    for s in (-180.8, -190.6, -202.1, -213.1): strip(m, s - .06, s + .06, x0, x1, .012, 'paint', 0, 20)
    for y in np.arange(-157.5, -146.5, 1.0):      # zebra from the CCB to the garden (photo 7)
        for u, v in ((-6229, -6218), (-6211, -6204.4)): m.add([(a, b, float(heights.level(a, b)) - KERB + .012) for a, b in ((u, y), (v, y), (v, y + .5), (u, y + .5))], [[0, 1, 2, 3]], 'paint')
    for T in garden.TRAMS:      # tram rails, level with the street
        for r in (-.45, .45):
            a, b = garden.beside(T, r - .03), garden.beside(T, r + .03)
            for i in range(0, len(T) - 1): m.add([(x, y, float(heights.level(x, y)) - KERB + .012) for x, y in (a[i], a[i + 1], b[i + 1], b[i])], [[0, 1, 2, 3]], 'dark')
    if not far:      # tram wires (photo 9): contact wire over each track, at each mast an arm wire across both and a stay from its top
        for T in garden.TRAMS:
            if len(T) > 10:      # not the short stub at the west end
                for a, b in zip(T, T[1:]): tube(m, [(*p, float(heights.level(*p)) + 5.5) for p in (a, b)], .012, 'dark', 3)
        for x, y, z in garden.masts():
            tube(m, [(x, y, z - .05), (x, y, z + 7.6)], [.12, .08], 'fence', 8, caps=True)
            far_end = max(float(np.interp(x, T[:, 0], T[:, 1])) for T in garden.TRAMS if len(T) > 10) + .6
            for h in (7.4, 5.9): tube(m, [(x, y, z + h), (x, far_end, z + 5.7)], .012, 'dark', 3)
    if not far:      # lane dashes of the northern avenue (photo 9)
        for y, xa, xb in ((18.1, -6338, -6236), (26.9, -6338, -6236), (18.1, -6200, -6030), (26.9, -6195, -6030)):
            for x in np.arange(xa, xb, 6.): m.add([(u, v, float(heights.level(u, v)) - KERB + .012) for u, v in ((x, y - .06), (x + 2.2, y - .06), (x + 2.2, y + .06), (x, y + .06))], [[0, 1, 2, 3]], 'paint')
        for x, ya, yb in ((-6223.4, -142, 12), (-6207.7, -142, 12)):
            for y in np.arange(ya, yb, 6.): m.add([(u, v, float(heights.level(u, v)) - KERB + .012) for u, v in ((x - .06, y), (x + .06, y), (x + .06, y + 2.2), (x - .06, y + 2.2))], [[0, 1, 2, 3]], 'paint')
        for ya, yb in ((-166, -165.5), (13.2, 13.7)):
            for u0, u1 in ((-6229, -6223.6), (-6207.5, -6204.4)): m.add([(u, v, float(heights.level(u, v)) - KERB + .012) for u, v in ((u0, ya), (u1, ya), (u1, yb), (u0, yb))], [[0, 1, 2, 3]], 'paint')
    for c in (-194.1, -197.9):
        for r in (-.85, .85): strip(m, c + r - .035, c + r + .035, x0, x1, .16, 'rail', 0, 12)
        if far: continue
        for r in (-.85, .85):
            for side in (-.035, .035):
                n = 38; xs = np.linspace(x0, x1, n + 1)
                for a, b in zip(xs, xs[1:]):
                    q = [(a, road(a, c + r + side)), (b, road(b, c + r + side))]; q = q if side < 0 else q[::-1]; z = [float(heights.level(*p)) - KERB for p in q]; m.add([(*q[0], z[0]), (*q[1], z[1]), (*q[1], z[1] + .16), (*q[0], z[0] + .16)], [[0, 1, 2, 3]], 'rust')
        for x in np.arange(x0 + .3, x1, .6):
            y = road(x, c); z = float(heights.level(x, y)) - KERB; k = -(-9.5 + .6 * (x + 6240) / 100) / 100; d = np.array([k, 1.]); d /= np.hypot(*d); e = np.array([d[1], -d[0]]); q = [np.array([x, y]) + d * a * 1.25 + e * b * .13 for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; q = q if np.cross(q[1] - q[0], q[2] - q[0]) > 0 else q[::-1]; m.add([(*p, z + .05) for p in q], [[0, 1, 2, 3]], 'sleeper')
    for s in (-191.05, -201.55):      # fences of the railway: posts and wires
        xs = np.arange(x0, x1 + .1, 40 if far else 2.5); p = [(x, road(x, s)) for x in xs]; z = [float(heights.level(*q)) for q in p]
        if far: continue
        for (x, y), h in zip(p, z): m.add([(x + a, y + b, h + c) for c in (0, 1.25) for a, b in ((-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 'fence')
        for (a, h), (b, k) in zip(zip(p, z), zip(p[1:], z[1:])): m.add([(*a, h + .1), (*b, k + .1), (*b, k + 1.15), (*a, h + 1.15)], [[0, 1, 2, 3]], 'mesh', uv=[(0, 0), (12.5, 0), (12.5, 5.25), (0, 5.25)])
def things(m, far):
    """Benches, masts and bins of the survey. Benches of pale stone as in photo 665."""
    def block(x0, x1, y0, y1, z0, z1, mat): m.add([(x, y, h) for h in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], mat)
    import planting
    for x, y in [] if far else garden.OSM['trees']:      # open earth round the trees in the paving
        if garden.ground(x, y) != 'park' and (y < -160 or x < -6205 or max(abs(x - CX), abs(y - CY)) < R0): z = planting.ground(x, y) + .008; m.add([(x + a, y + b, z) for a, b in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))], [[0, 1, 2, 3]], 'roses')
    for x, y, z in [] if far else garden.bollards(): lathe(m, [(.085, z - .05), (.085, z + .40), (.065, z + .44), (.001, z + .455)], (x, y, 0), 'white', 8)
    for kind, x, y, along in json.loads((garden.pathlib.Path(garden.__file__).parent / 'study/things.json').read_text()):
        z = planting.ground(x, y)
        if kind in ('mast', 'lamp'):
            H = 25. if kind == 'mast' else 12.; tube(m, [(x, y, z), (x, y, z + H)], [.19, .09] if H > 20 else [.11, .06], 'metal', 5 if far else 12)
            for i in range(6 if H > 20 else 4): a = math.tau * i / (6 if H > 20 else 4); c, s = math.cos(a), math.sin(a); L = 1.3; far or tube(m, [(x, y, z + H - .1), (x + c * L, y + s * L, z + H)], .035, 'metal', 4); tube(m, [(x + c * L, y + s * L, z + H - .14), (x + c * L, y + s * L, z + H + .20)], [.46, .30], 'metal', 4 if far else 10, caps=True)
        elif far: continue
        elif kind in ('bin', 'bin2'): (tube(m, [(x, y, z), (x, y, z + .82)], [.18, .22], 'dark', 12), tube(m, [(x, y, z + .82), (x, y, z + .88)], .24, 'dark', 12, caps=True))
        elif kind != 'tap':
            L, W = dict(small=(.6, .45), long=(2.6, .95), double=(1.9, .95)).get(kind, (1.9, .45)); B = lambda a0, a1, b0, b1, h0, h1: block(*((x + a0, x + a1, y + b0, y + b1) if along else (x + b0, x + b1, y + a0, y + a1)), z + h0, z + h1, 'plain')
            B(-L / 2, L / 2, -W / 2, W / 2, .34, .45)
            for e in (-1, 1): B(e * L * .32 - .14, e * L * .32 + .14, -W * .38, W * .38, 0, .34)
            if kind in ('double', 'long'): B(-L / 2, L / 2, -.06, .06, .45, .88)
            if kind == 'back':
                s = -1 if planting.ground(x + (0 if along else 1), y + (1 if along else 0)) < planting.ground(x - (0 if along else 1), y - (1 if along else 0)) else 1; B(-L / 2, L / 2, *sorted((s * (W / 2 - .1), s * W / 2)), .45, .88)
def rose(m):
    """Compass rose in black stone on the southern plaza (photo 636): two rings, eight points, one half of each filled."""
    cx, cy = CX + .35, CY - 58.7; P = lambda r, a: (cx + r * math.sin(a), cy + r * math.cos(a), lev(cy - CY + r * math.cos(a)) + .012); n = 72
    for r0, r1 in ((6.2, 7.2), (4.3, 4.6), (1.0, 1.5)):      # soft grey stone, a broad ring
        for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; m.add([P(r0, a), P(r1, a), P(r1, b), P(r0, b)], [[3, 2, 1, 0]], 'sett')
    for i in range(4):      # broad cross with a pale seam, and nested stripes in the four corners
        a = math.tau * i / 4; c, s = math.cos(a), math.sin(a); K = lambda u, v, e=.012: (cx + u * c - v * s, cy + u * s + v * c, lev(cy - CY + u * s + v * c) + e)
        for v0, v1 in ((-.62, -.12), (.12, .62)): m.add([K(1.5, v0), K(6.2, v0), K(6.2, v1), K(1.5, v1)], [[0, 1, 2, 3]], 'sett')
        for d in (0, .55, 1.1, 1.65, 2.2):
            e = 9.9 - d
            for q in ([(e - .22, 5.6 + .5 * d), (e, 5.6 + .5 * d), (e, e), (e - .22, e - .22)], [(5.6 + .5 * d, e - .22), (e - .22, e - .22), (e, e), (5.6 + .5 * d, e)]): m.add([K(*p) for p in q], [[0, 1, 2, 3]], 'sett')
    for i in range(8):
        if i % 2 == 0: continue
        a = math.tau * i / 8; L = 6.1; w = .19 if i % 2 == 0 else .15; m.add([P(1.3, a), P(2.2, a - w * 2), P(L, a)], [[0, 1, 2]], 'stripe'); m.add([P(2.2, a + w * 2 - .04), P(2.2, a + w * 2), P(L, a), P(L - .5, a)], [[3, 2, 1, 0]], 'stripe')
def rays(m):
    """Double bands of black stone from the pool outwards, two on each side of the sunken square (photo 606)."""
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for t in (-7.2, 7.2):
            for a, b in ((-.95, -.5), (-.2, -.08), (.08, .2), (.5, .95)): m.add([(CX + u * c - (t + v) * s, CY + u * s + (t + v) * c, F + .012) for u, v in ((30.2, a), (R0, a), (R0, b), (30.2, b))], [[0, 1, 2, 3]], 'stripe')
def scrolls(m):
    """Low clipped hedges in curls on the bed south of the rose (photos 162, 636)."""
    cx, cy = CX + .5, CY - 75.9
    def line(pts, w=.17, h=.34):
        p = np.array(pts); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; o = np.stack([-t[:, 1], t[:, 0]], 1) * w; z = np.array([lev(y - CY) for y in p[:, 1]]); k = len(p); R_ = [[(*q, a + d) for q, a in zip(p + e * o, z)] for e, d in ((-1, 0), (-1, h), (1, h), (1, 0))]
        for A, B in zip(R_, R_[1:]): m.add(A + B, [[i, k + i, k + i + 1, i + 1][::-1] for i in range(k - 1)], 'hedge')
        for i in (0, k - 1): q = [R_[j][i] for j in range(4)]; m.add(q if i else q[::-1], [[0, 1, 2, 3]], 'hedge')
    a = np.linspace(0, math.tau, 41)
    for r in (2.9, 1.5, .55): line([(cx + 1.25 * r * math.cos(b), cy + r * math.sin(b)) for b in a])
    for sx in (-1, 1):
        for d in (-.32, .32): t = np.linspace(-1, 1, 15); line([(cx + 5.2 * u, cy + sx * (3.4 * u + .5 * math.sin(u * math.pi)) + d) for u in t])
    for k in range(8): b = math.tau * (k + .5) / 8; line([(cx + 1.25 * r * math.cos(b + .5 * (r - 2.2)), cy + r * math.sin(b + .5 * (r - 2.2))) for r in np.linspace(1.6, 2.8, 5)], .13)
def pavement(m):
    """Dark bands along the kerbs of the CCB's pavements (photo 237) and the upright slabs at the foot of the ramp street's western wall (photo 11)."""
    flat = lambda q: m.add([(x, y, float(heights.level(x, y)) + .012) for x, y in q], [[0, 1, 2, 3]], 'stripe')
    for y in np.arange(-164, 13, 3.): flat([(-6232.3, y), (-6231.2, y), (-6231.2, y + 3), (-6232.3, y + 3)])
    for x in np.arange(-6448, -6233, 3.): flat([(x, road(x, -173.4)), (x + 3, road(x + 3, -173.4)), (x + 3, road(x + 3, -172.3)), (x, road(x, -172.3))])
    for x in np.arange(-6262, -6233, 5.5): flat([(x, road(x, -172.2)), (x + .9, road(x + .9, -172.2)), (x + .9, road(x + .9, -167.2)), (x, road(x, -167.2))])
    a, b = -5.8, 19.; m.add([(-6349.47, a, -5.9), (-6349.47, b, -5.9), (-6349.47, b, -4.55), (-6349.47, a, -4.55)], [[0, 1, 2, 3]], 'plain', tint=[(.45, .41, .38)] * 4); r = np.random.default_rng(43)
    for y in np.arange(a, b, .9): k = r.uniform(.80, .96); g = r.uniform(.90, .97); m.add([(-6349.465, y + .008, -5.9), (-6349.465, y + .892, -5.9), (-6349.465, y + .892, -4.558), (-6349.465, y + .008, -4.558)], [[0, 1, 2, 3]], 'plain', tint=(k, k * g, k * g * .98))
def parapets(m):
    """Rows of square openings in the pale parapets of the tunnel stairs (photo 636)."""
    for x0, x1, y0, y1, zt in garden.PITS:
        for p, s in ((y0 - .3, -1), (y0, 1), (y1, -1), (y1 + .3, 1)):
            for x in np.arange(x0 + .35, x1 - .3, .62): q = [(x + a, p + s * .004, zt + b) for a, b in ((0, .46), (.30, .46), (.30, .78), (0, .78))]; m.add(q if s < 0 else q[::-1], [[0, 1, 2, 3]], 'dark')
def make(m, edge, far):
    slopes(m); things(m, far); fountain(m, far); tunnel(m, far); ground(m, edge, far); avenues(m, far)
    if not far: rose(m); rays(m); scrolls(m); parapets(m); pavement(m)
