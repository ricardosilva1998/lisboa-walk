# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palácio Lima Mayer (consulate of Spain), Rua do Salitre 1, the pale green palace with the round front behind the war memorial, as in 2022. Measures, sources, guesses: mayer.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/mayer.py -- --shot photo,front,close        mayer.blend, .glb, _far.glb and pictures
Frame: o metres out from the line u = -41.39 + o, y = s - 278 (northwards), z up. The whole front is drawn flat: t = metres from its south end on Travessa do Salitre, round the curve (t = 15.5 to 29.6), to its end up Rua do Salitre (t = 56.8)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('mayer', 'west', 278., 41.39)
BACK = [(-16.51, 43.72), (-33.72, 32.43), (-36.40, 27.87), (-24.40, 9.66), (-26.76, 8.11), (-24.30, 4.40), (-21.25, 6.41), (-17.45, .69)]
LEN = line('f', [BACK[-1], *turn((-8.72, 16.28), 8.75, -1.0303, .5820, L(.85, 2.4)), BACK[0]]); TE = float(LEN[-1]); go = lambda m, draw: round_(m, 'f', draw); F_ = lambda t: ground('f', t)
GREEN, LIME, GREY, SAND, SASH, OAK, TILE = (.495, .495, .395), (.60, .57, .52), (.47, .46, .435), (.56, .455, .32), (.76, .76, .74), (.050, .026, .014), (.34, .13, .08); S = dict(tint=LIME)
FOOT, PL, SILL, HEAD, HOOD, MID, UP, HU, CO, TOP = 14.2, 17.10, 18.25, 20.80, 21.50, (22.72, 23.0), 26.72, 27.42, (29.20, 30.30), 31.60
W = 1.50; HALF = 1.36                                                                              # opening; half the width of the stone round it
WIN = [(3.6, 'bow', 1), (8.6, 'flat', 0), (15.05, 'tri', 1), (19.5, 'bow', 1), (23.95, 'tri', 1), (30.6, 'flat', 0), (36.2, 'flat', 0), (43.3, 'bow', 2), (49.6, 'flat', 0), (54.4, 'flat', 0)]      # upper floor: middle, gable, balcony (2: the wide one over the gate)
LOW = [c for c, *_ in WIN[:7]]; GATE = (43.3, 2.35, 19.70); DOOR = (51.95, 1.75, 20.05); SLIT = (49.7, 54.25)
PIL = [(.55, 1.0), (6.15, 1.25), (11.85, 1.6), (27.15, 1.6), (39.9, 1.5), (46.75, 1.4)]
def wall(m):
    def f(t):
        if FAR: pane(t, [(0, FOOT), (TE, FOOT), (TE, CO[0] + .1), (0, CO[0] + .1)], [], 0, 'plain', mul(GREEN, .96)); face(t, .05, 0, TE, FOOT, PL, tint=GREY); return
        low = [rect(c, W, SILL, HEAD) for c in LOW] + [rect(c, 1.35, 15.75, 16.78) for c in LOW] + [bow(c, w, F_(c) + .08, zs) for c, w, zs in (GATE, DOOR)] + [rect(c, .72, 17.95, 19.5) for c in SLIT]
        pane(t, [(0, FOOT), (TE, FOOT), (TE, 22.8), (0, 22.8)], low, 0, 'plain', GREEN); pane(t, [(0, 22.8), (TE, 22.8), (TE, CO[0] + .1), (0, CO[0] + .1)], [rect(c, W, MID[1] + .02, UP) for c, *_ in WIN], 0, 'plain', GREEN)
        g = [(c - HALF - .02, c + HALF + .02, SILL - 1., HOOD + .3) for c in LOW] + [(c - HALF - .02, c + HALF + .02, 22.9, HU + .3) for c, *_ in WIN] + [(c - w / 2, c + w / 2, FOOT, 30) for c, w in PIL] + [(c - w / 2 - .62, c + w / 2 + .62, FOOT, zs + w / 2 + .5) for c, w, zs in (GATE, DOOR)] + [(c - .55, c + .55, 17.7, 19.9) for c in SLIT]
        grooves(t, 0, 0, TE, np.arange(17.85, 22.7, .515), g, GREEN, .020, 1.5, .42); grooves(t, 0, 0, TE, np.arange(23.40, 29.2, .515), g, GREEN, .020, 1.5, .42)
    go(m, f)
