# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palacete Nunes Correia, Avenida da Liberdade 14 to 26, the long red and white palace on the corner of Largo da Anunciada, as in 2022. Measures, sources, guesses: no26.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no26.py -- --shot photo,front,close        no26.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 49.9 - o), y = -15.7 - s (southwards, to the right seen from the avenue; y = 0 is the corner), z up. The side front runs from o -21.9 to the corner."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no26', 'east', -15.7, 49.9); iron('heritage')
E, FOOT, SA = 41.9, 5.9, (-21.9, 1.6); N = math.hypot(*SA); C = [2.18 + 3.715 * k for k in range(11)]; SC = [N * (k + .5) / 6 for k in range(6)]; RED, ST, SLATE, BROWN, IR = (.42, .080, .062), (.55, .535, .485), (.105, .105, .112), (.045, .026, .018), (.02, .024, .023)
# stretches of the two fronts: from, to, stone (stands F out) or red plaster
SEC = [(0, 4.6, 1), (4.6, 14.75, 0), (14.75, 26.85, 1), (26.85, 36.95, 0), (36.95, 41.2, 1), (41.2, E, 0)]; SSEC = [(0, N / 6, 1), (N / 6, 5 * N / 6, 0), (5 * N / 6, N, 1)]; F = .11
KIND = 'GRRRMDMRRRG'; SKIND = 'SRRRRS'      # per bay: gate, red, middle, middle with the door, stone without a gate
BELT, FL1, FL2, CO1, CO2, BAL = 11.80, 11.86, 16.48, 20.85, 25.10, 25.50; W = 1.24
WINS = dict(g=(1.3, 8.35, 10.45), a=(W, FL1 + .06, 15.25), b=(W, 17.75, 20.10), b2=(W, FL2 + .04, 20.10), c=(W, 22.78, 24.45))
RUST = weather(26, RED, (.50, .155, .125), (.22, .085, .07), 11.8, [CO1, CO2])
def fronts(m, f): f(m, E, SEC, C, KIND, 0); on(m, SA, (0, 0), lambda t, n: f(t, N, SSEC, SC, SKIND, 1))
def of(y, sec): return next((F * k for a, b, k in sec if a <= y <= b), 0)
def holes(k): return [WINS['b2' if k != 'R' else 'b'], WINS['a'], WINS['c']] + ([WINS['g']] if k in 'RMS' else [])
def gate(k): return (2.3, 10.05, .62) if k == 'G' else (1.6, 9.75, .72)      # width, spring, rise
def walls(m):
    def f(t, L_, sec, cs, ks, side_):
        for a, b, st in sec:
            o = F * st; bays = [(c, k) for c, k in zip(cs, ks) if a < c < b]; H_ = [rect(c, w, z0, z1) for c, k in bays for w, z0, z1 in holes(k)]; G = [segment(c, gate(k)[0], 7.02, gate(k)[1], gate(k)[2]) for c, k in bays if k in 'GD']
            up, lo = [h for h in H_ if h[0][1] > 11], [h for h in H_ if h[0][1] < 11] + G
            pane(t, [(a, FOOT), (b, FOOT), (b, BELT), (a, BELT)], [] if FAR else lo, o, 'stone', mul(ST, .93)); q = Mesh(); pane(q, [(a, BELT), (b, BELT), (b, BAL), (a, BAL)], [] if FAR else up, o, 'stone' if st else 'plain', ST if st else RED); st or wear(q, RED, RUST, .95); t.join(q)
            if st: [t.add([(0, y, FOOT), (F, y, FOOT), (F, y, BAL), (0, y, BAL)], [[0, 1, 2, 3][::e]], 'stone', tint=ST) for y, e in ((a, 1), (b, -1))]
            if FAR: continue
            if st: gaps = [(h[2][0] - .3, h[0][0] + .3, h[0][1] - .2, h[1][1] + 1.1) for h in up]; grooves(t, o, a, b, np.arange(12.4, 20.8, .62), gaps, ST, .010, 0, .80); grooves(t, o, a, b, np.arange(22.5, 25, .62), gaps, ST, .010, 0, .80)
            grooves(t, o, a, b, np.arange(8., 11.6, .62), [(h[2][0] - .26, h[0][0] + .26, 6, 11.) for h in lo] + [(c - 1.55, c + 1.55, 6, 11.1) for c, k in bays if k in 'GD'], ST, .012, 2.1, .70)
            bar(t, o, o + .07, a, b, FOOT, 7.62, tint=mul(ST, .80), b=.012) if not G else [bar(t, o, o + .07, p, q, FOOT, 7.62, tint=mul(ST, .80), b=.012) for p, q in ((a, bays[[k in 'GD' for _, k in bays].index(True)][0] - gate(next(k for _, k in bays if k in 'GD'))[0] / 2 - .28), (next(c for c, k in bays if k in 'GD') + gate(next(k for _, k in bays if k in 'GD'))[0] / 2 + .28, b))]
            if st and len(bays) == 3:      # flat pilasters with carved heads between the three middle bays
                for y in (a + .32, (cs[4] + cs[5]) / 2, (cs[5] + cs[6]) / 2, b - .32):
                    bar(t, o, o + .07, y - .27, y + .27, 12.2, CO1 - .02, tint=ST, b=.012); bar(t, o, o + .13, y - .34, y + .34, 20.62, CO1, tint=ST, b=.015); console(t, y, .40, 19.75, 20.62, o + .05, o + .26, mul(ST, .9)); ball(t, (o + .22, y, 20.1), (.10, .13, .17), 'stone', 7, 5, mul(ST, .85)); bar(t, o, o + .06, y - .27, y + .27, 22.2, 25., tint=ST, b=.012)
    fronts(m, f)
    pane_ = [(0, FOOT), (-14, FOOT), (-14, 31.1), (-6.5, 32.1), (-1.3, 29.85), (-.9, BAL), (0, BAL)]; m.add([(o - .2, E, z) for o, z in pane_], [list(range(len(pane_)))[::-1]], 'plain', tint=(.62, .60, .55))      # end wall over the lower neighbour
