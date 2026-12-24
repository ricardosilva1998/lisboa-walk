# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 69-A, the pale stone corner building with the David Rosas shop, right of the red house, as in 2022. Measures, sources, guesses: no69a.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no69a.py -- --shot photo,front,corner,close --ev .6        no69a.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -39.84 + o), y = s - 73.26 (northwards, to the right seen from the avenue; the corner with Rua da Conceicao da Gloria would be at y = 0 without its rounding), z up. The outside wall is drawn flat: t = metres from the west end of the side street front, round the corner, along the avenue; Y(y) and X(c) give t for a place on the front and for c metres from the corner on the side."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no69a', 'west', 73.26, 39.84)
E, FOOT, END, R = 22.82, 9.0, (-18.15, 2.46), .85; N_ = math.hypot(*END)
D_ = (-END[0] / N_, -END[1] / N_); NS = (D_[1], -D_[0]); A0 = math.atan2(NS[1], NS[0]); TAN = R * math.tan(-A0 / 2)
LEN = line('f', [END, *turn((-R, TAN), R, A0, 0, L(.16, .5)), (0, E)]); TE = float(LEN[-1]); T0 = float(LEN[-2]); X = lambda c: N_ - c; Y = lambda y: T0 + y - TAN; go = lambda m, draw: round_(m, 'f', draw)
assert abs(spot('f', Y(5.))[1] - 5) < 1e-6 and abs(float(np.hypot(*spot('f', X(5.)))) - 5) < 1e-6, 'places along the wall are wrong'
STONE_, SASH, HEAD, BLACK, GOLD, METAL = (.575, .545, .485), (.050, .040, .032), (.016, .016, .017), (.014, .014, .015), (.62, .42, .14), (.33, .34, .345); S = dict(tint=STONE_)
FC, FW = tuple(2.35 + 3.145 * k for k in range(7)), 1.72; SC, SW = tuple(1.8 + 1.8 * k for k in range(8)), .96; LC, LW = (2.7, 6.3, 9.9, 13.5), 2.1      # avenue, side street above, side street below
FL = [(17.50, 19.85, .28), (20.90, 23.20, 0), (24.45, 26.75, 0), (27.65, 29.90, 0), (30.95, 33.00, 0)]; LOW, MEZ, TOP = 13.10, (13.75, 16.25), 33.70
BANDS = [(16.95, 17.30, .17), (23.98, 24.30, .19), (27.17, 27.38, .07)]; ALL = [(Y(c), FW) for c in FC] + [(X(c), SW) for c in SC]; WIDE = [(Y(c), FW) for c in FC] + [(X(c), LW) for c in LC]; DOORS = (Y(FC[1]), Y(FC[4]))
WORN = weather(69, STONE_, (.62, .60, .55), (.33, .305, .26), 11.2, [b[0] for b in BANDS] + [33.5])
def foot(t): return ground('f', t) + .03
def low(t): return foot(t) + (.0 if t in DOORS else .42)
def outline(c, w, a, b, r, g=0.): return segment(c, w + 2 * g, a, b - r, r + g * .3) if r else rect(c, w + 2 * g, a, b + g)
def wall(m):
    def f(t):
        if FAR: face(t, 0, 0, TE, FOOT, TOP, 'plain', STONE_); return
        rows = [(FOOT, 13.4, [rect(c, w, low(c), LOW) for c, w in WIDE] + [rect(X(16.6), 1.1, foot(X(16.6)), 12.6)]), (13.4, 17.1, [rect(c, w, *MEZ) for c, w in WIDE])] + [(p, q, [outline(c, w, *k) for c, w in ALL]) for p, q, k in zip((17.1, 20.4, 24.1, 27.2, 30.4), (20.4, 24.1, 27.2, 30.4, TOP), FL)]
        for a, b, h in rows: pane(t, [(0, a), (TE, a), (TE, b), (0, b)], h, 0, 'plain', STONE_)
        wear(t, STONE_, WORN, 1.2)          # the plaster picture: the stone one is too cloudy for these clean slabs
        g = [(c - w / 2, c + w / 2, FOOT, LOW + .01) for c, w in WIDE] + [(c - w / 2, c + w / 2, *MEZ) for c, w in WIDE] + [(c - w / 2, c + w / 2, a, b) for c, w in ALL for a, b, _ in FL] + [(X(16.6) - .55, X(16.6) + .55, FOOT, 12.6)]
        for a, b in ((FOOT + .6, 16.95), (17.30, 23.98), (24.30, 27.17), (27.38, 33.45)): n = max(1, round((b - a) / .64)); grooves(t, 0, 0, TE, np.linspace(a, b, n + 1), g, STONE_, .012, 1.12, .50)
    go(m, f)