def plinth(m):
    """Grey stone foot with cellar windows and keystones."""
    def f(t):
        gate = [(c - w / 2 - .02, c + w / 2 + .02) for c, w, _ in (GATE, DOOR)]; e = [0, *[x for g in gate for x in g], TE]
        for a, b in zip(e[::2], e[1::2]):
            if FAR: continue
            h = [rect(c, 1.35, 15.75, 16.78) for c in LOW if a < c < b]; slab(t, [(a, FOOT), (b, FOOT), (b, PL), (a, PL)], h, 0, .10, 'stone', GREY, back=False); g = [(c - .7, c + .7, 15.7, 16.8) for c in LOW]; grooves(t, .10, a, b, (15.78, 16.45, PL), g, GREY, .010, 1.35, .5)
            moulding(t, [(0, a), (0, b)], [(.10, PL), (.16, PL + .03), (.16, PL + .12), (.05, PL + .22), (0, PL + .24)], tint=mul(LIME, .92))
        for c in LOW:
            q = rect(c, 1.35, 15.75, 16.78)
            if FAR: pane(t, q, [], .07, 'paint', (.03, .03, .03)); continue
            hole(t, q, .10, -.16, tint=mul(GREY, .9)); pane(t, q, [], -.16, 'paint', (.012, .012, .013)); [tube(t, [(-.03, y, 15.75), (-.03, y, 16.78)], .012, 'paint', 4, tint=IRON) for y in np.linspace(c - .55, c + .55, 9)]; [bar(t, -.045, -.015, c - .67, c + .67, z, z + .03, 'paint', IRON) for z in (16.05, 16.45)]
            console(t, c, .36, 16.62, 17.42, .08, .27, mul(LIME, .95), False)
    go(m, f)
def bars(t, c, w, z0, z1, zt, o, n):
    """White casements with two rows of small panes in each leaf."""
    q = rect(c, w, z0, z1); shut(t, c, w, z0, z1, o, SASH, zt, tuple((i + 1) / n for i in range(n - 1)), .12, cell=(int(RND.integers(4)), int(RND.integers(4))))
    if not FAR: [bar(t, o, o + .035, c + s * (w / 4 + .005) - .013, c + s * (w / 4 + .005) + .013, z0 + .14, z1 - .07, 'paint', SASH) for s in (-1, 1)]; zt and bar(t, o, o + .035, c - w / 2, c + w / 2, (zt + z1) / 2 - .013, (zt + z1) / 2 + .013, 'paint', SASH)
def surround(t, c, z0, z1, zh, tint, low):
    """Stone round a window: inner frame, fluted strips at the sides with a scroll on top, a small key block."""
    q = rect(c, W, z0, z1)
    if FAR: pane(t, rect(c, 2 * HALF, z0, zh), [], .012, 'stone', tint); return
    hole(t, q, .05, -.20, tint=tint); ring(t, q, rect(c, W + .16, z0, z1 + .08), 0, .05, tint=tint); ring(t, rect(c, W + .16, z0, z1 + .08), rect(c, W + .44, z0, z1 + .26), 0, .10, tint=mul(tint, 1.03)); bar(t, .0, .13, c - .28, c + .28, z1 + .10, z1 + .24, tint=LIME, b=.01); bar(t, 0, .06, c - W / 2 - .22, c + W / 2 + .22, z1 + .26, zh, tint=mul(tint, .94))
    for s in (-1, 1):
        y = c + s * (HALF - .18); a, b = y - .15, y + .15; bar(t, 0, .10, a, b, z0, zh - .62, tint=tint, b=.012); bar(t, 0, .15, a - .03, b + .03, z0 + (.9 if low else 1.15), z0 + (.98 if low else 1.23), tint=LIME); [bar(t, .09, .118, y + d - .017, y + d + .017, z0 + 1.35, zh - .72, tint=mul(tint, .8)) for d in (-.07, 0, .07)]
        console(t, y, .28, zh - .62, zh, .06, .30, tint, False); lathe_flat(t, y, zh - .16, .085, .31, tint)
