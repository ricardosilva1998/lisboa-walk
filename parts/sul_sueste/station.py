# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The hall of Sul e Sueste: north and south front, side walls, roof, and the room one looks through. Heights h above the ground at the door (study: docs/city/sul-sueste.md, photos 25, 26, 28, 30)."""
from base import *
DOORS, PIERS = ((2.05, 7.95), (9.7, 15.6), (17.35, 23.2)), (.70, 8.75, 16.65, 24.35); R, ZC = 2.825, 3.075      # the arched windows are half circles whose foot hides behind the canopy
def circle(c, r, zc, z0, n=None):
    """Points of a round arch from its right foot at height z0 over the top to the left one."""
    w = math.asin(max(-1, min(1, (z0 - zc) / r))); return [(c + r * math.cos(t), zc + r * math.sin(t)) for t in np.linspace(w, math.pi - w, (n or L(26, 9)) + 1)]
def ring(m, c, zc, r0, r1, o, z0, mat='plaster', tint=WHITE, back=0.):
    """Flat arch band standing o out of the wall, with its edges."""
    a, b = circle(c, r0, zc, z0), circle(c, r1, zc, z0); P = lambda q, d: [(d, *p) for p in q]; strip(m, P(b, o), P(a, o), mat, tint=tint); strip(m, P(b, back), P(b, o), mat, tint=tint); strip(m, P(a, o), P(a, back), mat, tint=tint)
def leaf_(m, y0, y1, h0, h1, o=-.30, cols=4, rows=5, kick=.55, mat='iron'):
    """One iron door leaf or window: frame, bars, clear glass, solid panel at the foot."""
    if FAR: m.add([(o, y0, h0), (o, y1, h0), (o, y1, h1), (o, y0, h1)], [[0, 1, 2, 3]], 'glass'); return
    f = lambda a, b, c, d, t=.05: box(m, o - t / 2, o + t / 2, a, b, c, d, mat, 0, True); f(y0, y0 + .06, h0, h1); f(y1 - .06, y1, h0, h1); f(y0, y1, h1 - .07, h1); f(y0, y1, h0, h0 + max(kick, .06))
    if kick > .1: f(y0 + .10, y1 - .10, h0 + .08, h0 + kick - .08, .075)
    a, b, c, d = y0 + .06, y1 - .06, h0 + max(kick, .06), h1 - .07
    for i in range(1, cols): f(a + (b - a) * i / cols - .011, a + (b - a) * i / cols + .011, c, d, .03)
    for i in range(1, rows): f(a, b, c + (d - c) * i / rows - .011, c + (d - c) * i / rows + .011, .028)
    for s in (1, -1): m.add([(o + s * .002, y, h) for y, h in ((a, c), (b, c), (b, d), (a, d))], [[0, 1, 2, 3][::s]], 'clearglass')
def arch_window(m, c, o=-.42):
    p = circle(c, R, ZC, 3.45)
    if FAR: pane(m, p, [], o, 'glass'); return
    for s in (False, True): pane(m, p, [], o + (.002 if not s else -.002), 'clearglass', flip=s)
    top = lambda y: ZC + math.sqrt(max(0, R * R - (y - c) ** 2))
    for i in range(-8, 9): y = c + i * .34; w = .035 if i in (-4, 4) or abs(i) == 1 and False else .035 if i % 4 == 0 else .013; top(y) > 3.6 and box(m, o - .03, o + .03, y - w, y + w, 3.45, top(y) - .01, 'iron', 0, True)
    box(m, o - .025, o + .025, c - 2.6, c + 2.6, 4.28, 4.32, 'iron', 0, True); ring(m, c, ZC, R - .06, R, o + .035, 3.45, 'iron', back=o - .035); box(m, o - .04, o + .04, c - R, c + R, 3.45, 3.53, 'iron', 0, True)
def clock(m, y, h, o, r=.525):
    n = L(32, 12); disc = lambda r_, o0, o1, mat, t=(1, 1, 1): prism(m, [(y + r_ * math.cos(a), h + r_ * math.sin(a)) for a in np.arange(n) * math.tau / n], o0, o1, mat, 0 if FAR else .012, t)
    disc(r, o - .25, o + .05, 'paint', (.03, .03, .033)); disc(r * .84, o + .05, o + .056, 'paint', (.86, .86, .82))
    if FAR: return
    from mesh import text
    for i in range(1, 13): a = math.radians(90 - 30 * i); text(m, str(i), y + r * .66 * math.cos(a), h + r * .66 * math.sin(a) - .05, .15, o + .058, 'paint', 'Arial Bold.ttf', tint=(.02, .02, .02))
    for a, l, w in ((-32, .52, .022), (176, .74, .014)):      # twenty to five, as in the pictures' light
        d = np.array((math.sin(math.radians(a)), math.cos(math.radians(a)))); e = np.array((-d[1], d[0])) * w; c = np.array((y, h)); m.add([(o + .066, *(c - d * .08 + e)), (o + .066, *(c - d * .08 - e)), (o + .066, *(c + d * l * r / .62 * .8 - e * .4)), (o + .066, *(c + d * l * r / .62 * .8 + e * .4))], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.02, .02, .02))