def windows(m):
    def f(t):
        for c, w in ALL:
            for j, (a, b, r) in enumerate(FL):
                q = outline(c, w, a, b, r); o = -.30
                if FAR: pane(t, q, [], .02, 'glass'); continue
                hole(t, q, 0, o, 'plain', mul(STONE_, .97)); glass(t, q, o, k=.8); border(t, q, o, .065, .08, SASH); z = a + (b - a) * .24; bar(t, o, o + .075, c - w / 2, c + w / 2, z - .03, z + .03, 'paint', SASH)
                w > 1.2 and bar(t, o, o + .07, c - .028, c + .028, z, b - .03, 'paint', SASH); bar(t, o, .035, c - w / 2 - .02, c + w / 2 + .02, a - .07, a + .012, tint=mul(STONE_, .93), b=.008)
                if r: h = segment(c, w + .34, 0, b - r + .10, r + .03)[1:-1]; band(t, [(h[-1][0], h[-1][1] - .38), *h[::-1], (h[0][0], h[0][1] - .38)], .055, .045, 'plain', mul(STONE_, 1.02))
    go(m, f)
def bands(m):
    def f(t):
        p = [(0, 0), (0, TE)]
        for a, b, o in BANDS: moulding(t, p, [(0, a - .06), (o * .35, a - .04), (o * .35, a + .05), (o, a + .13), (o, b - .015), (0, b + .02)] if not FAR else [(0, a), (o, a + .13), (o, b), (0, b)], 'plain', mul(STONE_, 1.02))
        moulding(t, p, [(0, TOP - .36), (.05, TOP - .34), (.05, TOP - .2), (.16, TOP - .12), (.16, TOP), (-.32, TOP + .02), (-.32, TOP - .6)] if not FAR else [(0, TOP - .3), (.16, TOP - .12), (.16, TOP), (-.32, TOP)], 'plain', mul(STONE_, 1.02))
        x = 0
        for c, w in sorted([*WIDE, (X(16.6), 1.1)]) + [(TE + 1, 2)]:
            if not FAR and c - w / 2 - x > .1: bar(t, 0, .035, x, c - w / 2, FOOT, foot((x + c - w / 2) / 2) + .42, 'plain', mul(STONE_, .78), b=.008)
            x = c + w / 2
    go(m, f)
