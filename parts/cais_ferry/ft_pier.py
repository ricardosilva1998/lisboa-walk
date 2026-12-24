# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Dock 3: covered gallery on its concrete beams, truss gangway, pontoon with hut, piles, lamps, bitts, the opening to the boat; docks 1, 2 and 4 as simple shapes made by the same functions.
Photos: 152 and 153 gallery and gangway, 49 and 150 whole pier, 44 deck, 206 lamps."""
from fframe import *
CLADZ = -4.28                                                                                           # lower edge of the metal skirt under the gallery's roof
TILE = (.40, .415, .43)
def clad(m, a, b, z0, z1, eye, tint=TILE, shade=None):
    """Upright metal boards 30 cm wide."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); patch(m, (*a, z0), (*b, z0), (*b, z1), (*a, z1), 'cf_clad', (*eye, z0), tint, 2.4, shade, lambda s, t, z: (((s - a[0]) * d[0] + (t - a[1]) * d[1]) / 2.4, z / 2.4))
def gallery(m, s0, s1, t0, t1, lite=False):
    """From the building (t0) to the river end (t1). The long sides are open between the columns."""
    n = max(1, round((t0 - t1) / 4.)); T = np.linspace(t0 - .18, t1 + .18, n + 1); dark = lambda s, t, z=0: .62 + .1 * math.sin(t)
    patch(m, (s0, t0, FLOOR), (s1, t0, FLOOR), (s1, t1, FLOOR), (s0, t1, FLOOR), 'cf_deck', (s0, t0, 9), (.25, .25, .25), 1.5, lambda s, t, z: .72 + .20 * min(1, min(s - s0, s1 - s) / 1.5 * -1 + 1))
    bx(m, s0 - .12, s1 + .12, t1 - .12, t0, LOWTOP - .06, LOWTOP, 'cf_steel', (.34, .35, .36)); patch(m, (s0, t0, -3.62), (s1, t0, -3.62), (s1, t1, -3.62), (s0, t1, -3.62), 'cf_dark', (s0, t0, -9), (.075, .078, .083), 2., dark)
    for s, u in ((s0, -1), (s1, 1)):
        clad(m, (s + u * .10, t0), (s + u * .10, t1 - .10), CLADZ, LOWTOP - .06, (s + u * 9, 0)); clad(m, (s - u * .10, t0), (s - u * .10, t1), CLADZ, -3.62, (s - u * 3, (t0 + t1) / 2), tuple(q * .55 for q in TILE)); quad_ = [(s - u * .10, t0, CLADZ), (s + u * .10, t0, CLADZ), (s + u * .10, t1 - .1, CLADZ), (s - u * .10, t1 - .1, CLADZ)]; see(m, quad_, 'cf_steel', (s, t0, -9), (.20, .17, .14))
        cwall(m, (s + u * .06, t0), (s + u * .06, t1), FLOOR - 1.0, FLOOR - .04, (s + u * 9, 0), (.50, .44, .34), shade=lambda s, t, z: .78 + .22 * (z - FLOOR + 1.) + .10 * noise(t, z, 1.1)); see(m, [(s + u * .06, t0, FLOOR - 1.), (s - u * .34, t0, FLOOR - 1.), (s - u * .34, t1, FLOOR - 1.), (s + u * .06, t1, FLOOR - 1.)], 'concrete', (s, t0, -20), (.2, .18, .14))
        bx(m, min(s + u * .10, s - u * .32), max(s + u * .10, s - u * .32), t1 - .05, t0, FLOOR - .04, FLOOR + .015, 'cf_steel', (.18, .18, .175), .004)      # the pale metal sill under the rail
        for i, t in enumerate(T): bx(m, s - .17, s + .17, t - .15, t + .15, FLOOR + .015, CLADZ + .02, 'cf_steel', (.08, .085, .09), .012)
        if not lite:
            for a, b in zip(T, T[1:]): rail(m, [(s - u * .02, a - .17, FLOOR + .015), (s - u * .02, b + .17, FLOOR + .015)], side=1 if u > 0 else -1)
            for t in T[1:-1:2]: tube(m, [(s + u * .21, t + .24, LOWTOP - .25), (s + u * .21, t + .24, FLOOR - .10), (s + u * .22, t + .24, FLOOR - .22), (s + u * .52, t + .24, FLOOR - .32)], .05, 'cf_steel', 10, True, (.16, .17, .17))
            for t in (T[0] - 2, T[-1] + 2): bx(m, min(s + u * .10, s + u * .34), max(s + u * .10, s + u * .34), t - .13, t + .13, -3.42, -3.30, 'cf_steel', (.10, .105, .11), .03)      # hooded lamps
        else: [rod(m, (s, t0, FLOOR + k), (s, t1, FLOOR + k), .025, INOX) for k in (.55, 1.0)]
    clad(m, (s0 - .10, t1 - .10), (s1 + .10, t1 - .10), CLADZ + .1, LOWTOP - .06, (s0, t1 - 9)); clad(m, (s0, t1 + .02), (s1, t1 + .02), CLADZ + .1, -3.62, (s0, t1 + 9), tuple(q * .5 for q in TILE)); see(m, [(s0, t1 - .1, CLADZ + .1), (s1, t1 - .1, CLADZ + .1), (s1, t1 + .02, CLADZ + .1), (s0, t1 + .02, CLADZ + .1)], 'cf_steel', (s0, t1, -9), (.2, .17, .14))
    see(m, [(s0, t0, FLOOR - .30), (s1, t0, FLOOR - .30), (s1, t1, FLOOR - .30), (s0, t1, FLOOR - .30)], 'concrete', (s0, t0, -20), (.10, .095, .085))
    for t in (t1 + .45, (t0 + t1) / 2 - .6):                                                             # the heavy piers in the water
        for a, b in (((s0 - .06, t - .45), (s1 + .06, t - .45)), ((s0 - .06, t + .45), (s1 + .06, t + .45)), ((s0 - .06, t - .45), (s0 - .06, t + .45)), ((s1 + .06, t - .45), (s1 + .06, t + .45))):
            m_ = ((s0 + s1) / 2, t); e = ((a[0] + b[0]) / 2 * 2 - m_[0], (a[1] + b[1]) - m_[1]); cwall(m, a, b, -11.6, FLOOR - .3 if a[1] == b[1] else FLOOR - 1., e, (.46, .41, .33), shade=lambda s, t, z: .16 + .84 * max(0, min(1, (z + 9.7) / 1.9)))
    if lite: return
    cwall(m, (s0 - .06, t1), (s1 + .06, t1), FLOOR - 1.0, FLOOR - .04, ((s0 + s1) / 2, t1 - 9), (.50, .44, .34), shade=lambda s, t, z: .85)
    for t in (T[:-1] + T[1:]) / 2:
        for s in (s0 + 1.9, s1 - 1.9): bx(m, s - .62, s + .62, t - .05, t + .05, -3.68, -3.622, 'cf_steel', (.5, .5, .49)); see(m, [(s - .58, t - .04, -3.682), (s + .58, t - .04, -3.682), (s + .58, t + .04, -3.682), (s - .58, t + .04, -3.682)], 'cf_lamp', (s, t, -9))
    for a, b in ((s0 + .17, GW0 - .02), (GW1 + .02, s1 - .17)): rail(m, [(a, t1 + .06, FLOOR + .015), (b, t1 + .06, FLOOR + .015)], lean=0)
