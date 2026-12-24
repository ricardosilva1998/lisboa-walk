# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The tower: lower body, balconies, gallery of shields, loggia on the river side, upper body with its turrets. Heights and places: NOTES.md."""
from shapes import *
H, G, U = 6.8, 7.5, 6.0                                                                  # half widths: lower body, gallery, upper body
FACES = dict(E=(0, 1), N=(90, 1), W=(180, 1), S=(270, 1))
def on(m, src, side, half): w = math.radians(FACES[side][0]); out(m, src, (half * round(math.cos(w)), half * round(math.sin(w))), FACES[side][0])
def twin(m, c, z0, z1, w=2.2):
    """Two round-headed lights with a column between them in a rolled frame."""
    p = w / 2 / 2 - .04; lw = .74; zs = z1 - .32 - lw / 2; holes = [light(m, c + s * p, lw, z0, zs, ((0, 0), (-.10, -.04), (-.30, -.04)), bars=False) for s in (-1, 1)]
    post(m, .02, c, z0, zs + .02, .085); g = .20
    for s in (-1, 1):
        a = [(.05, c + s * p + y * (lw / 2 + .14), z) for y, z in ((-s * .55, zs + .22), )]; q = arch(c + s * p, lw, zs, zs + lw / 2, L(8, 4), .15); q = [x for x in q if (x[0] - c) * s > .02]; q = q if s > 0 else q[::-1]
        roll(m, [(.03, c + s * (w / 2 - .04), z0), (.03, c + s * (w / 2 - .04), zs)] + [(.03, y, z) for y, z in q[1:]], .065, .62, .4, 'trim')
    box(m, 0, .12, c - w / 2 - .1, c + w / 2 + .1, z0 - .13, z0 + .0, 'trim', .03); return holes
def low_window(m, c=0., z0=-.6, w=1.4, z1=1.5):
    zs = z1 - w / 2; h = light(m, c, w, z0, zs, ((0, 0), (-.03, -.04), (-.28, -.10)), 'glass'); a = arch(c, w, zs, z1, None, .04)                 # plain stone ring, only a little proud
    sweep(m, [(c + w / 2 + .04, z0)] + a[1:-1] + [(c - w / 2 - .04, z0)], [(0, -.02), (.36, -.02), (.35, .018), (0, .022)], 'trim', (1, .98, .94)); box(m, 0, .05, c - w / 2 - .32, c + w / 2 + .32, z0 - .16, z0, 'trim', .015); return h