def lathe_flat(t, y, z, r, o, tint): t.add([(o + .03, y, z)] + [(o, y + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(8) * PI / 4], [[0, 1 + i, 1 + (i + 1) % 8] for i in range(8)], 'stone', tint=mul(tint, 1.05))
def lower(m):
    def f(t):
        for i, c in enumerate(LOW):
            tint = tuple(a * .55 + b * .45 for a, b in zip(LIME, SAND)); surround(t, c, SILL, HEAD, HOOD, tint, True); bars(t, c, W, SILL, HEAD, None, -.20, 6)
            if i in (0, 3): pediment(t, c, 2.9, HOOD, .62, .34, LIME); FAR or (head(t, c, HOOD + .38, .10, .17))
            else: hoodmould(t, c, 2.95, HOOD, .36, .26, LIME)
            bar(t, 0, .16, c - HALF - .12, c + HALF + .12, SILL - .14, SILL, tint=LIME, b=.015)
            if FAR: continue
            bar(t, 0, .07, c - HALF, c + HALF, PL + .24, SILL - .14, tint=mul(LIME, .97)); bar(t, .06, .10, c - .62, c + .62, PL + .36, SILL - .26, tint=LIME, b=.01)
            for s in (-1, 1): console(t, c + s * 1.13, .30, PL + .26, SILL - .14, .06, .20, tint, False); lathe_flat(t, c + s * .40, (PL + SILL) / 2 + .05, .17, .105, mul(LIME, .85))
    go(m, f)
def head(t, y, z, o, k):
    """Bearded head as a keystone, k metres half wide."""
    if FAR: return
    ball(t, (o + k * .5, y, z), (k * .8, k * .85, k * 1.15), 'stone', 10, 7, LIME); ball(t, (o + k * .55, y, z - k * 1.1), (k * .7, k * .75, k * 1.0), 'stone', 8, 6, mul(LIME, .88)); ball(t, (o + k * 1.25, y, z - k * .1), (k * .25, k * .18, k * .35), 'stone', 6, 5, LIME); [ball(t, (o + k * .3, y + s * k * .8, z + k * .2), (k * .5, k * .45, k * .9), 'stone', 7, 5, mul(LIME, .85)) for s in (-1, 1)]; bar(t, o, o + k * 1.3, y - k * .9, y + k * .9, z + k * .75, z + k * 1.05, tint=mul(LIME, .95), b=.02)
def upper(m):
    def f(t):
        for c, kind, bal in WIN:
            surround(t, c, MID[1] + .95, UP, HU, LIME, False); z0 = MID[1] + .02; bars(t, c, W, z0 if bal else MID[1] + .92, UP, 25.72, -.20, 5)
            if not FAR: hole(t, rect(c, W, z0, MID[1] + .95), 0, -.20, **S)
            if kind == 'flat': hoodmould(t, c, 2.95, HU, .36, .28, LIME)
            else: pediment(t, c, 2.95, HU, .80 if kind == 'tri' else .66, .36, LIME, kind == 'bow', .22)
            if bal: b = (2.5, 1.55)[bal == 1]; z = MID[1]; slabs(t, c - b, c + b, 1.02, z - .20, z + .06, LIME, (), 0); [FAR or (console(t, c + s, .34, z - .92, z - .20, .02, .80, LIME, False), head(t, c + s, z - .42, .62, .12)) for s in ((-1.15, 1.15) if bal == 1 else (-2.05, -1.35, 1.35, 2.05))]; balustrade(t, c - b, c + b, 1.0, z + .06, z + .98, () if FAR else [c - b + .16, c + b - .16], .30, .235, LIME, .09, .12, .22); FAR and face(t, .9, c - b, c + b, z + .15, z + .86, tint=mul(LIME, .6)); [FAR or returns(t, y, z, s) for y, s in ((c - b, -1), (c + b, 1))]
            elif FAR: face(t, .10, c - HALF, c + HALF, MID[1], MID[1] + .95, tint=mul(LIME, .85))
            else:
                face(t, -.20, c - .75, c + .75, MID[1], MID[1] + .95, tint=mul(LIME, .55)); [bar(t, 0, .14, *sorted((c + s * .75, c + s * (HALF + .04))), MID[1], MID[1] + .95, tint=LIME, b=.012) for s in (-1, 1)]; bar(t, -.2, .14, c - .75, c + .75, MID[1], MID[1] + .08, tint=LIME); bar(t, -.16, .14, c - .75, c + .75, MID[1] + .84, MID[1] + .95, tint=LIME, back=True); [pots(t, c - .75 + (j + .5) * .25, -.01, MID[1] + .08, MID[1] + .84, .08, LIME) for j in range(6)]
    go(m, f)
def returns(t, y, z, s):
    """Side of a balcony balustrade."""
    a, b = sorted((y, y - s * .22)); bar(t, 0, .8, a, b, z + .06, z + .15, tint=LIME, back=True); bar(t, 0, .8, a - .02, b + .02, z + .86, z + .98, tint=LIME, back=True); [pots(t, (a + b) / 2, o, z + .15, z + .86, .078, LIME) for o in (.18, .42, .66)]
def doors(m):
    """Gate and side door in rough arches, the slits beside the side door."""
    def f(t):
        for i, (c, w, zs) in enumerate((GATE, DOOR)):
            z = F_(c) + .08; q = bow(c, w, z, zs); g = .55
            if FAR: pane(t, bow(c, w + 2 * g, FOOT, zs), [], .11, 'stone', LIME); pane(t, q, [], .125, 'paint', OAK); continue
            ring(t, q, bow(c, w + 2 * g, FOOT, zs), 0, .14, **S); hole(t, q, .14, -.55, tint=mul(LIME, .92)); pane(t, q, [], -.55, 'paint', OAK)
            for j in range(9): a = PI * (j + .5) / 9; r0, r1, d = w / 2 + .03, w / 2 + g + .02, .135; k = .19 if j % 2 else .165; v = [(o, c + r * math.cos(b), zs + r * math.sin(b)) for o in (.13, k) for r, b in ((r0, a - d), (r1, a - d * .97), (r1, a + d * .97), (r0, a + d))]; t.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'stone', tint=mul(LIME, RND.uniform(.92, 1.03)))
            n = 6; h = (zs - FOOT) / n; [bar(t, .13, .19, *sorted((c + s * (w / 2 + .03), c + s * (w / 2 + g))), FOOT + j * h + .02, FOOT + (j + 1) * h - .02, tint=mul(LIME, RND.uniform(.90, 1.02)), b=.015) for j in range(n) for s in (-1, 1)]
            bar(t, -.55, -.40, c - w / 2, c + w / 2, zs - .08, zs + .06, 'paint', mul(OAK, 1.3)); bar(t, -.55, -.42, c - .06, c + .06, z, zs - .08, 'paint', mul(OAK, 1.2)); [bar(t, -.55, -.50, *sorted((c + s * .14, c + s * (w / 2 - .12))), z + a * (zs - z), z + b * (zs - z), 'paint', mul(OAK, 1.35), b=.02) for s in (-1, 1) for a, b in ((.05, .28), (.32, .62), (.66, .93))]; [tube(t, [(-.52, c, zs + .06), (-.52, c + w * .48 * math.cos(a), zs + w * .48 * math.sin(a))], .018, 'paint', 4, tint=mul(OAK, 1.5)) for a in np.linspace(.35, PI - .35, 6)]
            bar(t, -.6, .22, c - w / 2, c + w / 2, FOOT, z + .005, tint=mul(GREY, .95)); head(t, c, zs + w / 2 + (.34 if i == 0 else .20), .16, .27 if i == 0 else .15)
        for c in SLIT:
            q = rect(c, .72, 17.95, 19.5)
            if FAR: pane(t, rect(c, 1.05, 17.8, 19.8), [], .012, 'stone', LIME); pane(t, q, [], .03, 'glass'); continue
            ring(t, q, rect(c, 1.06, 17.8, 19.66), 0, .08, **S); hole(t, q, 0, -.16, **S); glass(t, q, -.16, k=.7); border(t, q, -.16, .06, .05, SASH); [bar(t, -.16, -.12, c - .32, c + .32, z - .013, z + .013, 'paint', SASH) for z in (18.35, 18.75, 19.12)]; bar(t, -.16, -.10, c - .03, c + .03, 17.97, 19.48, 'paint', SASH); hoodmould(t, c, 1.3, 19.68, .24, .18, LIME)
    go(m, f)