def gangway(m, s0, s1, t0, t1, z, lite=False):
    """Two steel trusses with a deck between them; z(t): height of the deck."""
    n = 12; T = np.linspace(t0, t1, n + 1); G = (.15, .165, .175); H = 2.18
    def along(sa, sb, z0, z1, tint, mat='cf_steel', a=t0, b=t1): P = [(s, t, z(t) + h) for t in (a, b) for s, h in ((sa, z0), (sb, z0), (sb, z1), (sa, z1))]; solid(m, P, SIX, mat, tint)
    for s, u in ((s0, 1), (s1, -1)):
        a, b = sorted((s, s + u * .16)); along(a, b, -.10, .10, G); along(a, b, H - .16, H, G); c = s + u * .08
        for i, t in enumerate(T):
            bx(m, c - .055, c + .055, t - .06, t + .06, z(t) + .09, z(t) + H - .14, 'cf_steel', G)
            if i < n:
                p, q = ((T[i], .10), (T[i + 1], H - .16)) if i % 2 == 0 else ((T[i], H - .16), (T[i + 1], .10)); A, B = np.array((c, p[0], z(p[0]) + p[1])), np.array((c, q[0], z(q[0]) + q[1])); d = (B - A) / np.linalg.norm(B - A); w = np.cross(d, (1, 0, 0)) * .05; k = np.array((.04, 0, 0)); solid(m, [A - k - w, A + k - w, A + k + w, A - k + w, B - k - w, B + k - w, B + k + w, B - k + w], SIX[2:], 'cf_steel', tuple(q_ * .93 for q_ in G))
        for h in ((.35, 1.0) if lite else (.2, .38, .56, .74, 1.0)): r = .022 if h > .9 else .010; rod(m, (s + u * .22, t0, z(t0) + h), (s + u * .22, t1, z(t1) + h), r, TUBE if h > .9 else INOX, n=8)
        if not lite: along(*sorted((s + u * .165, s + u * .18)), .02, .14, (.30, .31, .32))
    P = [(s, t, z(t)) for t in T for s in (s0 + .1, s1 - .1)]; m.add(P, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], 'cf_deck', tint=(.36, .37, .38), uv=[(s / 2.4, t / 2.4) for s, t, _ in P]); m.add([(s, t, h - .08) for s, t, h in P], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'cf_steel', tint=(.13, .14, .15))
    v = np.array([m.v[a] for a in m.f[-2 * n]]); assert np.cross(v[1] - v[0], v[2] - v[0])[2] > 0, 'gangway deck looks down'
    if lite: return
    for t in np.arange(t1 + .5, t0 - .2, .5): bx(m, s0 + .3, s1 - .3, t - .018, t + .018, z(t) - .01, z(t) + .011, 'cf_steel', (.33, .33, .31), back=False)
    for t in T[:-1]: bx(m, s0 + .1, s1 - .1, t - .05, t + .05, z(t) - .24, z(t) - .08, 'cf_steel', tuple(q * .7 for q in G))
