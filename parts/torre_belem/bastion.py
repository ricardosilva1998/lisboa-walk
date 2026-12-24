# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The river bastion: battery with gun ports, terrace with shields, six watch turrets, courtyard, door side with the small outwork."""
from shapes import *
from tower import gargoyle
RIM = [(-12.6, -3.1), (-12.6, -27.6), (-4.9, -34.0), (4.8, -34.2), (12.6, -27.9), (12.6, -2.8)]
SKIRT = [(-14.0, -1.7), (-13.9, -28.4), (-5.5, -35.5), (5.3, -35.7), (14.0, -28.5), (14.1, -1.3)]
FOOT, ROPE, SILL, TOP, FLOOR = -8.8, -3.65, -2.43, -1.15, -2.65
PORTS = [[5.3, 9.35, 13.35, 17.4, 21.4], [3.1, 6.9], [1.9, 4.85, 7.8], [3.1, 6.9], [3.4, 7.42, 11.44, 15.46, 19.48]]                                # metres along each wall, from its left end
MERLONS = [[3.9 + 2.03 * i for i in range(10)], [2.2, 4.1, 6.0, 7.9], [2.0, 3.9, 5.8, 7.7], [2.1, 4.0, 5.9, 7.8], [2.5 + 2.03 * i for i in range(10)]]
def port(m, y, z0=-7.95, z1=-6.45, w=1.45):
    """Gun port: thin dressed frame, short splay in shade, square black hole (photos 32, 104); returns the hole."""
    h = z1 - z0; r = w * .32; D = min(.4, w * .3); a, b = [(y - w / 2, z0), (y + w / 2, z0), (y + w / 2, z1), (y - w / 2, z1)], [(y - r, z0 + .2 * h), (y + r, z0 + .2 * h), (y + r, z1 - .16 * h), (y - r, z1 - .16 * h)]
    for i, t0, t1 in ((0, (.85, .80, .71), (.52, .48, .41)), (1, (.50, .47, .41), (.22, .20, .18)), (2, (.34, .31, .27), (.12, .11, .10)), (3, (.50, .47, .41), (.22, .20, .18))):      # sill, right, top, left
        k, n = (i + 1) % 4, L(6, 1); A, B = np.array(a[i]), np.array(a[k]); C, E = np.array(b[i]), np.array(b[k])
        m.add([(0, *(A + (B - A) * q / n)) for q in range(n + 1)] + [(-D, *(C + (E - C) * q / n)) for q in range(n + 1)], [[q, n + 1 + q, n + 2 + q, q + 1][::-1] for q in range(n)], 'wall', tint=[t0] * (n + 1) + [t1] * (n + 1))
    m.add([(-D, *p) for p in b] + [(-1.6, *p) for p in b], [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4][::-1] for i in range(4)], 'trim', tint=[(.07, .065, .06)] * 4 + [(.02, .02, .02)] * 4); m.add([(-1.55, *p) for p in b], [[0, 1, 2, 3]], 'dark')
    if not FAR:
        e = min(.13, w * .15)
        for c0, c1, d0, d1 in ((y - w / 2 - e, y - w / 2, z0, z1), (y + w / 2, y + w / 2 + e, z0, z1), (y - w / 2 - e, y + w / 2 + e, z1, z1 + e), (y - w / 2 - e, y + w / 2 + e, z0 - e, z0)): box(m, -.02, .035, c0, c1, d0, d1, 'trim', .012, True, (1, .97, .91))
    return a
def wall_piece(m, a, b, ports, merl, door=None):
    n = math.dist(a, b); f = Mesh(); hs = [port(f, y) for y in ports]
    if door: hs.append(door(f))
    pane(f, [(0, FOOT - .1), (n, FOOT - .1), (n, SILL), (0, SILL)], hs, 0, 'wall'); f.add([(-.75, 0, SILL), (-.75, n, SILL), (0, n, SILL), (0, 0, SILL)], [[0, 3, 2, 1]], 'crust', tint=GREY); f.add([(-.75, 0, FLOOR), (-.75, n, FLOOR), (-.75, n, SILL), (-.75, 0, SILL)], [[1, 0, 3, 2]], 'trim', tint=GREY)
    for y in merl: merlon(f, y, SILL, TOP, 1, .72, 0, WHITE)
    if not FAR and n > 8:
        for y in merl[1::3]: gargoyle(f, y + 1.0, ROPE)
    stand(m, f, a, b)
def walls(m):
    for a, b, p, k in zip(RIM, RIM[1:], PORTS, MERLONS): wall_piece(m, a, b, p, k)
    L_ = [(*p, ROPE) for p in RIM]; rope(m, L_, .15, False, 'trim', WHITE, 3); fringe(m, L_, ROPE - .12)
    n = len(RIM); rows = L(6, 2)                                       # sloping foot
    rows = L(7, 1); tone = lambda t: tuple(np.interp(t, (0, .10, .24, .62, 1), k) for k in ((1.35, .95, .62, .42, .30), (1.18, .84, .58, .42, .33), (.78, .62, .50, .35, .25)))      # yellow line on top, dark stone, green-black weed (photos 32, 104)
    slopes = [(RIM[i], RIM[i + 1], SKIRT[i + 1], SKIRT[i]) for i in range(n - 1)] + [((-6.6, RIM[0][1]), RIM[0], SKIRT[0], (-6.6, SKIRT[0][1])), (RIM[-1], (6.6, RIM[-1][1]), (6.6, SKIRT[-1][1]), SKIRT[-1])]
    for a, b, c, d in [[np.array(q, float) for q in s_] for s_ in slopes]:
        k = math.dist(a, b); e = np.array(((b - a)[1], -(b - a)[0])) / k
        m.add([(*a, FOOT), (*b, FOOT), (*c, FOOT - 1.75), (*d, FOOT - 1.75)], [[3, 2, 1, 0]], 'skirt', tint=(.3, .3, .25)) if rows > 1 else None      # behind the courses, closes the corners
        for i in range(rows):                                          # every course stands a little proud of the one above
            t0, t1 = i / rows, (i + 1) / rows; q = L(.030, 0); P = lambda p, r, t, g: (*(p + (r - p) * t + e * g), FOOT - 1.75 * t + g * .6); v = [P(a, d, t0, q if i else 0), P(b, c, t0, q if i else 0), P(b, c, t1, 0), P(a, d, t1, 0), P(a, d, t0, 0), P(b, c, t0, 0)]; u = [(float((np.array(p[:2]) - a) @ (b - a)) / k / 3.2, -2.24 * t / 3.2) for p, t in zip(v, (t0, t0, t1, t1))]      # metres along the wall: joints stay square
            m.add(v, [[3, 2, 1, 0]] + ([[0, 1, 5, 4]] if i and q else []), 'skirt', uv=u + u[:2], tint=[tone(t0 + .02)] * 2 + [tone(t1)] * 2 + [(.3, .3, .25)] * 2)
        m.add([(*d, FOOT - 1.75), (*c, FOOT - 1.75), (*c, -11.7), (*d, -11.7)], [[3, 2, 1, 0]], 'skirt', tint=(.28, .31, .23))
