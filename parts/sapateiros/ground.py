# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ramp, setts, kerbs, empty parking bay, raised crossing of Santa Justa, posts, wall lanterns. World axes: frame G is x, y, z itself."""
from base import *
from arch_south import sheet
STOP, SOUTH = -171.8, -182.7
kx = lambda K, y: float(np.interp(-y, [-a for a, _ in K], [b for _, b in K]))
def cross(x, y): return S.pave(y) + (0 if S.PHOTO else float(np.interp(x, *zip(*S.CROSS))) - float(np.interp(0, *zip(*S.CROSS))))
DIP = sorted({y for a, b in S.LOW for y in (a + .5, a, b, b - .5)}, reverse=True)
def dip(y): return max(float(np.interp(-y, [-a - .5, -a, -b, -b + .5], [0, 1, 1, 0])) for a, b in S.LOW)      # 1 where the kerb is lowered, ramps of 0.5 m
def band(m, ys, xa, xb, za, zb, mat):
    """Strip along the street between two lines x(y); facing up."""
    sheet(m, [(xa(y), y, za(y)) for y in ys], [(xb(y), y, zb(y)) for y in ys], mat)
def disc(m, x, y, z, r, mat='iron', n=16): m.add([(x + r * math.cos(t), y + r * math.sin(t), z + .006) for t in np.linspace(0, math.tau, n + 1)[:-1]], [list(range(n))], mat)
GUTTER = .22                                              # width of the dirt along the kerb
def ground():
    u = Unit(); m, c, k = u['sett'], u['calcada'], u['kerb']; ys = [-112.5, S.SEAM] + sorted({*(float(y) for y in np.arange(-116, STOP, -2.)), *DIP}, reverse=True) + [STOP]; W = lambda y: S.wx(y) - .40; E = lambda y: S.ex(y) + .40; KE = lambda y: kx(S.KERB_E, y); KW = lambda y: kx(S.KERB_W, y); road = ys[1:]
    band(m, [-112.5, -113.05, S.SEAM], W, E, S.pave, S.pave, 'pale'); band(m, road, KW, KE, S.road, S.road, 'sett')
    band(c, road, W, lambda y: KW(y) - .30, S.pave, S.pave, 'calcada'); top = lambda y, e: S.pave(y) - dip(y) * (S.pave(y) - S.road(y) - .03) * e      # height of kerb and pavement edge; e: east side
    band(c, road, lambda y: KE(y) + .30, lambda y: KE(y) + .85, lambda y: top(y, 1), S.pave, 'calcada'); band(c, road, lambda y: KE(y) + .85, E, S.pave, S.pave, 'calcada')
    for K, g_ in ((KE, 1), (KW, 0)): s_ = 1 if g_ else -1; X = lambda d: (lambda y: K(y) + s_ * d); Z = lambda y: top(y, g_) - .02; P_ = [(X(.012), lambda y: S.road(y) - .06), (X(.012), Z), (X(.31), Z)]; [sheet(k, [(a(y), y, z(y)) for y in road], [(b(y), y, w(y)) for y in road], 'sett', not g_) for (a, z), (b, w) in zip(P_, P_[1:])]      # behind the joints, or daylight from below shines through
    # kerb stones, 0.8 to 1.2 m, each a little off; two lowered spots on the east side
    r = random.Random(4); g = lambda y, e: top(y, e) + .006
    for side, K in ((1, KE), (-1, KW)):
        y = S.SEAM
        while y > STOP + .05:
            e = max([y - r.uniform(.8, 1.2), STOP, *(q for q in DIP if q < y - .01)]); j = .004; dx = r.uniform(-.008, .008); a, b = y - j, e + j; V = [(K(q) + dx + side * t, q, z) for q in (a, b) for t, z in ((0, S.road(q) - .05), (0, g(q, side > 0) - .015), (.015, g(q, side > 0)), (.30, g(q, side > 0)))]; F = [[i, i + 1, 5 + i, 4 + i] for i in range(3)]; k.add(V, [f[::-1] for f in F] if side > 0 else F, 'kerb'); y = e
    # the passage: old setts polished by feet, level, as parts/south has them
    band(u['sett'], [-103.05, -103.4, -112.5], lambda y: S.PASS['x'][0] - .1, lambda y: S.PASS['x'][1] + .1, S.pave, S.pave, 'pale')
    # oil under where engines stood, tyre dirt across the bay, grime along the kerbs: thin sheets with alpha
    q = random.Random(9); cell = lambda i, j: [((i + a) / 2, (j + b) / 2) for a, b in ((.01, .01), (.99, .01), (.99, .99), (.01, .99))]
    def stain(x, y, w, l, i, j, a=0.):
        c_, s_ = math.cos(a), math.sin(a); P = [(x + p * w * c_ - r_ * l * s_, y + p * w * s_ + r_ * l * c_) for p, r_ in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]; u['stains'].add([(a_, b_, S.road(b_) + .009) for a_, b_ in P], [[0, 1, 2, 3]], 'stains', uv=cell(i, j))
    y = S.BAY[1] - 1.
    while y > S.BAY[2] + 1: xm = (S.BAY[0] + KW(y)) / 2; stain(xm + q.uniform(-.25, .25), y, q.uniform(.35, .75), q.uniform(.35, .75), q.randrange(2), 0, q.uniform(0, 6)); q.random() < .6 and stain(xm + q.uniform(-.2, .3), y + q.uniform(-.5, .5), q.uniform(.25, .4), q.uniform(1.3, 1.9), 0, 1, math.pi / 2 + q.uniform(-.25, .25)); y -= q.uniform(.9, 1.9)
    for K, g_ in ((KE, -1), (KW, 1)):
        for a, b in zip(road, road[1:]): y0, y1 = a, b; u['stains'].add([(K(y0), y0, S.road(y0) + .007), (K(y0) + g_ * GUTTER, y0, S.road(y0) + .007), (K(y1) + g_ * GUTTER, y1, S.road(y1) + .007), (K(y1), y1, S.road(y1) + .007)], [[3, 2, 1, 0] if g_ > 0 else [0, 1, 2, 3]], 'stains', uv=[(.505, .51 + .48 * ((y0 / 6) % .5 * 2)), (.995, .51 + .48 * ((y0 / 6) % .5 * 2)), (.995, .51 + .48 * min(1, (y0 / 6) % .5 * 2 + (y0 - y1) / 3)), (.505, .51 + .48 * min(1, (y0 / 6) % .5 * 2 + (y0 - y1) / 3))])
    for X, g_ in ((S.ex, -1), (S.wx, 1)):      # and where the houses stand on the pavement
        for y0, y1 in zip(road, road[1:]): v = [.51 + .48 * ((y0 / 6) % .5 * 2), .51 + .48 * min(1, (y0 / 6) % .5 * 2 + (y0 - y1) / 3)]; u['stains'].add([(X(y) + g_ * d, y, S.pave(y) + .007) for y, d in ((y0, .04), (y0, .38), (y1, .38), (y1, .04))], [[3, 2, 1, 0] if g_ > 0 else [0, 1, 2, 3]], 'stains', uv=[(.505, v[0]), (.995, v[0]), (.995, v[1]), (.505, v[1])])
    # Santa Justa: one raised pale surface from wall to wall, open on all three sides
    xs = [-8., -6, -4, -2, 0, 2, 4, 6, 8]; yy = [STOP, -173.4, -176, -178, -180.5, SOUTH]; f = lambda y, x: S.pave(y) if y > -173 else cross(x, y)
    for a, b in zip(yy, yy[1:]):
        q = xs if a < -173 else [W(a)] + [x for x in xs if W(a) < x < E(a)] + [E(a)]; sheet(m, [(x, a, f(a, x) if a < -173.4 else S.pave(a)) for x in q], [(x, b, f(b, x) if b < -173.4 else S.pave(b)) for x in q], 'pale', True)
    # empty bay: white line in worn pieces
    x0, a, b = S.BAY; y = a
    while y > b: e = max(y - r.uniform(1.6, 3.2), b); u['line'].add([(x0 + s, q, S.road(q) + .005) for q in (y, e + r.uniform(.02, .10)) for s in (-.05, .05)], [[0, 2, 3, 1]], 'white'); y = e
    u['line'].add([(x, q, S.road(q) + .005) for q in (b, b - .10) for x in (KW(b) + .02, x0 + .05)], [[0, 2, 3, 1]], 'white')
    disc(u['covers'], .3, S.SEAM, S.pave(S.SEAM) + .004, .33); u['covers'].add([(x, y, S.road(y) + .006) for x, y in ((2.15, -115.6), (2.62, -115.6), (2.62, -116.2), (2.15, -116.2))], [[3, 2, 1, 0]], 'iron'); u['covers'].add([(x, y, S.road(y) + .006) for x, y in ((.6, -126.8), (1.2, -126.8), (1.2, -127.7), (.6, -127.7))], [[3, 2, 1, 0]], 'iron')
    p = Mesh(); lathe(p, [(.055, -.15), (.055, .80), (.068, .82), (.068, .85), (.050, .87), (.060, .91), (.040, .96), (.0, .97)], (0, 0, 0), 'green', 8)
    for x, y in S.BOLLARDS: u.put('post_green', p, x + .18, y, S.pave(y))
    q = Mesh(); z = [(-.15, 'black'), (.22, 'yellow'), (.32, 'black'), (.42, 'yellow'), (.52, 'black'), (.62, 'yellow'), (.70, 'black'), (.78, 'black')]
    for (h0, c0), (h1, _) in zip(z, z[1:]): lathe(q, [(.055, h0), (.055, h1)], (0, 0, 0), c0, 8)
    lathe(q, [(.055, .78), (.03, .805), (0, .81)], (0, 0, 0), 'black', 8)
    for x, y in S.STRIPED: u.put('post_striped', q, x, y, S.road(y))
    return u