def pontoon(m, main, strip, lite=False):
    """Flat steel barge with a longer strip on its river side; black hull, rust and weed at the water."""
    a0, a1, tb, ta = main; b0, b1, tc, _ = strip; out = [(b0, tc), (b1, tc), (b1, tb), (a1, tb), (a1, ta), (a0, ta), (a0, tb), (b0, tb)]
    grime = lambda s, t, z: (.75 + .25 * min(1, (z - WATER) / .9)) * (1 + .25 * noise(s + t, z, .7))
    for i, (p, q) in enumerate(zip(out, out[1:] + out[:1])):
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = np.subtract(q, p); e = (mid[0] + d[1], mid[1] - d[0]); k = .10
        for f, g, h in [((p[0], tc), (OPEN0, tc), k), ((OPEN0, tc), (OPEN1, tc), 0), ((OPEN1, tc), (q[0], tc), k)] if i == 0 and p[0] < OPEN0 < q[0] else [(p, q, k)]: patch(m, (*f, -9.72), (*g, -9.72), (*g, DECK + h), (*f, DECK + h), 'cf_deck', (*e, -9), (.085, .088, .10), 1.4, grime, lambda s, t, z: ((s + t) / 2.4, z / 2.4))
        patch(m, (*p, -11.), (*q, -11.), (*q, -9.72), (*p, -9.72), 'cf_rust', (*e, -9), (.75, .85, .55), 2.4, None, lambda s, t, z: ((s + t) / 2, z / 2))
        if i != 0:                                                                                       # low coaming, none on the boarding side
            l = np.hypot(*d); u = d / l; w = np.array((-u[1], u[0])); Q = [tuple(np.array(p) + u * x + w * y) for x, y in ((0, 0), (l, 0), (l, .12), (0, .12))]; see(m, [(*x, DECK + k) for x in Q], 'cf_steel', (*mid, 0), (.10, .10, .11)); see(m, [(*Q[3], DECK), (*Q[2], DECK), (*Q[2], DECK + k), (*Q[3], DECK + k)], 'cf_steel', (mid[0] + w[0] * 3, mid[1] + w[1] * 3, DECK), (.12, .12, .12))
    for p, q in [(b0, OPEN0), (OPEN1, b1)] if b0 < OPEN0 < b1 else [(b0, b1)]:                             # lip along the river edge, none in the opening: the boat's gate lies 3 cm over the deck there
        see(m, [(p, tc, DECK + .1), (q, tc, DECK + .1), (q, tc + .10, DECK), (p, tc + .10, DECK)], 'cf_steel', (p, tc, 9), (.17, .17, .17))
        for x, u in ((OPEN0, 1), (OPEN1, -1)):
            if x in (p, q): see(m, [(x, tc, DECK), (x, tc + .10, DECK), (x, tc, DECK + .1)], 'cf_steel', (x + u, tc, DECK), (.17, .17, .17))
    wear = lambda s, t, z=0: 1 + .22 * noise(s, t, 3.1) + .12 * noise(t, s, .9)
    for s0, s1, t0, t1 in (main, strip): patch(m, (s0, t0, DECK), (s1, t0, DECK), (s1, t1, DECK), (s0, t1, DECK), 'cf_deck', (s0, t0, 9), (.33, .335, .335), 1.8, wear, lambda s, t, z: (s / 2.4, t / 2.4))
    for s, t in ((a0 - 2.1, tb + 1.7), (a1 + 2.1, tb + 1.7)): pile(m, s, t)
