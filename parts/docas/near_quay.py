# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version, step 1: promenade, terrace deck with its rail, sloping quay walls with coping, stairs, drains and bollards, globe lamps (photos 5, 18, 21, 28, 42)."""
import math, random
import numpy as np
from kit import *
import build as B
O, U, V, DECK, GROUND, WATER = B.O, B.U, B.V, B.DECK, B.GROUND, B.WATER
def rowed(p, z=None): """Project metres to the row frame."""; d = np.asarray(p, float)[..., :2] - O; return np.stack([-(d @ V), d @ U], -1)
Z0, Z1 = -6.37, -6.60                                        # pavement at the houses and at the deck
def pavement(o): return Z0 + (Z1 - Z0)*min(1, max(0, o/8.7))
def promenade():
    m = Mesh(); y0, y1, a, b, z = DECK; r = random.Random(3)
    tread = lambda p: mul(aged((1., .97, .93), .20, 1.)(p), .80 if p[0] < .7 else 1.06 if 4 < p[0] < 7.5 else .95)                     # grime along the fronts, a paler trodden way
    flat(m, -.26, 8.62, -6, 250, lambda o, y: pavement(o), 'paving', tread, 1.25); flat(m, 8.62, 9.7, 249.2, 262, lambda o, y: Z1, 'paving', tread, 1.25); flat(m, -.1, 8.62, 250, 262, lambda o, y: pavement(o), 'paving', tread, 1.25)
    flat(m, -.9, -.26, 221, 249.5, lambda o, y: Z0, 'paving', tread, 1.25)          # under the glass gables, which stand back
    y = -6.
    while y < 249: ln = r.uniform(.75, 1.35); bx(m, 8.62, 8.98, y + .004, min(249.2, y + ln) - .004, Z1 - .2, Z1 + .012 + r.uniform(-.004, .004), 'concrete', mul(T['stone'], r.uniform(.72, .98)), .012, False); y += ln      # border stones before the deck
    for y in np.arange(6, 249, 21.): y += r.uniform(-3, 3); g = 1.4 + r.random()*4; q = pavement(g); bx(m, g, g + .62, y, y + .62, q - .05, q + .006, 'rust', (.55, .52, .50)); [bx(m, g + .07 + i*.1, g + .11 + i*.1, y + .06, y + .56, q, q + .012, 'rust', (.8, .75, .7), 0, False) for i in range(5)]      # drain covers
    return m
GATE = 229.2                                                 # here the gangway leaves the deck
def deck():
    m = Mesh(); y0, y1, a, b, z = DECK; r = random.Random(8); edge = aged((.36, .42, .38), .22, 2., (z - .55, z - .1), (.62, .50, .40))
    flat(m, a, b - .12, y0, y1, lambda o, y: z + .003*math.sin(y*1.9), 'plank', aged((1.02, 1., .97), .30, 4.), .95)
    flat(m, a - .3, b - .3, y0, y1, z - .42, 'steel', (.16, .17, .16), 5., False)
    prof = [(b - .30, z - .5), (b - .02, z - .5), (b - .02, z - .455), (b - .16, z - .44), (b - .16, z - .07), (b, z - .055), (b, z + .012), (b - .13, z + .012)]          # I-shaped edge beam
    ys = np.linspace(y0, y1, 160); grid(m, [[(o, y, h) for o, h in prof] for y in ys], 'steel', edge)
    for y, g in ((y0, -1), (y1, 1)): bx(m, a, b - .02, min(y, y + g*.12), max(y, y + g*.12), z - .5, z + .012, 'steel', edge)
    for k, y in enumerate(np.arange(y0 + 2.5, y1, 5.25)):
        t = mul(T['pale'], r.uniform(.78, 1.12)); bar(m, (b - .75, y, z - .42), (b - 3.3, y, z - 2.75), .30, .22, 'steel', aged(t, .15, k, (z - 2.8, z - 1.7), (.55, .36, .26))); bx(m, b - 3.6, b - 2.95, y - .32, y + .32, z - 2.95, z - 2.72, 'rust', (.9, .9, .9)); bx(m, a, b - .16, y - .08, y + .08, z - .74, z - .42, 'steel', T['steel'])
        for s in (-1, 1): g = b - 1.5 + .25*s; mark(m, 5 if (k + s) % 3 else 4, [(b - 2.9 + s*.0, y - .152*s, z - 2.5), (b - 2.1, y - .152*s, z - 1.85), (b - 2.1, y - .152*s, z - 1.6), (b - 2.9, y - .152*s, z - 2.2)][::s]) if r.random() < .6 else None
        if k % 2 == 0: turned(m, [(.02, z - .33), (.10, z - .32), (.13, z - .27), (.13, z - .22), (.02, z - .2)], (b - .10, y + 1.3, 0), 'steel', T['black'], 8)            # bulkhead lamp under the edge
        for q in range(2):
            if r.random() < .55: w = r.uniform(.5, 1.6); c = y + r.uniform(-2.4, 2.4); mark(m, 4, [(b - .017 - .14*0, c, z - .455), (b - .017, c + w, z - .455), (b + .004, c + w, z - .05), (b + .004, c, z - .05)])
    rail(m, [(a + .1, y0 + .06), (b - .07, y0 + .06), (b - .07, GATE - .8)], z, r); rail(m, [(b - .07, GATE + .8), (b - .07, y1 - .06), (a + .1, y1 - .06)], z, r); return m
