# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Platforms, trenches, tracks, buffers, stair wells, fences. Photos (parts/cais_do_sodre/cache/platforms): 232, 454 buffers, slotted slabs, kerb, yellow strip; 465 trench; 470 rail at the head."""
from frame import *
SS = np.unique(np.r_[steps_(-2, 120, L(4, 30)), steps_(120, END, L(4, 12)), 0.])
DARKSTONE, YELLOW, RUST = (.30, .30, .31), (1, 1, 1), (.115, .075, .055)
HEAD = 0.                                                                                                # the trenches begin here
def cells(m, ss, lo, hi, z, mat, tint, n=5, holes=(), size=None, seed=0):
    """Floor between two lines in small pieces with slow patches of tone; pieces in a hole are left out (hole edges must be in ss and ts)."""
    r = 7.3 * seed
    for a, b in zip(ss, ss[1:]):
        ts = [np.unique(np.r_[np.linspace(lo(s), hi(s), L(n, 1) + 1)]) for s in (a, b)]
        if any(h[0] < (a + b) / 2 < h[1] for h in holes): h = next(h for h in holes if h[0] < (a + b) / 2 < h[1]); ts = [np.array([lo(s), h[2], h[3], hi(s)]) for s in (a, b)]; gap = 1
        else: gap = -1
        for j in range(len(ts[0]) - 1):
            if j == gap: continue
            p = [(a, ts[0][j]), (b, ts[1][j]), (b, ts[1][j + 1]), (a, ts[0][j + 1])]; c = [1 if FAR else 1 + .16 * noise(s + r, t, 5.) + .10 * noise(s, t + r, 1.7) for s, t in p]; m.add([(*q, z) for q in p], [[0, 1, 2, 3]], mat, tint=[tuple(k * a_ for a_ in tint) for k in c])
def holes_of(name): return [(min(a, b) - (1.2 if e else 0) * 0, max(a, b), t0, t1) for n, a, b, t0, t1, e in WELLS if n == name]
def platforms(m):
    for i, (name, lo, hi) in enumerate(PLATFORMS):
        H = holes_of(name); ss = np.unique(np.r_[SS, [q for h in H for q in h[:2]]]); ss = ss[ss >= -2]; trench_lo, trench_hi = name != '6', name != '1'; k = .50
        a, b = (lambda s: lo(s) + (k if trench_lo else 0)), (lambda s: hi(s) - (k if trench_hi else 0)); cells(m, ss, a, b, FLOOR, 'pf_floor', (1, 1, 1), 6, H, seed=i)
        for on, f, g, side in ((trench_lo, lo, 1, -1), (trench_hi, hi, -1, 1)):
            if not on: continue
            v = ss[ss >= 0]; tone = lambda s, t: 1 + .12 * noise(s, t, 2.1); u = lambda d: (lambda s: f(s) + g * d); order = lambda p, q: (u(p), u(q)) if g > 0 else (u(q), u(p))
            band(m, v, *order(0, k), FLOOR, 'slabs', DARKSTONE, tone=tone)                                 # kerb of dark stone, worn round at its edge
            band(m, ss[ss <= 0], *order(0, k), FLOOR, 'pf_floor')
            wall(m, v, u(-.10), FLOOR - .20, FLOOR - .015, 'slabs', tuple(c * .85 for c in DARKSTONE), side, 1.); FAR or band(m, v, *order(-.10, 0), FLOOR - .008, 'slabs', tuple(c * 1.15 for c in DARKSTONE)); FAR or band(m, v, *order(-.10, 0), FLOOR - .20, 'concrete', (.10, .10, .09), up=False)
            if FAR: continue
            band(m, v, *order(.72, 1.32), FLOOR + .004, 'pf_stud', YELLOW, .6, tone=lambda s, t: 1 + .22 * noise(s * 1.3, t, 1.4))
            for s in np.arange(1.2, END - 1, 1.2): bx(m, s - .003, s + .003, f(s), f(s) + g * k, FLOOR - .01, FLOOR + .0012, 'pf_dark', (.03, .03, .028), back=False)      # joints between the kerb stones
        if name != '1' and name != '6': end = END; bx(m, end, end + .02, lo(end), hi(end), BED - .3, FLOOR, 'concrete', tuple(.7 * c for c in CONC))
