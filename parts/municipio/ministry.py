# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The other fronts of our own: the ministry in Rua do Arsenal (photos 784, 792, 957, 958), and the former church with the museum wing (827, 822, 793). Everything else round the square is rows of plain houses (houses.py)."""
from common import *
G, STRING, FIRST, HOODZ, THIRD, CORN, EAVE = -6.2, 1.05, 2.0, 5.75, 6.85, 9.1, 10.7      # ministry: ground, band between the floors, first-floor sills, hoods, small windows, cornice, top
def frame(m, y, w, z0, z1, k=.20, o=.07, mat='lioz', foot=0.): 
    a, b = y - w / 2, y + w / 2
    if FAR: return ring(m, rect(y, w + 2 * k, z0 - k, z1 + k), o, rect(y, w, z0, z1), o, mat, closed=True)
    for p, q, r, s in ((a - k, a, z0 - k, z1 + k), (b, b + k, z0 - k, z1 + k), (a, b, z1, z1 + k), (a - foot, b + foot, z0 - k, z0)): box(m, 0, o, p, q, r, s, mat, .012)
def sash(m, h, o, y, w, z0, z1, rows=3, dark=False):
    """White window with glazing bars in a hole of the wall; far: a flat pane before the wall."""
    if FAR: return pane(m, h, [], .035, 'blind' if not dark else 'dark', grey(.55 if not dark else 1.6))
    pane(m, h, [], o, 'glass'); a, b = y - w / 2, y + w / 2; bar = lambda p, q, r, s, d=.05: box(m, o + .004, o + d, p, q, r, s, 'navy' if d == .05 else 'white')
    for p, q, r, s in ((a, a + .07, z0, z1), (b - .07, b, z0, z1), (a, b, z1 - .07, z1), (a, b, z0, z0 + .08)): bar(p, q, r, s)
    for p, q in ((a + .07, a + .12), (y - .05, y + .05), (b - .12, b - .07)): bar(p, q, z0 + .08, z1 - .07, .045)
    for i in range(1, rows): z = z0 + (z1 - z0) * i / rows; bar(a, b, z - .02, z + .02, .035)
    if rnd(y, z0, o) < .45: k = .3 + .5 * rnd(z1, y); m.add([(o + .010, a + .07, z1 - (z1 - z0) * k), (o + .010, b - .07, z1 - (z1 - z0) * k), (o + .010, b - .07, z1 - .07), (o + .010, a + .07, z1 - .07)], [[0, 1, 2, 3]], 'blind', tint=grey(.8))
def irons(m, y, w, z0, z1):
    if FAR: return
    for q in np.linspace(y - w / 2 + .1, y + w / 2 - .1, round(w / .15)): box(m, .03, .055, q - .011, q + .011, z0, z1, 'iron')
    for z in np.linspace(z0 + .25, z1 - .2, max(3, round((z1 - z0) / .5))): box(m, .02, .06, y - w / 2, y + w / 2, z - .014, z + .014, 'iron')