def rail(m, pts, z, r, h=1.08, every=1.55, bars=4, tint=None):
    """Flat posts, a round handrail and thin bars (photos 5, 21). z: number or one height per point."""
    zz = z if np.ndim(z) else [z]*len(pts); c = tint or T['rail']
    for (p, a), (q, b) in zip(zip(pts, zz), zip(pts[1:], zz[1:])):
        p, q = np.array(p, float), np.array(q, float); ln = np.hypot(*(q - p)); n = max(1, round(ln/every)); d = (q - p)/ln; P = [(*(p + (q - p)*i/n), a + (b - a)*i/n) for i in range(n + 1)]
        for i, (x, y, w) in enumerate(P):
            t = aged(mul(c, r.uniform(.82, 1.1)), .12, i, (w, w + .35), (.62, .46, .36)); e = (*d, 0); bar(m, (x, y, w - .02), (x + r.uniform(-.006, .006), y + r.uniform(-.006, .006), w + h - .02), .012, .065, 'steel', t, e, False); bar(m, (x, y, w), (x, y, w + .014), .13, .13, 'rust', (.8, .75, .7), e)
        for s in range(0, n, 3):
            g = P[s], P[min(n, s + 3)]; sag = r.uniform(-.004, .004)
            for k in range(bars): f = (k + 1)/(bars + 1)*h; pipe(m, [(x, y, w + f + sag) for x, y, w in g], .009, 'steel', mul(c, 1.05), 4)
            pipe(m, [(x, y, w + h) for x, y, w in g], .024, 'steel', aged(mul(c, 1.12), .1, s), 7)
def lamps():
    m = Mesh()
    for i, y in enumerate(B.LAMPS):
        z = Z1; t = aged(T['black'], .3, i, (z, z + .5), (2.2, 1.7, 1.3)); turned(m, [(.17, 0), (.17, .05), (.12, .09), (.115, .42), (.075, .50), (.062, .55), (.058, 2.9), (.075, 2.93), (.075, 2.99), (.05, 3.02), (.05, 3.16), (.13, 3.22), (.13, 3.27), (.02, 3.3)], (8.45, y, z), 'steel', t, 10)
        turned(m, [(.10, 3.27), (.19, 3.33), (.255, 3.43), (.28, 3.56), (.262, 3.69), (.205, 3.79), (.11, 3.85), (.012, 3.865)], (8.45, y, z), 'globe', n=16)
    return m