def balcony(m, c, z, tint=WHITE):
    """Covered balcony (photos 104, 172). z: top of its floor."""
    W, D = 1.10, .92; b0, b1 = z, z + .95; zc, ze = z + 1.84, z + 2.66
    for y in (-.86, -.29, .29, .86): corbel(m, c + y, .33, z - 1.12, z - .16, .92, 'trim', tint)
    box(m, 0, D + .10, c - W - .10, c + W + .10, z - .16, z + .04, 'trim', .04, True, tint); [rope(m, l, .06, False, 'trim', tint, 2, .7) for l in ([(0, c + W + .10, z - .06), (D + .10, c + W + .10, z - .06), (D + .10, c - W - .10, z - .06), (0, c - W - .10, z - .06)][::-1],)]
    back = [round_(c + s * .5, .84, z + .1, zc + .1) for s in (-1, 1)]; pane(m, [(c - W, z), (c + W, z), (c + W, ze), (c - W, ze)], back, .015, 'trim', times(tint, .42))      # the wall inside lies in deep shade
    F = Mesh(); hs = [] if FAR else pattee(-.52, (b0 + b1) / 2 + .02, .36) + pattee(.52, (b0 + b1) / 2 + .02, .36); slab(F, [(-W, b0), (W, b0), (W, b1), (-W, b1)], hs, -.13, 0, 'trim', tint)
    if FAR: [F.add([(.02, y + .3 * math.cos(a), (b0 + b1) / 2 + .3 * math.sin(a)) for a in np.arange(6) * T / 6], [list(range(6))], 'dark') for y in (-.52, .52)]
    else: [sweep(F, [(y + .385 * math.cos(a), (b0 + b1) / 2 + .02 + .385 * math.sin(a)) for a in np.arange(20) * T / 20], [(-.03, 0), (.03, 0), (.02, .035), (-.02, .035)], 'trim', tint, True) for y in (-.52, .52)]
    box(F, -.16, .04, -W - .04, W + .04, b1 - .02, b1 + .06, 'trim', .02, True, tint); m.join(F, (D, c, 0))
    for s in (-1, 1):                                                 # short sides, seen from outside
        S = Mesh(); hs = [] if FAR else pattee(D / 2 - .03, (b0 + b1) / 2 + .02, .30); slab(S, [(0, b0), (D, b0), (D, b1), (0, b1)], hs, -.13, 0, 'trim', tint); box(S, -.14, .04, 0, D, b1 - .02, b1 + .06, 'trim', .02, True, tint)
        hole = round_(D / 2 + .02, .56, b1 + .05, zc + .02); slab(S, [(0, zc - .1), (D, zc - .1), (D, ze), (0, ze)], [], -.2, -.02, 'trim', tint) if FAR else slab(S, [(.0, zc + .02), (D / 2 + .02 - .28, zc + .02)] + arch(D / 2 + .02, .56, zc + .02, zc + .30)[::-1][1:-1] + [(D / 2 + .02 + .28, zc + .02), (D, zc + .02), (D, ze), (0, ze)], [], -.2, -.02, 'trim', tint)
        t = Mesh(); t.v = [(y if s > 0 else D - y, (W + o if s > 0 else -W - o) + c, z_) for o, y, z_ in S.v]
        if s > 0: t.v = [(D - (D - a), b, z_) for a, b, z_ in t.v]
        flip = s > 0; t.f = [f[::-1] for f in S.f] if flip else [f[:] for f in S.f]
        if s < 0: t.v = [(y, -W - o + c, z_) for o, y, z_ in S.v]
        t.m, t.s, t.t = S.m, S.s, S.t; m.join(t)
    A = Mesh(); r = .46; e = [(-W, zc + .02)]
    for y in (-.52, .52): e += [(y - r, zc + .02)] + [(a, b) for a, b in arch(y, 2 * r, zc + .02, zc + .02 + r)[::-1][1:-1]] + [(y + r, zc + .02)]
    slab(A, e + [(W, zc + .02), (W, ze), (-W, ze)], [], -.2, 0, 'trim', tint)
    if not FAR: [sweep(A, arch(y, 2 * r, zc + .02, zc + .02 + r, None, .02), [(0, -.02), (.12, -.02), (.10, .05), (.03, .06)], 'trim', tint) for y in (-.52, .52)]
    m.join(A, (D, c, 0))
    for y in (-W + .08, 0, W - .08): post(m, D - .09, c + y, b1 + .06, zc + .03, .075, 'trim', tint)
    for y in (-W + .08, W - .08): post(m, .08, c + y, b1 + .06, zc + .03, .075, 'trim', tint) if not FAR else None
    E = W + .13; O = D + .13; top = (.10, c, ze + 1.38); ev = [(0, c - E, ze + .02), (O, c - E, ze + .02), (O, c + E, ze + .02), (0, c + E, ze + .02)]                 # tiled roof
    m.add([(0, c - W, ze), (0, c + W, ze), (O, c + E, ze), (O, c - E, ze)], [[0, 1, 2, 3]], 'trim', tint=times(tint, .3)); rope(m, ev, .085, False, 'trim', times(tint, .85), 2, .8)
    m.add([*ev, top], [[0, 1, 4], [1, 2, 4], [2, 3, 4]], 'trim', tint=times((.92, .87, .78), L(.4, .55)))
    if not FAR:
        [scales(m, (*a, ze + .04), (*b, ze + .04), top, 7, n, (.90, .85, .76)) for a, b, n in (((0, c - E), (O, c - E), 4), ((O, c - E), (O, c + E), 9), ((O, c + E), (0, c + E), 4))]
        rim = [] and [((0, c - E), (O, c - E), 6), ((O, c - E), (O, c + E), 12), ((O, c + E), (0, c + E), 6)]
        for a, b, n in rim:
            for i in range(n + 1): t = i / n; p = np.array([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ze + .06]); q = np.array(top); tube(m, [p + (q - p) * k + np.array([0, 0, .06 * math.sin(k * 3.1) - (.0)]) for k in (0, .16, .165, .33, .335, .5, .505, .7, .97)], [.075, .098, .066, .086, .058, .074, .048, .056, .035], 'trim', 6, tint=[times(tint, q_) for q_ in (.62, .72, .30, .66, .30, .60, .30, .55, .40) for _ in range(6)])
    lathe(m, [(.26, -.16), (.27, -.02), (.20, .05), (.13, .12)] if not FAR else [(.2, -.1), (.25, .3), (0, .55)], (.16, c, ze + 1.32), 'trim', L(12, 5), times(tint, .8)); L(bunch, lambda *a: 0)(m, (.16, c, ze + 1.42), .25, .34, times(tint, .85), 900)
    return back                                                       # the doors behind it