def passage(m):
    """Floor of the cross passage between the gates and the heads of the trenches."""
    lo, hi = (lambda s: SOUTH(-2) - .1), (lambda s: 24.9); cells(m, np.linspace(-10.2, -2, L(6, 2)), lo, hi, FLOOR, 'pf_floor', (1, 1, 1), 26, seed=7)
    for _, a, b in TRENCHES: cells(m, np.array([-2, -.32]), a, b, FLOOR, 'pf_floor', (1, 1, 1), 5, seed=8)
def trenches(m):
    for i, (name, lo, hi) in enumerate(TRENCHES):
        v = SS[SS >= 0]; wall(m, v, lo, BED - .05, FLOOR - .2, 'concrete', CONC, 1, .42, 10 + i); wall(m, v, hi, BED - .05, FLOOR - .2, 'concrete', CONC, -1, .42, 20 + i)
        zs = (BED - .05, FLOOR - .10); m.add([(0, t, z) for t in np.linspace(lo(0), hi(0), 6) for z in zs], [[2 * j + 1, 2 * j + 3, 2 * j + 2, 2 * j] for j in range(5)], 'concrete', tint=[tuple(c * k for c in CONC) for _ in range(6) for k in (.42, .9)]); bx(m, -.32, .06, lo(0), hi(0), FLOOR - .12, FLOOR + .001, 'slabs', DARKSTONE)
        dark = lambda s, t: .62 + .16 * noise(s, t, 2.6) + .22 * min(1, max(0, (s - 150) / 60)); near = [t for t in TRACKS if t in name + ('m' if name == '12' else '')]
        cells(m, v, lo, hi, BED, 'concrete', (.27, .255, .235), 7, seed=30 + i)
        if FAR: continue
        lines = sorted((TRACKS[t](60.), t) for t in near); c = [q for _, q in lines]
        for q in c: band(m, v, lambda s: TRACKS[q](s) - .74, lambda s: TRACKS[q](s) + .74, RAIL - .075, 'pf_grate', (1, 1, 1), 1.2, tone=dark)                          # slotted slabs between the rails
        out = [(lo, lambda s: TRACKS[c[0]](s) - .93)] + [((lambda s, p=p: TRACKS[p](s) + .93), (lambda s, q=q: TRACKS[q](s) - .93)) for p, q in zip(c, c[1:])] + [(lambda s: TRACKS[c[-1]](s) + .93, hi)]
        for p, q in out: band(m, v, p, q, RAIL - .10, 'pf_grate', (.92, .90, .87), 1.2, tone=dark)
        for q in c:
            for d in (-.93, -.74, .74, .93): wall(m, v, lambda s: TRACKS[q](s) + d, BED, RAIL - (.10 if abs(d) > .9 else .075), 'pf_dark', (.03, .028, .025), 1 if d in (-.93, .74) else -1, 1.)
PROFILE = [(-.065, -.172), (-.065, -.160), (-.012, -.135), (-.012, -.045), (-.036, -.030), (-.036, -.006), (-.028, 0), (.028, 0), (.036, -.006), (.036, -.030), (.012, -.045), (.012, -.135), (.065, -.160), (.065, -.172)]
def rails(m):
    for q, f in TRACKS.items():
        ss = np.unique(np.r_[2.2 if q != 'm' else 2., np.linspace(100, 207, L(20, 6)), np.linspace(207, STOP, L(10, 4))]); P = PROFILE if not FAR else [(-.036, -.17), (-.036, 0), (.036, 0), (.036, -.17)]; k = len(P)
        for side in (-1, 1):
            c = [RUST if h < -.012 else (.30, .285, .27) for _, h in P]; V = [(s, f(s) + side * (.834 + .036) + o, RAIL + h) for s in ss for o, h in P]
            m.add(V, [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j][::-1] for i in range(len(ss) - 1) for j in range(k - 1)], 'pf_steel', tint=c * len(ss)); m.add([(ss[0], *v[1:]) for v in V[:k]], [list(range(k))[::-1]], 'pf_steel', tint=RUST)
            if FAR: continue
            for s in np.arange(3, 206, .62 if False else 1.24): bx(m, s - .07, s + .07, f(s) + side * .87 - .11, f(s) + side * .87 + .11, RAIL - .17, RAIL - .13, 'pf_steel', tuple(.8 * c_ for c_ in RUST), back=False)