def cabinet(t, c, w, z0, z1, deep, kind):
    """Lit show case or room behind an opening. shortcut: no pane in front, so no reflection; needs a clear glass material shared by the houses."""
    r = np.random.default_rng(int(c * 100 + z0 * 7)); a, b, o, d = c - w / 2 - .02, c + w / 2 + .02, -.24, -.24 - deep; up, lo = ((.46, .35, .22), (.17, .12, .075)) if kind == 'jewel' else ((.62, .59, .54), (.33, .31, .285))
    t.add([(d, a, z0), (d, b, z0), (d, b, z1), (d, a, z1)], [[0, 1, 2, 3]], 'paint', tint=[lo, lo, up, up]); [on(t, p, q, lambda x, n: x.add([(0, 0, z0), (0, n, z0), (0, n, z1), (0, 0, z1)], [[0, 1, 2, 3]], 'paint', tint=[mul(lo, .8)] * 2 + [mul(up, .8)] * 2)) for p, q in (((o, a), (d, a)), ((d, b), (o, b)))]
    p = [(d, a), (o, a), (o, b), (d, b)]; plate(t, p, z0, 'paint', (.30, .25, .20)); plate(t, p, z1, 'paint', (.58, .55, .50), down=True); x = d + .25; [plate(t, [(e - .04, a + .12), (e + .04, a + .12), (e + .04, b - .12), (e - .04, b - .12)], z1 - .012, 'bulb', down=True) for e in ((x, -.45) if deep > .7 else (x,))]
    def jewel(o_, y, z):
        """A small stand with something shining on it."""
        k = r.integers(3); h = r.uniform(.05, .20); bar(t, o_ - .06, o_ + .06, y - .07, y + .07, z, z + h, 'matt', ((.62, .58, .50), (.06, .05, .05), (.40, .30, .20))[int(r.integers(3))], True)
        if k == 0: tube(t, [(o_, y + .04 * math.cos(q), z + h + .05 + .04 * math.sin(q)) for q in np.linspace(0, 2 * PI, 9)], .008, 'metal', 4, tint=GOLD)
        elif k == 1: ball(t, (o_, y, z + h + .03), (.03,) * 3, 'metal', 6, 4, (.70, .70, .68))
        else: lathe(t, [(.05, 0), (.03, .07), (.022, .13), (.03, .16), (.001, .17)], (o_, y, z + h), 'matt', 7, (.09, .08, .08)); tube(t, [(o_ + .045 * math.cos(q), y + .045 * math.sin(q), z + h + .06) for q in np.linspace(0, 2 * PI, 9)], .006, 'metal', 3, tint=GOLD)
    if kind == 'jewel' and deep < 2:
        for z in ((.42, .85, 1.30) if z1 - z0 > 2 else (.35,)):
            bar(t, d + .02, d + .42, a + .1, b - .1, z0 + z - .025, z0 + z, 'paint', (.34, .23, .13), True); [jewel(d + .24, y, z0 + z) for y in np.arange(a + .28, b - .2, .36)]; plate(t, [(d + .36, a + .12), (d + .40, a + .12), (d + .40, b - .12), (d + .36, b - .12)], z0 + z - .028, 'bulb', down=True)
        [jewel(-.5, y, z0) for y in np.arange(a + .3, b - .2, .40)]
    elif kind == 'cloth' and deep < 2:
        T_ = ((.045, .05, .07), (.55, .50, .42), (.32, .06, .05), (.20, .22, .19), (.62, .60, .57)); n = 2 if w > 1.8 else 1
        for i in range(n):
            y, q = c + (i - (n - 1) / 2) * .85 + (.0 if n > 1 else -.25), d + .55; k = T_[int(r.integers(5))]; e = T_[int(r.integers(5))]; h = min(1.72, z1 - z0 - .3) / 1.72                 # tailor's dummy without a head
            lathe(t, [(.17, 0), (.17, .02), (.018, .03), (.018, .62)], (q, y, z0), 'metal', 9, (.4, .4, .4)); v = len(t.v); lathe(t, [(.215, .55 * h), (.20, .80 * h), (.165, .95 * h), (.135, 1.08 * h), (.17, 1.27 * h), (.185, 1.38 * h), (.11, 1.47 * h), (.045, 1.51 * h), (.04, 1.58 * h), (.001, 1.60 * h)], (q, y, z0), 'matt', 12, k); t.v[v:] = [(q + (u - q) * .62, s, z) for u, s, z in t.v[v:]]; [tube(t, [(q, y + s * .165, z0 + 1.36 * h), (q + .02, y + s * .235, z0 + 1.08 * h), (q + .10, y + s * .215, z0 + .84 * h)], [.055, .045, .035], 'matt', 6, True, k) for s in (-1, 1)]
            tube(t, [(q + .115 * math.cos(s) , y + .19 * math.sin(s), z0 + .93 * h) for s in np.linspace(2 * PI, 0, 13)], .018, 'matt', 4, tint=e)
        n > 1 or [bar(t, d + .25, d + .65, c + .22, c + .62, z0 + .02, z0 + u, 'paint', (.60, .58, .54), True) for u in (.55,)]; n > 1 or ball(t, (d + .45, c + .42, z0 + .68), (.10, .16, .13), 'matt', 10, 7, (.28, .13, .06))
    else:                                                                          # entrance: counter at the back, lamps, wall shelves
        bar(t, d + .5, d + 1.05, a + .25, b - .25, z0, z0 + 1., 'paint', (.26, .17, .10), True); bar(t, d + .46, d + 1.09, a + .21, b - .21, z0 + 1., z0 + 1.04, 'paint', (.6, .57, .52), True); [jewel(d + .78, y, z0 + 1.04) for y in np.arange(a + .4, b - .3, .3)]
        for z in (1.35, 1.75, 2.15): bar(t, d + .01, d + .26, a + .12, b - .12, z0 + z - .025, z0 + z, 'paint', (.34, .23, .13), True); [jewel(d + .14, y, z0 + z) for y in np.arange(a + .3, b - .2, .26)]
        for y in (-.45, 0, .45): tube(t, [(d + .8, c + y, z1 - .75), (d + .8, c + y, z1)], .007, 'paint', 4, tint=BLACK); ball(t, (d + .8, c + y, z1 - .8), (.075,) * 3, 'bulb', 9, 6)