def saint(m, z=5.2, tint=WHITE):
    """Weathered saint under a canopy on a corner (z 5.2 to 8.7). Drawn at the origin, looking along +o."""
    lathe(m, [(.06, 0), (.12, .12), (.26, .30), (.36, .42), (.36, .50), (.30, .54)], (.12, 0, z), 'trim', L(10, 5), tint); lathe(m, [(.30, 0), (.40, .05), (.40, .14), (.30, .22), (.34, .40), (.22, .52), (.24, .66), (.10, .80), (.13, .92), (0, 1.02)], (.14, 0, z + 2.45), 'crust', L(8, 5), tint)
    if FAR: loft(m, .16, 0, [(.26, .5), (.24, 1.2), (.26, 1.75), (.12, 1.95), (.14, 2.2), (.04, 2.35)], z, 6, .5, 'trim', times(tint, .9)); return
    t = Mesh(); lathe(t, [(.28, .50), (.26, .62), (.22, 1.0), (.23, 1.35), (.27, 1.68), (.22, 1.85), (.10, 1.93), (.10, 1.98)], (.18, 0, z), 'trim', 12); ball(t, (.20, 0, z + 2.13), (.125, .115, .16), 'trim')
    for s in (-1, 1): tube(t, [(.18, s * .24, z + 1.72), (.26, s * .31, z + 1.45), (.42, s * .10, z + 1.38)], [.09, .085, .07], 'trim', 8, True)
    for a in np.linspace(-1.2, 1.2, 7): tube(t, [(.18 + .20 * math.cos(a), .20 * math.sin(a), z + 1.35), (.18 + .29 * math.cos(a), .28 * math.sin(a), z + .50)], [.025, .05], 'trim', 6, True)
    box(t, .34, .46, -.10, .16, z + 1.36, z + 1.58, 'trim', 0, True); [tube(t, [(.16, s * .14, z + 2.02), (.10, s * .17, z + 1.90), (.08, s * .20, z + 1.75)], [.05, .06, .04], 'trim', 6, True) for s in (-1, 1)]; f = fuse(t, .02, 3200, .7); f.t = [times(q, tint) for q in f.t]; m.join(f)
    for a in np.arange(6) * T / 6: leaf(m, .14 + .24 * math.cos(a), .24 * math.sin(a), z + 2.62, a, .55, 'trim', tint); leaf(m, .12 + .18 * math.cos(a), .18 * math.sin(a), z + .22, a, .6, 'trim', tint)
def studs_(band):
    """Middles of the diamonds on the ring of the crown, with the way they look."""
    p = walk([(a + .03, b * 1.025, c + .13) for a, b, c in band], .155, False)
    for a, b in zip(p, p[1:]): d = b - a; yield (a + b) / 2, np.array((abs(d[1]), -d[0] * np.sign(d[1]), 0)) / np.linalg.norm(d)