RAIL, U, V0, V1 = -1.45, 3.13, -10.13, -21.95                     # balustrade of the courtyard: top, half width, ends. Columns on the corners, pinnacles at the thirds -18.0 and -14.07 (triangulated in photos 25, 104, 172; which is which: photo 156)
def top(m):
    """Terrace with the balustrade of the courtyard (photo 151). Seen from outside only its tips; from above all of it."""
    t = Mesh(); pane(t, ccw([(u * .97, v if i in (0, 5) else v + .6) for i, (u, v) in enumerate(RIM)]), [[(2.95, V1 + .2), (2.95, V0 - .2), (-2.95, V0 - .2), (-2.95, V1 + .2)]], 0, 'floor'); m.add([(y, z, FLOOR) for o, y, z in t.v], t.f, 'floor')
    c = [(2.95, V0 - .2), (-2.95, V0 - .2), (-2.95, V1 + .2), (2.95, V1 + .2)]; m.add([(*p, FLOOR) for p in c] + [(*p, -7.) for p in c], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[7, 6, 5, 4][::-1]], 'wall', tint=GREY)
    q = [(U, V1), (U, V0), (-U, V0), (-U, V1)]; h = RAIL - FLOOR
    for a, b in zip(q, q[1:] + q[:1]):
        n = math.dist(a, b); f = Mesh(); fence(f, n, h, 3 if n > 9 else 2, .5 if n > 9 else .9); N = 0; hs = [] if FAR or not N else [x for i in range(N) for x in lobes4((i + .5) * n / N, h * .46)]
        if N:
            for i in range(N):
                y = (i + .5) * n / N; q = [(y + .235 * a + .245 * math.cos(x), h * .46 + .235 * b + .245 * math.sin(x)) for a, b, w0 in ((1, 1, -.25), (-1, 1, .25), (-1, -1, .75), (1, -1, 1.25)) for x in np.linspace(w0 + .02, w0 + .98, 9) * math.pi + 0]
                sweep(f, q, [(-.01, 0), (.055, 0), (.045, .05), (.005, .05)], 'trim', WHITE, True); [f.add([(.004, y + a, h * .46 + c), (.004, y + b, h * .46 + c), (.004, y + b, h * .46 + d), (.004, y + a, h * .46 + d)], [[0, 1, 2, 3]], 'trim', tint=(.5, .49, .47)) for a, b, c, d in ((-.012, .012, -.30, .30), (-.30, .30, -.012, .012))]
            [box(f, 0, .06, i * n / N - .07, i * n / N + .07, 0, h - .2, 'trim', .015) for i in range(N + 1)]; fringe(f, [(.075, 0, 0), (.075, n, 0)], h - .10, unit=.14, holes=False)
        f.v = [(o, y, z + FLOOR) for o, y, z in f.v]; stand(m, f, a, b)
    for u, v in ((U, V1), (-U, V1), (U, V0), (-U, V0)):                                                                                   # columns with a carved ball on the corners
        lathe(m, [(.40, 0), (.38, .07), (.28, .20), (.19, .42), (.165, .52), (.165, 1.30), (.21, 1.33), (.21, 1.40), (.16, 1.43), (.14, 1.60), (.20, 1.63), (.20, 1.68)] if not FAR else [(.38, 0), (.17, .5), (.17, 1.4), (.2, 1.68)], (u, v, RAIL), 'trim', L(14, 5), GREY); ball(m, (u, v, RAIL + 1.85), .19, 'trim', L(12, 5), L(8, 3), GREY); [ball(m, (u + .175 * math.cos(a) * math.cos(e), v + .175 * math.sin(a) * math.cos(e), RAIL + 1.85 + .175 * math.sin(e)), .045, 'trim', 6, 4) for e in (-.5, .25, .9) for a in (np.arange(8) + e) * T / 8 if not FAR]; lathe(m, [(.07, 0), (.10, .05), (.04, .12), (0, .14)], (u, v, RAIL + 2.02), 'trim', L(8, 4), GREY)
    for u, v in [(x, y) for x in (-U, U) for y in (V1 + (V0 - V1) / 3, V1 + (V0 - V1) * 2 / 3)]: twist(m, u, v)
    virgin(m)