def pier(m, y, end=0):
    """Stepped pier hanging free above the canopy line, with its lantern. end: -1 / +1 wraps the corner of the hall."""
    for w, o, z0, z1 in ((1.34, .30, 5.62, 9.2), (1.06, .44, 5.52, 9.62), (.78, .58, 5.42, 10.0)):
        b = .10; box(m, -.5, o, y - w / 2, y + w / 2, z0 + b, z1, 'plaster', L(.02, 0), tint=WHITE)
        m.add([(0, y - w / 2, z0 + b), (0, y + w / 2, z0 + b), (o, y - w / 2, z0 + b), (o, y + w / 2, z0 + b), (0, y - w / 2 + b, z0), (0, y + w / 2 - b, z0), (o - b, y - w / 2 + b, z0), (o - b, y + w / 2 - b, z0)], [[6, 7, 3, 2], [4, 5, 7, 6], [4, 6, 2, 0], [7, 5, 1, 3]], 'plaster', tint=SHADE)
    if end:
        for d, z0, z1 in ((.10, 6.9, 8.75), (.20, 7.4, 8.2)): a, b = sorted((y + end * .5, y + end * (.70 + d))); box(m, -1.0, .16, a, b, z0, z1, 'plaster', L(.02, 0), True, tint=WHITE)
    box(m, -.42, .50, y - .46, y + .46, 9.96, 10.06, 'plaster', 0, True, tint=WHITE); q = .39; o = .04; glass = (.20, .36, .34)
    box(m, o - q, o + q, y - q, y + q, 10.06, 11.55, 'gloss', 0, True, tint=glass); box(m, o - q - .05, o + q + .05, y - q - .05, y + q + .05, 11.55, 11.62, 'iron', 0, True)
    if FAR: return
    for a in (-q, q):
        for b in (-q, q): box(m, o + a - .03, o + a + .03, y + b - .03, y + b + .03, 10.06, 11.55, 'iron', 0, True)
    for h in (10.06, 10.42, 11.18, 11.50): [box(m, o + a - .018, o + a + .018, y - q, y + q, h, h + .03, 'iron', 0, True) or box(m, o - q, o + q, y + a - .018, y + a + .018, h, h + .03, 'iron', 0, True) for a in (-q, q)]
    for k in (-.13, .13): [box(m, o + a - .013, o + a + .013, y + k - .011, y + k + .011, 10.06, 11.55, 'iron', 0, True) or box(m, o + k - .011, o + k + .011, y + a - .013, y + a + .013, 10.06, 11.55, 'iron', 0, True) for a in (-q, q)]
    tube(m, [(o + a, y + b, 11.72) for a, b in ((-q, -q), (q, -q), (q, q), (-q, q), (-q, -q))], .014, 'iron', 5); [tube(m, [(o + a, y + b, 11.6), (o + a, y + b, 11.72)], .012, 'iron', 4) for a in (-q, q) for b in (-q, q)]
def arms(m, y, h, o):
    """Portuguese arms in black metal: armillary sphere, shield, laurel branches."""
    if FAR: prism(m, [(y + .5 * math.cos(a), h + .5 * math.sin(a)) for a in np.arange(10) * math.tau / 10], o, o + .06, 'paint', 0, (.03, .03, .03)); return
    K = (.022, .022, .024); from mesh import tube as tb
    for tilt in (0, .9, -.9, 1.57): tb(m, [(o + .10, y + .36 * math.cos(a) * math.cos(tilt) - .13 * math.sin(a) * math.sin(tilt), h + .05 + .36 * math.cos(a) * math.sin(tilt) + .13 * math.sin(a) * math.cos(tilt)) for a in np.linspace(0, math.tau, 25)], .022, 'paint', 5, tint=K, up=(1, 0, 0))
    tb(m, [(o + .10, y + .36 * math.cos(a), h + .05 + .36 * math.sin(a)) for a in np.linspace(0, math.tau, 29)], .03, 'paint', 5, tint=K, up=(1, 0, 0))
    sh = [(y - .20, h + .28), (y - .20, h - .02), (y - .13, h - .16), (y, h - .22), (y + .13, h - .16), (y + .20, h - .02), (y + .20, h + .28)]; prism(m, sh, o, o + .15, 'paint', .02, K)
    for s in (-1, 1):
        for i in range(9):
            a = math.radians(-78 + 16.5 * i); c = np.array((y + s * .50 * math.cos(a), h + .02 + .50 * math.sin(a)))
            for k in (-1, 1): d = a + k * .75 + math.pi / 2; e = np.array((s * math.cos(d), math.sin(d))) * .20; n = np.array((-e[1], e[0])) * .30; m.add([(o + .05, *c), (o + .09, *(c + e * .5 + n)), (o + .05, *(c + e)), (o + .09, *(c + e * .5 - n))], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=K)