def bays(m, y0, y1, n, wallmat='minist', plain=False, first='window', skip=()):
    """Plain stretch of the ministry's front."""
    p = (y1 - y0) / n; holes = []; back = []
    for i in range(n):
        y = y0 + (i + .5) * p; door = (i % 3 == 1) != (first == 'door') and not plain
        for w, z0, z1, kind in (*(((1.35, G - .02, G + 2.75, 'door'), (1.35, G + 3.35, G + 4.6, 'low')) if door else ((1.45, G + 1.9, G + 4.75, 'iron'),)), (1.5, FIRST, HOODZ - .55, 'first'), (1.4, THIRD, THIRD + 1.35, 'third')):
            h = rect(y, w, z0, z1); holes.append(h); t = L(.18, .10)
            if FAR: pane(m, h, [], .03, 'doorr' if kind == 'door' else 'dark' if kind == 'iron' else 'blind', grey(1 if kind == 'door' else 2 if kind == 'iron' else .5)); plain or frame(m, y, w, z0, z1, .2, .02) if kind != 'third' else None; continue
            ring(m, h, 0, h, -.26, 'lioz', grey(.85), True); (sash(m, h, -.26, y, w, z0, z1, 3 if z1 - z0 > 2 else 2) if kind != 'door' else (pane(m, h, [], -.26, 'doorr'), [box(m, -.26, -.23, y + s * .32 - .24, y + s * .32 + .24, z0 + a, z0 + b, 'doorr', .01) for s in (-1, 1) for a, b in ((.2, 1.1), (1.25, 2.5))]))
            if not plain or kind == 'first': frame(m, y, w, z0, z1, t)
            if kind == 'iron' and i % 2 == 0: irons(m, y, w, z0, z1)
        if not plain: moulding(m, y - 1.15, y + 1.15, HOODZ, L([(0, -.12), (.10, -.10), (.14, .04), (.30, .10), (.34, .24), (0, .30)], [(0, 0), (.32, .1), (0, .28)]), top=None if FAR else 'dirt'); FAR or [box(m, 0, .09, y + s * .85 - .10, y + s * .85 + .10, HOODZ - .5, HOODZ - .1, 'lioz', .01) for s in (-1, 1)]
    if FAR: pane(m, [(y0, G - .5), (y1, G - .5), (y1, CORN), (y0, CORN)], [], 0, wallmat); 
    else:
        for i in range(n): a, b = y0 + i * p, y0 + (i + 1) * p; pane(m, [(a, G - .5), (b, G - .5), (b, CORN), (a, CORN)], [h for h in holes if a < h[0][0] < b], 0, wallmat)
    for i in range(n) if not plain else ():      # foot of stone between the doors
        y = y0 + (i + .5) * p; a, b = y0 + i * p, y0 + (i + 1) * p; door = (i % 3 == 1) != (first == 'door')
        for q, r in (((a, y - .87), (y + .87, b)) if door else ((a, b),)): box(m, 0, .08, q, r, G - .5, G + 1.25, 'pier', L(.02, 0))
        door and box(m, 0, .12, y - .87, y + .87, G - .5, G, 'pier')
    if not plain: moulding(m, y0, y1, STRING, L([(0, -.22), (.07, -.2), (.07, .0), (.14, .04), (.16, .2), (0, .24)], [(0, -.22), (.12, -.2), (.12, .2), (0, .24)]))
CORNICE = lambda: L([(0, -.22), (.30, -.20), (.30, -.02), (.08, .02), (.08, .5), (.16, .56), (.22, .72), (.44, .80), (.62, .92), (.64, 1.08), (.70, 1.14), (.70, 1.22), (.30, 1.26), (.30, 1.6), (0, 1.62)], [(0, 0), (.08, .5), (.70, .9), (.70, 1.22), (.30, 1.26), (.30, 1.6), (0, 1.62)])
def cornice(m, y0, y1): moulding(m, y0, y1, CORN, CORNICE())
def giant(m, y, w=2.0, foot=2.6):
    """Broad stone pilaster over the whole height, wider at the foot."""
    prism_y(m, [(0, G - .5), (.75, G - .5), (.62, G + foot), (.42, G + foot + .15), (.34, STRING), (.34, CORN), (0, CORN)], y - w / 2, y + w / 2, 'pier'); box(m, 0, .74, y - w / 2 - .08, y + w / 2 + .08, G + foot, G + foot + .22, 'lioz', L(.04, 0)); box(m, 0, .48, y - w / 2 - .08, y + w / 2 + .08, STRING - .22, STRING + .2, 'lioz', L(.04, 0)); box(m, 0, .46, y - w / 2 - .06, y + w / 2 + .06, CORN - .5, CORN, 'lioz', L(.03, 0))