def shops(m):
    def f(t):
        for c, w in WIDE:
            jewel = c < Y(FC[3]) - 1; z0 = low(c); q = rect(c, w, z0, LOW); q2 = rect(c, w, *MEZ); door = c in DOORS
            if FAR:
                for p, a, b in ((q, z0, LOW), (q2, *MEZ)): pane(t, p, [], .02, 'paint', (.22, .165, .105) if jewel else (.23, .215, .19)); face(t, .03, c - w / 2, c + w / 2, b - .36, b, 'paint', HEAD); [face(t, .03, c + s * (w / 2 - .04) - .04, c + s * (w / 2 - .04) + .04, a, b - .36, 'paint', BLACK) for s in (-1, 1)]
                continue
            for p, a, b in ((q, z0, LOW), (q2, *MEZ)):
                hole(t, p, 0, -.24, 'plain', mul(STONE_, .95)); border(t, p, -.24, .05, .07, BLACK); bar(t, -.24, -.14, c - w / 2 + .04, c + w / 2 - .04, b - .38, b - .03, 'paint', HEAD); cabinet(t, c, w, a, b - .05, 3.0 if door and p is q else .85, 'jewel' if jewel else 'cloth'); w > 2 and bar(t, -.24, -.17, c - .025, c + .025, a, b - .38, 'paint', BLACK, True)
            bar(t, -.26, .05, c - w / 2 - .02, c + w / 2 + .02, MEZ[0] - .08, MEZ[0] + .008, tint=mul(STONE_, .95), b=.008)
            if door: [bar(t, -.24, -.19, c + s * (w / 2 - .09) - .04, c + s * (w / 2 - .09) + .04, z0, LOW - .38, 'paint', BLACK, True) for s in (-1, 1)]; bar(t, -.4, .10, c - w / 2, c + w / 2, FOOT, z0 + .006, tint=mul(STONE_, .8))
            else: bar(t, -.26, .03, c - w / 2, c + w / 2, FOOT, z0 + .006, tint=mul(STONE_, .78), b=.008)
        c = X(16.6); q = rect(c, 1.1, foot(c), 12.6); pane(t, q, [], L(-.2, .02), 'paint', (.10, .10, .105)); FAR or (hole(t, q, 0, -.2, tint=STONE_), [bar(t, -.2, -.19, c - .5, c + .5, z, z + .02, 'paint', (.06, .06, .062)) for z in np.arange(foot(c) + .3, 12.5, .22)])
    go(m, f)
def ins(off):
    """Corner of a storey set back by off on both streets: west end, corner, north end."""
    e = np.array(NS); d = np.array(D_); a = np.array(END) - e * off; k = (-off - a[0]) / d[0]; return tuple(a), tuple(a + d * k), (-off, E)