def pilasters(m):
    """Below: courses of rough blocks, every other one standing out, in sandy stone; above: two pale strips side by side."""
    def f(t):
        for c, w in PIL:
            if FAR: face(t, .10, c - w / 2, c + w / 2, PL, 22.72, tint=tuple(a * .6 + b * .4 for a, b in zip(LIME, SAND))); face(t, .10, c - w / 2 + .1, c + w / 2 - .1, 23., CO[0], tint=LIME); continue
            z = np.linspace(PL + .2, 22.25, 11)
            for i, (a, b) in enumerate(zip(z, z[1:])):
                if i % 2: n = 3; [bar(t, .06, .20, c - w / 2 - .04 + (w + .08) * j / n + .012, c - w / 2 - .04 + (w + .08) * (j + 1) / n - .012, a, b, tint=mul(LIME, RND.uniform(.93, 1.05)), b=.035) for j in range(n)]
                k = RND.uniform(.15, .75); bar(t, 0, .09, c - w / 2, c + w / 2, a, b, tint=tuple(p * (1 - k) + q * k for p, q in zip(LIME, SAND)))
            bar(t, 0, .12, c - w / 2, c + w / 2, 22.25, 22.72, tint=mul(LIME, .97)); [lathe_flat(t, c - w / 2 + (j + .5) * w / 6, 22.48, .07, .125, mul(LIME, .8)) for j in range(6)]
            bar(t, 0, .18, c - w / 2 - .04, c + w / 2 + .04, 23.0, 23.45, tint=LIME, b=.02)
            for s in (-1, 1):
                a, b = sorted((c + s * .035, c + s * (w / 2 - .06))); z = np.linspace(23.45, 28.8, 9); [bar(t, 0, .11, a, b, p + .008, q - .008, tint=mul(LIME, RND.uniform(.97, 1.08)), b=.008) for p, q in zip(z, z[1:])]; bar(t, 0, .16, a - .03, b + .03, 28.8, 29.05, tint=LIME, b=.02)
            bar(t, 0, .05, c - .04, c + .04, 23.45, 29.05, tint=mul(LIME, .6))
    go(m, f)