def fence(f, n, h, groups, mid):
    """One side of the courtyard: plain blocks at the ends and between the groups, in each group panels with a cross in a carved four-leaf ring, small posts between them, carved band on top (photos 156, 200)."""
    end = .62; k = 3 if groups == 3 else 2; p = (n - 2 * end - (groups - 1) * mid) / (groups * k); top = h - .22; cuts = [(0, end)]; mids = []; y = end
    for g in range(groups):
        mids += [y + (i + .5) * p for i in range(k)]; y += k * p
        cuts.append((y, y + (mid if g < groups - 1 else end))); y += mid
    cz = .05 + (top - .05) / 2; s = min(p - .16, top - .08) / 2 / .50; hs = [] if FAR else [[(c + (a - c) * s, cz + (b - cz) * s) for a, b in q] for c in mids for q in lobes4(c, cz)]; slab(f, [(0, 0), (n, 0), (n, top), (0, top)], hs, -.24, 0, 'trim', (.70, .69, .66))
    for a, b in cuts: g = RND.uniform(.85, 1.05) if not FAR else .95; box(f, -.26, .075, a, b, 0, top * .46, 'trim', L(.012, 0), True, times((.98, .96, .92), g)); box(f, -.26, .075, a, b, top * .46 + .004, top, 'trim', L(.012, 0), True, times((.95, .94, .91), .9 * g))
    box(f, -.30, .10, -.04, n + .04, top, top + .035, 'trim', .01, True, WHITE); box(f, -.27, .07, -.04, n + .04, top + .035, h - .055, 'trim', 0, True, (.50, .49, .47)); box(f, -.31, .115, -.05, n + .05, h - .055, h, 'trim', .015, True, WHITE)
    if FAR: return
    for i in range(1, len(mids)):
        if mids[i] - mids[i - 1] < p * 1.05: c = (mids[i] + mids[i - 1]) / 2; box(f, 0, .07, c - .065, c + .065, 0, top, 'trim', .012, tint=(.93, .90, .88)); [box(f, 0, .088, c - .075, c + .075, a, b, 'trim', .008, tint=(.95, .93, .90)) for a, b in ((0, .12), (top - .10, top))]
    for c in mids:
        ring_ = lambda g: [(c + s * (.235 * a + (.225 + g) * math.cos(x)), cz + s * (.235 * b + (.225 + g) * math.sin(x))) for a, b, w0 in ((1, 1, -.25), (-1, 1, .25), (-1, -1, .75), (1, -1, 1.25)) for x in np.linspace(w0 + .03, w0 + .97, 7) * math.pi]
        sweep(f, ring_(.045), [(0, 0), (.030, 0), (.026, .035), (.004, .035)], 'trim', WHITE, True); sweep(f, ring_(.005), [(0, 0), (.026, 0), (.022, .028), (.004, .028)], 'trim', (.95, .94, .92), True); q = .305 * s
        pl = [(c + a, cz + b) for a, b in ((-q, -q), (q, -q), (q, q), (-q, q))]; hh = [[(c + (a - c) * s, cz + (b - cz) * s) for a, b in z] for z in lobes4(c, cz)]
        for d, (a, b) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):                                       # four arms, wider at their ends
            e = [(0, -.035), (.5, -.05), (.8, -.085), (1, -.17), (1, .17), (.8, .085), (.5, .05), (0, .035)]; prism(f, [(c + q * (x * a - w * b), cz + q * (x * b + w * a)) for x, w in e], 0, .042, 'trim', 0, WHITE); f.add([(.0435, c + x * a - w * b, cz + x * b + w * a) for x, w in ((0, -.014), (.24 * s, -.014), (.24 * s, .014), (0, .014))], [[0, 1, 2, 3]], 'trim', tint=(.16, .16, .15))
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)): w = math.atan2(b, a); [tube(f, [(.005, c + a * (p / 2 - .10) + .0, cz + b * (top / 2 - .065)), (.028, c + a * (p / 2 - .15) + d * .05 * b, cz + b * (top / 2 - .11) - d * .05 * a), (.008, c + a * (p / 2 - .20) + d * .085 * b, cz + b * (top / 2 - .12) - d * .085 * a)], [.020, .024, .010], 'trim', 5, True, (.9, .89, .86)) for d in (0,)]
    z = (top + .035 + h - .055) / 2; r = (h - .055 - top - .035) / 2                                       # band of little squares, each with a flower
    for i, y in enumerate(np.arange(.10, n - .05, .20)):
        box(f, .07, .092, y - .062 - .010, y - .062 + .010, z - r, z + r, 'trim', tint=(.95, .93, .90)); w = i * .7; f.add([(.072, y + .046 * math.cos(w + x) * (1 if j % 2 else .62), z + .046 * math.sin(w + x) * (1 if j % 2 else .62)) for j, x in enumerate(np.arange(8) * T / 8)] + [(.100, y, z)], [[j, (j + 1) % 8, 8] for j in range(8)], 'trim', tint=(1, .98, .95))
def lobes4(cy, cz):
    """Four round holes of a quatrefoil with the arms of a cross left between them (photos 151, 200)."""
    return [ccw([(cy + a * max(.055 + .10 * max(0, y - .2), x), cz + b * max(.055 + .10 * max(0, x - .2), y)) for t in np.arange(14) * T / 14 for x, y in [(.235 + .225 * math.cos(t), .235 + .225 * math.sin(t))]]) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
def twist(m, u, v):
    """Slim eight-sided pinnacle, turned a little as it goes up (photo 156)."""
    p = [(.36, 0), (.35, .07), (.22, .22), (.20, .30), (.21, .34)] + [(.21 - .15 * t, .34 + 1.16 * t) for t in np.linspace(.12, 1, 7)] + [(.09, 1.53), (.09, 1.60), (.05, 1.66), (0, 1.72)] if not FAR else [(.36, 0), (.2, .32), (0, 1.72)]
    n = L(8, 4); w = lambda h, i: i * T / n + max(0, h - .34) * .9; c = len(p); m.add([(u + r * math.cos(w(h, i)), v + r * math.sin(w(h, i)), RAIL + h) for r, h in p for i in range(n)], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(c - 1) for i in range(n)], 'trim', tint=GREY)
    if not FAR: [ball(m, (u + (.225 - .15 * t) * math.cos(w(.34 + 1.16 * t, i)), v + (.225 - .15 * t) * math.sin(w(.34 + 1.16 * t, i)), RAIL + .34 + 1.16 * t), .030 - .010 * t, 'trim', 5, 3) for i in range(0, 8, 2) for t in np.linspace(.08, .92, 7)]
def stage(m, f):
    """Drawn about twice too big at first: brings her to size (canopy tip 2.5, photos 104, 172) on her pedestal behind the balustrade."""
    k = .53; f.v = [(o * k, y * k, -1.18 + (z + .85) * k) for o, y, z in f.v]; box(f, -.30, .22, -.42, .42, FLOOR, -1.16, 'trim', .03, True, GREY); out(m, f, (0, V1 - .22), 270)