def gate(m, c):
    """Middle of the front, 12.4 m: arch with iron gate, coat of arms, balcony, tall window, low pediment."""
    a, b = c - 6.2, c + 6.2; h = round_(c, 3.9, G - .02, G + 4.2); w = rect(c, 2.5, 2.35, 7.5)
    pane(m, [(a, G - .5), (b, G - .5), (b, EAVE), (a, EAVE)], [] if FAR else [h, w], 0, 'minist'); m.add([(0, a, CORN + .01), (.5, a, CORN + .01), (.5, b, CORN + .01), (0, b, CORN + .01)], [[0, 3, 2, 1]], 'lioz', tint=grey(.8)); [giant(m, c + s * 5.2) for s in (-1, 1)]
    if FAR: pane(m, h, [], .52, 'door'); pane(m, w, [], .03, 'blind', grey(.5)); frame(m, c, 2.5, 2.35, 7.5, .35, .05)
    else: ring(m, h, .5, h, -.24, 'lioz', grey(.9), True); t = Mesh(); grille(t, h, -.02, c, 3.9, G - .02, G + 6.15, G + 4.2); m.join(t); ring(m, w, 0, w, -.26, 'lioz', grey(.85), True); sash(m, w, -.26, c, 2.5, 2.35, 7.5, 6); frame(m, c, 2.5, 2.35, 7.5, .38, .14); [console(m, c + s * 1.95, 8.6, .9, .4, .34) for s in (-1, 1)]
    prtl = [(c - 4.22, G - .5), (c - 1.95, G - .5), *arch_line(c, 1.95, G + 4.2), (c + 1.95, G - .5), (c + 4.22, G - .5), (c + 4.22, .95), (c - 4.22, .95)]; pane(m, prtl, [], .5, 'pier'); ring(m, prtl, .5, prtl, 0, 'pier', closed=True); sweep(m, round_(c, 3.9, G + 3.9, G + 4.2)[1:-1], [(0, .45), (.5, .45), (.5, .62), (.4, .68), (0, .60)], 'lioz')
    for s in (-1, 1): box(m, .4, .66, c + s * 2.95 - .42, c + s * 2.95 + .42, G - .5, G + 4.2, 'pier', L(.03, 0)); box(m, .4, .74, c + s * 2.95 - .5, c + s * 2.95 + .5, G + 4.2, G + 4.6, 'lioz', L(.04, 0)); t = Mesh(); [console(t, c + s * 2.95 + d, 1.05, 1.5, .85, .34) for d in L((-.28, .28), (0,))]; m.join(t, (.5, 0, 0))
    if not FAR:      # arms over the arch
        t = Mesh(); arms(t, c, -.1); m.join(t, (.5, 0, 0))
    moulding(m, c - 3.5, c + 3.5, 1.05, L([(0, 0), (1.5, 0), (1.6, .12), (1.7, .30), (0, .34)], [(0, 0), (1.6, 0), (1.7, .3), (0, .34)])); balustrade(m, c - 3.4, c + 3.4, 1.42, 1.36, 1.0, .26, (c - 3.15, c + 3.15), .22); [box(m, .0, 1.4, c + s * 3.4 - .1, c + s * 3.4 + .1, 2.22, 2.36, 'lioz', 0, True) for s in (-1, 1)]; FAR or [baluster(m, o, c + s * 3.4, 1.5, .73) for s in (-1, 1) for o in np.arange(.2, 1.3, .26)]
    n = Mesh(); cornice(n, a - .1, b + .1); m.join(n, (.38, 0, 0)); [m.add([(o, y, z) for o, z in ((0, CORN), (.46, CORN), (.46 + .6, CORN + .9), (1.08, CORN + 1.22), (.68, CORN + 1.62), (0, CORN + 1.62))], [[0, 1, 2, 3, 4, 5][::s]], 'lioz') for s, y in ((1, a - .1), (-1, b + .1))]
    top = [(a - .3, EAVE), (b + .3, EAVE), (c, EAVE + 2.9)]; prism(m, top, -.6, .45, 'pier'); rim = [(a - .8, EAVE), (c, EAVE + 3.1), (b + .8, EAVE)]
    for p, q in (rim[:2], rim[1:]): d = np.array([-(q[1] - p[1]), q[0] - p[0]]); d = d / np.hypot(*d) * .42; prism(m, [p, q, (q[0] + d[0], q[1] + d[1]), (p[0] + d[0], p[1] + d[1])], -.7, 1.0, 'lioz', L(.05, 0))
    tube(m, [(.3, c, EAVE + 2.8), (.3, c, EAVE + 9.5)], .07, 'white', L(10, 5))
