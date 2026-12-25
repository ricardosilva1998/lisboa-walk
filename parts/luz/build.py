# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Estádio da Luz without Blender -> floor.glb (light, carries the walking), part.glb (near), data/, place.json.   uv run -q --with numpy --with shapely python parts/luz/build.py      numbers: parts/stadium_kit/NOTES.md"""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent/'stadium_kit'))
from common import *
L = Laser('luz', (-2401.29, 5325.86), (.0398, .9992), 71.43); OSM = {w['id']: w['pts'] for w in json.loads((P/'data/osm.json').read_text())['ways']}
EDGE = L.own(np.array(OSM[71229178][:-1])); EDGE = oval_at(EDGE, np.arange(720)*np.pi/360); EDGE = smooth(EDGE, 40)
RED, DEEP, PALE = (.34, .006, .007), (.16, .005, .006), (.52, .54, .55)
R = Ring(45.5, 66.5, 4.6, 36, EDGE); N = R.N; half = N//2; SEATS = [(.26, .003, .006), (.21, .002, .005), (.31, .004, .008), (.58, .57, .56)]
rim = lambda s: R.edge(s) - 5.2; front = lambda s: rim(s) + 1.
zs = np.arange(0, N, .25); zg_ = level(np.median([L.at(R.pt(zs, R.edge(zs) + k, 0), 'low') for k in (4, 7, 10)], axis=0), 8); zg = lambda s: np.interp(np.mod(s, N), np.r_[zs, N], np.r_[zg_, zg_[:1]])
LOW = [(.8*i, .8*(i + 1), 1. + .375*i) for i in range(22)]; Z0 = LOW[-1][2]; LOW.append((17.6, 19.8, Z0)); MID = [(15.6 + .8*i, 16.4 + .8*i, 11.7 + .42*i) for i in range(5)]; UP0, RISE = 18.6, .405; UP = [(17.7, 18.5, UP0 - .4), (18.5, 19.3, UP0)] + [(19.3 + .8*(i - 2), 20.1 + .8*(i - 2), UP0 + RISE*(i - 1)) for i in range(2, 46)]
top = lambda s: UP0 + (rim(s) - 18.5)/.8*RISE          # height of the last row
low = Tier(R, 'low', LOW, 0); low.free = {22}; mid = Tier(R, 'middle', MID, 11.4); up = Tier(R, 'upper', UP, UP0 - 1.3, rim); up.free = {4}
G = [1.5, 8.2, 9.8, 16.5, 19.5, 26.2, 27.8, 34.5]; ins, outs = [], []          # gates; the mouths stand in the middle between two aisles where the ring allows
aisles = list(range(N)); upper = aisles
for s in G: a, b = gate(R, low, up, s, 4, front, zg, Z0); ins.append(a); outs.append(b)
for s in np.arange(N) + .5:
    if min(abs((s - g + half) % N - half) for g in G) > .75: vomitory(up, s, 4)