def virgin(m):
    """Our Lady of Safe Homecoming under her canopy, looking over the river."""
    f = Mesh(); z = -.85
    for s in (-1, 1): rope(f, [(.05, s * .62, z), (.05, s * .62, z + 3.4)], .13, False, 'trim', WHITE, 2, 1.4, full=True) if not FAR else tube(f, [(.05, s * .62, z), (.05, s * .62, z + 3.4)], .13, 'trim', 5)
    [rope(f, [(-.50, s * .66, z), (-.50, s * .66, z + 3.4)], .11, False, 'trim', GREY, 2, 1.4, full=True) for s in (-1, 1) if not FAR]; [leaf(f, -.24, s * .60, z + .25 + .42 * i, s * math.pi / 2, 1.1, 'trim', GREY) for s in (-1, 1) for i in range(L(7, 0))]
    box(f, -.50, -.15, -.60, .60, z, z + 3.45, 'trim', 0, True, GREY); f.add([(.90 * math.cos(a), .90 * math.sin(a), z + 3.40) for a in (np.arange(8) + .5) * T / 8], [list(range(8))[::-1]], 'trim', tint=(.35, .34, .33)); loft(f, .05, 0, [(.10, -1.1), (.18, -1.0), (.30, -.75), (.55, -.35), (.60, -.2), (.60, -.05), (.52, 0), (.52, .08)], z, 8, .5, 'trim')
    if FAR: loft(f, .0, 0, [(.78, 3.35), (.85, 3.45), (.85, 3.65), (.70, 3.7), (.70, 4.5), (.76, 4.6), (.52, 4.7), (.42, 5.4), (.22, 5.8), (.36, 5.95), (.36, 6.1), (.14, 6.25), (.26, 6.5), (.10, 6.75), (0, 6.95)], z, 8, .5, 'trim', GREY)
    if FAR: loft(f, .1, 0, [(.36, .08), (.34, 1.4), (.38, 2.0), (.18, 2.35), (.20, 2.7), (.10, 3.0)], z, 6, .5, 'trim'); stage(m, f); return
    old = (.74, .72, .68); box(f, -.66, -.30, -.50, .50, z, z + 3.45, 'trim', .05, True, (.70, .68, .64))
    for s in (-1, 1):                                                  # carved pier: panel between two turned shafts, mouldings, candelabra of leaves, a pinnacle above (photo 156)
        box(f, -.62, -.12, s * .62 - .08, s * .62 + .08, z, z + 3.42, 'trim', .03, True, old); [rope(f, [(o, s * .68, z + .30), (o, s * .68, z + 3.30)], .055, False, 'trim', old, 2, .8, full=True) for o in (-.60, -.14)]
        for h, t, e in ((0, .16, .10), (.16, .10, .06), (1.62, .08, .05), (1.70, .07, .09), (3.26, .08, .06), (3.34, .12, .11)): box(f, -.64 - e, -.10 + e * .6, s * .66 - .06 - e, s * .66 + .06 + e, z + h, z + h + t, 'trim', .02, True, times(old, .9 + e))
        for h in (.42, .66, .90, 1.14, 1.36, 1.90, 2.14, 2.38, 2.62, 2.86, 3.08): leaf(f, -.37 + .05 * math.sin(h * 9), s * .70, z + h, s * math.pi / 2, .95, 'trim', old); ball(f, (-.37 - .11 * math.sin(h * 9), s * .71, z + h + .10), .036, 'trim', 7, 5, old)
        tube(f, [(-.50, s * .62, z + 3.45), (-.50, s * .62, z + 4.55)], [.10, .075], 'trim', 6, tint=old); lathe(f, [(.13, 0), (.14, .06), (.08, .12), (.03, .52), (.055, .58), (0, .68)], (-.50, s * .62, z + 4.5), 'trim', 6); [leaf(f, -.50, s * (.72 - .03 * i), z + 3.62 + .30 * i, s * math.pi / 2, .7, 'trim', old) for i in range(3)]
    [leaf(f, -.70, y, z + h, math.pi, 1.0, 'trim', (.85, .83, .79)) for y in (-.33, 0, .33) for h in np.arange(.3, 3.2, .36)]; [rope(f, [(-.72, y, z), (-.72, y, z + 3.4)], .07, False, 'trim', WHITE, 2, 1.0, full=True) for y in (-.5, -.17, .17, .5)]      # carved back under the canopy
    f.add([(-.13 + .10 * math.cos(a), .60 * math.sin(a), z + h) for h in (.1, 3.40) for a in np.linspace(-1.5, 1.5, 9)], [[i, i + 1, i + 10, i + 9] for i in range(8)], 'trim', True, (.42, .41, .39))
    # canopy (photos 151, 156): moulded ring, open arches with gables between eight buttresses, a ribbed cone and two carved knobs
    loft(f, 0, 0, [(.70, 3.35), (.86, 3.42), (.86, 3.50), (.80, 3.53), (.80, 3.60), (.87, 3.63), (.87, 3.70), (.60, 3.72), (.60, 4.62), (.86, 4.66), (.86, 4.74), (.62, 4.78), (.50, 5.05), (.36, 5.45), (.24, 5.72), (.30, 5.74), (.30, 5.80), (.16, 5.84), (.13, 6.25), (.20, 6.28), (.10, 6.62), (.06, 6.72)], z, 8, .5, 'trim', [(.92, .90, .87)] * 56 + [(.40, .39, .37)] * 16 + [(.92, .90, .87)] * 104)
    bunch(f, (0, 0, z + 5.80), .34, .36, WHITE, 1500, 1); bunch(f, (0, 0, z + 6.26), .26, .28, WHITE, 1100, 2); ball(f, (0, 0, z + 6.76), (.13, .13, .15), 'trim', 10, 8); [bunch(f, (.50 * math.cos(a), .50 * math.sin(a), z + 4.82), .12, .22, WHITE, 350, 3) for a in np.arange(8) * T / 8]
    for i in range(8):
        w0, w1 = (i + .5) * T / 8, (i + 1.5) * T / 8; A_, B_ = [np.array((.78 * math.cos(w), .78 * math.sin(w), z)) for w in (w0, w1)]; H_ = lambda t, h, k=1.: tuple((A_ + (B_ - A_) * t) * (k, k, 1) + (0, 0, h))
        tube(f, [H_(.10, 3.72), H_(.10, 4.05), H_(.18, 4.24), H_(.34, 4.38), H_(.5, 4.46), H_(.66, 4.38), H_(.82, 4.24), H_(.90, 4.05), H_(.90, 3.72)], .034, 'trim', 6); tube(f, [H_(.5, 3.72, .97), H_(.5, 4.12, .97)], .026, 'trim', 6); [tube(f, [H_(.5, 4.12, .97), H_(.5 + e * .16, 4.24, .97), H_(.5 + e * .34, 4.08, .97)], .022, 'trim', 5) for e in (-1, 1)]
        tube(f, [H_(.06, 4.42, 1.03), H_(.5, 4.92, 1.03), H_(.94, 4.42, 1.03)], .036, 'trim', 6); ball(f, H_(.5, 4.99, 1.03), .060, 'trim', 7, 5); [ball(f, H_(q, 3.565, 1.06), .034, 'trim', 5, 4) for q in np.linspace(.1, .9, 6)]
    for a in np.arange(8) * T / 8 + T / 16:
        p = (.74 * math.cos(a), .74 * math.sin(a)); tube(f, [(*p, z + 3.45), (*p, z + 5.0)], [.07, .05], 'trim', 6); lathe(f, [(.09, 0), (.03, .35), (.06, .4), (0, .5)], (*p, z + 5.0), 'trim', 6); [leaf(f, p[0] * .9, p[1] * .9, z + 3.62 + .5 * i, a, .7) for i in range(2)]
        tube(f, [(p[0] * .85, p[1] * .85, z + 4.6), (p[0] * .6, p[1] * .6, z + 5.25), (p[0] * .28, p[1] * .28, z + 5.8)], .045, 'trim', 5)
    t = Mesh(); n, R_ = 64, 30; g = np.random.default_rng(156); fa = np.sort(g.uniform(0, T, 13)); fp = g.uniform(-.5, .5, 13); V_ = []                   # gown: folds fall from the hip and spread at the feet
    for i in range(R_ + 1):
        h = i / R_; r = float(np.interp(h, (0, .10, .35, .60, .72, .84, .92, .97, 1), (.45, .40, .35, .32, .285, .32, .335, .22, .12))); amp = .115 * (1 - h) ** .7 + .012; sway = .13 * math.sin(math.pi * h)
        for a in np.arange(n) * T / n: q = sum(math.exp(-((((a - f - k * (1 - h)) + math.pi) % T - math.pi) / (.10 + .05 * (1 - h))) ** 2) for f, k in zip(fa, fp)); e = r + amp * (min(q, 1.2) - .45); V_.append((.13 + .92 * e * math.cos(a), sway + e * math.sin(a), z + .08 + 2.38 * h))
    t.add(V_, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(R_) for j in range(n)] + [list(range(n))[::-1], [R_ * n + j for j in range(n)]], 'trim', True)
    for i in range(6): d = i / 5; tube(t, [(.20, .34 - .03 * i, z + 1.72 - .10 * i), (.39 + .012 * i, .12, z + 1.34 - .13 * i), (.40 + .008 * i, -.10, z + 1.36 - .12 * i), (.24, -.31, z + 1.62 - .07 * i)], [.026, .048, .046, .026], 'trim', 6, True)                                    # cloak drawn across the front
    for s_ in (-1, 1): tube(t, [(.02, s_ * .20, z + 2.42), (.06, s_ * .36, z + 2.10), (.10, s_ * .43, z + 1.55), (.16, s_ * .40, z + .95), (.10, s_ * .44, z + .30)], [.07, .075, .06, .06, .05], 'trim', 8, True); ball(t, (.50, s_ * .13 + .02, z + .11), (.11, .06, .05), 'trim', 8, 6)
    ball(t, (.06, .03, z + 2.69), (.15, .150, .185), 'trim', 14, 10); tube(t, [(.10, .02, z + 2.34), (.13, .03, z + 2.60)], [.095, .075], 'trim', 9, True)      # veil and neck; the face comes after the fusing
    for e in (-1, 1): [tube(t, [(.20 - .03 * i, .03 + e * (.105 + .02 * i), z + 2.76), (.17 - .03 * i, .03 + e * (.135 + .025 * i), z + 2.55), (.18 - .04 * i, .03 + e * (.16 + .04 * i), z + 2.32)], [.022, .030, .020], 'trim', 6, True) for i in range(3)]
    tube(t, [(.10 + .16 * math.cos(a), .03 + .15 * math.sin(a), z + 2.86) for a in np.arange(17) * T / 16], .030, 'trim', 6, up=(0, 0, 1)); [(tube(t, [(.10 + .16 * math.cos(a), .03 + .15 * math.sin(a), z + 2.87), (.10 + .19 * math.cos(a), .03 + .18 * math.sin(a), z + 3.02)], [.034, .016], 'trim', 6, True), ball(t, (.10 + .19 * math.cos(a), .03 + .18 * math.sin(a), z + 3.04), .028, 'trim', 6, 5)) for a in np.arange(8) * T / 8]      # crown
    tube(t, [(.12, .34, z + 2.16), (.20, .46, z + 1.80), (.36, .30, z + 1.66), (.47, .08, z + 1.70)], [.095, .10, .075, .045], 'trim', 9, True); tube(t, [(.12, -.32, z + 2.16), (.18, -.47, z + 1.78), (.38, -.40, z + 1.62), (.50, -.18, z + 1.60)], [.095, .10, .08, .05], 'trim', 9, True)
    ball(t, (.39, -.29, z + 1.90), (.15, .145, .20), 'trim', 12, 9); ball(t, (.39, -.29, z + 2.26), (.085, .09, .105), 'trim', 12, 9); [ball(t, (.40 + .09 * math.cos(a) * math.cos(e), -.29 + .09 * math.sin(a) * math.cos(e), z + 2.26 + .115 * math.sin(e)), .030, 'trim', 6, 5) for e in (.45, 1.0) for a in np.arange(9) * T / 9 if math.cos(a) < .75 or e > .9]
    tube(t, [(.42, -.24, z + 1.76), (.56, -.10, z + 1.66), (.55, -.04, z + 1.48)], [.098, .080, .050], 'trim', 7, True); tube(t, [(.44, -.36, z + 1.76), (.58, -.26, z + 1.62), (.57, -.22, z + 1.45)], [.098, .080, .050], 'trim', 7, True); tube(t, [(.42, -.20, z + 2.04), (.50, -.06, z + 2.00), (.46, .06, z + 2.10)], [.062, .054, .038], 'trim', 6, True)
    t = fuse(t, .0165, 9000, .8); d = np.load(HERE / 'head.npz')
    def head(c, size, yaw, nod):                                       # photo 218: broad calm faces, hers lifted a little
        q = d['v'].astype(float) * size; a, b = math.cos(nod), math.sin(nod); q = np.c_[q[:, 0] * a - q[:, 2] * b, q[:, 1], q[:, 0] * b + q[:, 2] * a]; a, b = math.cos(yaw), math.sin(yaw); t.add((np.c_[q[:, 0] * a - q[:, 1] * b, q[:, 0] * b + q[:, 1] * a, q[:, 2]] + c).tolist(), d['f'].tolist(), 'trim', True)
    head((.165, .03, z + 2.685), (.36, .36, .36), -.12, .10); head((.425, -.29, z + 2.235), (.225, .27, .21), .25, .06)
    for e in (.35, .75, 1.15): [ball(t, (.40 + .125 * math.cos(a + e) * math.cos(e), -.29 + .128 * math.sin(a + e) * math.cos(e), z + 2.27 + .118 * math.sin(e)), .034, 'trim', 7, 5) for a in np.arange(11) * T / 11 if math.cos(a + e - .25) < .35 or e > 1]      # his curls
    bunch(t, (.52, .06, z + 1.80), .085, .17, WHITE, 500, 4)                      # the grapes in her hand
    g = np.random.default_rng(218)
    for e in (-1, 1):                                                  # long wavy hair beside the face
        for i in range(6): w = g.uniform(0, T); tube(t, [(.235 - .034 * i - .10 * k + .010 * math.sin(9 * k + w), .03 + e * (.080 + .013 * i + .045 * k + .009 * math.sin(11 * k + w)), z + 2.80 - .62 * k) for k in np.linspace(0, 1, 12)], np.linspace(.013, .017, 12).tolist(), 'trim', 5, True)
    for a in np.arange(13) * T / 13: ball(t, (.105 + .150 * math.cos(a), .03 + .142 * math.sin(a), z + 2.862), (.030, .030, .026), 'trim', 7, 5)      # flowers on her band
    t.v = [(o * 1.02, y * 1.16, z + (h - z) * 1.04) for o, y, h in t.v]; f.join(t); stage(m, f)