def frames(m):
    def f(t, L_, sec, cs, ks, side_):
        for c, k in zip(cs, ks):
            o = of(c, sec)
            for i, (w, z0, z1) in enumerate(holes(k)):
                g = .24 if i < 3 else .20; q = rect(c, w, z0, z1); r = rect(c, w + 2 * g, z0 - (.16 if z0 > 17 and i != 0 or i == 3 or (i == 0 and k == 'R') else 0), z1 + g)
                if FAR: pane(t, r, [], o + .03, 'stone', ST); pane(t, q, [], o + .05, 'glass'); face(t, o + .06, c - .06, c + .06, z0, z1, 'paint', WHITE); face(t, o + .06, c - w / 2, c + w / 2, z0 + (z1 - z0) * .72, z0 + (z1 - z0) * .72 + .1, 'paint', WHITE); continue
                slab(t, r, [q], o - .02, o + .05, 'stone', mul(ST, RND.uniform(.92, 1.)), back=False); hole(t, q, o + .05, o - .24, tint=ST); shut(t, c, w, z0, z1, o - .24, WHITE, z1 - (z1 - z0) * .26, (.5,) if i in (0, 1) else ())
                if i == 3:      # bars before the ground-floor windows, a closed foot
                    [tube(t, [(o - .06, y, z0), (o - .06, y, z1)], .013, 'paint', 4, tint=IR) for y in np.linspace(c - w / 2, c + w / 2, 9)[1:-1]]; [bar(t, o - .08, o - .04, c - w / 2, c + w / 2, z, z + .03, 'paint', IR) for z in (z0 + .72, z0 + 1.4, z1 - .25)]; face(t, o - .05, c - w / 2, c + w / 2, z0, z0 + .72, 'paint', mul(IR, .9))
            if k == 'R': pedimented(t, c, o)
            else: arched(t, c, o)
            if k in 'GD': gates(t, c, o, k)
    fronts(m, f)