def walls():
    """Sloping rubble all round the basin, uneven, with a dark wet foot; coping stones; paving behind."""
    p, mid, top = B.quay_line(); m = Mesh(); r = random.Random(12); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    at = lambda d: rowed(B.offset(p, mid + d)); foot, edge, cope, land = at(-2.2), at(1.35), at(1.85), at(4.4)
    def line(A, z, q):
        """Point at every distance q along the foot line."""
        return np.c_[[np.interp(q, s, A[:, k]) for k in (0, 1)]].T, np.interp(q, s, z) if np.ndim(z) else np.full(len(q), z)
    close = lambda q: -8 < rowed(np.array([np.interp(q, s, p[:, k]) for k in (0, 1)]))[0] < 30          # the wall one walks along, under the deck; the moles are seen from the water only
    hold = sorted({*s, *(q for i, q in enumerate(np.arange(0, s[-1], 1.0)) if close(q) or i % 2 == 0)}); hold = np.array([a for a, b in zip(hold, hold[1:] + [9e9]) if b - a > .12]); F, _ = line(foot, 0, hold); E, zt = line(edge, top, hold); C, _ = line(cope, 0, hold); G, _ = line(land, 0, hold); steps = np.r_[0, .22, .38, .47, .55, .64, .75, .87, 1.]; P, uv = [], []
    for i, u in enumerate(hold):
        row_, uu = [], []
        for t in steps: o, y = F[i] + (E[i] - F[i])*t; z = WATER - 2 + (zt[i] - WATER + 2)*t; k = .055*noise((o*1.9, y*1.9, z*1.9), 7)*(t < 1); row_.append((o + k, y + k*.6, z + k)); uu.append((u/5, t*(math.hypot(*(E[i] - F[i])) + 0)/5*1.35))
        P.append(row_); uv.append(uu)
    def tint(q):
        z = q[2] + .22*noise((q[0]*1.3, q[1]*1.3, 0), 3) + .10*noise((q[0]*4, q[1]*4, 0), 5); c = mul((1.12, 1.08, 1.0), 1 + .16*noise(q, 9))
        return mul(c, mix((.20, .185, .125), (.42, .36, .27), min(1, max(0, (z + 9.95)/.55))) if z < -9.4 else mix((.42, .36, .27), (1, 1, 1), min(1, (z + 9.4)/.75)))          # algae, brown tide zone, dry stone
    grid(m, P, 'rubble', tint, uv, True, True)
    deckside = lambda p: 20.2 < p[1] < 249.1 and p[0] < 15.2                      # there the deck lies on top
    q = 0.                                                   # coping stones of all lengths, now and then one out of line
    while q < s[-1] - .3:
        ln = min(r.choice((.7, .9, 1.1, 1.3, 1.6))*r.uniform(.9, 1.1)*(1 if close(q) else 1.5), s[-1] - q); (a, b), za = line(edge, top, np.array([q + .006, q + ln - .006])); (d, c), _ = line(cope, 0, np.array([q + ln - .006, q + .006])); q += ln; h = r.uniform(-.012, .012) - .30*deckside(a); t = mul(T['stone'], (r.uniform(.72, 1.05),)*3); out = r.uniform(-.02, .05)
        n = (a - c)/np.linalg.norm(a - c); a, b = a + n*(.05 + out), b + n*(.05 + out); lo = [(*k, w - .24) for k, w in zip((a, b, d, c), za[[0, 1, 1, 0]])]; up = [(*(k - n*.02*(j < 2)), w + .03 + h) for j, (k, w) in enumerate(zip((a, b, d, c), za[[0, 1, 1, 0]]))]; f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]
        k = np.cross(np.subtract(up[1], up[0]), np.subtract(up[2], up[0]))[2] > 0; m.add(lo + up, f if k else [x[::-1] for x in f], 'concrete', False, [mul(t, (.62, .58, .5))]*4 + [t]*4)
    grid(m, [[(*(C[i]*(1 - t) + G[i]*t), zt[i] + .012 - .35*deckside(C[i])) for t in (0, .5, 1)] for i in range(len(hold))], 'paving', aged((1, .97, .93), .2, 6), None, True, True)
    def on(y):
        """Quay under the deck or the promenade at row place y: point on the slope at height z."""
        i = np.argmin(np.abs(F[:, 1] - y) + 1000*(np.abs(F[:, 0] - 14) > 9)); return lambda z: (F[i] + (E[i] - F[i])*(z - WATER + 2)/(zt[i] - WATER + 2)), zt[i]
    for y, w in ((30, 1.2), (74, 1.0), (118, 1.3), (171, .9), (222, 1.1)):                    # drains: a stone frame, a dark mouth that runs in, rust and algae below
        f, _ = on(y); o = f(-8.9)[0] + .38; bx(m, o - 1.4, o, y - w/2 - .28, y - w/2, -9.45, -8.1, 'concrete', (.55, .5, .42)); bx(m, o - 1.4, o, y + w/2, y + w/2 + .28, -9.45, -8.1, 'concrete', (.6, .55, .46)); bx(m, o - 1.6, o + .04, y - w/2 - .3, y + w/2 + .3, -8.1, -7.82, 'concrete', (.7, .65, .55)); bx(m, o - 1.4, o - .02, y - w/2, y + w/2, -9.6, -9.38, 'concrete', (.25, .24, .17)); face(m, [(o - 1.1, y - w/2, -9.4), (o - 1.1, y + w/2, -9.4), (o - 1.1, y + w/2, -8.1), (o - 1.1, y - w/2, -8.1)], 'concrete', (.02, .02, .02)); stain(m, 7, o + .05, y - w/2 - .3, y + w/2 + .3, -8.4, -7.82)
    for y in (18.6, 249.5): stairs(m, on, y, r)
    bollards(m, line, land, edge, top, s, r); return m