def loft_out_(m, p, n, r, tint): s = np.array((-n[1], n[0], 0)); u = np.array((0, 0, 1.)); m.add([tuple(p - u * r * .8), tuple(p + s * r), tuple(p + u * r * .8), tuple(p - s * r), tuple(p + n * .035)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'trim', tint=tint)
def arms(m, tint=WHITE):
    """Royal arms with open crown (photo 186), y +-1, z 7.75 to 10.9."""
    out_ = [(-1.0, 10.0), (-1.0, 8.55), (-.84, 8.12), (-.45, 7.78), (0, 7.58), (.45, 7.78), (.84, 8.12), (1.0, 8.55), (1.0, 10.0)]; prism(m, out_, 0, .16, 'trim', L(.03, 0), tint); prism(m, [(-.50, 9.55), (-.50, 8.74), (-.46, 8.52), (-.28, 8.36), (0, 8.26), (.28, 8.36), (.46, 8.52), (.50, 8.74), (.50, 9.55)], .10, .33, 'trim', L(.03, 0), tint)
    if not FAR: m.add([(.155, -.17, 8.02), (.155, -.30, 7.74), (.155, 0, 7.60), (.155, .30, 7.74), (.155, .17, 8.02), (.33, 0, 8.02), (.30, 0, 7.66)], [[1, 6, 5, 0], [6, 3, 4, 5], [1, 2, 6], [2, 3, 6], [5, 4, 0]], 'trim', tint=tint)      # ridge at the lower point (photo 186)
    band = [(.10 + .24 * math.cos(a), 1.12 * math.sin(a), 10.14) for a in np.linspace(-1.45, 1.45, L(11, 4))]; strip(m, band, [(a + .06, b * 1.05, c + .26) for a, b, c in band], 'trim', True, tint); strip(m, [(0, b, 10.14) for a, b, c in band], band, 'trim', False, times(tint, .5)); strip(m, [(a + .06, b * 1.05, c + .26) for a, b, c in band], [(0, b, 10.40) for a, b, c in band], 'trim', False, tint)
    if not FAR:
        [palmette(m, .30 - .10 * abs(y), y, 10.40, h, tint, f, y * .55, i) for i, (y, h, f) in enumerate(((0, .92, 2200), (.60, .62, 1500), (-.60, .62, 1500), (1.12, .60, 1400), (-1.12, .60, 1400)))]; [ball(m, (.33 - .08 * abs(y), y + a, 10.47 + b), .055, 'trim', 7, 5, tint) for y in (-.33, .33, -.86, .86) for a, b in ((-.05, 0), (.05, 0), (0, .08))]
        rope(m, [(a + .015, b * 1.01, c + .03) for a, b, c in band], .032, False, 'trim', tint, 2, .35, full=True); [ball(m, (a + .055, b * 1.045, c + .235), .024, 'trim', 5, 4, tint) for a, b, c in walk(band, .062, False)]; [loft_out_(m, p, n_, .075, times(tint, .95)) for p, n_ in studs_(band)]
    for y, k in ((0, 1.45), (.55, 1.05), (-.55, 1.05), (1.05, 1.1), (-1.05, 1.1)) if FAR else ():
        if FAR: loft(m, .30 - .1 * abs(y), y, [(.06, 0), (.17 * k, .22), (.02, .36 * k)], 10.38, 4, 0, 'trim', tint)
        else: [leaf(m, .28 - .08 * abs(y) + .05 * math.cos(a), y + .05 * math.sin(a), 10.38 + h, a, k * q * 1.2, 'trim', tint) for a, h, q in ((0, 0, 1.25), (1.5, 0, 1), (-1.5, 0, 1), (.7, .16, .9), (-.7, .16, .9))]
    if FAR: return
    for y, z in ((0, 9.27), (0, 8.86), (-.32, 8.86), (.32, 8.86), (0, 8.48)):
        k = .15; prism(m, [(y + a * k, z + b * k) for a, b in ((-1, 1.05), (-1, -.4), (-.6, -.95), (0, -1.2), (.6, -.95), (1, -.4), (1, 1.05))], .32, .385, 'trim', .015, tint); [ball(m, (.385, y + a * k, z + b * k), (.024, .030, .030), 'trim', 7, 5, tint) for a, b in ((-.5, .55), (.5, .55), (0, 0), (-.5, -.5), (.5, -.5))]
    for y, z, a in ((-.74, 9.80, 0), (0, 9.86, 0), (.74, 9.80, 0), (-.75, 9.0, 0), (.75, 9.0, 0), (-.50, 8.14, .60), (.50, 8.14, -.60)):      # wide castles that fill the border
        t = Mesh(); W = .245
        def tier(r, d, z0, z1, n=0, h=.055):
            pts = [(-r, 0), (-r, d * .55), (-r * .55, d), (r * .55, d), (r, d * .55), (r, 0)]; q = [(.10 + o, p, z_) for z_ in (z0, z1) for p, o in pts]; t.add(q, [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [list(range(6))[::-1], list(range(6, 12))], 'trim')
            for i in range(n): p = -r * .86 + 2 * r * .86 * i / (n - 1); o = .10 + (d if abs(p) < r * .6 else d * .72); box(t, .10, o + .005, p - r * .105, p + r * .105, z1 - .01, z1 + h, 'trim', 0, True)
        tier(W, .20, -.225, -.165); tier(W * .86, .165, -.17, .02); tier(W * .97, .20, .01, .085, 5); tier(W * .62, .125, .08, .175); tier(W * .74, .16, .17, .225, 4)
        k = Mesh(); melt(k, t, .0115, 900, tint); [k.add([(.10 + d + .004, p - .014, h - .024), (.10 + d + .004, p + .014, h - .024), (.10 + d + .004, p + .014, h + .024), (.10 + d + .004, p - .014, h + .024)], [[0, 1, 2, 3]], 'trim', tint=(.2, .2, .19)) for p, h, d in ((-.06, -.07, .165), (.06, -.07, .165), (0, .125, .125))]
        c, s = math.cos(a), math.sin(a); k.v = [(o, y + p * c - q * s, z + p * s + q * c) for o, p, q in k.v]; m.join(k)
def body(m):
    """Lower walls with their windows."""
    for side in 'ENWS':
        f, c = Mesh(), 0.; hs = []
        if side in 'ENW':
            dz = -.4 if side == 'W' else 0; c = {'E': 0., 'N': 0., 'W': -.3}[side]
            hs += [low_window(f, c)] if side != 'W' else []; hs += twin(f, c, 8.55, 10.85); hs += balcony(f, c, 3.35 + dz)
            for h in hs[-2:]: q = h; y = sum(p[0] for p in q) / len(q); opening(f, y, .84, 3.45 + dz, 5.29 + dz, 5.71 + dz, [(0, 0), (-.10, 0), (-.35, 0)], 'trim', 'glass', 0)
        if side == 'W':
            tube(f, [(.06, 1.62, 12.), (.06, 1.62, -7.8)], .035, 'iron', L(6, 3), tint=(.35, .33, .31)); [box(f, 0, .10, 1.56, 1.68, z, z + .05, 'iron') for z in np.arange(-7, 12, 2.1) if not FAR]      # rain pipe (photos 119, 172)
            for z in (4.0, 7.0, 10.2, 1.0): hs.append(light(f, 2.7, .42, z - .35, z + .2, ((0, 0), (-.25, -.08)), 'dark', False))
        if side == 'S':
            for y in (-2.35, 2.2):
                hs.append(light(f, y, 1.25, 7.85, 9.12, ((0, 0), (-.06, -.06), (-.35, -.06)), 'glass')); a = arch(y, 1.25, 9.12, 9.745, None, .30); rope(f, [(.05, a[-1][0], 7.62)] + [(.05, *p) for p in a[::-1]] + [(.05, a[0][0], 7.62)], .085, False, 'trim', WHITE, 2, .8, full=True)
                [ball(f, (.07, y + s * (.625 + .30), 7.62), (.09, .13, .12), 'trim', L(8, 4), L(6, 3)) for s in (-1, 1)]
                if not FAR: slab(f, [(y - .6, 7.85), (y + .6, 7.85), (y + .6, 8.50), (y - .6, 8.50)], [round_(y - .50 + i * .125, .090, 7.93, 8.16, 4) for i in range(9)] + [round_(y - .50 + i * .125, .085, 8.27, 8.34, 4) for i in range(9)], -.16, -.08, 'trim'); box(f, -.18, -.04, y - .6, y + .6, 8.44, 8.52, 'trim', .015); [lathe(f, [(.085, -.05), (.125, -.02), (.125, .03), (.085, .06)], (.05, y + s * .925, z_), 'trim', 10) for s in (-1, 1) for z_ in (7.86, 8.55, 9.06)]
            start = len(f.v); arms(f); grime(f, start, .5); [sphere(f, (.42, y, 9.40), .40) for y in (-5., 5.)]; [lathe(f, [(.10, .28), (.13, .32), (.13, .40), (.17, .44), (.17, .50), (.12, .54), (.12, .62)], (.40, y, 8.33), 'trim', L(12, 5)) for y in (-5., 5.)]; [bunch(f, (.32, y, 8.10), .30, .52, WHITE, 2200, 8 + int(y)) for y in (-5., 5.)]; [box(f, 0, .30, y - .15, y + .15, 8.22, 8.62, 'trim', .05) for y in (-5., 5.)]
        slab(f, [(-H, -8.7), (H, -8.7), (H, 12.02), (-H, 12.02)], hs, -.1, 0, 'wall', back=False); on(m, f, side, H)
    p = square(H, -3.7); p[0], p[3] = (H, -3.3, -3.7), (-H, -3.3, -3.7); rope(m, p, .155, False, 'trim', GREY, L(3, 1)); fringe(m, p, -3.80); skirt(m, [q[:2] for q in p], [(0, -8.18), (.14, -8.12), (.20, -8.0), (.14, -7.88), (0, -7.82)], 'trim', GREY)
    if not FAR:                                                       # the famous knot in the rope of the north side (photo 212)
        k = Mesh(); rope(k, [(.10, -.62, -3.72), (.16, -.30, -3.62), (.22, -.14, -3.32), (.24, .06, -3.24), (.26, .20, -3.42), (.24, .10, -3.72), (.22, -.10, -4.00), (.16, -.40, -4.26), (.10, -.72, -4.42)], .115, full=True, fine=3); rope(k, [(.10, .66, -3.74), (.22, .30, -3.66), (.30, .06, -3.40), (.30, -.10, -3.34), (.30, -.20, -3.56), (.28, -.08, -3.84), (.24, .16, -4.08), (.16, .44, -4.30), (.10, .74, -4.40)], .115, full=True, fine=3)
        for s in (-1, 1): lathe(k, [(.14, 0), (.19, .05), (.19, .28), (.14, .33)], (0, 0, 0), 'trim', 10); k.v[-40:] = [(.08 + x * .8, s * 1.25 + z - .16, -3.70 + y) for x, y, z in k.v[-40:]]
        on(m, k, 'N', H)
def gallery(m):
    """Battlemented walk on corbels round the tower, with seven shields a side."""
    z = 12.0; n = 15
    for side in 'ENWS':
        co, k = Mesh(), Mesh(); [corbel(co, (i - 7) * .9, .36, 10.82, z, G - H - .02, tint=times((1, .98, .95), RND.uniform(.55, .95) if not FAR else .72)) for i in range(n)] ; [corbel(co, s * (H - .05), .34, 10.82, z, G - H - .02, tint=times((1, .98, .95), .7)) for s in (-1, 1) if not FAR]; on(m, co, side, H)
        [merlon(k, (i - 3) * 1.82, 12.92, 14.18, .98, .55, 0, GREY) for i in range(7)]; [merlon(k, s * (G - .02) - s * .58, 12.92, 14.18, .98, .5, s, GREY) for s in (-1, 1)]
        slab(k, [(-G, z + .05), (G, z + .05), (G, 12.92), (-G, 12.92)], [], -.5, 0, 'wall', GREY); on(m, k, side, G)
    for a in (45, 135, 225, 315): c = Mesh(); corbel(c, 0, .60, 10.82, z, (G - H) * 1.414 + .42, tint=times((1, .98, .95), .72), o=-.47); out(m, c, (H * (1 if a in (45, 315) else -1), H * (1 if a < 180 else -1)), a)
    q = square(G, z); m.add([*square(H - .02, z + .02), *square(G, z + .02)], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'trim', tint=(.42, .41, .40)); rope(m, square(G + .0, z + .02), .11, True, 'trim', GREY, L(2, 1))
    m.add([*square(U, 12.35), *square(G - .4, 12.35)], [[i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4] for i in range(4)], 'floor')
def loggia(m):
    """Seven arches over the river, on corbels (photo 151)."""
    f = Mesh(); D, W = 1.10, 6.75; pit = 1.605; r = .59; zs, zc = 5.41, 6.0; ys = [(i - 3) * pit for i in range(7)]; [corbel(f, y, .34, 2.2, 3.12, D - .03, tint=times((1, .98, .95), RND.uniform(.62, 1.) if not FAR else .8)) for y in np.linspace(-W + .2, W - .2, 17)]; run(f, [(-.3, 3.08), (D + .02, 3.08), (D + .02, 3.21), (-.3, 3.21)], -W - .04, W + .04, 'trim', GREY)
    line = [(-W, 3.2), (-5.46, 3.2), (-5.46, zs)]
    for y in ys: line += [(y - r, zs)] * (y > ys[0]) + arch(y, 2 * r, zs, zc)[::-1][1:-1] + [(y + r, zs)]
    line += [(5.46, 3.2), (W, 3.2), (W, 6.72), (-W, 6.72)]; g = Mesh(); slab(g, line, [], -.30, 0, 'wall', edge='trim'); f.join(g, (D, 0, 0))
    for y in ys[:-1]: post(f, D - .15, y + pit / 2, 3.32, zs + .01, .095); bunch(f, (D - .15, y + pit / 2, zs - .27), .155, .24, WHITE, 520, 70 + int(y * 10)) if not FAR else None
    for s in (-1, 1): post(f, D - .10, s * 5.44, 3.32, zs + .01, .085)
    if not FAR:
        for y in ys:
            sweep(f, arch(y, 2 * r, zs, zc, None, .03), [(0, D - .02), (.13, D - .02), (.11, D + .045), (.03, D + .05)], 'trim')
            for i in range(3):                                          # openwork parapet of crossing curves
                c = y - .59 + .394 * (i + .5); a = lambda t, k=1.: .197 * k * abs(math.sin(math.pi * t)) ** .75
                for s in (-1, 1):                                       # stone leaves, pointed above and below, with a cusp on each side (photo 176)
                    tube(f, [(D - .14, c + s * a(t * 2 % 1 if t < 1 else 0), 3.36 + .86 * t) for t in (0, .06, .15, .25, .35, .44, .5, .56, .65, .75, .85, .94, 1)], .036, 'trim', 6, True, up=(1, 0, 0), flat=.8)
                    for h in (.25, .75): m_ = 3.36 + .86 * h; f.add([(D - .115, c + s * .175, m_ - .055), (D - .12, c + s * .085, m_ + .02), (D - .115, c + s * .175, m_ + .055), (D - .165, c + s * .175, m_ - .055), (D - .16, c + s * .085, m_ + .02), (D - .165, c + s * .175, m_ + .055)], [q[::s] for q in ([0, 2, 1], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4])], 'trim')
            box(f, D - .21, D - .06, y - .64, y + .64, 4.20, 4.32, 'trim', .035, True); box(f, D - .20, D - .08, y - .64, y + .64, 3.30, 3.38, 'trim', 0, True)
    else: [f.add([(D - .14, y - .6, 3.3), (D - .14, y + .6, 3.3), (D - .14, y + .6, 4.3), (D - .14, y - .6, 4.3)], [[0, 1, 2, 3]], 'trim', tint=(.72, .70, .67)) for y in ys]
    m2 = [(0, -W, 3.2), (D, -W, 3.2), (D, W, 3.2), (0, W, 3.2)]; f.add(m2, [[0, 3, 2, 1]], 'trim', tint=(.45, .44, .42)); f.add([(a, b, 3.32) for a, b, c in m2], [[0, 1, 2, 3]], 'floor', tint=(.42, .39, .34)); f.add([(a, b, 6.45) for a, b, c in m2], [[0, 3, 2, 1]], 'trim', tint=(.13, .115, .095))
    for s in (-1, 1):                                                  # ends with a square opening (photo 104)
        o = [(0, 3.2), (D, 3.2), (D, 6.72), (0, 6.72)]; h = [(.22, 4.0), (.80, 4.0), (.80, 5.3), (.22, 5.3)]; e = Mesh(); slab(e, o, [h], -.25, 0, 'wall', edge='trim'); f.add([(b, s * (W + a), c) for a, b, c in e.v], [q[::-1] if s > 0 else q for q in e.f], 'wall', tint=e.t); f.m[-len(e.f):] = e.m
    run(f, [(-.4, 6.74), (D + .12, 6.74), (D + .12, 6.84), (.0, 7.70), (-.4, 7.72)], -W - .12, W + .12, 'trim', (.90, .87, .80)); [loft(f, D * .5, y, [(.16, -.12), (.13, .06), (.03, .22)], 7.18, 4, .5, 'trim', (.9, .88, .85)) for y in np.linspace(-W + .5, W - .5, L(9, 0))]
    f.add([(0, -W - .1, 6.72), (0, W + .1, 6.72), (D + .1, W + .1, 6.72), (D + .1, -W - .1, 6.72)], [[0, 1, 2, 3]], 'trim', tint=GREY); grime(f, 0, .62); on(m, f, 'S', H)
    for z, t in ((3.16, WHITE), (6.76, GREY)): rope(m, [(-W - .08, -H, z), (-W - .08, -H - D - .08, z), (W + .08, -H - D - .08, z), (W + .08, -H, z)], .11, False, 'trim', t, L(2, 1))
PIER = .66                                                                               # how far the stair pier stands out of the west wall (photos 119, 172)
def upper(m):
    for side in 'ENWS':
        f, hs = Mesh(), []
        if side == 'E': hs = [light(f, 0, 1.45, 13.0, 14.72, ((0, 0), (-.05, -.05), (-.35, -.08)), 'glass')]; sweep(f, arch(0, 1.45, 14.72, 15.445, None, .03), [(0, -.02), (.42, -.02), (.41, .02), (0, .025)], 'trim')
        if side == 'N':
            hs = [round_(0, 2.8, 12.4, 15.4)]; opening(f, 0, 2.8, 12.4, 15.4, 16.8, [(0, 0), (-.28, 0)], 'trim', None, 0); sm = [light(f, -.48, .85, 13.3, 15.07, ((-.28, 0), (-.5, -.05)), 'glass', False)]; pane(f, hs[0], sm, -.28, 'wall'); sweep(f, arch(0, 2.8, 15.4, 16.8, None, .02), [(0, -.02), (.45, -.02), (.44, .015), (0, .02)], 'trim')
        slab(f, [(-U, 12.3), (U, 12.3), (U, 19.4), (-U, 19.4)], hs, -.45, 0, 'wall', edge='crust')
        n, y0 = {'E': (8, 0), 'N': (7, 0), 'S': (7, 0), 'W': (5, -1.15)}[side]; [spike(f, y0 + (i - (n - 1) / 2) * 1.08, 19.4, 20.65) for i in range(n)]
        if side == 'S': tube(f, [(.45, 0, 14.75), (.45, 0, 28.0)], [.085, .045], 'white', L(8, 4)); ball(f, (.45, 0, 28.05), .09, 'white', 6, 5); corbel(f, 0, .36, 14.3, 14.8, .6); box(f, 0, .55, -.05, .05, 19.0, 19.08, 'iron')
        if side in 'ENS' and not FAR: [gargoyle(f, y, 18.55) for y in (-3.6, 3.6)]
        if side == 'W':                                                # stair tower
            P = PIER; hs = [light(f, 2.62, .5, 14.7, 15.35, ((P, 0), (P - .28, -.08)), 'dark', False)]; g = Mesh(); pane(g, [(2.55 - .62, 12.3), (2.55 + .62, 12.3), (2.55 + .62, 19.55), (2.55 - .62, 19.55)], hs, P, 'wall'); f.join(g); [f.add([(o, 2.55 + s * y, z) for z in (12.3, 19.55) for o, y in ((0, .62 + P), (P, .62))], [[0, 1, 3, 2][::-s]], 'wall') for s in (-1, 1)]; f.add([(0, 2.55 - .62 - P, 19.55), (P, 2.55 - .62, 19.55), (P, 2.55 + .62, 19.55), (0, 2.55 + .62 + P, 19.55)], [[0, 1, 2, 3]], 'trim', tint=GREY); spike(f, 4.45, 19.4, 20.65)
        on(m, f, side, U)
    m.add(square(U - .4, 19.0), [[0, 1, 2, 3]], 'floor'); s = square(U, 18.62); s[3:3] = [(-U, -2.55 + .62 + PIER, 18.62), (-U - PIER, -2.55 + .62, 18.62), (-U - PIER, -2.55 - .62, 18.62), (-U, -2.55 - .62 - PIER, 18.62)]; rope(m, s, .11, True, 'trim', GREY, L(2, 1), far=99); fringe(m, s, 18.52, True, holes=False)
    lv = dict(rope=18.75, dome=21.3, win=(20.0, 20.7), tri=18.98, ropes=[17.35], end=16.75, top=22.12, tip=23.7, small=.55); q = 5.55
    for (u, v), a in (((q, q), 45), ((-q, q), 135), ((-q, -q), 225), ((q, -q), 315)): turret(m, (u, v), (u * U / q, v * U / q), lv, .95, a, 'one', 8, (a - 50, a + 50), (), None, False, tint=GREY)
    c = (-5.16, -2.55); lathe(m, [(1.32, 19.4), (1.32, 21.6)], (*c, 0), 'wall', L(20, 8), GREY); rope(m, ring(c, 1.38, L(36, 8), 21.6), .09, True, 'crust', GREY, 2); melon(m, c, 1.32, 21.68, .85, L(8, 10), .4, 'crust', GREY); finial(m, c, 22.5, .70, 'one')
def gargoyle(m, y, z):
    """Worn stone gutter through the rope: a hanging trough with two lips (photo 196)."""
    if FAR: box(m, 0, .30, y - .11, y + .11, z - .13, z + .1, 'trim'); return
    t = Mesh(); box(t, -.05, .19, y - .14, y + .14, z - .15, z + .15, 'trim', .03, True); tube(t, [(.10, y, z - .15), (.24, y, z - .17), (.40, y, z - .10), (.47, y, z - .02)], [.075, .085, .075, .05], 'trim', 9, True, tint=WHITE)
    for s in (-1, 1): tube(t, [(.10, y + s * .10, z + .11), (.24, y + s * .11, z + .09), (.40, y + s * .10, z - .01), (.45, y + s * .05, z - .06)], [.045, .048, .042, .035], 'trim', 7, True)
    melt(m, t, .016, 420, WHITE)
SOOT = (.90, .89, .86)                                                                   # same pale stone as the wall; black only on domes, ledges and in streaks (photos 34, 104, 172)
def low_turrets(m):
    lv = dict(rope=-2.2, dome=1.1, win=(-.22, .66), tri=-1.92, ropes=[-3.2, -4.2], end=-4.7, top=2.65, tip=4.2)
    for s, d in ((1, 45), (-1, 135)): turret(m, (s * 6.75, 6.72), (s * H, H), lv, 1.30, d, 'crown', 16, (d - s * 5 + 15, d + 75, d - 75), (d + 40,), tint=SOOT, streak=.8, fine=2)
    for s in (1, -1): f = Mesh(); saint(f, 5.2, GREY); out(m, f, (s * (H - .1), H - .1), 90 - s * 45)
def pieces(piece): piece('tower_low', body, low_turrets); piece('tower_loggia', loggia); piece('tower_top', gallery, upper)