YELLOW = (104.6, 121.4, -47.1, -42.3)
def pile(m, s, t):
    """Steel tube 1.05 m thick that the pontoon rides on, with its collar."""
    n = L(28, 10); w = np.arange(n) * math.tau / n; Z = L([-12, -10.2, -9.6, -8.8, -7.5, -6.2, -4.75], [-12, -9.6, -4.75]); V = [(s + .525 * math.cos(q), t + .525 * math.sin(q), z) for z in Z for q in w]; c = [tuple(k * (.55 if z < -9.7 else 1) * (1 + .10 * math.sin(3 * q + z)) for k in ((.75, .95, .55) if z < -9.7 else (1, 1, 1))) for z in Z for q in w]
    m.add(V, [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(Z) - 1) for i in range(n)], 'cf_rust', True, c, [(i / n * 1.65, z / 2) for z in Z for i in range(n)]); m.add([(s + .525 * math.cos(q), t + .525 * math.sin(q), Z[-1]) for q in w], [list(range(n))], 'cf_rust', tint=(.8, .8, .8))
    if FAR: return
    for z in (DECK - .25, DECK + .16): lathe(m, [(.60, 0), (.72, .02), (.72, .12), (.60, .14)], (s, t, z), 'cf_steel', 28, (.09, .09, .10))
def collars(m):
    """Arms that hold the two piles to the hull."""
    for s, u in ((MAIN[0] - 2.1, 1), (MAIN[1] + 2.1, -1)):
        for t in (-45.2, -44.0): bx(m, *sorted((s + u * .62, s + u * 2.15)), t - .09, t + .09, DECK - .22, DECK + .26, 'cf_steel', (.09, .09, .10), .02)
def boarding(m):
    """The yellow area with its plates, flat to the edge in the opening (the ferry folds its own gate down onto it), a handrail on either side."""
    a, b, t0, t1 = YELLOW; ch = lambda s, t, z=0: 1 + .20 * noise(s, t, 2.2) - .18 * math.exp(-((s - 113.7) / 2.4) ** 2) * (1 if t < -44 else .7); S = np.arange(a, b + .1, 2.4); TT = np.linspace(t0, t1, 3)
    for p, q in zip(S, S[1:]):
        for u, v in zip(TT, TT[1:]):
            patch(m, (p + .01, u + .01, DECK + .008), (q - .01, u + .01, DECK + .008), (q - .01, v - .01, DECK + .008), (p + .01, v - .01, DECK + .008), 'cf_yellow', (p, u, 9), (1, 1, 1), 1.2, ch, lambda s, t, z: (s / 2.4, t / 2.4))
    patch(m, (OPEN0, -48.09, DECK + .008), (OPEN1, -48.09, DECK + .008), (OPEN1, t0 - .01, DECK + .008), (OPEN0, t0 - .01, DECK + .008), 'cf_yellow', (OPEN0, t0, 9), (.95, .95, .95), 1.2, ch, lambda s, t, z: (s / 2.4, t / 2.4))
    for s in (OPEN0 - .10, OPEN1 + .10): p, q = -45.1, -47.5; [rod(m, (s, p, DECK + h), (s, q, DECK + h), r, (.62, .62, .60), caps=True) for h, r in ((1., .024), (.52, .016))]; [rod(m, (s, y, DECK), (s, y, DECK + 1.), .022, (.62, .62, .60)) for y in (p, (p + q) / 2, q)]