outs.append(tunnel(R, low, half, front, zg, RED)); cuts = [c[:2] for t in (low, up) for c in t.cuts if c[4]]
STEP = [k + .5 for k in (2, 15, 20, 33)]          # four short flights from the grass into the lower tier
fine, coarse = R.grid(4, *[c[:2] for t in (low, up) for c in t.cuts], *ins, *outs), R.grid(1, [k + .5 for k in range(N) if k % 18 in (4, 5, 6, 7, 10, 11, 12, 13)], *cuts); wide = R.grid(3, *ins, *outs)
def bowl():
    for t, c in ((low, SEATS[0]), (mid, SEATS[1]), (up, SEATS[0])):
        t.form('n', fine, lambda i: c); t.form('f', coarse if t is not mid else R.grid(1), lambda i: c)
    for t in (low, mid): t.aisles(aisles)
    up.aisles(aisles); a = [(s, R.frame(s)) for s in STEP]
    for s, f in a: f.floor('fn', -.7, .7, steps(-1.2, 0, .1, 1., .34), CONC); [f.side('n', g*.7, g, [(-1.2, 0), (0, 0)], [(-1.2, .35), (0, 1.)], CONC, solid=False) for g in (-1, 1)]
    gaps = [f.span(-.75, .75, 0) for _, f in a] + [low.cuts[-1][:2] if low.cuts else (0, 0)]; g = R.grid(6, *gaps); shut = R.inside(g, gaps); q = R.pt(g, .05, 0); add('n', 'paint', R.sweep(g, [(-.06, 0), (-.06, 1.12), (.06, 1.12), (.06, .9)], ~shut), RED)
    for i in np.flatnonzero(~shut): wall(q[i], q[i + 1], -.5, 1.9)
    # walkway behind the lower tier: back wall, open at the gates
    k = R.inside(wide, ins); T = R.sweep(wide, [(19.8, Z0 - .1), (19.8, 11.4)], ~k); add('fn', 'concrete', T, (.30, .29, .28)); add('n', 'concrete', R.sweep(wide, [(19.8, Z0 + 2.4), (19.8, 11.4)], k), (.30, .29, .28)); q = R.pt(wide, 19.8, 0); [wall(q[i], q[i + 1], Z0 - .5, 11.4) for i in np.flatnonzero(~k)]
    # the fronts of the balconies: bands without any word, boxes behind glass
    band = [([(19.8, 11.2), (15.4, 11.2), (15.4, 12.35), (15.55, 12.35), (15.55, 11.7)], RED), ([(21.2, 15.), (19.4, 15.), (19.4, 16.1), (19.55, 16.1), (19.55, 15.2)], RED), ([(23., 19.66), (17.5, 17.2), (17.5, 19.1), (17.66, 19.1), (17.66, 18.2)], RED)]
    for g, l in ((fine, 'n'), (coarse, 'f')):
        for p, c in band: add(l, 'concrete', R.sweep(g, p[:2]), (.22, .13, .12)); add(l, 'paint', R.sweep(g, p[1:] if l == 'n' else p[1:4]), c)
        add(l, 'concrete', R.sweep(g, [(26., 21.), (23., 19.66)], ~R.inside(g, [c[:2] for c in up.cuts])), (.22, .13, .12)); add(l, 'dark', R.sweep(g, [(19.6, 13.38), (19.6, 15.)]), (.05, .03, .03)); add(l, 'dark', R.sweep(g, [(19.55, 15.2), (21.2, 15.2), (21.2, 18.9)]), (.045, .04, .04))
    add('n', 'paint', R.sweep(fine, [(15.38, 11.75), (15.38, 11.95)]), WHITE); add('n', 'paint', R.sweep(fine, [(17.48, 18.4), (17.48, 18.6)]), WHITE); q = R.pt(coarse, 17.6, 0); walls(q, 17, 20.2); v = R.grid(2)
    add('n', 'metal', np.concatenate([box(R.pt(s, 19.62, 0), R.out(s), .12, .16, 13.4, 15.) for s in np.arange(0, N, .25)] + [box(R.pt(s, 21.1, 0), R.out(s), .12, .1, 15.2, 18.4) for s in np.arange(0, N, .25)]), GREY)
    # rails: front of the upper tier and before the level row
    for d, z in ((17.58, 19.55), (up.rows[4][0] + .06, up.rows[4][2] + .95)): add('n', 'metal', R.sweep(v, [(d, z), (d, z + .06), (d + .05, z + .06), (d + .05, z), (d, z)]), PALE)