def bands(m, y0, y1, z, base=0.):
    """The parapet's three stepped bands; z = heights of the steps and of the top."""
    P = [(base, z[0] - .02), (base + .16, z[0]), (base + .16, z[1]), (base + .09, z[1] + .02), (base + .09, z[2]), (base + .02, z[2] + .02), (base + .02, z[3]), (base - .35, z[3])]; k = WHITE
    for (a, b), (c, d) in zip(P, P[1:]): m.add([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], [[0, 1, 2, 3]], 'plaster', tint=k)
    if FAR: return
    R_ = np.random.default_rng(int(y0 * 100 + z[3] * 1000 + y1 * 7) % 99991)      # dark runs below every ledge (photo 27), fading out down and to both sides
    for o, h0, h1 in ((base + .16, z[0], z[1]), (base + .09, z[1] + .02, z[2]), (base + .02, z[2] + .02, z[3])):
        if y1 - y0 < 1.: continue
        for y in R_.uniform(y0 + .4, y1 - .4, int((y1 - y0) * 1.6)):      # no even steps: in the page those read as a row of dots
            w, t = R_.uniform(.08, .40), R_.uniform(.72, .95); low = h1 - (h1 - h0) * R_.uniform(.35, .95); dark = tuple(c * t for c in (.98, 1., .86))
            m.add([(o + .006, v, h) for h in (low, h1) for v in (y - w, y, y + w)], [[0, 1, 4, 3], [1, 2, 5, 4]], 'plaster', tint=[k, k, k, k, dark, k])
def front(m, north):
    y0, y1, top = 0., W, 9.15; doors = [(W - b, W - a) for a, b in DOORS[::-1]] if north else list(DOORS); piers = [W - p for p in PIERS[::-1]] if north else list(PIERS); cs = [(a + b) / 2 for a, b in doors]
    holes = [[(b, .0), (b, 2.93), (a, 2.93), (a, .0)][::-1] for a, b in doors]; wins = [circle(c, R, ZC, 3.45) for c in cs]; line = [(y0, 0)] + [p for a, b in doors for p in ((a, 0), (a, 2.93), (b, 2.93), (b, 0))] + [(y1, 0), (y1, 8.0), (y0, 8.0)]
    slab(m, line, wins, -.55, 0, 'plaster', WHITE)
    for c in cs:      # three mouldings round the glass, then the wall above the wide shallow arch
        for r0, r1, o in ((R, 3.02, .05), (3.02, 3.26, .10), (3.26, 3.50, .15)): ring(m, c, ZC, r0, r1, o, 3.45, tint=WHITE if o != .10 else (1.0, .99, .95))
    for i in range(3):
        a, b = piers[i], piers[i + 1]; c, h = (a + b) / 2, (b - a) / 2 - .5; rise = 1.55; r = (h * h + rise * rise) / (2 * rise); p = circle(c, r, 7.45 - r, 5.9); poly = p + [(a, p[-1][1]), (a, 7.95), (b, 7.95), (b, p[0][1])]
        pane(m, poly[::-1], [], .10, 'plaster', WHITE); strip(m, [(0, *q) for q in p], [(.10, *q) for q in p], 'plaster', tint=SHADE); bands(m, a, b, (7.95, 8.42, 8.78, top), .02)
    [bands(m, a, b, (7.95, 8.42, 8.78, top), .02) for a, b in ((0, piers[0]), (piers[-1], W))]
    for i, p in enumerate(piers): pier(m, p, {0: -1, 3: 1}.get(i, 0))
    for a, b in [(0, doors[0][0]), *((p[1], q[0]) for p, q in zip(doors, doors[1:])), (doors[-1][1], W)]:      # marble plinth, thin joints
        n = 1 if FAR else max(1, round((b - a) / .85)); [box(m, 0, .025, a + (b - a) * i / n + .004, a + (b - a) * (i + 1) / n - .004, 0, .55, 'stone', L(.004, 0), tint=tuple(c * (1 + .05 * math.sin(i * 7.3 + a)) for c in PINK)) for i in range(n)]
    c = cs[1]
    for k, (a, b) in enumerate(doors):
        w = (b - a - 1.85) / 4; ends = [a, a + w, a + 2 * w, b - 2 * w, b - w, b]; [leaf_(m, p, q, .0, 2.90, cols=4) for p, q in zip(ends, ends[1:]) if q - p < 1.5]; arch_window(m, (a + b) / 2)
        if not FAR: leaf_(m, ends[2] - .02, ends[2] + .0 + .06, 0, 2.9)
    clock(m, c, 5.15, .20)
    if north:
        crest = [(c - .86, 7.95), (c + .86, 7.95), (c + .86, 9.10), (c + .74, 9.28), (c + .55, 9.38), (c - .55, 9.38), (c - .74, 9.28), (c - .86, 9.10)]; prism(m, crest, -.3, .26, 'plaster', L(.03, 0), WHITE); prism(m, crest, -.31, -.3, 'plaster', 0, WHITE); arms(m, c, 8.68, .27)
    elif not FAR:
        from mesh import text
        for i, ch in enumerate('·LISBOA·'):      # each letter upright on the rise of the arch
            y = c + (i - 3.5) * .335; text(m, ch, y, 6.62 + .26 * (1 - ((y - c) / 1.25) ** 2), .74, .012, 'paint', 'DIN Condensed Bold.ttf', depth=.05, tint=(.02, .02, .022))