def yard(m):
    """The open ground beyond the platforms, up to the simple city's tracks: ballast, sleepers under our rails."""
    lo, hi = line((END, -26.), (STOP, -14.)), line((END, 24.8), (STOP, 24.8)); cells(m, steps_(END, STOP, L(3, 21)), lo, hi, BED + .02, 'pf_ballast', (1, 1, 1), 14, seed=50)
    for q, f in TRACKS.items():
        if FAR: break
        for s in np.arange(END + .4, STOP, .62): bx(m, s - .12, s + .12, f(s) - 1.3, f(s) + 1.3, BED - .05, RAIL - .16, 'concrete', (.36, .33, .29), .01, back=False)
    for f, a in ((E1, 21.0), (SOUTH, 0)): pass
    bx(m, END, END + .02, E1(END), 24.8, BED - .3, FLOOR, 'concrete', tuple(.7 * c for c in CONC)); bx(m, END, END + .02, SOUTH(END), E6(END), BED - .3, FLOOR, 'concrete', tuple(.7 * c for c in CONC))
def buffer_(m):
    """Buffer of pale pink-beige steel plates (photos 232, 454, 470): two legs climb from the rails to a bolted cap, the closed front leans against them, a grey plate on a stem towards the train. s 0 = toe of the legs, + towards the train; z 0 = top of rail."""
    P, D, G = (.66, .50, .40), (.45, .325, .25), (.30, .31, .32); cap, top = 1.52, 1.13
    if FAR: m.add([(0, -.9, 0), (0, .9, 0), (cap, -.3, top), (cap, .3, top), (2.1, .9, 0), (2.1, -.9, 0)], [[0, 2, 3, 1], [5, 4, 3, 2], [0, 5, 2], [1, 3, 4]], 'paint', tint=P); return
    for d in (-1, 1):                                                                                   # leg: a broad channel, open below
        a, b = np.array((0, d * .87, .06)), np.array((cap - .12, d * .27, top - .03)); w = np.array((0, .15, 0))
        A, B_ = [a - w, a + w], [b - w * .8, b + w * .8]; dn = np.array((.10, 0, -.16)); quad(m, [A[0], B_[0], B_[1], A[1]], 'paint', P)
        for x, y, o in ((A[0], B_[0], -1), (A[1], B_[1], 1)): q = [x, y, y + dn, x + dn]; quad(m, q if o < 0 else q[::-1], 'paint', tuple(.85 * c for c in P)); quad(m, q[::-1] if o < 0 else q, 'paint', D)
        quad(m, [A[1] + dn * .1, B_[1] + dn * .1, B_[0] + dn * .1, A[0] + dn * .1], 'paint', D)
    c0, c1 = [(cap - .16, -.30, top), (cap - .16, .30, top), (cap + .42, .24, top + .05), (cap + .42, -.24, top + .05)], .02      # cap plate with bolts
    quad(m, [c0[0], c0[3], c0[2], c0[1]], 'paint', tuple(1.1 * c for c in P)); quad(m, [(x, y, z - c1) for x, y, z in c0], 'paint', D)
    for s in (cap - .08, cap + .08, cap + .32):
        for t in (-.19, -.07, .07, .19): loft_(m, s, t, top + .052 * (s - cap + .16) / .58, .021, .018, (.22, .19, .16))
    f0, f1 = [(cap + .42, -.24, top + .05), (cap + .42, .24, top + .05)], [(cap + .62, .62, .02), (cap + .62, -.62, .02)]      # front towards the train, sides
    quad(m, [f0[1], f0[0], f1[1], f1[0]], 'paint', tuple(.95 * c for c in P))
    for d in (-1, 1): e = [(cap - .16, d * .30, top), (cap + .42, d * .24, top + .05), (cap + .62, d * .62, .02), (cap + .02, d * .80, .02)]; quad(m, e if d < 0 else e[::-1], 'paint', tuple((.92 if d < 0 else .88) * c for c in P)); quad(m, e[::-1] if d < 0 else e, 'paint', D); bx(m, cap - .15, cap + .75, d * .87 - .10, d * .87 + .10, -.02, .13, 'pf_steel', (.13, .10, .085), .01); [loft_(m, cap + x, d * .87, .13, .028, .03, (.20, .15, .12)) for x in (0, .2, .4, .6)]
    tube(m, [(cap + .40, 0, .98), (cap + .82, 0, .98)], .07, 'pf_steel', 14, tint=G); bx(m, cap + .82, cap + .90, -.27, .27, .78, 1.18, 'pf_steel', (.36, .37, .38), .02); [loft_side(m, cap + .90, t, z) for t in (-.19, .19) for z in (.86, 1.10)]
    bx(m, .02, .24, -.95, .95, -.06, .10, 'planks', (.9, .78, .62), .01); bx(m, .75, .93, -.72, .72, -.06, .08, 'planks', (.9, .78, .62), .01)      # timbers