def bands(m):
    def f(t):
        prof = [(0, MID[0] - .12), (.07, MID[0] - .10), (.07, MID[0]), (.16, MID[0] + .08), (.24, MID[0] + .16), (.24, MID[1] - .05), (0, MID[1])]; moulding(t, [(0, 0), (0, TE)], prof if not FAR else [prof[0], prof[4], prof[6]], tint=LIME)
        g = sorted([(c - HALF - .1, c + HALF + .1) for c, *_ in WIN] + [(c - w / 2 + .05, c + w / 2 - .05) for c, w in PIL]); x = 0
        for a, b in [*g, (TE, TE)]:
            if a - x > .06: (face(t, .02, x, a, HU - .05, HU + .24, tint=LIME) if FAR else bar(t, 0, .035, x, a, HU - .05, HU + .24, tint=mul(LIME, 1.03))); FAR or bar(t, 0, .035, x, a, 23.86, 23.98, tint=LIME)
            x = max(x, b)
        z = CO[0]; prof = [(0, z - .12), (.05, z - .10), (.05, z), (.10, z + .06), (.10, z + .70), (.86, z + .72), (.86, z + .86), (.92, z + .90), (.98, z + 1.02), (.98, z + 1.10), (-1.0, z + 1.12)]; moulding(t, [(0, 0), (0, TE)], prof if not FAR else [prof[0], (.10, z + .68), prof[5], prof[9], prof[10]], tint=LIME)
        for c in brackets(): FAR or (console(t, c, .30, z + .02, z + .72, .08, .80, mul(LIME, .97), False), lathe_flat(t, c, z + .50, .10, .70, LIME))
        balustrades(t)
    go(m, f)