def deckrails(m):
    """White tube rails on the land side and the ends (photos 49, 206)."""
    k = dict(tint=(.60, .605, .59), h=1.05, bars=(.12, .42, .72), post=1.6, lean=0, r=.026); a0, a1, tb, ta = MAIN; b0, b1, tc, _ = STRIP_; i = .13
    for q in ([(a0 + i, ta - i, DECK), (GW0 - .35, ta - i, DECK)], [(GW1 + .35, ta - i, DECK), (a1 - i, ta - i, DECK), (a1 - i, tb + .0, DECK)], [(a0 + i, tb, DECK), (a0 + i, ta - i, DECK)], [(b0 + i, tc + .5, DECK), (b0 + i, tb - i, DECK), (a0, tb - i, DECK)], [(a1, tb - i, DECK), (b1 - i, tb - i, DECK), (b1 - i, tc + .5, DECK)]): rail(m, q, **k)
    for s, u in ((GW0 - .35, -1), (GW1 + .35, 1)): rail(m, [(s, ta - i, DECK), (s, GFOOT - .1, DECK)], **k)
def hut(m):
    """White cabin with dark windows and a flat roof that sticks out (photos 49, 153)."""
    s0, s1, t0, t1 = HUT; z0, z1 = DECK + .10, DECK + 2.35; w = (.62, .63, .61); bx(m, s0 - .06, s1 + .06, t0 - .06, t1 + .06, DECK, z0, 'cf_steel', (.08, .08, .085)); bx(m, s0 - .28, s1 + .28, t0 - .28, t1 + .28, z1, z1 + .13, 'cf_steel', (.58, .59, .57), .02)
    wins = dict(e=[(.25, .85, 1.1, 1.95), (1.0, 2.1, 1.1, 1.95)], w=[(.3, 2.0, 1.1, 1.95)], s=[(.3, 1.5, 1.1, 1.95), (1.65, 2.9, 1.1, 1.95)], n=[(1.7, 3.0, 1.1, 1.95)])
    for k, a, b, e in (('e', (s0, t0), (s0, t1), (-1, 0)), ('w', (s1, t0), (s1, t1), (1, 0)), ('s', (s0, t0), (s1, t0), (0, -1)), ('n', (s0, t1), (s1, t1), (0, 1))):
        l = math.dist(a, b); d = np.subtract(b, a) / l; H = [(p, q, z0 + u - .1, z0 + v - .1) for p, q, u, v in wins[k] if q < l - .1]; ey = (a[0] + e[0] * 3, a[1] + e[1] * 3); cwall(m, a, b, z0, z1, ey, w, H, lambda s, t, z: .82 + .18 * min(1, (z - z0) / .8) + .05 * noise(s * 3 + t, z, .4), 'cf_clad', 1.2)
        for p, q, u, v in H:
            A, B = np.array(a) + d * p, np.array(a) + d * q; o = -np.array(e) * .06; see(m, [(*(A + o), u), (*(B + o), u), (*(B + o), v), (*(A + o), v)], 'glass', (*ey, u))
            for X, Y, z, y in ((A, B, u, u), (A, B, v, v), (A, A, u, v), (B, B, u, v)): c = (A + B) / 2; see(m, [(*X, z), (*(Y if z == y else X), y), (*((Y if z == y else X) + o), y), (*(X + o), z)], 'cf_steel', (*c, (u + v) / 2), (.30, .31, .31))
    bx(m, s0 + .35, s0 + 1.2, t1, t1 + .035, z0, z0 + 2.0, 'cf_steel', (.50, .52, .53), .01); bx(m, s0 + 1.08, s0 + 1.12, t1 + .035, t1 + .08, z0 + .95, z0 + 1.1, 'cf_steel', BLACK)
HUT = (123.4, 126.7, -45.4, -43.0)
BITTS = [(93., -47.72), (100.5, -47.2), (107.6, -47.2), (119.8, -47.2), (127.4, -47.72), (134.4, -47.72)]; BOXES = [(97.2, -47.2), (130.6, -47.4)]      # beside the ferry (s 94.6 to 123.8) nothing stands within 0.5 m of the river face
def cleat(m):
    """Black horned bitt with a rope round its foot (photo 44)."""
    c = (.032, .032, .035); bx(m, -.42, .42, -.19, .19, 0, .035, 'cf_steel', (.06, .06, .06), .01)
    for x in (-.2, .2): lathe(m, [(.13, .03), (.095, .10), (.09, .30), (.11, .36)], (x, 0, 0), 'cf_steel', 14, c)
    tube(m, [(-.50, 0, .385), (-.42, 0, .395), (-.2, 0, .38), (.2, 0, .38), (.42, 0, .395), (.50, 0, .385)], [.05, .07, .078, .078, .07, .05], 'cf_steel', 10, True, c); w = np.linspace(0, 4 * math.tau, 60); tube(m, [((.36 + .012 * math.sin(3 * q)) * math.cos(q), (.22 + .012 * math.cos(2 * q)) * math.sin(q), .06 + .035 * q / math.tau) for q in w], .021, 'cf_steel', 5, True, (.30, .25, .17))