def turrets(m):
    lv = dict(rope=-3.64, dome=-.33, win=(-1.75, -.80), tri=-3.36, ropes=[-4.64, -5.76], end=-6.25, top=1.04, tip=3.46)
    for (u, v), foot, d, tall, low in (((12.4, -4.0), 5, 20, (30, -110, 170), (-20, 80)), ((12.4, -28.5), 4, -25, (-75, 110), (35,)), ((4.76, -34.14), 3, -70, (-60, 100), (-10, -130)), ((-4.76, -34.14), 2, -110, (-120, 80), (-170, -50)), ((-12.4, -28.5), 1, 205, (255, 70), (145,)), ((-12.4, -4.0), 0, 160, (150, -60), (200, 100))):
        k = dict(lv) if foot else {**lv, 'tip': 2.9}; turret(m, (u, v), RIM[foot], k, 1.38, d, 'four', 16, tall, low, fine=2); w = math.radians(d); spout(m, (u + 1.42 * math.cos(w), v + 1.42 * math.sin(w)), d, -3.66, .95, WHITE)
# ---------- north side: the door by the tower, the west recess, the small battlemented block
def carved_arch(m, c, w, z0, zs, tint=WHITE):
    """Door jamb: round reveal, broad band full of beasts and scrolls (carving.py), twisted outer roll (photos 36, 170)."""
    n = L(20, 6); line = lambda g, n=n: [(c + w / 2 + g, z0)] + [(c + (w / 2 + g) * math.cos(a), zs + (w / 2 + g) * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)] + [(c - w / 2 - g, z0)]      # always a true half circle
    prof = [(.12, .10), (.05, .10), (.03, .035), (0, .015), (-.26, 0)] if not FAR else [(.12, .10), (-.26, 0)]; k = n + 3; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(line(0)), axis=0).T))] / 2.4
    for (oa, a), (ob, b) in zip(prof, prof[1:]): m.add([(oa, *q) for q in line(a)] + [(ob, *q) for q in line(b)], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'trim', not FAR, tint, [(oa / 2.4, x) for x in s] + [(ob / 2.4 - .02, x) for x in s])
    m.add([(.12, c - w / 2 - .1, z0), (.12, c + w / 2 + .1, z0), (-.30, c + w / 2, z0), (-.30, c - w / 2, z0)], [[0, 1, 2, 3]], 'floor', tint=(.8, .78, .74)); sweep(m, line(.10), [(0, 0), (.42, 0), (.42, .15), (.375, .165), (.35, .055), (.06, .055), (.035, .165), (0, .15)], 'trim', times(tint, .97))
    if FAR: pane(m, line(0), [], -.26, 'dark'); sweep(m, line(.5), [(0, 0), (.12, 0), (.12, .16), (0, .16)], 'trim', tint); return line(.10)
    import carving
    st, bs, H = carving.band(carving.DOOR, .29); soft = carving.blur(H, 14); W_ = len(bs); R = w / 2 + .305; hj = zs - z0; end = 2 * hj + math.pi * R; ib = [*range(0, W_ - 6, 11), W_ - 1]
    deep = np.clip((carving.blur(H, 60) - H) / .035, 0, 1)
    for r in range(carving.ROWS):
        rows = [*range(r * 1024, min((r + 1) * 1024, len(st) - 1), 11)] + [min((r + 1) * 1024, len(st) - 1)]
        if len(rows) > 2 and rows[-1] - rows[-2] < 4: rows.pop(-2)
        v, t, uv = [], [], []
        for i in rows:
            q = st[i] / st[-1] * end; a = np.clip((q - hj) / R, 0, math.pi); base = z0 + q if q < hj else zs if q <= hj + math.pi * R else zs - (q - hj - math.pi * R)
            for j in ib: rr = R + bs[j]; v.append((.052 + float(soft[i, j]), c + rr * math.cos(a), base + rr * math.sin(a))); g = .80 - .40 * float(deep[i, j]) - .08 * (abs(bs[j]) > .13); t.append(times((1., .965, .90), g)); uv.append(((i - r * 1024) / 1024, (r * 256 + 8 + j + .5) / 1024))
        K = len(ib); m.add(v, [[x * K + y, x * K + y + 1, x * K + K + y + 1, x * K + K + y] for x in range(len(rows) - 1) for y in range(K - 1)], 'carved', True, t, uv)
    rope(m, [(.09, *q) for q in line(.60, 34)][::-1], .095, False, 'trim', tint, 2, 1.1, full=True)
    for q in (.33, .67):                                               # knots of leaves that ride on the roll
        a = math.pi * q; bunch(m, (.17, c + (w / 2 + .60) * math.cos(a), zs + (w / 2 + .60) * math.sin(a) - .04), .15, .24, tint, 1100, int(q * 100))
    return line(.10)