def brackets():
    b = [c + d for c, *_ in WIN for d in (-.95, 0, .95)] + [c + d for c, w in PIL for d in (-.36, .36)]; return [x for x in b if .3 < x < TE - .3]
def balustrades(t):
    """Open over the windows, plain panels between; balls on scrolls over the pilasters."""
    op = [(c - 1.12, c + 1.12) for c, *_ in WIN]; posts = [.2]; solid = []
    for a, b in op: solid.append(len(posts) - 1); posts += [a, b]
    solid.append(len(posts) - 1); posts.append(TE - .2); balustrade(t, 0, TE, .58, CO[1], TOP, () if FAR else posts, .30, .25, LIME, .14, .15, .30, solid)
    if FAR: face(t, .52, 0, TE, CO[1] + .1, TOP - .1, tint=LIME)
    for c, w in PIL:
        for s in (-1, 1):
            y = c + s * .42; y = max(y, .3); lathe(t, [(.26, 0), (.26, .10), (.15, .18), (.13, .30), (.22, .44), (.10, .52)] if not FAR else [(.24, 0), (.14, .54)], (.43, y, TOP - .02), 'stone', L(9, 4), LIME); ball(t, (.43, y, TOP + .74), (.27, .27, .27), 'stone', L(12, 5), L(8, 3), mul(LIME, .72))