def stairs(m, on, y, r, w=1.25):
    """Stone steps let into the slope at both ends of the deck, between low cheeks (photo 21)."""
    f, zt = on(y + w/2); n = 19; h = (zt + 10.6)/n
    for i in range(n): z = zt - h*(i + .6); o = f(z)[0]; c = mul(T['stone'], r.uniform(.66, .9)*(1 if z > -9.2 else .55 if z > -9.6 else .32)); bx(m, o - .7, o + .17 + r.uniform(-.012, .012), y, y + w, z - .5, z + r.uniform(-.006, .006), 'concrete', aged(c, .2, i, (z - .3, z - .05), (.5, .46, .38)), .015)
    for e in (y - .24, y + w):
        P = [(f(z)[0] + d, e + g, z + u) for z in np.linspace(zt - .1, -10.6, 9) for d, g, u in ((-.3, 0, 0), (.20, 0, .22), (.20, .24, .22), (-.3, .24, 0))]; grid(m, [P[4*i:4*i + 4] for i in range(9)], 'concrete', lambda p: mul(T['stone'], (.8 if p[2] > -9.1 else .5 if p[2] > -9.6 else .3)*(1 + .15*noise(p, 3))), flip=True)
def bollards(m, line, land, edge, top, s, r):
    """Yellow drums on the quays, rusty where ropes rub (photos 18, 21, 28)."""
    for q in np.arange(8, s[-1] - 4, 17.):
        q += r.uniform(-2, 2); a, z = line(edge, top, np.array([q])); b, _ = line(land, top, np.array([q])); c = a[0] + (b[0] - a[0])/np.linalg.norm(b[0] - a[0])*1.05
        if 9 < c[0] + 4 < 24 and 16 < c[1] < 252 and c[0] < 14.8: continue                                    # the deck stands there
        k = r.random(); t = mul(T['yellow'], r.uniform(.6, 1.05)) if k < .75 else (.9, .85, .8); mat = 'steel' if k < .75 else 'rust'; turned(m, [(.24, 0), (.24, .03), (.19, .05), (.185, .42), (.23, .47), (.235, .60), (.20, .635), (.01, .645)], (*c, z[0] + .01), mat, aged(t, .2, q, (z[0], z[0] + .3), (.5, .42, .36)), 14)
        if mat == 'steel': w = r.uniform(0, 6.3); mark(m, 5, [(c[0] + .245*math.cos(w + a), c[1] + .245*math.sin(w + a), z[0] + e) for a, e in ((0, .05), (.9, .05), (.9, .58), (0, .58))])
def bins(m, r):
    """Grey street bins by some lamps (photo 21)."""
    for y in (33.6, 96.2, 161, 226.8, 241.2): z = Z1; t = aged((.38, .39, .39), .15, y, (z, z + .3)); turned(m, [(.2, .06), (.23, .08), (.25, .82), (.27, .84), (.27, .88), (.2, .9)], (8.0, y, z), 'steel', t, 12); turned(m, [(.27, 1.0), (.26, 1.03), (.15, 1.1), (.01, 1.12)], (8.0, y, z), 'steel', t, 12); [bx(m, 8.0 + .2*math.cos(a) - .02, 8.0 + .2*math.cos(a) + .02, y + .2*math.sin(a) - .02, y + .2*math.sin(a) + .02, z + .85, z + 1.02, 'steel', t) for a in (.8, 2.9, 5)]
def steps():
    a = promenade(); bins(a, random.Random(5)); w = walls(); r = random.Random(6); p, mid, top = B.quay_line(); e = rowed(B.offset(p, mid + 1.6)); i = [k for k in range(len(e)) if e[k][1] > 250.5 and e[k][0] < 26]
    if len(i) > 1: rail(w, [tuple(e[k]) for k in i], [float(top[k]) + .03 for k in i], r)       # the rail goes on east of the deck
    return dict(promenade=a, deck=deck(), lamps=lamps(), quay=w)
def walk():
    y0, y1, a, b, z = DECK; p, mid, top = B.quay_line(); E, G = rowed(B.offset(p, mid + 1.35)), rowed(B.offset(p, mid + 4.4)); n = len(p); q = lambda o0, o1, u0, u1, z0, z1: [(o0, u0, z0), (o1, u0, z1), (o1, u1, z1), (o0, u1, z0)]
    f = [q(-.3, 8.62, -6, 262, Z0, Z1), q(8.62, b - .1, y0, y1, z, z), q(8.62, 9.7, y1, 262, Z1, Z1)] + [[(*E[i], top[i]), (*E[i + 1], top[i + 1]), (*G[i + 1], top[i + 1]), (*G[i], top[i])] for i in range(n - 1)]
    w = [(b - .07, y0, b - .07, GATE - .8, z, z + 1.1), (b - .07, GATE + .8, b - .07, y1, z, z + 1.1), (a + .1, y0, b, y0, z, z + 1.1), (a + .1, y1, b, y1, z, z + 1.1)]; e = [i for i in range(n) if E[i][1] > 250.5 and E[i][0] < 26]; w += [(*E[i], *E[j], top[i], top[i] + 1.1) for i, j in zip(e, e[1:])]
    return f, w + [(8.45, y, 8.46, y, Z1, 0) for y in B.LAMPS]