def spiral(y, z, r, s=1, turns=1.6, a0=math.pi / 2, n=22): return [(y + s * r * (1 - .85 * t) * math.cos(a0 + t * turns * math.tau), z + r * (1 - .85 * t) * math.sin(a0 + t * turns * math.tau)) for t in np.linspace(0, 1, n)]
def arms(m, c, z):
    """Royal arms over the gate (784): raised shield with rim, five small shields and castles, crown, scrolls at the sides, leaves at the foot."""
    half = [(0, -.66), (.24, -.56), (.42, -.34), (.50, -.02), (.47, .26), (.52, .48), (.26, .44), (0, .50)]; line = [(c + y, z + q) for y, q in half] + [(c - y, z + q) for y, q in half[-2:0:-1]]
    prism(m, line, 0, .16, 'lioz', tint=grey(.72)); tube(m, [(.17, *q) for q in (*line, line[0])], .055, 'lioz', 7, tint=grey(.95))
    prism(m, [(c + y * .62, z + q * .62) for y, q in [*half, *[(-y, q) for y, q in half[-2:0:-1]]]], .16, .20, 'lioz', tint=grey(.95))
    for y, q in ((0, 0), (.15, 0), (-.15, 0), (0, .17), (0, -.17)): box(m, .20, .24, c + y - .045, c + y + .045, z + q - .06, z + q + .06, 'lioz', .01, True, tint=grey(.7))
    for y, q in ((-.36, .3), (0, .38), (.36, .3), (.38, .02), (-.38, .02), (.27, -.32), (-.27, -.32)): box(m, .16, .21, c + y - .04, c + y + .04, z + q - .05, z + q + .05, 'lioz', .01, True)
    lathe(m, [(.34, 0), (.38, .03), (.36, .12), (.33, .14)], (.16, c, z + .56), 'lioz', 18, tint=grey(.95)); ball(m, (.16, c, z + .74), (.27, .33, .24), 'lioz', 16, 8, tint=grey(.55))
    for a in np.arange(8) * math.tau / 8: tube(m, [(.16 + r * .9 * math.cos(a), c + r * math.sin(a), z + q) for r, q in ((.35, .68), (.42, .80), (.36, .94), (.18, 1.02), (0, .99))], .035, 'lioz', 6, tint=grey(.95)); ball(m, (.16 + .34 * math.cos(a), c + .37 * math.sin(a), z + .72), (.05, .05, .07), 'lioz', 6, 4)
    ball(m, (.16, c, z + 1.04), (.06, .06, .06), 'lioz', 8, 5)
    for s in (-1, 1):
        for pts, r in ((spiral(c + s * .70, z + .42, .17, s), .05), ([(c + s * y, z + q) for y, q in ((.70, .59), (.56, .50), (.60, .25), (.66, .02), (.58, -.26), (.42, -.50))], .055), (spiral(c + s * .56, z - .52, .15, s, a0=math.pi), .045)): tube(m, [(.12, *q) for q in pts], r, 'lioz', 7, tint=grey(.9))
        for k, (y, q, w) in enumerate(((.78, -.40, .5), (.90, -.52, .3), (.74, -.66, .1))): ball(m, (.08, c + s * y, z + q), (.07, .17, .06), 'lioz', 8, 5, tint=grey(.85))