def roof(m):
    """Low tile roof behind the balustrade, plain walls at the back, one chimney."""
    P_, _, Q = LINE['f']; E = lambda o: [tuple(p + q * o) for p, q in zip(P_, Q)]; a, b = E(-1.), E(-5.5); n = len(a); z0, z1 = CO[1] + .02, 32.0; m.add([(*p, z0) for p in a] + [(*p, z1) for p in b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'matt', tint=TILE)
    plate(m, [*b, *BACK[1:-1]], z1, 'matt', mul(TILE, .9))
    for p, q in zip(BACK, BACK[1:]): on(m, p, q, lambda t, k: pane(t, rect(k / 2, k, FOOT, z1), [], 0, 'plain', mul(GREEN, .95)))
    def f(t): c = 35.2; bar(t, -1.3, -.4, c - .5, c + .5, CO[1], 32.55, tint=mul(LIME, .7), back=True); bar(t, -1.42, -.28, c - .62, c + .62, 32.55, 32.72, tint=mul(LIME, .5), back=True); bar(t, -1.2, -.5, c - .40, c + .40, 32.72, 33.0, tint=mul(LIME, .45), back=True)
    go(m, f)
def things(m):
    """Two flags over the balcony in the middle of the curve, coolers on the sills, two plaques."""
    if FAR: return
    def f(t):
        for y, lean, sets in ((19.0, -.25, [((.42, .012, .015), .25), ((.74, .44, .025), .5), ((.42, .012, .015), .25)]), (19.95, .2, [((.010, .030, .20), 1.)])):
            a, b = np.array((1.02, y, 23.6)), np.array((1.95, y + lean, 28.3)); tube(t, [tuple(a), tuple(b)], .028, 'paint', 6, True, (.70, .70, .68)); ball(t, tuple(b), (.05, .05, .05), 'paint', 8, 5, (.55, .42, .14)); u = np.linspace(0, 1, 8); k = 1 if lean < 0 else .72; hang = lambda p, q: tuple(b + (a - b) * (.02 + .24 * p) + np.array((.06 * math.sin(8 * q + 3 * p) * q + .10 * q, k * 1.35 * q + .05 * p, -(.55 if k == 1 else .95) * q * (1.1 - .3 * p) - .05 * math.sin(6 * q))))
            p0 = 0.
            for col, h in sets:
                p1 = p0 + h; v = [hang(p, q) for p in (p0, p1) for q in u]; F = [[i, 8 + i, 9 + i, i + 1] for i in range(7)]; t.add(v, F, 'matt', True, col); t.add([(o - .02, y_, z) for o, y_, z in v], [g[::-1] for g in F], 'matt', True, mul(col, .85)); p0 = p1
        for c, w, h in ((24.3, .85, .62), (30.95, .62, .40), (36.5, .62, .40)):
            z = SILL + .02; bar(t, -.05, .34, c - w / 2, c + w / 2, z, z + h, 'paint', (.60, .60, .57), True, .02); h > .5 and t.add([(.343, c - .12 + .24 * math.cos(a), z + .31 + .24 * math.sin(a)) for a in np.arange(12) * PI / 6], [list(range(12))], 'paint', tint=(.09, .09, .09)); h < .5 and [bar(t, .33, .345, c - w / 2 + .05, c + w / 2 - .05, z + .06 + .07 * j, z + .09 + .07 * j, 'paint', (.25, .25, .24)) for j in range(5)]
        bar(t, .0, .02, 33.0, 34.35, 18.25, 18.85, tint=(.70, .69, .66), b=.004); bar(t, .20, .215, 26.93, 27.37, 19.35, 19.85, tint=(.70, .69, .66)); [bar(t, .02, .022, 33.15, 34.2, z, z + .025, 'paint', (.22, .22, .21)) for z in (18.42, 18.52, 18.62, 18.72)]
    go(m, f)
def stains(m):
    def f(t):
        runs(t, .010, 0, TE, MID[0] - .1, .9); runs(t, .012, 0, TE, CO[0] - .1, 1.1); runs(t, .108, 0, 42., PL, .9); runs(t, .008, 0, 42., 17.95, .55); runs(t, .54, 0, TE, TOP - .15, .6)
        for c in LOW: runs(t, .115, c - HALF, c + HALF, SILL - .14, .75)
        for c, w in PIL: runs(t, .208, c - w / 2, c + w / 2, 22.2, 1.8); runs(t, .125, c - w / 2 + .1, c + w / 2 - .1, 28.8, 1.6)
    go(m, f)

PARTS = dict(wall=[wall, plinth], lower=[lower, doors], upper=[upper], pilasters=[pilasters], crown=[bands], roof=[roof], things=[things], runs=[stains]); FARPARTS = dict(far=[wall, plinth, lower, doors, upper, pilasters, bands, roof]); BRANDS = {}
CAMS = dict(front=((28., 26., 17.), (-6., 20., 22.5), 24), close=((7., 17., 17.), (-1., 21., 20.), 22), gate=((9., 44., 17.4), (-10., 34., 21.), 22), south=((3., -14., 16.7), (-7., 8., 23.), 24))
PHOTOS = dict(photo=(42.9321, 28.4636, 17.0538, -.6403, .096, .0317, 1264.3814, 1618, 1173), photo2=(51.7427, 17.3816, 17.0413, .0525, .2395, .0041, 1869.15, 1920, 1280)); BLOCKS = [(-40, 0., 47., 74., 14, 37., (.60, .55, .36)), (-34, -17.2, 44., 60., 14, 35., (.55, .54, .50)), (-26, 0., -46., -9.2, 14, 42., (.55, .34, .31))]
EYES = ((6., 17., 17.), (28., 26., 17.), (20., 5., 17.), (9., 44., 17.4), (2., 34., 17.4), (45., 25., 30.), (30., 60., 17.8))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(10., 40., 16.2, 31.5))