def loft_(m, s, t, z, r, h, tint): a = np.arange(6) * math.tau / 6; m.add([(s + r * math.cos(w), t + r * math.sin(w), z + q) for q in (0, h) for w in a], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i for i in range(6)]], 'pf_steel', tint=tint)
def loft_side(m, s, t, z, r=.022): a = np.arange(6) * math.tau / 6; m.add([(s + q, t + r * math.cos(w), z + r * math.sin(w)) for q in (0, .02) for w in a], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i for i in range(6)]], 'pf_steel', tint=(.2, .2, .2))
def railing(m):
    """Square white steel rail round the heads of the trenches, 1.05 m high, turning a little way along them (photos 232, 470)."""
    w = (.50, .52, .53)
    for name, lo, hi in TRENCHES:
        a, b = lo(0) - .12, hi(0) + .12; s = -.42; back = .95 if name != '12' else 1.6
        bx(m, s - .07, s + .07, a - .07, b + .07, FLOOR + .93, FLOOR + 1.05, 'paint', w, .012); bx(m, s - .02, s + .02, a, b, FLOOR + .47, FLOOR + .52, 'paint', w, .008)
        ts = np.linspace(a, b, max(2, round((b - a) / 1.75)) + 1)
        for i, t in enumerate(ts): bx(m, s - (.05 if i % 2 else .02), s + (.05 if i % 2 else .02), t - .05, t + .05, FLOOR, FLOOR + .94, 'paint', w, .008); FAR or bx(m, s - .10, s + .10, t - .10, t + .10, FLOOR, FLOOR + .012, 'pf_steel', (.25, .25, .25))
        for t in (a, b):
            bx(m, s, s + back, t - .07, t + .07, FLOOR + .93, FLOOR + 1.05, 'paint', w, .012); bx(m, s, s + back, t - .02, t + .02, FLOOR + .47, FLOOR + .52, 'paint', w); bx(m, s + back - .07, s + back + .05, t - .07, t + .07, FLOOR, FLOOR + 1.05, 'paint', w, .012)