def post(m):
    """Black tapering bollard box beside the berth (photo 44, left)."""
    P = lambda k, z: [(-k, -k * .8, z), (k, -k * .8, z), (k, k * .8, z), (-k, k * .8, z)]; V = P(.34, 0) + P(.34, .35) + P(.17, .82) + P(.17, .92); m.add(V, [[a * 4 + i, a * 4 + (i + 1) % 4, a * 4 + 4 + (i + 1) % 4, a * 4 + 4 + i] for a in range(3) for i in range(4)] + [[12, 13, 14, 15]], 'cf_steel', tint=(.03, .03, .032))
def fender(m):
    """Black rubber upright on the river face (assumed: no photo shows it)."""
    bx(m, -.16, .16, -.24, 0, -1.30, -.06, 'cf_dark', (.02, .02, .021), .06); [bx(m, -.19, .19, -.14, 0, z, z + .05, 'cf_steel', (.10, .08, .07)) for z in (-1.0, -.35)]
def lamp(m):
    """Thin pale post with a curved head, 4.2 m (photo 206)."""
    c = (.44, .455, .46); lathe(m, [(.11, 0), (.11, .03), (.055, .05), (.05, .5), (.036, 3.95)], (0, 0, 0), 'cf_steel', 10, c); q = np.linspace(0, math.pi / 2, 7); tube(m, [(0, -.30 * (1 - math.cos(a)), 3.93 + .27 * math.sin(a)) for a in q] + [(0, -.75, 4.22)], .028, 'cf_steel', 8, True, c); bx(m, -.10, .10, -1.18, -.62, 4.17, 4.25, 'cf_steel', (.30, .31, .32), .02); see(m, [(-.07, -1.14, 4.168), (.07, -1.14, 4.168), (.07, -.72, 4.168), (-.07, -.72, 4.168)], 'cf_lamp', (0, -.9, 0))
    for u in (-1, 1): lathe(m, [(.03, 0), (.04, .10), (.12, .26), (.125, .27)], (0, 0, 0), 'cf_steel', 10, (.5, .5, .48)); k = 40; m.v[-k:] = [(u * (z + .05), y, 3.25 + x) for x, y, z in m.v[-k:]]; m.f[-30:] = [f[::-1] for f in m.f[-30:]] if u > 0 else m.f[-30:]
def lifebuoy(m):
    """Red and white ring on its board, seen from +t."""
    n, k = 28, 9; V, C = [], []
    for i in range(n):
        a = i * math.tau / n; w = (.60, .60, .57) if i % 7 in (0,) else (.55, .045, .02)
        for j in range(k): b = j * math.tau / k; r = .28 + .062 * math.cos(b); V.append((r * math.cos(a), .10 + .05 * math.sin(b), .46 + r * math.sin(a))); C.append(w)
    f = [[i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j] for i in range(n) for j in range(k)]; m.add(V, f, 'cf_steel', True, C); bx(m, -.36, .36, 0, .03, .06, .86, 'cf_steel', (.55, .56, .54), .01)