far_ = lambda s, l: min(abs((s - (a + b)/2 + half) % N - half) - (b - a)/2 for a, b in l)          # ring steps to the nearest of these ranges
BLOCKS = [(c - w, c + w) for c, w in ((5., .5), (13., .5), (23., .5), (31., .5), (3.25, .25), (11.25, .25), (14.75, .25), (21.25, .25), (24.75, .25), (32.75, .25)) if far_(c, outs) > w + .05]
def blocks():          # closed concrete blocks between the glass bays, with louvres and small windows on brackets (photos 42, 47, 73)
    for a, b in BLOCKS:
        n = round((b - a)/.5); big = n > 1; edge_ = [np.r_[R.pt(v, front(v) + 1.55, 0)[:2]] for v in np.linspace(a, b, n + 1)]; foot = [R.pt(a, front(a) - .1, 0), *edge_, R.pt(b, front(b) - .1, 0)]; walls(foot, -3, 17)
        for i in range(n):
            s = a + .25 + .5*i; p, q = (R.pt(v, front(v), 0)[:2] for v in (s - .25, s + .25)); t = (q - p)/np.hypot(*(q - p)); u = np.array([t[1], -t[0]]); w = float(np.hypot(*(q - p))) + .25; c = (p + q)/2; z = float(zg(s)); tone = (.37, .355, .325); f = c + u*1.6
            add('n', 'concrete', box(c + u*.75, t, w, 1.7, z - 1, 14.2 if big else 12.6), tone); add('n', 'concrete', box(c + u*.55, t, w*.72, 1.5, 14.2 if big else 12.6, 16.3 if big else 14.), (.34, .33, .30))
            for v in np.arange(z + 1.4, 14., 2.4): add('n', 'concrete', box(f + u*.005, t, w - .1, .02, v, v + .035), (.20, .19, .175))          # joints of the shuttering
            if i == 0: slats(f, t, 3.6, z + 3.4, z + 8.4, (.20, .21, .22)); add('n', 'metal', box(f + u*.03, t, 3.6, .07, z - .2, z + 2.7), (.16, .17, .18))
            else:
                for x, h in ((-2.6, z + 5.2), (1.6, z + 7.4), (-1.2, z + 9.)): k = f + t*x + u*.55; add('n', 'concrete', box(k, t, 2.1, 1.2, h, h + 1.3), (.40, .385, .355)); add('n', 'pane', box(k + u*.6, t, 1.7, .04, h + .22, h + 1.08), (.05, .06, .068)); add('n', 'metal', box(k + u*.62, t, .07, .05, h + .22, h + 1.08), (.2, .2, .2))
                slats(f, t, 2.4, z + .2, z + 2.8, (.20, .21, .22))
            add('n', 'lamp', np.concatenate([box(f + t*x + u*.12, t, .3, .2, z + 3., z + 3.12) for x in (-w*.33, w*.33)]), (1., .9, .7))