def arch_line(c, r, zs, n=None): n = n or L(14, 6); return [(c - r * math.cos(t), zs + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
def gable(m, x0, x1, yn, yr, ys, ze, zr, zs, mat='tile', over=.35, ends=(True, True), wall='plaster'):
    """Tiled roof running east-west; end walls close it."""
    A = [(x0, yn + over, ze), (x1, yn + over, ze), (x1, yr, zr), (x0, yr, zr), (x0, ys - over, zs), (x1, ys - over, zs)]; m.add(A[:4], [[1, 0, 3, 2]], mat); m.add([A[3], A[2], A[5], A[4]], [[1, 0, 3, 2]], mat)
    for x, e, s in ((x0, ends[0], -1), (x1, ends[1], 1)):
        if e: m.add([(x, yn, ze - .4), (x, yn, ze), (x, yr, zr), (x, ys, zs), (x, ys, zs - .4)], [[0, 1, 2, 3, 4][::s]], wall)
    if not FAR: tube(m, [(x0, yr, zr + .02), (x1, yr, zr + .02)], .13, mat, 8)
def ministry(m):
    """North front, gate and roof. The simple city's house stands behind them until parts/cais_do_sodre has built the river side: every front lies .34 before its walls, no recess is deeper than .26, and the west and south need only what rises over it."""
    blank = lambda f, *S: [pane(f, [(a, G - .5), (b, G - .5), (b, EAVE), (a, EAVE)], [], 0, 'minist') for a, b in S]          # wall behind the corner pilasters, whose upper part is narrower than the foot
    f = Mesh(); L1, L2 = 74.62, 80.5; blank(f, (0, 2.0), (L1 - 2.0, L1)); giant(f, 1.1, 1.8); bays(f, 2.0, L1 - 2.0, 12); giant(f, L1 - 1.0, 1.9); cornice(f, 0, L1 + .3); stand(m, f, (-99, -649.28), (-173.62, -647.56))
    f = Mesh(); c = 39.7; blank(f, (0, 2.0), (L2 - 2.0, L2)); giant(f, 1.0, 1.9); bays(f, 2.0, c - 6.2, 5, first='door'); gate(f, c); bays(f, c + 6.2, L2 - 2.0, 5); giant(f, L2 - 1.0, 1.9); cornice(f, -.3, c - 6.3); cornice(f, c + 6.3, L2 + .3); stand(m, f, (-173.22, -644.38), (-253.69, -642.55))
    f = Mesh(); pane(f, [(0, G - .5), (3.3, G - .5), (3.3, EAVE), (0, EAVE)], [], 0, 'pier'); stand(m, f, (-173.22, -647.7), (-173.22, -644.4))
    f = Mesh(); pane(f, [(0, G - .5), (4.6, G - .5), (4.6, 8.4), (32.9, 8.4), (32.9, EAVE), (0, EAVE)], [], 0, 'minist'); cornice(f, 0, 32.9); giant(f, 1.0, 1.9); stand(m, f, (-253.69, -642.55), (-254.4, -675.4))
    f = Mesh(); pane(f, [(0, 8.4), (155.4, 8.4), (155.4, EAVE), (0, EAVE)], [], 0, 'minist'); cornice(f, 0, 155.4); stand(m, f, (-254.4, -675.4), (-99, -676.1)); T = EAVE - .15
    gable(m, -253.9, -173.3, -643.4, -659.8, -675.4, T, 18.1, T); gable(m, -173.7, -98, -648.3, -663.4, -675.8, T, 17.5, T)          # closed in the east too: the roof of parts/comercio is 2.2 m lower there, laser 17.6 on both sides
    for x, y, z in ((-243, -655, 18.6), (-226, -664, 18.9), (-199, -656, 18.4), (-186, -664, 18.8), (-160, -660, 18.6), (-141, -667, 18.4), (-121, -660, 18.7)): box(m, x - .9, x + .9, y - .45, y + .45, 13.5, z, 'plaster', 0, True, tint=grey(.9)); box(m, x - 1, x + 1, y - .55, y + .55, z, z + .15, 'lioz', 0, True)
def urn(m, o, y, z, h):
    box(m, o - .8, o + .8, y - .8, y + .8, z, z + h * .36, 'lioz', L(.05, 0), True); p = [(.62, 0), (.62, .05), (.3, .10), (.26, .2), (.7, .42), (.74, .5), (.6, .58), (.4, .64), (.46, .7), (.42, .78), (.24, .86), (.14, .95), (0, 1)]; lathe(m, [(r * h / 5, h * .36 + q * h * .64) for r, q in (p if not FAR else p[::3] + [p[-1]])], (o, y, z), 'lioz', L(18, 6))
def shaped(m, y, w, z, h=1.2, o=0.):
    """Curved hood of the 18th century: a bow with raised ends, scrolls and a shell."""
    if FAR: return prism(m, [(y - w / 2, z), (y + w / 2, z), (y + w * .42, z + h * .4), (y, z + h), (y - w * .42, z + h * .4)], o, o + .3, 'lioz')
    t = np.linspace(-1, 1, 23); up = lambda q: h * (.15 + .75 * math.exp(-(q * 2.3) ** 2) + .12 * abs(q) ** 3); q = [(y + a * w / 2, z + up(a)) for a in t]; prism(m, [(y - w / 2, z), (y + w / 2, z), *q[::-1]], o, o + .12, 'lioz', .02); sweep(m, q[::-1], [(-.05, .10), (.13, .10), (.16, .34), (.02, .40)], 'lioz'); mask(m, y, z + h * .28, .2, o + .14); [scroll(m, o + .2, y + s * w * .44, z + .05, .16, 'lioz') for s in (-1, 1)]
def mask(m, y, z, r, o=.10): ball(m, (o, y, z), (r * .5, r, r), 'lioz', 10, 7); [leaf(m, o - .02, y + r * 1.1 * math.cos(a), z + r * 1.1 * math.sin(a) - r * .4, 0, r * 2.6, 'lioz') for a in np.arange(9) * math.pi / 8]
def church(m):
    g, W, top = -5.65, 21.0, 14.4; c = W / 2; f = Mesh(); holes = []; piers = (1.1, 6.9, 14.1, 19.9)
    for y, main in ((4.0, 0), (c, 1), (17.0, 0)):
        zr = g + (16.9 if main else 15.8); w = 2.5 if main else 1.9; h = 4.6 if main else 3.5; d = rect(y, w, g - .02, g + h); v = round_(y, 2.2 if main else 1.5, g + 8.9, g + (12.4 if main else 11.5)); r = circle(y, zr, .85 if main else .62, L(20, 8)); hs = [d, v, r]; holes.append(hs)
        for q, z0, z1, ww, arched_ in ((d, g, g + h, w, 0), (v, g + 8.9, g + 11.5, 1.5, 1)):
            if FAR: pane(f, q, [], .03, 'doorr' if q is d else 'blind', grey(1 if q is d else .5)); continue
            ring(f, q, 0, q, -.45, 'lioz', grey(.85), True)
            if q is d: pane(f, q, [], -.45, 'doorr'); box(f, -.45, -.40, y - .03, y + .03, z0, z1, 'dark'); [box(f, -.45, -.39, y + s * w / 4 - w * .18, y + s * w / 4 + w * .18, g + a, g + b, 'doorr', .02) for s in (-1, 1) for a, b in ((.3, 1.2), (1.4, h - .3))]
            else: ww = 2.2 if main else 1.5; zt = v[len(v) // 2][1]; pane(f, q, [], -.45, 'glass'); [box(f, -.445, -.40, y + ww * s - .02, y + ww * s + .02, z0, zt - .1, 'white') for s in (-.25, 0, .25)]; [box(f, -.445, -.40, y - ww / 2, y + ww / 2, z - .02, z + .02, 'white') for z in np.arange(z0 + .5, zt - .5, .5)]
        if FAR: pane(f, r, [], .03, 'dark')
        else: ring(f, r, 0, r, -.45, 'lioz', grey(.8), True); pane(f, r, [], -.45, 'glass'); [box(f, -.44, -.40, y - a, y + a, zr - b, zr + b, 'white') for a, b in ((.6, .025), (.025, .6))]; sweep(f, circle(y, zr, .85 if main else .62, 24), [(0, -.02), (.22, -.02), (.24, .12), (.05, .10)], 'lioz', closed=True); mask(f, y, zr + 1.3, .24)
        frame(f, y, w, g + .2, g + h, .3, .12); frame(f, y, 2.2 if main else 1.5, g + 8.9, g + (13.6 if main else 12.4), .28, .10) if FAR else sweep(f, v[1:-1] if 0 else round_(y, 2.2 if main else 1.5, g + 8.9, g + (12.4 if main else 11.5)), [(0, -.02), (.26, -.02), (.28, .12), (.06, .12)], 'lioz')
        shaped(f, y, w + 1.4, g + h + .35, 1.5 if main else 1.1); shaped(f, y, 3.6 if main else 2.7, g + (14.0 if main else 12.75), 1.1 if main else .95); FAR or (mask(f, y, g + 7.4, .3), moulding(f, y - 1.25, y + 1.25, g + 8.4, [(0, 0), (.3, .05), (.36, .25), (0, .3)]))
    e = [0, 7.0, 14.0, W]
    for k in range(3): pane(f, [(e[k], g - .4), (e[k + 1], g - .4), (e[k + 1], top), (e[k], top)], [] if FAR else holes[k], 0, 'wall')
    for y in piers: box(f, 0, .5, y - .85, y + .85, g - .4, g + 2.0, 'pier', L(.04, 0)); pilaster(f, y, 1.3, g + 2.0, top - .3, 1.1, out=.34)
    moulding(f, -.2, W + .2, top - .3, L([(0, 0), (.34, 0), (.38, .4), (.44, .45), (.44, .95), (.6, 1.0), (.95, 1.2), (1.0, 1.4), (1.0, 1.5), (0, 1.55)], [(0, 0), (.4, .0), (.4, .95), (1.0, 1.3), (1.0, 1.5), (0, 1.55)])); t = top + 1.25
    prism(f, [(-.5, t), (W + .5, t), (c, t + 6.2)], -.8, .15, 'wall'); FAR or prism(f, [(5.6, t + .8), (W - 5.6, t + .8), (c, t + 3.7)], .15, .24, 'lioz', .03)
    for p, q in (((-.6, t), (c, t + 6.2)), ((c, t + 6.2), (W + .6, t))): d = np.array([-(q[1] - p[1]), q[0] - p[0]]); d = d / np.hypot(*d) * .55; prism(f, [p, q, (q[0] + d[0], q[1] + d[1]), (p[0] + d[0], p[1] + d[1])], -.9, .95, 'lioz', L(.06, 0))
    urn(f, -.1, 1.0, t, 5.0); urn(f, -.1, W - 1.0, t, 5.0); urn(f, -.1, c, t + 6.2, 4.2); stand(m, f, (-145.6, -551.15), (-145.6, -572.15))
    for y in (-572.14, -551.16): box(m, -145.58, -143.5, min(y, y + (1 if y < -560 else -1)), max(y, y + (1 if y < -560 else -1)), g - .4, 15.6, 'pier', 0, True)
    # nave: south wall over the museum wing, north wall, roof, back
    f = Mesh(); pp = [4.5, 11.0, 20.5, 27.0, 34.0]; hh = [round_(x, 1.35, 10.5, 12.6) for x in pp]; pane(f, [(0, 9), (41, 9), (41, 15.6), (0, 15.6)], [] if FAR else hh, 0, 'plaster')
    for x, h in zip(pp, hh): pane(f, h, [], .03, 'blind', grey(.5)) if FAR else (ring(f, h, 0, h, -.3, 'lioz', grey(.85), True), pane(f, h, [], -.3, 'glass'), [box(f, -.295, -.25, x + a - .02, x + a + .02, 10.5, 13.2, 'white') for a in (-.3, 0, .3)], [box(f, -.295, -.25, x - .66, x + .66, z - .02, z + .02, 'white') for z in np.arange(10.9, 13, .45)], sweep(f, h, [(0, 0), (.2, 0), (.2, .06), (0, .06)], 'lioz'))
    box(f, 0, .3, 0, 1.4, 9, 15.6, 'pier'); moulding(f, 0, 41, 15.0, [(0, 0), (.12, .05), (.4, .45), (.4, .6), (0, .62)]); stand(m, f, (-145.6, -572.15), (-104.6, -572.15))
    f = Mesh(); pane(f, [(0, 9), (41, 9), (41, 15.6), (0, 15.6)], [], 0, 'plaster'); [pane(f, round_(x, 1.35, 10.5, 12.6), [], .03, 'blind', grey(.5)) for x in pp]; moulding(f, 0, 41, 15.0, [(0, 0), (.4, .45), (.4, .6), (0, .62)]); stand(m, f, (-104.6, -551.15), (-145.6, -551.15)); gable(m, -145.2, -104.6, -551.15, -561.6, -572.15, 15.5, 21.3, 15.5)
    x, y = -107.6, -569.8; box(m, x - 2.2, x + 2.2, y - 2.2, y + 2.2, 9, 22.0, 'plaster', 0, True); box(m, x - 2.5, x + 2.5, y - 2.5, y + 2.5, 22.0, 22.4, 'lioz', L(.05, 0), True); box(m, x - 1.9, x + 1.9, y - 1.9, y + 1.9, 22.4, 25.0, 'plaster', 0, True); [box(m, x + s * a - .55, x + s * a + .55, y + s * b - .55, y + s * b + .55, 22.7, 24.4, 'dark') for s in (-1, 1) for a, b in ((1.42, 0), (0, 1.42))]
    box(m, x - 2.15, x + 2.15, y - 2.15, y + 2.15, 25.0, 25.3, 'lioz', 0, True); lathe(m, [(1.7, 0), (1.75, .5), (1.2, 1.3), (.5, 1.8), (.35, 2.4), (.5, 2.8), (.1, 3.4), (0, 4.2)], (x, y, 25.3), 'lioz', L(16, 8))
    # museum wing in the south, plain strip in the north
    f = Mesh(); n = 9; p = (40.0 - 5.0) / n; hs = []
    for i in range(n):
        y = 3.2 + (i + .5) * p
        for z in (-1.15, 2.6):
            h = rect(y, 1.35, z, z + 2.1); hs.append(h); frame(f, y, 1.35, z, z + 2.1, .2, .05); pane(f, h, [], .03, 'museum', (.72, .60, .52)) if FAR else (ring(f, h, 0, h, -.55, 'museum', (.85, .74, .66), True), pane(f, h, [], -.55, 'museum', (.74, .60, .52)))
        FAR or (ring(f, q1 := round_(y, 2.0, g + .6, g + 2.5, 5), .02, [tuple(q) for q in inset(q1, .07)], .05, 'lioz', closed=True), pane(f, [tuple(q) for q in inset(q1, .07)], [], .03, 'museum', grey(.97)))
    if FAR: pane(f, [(0, g - .4), (40.65, g - .4), (40.65, 9.0), (0, 9.0)], [], 0, 'museum')
    else:
        for i in range(n): a, b = (0 if i == 0 else 3.2 + i * p), (40.65 if i == n - 1 else 3.2 + (i + 1) * p); pane(f, [(a, g - .4), (b, g - .4), (b, 9.0), (a, 9.0)], [h for h in hs if a < h[0][0] < b], 0, 'museum')
    moulding(f, 0, 40.65, -2.25, [(0, 0), (.06, .02), (.06, .14), (0, .16)], top=None); pane(f, [(.02, 3.5), (1.6, 3.5), (1.6, 8.6), (.02, 8.6)], [], .03, 'glass'); box(f, -.4, .28, -.28, 40.65, 9.0, 9.35, 'metal'); stand(m, f, (-145.05, -578.6), (-105.05, -579.2))
    f = Mesh(); pane(f, [(0, g - .4), (6.5, g - .4), (6.5, 9.0), (0, 9.0)], [], 0, 'museum'); pane(f, rect(2.6, 1.3, g, g + 2.9), [], .03, 'doorr'); frame(f, 2.6, 1.3, g + .2, g + 2.9, .25, .1); pane(f, [(4.9, 3.5), (6.48, 3.5), (6.48, 8.6), (4.9, 8.6)], [], .03, 'glass'); box(f, -.4, .28, 0, 6.78, 9.0, 9.35, 'metal')
    for a, b, t in ((.5, 1.25, (1, .30, .14)), (1.45, 3.1, (.95, 1.0, 1.05)), (3.3, 4.2, (.16, .16, .17))): box(f, .10, .13, a, b, g + 4.0, 8.7, 'banner', 0, True, tint=t)
    stand(m, f, (-145.05, -572.1), (-145.05, -578.6)); m.add([(-145.05, -578.6, 9.33), (-104.4, -579.21, 9.33), (-104.4, -571, 9.33), (-145.05, -571, 9.33)], [[0, 1, 2, 3]], 'metal')
    f = Mesh(); pane(f, [(0, g - .4), (40, g - .4), (40, 9.0), (0, 9.0)], [], 0, 'plaster'); [(pane(f, rect(1.8 + 3.3 * i, 1.2, z, z + 2), [], .03, 'blind', grey(.5)), frame(f, 1.8 + 3.3 * i, 1.2, z, z + 2, .16, .05)) for i in range(12) for z in (-4.0, -.3, 4.2)]; box(f, 0, .3, 0, 40, 9.0, 9.35, 'lioz'); stand(m, f, (-104.4, -544.35), (-144.4, -544.7)); m.add([(-144.4, -551.2, 9.33), (-104.4, -551.2, 9.33), (-104.4, -544.3, 9.33), (-144.4, -544.7, 9.33)], [[0, 1, 2, 3]], 'metal', tint=grey(1.6))
    f = Mesh(); pane(f, [(0, g - .4), (6.5, g - .4), (6.5, 9.0), (0, 9.0)], [], 0, 'plaster'); stand(m, f, (-144.4, -544.7), (-144.4, -551.2)); f = Mesh(); pane(f, [(0, g - .4), (34.84, g - .4), (34.84, 9.35), (0, 9.35)], [], 0, 'plaster'); stand(m, f, (-104.4, -579.2), (-104.4, -544.3)); f = Mesh(); pane(f, [(0, 9), (21, 9), (21, 15.6), (0, 15.6)], [], 0, 'plaster'); stand(m, f, (-104.6, -572.15), (-104.6, -551.15))      # east end: wings, nave
def build(m): ministry(m); church(m)