def pedimented(t, c, o):
    """Red bays, first floor: ears, bent gable with a rose, a small bust on top."""
    s = lambda q: [(o + a, y, z) for a, y, z in q]; p = Mesh(); z = 15.52; a = .98
    top = [(c - a, z)] + [(c + a * u, z + .12 + .56 * math.cos(u * PI / 2) ** .75) for u in np.linspace(-.72, .72, L(9, 3))] + [(c + a, z)]
    if FAR: pane(t, top, [], o + .16, 'stone', mul(ST, .9)); face(t, o + .17, c - .16, c + .16, 16.2, 16.95, tint=ST); return
    pane(p, [(c - .80, 15.42), (c + .80, 15.42), (c + .80, z + .12), *[(y, v - .10) for y, v in top[-2:0:-1] if abs(y - c) < .8], (c - .80, z + .12)], [], .07, 'stone', mul(ST, .72)); band(p, top, .13, .24, 'stone', ST); band(p, [(y, v - .09) for y, v in top], .07, .15, 'stone', mul(ST, .9))
    [console(p, c + e * .82, .17, 14.75, 15.50, 0, .22, ST, False) for e in (-1, 1)]; ball(p, (.08, c, 15.82), (.06, .17, .17), 'stone', 7, 4, mul(ST, .85)); [tube(p, [(.10, c + .24 * math.cos(q), 15.82 + .24 * math.sin(q)) for q in np.linspace(0, 2 * PI, 9)], .025, 'stone', 3, tint=mul(ST, .9))]
    lathe(p, [(.13, 0), (.13, .07), (.07, .13), (.17, .25), (.19, .36), (.06, .46), (.06, .54), (.095, .60), (.11, .69), (.02, .82)], (.16, c, 16.24), 'stone', 6, mul(ST, .95)); t.join(p) if not o else [t.add(s([v for v in p.v]), p.f, 'stone', tint=ST)]
def arched(t, c, o):
    """Stone bays: carved arch under the second floor's balcony, on two big brackets."""
    A_ = [(c + .86 * math.sin(a), 15.62 + .50 * math.cos(a)) for a in np.linspace(-PI / 2, PI / 2, L(11, 4))]
    if FAR: pane(t, A_, [], o + .08, 'stone', mul(ST, .72)); return
    p = Mesh(); pane(p, A_[::-1], [], .055, 'stone', mul(ST, .66)); band(p, A_, .13, .17, 'stone', ST); bar(p, 0, .14, c - .92, c + .92, 15.50, 15.62, tint=ST, b=.015); ball(p, (.08, c, 15.85), (.08, .12, .15), 'stone', 8, 5, mul(ST, .8)); [tube(p, [(.08, c + e * (.14 + .55 * q), 15.72 + .16 * math.sin(q * 5.5) * (1 - q * .5)) for q in np.linspace(0, 1, 5)], [.045, .045, .04, .03, .02], 'stone', 4, tint=mul(ST, .82)) for e in (-1, 1)]
    [console(p, c + e * .98, .22, 15.35, FL2 - .20, 0, .52, ST, False) for e in (-1, 1)]; bar(p, 0, .24, c - .11, c + .11, 16.0, FL2 - .2, tint=ST, b=.02); p.v = [(a + o, y, z) for a, y, z in p.v]; t.join(p)