def lantern():
    """Wall lantern on its arm: four glass sides, two crowns of teeth, tulip on top, bracket with the ship of Lisbon. Origin on the wall at the arm's height, lamp axis 1.55 out."""
    m = Mesh(); X = 1.55; T = lambda p, r=.012, n=4: tube(m, p, r, 'iron', n, up=(0, 1, 0))
    T([(0, 0, -.03), (.6, 0, -.01), (1.1, 0, .03), (X + .10, 0, .02), (X + .13, 0, -.03)], .022, 5); lathe(m, [(.03, .02), (.045, .05), (.03, .08), (.055, .13), (.06, .18), (.035, .25), (0, .27)], (X, 0, 0), 'iron', 7); lathe(m, [(.016, -.34), (.022, -.25), (.014, -.17), (.022, -.09), (.016, 0)], (X, 0, 0), 'iron', 5)
    box(m, 0, .03, -.03, .03, -.92, .10, 'iron', .006); T([(.98, 0, .0), (.80, 0, -.08), (.62, 0, -.30), (.45, 0, -.52), (.25, 0, -.60)], .017)          # brace
    spiral = lambda cx, cz, R, a0, t, r=.012, n=9: T([(cx + R * (1 - .75 * q) * math.cos(a0 + t * math.tau * q), 0, cz + R * (1 - .75 * q) * math.sin(a0 + t * math.tau * q)) for q in np.linspace(0, 1, n)], r, 3)
    spiral(.14, -.52, .13, .6, 1.2, .016, 11); spiral(.12, -.80, .08, 1.6, -1.1); spiral(.86, -.09, .09, 2.8, 1.); spiral(.10, -.14, .07, 0, 1.); spiral(.72, -.14, .06, 3, -1.); T([(.25, 0, -.60), (.12, 0, -.70), (.03, 0, -.86)], .016)
    h = [(.24, -.36), (.62, -.36), (.56, -.46), (.32, -.46)]; m.add([(o, s, z) for s in (-.035, .035) for o, z in h], [[3, 2, 1, 0], [4, 5, 6, 7]] + [[(i + 1) % 4, 4 + (i + 1) % 4, 4 + i, i] for i in range(4)], 'iron'); T([(.43, 0, -.36), (.43, 0, -.06)], .008, 3)
    for a in (-1, 1): m.add([(.43, .004, -.10), (.43 + a * .15, .004, -.32), (.43, .004, -.32), (.43, -.004, -.10), (.43 + a * .15, -.004, -.32), (.43, -.004, -.32)], [[0, 1, 2], [5, 4, 3]] if a > 0 else [[2, 1, 0], [3, 4, 5]], 'iron')
    for z in (-.50, -.545): T([(.22 + .07 * i, 0, z + .012 * (-1) ** i) for i in range(7)], .006, 3)
    sq = lambda r, z: [(X + r * a, r * b, z) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    def frustum(r0, z0, r1, z1, mat): a, b = sq(r0, z0), sq(r1, z1); m.add(a + b, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], mat)
    frustum(.11, -.44, .045, -.34, 'iron'); frustum(.13, -.46, .11, -.44, 'iron'); frustum(.10, -.50, .13, -.46, 'iron'); frustum(.15, -.56, .10, -.50, 'iron'); frustum(.225, -.70, .155, -.565, 'lampglass'); frustum(.13, -1.17, .235, -.715, 'lampglass'); frustum(.255, -.735, .255, -.70, 'iron'); frustum(.235, -.74, .255, -.735, 'iron'); frustum(.17, -.585, .17, -.56, 'iron'); frustum(.14, -1.21, .14, -1.17, 'iron'); m.add(sq(.14, -1.21), [[3, 2, 1, 0]], 'iron')
    for (r0, z0), (r1, z1) in (((.13, -1.17), (.24, -.715)), ((.23, -.70), (.158, -.565))):
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)): tube(m, [(X + a * r0, b * r0, z0), (X + a * r1, b * r1, z1)], .011, 'iron', 4)
    for r, z, n, h_ in ((.262, -.70, 7, .05), (.175, -.56, 5, .045)):               # teeth
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for i in range(n): c = -r + 2 * r * (i + .5) / n; e = r / n * .8; P = lambda t, z_: (X + a * r - b * t, b * r + a * t, z_); m.add([P(c - e, z), P(c + e, z), P(c, z + h_)], [[0, 1, 2]], 'iron'); m.add([P(c - e, z), P(c + e, z), P(c, z + h_)], [[2, 1, 0]], 'iron')
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)): lathe(m, [(0, -1.27), (.014, -1.25), (.010, -1.21)], (X + a * .125, b * .125, 0), 'iron', 4)
    return m
def lanterns():
    u = Unit(); L = lantern()
    for side, y, reach, z in S.LAMPS: g = 1 if side == 'W' else -1; x = S.wx(y) if g > 0 else S.ex(y); u.put('lantern', L, x + g * (reach - 1.55), y, z + S.lift(y, y), 0 if g > 0 else 180)
    return u