def small(m):
    put_ = lambda *a, **k: plaque(m, *a, **k); s0, s1, t0, t1 = HUT
    put_('dock3', '+t', t1, 126.05, DECK + 1.6 + .45, DECK + 1.6 + .45 + .26); put_('notice2', '-s', s0, -45.1, DECK + 1.25, DECK + 1.65)
    for s in (GW0 - .35, GW1 + .35): plaque(m, 'notice2', '-t', GFOOT - .1, s, DECK + 1.12, DECK + 1.52); rod(m, (s, GFOOT - .1, DECK), (s, GFOOT - .1, DECK + 1.54), .02, (.55, .56, .55))
    see(m, [(GW0 + .2, GFOOT, DECK + .062), (GW1 - .2, GFOOT, DECK + .062), (GW1 - .2, -41.5, DECK + .008), (GW0 + .2, -41.5, DECK + .008)], 'cf_yellow', (103, -41, 9), (.9, .9, .9)); see(m, [(GW0 + .1, GEND, FLOOR + .012), (GW1 - .1, GEND, FLOOR + .012), (GW1 - .1, GEND - .36, FLOOR + .012), (GW0 + .1, GEND - .36, FLOOR + .012)], 'cf_deck', (103, -12, 9), (.5, .51, .52))
    bx(m, 110.0, 110.8, -39.75, -39.45, DECK, DECK + .72, 'cf_steel', (.42, .04, .03), .02); put(m, 'fire', '-t', -39.752, 110.4, DECK + .25, DECK + .6)      # red box with the hose
def pieces(b):
    b.piece('ft_gallery', lay(lambda m: gallery(m, GAL0, GAL1, GLASS, GEND)), cell=0); b.piece('ft_gangway', lay(lambda m: gangway(m, GW0, GW1, GEND - .3, GFOOT, gangz)), cell=0); b.piece('ft_pontoon', lay(lambda m: pontoon(m, MAIN, STRIP_), hut, collars, boarding, *([] if FAR else [deckrails, small])), cell=0)
    if not FAR:
        b.copies('ft_cleat', here(cleat), [spot(*q, DECK) for q in BITTS]); b.copies('ft_post', here(post), [spot(*q, DECK) for q in BOXES]); b.copies('ft_fender', here(fender), [spot(s, STRIP_[2], DECK) for s in (92, 95.4, 98.8, 102.2, 105.6, 109, 118.4, 121.8, 125.2, 128.6, 132, 135.4)])
        b.copies('ft_buoy', here(lifebuoy), [spot(99.2, -39.42, DECK + .12, 180), spot(118.5, -39.42, DECK + .12, 180)])
    b.copies('ft_plamp', here(lamp), [spot(*q) for q in ((98.6, -39.7, DECK), (116.2, -39.7, DECK), (129.6, -39.7, DECK))] if not FAR else [spot(116.2, -39.7, DECK)])
    lite = []
    for s0, s1, main, strip in ((*PIERS['p1'], (-23.4, 11.6, -46.3, -39.1), (-28.4, 16.9, -48.1, -46.3)), (*PIERS['p2'], (36.4, 71.3, -46.3, -39.1), (31.6, 76.2, -48.1, -46.3))):
        c = (s0 + s1) / 2; lite += [lambda m, a=s0, b_=s1: gallery(m, a, b_, GLASS, GEND, True), lambda m, c=c: gangway(m, c - 1.8, c + 1.8, GEND - .3, GFOOT, gangz, True), lambda m, p=main, q=strip: pontoon(m, p, q, True)]
    lite += [lambda m: gangway(m, 184.4, 188.0, -3.5, -38.4, lambda t: float(np.interp(t, [-39, -3.5], [DECK + .06, FLOOR])), True), lambda m: pontoon(m, (173.4, 203.3, -46.6, -36.3), (172.9, 203.8, -48.4, -46.6), True), pier4]
    b.piece('ft_piers', lay(*lite), cell=0); hs = [(-8.5, -43.), (62.5, -43.), (190.5, -42.)]; b.copies('ft_huts', here(lambda m: (bx(m, -1.6, 1.6, -1.2, 1.2, 0, 2.3, 'cf_steel', (.6, .61, .59)), bx(m, -1.61, 1.61, -.9, .9, 1.1, 1.9, 'glass'), bx(m, -1.3, 1.3, -1.21, 1.21, 1.1, 1.9, 'glass'), bx(m, -1.9, 1.9, -1.5, 1.5, 2.3, 2.42, 'cf_steel', (.58, .59, .57)))), [spot(s, t, DECK) for s, t in hs])