def canopy_north(m):
    a, b = -.62, W + .62; m.add([(3.0, a, 3.10), (3.0, b, 3.10), (0, b, 3.10), (0, a, 3.10)], [[3, 2, 1, 0]], 'plaster', tint=SHADE); box(m, 0, 3.0, a, b, 3.10, 3.56, 'plaster', L(.02, 0), tint=WHITE); box(m, 0, 3.05, a - .03, b + .03, 3.56, 3.62, 'paint', 0, tint=(.52, .60, .58))
    if FAR: return
    for y in PIERS: box(m, 2.96, 3.06, y - .28, y + .28, 3.02, 3.66, 'plaster', .015, True, tint=WHITE)
    consoles(m, [W - p for p in PIERS])
def consoles(m, ys, out=1.15, top=3.10):
    """Curved brackets under a canopy."""
    for y in ys:
        c = [(0, top), (0, top - .85), (.16, top - .82), (.34, top - .66), (.50, top - .42), (.74, top - .27), (out, top - .20), (out, top)]; n = len(c)
        for s in (-1, 1): m.add([(o, y + s * .17, h) for o, h in c], [list(range(n))[::-s]], 'plaster', tint=WHITE)
        strip(m, [(o, y + .17, h) for o, h in c[1:]], [(o, y - .17, h) for o, h in c[1:]], 'plaster', tint=SHADE)
def sides(m, k):
    """Long wall above the low wings, plain, with three shallow bands and thin joints."""
    slab(m, [(0, 0), (DEEP, 0), (DEEP, 8.0), (0, 8.0)], (), -.45, 0, 'plaster', WHITE, back=False); bands(m, 0, DEEP, (7.95, 8.42, 8.78, 9.15))
    if FAR: return
    for y in np.arange(5.4, DEEP - 1, 5.4): box(m, 0, .004, y - .006, y + .006, 5, 7.9, 'plaster', 0, tint=GREY)
def roof(m):
    p = [at(u, v) for u, v in ((.3, .3), (W - .3, .3), (W - .3, DEEP - .3), (.3, DEEP - .3))]; plate(m, p, 1.67, 'concrete', (.62, .62, .60))
    for a, b in zip(p, p[1:] + p[:1]): m.add([(*a, 1.6), (*b, 1.6), (*b, 2.18), (*a, 2.18)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'plaster', tint=WHITE)      # inside of the parapet
    for u in D['skylights']['u']:
        for v in D['skylights']['v']: q = [at(u + a, v + b) for a, b in ((-1.35, -1.35), (1.35, -1.35), (1.35, 1.35), (-1.35, 1.35))]; plate(m, q, 2.4, 'paint', (.30, .36, .38)); [m.add([(*a, 1.67), (*b, 1.67), (*b, 2.4), (*a, 2.4)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'plaster', tint=WHITE) for a, b in zip(q, q[1:] + q[:1])]
def pieces(b):
    N = lambda f, *a: (lambda m: (lambda s: (f(s, *a), face(m, s, at(W, 0), at(0, 0))))(Mesh())); S = lambda f, *a: (lambda m: (lambda s: (f(s, *a), face(m, s, at(0, DEEP), at(W, DEEP))))(Mesh()))
    b.piece('hall_north', N(front, True), N(canopy_north)); b.piece('hall_south', S(front, False))
    b.piece('hall_sides', lambda m: (lambda s: (sides(s, 0), face(m, s, at(0, 0), at(0, DEEP))))(Mesh()), lambda m: (lambda s: (sides(s, 1), face(m, s, at(W, DEEP), at(W, 0))))(Mesh()), roof)