def wells(m):
    """Ways down to the metro in the middle of the platforms: low walls on three sides, escalators or steps into the dark."""
    for name, top, foot, t0, t1, esc in WELLS:
        d = 1 if foot > top else -1; s = lambda x: top + d * x; n = abs(foot - top); drop = n * .5 if esc else n * .47; z = lambda x: FLOOR - drop * x / n; WALLC = (.52, .50, .46)
        for a, b, c, e in ((s(0), s(n) + d * .16, t0 - .16, t0), (s(0), s(n) + d * .16, t1, t1 + .16), (s(n), s(n) + d * .16, t0, t1)): bx(m, a, b, c, e, FLOOR - .02, FLOOR + .92, 'concrete', WALLC, .01); FAR or bx(m, a, b, (c + e) / 2 - .035, (c + e) / 2 + .035, FLOOR + 1.0, FLOOR + 1.05, 'metal', (1, 1, 1), .01)
        for t, up in ((t0, 1), (t1, -1)): q = [(s(0), t, FLOOR), (s(n), t, FLOOR), (s(n), t, z(n) - .1), (s(0), t, z(0) - .1)]; k = [.55, .28, .05, .4]; see(m, q, 'concrete', (s(n / 2), (t0 + t1) / 2, FLOOR), [tuple(c * f for c in WALLC) for f in k])
        q = [(s(n), t0, FLOOR), (s(n), t1, FLOOR), (s(n), t1, z(n) - .1), (s(n), t0, z(n) - .1)]; see(m, q, 'concrete', (s(0), (t0 + t1) / 2, FLOOR), [(.22, .21, .20)] * 2 + [(.012, .012, .012)] * 2)
        if FAR: quad(m, [(s(0), t0, z(0)), (s(n), t0, z(n)), (s(n), t1, z(n)), (s(0), t1, z(0))][::d], 'dark'); continue
        k = round(n / (.40 if esc else .32)); w = (t1 - t0) / max(esc, 1); shade = lambda x: max(.02, 1 - 1.25 * x / n) ** 1.6
        for i in range(k):
            x0, x1 = n * i / k, n * (i + 1) / k; c, h0, h1 = shade(x0), z(x0) - (0 if i else 0), z(x1)
            for j in range(max(esc, 1)):
                a, b = (t0 + w * j + .32, t0 + w * (j + 1) - .32) if esc else (t0, t1); mt, col = ('pf_steel', (.20, .20, .205)) if esc else ('slabs', (.75, .72, .66)); col = tuple(q * c for q in col)
                quad(m, [(s(x0), a, h1 + .0), (s(x1), a, h1), (s(x1), b, h1), (s(x0), b, h1)][::d], mt, col); quad(m, [(s(x0), a, h0), (s(x0), b, h0), (s(x0), b, h1), (s(x0), a, h1)][::-d], mt, tuple(.5 * q for q in col))
                bx(m, s(x0), s(x0) + d * .045, a, b, h1, h1 + .003, 'paint', tuple(q * c for q in ((.62, .47, .05) if esc else (.10, .10, .10))), back=False)
        for j in range(esc):                                                                              # balustrades with a black hand rail
            for t in (t0 + w * j + .16, t0 + w * (j + 1) - .16):
                for x0, x1 in zip(np.linspace(-.9, n, 9), np.linspace(-.9, n, 9)[1:]):
                    h = lambda x: z(max(x, 0)); c = shade(max(x0, 0))
                    for o, a0, a1, mt, col in ((.16, -.10, .12, 'pf_steel', (.33, .335, .34)), (.012, .12, .80, 'pf_steel', (.17, .19, .20)), (.045, .80, .90, 'pf_dark', (.02, .02, .02))):
                        V = [(s(x), t + e * o, h(x) + q) for x in (x0, x1) for e, q in ((-1, a0), (1, a0), (1, a1), (-1, a1))]; f = [[0, 1, 2, 3], [5, 4, 7, 6], [3, 2, 6, 7], [1, 5, 6, 2], [4, 0, 3, 7]]; m.add(V, f if d < 0 else [g[::-1] for g in f], mt, tint=tuple(q * c for q in col))