def attic(m):
    """Roof terrace and three storeys set back, sizes from the laser, looks guessed."""
    plate(m, [END, (-.33, .3), (-.33, E), (-16.4, E)], TOP - .42, 'matt', (.36, .35, .33))
    for i, (off, z0, z1) in enumerate(((2.4, TOP - .45, 37.0), (4.9, 37.0, 40.45))):
        a, b, c = ins(off); 
        for p, q in ((a, b), (b, c)):
            def g(t, n):
                k = max(2, round(n / 1.57)); w = n / k; face(t, 0, 0, n, z0, z1 - .3, 'plain', (.50, .49, .46)); [(face(t, .02, w * j + .12, w * (j + 1) - .12, z0 + .55, z1 - .55, 'glass') if FAR else (glass(t, rect(w * (j + .5), w - .16, z0 + .5, z1 - .5), .015, k=.8), border(t, rect(w * (j + .5), w - .16, z0 + .5, z1 - .5), .015, .05, .05, SASH))) for j in range(k)]
            on(m, p, q, g)
        r = [np.array(p) for p in (a, b, c)]; o, i_, j_ = ins(off - .45); s = [o, i_, j_]; moulding(m, s, [(-.45, z1 - .3), (0, z1 - .28), (0, z1), (-.4, z1 + .02)], tint=(.56, .55, .52)); plate(m, [o, i_, j_, (-16.4, E)], z1, 'matt', (.40, .39, .37))
        if not FAR and i == 0: q = ins(.75); [tube(m, [(*p, z) for p in q], .02, 'metal', 6, tint=(.5, .5, .5)) for z in (TOP + .42, TOP + .2)]; [tube(m, [(*p, TOP - .42), (*p, TOP + .42)], .016, 'metal', 5, tint=(.5, .5, .5)) for u, v in zip(q, q[1:]) for w in np.linspace(0, 1, max(2, round(math.dist(u, v) / 1.6))) for p in [np.array(u) * (1 - w) + np.array(v) * w]]
    bar(m, -16.4, -11.2, 7.6, E, 40.4, 43.6, 'plain', (.44, .435, .42), True)
    m.add([(-16.35, E, FOOT), (*END, FOOT), (*END, TOP), (-16.35, E, TOP)], [[0, 1, 2, 3]], 'plain', tint=mul(STONE_, .8)); t = [(0, FOOT), (0, TOP), (-2.4, TOP), (-2.4, 37.), (-4.9, 37.), (-4.9, 40.4), (-16.35, 40.4), (-16.35, FOOT)]; pane_ = Mesh(); pane(pane_, [(-a, b) for a, b in t], [], 0, 'plain', mul(STONE_, .8)); pane_.v = [(-b, E, z) for _, b, z in pane_.v]; m.join(pane_)
    a1, a2 = ins(2.4)[0], ins(4.9)[0]; m.add([(-16.35, E, TOP), (*a1, TOP), (*a1, 37.), (-16.35, E, 37.)], [[0, 1, 2, 3]], 'plain', tint=mul(STONE_, .8)); m.add([(-16.35, E, 37.), (*a2, 37.), (*a2, 40.4), (-16.35, E, 40.4)], [[0, 1, 2, 3]], 'plain', tint=mul(STONE_, .8))