def pier4(m):
    """The bent open gallery to the fourth dock, on three round posts (photo 49)."""
    A, B = np.array([(172.8, 23.4), (189.6, 3.2), (189.6, -3.4)]), np.array([(165.9, 17.1), (182.6, -1.6), (182.6, -3.4)])
    for i in range(2):
        q = [A[i], A[i + 1], B[i + 1], B[i]]; see(m, [(*p, FLOOR) for p in q], 'cf_floor', (180, 9, 9), (.38, .38, .38)); see(m, [(*p, FLOOR - .6) for p in q], 'concrete', (180, 9, -30), (.12, .11, .10))
        for P, e in ((A, 1), (B, -1)):
            d = P[i + 1] - P[i]; o = np.array((d[1], -d[0])) * (-e); eye = (*(P[i] + d / 2 + (P[i] - (B if e > 0 else A)[i]) * 2), FLOOR); see(m, [(*P[i], FLOOR - .7), (*P[i + 1], FLOOR - .7), (*P[i + 1], FLOOR), (*P[i], FLOOR)], 'concrete', eye, (.42, .39, .33)); [rod(m, (*P[i], FLOOR + h), (*P[i + 1], FLOOR + h), r, (.36, .40, .43)) for h, r in ((.5, .03), (1.0, .035), (2.2, .08))]
            n = max(1, round(np.hypot(*d) / 2.4))
            for k in range(n + 1): p = P[i] + d * k / n; rod(m, (*p, FLOOR), (*p, FLOOR + 2.2), .05, (.36, .40, .43), n=6)
    for s in (183.2, 186.1, 189.0): lathe(m, [(.4, -12), (.4, FLOOR - 1.0)], (s, -2.6, 0), 'concrete', L(14, 8), (.17, .15, .13))
    bx(m, 182.3, 189.9, -3.5, -1.7, FLOOR - 1.1, FLOOR - .55, 'concrete', (.42, .39, .33))
def _walls():
    r = []; z = FLOOR; d = DECK; a0, a1, tb, ta = MAIN; b0, b1, tc, _ = STRIP_
    for s in (GAL0 + .05, GAL1 - .05): r += both((s, GLASS), (s, GEND), z - 1, z + 1.1)
    for a, b in ((GAL0, GW0 + .2), (GW1 - .2, GAL1)): r += both((a, GEND + .06), (b, GEND + .06), z - 1, z + 1.1)
    for s in (GW0 + .2, GW1 - .2): r += both((s, GEND), (s, GFOOT - .1), d - .5, z + 1.1)
    i = .13; P = [(GW0, ta - i), (a0 + i, ta - i), (a0 + i, tb - i), (b0 + i, tb - i), (b0 + i, tc + .15), (OPEN0, tc + .15)]; Q = [(GW1, ta - i), (a1 - i, ta - i), (a1 - i, tb - i), (b1 - i, tb - i), (b1 - i, tc + .15), (OPEN1, tc + .15)]
    for l in (P, Q):
        for a, b in zip(l, l[1:]): r += both(a, b, d - .5, d + 1.1)
    for s in (OPEN0 - .1, OPEN1 + .1): r += both((s, -45.1), (s, tc), d - .5, d + 1.3)
    for s in (GW0 - .35, GW1 + .35): r += both((s, ta - i), (s, GFOOT - .1), d - .5, d + 1.1)
    return r + ring(*HUT, d - .5, d + 2.4) + ring(110.0, 110.8, -39.75, -39.45, d - .5, d + .8)
WALLS = _walls(); SEA_DOOR = both((OPEN0 - .1, -48.05), (OPEN1 + .1, -48.05), DECK - .5, DECK + 1.5)      # shut while no boat lies there: near.js
POSTS = [(*q, .35, DECK - .5, DECK + .45) for q in BITTS] + [(*q, .33, DECK - .5, DECK + .95) for q in BOXES] + [(s, -39.7, .1, DECK - .5, DECK + 4) for s in (98.6, 116.2, 129.6)]
def ground():
    """Floors for the feet: [(corners with heights, kind of ground)...]"""
    q = lambda s0, s1, t0, z0, t1, z1: [(s0, t0, z0), (s1, t0, z0), (s1, t1, z1), (s0, t1, z1)]
    return [(q(GAL0, GAL1, GEND - .3, FLOOR, GLASS, FLOOR), 'steps'), (q(GW0, GW1, GFOOT, gangz(GFOOT), GEND - .3, FLOOR), 'steps'), (q(GW0, GW1, -41.5, DECK, GFOOT, gangz(GFOOT)), 'steps'), (q(MAIN[0], MAIN[1], MAIN[2], DECK, MAIN[3], DECK), 'steps'), (q(STRIP_[0], STRIP_[1], STRIP_[2], DECK, STRIP_[3], DECK), 'steps')]