def gates(t, c, o, k):
    w, zs, r = gate(k); q = segment(c, w, 7.02, zs, r); g = segment(c, w + .56, 7.02, zs, r + .26)
    if FAR: pane(t, g, [], o + .02, 'stone', ST); pane(t, q, [], o + .04, 'paint', BROWN); return
    pane(t, [*g], [q], o + .06, 'stone', ST); hole(t, g, o + .06, o, tint=ST) if 0 else [t.add([(o + .06, *a), (o + .06, *b), (o, *b), (o, *a)], [[3, 2, 1, 0]], 'stone', tint=ST) for a, b in zip(ccw(g), ccw(g)[1:])]
    hole(t, q, o + .06, o - .45, tint=mul(ST, .9)); bar(t, o + .02, o + .20, c - .16, c + .16, zs + r - .02, zs + r + .52, tint=ST, b=.02); bar(t, o - .45, o + .10, c - w / 2, c + w / 2, FOOT, 7.12, tint=mul(ST, .8)); pane(t, q, [], o - .45, 'paint', BROWN); bar(t, o - .45, o - .39, c - .05, c + .05, 7.12, zs + r - .03, 'paint', BROWN)
    if k == 'G': kit_panel = [(a, b, z0, z1) for a, b in ((c - w / 2 + .12, c - .13), (c + .13, c + w / 2 - .12)) for z0, z1 in ((7.25, 8.0), (8.15, 9.3), (9.42, 10.0))]
    else: kit_panel = [(a, b, 7.25, 9.3) for a, b in ((c - w / 2 + .1, c - .11), (c + .11, c + w / 2 - .1))]; pane(t, segment(c, w - .16, 9.5, zs + .02, r - .1), [], o - .43, 'glass', (.8,) * 3); [tube(t, [(o + .02, c + e * 1.25, 9.55), (o + .30, c + e * 1.25, 9.65), (o + .36, c + e * 1.25, 9.55)], .018, 'paint', 5, tint=IR) for e in (-1, 1)]; [(lathe(t, [(.06, 0), (.12, .34), (.02, .36)], (o + .36, c + e * 1.25, 9.12), 'bulb', 6, (1, 1, 1)), lathe(t, [(.15, .34), (.13, .42), (.03, .52)], (o + .36, c + e * 1.25, 9.12), 'paint', 6, IR)) for e in (-1, 1)]
    from kit import panel as board; [board(t, o - .45, *p, .06, 'paint', mul(BROWN, 1.25)) for p in kit_panel]
def slab_(t, a, b, o0, d, z, cs):
    """Balcony slab with a moulded edge, brackets under it at cs."""
    q = [(o0, a), (o0 + d, a), (o0 + d, b), (o0, b)]; moulding(t, q, [(-.16, z - .24), (-.10, z - .20), (-.09, z - .14), (-.02, z - .11), (0, z - .08), (0, z - .01), (-.02, z)] if not FAR else [(-.1, z - .22), (0, z - .08), (0, z)], tint=ST, caps=False); plate(t, [(o0, a + .02), (o0 + d - .02, a + .02), (o0 + d - .02, b - .02), (o0, b - .02)], z, tint=mul(ST, .85)); plate(t, [(o0, a + .16), (o0 + d - .16, a + .16), (o0 + d - .16, b - .16), (o0, b - .16)], z - .24, tint=mul(ST, .62), down=True); FAR or [console(t, y, .24, z - .85, z - .24, o0, o0 + d * .82, ST, False) for y in cs]
def BALC(cs, ks, sec, L_): 
    """from, to, depth, floor of every balcony."""
    out = [(c - 1.12, c + 1.12, .62, FL2) for c, k in zip(cs, ks) if k != 'R']
    return out + ([(.12, 4.28, .85, FL1), (14.95, 26.65, .85, FL1), (37.15, 41.0, .85, FL1)] if L_ == E else [(.15, N / 6 - .2, .85, FL1), (5 * N / 6 + .2, N - .10, .85, FL1)])
def balconies(m):
    fronts(m, lambda t, L_, sec, cs, ks, s: [slab_(t, a, b, F, d, z, [] if z == FL2 else np.linspace(a + .3, b - .3, max(2, round((b - a) / 1.75) + 1))) for a, b, d, z in BALC(cs, ks, sec, L_)])