def things(m):
    """Clipped balls in planters beside the entrance, blank round sign at the corner, lamps, camera."""
    bar(m, .16, .92, .93, .99, 13.35, 13.39, 'paint', BLACK, True); s = np.linspace(0, 2 * PI, L(29, 9)); v = [(.55 + .37 * math.cos(q), .47 * math.sin(q) + 13.36) for q in s[:-1]]
    for y, k in ((.89, 1), (1.03, -1)): m.add([(o, y, z) for o, z in v], [list(range(len(v)))[::k]], 'paint', tint=BLACK)
    m.add([(o, y, z) for y in (.89, 1.03) for o, z in v], [[i, len(v) + i, len(v) + (i + 1) % len(v), (i + 1) % len(v)] for i in range(len(v))], 'paint', tint=BLACK)
    if FAR: return
    r = np.random.default_rng(4)
    for y in (FC[1] - 1.38, FC[1] + 1.38):
        z = pav(y) - .01; o = .42; p = lambda w, h: [(o + a * w, y + b * w, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(p(.17, z) + p(.24, z + .62) + p(.20, z + .62) + p(.20, z + .56), [[i + 4 * j, (i + 1) % 4 + 4 * j, (i + 1) % 4 + 4 * j + 4, i + 4 * j + 4] for j in range(3) for i in range(4)] + [[12, 13, 14, 15]], 'paint', tint=(.055, .045, .04))
        tube(m, [(o, y, z + .5), (o + .02, y, z + 1.05), (o, y + .01, z + 1.35)], .022, 'matt', 6, tint=(.16, .11, .07)); ball(m, (o, y, z + 1.52), (.23,) * 3, 'matt', 14, 9, (.028, .055, .018))
        for _ in range(420):                                                       # leaves standing out of the ball
            n = r.normal(size=3); n /= np.linalg.norm(n); c = np.array((o, y, z + 1.52)) + n * r.uniform(.215, .262); u = np.cross(n, r.normal(size=3)); u /= np.linalg.norm(u); w = np.cross(n, u) * .5 + n * .6 * r.uniform(-1, 1); k = r.uniform(.6, 1.7); q = [tuple(c + a * .030 * u + b * .024 * w) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]; m.add(q, [[0, 1, 2, 3] if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) @ n > 0 else [3, 2, 1, 0]], 'matt', tint=(.040 * k, .085 * k, .022 * k))
    for y in [(a + b) / 2 for a, b in zip(FC, FC[1:])][2:]: bar(m, 0, .07, y - .07, y + .07, 12.3, 12.62, 'paint', BLACK, True, b=.01); plate(m, [(.01, y - .05), (.06, y - .05), (.06, y + .05), (.01, y + .05)], 12.295, 'bulb', down=True)
    tube(m, [(0, 21.9, 14.2), (.22, 21.9, 14.2)], .02, 'paint', 5, tint=(.5, .5, .5)); tube(m, [(.16, 21.9, 14.13), (.42, 21.9, 14.05)], .045, 'paint', 8, True, (.6, .6, .6))
def names(m):
    """David Rosas and the watch brand; blank dark heads and a blank band of stone stay without them."""
    if FAR: return
    lettering(m, 'DAVID ROSAS', FC[1], 13.27, 4.1, .035, 'Arial.ttf', (.035, .034, .033), 1.12); W = (.80, .78, .72)
    [lettering(m, 'DAVID ROSAS', y, MEZ[1] - .25, .86, -.13, 'Arial.ttf', W, 1.05) for y in FC[:3]]; [lettering(m, 'DAVID ROSAS', FC[2], LOW - .25, .86, -.13, 'Arial.ttf', W, 1.05)]; lettering(m, 'PATEK PHILIPPE', FC[0], LOW - .19, .74, -.13, 'Arial.ttf', W, 1.05); lettering(m, 'GENEVE', FC[0], LOW - .30, .34, -.13, 'Arial.ttf', W, 1.05)
    on(m, END, (0, 0), lambda t, n: [lettering(t, 'DAVID ROSAS', X(c), MEZ[1] - .25, .86, -.13, 'Arial.ttf', W, 1.05) for c in LC[:3]])
def ring_sign(m):
    if not FAR: [tube(m, [(.55 + .37 * math.cos(q), y, 13.36 + .47 * math.sin(q)) for q in np.linspace(0, 2 * PI, 37)], .038, 'metal', 8, tint=GOLD) for y in (.87, 1.05)]
def stains(m):
    def f(t):
        for a, b, o in BANDS: runs(t, .009, 0, TE, a - .05, .75); runs(t, o + .004, 0, TE, b - .02, .17)
        runs(t, .009, 0, TE, TOP - .36, 1.3); runs(t, .009, 0, TE, MEZ[0] - .1, .35)
        for c, w in ALL:
            for j, (a, _, _) in enumerate(FL): [runs(t, .011 + .001 * j, c + s * w / 2 - k, c + s * w / 2 + k, a - .06, RND.uniform(.8, 1.5)) for s in (-1, 1) for k in [RND.uniform(.10, .24)] if j]
    go(m, f)

PARTS = dict(wall=[wall], windows=[windows], bands=[bands], shops=[shops], attic=[attic], things=[things], runs=[stains]); FARPARTS = dict(far=[wall, windows, bands, shops, attic, things]); BRANDS = dict(david_rosas=[names], ring=[ring_sign])
CAMS = dict(front=((30., 12., 11.8), (0, 11.2, 22.4), 24), corner=((17., -13., 11.6), (-4., 5., 20.5), 22), close=((6.6, 3.0, 11.6), (0, 4.4, 13.6), 22), roofs=((60., -35., 40.), (-6., 8., 27.), 34))
PHOTOS = dict(photo=(28.223, -5.069, 11.740, .053, .099, -.015, 2348.834, 1920, 1410), photo2=(31.1865, 28.6459, 11.8372, -1.1866, .0413, .0128, 1519.7382, 1920, 1440)); BLOCKS = [(-17., -.2, -19.7, -6.45, 6, 30.2, (.26, .03, .03)), (-20, -.05, E + .02, E + 24, 6, 33., (.56, .54, .5)), (-60, -26, -10, 20, 8, 24, (.6, .57, .5))]
EYES = ((3., 3., 11.7), (3., 12., 11.7), (3., 20., 11.7), (14., 8., 11.7), (17., -13., 11.7), (2., -4., 11.7), (60., -35., 40.), (50., 12., 12.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(1.1, 22.7, 10.3, 40.))