RUNS = [(NORTH, 1, -9.9, END, FLOOR), (SOUTH, -1, -9.9, END, FLOOR), (NORTH, 1, END, 249.6, -7.05), (line((END, -26.05), (249.6, -13.95)), -1, END, 249.6, -7.05)]      # fences: line, street side, from, to, level
def fences(m):
    """Dark green steel fence between the outer platforms and the streets, on a low wall (photo 454): panels of 2.6 m between twin posts, a mesh of thin rods, 2 m high. Both sides, from the gate line to the platforms' end, then lower, at the street's level, along the yard to the end of our ground (the map's goes on). The map has the south one 4 to 16 m further out (OSM 636698075), on ground that belongs to parts/santos: ours stands on the platform's edge. The base is .16 (south .21) deep to the street: the paving there starts at .15 (.20); at .12 one saw through."""
    G = (.030, .050, .040)
    for f, side, a0, a1, FLOOR in RUNS:
        ss = steps_(a0, a1, 2.6); wall(m, ss, lambda s: f(s) + (.16 if side > 0 else -.21), -8.2, FLOOR + .16, 'concrete', CONC, side, .6, 40 + side); wall(m, ss, lambda s: f(s) - side * .08, FLOOR, FLOOR + .16, 'concrete', CONC, -side, .8, 41); band(m, ss, *((lambda s: f(s) - .08, lambda s: f(s) + .16) if side > 0 else (lambda s: f(s) - .21, lambda s: f(s) + .08)), FLOOR + .16, 'concrete', CONC)
        both = lambda x, t, w, z0, z1: m.add([(x - w, t, FLOOR + z0), (x + w, t, FLOOR + z0), (x + w, t, FLOOR + z1), (x - w, t, FLOOR + z1)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=G)
        for s in ss: [bx(m, s + d - .025, s + d + .025, f(s) - .02, f(s) + .06, FLOOR + .16, FLOOR + 2.08, 'paint', G) for d in ((0,) if FAR else (-.05, .05))]
        for a, b in zip(ss, ss[1:]):
            for z in (.24, 1.98): bx_ = [(a, f(a) + .02, FLOOR + z), (b, f(b) + .02, FLOOR + z)]; bar(m, *bx_, .022, G)
            if FAR: [both(x, f(x) + .02, .03, .2, 1.98) for x in np.linspace(a, b, 6)[1:-1]]; continue
            for z in (.60, .97, 1.34, 1.71): bar(m, (a, f(a) + .02, FLOOR + z), (b, f(b) + .02, FLOOR + z), .008, G)
            for x in np.linspace(a, b, 19)[1:-1]: t = f(x) + .02; bar(m, (x, t, FLOOR + .2), (x, t, FLOOR + 1.98), .009, G)
def bar(m, a, b, r, tint, mat='paint'):
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1)) if abs(d[2]) < .9 else np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); m.add([tuple(p + r * (math.cos(w) * u + math.sin(w) * v)) for p in (a, b) for w in (0, math.tau / 3, 2 * math.tau / 3)], [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], mat, tint=tint)
def striped(m):
    """Yellow and black posts beside the train doors at the head (photos 232, 454)."""
    for t, h in ((-.11, 1.75), (.11, 1.55)):
        for i in range(12): z = h * i / 12; tube(m, [(0, t, z), (0, t, z + h / 12)], .035, 'paint', 10, tint=(.62, .46, .03) if i % 2 else (.015, .015, .015))
    [tube(m, [(0, -.11, z), (0, .11, z)], .03, 'paint', 8, tint=(.62, .46, .03)) for z in (1.42,)]
WALLS, POSTS = [], []
def _barrier():
    """What one bumps into, in the station frame: (s, t) to (s, t), free side on the left in the world."""
    r = []; both = lambda a, b, z0, z1: r.extend([(a, b, z0, z1), (b, a, z0, z1)])
    for name, lo, hi in TRENCHES:
        both((-.42, lo(0) - .12), (-.42, hi(0) + .12), FLOOR - 2, FLOOR + 1.1); v = [0, 60, 120, 150, 170, 185, 197, END]
        for f in (lo, hi): [both((a, f(a)), (b, f(b)), BED - 1, FLOOR + 1.2) for a, b in zip(v, v[1:])]
    for f, _, a0, a1, z in RUNS: v = [a0, *[q for q in (60, 130, 146, 171) if a0 < q < a1], a1]; [both((a, f(a)), (b, f(b)), -9, z + 1.9) for a, b in zip(v, v[1:])]
    for name, lo, hi in PLATFORMS: both((END, lo(END)), (END, hi(END)), -9, FLOOR + 1.2)                   # nobody walks off the end
    for name, top, foot, t0, t1, esc in WELLS: a, b = min(top, foot) - .16, max(top, foot) + .16; q = [(a, t0 - .16), (b, t0 - .16), (b, t1 + .16), (a, t1 + .16)]; [both(x, y, FLOOR - 4, FLOOR + 1.) for x, y in zip(q, q[1:] + q[:1])]
    return r
WALLS += _barrier()
def pieces(b):
    kw = dict(cell=0, weather=False)
    b.piece('pf_platforms', lay(platforms, passage), **kw, far='plain'); b.piece('pf_trenches', lay(trenches, yard), **kw); b.piece('pf_rails', lay(rails), lightmap=False, **kw); b.piece('pf_wells', lay(wells), **kw); b.piece('pf_fences', lay(fences), lightmap=False, **kw); b.piece('pf_railing', lay(railing), lightmap=False, **kw)
    b.copies('pf_buffer', here(buffer_), [spot(1.75, TRACKS[q](3), RAIL) for q in TRACKS], weather=False)
    if not FAR: b.copies('pf_striped', here(striped), [spot(s, f(s) + g * .95, FLOOR, 90) for f, g in ((E2, -1), (E3, 1), (E4, -1), (E5, 1), (E6, -1), (E1, 1)) for s in (9.5,)], weather=False)