def rails(m):
    def f(t, L_, sec, cs, ks, s):
        for a, b, d, z in BALC(cs, ks, sec, L_): p = [(F, a + .05), (F + d - .05, a + .05), (F + d - .05, b - .05), (F, b - .05)]; railing(t, p, z + .02, .92, 1, ST, p[1:3])
        for c, k in zip(cs, ks):
            if k == 'R': railing(t, [(.06, c - W / 2 - .04), (.06, c + W / 2 + .04)], FL1 + .06, .88, 1, (.1, .1, .1))
    fronts(m, f)
def line_(off=0):
    """The house line round both fronts, stone stretches standing out."""
    d = np.array(SA) * -1 / N; e = np.array((d[1], -d[0])); P_ = []
    for a, b, k in SSEC: P_ += [tuple(np.array(SA) + d * y + e * F * k) for y in (a, b)]
    P_ = P_[:-1] + [(F, -F)]      # the corner itself
    for i, (a, b, k) in enumerate(SEC): P_ += [(F * k, y) for y in ((b,) if i == 0 else (a, b))]
    return P_
def ledges(m):
    p = line_() if not FAR else [SA, (0, 0), (0, E)]; add = .1 if FAR else 0; T_ = lambda f: [(r + add, z) for r, z in (f if not FAR else [f[0], f[len(f) // 2], f[-2], f[-1]])]
    moulding(m, p, T_([(0, 11.44), (.05, 11.46), (.05, 11.58), (.10, 11.62), (.15, 11.72), (.15, BELT), (0, BELT + .03)]), tint=ST)
    moulding(m, p, T_([(0, CO1), (.05, CO1 + .02), (.05, CO1 + .30), (.12, CO1 + .36), (.14, CO1 + .52), (.24, CO1 + .60), (.55, CO1 + .66), (.60, CO1 + .72), (.60, CO1 + .84), (.68, CO1 + .95), (.66, CO1 + 1.02), (0, CO1 + 1.10)]), tint=mul(ST, .94))
    moulding(m, p, T_([(0, 22.05), (.04, 22.07), (.04, 22.3), (0, 22.33)]), tint=ST) if not FAR else None
    moulding(m, p, T_([(0, CO2), (.05, CO2 + .02), (.08, CO2 + .12), (.30, CO2 + .20), (.36, CO2 + .26), (.36, CO2 + .36), (0, BAL)]), tint=ST)
def parapet(m):
    """White balustrade before the mansard: solid posts between the windows, balusters over them."""
    def f(t, L_, sec, cs, ks, s):
        d = cs[1] - cs[0]; posts = [.42, *[(a + b) / 2 for a, b in zip(cs, cs[1:])], L_ - .42]; o = F
        bar(t, o - .30, o, 0, L_, BAL, BAL + .20, tint=ST, back=True); bar(t, o - .33, o + .04, 0, L_, 26.32, 26.48, tint=ST, back=True, b=.015)
        for i, y in enumerate(posts): h = .42 if i in (0, len(posts) - 1) else .55; bar(t, o - .29, o - .02, y - h, y + h, BAL + .2, 26.32, tint=mul(ST, .97), back=True)
        for a, b in zip(posts, posts[1:]):
            a += .55; b -= .55
            if FAR: face(t, o - .15, a, b, BAL + .2, 26.32, tint=mul(ST, .55)); continue
            n = max(1, round((b - a) / .40)); [lathe(t, [(.075, 0), (.05, .10), (.105, .28), (.045, .48), (.08, .62)], (o - .15, a + (i + .5) * (b - a) / n, BAL + .2), 'stone', 5, ST) for i in range(n)]
    fronts(m, f)
def roof(m):
    p = [SA, (0, 0), (0, E)]; P0, P1, P2, P3 = (-.75, BAL - .1), (-1.25, 29.75), (-6.5, 32.0), (-13.5, 31.0); q = np.array(p, float); d = np.diff(q, axis=0); d /= np.hypot(*d.T)[:, None]; e = np.c_[d[:, 1], -d[:, 0]]; k = (e[0] + e[1]) / (1 + e[0] @ e[1]); at = lambda i, r: tuple(q[i] + (e[0] if i == 0 else k if i == 1 else e[1]) * r); r = np.random.default_rng(5)
    for i in (0, 1):
        n = L(round(np.hypot(*(q[i + 1] - q[i])) / 1.6), 1); rows = L(9, 1)
        if not FAR: B0, B1 = P0[0] - .03, P1[0] - .03; m.add([(*at(i, B0), P0[1]), (*at(i + 1, B0), P0[1]), (*at(i + 1, B1), P1[1]), (*at(i, B1), P1[1])], [[0, 1, 2, 3]], 'matt', tint=mul(SLATE, .4))      # closed sheet behind the rows: the sky showed through the slits
        for a in range(rows):
            u, v = ([P0[j] + (P1[j] - P0[j]) * g / rows for j in (0, 1)] for g in (a, a + 1)); u[0] += .015 * (not FAR)
            for b in range(n):
                c = mul(SLATE, 1 if FAR else r.uniform(.72, 1.28)); w = lambda g, h: tuple(np.array(at(i, h)) * (1 - g) + np.array(at(i + 1, h)) * g); m.add([(*w(b / n, u[0]), u[1]), (*w((b + 1) / n, u[0]), u[1]), (*w((b + 1) / n, v[0]), v[1]), (*w(b / n, v[0]), v[1])], [[0, 1, 2, 3]], 'matt', tint=c)
        for g, h in ((P1, P2), (P2, P3)): m.add([(*at(i, g[0]), g[1]), (*at(i + 1, g[0]), g[1]), (*at(i + 1, h[0]), h[1]), (*at(i, h[0]), h[1])], [[0, 1, 2, 3]], 'matt', tint=(.20, .19, .185))
        plate(m, [at(i, -.76), at(i, 0), at(i + 1, 0), at(i + 1, -.76)][::-1], BAL + .01, tint=mul(ST, .6))
    moulding(m, [at(0, -1.2), at(1, -1.2), at(2, -1.2)], [(0, 29.62), (.12, 29.66), (.14, 29.80), (0, 29.86)], 'matt', (.07, .07, .075)); far_ = [at(0, x) + (z,) for x, z in ((0, FOOT), (0, BAL), P0, P1, P2, P3, (P3[0], FOOT))]; m.add(far_, [list(range(7))[::-1]], 'plain', tint=(.60, .58, .53))
    b = at(1, P3[0]); m.add([(*b, FOOT), (*at(2, P3[0]), FOOT), (*at(2, P3[0]), 31.), (*b, 31.)], [[0, 1, 2, 3][::-1]], 'plain', tint=(.60, .58, .53)); m.add([(*b, FOOT), (*at(0, P3[0]), FOOT), (*at(0, P3[0]), 31.), (*b, 31.)], [[0, 1, 2, 3]], 'plain', tint=(.60, .58, .53))
    fronts(m, lambda t, L_, sec, cs, ks, s: [dormers(t, c) for c in cs])
def dormers(t, c):
    dormer(t, c, 1.42, BAL + .05, 28.30, .62, 1.6, (.92, 26.45, 27.90), ST, .0, WHITE, 'stone')
    if FAR: pane(t, [(c - .86, 28.28), (c + .86, 28.28), (c, 28.75)], [], -.5, 'stone', ST); plate(t, [(-.62, c - .86), (-.5, c - .86), (-.5, c + .86), (-.62, c + .86)], 28.28, down=True, tint=mul(ST, .7)); return
    a, b = c - .86, c + .86; m_ = [(c - .86, 28.28), (c + .86, 28.28), (c + .86, 28.42), (c + .34, 28.52), (c, 28.80), (c - .34, 28.52), (c - .86, 28.42)]; slab(t, m_, (), -1.35, -.48, 'stone', ST, back=False); [bar(t, -.62, -.55, c + e * .60 - .08, c + e * .60 + .08, 26.3, 28.28, tint=ST) for e in (-1, 1)]
def cresting(m):
    d = [(-1.2 - 21.9, 1.6 + 1.2), (-1.3, 1.3), (-1.3, E)]; railing(m, d, 29.86, .42, 1, SLATE)
def pipes(m):
    if FAR: return
    P_ = (.022, .027, .026)
    def f(t, L_, sec, cs, ks, s):
        for y in ([4.72, 14.62, 26.98, 36.82] if L_ == E else [N / 6 + .12, 5 * N / 6 - .12]):
            tube(t, [(.70, y, 22.05), (.74, y, 21.7), (.62, y, 21.45), (.12, y, 20.95), (.10, y, 20.6), (.10, y, 12.1), (.22, y, 11.9), (.22, y, 11.4), (.10, y, 11.2), (.10, y, 7.1)], .06, 'paint', 7, tint=P_); [bar(t, 0, .17, y - .08, y + .08, z, z + .05, 'paint', P_, True) for z in (8.4, 10.4, 13.2, 15.6, 18., 20.3)]; tube(t, [(.08, y, 21.9), (.08, y, BAL)], .05, 'paint', 6, tint=P_)
    fronts(m, f)
    for y, z in ((5.25, 16.72), (12.1, 16.72), (31.3, 16.72), (28.9, 22.35)): bar(m, .06, .38, y - .40, y + .40, z, z + .58, 'paint', (.60, .59, .55), True, .02); face(m, .384, y - .30, y + .16, z + .07, z + .51, 'paint', (.10, .10, .10))      # the air-conditioning units of the photo
def stains(m):
    def f(t, L_, sec, cs, ks, s):
        for a, b, k in sec: o = F * k + .012; runs(t, o, a, b, CO1, 1.7 if k else 1.2); runs(t, o, a, b, 11.42, 1.9); runs(t, o, a, b, CO2, .8); runs(t, o + .06, a, b, 7.6, .5); runs(t, .615 + F * k, a, b, CO1 + .84, .13)
        for a, b, d, z in BALC(cs, ks, sec, L_): runs(t, F + d + .004, a, b, z - .01, .12); runs(t, F + .012, a, b, z - .3, 1.6)
        for c, k in zip(cs, ks):
            if k == 'R': runs(t, .010, c - .85, c - .55, 17.55, 1.3); runs(t, .010, c + .55, c + .85, 17.55, 1.3)
    fronts(m, f)

PARTS = dict(walls=[walls], windows=[frames], balconies=[balconies], rails=[rails, cresting], ledges=[ledges, parapet], roof=[roof], pipes=[pipes], runs=[stains]); FARPARTS = dict(far=[walls, frames, balconies, rails, cresting, ledges, parapet, roof])
CAMS = dict(front=((46., 20., 8.9), (0, 20.8, 17.5), 24), close=((9., 2., 8.7), (0, 7.5, 13.6), 22), roofs=((40., -26., 40.), (-4., 14., 24.), 30))
PHOTOS = dict(photo=(20.28, -10.27, 8.80, .610, .240, -.010, 2060., 1920, 1440)); BLOCKS = [(-20, -.1, E + .02, E + 33, 6, 29.6, (.66, .60, .42))]
EYES = ((3., 3., 8.6), (3., 21., 8.6), (12., 7., 8.6), (14., -14., 8.8), (15., 34., 8.6), (30., 20., 9.), (45., -30., 42.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, {}, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 41.7, 7.3, 33.), limit=(40000, 7e6))