def shell_out():          # rim, underside of the upper tier, front, posts
    for g, l in ((R.grid(4, *HEADS), 'n'), (R.grid(1), 'f')):
        t = top(g); r = rim(g); free = ~R.inside(g, HEADS); add(l, 'paint', R.sweep(g, [(r, t - .8), (r, t + 1.5), (r + .3, t + 1.5), (r + .3, t - 1.5)] + [(r - .1, t - 1.5), (r - .1, t - .5)]*(l == 'n')), (.72, .72, .70))          # near: closed below, the rows end behind it
        if l == 'f': add(l, 'concrete', R.sweep(g, [(r + .3, t - 1.5), (24., UP0 + (24 - 18.5)/.8*RISE - 1.6)]), (.40, .39, .36))
        else:          # the rows seen from below
            for (d0, d1, h), (_, _, h1) in zip(up.rows, up.rows[1:] + [(0, 0, up.rows[-1][2] + RISE)]):
                if d0 < 23.2: continue
                a, b = np.minimum(d0, r + .1), np.minimum(d1, r + .1); add('n', 'concrete', R.sweep(g, [(b, h1 - .6), (b, h - .6)], (a[:-1] < b[:-1] - .05) & (free | (d0 > 28.5))), (.46, .45, .42)); add('n', 'concrete', R.sweep(g, [(b, h - .6), (a, h - .6)], (a[:-1] < b[:-1] - .05) & (free | (d0 > 28.5))), (.34, .33, .305))
        f = front(g); z = zg(g); k = R.inside(g, outs); 
    g = R.grid(4); q = R.pt(g, rim(g), 0); t = top(g); [wall(q[i], q[i + 1], t[i] - 1, t[i] + 1.8) for i in range(len(g) - 1)]
    teeth = np.arange(0, N, .1); r, t = rim(teeth), top(teeth); add('n', 'dark', np.concatenate([box(R.pt(s, a + .15, 0), R.out(s), .34, .28, b + .35, b + 1.52) for s, a, b in zip(teeth, r, t)]), (.16, .16, .16))
    for g, l in ((wide, 'n'), (R.grid(1), 'f')):
        f, z, k = front(g), zg(g), R.inside(g, outs) if l == 'n' else np.zeros(len(g) - 1, bool); o = f + .35
        if l == 'n':
            add(l, 'concrete', R.sweep(g, [(f, z + 3.3), (f, z - 1)], ~k), (.30, .29, .27)); add(l, 'concrete', R.sweep(g, [(o, z + 3.9), (o, z + 3.), (f, z + 3.)]), (.42, .41, .38)); add(l, 'concrete', R.sweep(g, [(f, z + 3.9), (o, z + 3.9)]), (.42, .41, .38));  add(l, 'paint', R.sweep(g, [(o - .05, z + 8.5), (o - .05, z + 7.6), (f - .1, z + 7.6)]), RED); add(l, 'concrete', R.sweep(g, [(o, 17.4), (o, z + 8.45), (o - .07, z + 8.45)]), (.33, .32, .30))
        else: add(l, 'concrete', R.sweep(g, [(f, 17.4), (f, z + 8.)]), (.33, .32, .30)); add(l, 'glass', R.sweep(g, [(f, z + 8.), (f, z + 3.4)]), (.05, .06, .065)); add(l, 'concrete', R.sweep(g, [(f, z + 3.4), (f, z - 1)]), (.30, .29, .27))
    for g, l in ((R.grid(4, *PITS, *[c[:2] for c in up.cuts]), 'n'), (R.grid(1, *PITS, *cuts), 'f')):          # closes the slot under the last rows, open where the ways up go through
        add(l, 'concrete', R.sweep(g, [(24., UP0 + (24 - 18.5)/.8*RISE - 1.), (24., 19.7)], ~R.inside(g, [c[:2] for c in up.cuts])), GREY); add(l, 'concrete', R.sweep(g, [(24., 19.7), (24., 17.)]), GREY); add(l, 'concrete', R.sweep(g, [(24., 17.), (front(g) - .3, 17.)], ~R.inside(g, PITS)), GREY)
    g = wide; k = R.inside(g, outs); q = R.pt(g, front(g), 0); z = zg(g); [wall(q[i], q[i + 1], z[i] - 1.5, 17) for i in np.flatnonzero(~k)]
    for s in G:          # the way up breaks through the undersides of the rows: walls from its box to the rows, or one sees the sky beside it from the street
        v = R.frame(s); d1 = up.rows[10][0]; hz = lambda d: up.rows[10][2] + (d - d1)/.8*RISE - .12
        for g_ in (-1, 1): v.side('n', g_*1.58, g_, [(d1 + .1, 19.6), (28.9, 19.6)], [(d1 + .1, hz(d1)), (28.9, hz(28.9))], GREY, solid=False)
        v.cross('n', 28.9, 1, -1.58, 1.58, 21.3, hz(28.9), GREY, solid=False)
    T, C, B = [], [], []
    for s in np.arange(0, N, .5):
        u = R.out(s); f, r, t, z = float(front(s)), float(rim(s)), float(top(s)), float(zg(s)); x = R.pt(s, f + .3, 0)[:2]; h = float(roof_z(x)) - .3; T.append(tube([R.pt(s, f + .3, 16.8), R.pt(s, f + .3, h)], .27, 8))          # upright, on a stub of concrete (photos 42, 47, 99)
        lo = 24. + 4; bz = lambda d: UP0 + (d - 18.5)/.8*RISE - .75; e = [R.pt(s, d, bz(d) - .45) for d in (lo, r + .2)]; T.append(tube(e, .42, 4)); C.append(box(R.pt(s, f + .25, 0), u, .7, .6, z - 1 if min(abs((s - (a + b)/2 + half) % N - half) for a, b in outs) > .2 else z + 3.9, 17.4))
    canopy = R.grid(4); f, z = front(canopy), zg(canopy); add('n', 'metal', R.sweep(canopy, [(f + .3, z + 3.62), (f + 2.1, z + 3.5), (f + 2.1, z + 3.32), (f + .3, z + 3.32)], ~R.inside(canopy, BLOCKS)), (.10, .105, .11)); M, D, V, H_ = [], [], [], []; pick = np.random.default_rng(8)
    for b, s in enumerate(np.arange(0, N, .5) + .25):          # one bay between two posts: glass with bars, doors below, grey sheets above (photos 42, 73, 99)
        p, q = (R.pt(s + e, front(s + e), 0)[:2] for e in (-.12, .12)); w = float(np.hypot(*(q - p)))/.24*.5 - .85; t_ = (q - p)/np.hypot(*(q - p)); u = np.array([t_[1], -t_[0]]); z = float(zg(s)); c = (p + q)/2          # along the wall, which does not run square to R.out at the corners
        shut = far_(s, BLOCKS) < 0; b % 5 != 2 and not shut and V.append(box(c + u*.5, t_, w - .2, .5, 14.6 + .5*(b % 3 == 0), 17.35))
        if shut: continue
        for i in range(-1, 6):          # panes: some mirror the sky, some have blinds down, most are dark (photos 73, 99)
            for v0, v1 in ((3.85, 5.12), (5.12, 6.42), (6.42, 7.65)): g_ = pick.random(); add('n', 'glass' if g_ < .7 else 'pane', quad(*[np.r_[c + t_*x - u*.1, z + v] for x, v in ((w/5*(i - 2.5), v0), (w/5*(i - 1.5), v0), (w/5*(i - 1.5), v1), (w/5*(i - 2.5), v1))]), np.array((.05, .062, .07))*pick.uniform(.7, 1.6) if g_ < .7 else np.array((.17, .20, .215))*pick.uniform(.7, 1.3))
        add('n', 'concrete', box(c - u*.16, t_, w + .8, .1, z + 3.05, z + 3.95), (.26, .255, .24))          # sill behind the panes: they start level, the wall follows the street
        for x in np.linspace(-w/2, w/2, 6): M.append(box(c + t_*x, t_, .09, .16, z + 3.9, z + 7.6)[:8])
        for v in (z + 5.1, z + 6.4): M.append(box(c, t_, w, .12, v, v + .07))
        if min(abs((s - (p + q)/2 + half) % N - half) for p, q in outs) < .34: continue
        if b % 4 != 3:
            D.append(box(c + u*.02, t_, w - .5, .1, z - .5, z + 2.75)); H_ += [box(c + u*.06, t_, w - .3, .14, z + 2.75, z + 2.9)] + [box(c + u*.06 + t_*x, t_, .1, .14, z - .5, z + 2.75)[:8] for x in np.linspace(-(w - .5)/2, (w - .5)/2, 7)]
        else: D.append(box(c + u*.02, t_, 1.8, .1, z - .5, z + 2.2))
    add('n', 'fine', np.concatenate(M), (.16, .165, .17)); add('n', 'glass', np.concatenate(D), (.05, .06, .068)); add('n', 'metal', np.concatenate(V), (.085, .09, .098)); add('n', 'fine', np.concatenate(H_), (.27, .28, .29))
    add('n', 'metal', np.concatenate(T), RED); add('n', 'concrete', np.concatenate(C), (.38, .37, .34)); S_ = np.arange(0, N, 1.); add('f', 'metal', np.concatenate([tube([R.pt(s, float(front(s)) + .3, 16.8), R.pt(s, float(front(s)) + .3, float(roof_z(R.pt(s, float(front(s)) + .3, 0)[:2])) - .3)], .35, 3) for s in S_]), RED)