def door(m):
    """North wall of the bastion beside the tower, from u 12.6 to 6.8 (y from its left end)."""
    a, b = (12.6, -2.8), (6.8, -3.0); n = math.dist(a, b); f = Mesh(); c = n - 1.55; hs = [carved_arch(f, c, 1.5, -7.45, -6.15)]; pc = (1.93, -6.70); K = L(48, 8); circ = lambda r: [(pc[0] + r * math.cos(x), pc[1] + r * math.sin(x)) for x in np.arange(K) * T / K]
    f.add([(0, *q) for q in circ(.36)] + [(-.35, *q) for q in circ(.27)] + [(-.9, *q) for q in circ(.21)], [[e * K + i, e * K + (i + 1) % K, e * K + K + (i + 1) % K, e * K + K + i] for e in (0, 1) for i in range(K)], 'trim', True, [WHITE] * K + [(.55, .53, .50)] * K + [(.10, .10, .10)] * K); f.add([(-.86, *q) for q in circ(.225)], [list(range(K))], 'dark'); sweep(f, circ(.375), [(-.03, -.05), (.105, -.05), (.105, .04), (.08, .075), (.015, .075), (-.03, .02)], 'trim', closed=True, smooth=True); hs.append(circ(.36))      # round stone ring, clear of the door column (photo 170)
    pane(f, [(0, FOOT - .1), (n + .3, FOOT - .1), (n + .3, ROPE), (0, ROPE)], hs, 0, 'wall')
    for y in (1.07, .43, -.43, -.99, -1.55, -2.11): corbel(f, c + y, .36, -4.62, ROPE - .06, .44, fine=True)      # the small arms hang free in the wide gap (photos 36, 170)
    f.add([(0, .8, ROPE - .06), (0, n, ROPE - .06), (.45, n, ROPE - .06), (.45, .8, ROPE - .06)], [[0, 1, 2, 3]], 'trim', tint=(.45, .44, .42)); g = Mesh(); slab(g, [(.8, ROPE - .06), (n, ROPE - .06), (n, SILL), (.8, SILL)], [], -.75, 0, 'wall', edge='trim'); [merlon(g, y, SILL, TOP, .95, .6) for y in (2.35, 4.35)]; rope(g, [(0, .8, ROPE), (0, n, ROPE)], .14, False, 'trim', WHITE, 3); f.join(g, (.45, 0, 0))
    O_ = [(0, -4.84), (.13, -4.79), (.215, -4.68), (.245, -4.52), (.235, -4.26)]; O_ = [(c + p, q) for p, q in O_] + [(c - p, q) for p, q in O_[:0:-1]]
    if FAR: prism(f, O_, 0, .22, 'trim')
    else:                                                              # small worn coat of arms under a curved hood
        t = Mesh(); prism(t, O_, -.03, .20, 'trim', .02); t.add([(-.03, *p) for p in O_], [list(range(len(O_)))[::-1]], 'trim')
        for p, q in ((0, -4.36), (-.115, -4.50), (0, -4.50), (.115, -4.50), (0, -4.65)): e = [(c + p + x * .042, q + z * .056) for x, z in ((0, -1.1), (.8, -.5), (.9, .8), (-.9, .8), (-.8, -.5))]; prism(t, e, .18, .235, 'trim'); t.add([(.18, *x) for x in e], [[4, 3, 2, 1, 0]], 'trim')
        for g_, r_ in ((0, .040), (.045, .034)): tube(t, [(.02 + .22 * min(1, k), c + (.255 + g_) * math.cos(x), -4.245 + (.115 + g_) * math.sin(x)) for x in np.linspace(-.12, math.pi + .12, 13) for k in (1,)], r_, 'trim', 8, True, up=(1, 0, 0))
        q = [(c + .27 * math.cos(x), -4.235 + .13 * math.sin(x)) for x in np.linspace(0, math.pi, 11)]; q2 = [(y, z + .045) for y, z in q[::-1]]; prism(t, ccw(q + q2), -.03, .25, 'trim'); t.add([(-.03, *p) for p in ccw(q + q2)], [list(range(22))[::-1]], 'trim')
        melt(f, t, .0125, 3600, WHITE)
        z0, zs = -7.45, -6.15; ln = lambda hw, sp, N=14: [(c + hw, z0)] + [(c + hw * math.cos(x), sp + min(hw, .98) * math.sin(x)) for x in np.linspace(0, math.pi, N + 1)] + [(c - hw, z0)]; prev = None      # deep passage: vault with ribs, darker and darker (photo 170)
        for o, hw, g in ((-.26, .75, .20), (-.29, .98, .16), (-1.0, .98, .085), (-1.0, .84, .15), (-1.2, .84, .10), (-1.2, .98, .05), (-2.1, .98, .035), (-2.1, .84, .075), (-2.3, .84, .05), (-2.3, .98, .028), (-3.3, .98, .02), (-3.3, .80, .040), (-3.5, .80, .025), (-3.5, .98, .014), (-4.7, .98, .010)):
            now = (o, ln(hw, zs), (g, g * .94, g * .84)); k = 17
            if prev: f.add([(prev[0], *q) for q in prev[1]] + [(o, *q) for q in now[1]], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'room', True, [prev[2] if prev[0] != o else now[2]] * k + [now[2]] * k)
            prev = now
        pane(f, prev[1], [], -4.68, 'dark'); [f.add([(p, c - .98, z0 - .005), (p, c + .98, z0 - .005), (q, c + .98, z0 - .005), (q, c - .98, z0 - .005)], [[0, 1, 2, 3]], 'room', tint=[(g,) * 3] * 2 + [(h_,) * 3] * 2) for p, q, g, h_ in ((-.26, -1.2, .30, .10), (-1.2, -2.6, .10, .03), (-2.6, -4.7, .03, .01))]
    for s, y_ in ((-1, c - 1.52), (1, c + 1.41)):                      # slim columns beside the door with a carved knob on top (photo 170)
        lathe(f, [(.125, 0), (.125, .10), (.095, .15), (.105, .20), (.082, .25), (.078, 1.25), (.092, 1.28), (.092, 1.33), (.078, 1.36), (.074, 2.46), (.105, 2.50), (.12, 2.58), (.09, 2.62), (.02, 2.66)] if not FAR else [(.12, 0), (.08, .2), (.08, 2.5), (.12, 2.6)], (.075, y_, -7.45), 'trim', L(14, 5)); bunch(f, (.10, y_, -4.86), .15, .27, WHITE, 1300, 9 + s)
        if FAR: continue
        e = np.array((.20, c + s * .74, -4.0)), np.array((2.75, c + s * .82, -7.5)); N = 46                                     # chain of the old drawbridge
        for i in range(N): p = e[0] + (e[1] - e[0]) * (i / N) + np.array((0, 0, -.35 * math.sin(i / N * math.pi))); d = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]); w = np.cross(d, (0, 1, 0)) if i % 2  else np.array((0, 1., 0)); tube(f, [p + d * .058 * math.cos(x) + w * .036 * math.sin(x) for x in np.arange(9) * T / 8], .013, 'chain', 5, up=tuple(np.cross(d, w)))
    if not FAR: [(box(f, 2.62, 2.88, c + s * .82 - .09, c + s * .82 + .09, -7.47, -7.44, 'iron', .006, True), sweep(f, [(c + s * .82 + .055 * math.cos(x), -7.42 + .055 * math.sin(x)) for x in np.arange(9) * T / 8][:-1], [(0, 2.74), (.018, 2.74), (.018, 2.76), (0, 2.76)], 'chain', closed=True)) for s in (-1, 1)]      # plates that hold the chains
    stand(m, f, a, b)
    f = Mesh(); a, b = (-6.8, -3.0), (-12.6, -3.1); n = math.dist(a, b); f.add([(-1.3, -.4, -11.), (-1.3, 3., -11.), (-1.3, 3., -4.), (-1.3, -.4, -4.)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'dark')      # low doorway in the inner corner (photo 172)
    y0, y1, z0, z1 = .25, 1.45, -7.9, -6.1; hs = [[(y0, z0), (y1, z0), (y1, z1), (y0, z1)]]
    q = [(o, y, z) for o in (0, -1.1) for y, z in hs[0]]
    for i, g in enumerate((.5, .38, .22, .38)): k = (i + 1) % 4; f.add([q[i], q[k], q[4 + k], q[4 + i]], [[3, 2, 1, 0]], L('room', 'dark'), tint=[(g, g * .94, g * .84)] * 2 + [(.015, .015, .015)] * 2)
    f.add(q[4:], [[0, 1, 2, 3]], 'dark')
    for c0, c1, d0, d1 in ((y0 - .2, y0, z0 - .05, z1), (y1, y1 + .2, z0 - .05, z1), (y0 - .2, y1 + .2, z1, z1 + .3), (y0 - .1, y1 + .1, z0 - .14, z0)): box(f, -.05, .09, c0, c1, d0, d1, 'trim', L(.025, 0), True, (.70, .66, .57))
    pane(f, [(-.3, FOOT - .1), (n, FOOT - .1), (n, SILL), (-.3, SILL)], hs, 0, 'wall'); [merlon(f, y, SILL, TOP, .95, .7) for y in (1.3, 3.3)]; rope(f, [(0, 0, ROPE), (0, n, ROPE)], .11, False, 'trim', WHITE, 3); stand(m, f, a, b)
def block(m):
    """Small battlemented outwork at the north-east corner of the tower (photos 29, 104)."""
    p = [(6.8, 1.6), (12.6, 1.6), (12.6, 7.2), (6.5, 7.2)]; z, t = -5.3, -4.88; f = Mesh(); pane(f, [(0, -10.4), (.8, -10.4), (.8, t), (0, t)], [], 0, 'wall'); stand(m, f, (6.5, 7.2), (6.5, 6.4))      # its end, let into the tower
    for a, b, lo in ((p[1], p[2], 2.9), (p[2], p[3], 0.)):
        n = math.dist(a, b); f = Mesh(); hs = []
        if not lo: hs = [port(f, 2.0, -7.6, -7.0, .5)]
        pane(f, [(lo, -10.4), (n, -10.4), (n, t), (lo, t)], hs, 0, 'wall'); [spike(f, y, t, -3.90, tint=(.66, .63, .58)) for y in np.arange(lo + .25, n, .86)]; rope(f, [(0, lo, z), (0, n, z)], .09, False, 'trim', GREY, 2); stand(m, f, a, b)
    q = [(12.6, 4.5), (11.4, 4.5), (11.4, 5.5), (6.8, 5.5)]                                                                                # inner faces towards the landing
    for a, b in zip(q[1:], q): n = math.dist(a, b); f = Mesh(); pane(f, [(0, -8.2), (n, -8.2), (n, t), (0, t)], [], 0, 'wall'); stand(m, f, a, b)
    g = [(6.8, 5.5), (11.4, 5.5), (11.4, 4.5), (12.6, 4.5), (12.6, 7.2), (6.5, 7.2)]; plate(m, g, t, 'crust', GREY); plate(m, [(6.8, 1.4), (12.42, 1.4), (12.42, 4.5), (11.4, 4.5), (11.4, 5.5), (6.8, 5.5)], -7.65, 'floor', GREY)
    for a, b in (((12.42, 1.4), (12.42, 4.5)), ((6.8, 1.4), (12.42, 1.4))): n = math.dist(a, b); f = Mesh(); pane(f, [(0, -10.6), (n, -10.6), (n, -7.65), (0, -7.65)], [], 0, 'wall', GREY); stand(m, f, a, b)
def pieces(piece): piece('bastion_walls', walls); piece('bastion_top', top); piece('bastion_turrets', turrets); piece('bastion_door', door, block)