HOLE = oval(43., 67., 6., 720); T_ = [0, .06, .14, .24, .36, .5, .65, .82, 1.]; RP, RZ = roof_table(L, EDGE, HOLE, 120, T_)
RZ = smooth(np.minimum(RZ, 42.), 10); RZ[:, 0] = np.maximum(RZ[:, 0] - 1.2, 25.5); RZ[:, -1] = 41.; RZ[:, -2] = np.maximum(RZ[:, -2], 40.5)
def roof_z(p): p = np.asarray(p); i = np.hypot(*(RP.reshape(-1, 2) - p).T); k = np.argsort(i)[:3]; return np.average(RZ.ravel()[k], weights=1/(i[k] + .01))
ARCH = [np.c_[g*65*np.ones(33), np.linspace(-98, 98, 33), 40.5 + 19.5*(1 - np.linspace(-1, 1, 33)**2)] for g in (1, -1)] + [np.c_[np.linspace(-65, 65, 25), g*98.5*np.ones(25), 40.5 + 18.5*(1 - np.linspace(-1, 1, 25)**2)] for g in (1, -1)]          # height: cameras of photos 30 and 43 solved together (springs at 39, rises 20 and 19); the laser's 2 m cells mix arch and roof
def roof():
    n = len(RP); r = np.random.default_rng(3); pale = lambda i: (np.array(PALE) if i < 4 else np.array((.36, .36, .37)))*r.uniform(.93, 1.05, (n, 1)); dark = lambda i: (np.array((.42, .43, .44)) if i < 4 else np.array((.016, .016, .018)))*r.uniform(.9, 1.08, (n, 1))
    shell(RP[:, :5], RZ[:, :5], 'n', 'lattice', lambda i: np.array((.9, .93, .95))*r.uniform(.95, 1.04, (n, 1))); shell(RP[:, 4:], RZ[:, 4:], 'n', 'roof', lambda i: pale(i + 4)); shell(RP[:, 4:], RZ[:, 4:], 'n', 'roof', lambda i: dark(i + 4), False, .25);          # inner strip: see-through lattice (photos 39, 69, 138)
    j, k = np.arange(0, n, 3), [0, 2, 4, 6, 8]; shell(RP[j][:, k], RZ[j][:, k], 'f', 'roof', lambda i: PALE if i < 2 else (.40, .40, .41)); shell(RP[j][:, k], RZ[j][:, k], 'f', 'roof', lambda i: (.36, .36, .37) if i < 2 else (.016, .016, .018), False, .6)
    q = lambda i, z=0: np.r_[np.c_[RP[:, i], RZ[:, i] - z], [np.r_[RP[0, i], RZ[0, i] - z]]]
    for i, a, b, c in ((0, -.35, 1., RED), (8, .3, -.9, RED)):
        e, f = q(i, a if i == 0 else a), q(i, b if i == 0 else -b); T = quad(e[:-1], e[1:], f[1:], f[:-1]); add('fn', 'metal', np.concatenate([T, T[:, ::-1]]), c)
    M = []; C = []
    for a in range(0, n, 2):          # girders outward, deepest in the middle
        l = np.c_[RP[a], RZ[a] - .4]; M.append(truss(l, [.7, 1.9, 2.6, 2.6, 1.9, 1.], 12, .2))
    for i, w in ((1, .12), (2, .12), (3, .16), (4, .12), (5, .16), (6, .12), (7, .12)): C.append(tube(q(i, .5), w*.7, 4))
    add('n', 'metal', np.concatenate(M), DEEP); add('n', 'metal', np.concatenate(C), (.30, .30, .31)); ring = q(1, .6); add('n', 'metal', truss(ring, [2.4, 2.4], 240, .24), RED)
    lamps = []
    for a in range(0, n):
        if abs(RP[a, 0, 0]) < 33 or abs(RP[a, 0, 1]) < 48:
            p = np.r_[RP[a, 1], RZ[a, 1] - 3.2]; u = -p[:2]/np.hypot(*p[:2]); t = np.array([-u[1], u[0]]); lamps += [box(p[:2] + t*o, t, .7, .35, p[2] - .3, p[2] + .3) for o in (-1.2, 0, 1.2)]
    add('n', 'lamp', np.concatenate(lamps), (.85, .86, .86))
    for A in ARCH:
        add('n', 'metal', tube(A, .95, 12), RED); add('f', 'metal', tube(A[::4] if len(A) == 33 else A[::3], .95, 4), RED); H = []
        for i in range(3, len(A) - 3, 3):
            a = A[i]; b = [A[min(max(i + o, 0), len(A) - 1)] for o in (-1, 1)]
            for v in b: z = float(roof_z(v[:2])); H.append(tube([a, (v[0]*.6 + a[0]*.4, v[1]*.6 + a[1]*.4, z)], .16, 5)) if z < a[2] - 1 else 0
        add('n', 'metal', np.concatenate(H), RED)
    for x in (-65, 65):
        for y in (-98.3, 98.3): u = np.array((x, y))/np.hypot(x, y); p = np.array((x, y)) - u*.5; b = box(p, u, 4.6, 3.6, -2, 42.4); add('fn', 'concrete', b, (.42, .41, .38)); e = [p + u*a*2.3 + np.array([-u[1], u[0]])*c*1.6 for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; walls(e, 0, 30)
    for x, y in ((-37, 62), (37, -62)): u = -np.array((x, y))/np.hypot(x, y); t = np.array([-u[1], u[0]]); p = np.array((x, y)) - u*4; add('fn', 'dark', box(p, t, 11., .8, 25.5, 32.), DARK); add('n', 'metal', box(p, t, 13., .5, 25., 32.5), RED); board_back(p, u, 6.4, 25.1, 32.4, (.24, .25, .26)); hangers(p, t, 6., 32.5, roof_z, DEEP)          # screens, dark
def tint(s, i, p, r):          # red, a little uneven; white towards the corners of the lower tier (photos 29, 31, 69), no word, no figure
    u = R.out(s); w = np.clip((np.abs(u[:, 0]*u[:, 1]) - .16)*3, 0, .9) if len(p) and p[0, 2] < 9.5 else np.zeros(len(s)); k = r.choice(3, len(s), p=[.6, .25, .15]); return np.where(r.random(len(s)) < w, 3, k)
bowl(); blocks(); shell_out(); roof()
lawn = Polygon(oval(39.5, 61.5, 8, 160)); field(105, 68, lawn, Polygon(oval(45.55, 66.55, 4.6, 288)), ((.027, .110, .008), (.038, .137, .011)), soft=.45)
boards(37.6, 56.6, RED)
for y in (-14, 14): bench((-41.8, y), (0, 1), 13, (.22, .004, .006))
low.chairs(aisles, tint); mid.chairs(aisles, tint); up.chairs(aisles, tint)
# the forecourt (photos 99, 44, 73): slabs along the wall, gutter, pale rough paving with dark bands at the posts, red fields before the players' way
wide_ = .031; post = lambda s: np.abs((s + .25) % .5 - .25) < wide_; plaza = lambda s: np.abs(s - half) < 2.
cuts_ = np.r_[(np.arange(0, N, .5)[:, None] + (-wide_, wide_)).ravel(), (np.arange(half - 2, half + 2, .5)[:, None] + (.157, .173, .327, .343)).ravel()]; joint = lambda s: (np.abs(np.mod(s, .5) - .165) < .008) | (np.abs(np.mod(s, .5) - .335) < .008); bay = lambda s: np.floor(s*2) % 2 == 0
LAY = dict(cuts=cuts_, belts=[.3, .6, .93, 1.06, 1.35, 1.62, 1.66, 1.93, 1.97, 2.25, 2.4, 3.2, 3.32], fields=[
    ('floor_concrete', (.13, .13, .125), lambda s, v: (v > .93) & (v < 1.06)), ('floor_concrete', (.21, .205, .195), lambda s, v: post(s) & (v < 3.2) | (v > 2.25) & (v < 2.4)),
    ('floor_concrete', (.17, .040, .036), lambda s, v: plaza(s) & bay(s) & (v > 1.35) & (v < 2.25) & ~joint(s) & ~((v > 1.62) & (v < 1.66)) & ~((v > 1.93) & (v < 1.97))),
    ('floor_concrete', (.40, .39, .36), lambda s, v: (v < .93) & ((v < .3) | (v > .6))), ('floor_concrete', (.45, .44, .41), lambda s, v: v < .93),
    ('floor_concrete', (.50, .49, .46), lambda s, v: (v > 3.2) & (v < 3.32)), ('floor_asphalt', (.36, .355, .34), lambda s, v: v < 3.2), ('floor_asphalt', (.17, .17, .17), lambda s, v: v > 0)])
E = ground_ring(R, L, lambda s: front(s) - .2, lambda s: R.edge(s) + 13, zg, c=(.34, .335, .32), mat='floor_asphalt', lay=LAY)
for s in np.arange(.75, N, 1.5): lamp_post(R.spot(s, 7.6), R.out(s))
for s, n in ((4.2, 7), (12.2, 6), (15.2, 8), (20.4, 9), (24., 6), (32., 7)):          # barriers in rows with gaps, along the way in
    for i in range(n):
        if i % 4 != 3: a, b = (R.spot(s + (i + e)*.125, 2.8) for e in (.04, .96)); hurdle(a, b)
for s in (half - .9, half + .9, half - 1.3, half + 1.3): [bollard(R.spot(s + e, 2.2)) for e in (-.12, -.04, .04, .12)]
parking(P, R, L, lambda s: 13., Polygon(), [(4., 8.), (11., 14.), (22., 25.)], __name__ == '__main__', free=.3, along={307641575})          # the footpath that runs round the whole ring
border(P, E, L, 'Estádio da Luz', 'addLuz')
if __name__ == '__main__': (P/'data/ways.json').write_text(json.dumps(WAYS)); write(P, L, 'luz', SEATS); print('front row', round(R.length), 'm; rim', top(np.arange(0, N, 3)).round(1), 'ground', zg(np.arange(0, N, 3)).round(1))
