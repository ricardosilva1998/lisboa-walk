# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Estádio de Alvalade without Blender -> floor.glb (light, carries the walking), part.glb (near), data/, place.json.   uv run -q --with numpy --with shapely python parts/alvalade/build.py      numbers: parts/stadium_kit/NOTES.md. State of autumn 2025: ditch filled, all seats green."""
import pathlib, sys
P = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent/'stadium_kit'))
from common import *
L = Laser('alvalade', (-133.97, 5580.92), (.3184, .9479), 71.90); OSM = {w['id']: w['pts'] for w in json.loads((P/'data/osm.json').read_text())['ways']}
EDGE = smooth(oval_at(L.own(np.array(OSM[657418772][:-1])), np.arange(720)*np.pi/360), 40)
GREEN, LIME, GOLD, DEEP, PALE, TILE = (.010, .19, .075), (.11, .33, .035), (.62, .36, .012), (.008, .06, .032), (.60, .59, .54), (.012, .055, .040)
R = Ring(44., 61., 5.5, 36, EDGE); N = R.N; half = N//2; SEATS = [(.010, .155, .070), (.006, .085, .040), (.020, .235, .105), (.05, .30, .16)]
def rim(s): p = R.pt(s, 0, 0); return np.minimum(35. + 8.*np.exp(-(p[..., 1]/36)**2)*(np.abs(p[..., 0]) > 20), R.edge(s) - 7.5)          # never through the outer wall
front = lambda s: R.edge(s) - 6.5; STOREY = 5.9
zs = np.arange(0, N, .25); zg_ = level(np.median([L.at(R.pt(zs, R.edge(zs) + k, 0), 'low') for k in (4, 7, 10)], axis=0), 11); zg = lambda s: np.interp(np.mod(s, N), np.r_[zs, N], np.r_[zg_, zg_[:1]])
LOW = [(.8*i, .8*(i + 1), .8 + .33*i) for i in range(28)]; Z0 = LOW[-1][2]; LOW.append((22.4, 24.6, Z0)); UP0, RISE = 16.3, .45; UP = [(19.6, 20.4, UP0 - .4), (20.4, 21.2, UP0)] + [(21.2 + .8*(i - 2), 22. + .8*(i - 2), UP0 + RISE*(i - 1)) for i in range(2, 30)]
top = lambda s: UP0 + (rim(s) - 20.4)/.8*RISE
low = Tier(R, 'low', LOW, 0); low.free = {28, 9}; up = Tier(R, 'upper', UP, UP0 - 1.3, rim); up.free = {4}
G = [14.5, 16.5, 19.5, 21.5]; ins, outs = [], []; aisles = list(range(N))
for s in G: a, b = gate(R, low, up, s, 4, front, zg, Z0, 28.3, 17., tidy=True); ins.append(a); outs.append(b)
for s in np.arange(N) + .5:
    if min(abs((s - g + half) % N - half) for g in G) > .1: vomitory(up, s, 4)
outs.append(tunnel(R, low, half, front, zg, GREEN))
for s in np.arange(N) + .5: vomitory(low, s, 9, 2.6, c=(.20, .22, .21))
cuts = [c[:2] for t in (low, up) for c in t.cuts if c[4]]; STEP = [k + .5 for k in (2, 15, 20, 33)]
fine, coarse = R.grid(4, *[c[:2] for t in (low, up) for c in t.cuts], *ins, *outs), R.grid(2, *cuts); wide = R.grid(3, *ins, *outs)
def bowl():
    for t in (low, up): t.form('n', fine, lambda i: SEATS[0]); t.form('f', coarse, lambda i: SEATS[0]); t.aisles(aisles)
    a = [(s, R.frame(s)) for s in STEP]
    for s, f in a: f.floor('fn', -.7, .7, steps(-1., 0, .1, .8, .30), CONC); [f.side('n', g*.7, g, [(-1., 0), (0, 0)], [(-1., .3), (0, .8)], CONC, solid=False) for g in (-1, 1)]
    gaps = [f.span(-.75, .75, 0) for _, f in a] + [low.cuts[0][:2]]; g = R.grid(6, *gaps); shut = R.inside(g, gaps); q = R.pt(g, .05, 0); add('n', 'paint', R.sweep(g, [(-.06, 0), (-.06, 1.), (.06, 1.), (.06, .7)], ~shut), DEEP)
    for i in np.flatnonzero(~shut): wall(q[i], q[i + 1], -.5, 1.8)
    k = R.inside(wide, ins); add('fn', 'concrete', R.sweep(wide, [(24.6, Z0 - .1), (24.6, 12.4)], ~k), (.24, .25, .24)); add('n', 'concrete', R.sweep(wide, [(24.6, Z0 + 2.4), (24.6, 12.4)], k), (.24, .25, .24)); q = R.pt(wide, 24.6, 0); [wall(q[i], q[i + 1], Z0 - .5, 12.4) for i in np.flatnonzero(~k)]
    for g, l in ((fine, 'n'), (coarse, 'f')):          # balcony of the boxes, glass behind, front of the upper tier: white bands without any word
        add(l, 'concrete', R.sweep(g, [(24.6, 12.3), (20.6, 12.3)]), (.22, .23, .22)); add(l, 'paint', R.sweep(g, [(20.6, 12.3), (20.6, 13.3), (20.8, 13.3)]), (.55, .56, .54)); add(l, 'dark', R.sweep(g, [(20.8, 12.6), (23., 12.6), (23., 15.75)]), (.035, .045, .042)); add(l, 'concrete', R.sweep(g, [(28., 16.4), (19.5, 15.)]), (.26, .27, .26)); add(l, 'paint', R.sweep(g, [(19.5, 15.), (19.5, 16.75), (19.66, 16.75), (19.66, 15.9)] if l == 'n' else [(19.5, 15.), (19.5, 16.75)]), (.55, .56, .54))
    add('n', 'metal', np.concatenate([box(R.pt(s, 22.95, 0), R.out(s), .12, .1, 12.6, 15.4) for s in np.arange(0, N, .25)]), GREEN); v = R.grid(2); walls(R.pt(coarse, 19.6, 0), 15, 18)
    for d, z in ((19.58, 17.2), (up.rows[4][0] + .06, up.rows[4][2] + .95), (LOW[9][0] + .06, LOW[9][2] + .9)): add('n', 'metal', R.sweep(v, [(d, z), (d, z + .06), (d + .05, z + .06), (d + .05, z), (d, z)]), LIME)
TILES = (.45, .42, .27)          # mean of the mosaic picture
def front_line():
    for g, l in ((R.grid(4), 'n'), (R.grid(1), 'f')): r, t, f, h = rim(g), top(g), front(g), hi(g); add(l, 'dark', R.sweep(g, [(r, t - .8), (r, t + 2.4)]), (.03, .05, .04)); T = R.sweep(g, [(r, t + 2.4), (f, h - .4)]); add(l, 'concrete', np.concatenate([T, T[:, ::-1] - (0, 0, .15)]), (.25, .26, .25))
    g = R.grid(4); q, t = R.pt(g, rim(g), 0), top(g); [wall(q[i], q[i + 1], t[i] - 1, t[i] + 2.4) for i in range(len(g) - 1)]; rng = np.random.default_rng(5)
    for g, l in ((wide, 'n'), (R.grid(1), 'f')):
        f, z, h = front(g), zg(g), hi(g); k = R.inside(g, outs) if l == 'n' else np.zeros(len(g) - 1, bool); o = f + 1.1; m = h - 8.4
        add(l, 'mosaic' if l == 'n' else 'paint', R.sweep(g, [(o + .5, h), (o, h - 4.6)]), (1, 1, 1) if l == 'n' else TILES); add(l, 'concrete', R.sweep(g, [(f, h), (o + .5, h)]), (.4, .4, .38)); add(l, 'concrete', R.sweep(g, [(o, h - 4.6), (f - .2, h - 4.6)]), (.35, .35, .33)); add(l, 'dark', R.sweep(g, [(f - .2, h - 4.6), (f - .2, m + 1.)]), (.05, .075, .065)); add(l, 'paint', R.sweep(g, [(o, m + 1.), (o, m), (f, m)]) if l == 'f' else R.sweep(g, [(f - .2, m + 1.), (o, m + 1.), (o, m), (f, m)][1:]), LIME); add(l, 'concrete', R.sweep(g, [(f - .2, m + 1.), (o, m + 1.)]), GREY)
        if l == 'f': add(l, 'paint', R.sweep(g, [(f, m), (f, z + 5.4)]), (.66, .68, .65))
        add(l, 'paint', R.sweep(g, [(f + .5, z + 5.4), (f + .5, z + 4.6), (f, z + 4.6)]), (.45, .46, .44)); add(l, 'concrete', R.sweep(g, [(f, z + 5.4), (f + .5, z + 5.4)]), GREY); add(l, 'paint', R.sweep(g, [(f, z + 4.6 if l == 'f' else z + 3.4), (f, z - 1)], ~k), TILE)
        if l == 'n': add(l, 'paint', R.sweep(g, [(f, z + 4.6), (f, z + 3.4)]), TILE); add(l, 'paint', R.sweep(g, [(f, z + 3.4), (f, z + 2.9)], R.inside(g, outs[-1:])), TILE)          # closed down to the lintel of the players' way
    g = wide; k = R.inside(g, outs); q, z = R.pt(g, front(g), 0), zg(g); [wall(q[i], q[i + 1], z[i] - 1.5, z[i] + 8) for i in np.flatnonzero(~k)]
    g = R.grid(4); f, h = front(g), hi(g) - 8.4; b = zg(g) + 5.4; two = lambda c: np.tile(c, (2, 1))
    for i in range(6):          # one storey: white panels 3.1 m, parapet of green glass in yellow frames 1.3 m, above it 1 m open into the shade of a walkway, a concrete beam (photos 47, 62)
        a = b + i*STOREY; full = a + STOREY < h - .4; k = full[:-1] & full[1:]; some = (a[:-1] < h[:-1] - .1) | (a[1:] < h[1:] - .1)
        if not some.any(): break
        tone = lambda q: two(np.array((.66, .68, .65))*rng.uniform(.93, 1.04, (q.sum(), 1))); line = lambda v, q: add('n', 'fine', R.sweep(g, [(f + .012, v + .025), (f + .012, v - .025)], q), (.40, .41, .40)); hi_ = np.maximum(h + .3, a)          # up behind the green band: its edge and this one bend at different places
        for q, t_ in ((k, a + 3.1), (some & ~k, hi_)):
            if not q.any(): continue
            add('n', 'paint', R.sweep(g, [(f, t_ - .22), (f, np.minimum(a + .2, t_ - .22))], q), tone(q)); add('n', 'paint', R.sweep(g, [(f, t_), (f, t_ - .22)], q), (.52, .54, .51)); add('n', 'paint', R.sweep(g, [(f, np.minimum(a + .2, t_ - .22)), (f, a)], q), (.55, .565, .53)); line(np.minimum(a + 1.42, t_), q)
        q = some & ~k; [line(np.minimum(a + v, hi_), q) for v in (3.1, 4.6)]
        if not k.any(): continue
        v = a + 3.1; add('n', 'concrete', R.sweep(g, [(f - 1.1, v + .1), (f + .22, v + .1), (f + .22, v - .02), (f, v - .02)], k)[:, ::-1], GREY); add('n', 'dark', R.sweep(g, [(f - 1.1, v + 2.5), (f - 1.1, v + .1)], k), (.045, .06, .05)); add('n', 'concrete', R.sweep(g, [(f, v + 2.4), (f - 1.1, v + 2.4)], k), (.16, .165, .16)); add('n', 'concrete', R.sweep(g, [(f + .1, a + STOREY), (f + .1, v + 2.4), (f, v + 2.4)], k), (.40, .40, .38))
        add('n', 'glass', R.sweep(g, [(f + .1, v + 1.3), (f + .02, v + .1)], k), (.014, .12, .05)); add('n', 'glass', R.sweep(g, [(f + .02, v + .1), (f + .1, v + 1.3)], k), (.012, .07, .035)); [add('n', 'metal', R.sweep(g, [(f + d, v + e + .1), (f + d + .06, v + e + .1), (f + d + .06, v + e), (f + d, v + e)], k)[:, ::-1], GOLD) for d, e in ((.0, .08), (.04, .68), (.08, 1.26))]
        for j in np.flatnonzero(k[:-1] != k[1:]): s_ = g[j + 1]; p_ = R.pt(s_, front(s_) - .5, 0); add('n', 'concrete', box(p_, R.out(s_), 1.3, .3, float(v[j + 1]) - .1, float(a[j + 1]) + STOREY), GREY)
    B, W_, F, M, G_ = [], [], [], [], []
    for s in np.arange(0, N, 1/6):          # windows in the white wall with green frames, panel joints, doors, posts of the band
        f, z, h, u = float(front(s)), float(zg(s)), float(hi(s)), R.out(s); t = np.array([-u[1], u[0]]); m = h - 8.4; c = R.pt(s, f, 0)[:2]
        for k, b0 in enumerate(np.arange(z + 5.4, m - 3.4, STOREY)):          # white band with few windows, over it a glazed green one (photos 47, 31, 62)
            q = round(s*6) % 6
            if q in ((0, 1, 3) if k == 0 else (1, 2, 3)): b, w, e = b0 + (.5 if k == 0 else 1.6), (1.3 if k == 0 else 2.3), (.75 if k == 0 else 1.05); W_.append(box(c + u*.02, t, w, .08, b, b + e)); F.append(np.concatenate([box(c + u*.04, t, w + .2, .1, b - .08, b), box(c + u*.04, t, w + .2, .1, b + e, b + e + .08)]))
            v = b0 + 3.1
            if b0 + STOREY < m - .4: G_ += [box(c + u*.09 + t*x, t, .07, .1, v + .1, v + 1.36)[:8] for x in (-.75, .75)]; F.append(box(c - u*.45, t, .09, .09, v, v + 2.4)[:8]) if q % 3 == 0 else 0
        M += [box(R.pt(s + 1/12, f, 0), t, .05, .05, v, min(v + 3.1, m) if v + STOREY < m - .4 else m)[:8] for v in np.arange(z + 5.4, m - .5, STOREY)]
        if round(s*6) % 3 == 0: B.append(beam(R.pt(s, f - .1, m + 1), R.pt(s, f + 1.1, h - 4.6), .35)); B.append(beam(R.pt(s, f + 1.5, h - .1), np.r_[(q_ := R.pt(s, f + 5.6, 0)[:2]), float(roof_z(q_)) - 1.2], .3))
    add('n', 'glass', np.concatenate(W_), (.035, .05, .055)); add('n', 'fine', np.concatenate(F), LIME); add('n', 'fine', np.concatenate(G_), GOLD); add('n', 'fine', np.concatenate(M), (.42, .43, .42)); add('n', 'metal', np.concatenate(B), GREEN)
    far_ = lambda s: min(abs((s - (a + b)/2 + half) % N - half) - (b - a)/2 for a, b in outs)
    for i, s in enumerate(np.arange(0, N, .5) + .25):          # the base: barred openings between tiled pillars, some steel doors and shutters (photos 47, 62)
        p, q = (R.pt(v, front(v), 0)[:2] for v in (s - .25, s + .25)); l = float(np.hypot(*(q - p))); t = (q - p)/l; u = np.array([t[1], -t[0]]); c = np.r_[R.pt(s, front(s), 0)[:2]] + u*.05; z = float(zg(s))          # c lies on the bulge of the wall
        if far_(s - .25) > .04 and far_(s) > .25: add('n', 'paint', box(p + u*.12, t, 1.1, .34, z - 1, z + 4.6), (.016, .075, .052)); add('n', 'concrete', box(p + u*.14, t, 1.2, .4, z - 1, z + .35), (.24, .24, .23))
        if far_(s) < .22: continue
        k = i % 6; w = l - 1.5; k = 0 if k in (2, 5) and far_(s) < .40 else k          # shutters and doors only clear of a gate
        if k in (0, 1, 3, 4): bars(c, t, w, z + .55, z + 4.2, (.022, .085, .055)); add('n', 'concrete', box(c + u*.1, t, w + .3, .3, z - 1, z + .5), (.26, .26, .25))
        elif k == 2: slats(c - t*1.9, t, w/2 - .3, z + .1, z + 3.4, (.10, .30, .16)); bars(c + t*2., t, w/2 - .3, z + .1, z + 4.2, (.022, .085, .055))
        else:
            for x in (-2.4, -.9, 1.8): add('n', 'metal', np.concatenate([box(c + u*.06 + t*x, t, 1.3, .1, z - .3, z + 2.5)[:8], box(c + u*.12 + t*(x + .4), t, .05, .06, z + .9, z + 1.2)]), (.018, .16, .075))
            bars(c, t, w, z + 3., z + 4.2, (.022, .085, .055))
        add('n', 'lamp', box(c + u*.3, t, 1.2, .2, z + 4.36, z + 4.44), (1., .95, .85))
    for s in (3.6, 6.4, 13.65, 22.6, 31.2):          # drums of green glass in a golden lattice (photos 62, 47); 13.65: at 14 it stood in the door of the gate
        c = R.pt(s, float(front(s)) + .8, 0)[:2]; z, h = float(zg(s)), min(float(zg(s)) + 17, float(hi(s)) - 5); w = np.linspace(0, 2*np.pi, 25); ring = np.c_[np.cos(w), np.sin(w)]*4.6 + c; q = lambda z_: np.c_[ring, np.full(25, z_)]; add('fn', 'glass', quad(q(z - 1)[:-1], q(z - 1)[1:], q(h)[1:], q(h)[:-1]), (.012, .10, .055)); add('fn', 'concrete', flat(Polygon(ring[:-1]), h), GREY); walls(q(0), z - 1, z + 6); T = [tube(np.c_[(ring - c)*1.02 + c, np.full(25, v)], .07, 4) for v in np.arange(z + 1, h + .1, 2.4)]
        for i in range(0, 24, 2): T.append(beam(np.r_[(ring[i] - c)*1.02 + c, z], np.r_[(ring[i] - c)*1.02 + c, h], .12)); T += [beam(np.r_[(ring[i + a_] - c)*1.02 + c, v], np.r_[(ring[i + 2 - a_] - c)*1.02 + c, v + 2.4], .07) for v in np.arange(z + 1, h - 2.4, 4.8) for a_ in (0, 2)]
        add('n', 'metal', np.concatenate(T), GOLD)
HOLE = oval(47., 62., 8., 720); T_ = [0, .07, .16, .26, .36, .5, .66, .83, 1.]; RP, RZ = roof_table(L, EDGE, HOLE, 120, T_); RZ = smooth(inner(RZ, T_, 4), 5); RZ[:, 0] = RZ[:, 1] - .3; RZ[:, -1] = RZ[:, -2] + (RZ[:, -2] - RZ[:, -3])*.6
def roof_z(p): p = np.asarray(p); i = np.hypot(*(RP.reshape(-1, 2) - p).T); k = np.argsort(i)[:3]; return np.average(RZ.ravel()[k], weights=1/(i[k] + .01))
hz_ = np.array([RZ[np.hypot(*(RP[:, -1] - R.pt(v, R.edge(v), 0)[:2]).T).argmin(), -1] for v in zs]); hz_ = smooth(hz_, 6) - 6.5; hi = lambda s: np.interp(np.mod(s, N), np.r_[zs, N], np.r_[hz_, hz_[:1]])          # top of the wall: 6.5 m under the roof's edge
def roof():
    n = len(RP); r = np.random.default_rng(3); x, y = np.abs(RP[:, 1].T); side = (x > 45) & (y < 47) | (y > 58) & (x < 34); tone = r.uniform(.95, 1.04, (n, 1)); grass, clear = np.array((.115, .40, .12)), np.array(PALE)
    shell(RP, RZ, 'n', 'roof', lambda i: np.where((side & (i < 4))[:, None], clear, grass)*tone); shell(RP, RZ, 'n', 'roof', lambda i: np.where((side & (i < 4))[:, None], (.42, .42, .37), (.07, .085, .06))*tone, False, .25)
    j, k = np.arange(0, n, 3), [0, 2, 4, 6, 8]; shell(RP[j][:, k], RZ[j][:, k], 'f', 'roof', lambda i: np.where((side[j] & (i < 2))[:, None], clear, grass)); shell(RP[j][:, k], RZ[j][:, k], 'f', 'roof', lambda i: np.where((side[j] & (i < 2))[:, None], (.36, .36, .32), (.07, .085, .06)), False, .6)
    q = lambda i, z=0: np.r_[np.c_[RP[:, i], RZ[:, i] - z], [np.r_[RP[0, i], RZ[0, i] - z]]]
    for i, a, b, c in ((0, -.5, .9, GOLD), (8, -.25, .8, GREEN)): e, f = q(i, a), q(i, b); T = quad(e[:-1], e[1:], f[1:], f[:-1]); add('fn', 'metal', np.concatenate([T, T[:, ::-1]]), c)
    M, C = [], []
    for a in range(0, n, 2): M.append(truss(np.c_[RP[a], RZ[a] - .4], [2.6, 3.2, 3.4, 3.4, 3.2, 2.8], 14, .18))
    for i in range(1, 8): C.append(tube(q(i, .5), .09, 4))
    C += [truss(q(1, .5), [3.0, 3.0], 240, .2), truss(q(4, .5), [3.0, 3.0], 240, .16), truss(q(7, .5), [2.6, 2.6], 240, .16)]; add('n', 'metal', np.concatenate(M), GREEN); add('n', 'metal', np.concatenate(C), (.30, .27, .03)); lamps = []
    for a in range(0, n):
        if side[a]: p = np.r_[RP[a, 1], RZ[a, 1] - 3.7]; u = -p[:2]/np.hypot(*p[:2]); t = np.array([-u[1], u[0]]); lamps += [box(p[:2] + t*o, t, .7, .35, p[2] - .3, p[2] + .3) for o in (-1.2, 0, 1.2)]
    add('n', 'lamp', np.concatenate(lamps), (.85, .86, .86))
    for g in (-1, 1):
        for k in (-1, 1):          # masts with two legs, crown and cables (photos 52, 47, 62, 44)
            u = np.array((g*60., k*104.)); u /= np.hypot(*u); t = np.array([-u[1], u[0]]); s = R.k[np.hypot(*(R.pt(R.k, R.edge(R.k), 0)[:, :2] - u*107).T).argmin()]; z = float(zg(s)); at = lambda r_, h, o=0: np.r_[u*r_ + t*o, h]; A, E = at(113.5, z - 1), at(127., 62.)
            add('n', 'metal', tube(np.linspace(A, E, 6), np.linspace(1.45, .95, 6), 14), GREEN); add('f', 'metal', tube([A, E], [1.5, 1.], 5), GREEN); posts.append([*A[:2].tolist(), 1.6, z - 1, z + 6]); mid = A + (E - A)*.80
            for o in (-7.5, 7.5): B = at(109.5, z - 1, o); add('n', 'metal', tube([B, mid + (B - mid)*.06], [.75, .5], 10), GREEN); add('f', 'metal', tube([B, mid], .7, 3), GREEN); posts.append([*B[:2].tolist(), .8, z - 1, z + 6]); add('n', 'metal', tube([A + (E - A)*.36, B + (mid - B)*.45], .3, 6), GREEN)
            crown = [box(E[:2], u, 3.2, 2.6, 61.5 + i*1.3, 61.8 + i*1.3) for i in range(3)] + [box(E[:2] + u*a*1.4 + t*b*1.1, u, .25, .25, 61.5, 65.) for a in (-1, 1) for b in (-1, 1)]; add('fn', 'metal', np.concatenate(crown), GREEN)
            K = []
            w = np.arctan2(RP[:, 1, 1], RP[:, 1, 0]); w0 = np.arctan2(u[1], u[0])
            for dw, i in ((-.62, 1), (-.36, 1), (-.12, 1), (.12, 1), (.32, 1), (.52, 1), (-.30, 4), (.30, 4)): a = np.abs(np.angle(np.exp(1j*(w - w0 - dw)))).argmin(); K.append(tube([E + (0, 0, 1.5), np.r_[RP[a, i], RZ[a, i]]], .065, 4))
            for o in (-3., 3.): foot = at(134, z, o); K.append(tube([E + (0, 0, 1.5), foot], .08, 4)); add('n', 'concrete', box(foot, u, 1.6, 1.2, z - 1, z + .8), CONC); posts.append([*foot[:2].tolist(), .9, z - 1, z + 3])
            add('n', 'fine', np.concatenate(K), (.10, .20, .13))          # cables without shadow: it came out as rows of dashes
    for x, y in ((-37, 55), (37, -55)): u = -np.array((x, y))/np.hypot(x, y); t = np.array([-u[1], u[0]]); p = np.array((x, y)) - u*9; add('fn', 'dark', box(p, t, 10., .8, 17., 22.8), DARK); hangers(p, t, 5., 22.8, roof_z, GREEN); board_back(p, u, 5., 17.1, 22.7, (.10, .17, .13)); add('n', 'metal', box(p, t, 10.3, .9, 22.8, 23.05), GREEN)
BUILT = []
def arcade(e, base, on, z):          # ground floor of the shops: tiled pillars, folding doors, shutters, glazed ways in, pale wall with green foot (photos 63, 65); no word, no sign
    j = 0; along = 0.
    for i, (p, q) in enumerate(zip(e[:-1], e[1:])):
        d = q - p; l = float(np.hypot(*d))
        if not on[i] or l < 1.2: continue
        t = d/l; u = np.array([t[1], -t[0]]); zb = float(min(z[i], z[i + 1])); hi_ = float(max(z[i], z[i + 1])); c = (p + q)/2; top_ = float(min(base[i], base[i + 1])) - .05; w = l - .8; room = min(top_ - hi_ - .1, 3.35)
        add('n', 'paint', box(p + u*.25, t, .8, .8, zb - 1, top_), TILE if j % 3 else (.03, .16, .09)); add('n', 'concrete', box(p + u*.25, t, .9, .9, zb - 1, hi_ + .25), (.22, .22, .21)); posts.append([*(p + u*.25).tolist(), .5, zb - 1, zb + 5]); j += 1
        if l < 3 or room < 2.6: continue
        k = (0, 5, 4, 5, 1, 2, 5, 0, 3, 2)[j % 10]; z0 = hi_ + .05; add('n', 'concrete', box(c + u*.12, t, w, .3, z0 + room - .05, top_), (.05, .055, .05)); add('n', 'concrete', box(c + u*.06, t, w, .2, zb - 1, z0 + .02), (.28, .28, .27))
        if k == 0:          # folding doors of green sheet
            n = max(2, int(w/1.1)); add('n', 'metal', np.concatenate([box(c + u*.08 + t*(x + .5 - n/2)*w/n, t, w/n - .05, .1, z0, z0 + room - .1)[:8] for x in range(n)] + [box(c + u*.15, t, w, .04, z0 + v, z0 + v + .06) for v in (1.05, 2.2)]), (.014, .12, .060))
        elif k == 1: slats(c, t, w, z0 + 1.05, z0 + room - .15, (.055, .06, .06), gap=.16); add('n', 'paint', box(c + u*.16, t, w, .3, z0 - .1, z0 + 1.0), (.012, .20, .085))
        elif k == 2:          # glazed way in
            add('n', 'pane', box(c + u*.05, t, w, .06, z0, z0 + room - .1), (.07, .085, .08)); add('n', 'metal', np.concatenate([box(c + u*.12 + t*x, t, .08, .1, z0, z0 + room - .1)[:8] for x in np.linspace(-w/2, w/2, 5)] + [box(c + u*.12, t, w, .1, z0 + v, z0 + v + .08) for v in (0, 2.3, room - .18)]), LIME)
        elif k == 3: bars(c, t, w, z0, z0 + room - .1, (.03, .10, .065))
        elif k == 5:          # shop window closed with printed sheets, a pale strip above, no word (photos 63, 66)
            r = np.random.default_rng(int(j)); z2 = z0 + room - .15; add('n', 'paint', box(c + u*.08, t, w, .1, z0 + .5, z2), (.55, .52, .44)); add('n', 'paint', box(c + u*.32, t, w, .6, z0 - .1, z0 + .5), LIME); add('n', 'lamp', box(c + u*.35, t, w - .3, .2, z2 - .1, z2 - .04), (1., .95, .82)); wall(np.r_[c - t*w/2 + u*.62], np.r_[c + t*w/2 + u*.62], zb - 1, z2)
            add('n', 'print', box(c + u*.5, t, w, .06, z0 + .5, z2 - .55), np.array((1, 1, 1))*r.uniform(.75, 1.)); add('n', 'paint', box(c + u*.52, t, w, .06, z2 - .55, z2), (.60, .59, .54))
            add('n', 'clear', quad(*[np.r_[c + t*g*w/2 + u*.6, h] for g, h in ((-1, z0 + .5), (1, z0 + .5), (1, z2), (-1, z2))]), (.12, .15, .14)); add('n', 'metal', np.concatenate([box(c + u*.6 + t*x, t, .08, .08, z0 + .5, z2)[:8] for x in np.linspace(-w/2, w/2, 4)] + [box(c + u*.6, t, w, .1, z2, z2 + .1)]), LIME)
        else: add('n', 'paint', box(c + u*.08, t, w, .12, z0 + 1.15, z0 + room), (.60, .60, .56)); add('n', 'paint', box(c + u*.10, t, w, .14, z0 - .1, z0 + 1.15), (.012, .14, .065))
        add('n', 'lamp', box(c + u*.9, t, 1.4, .3, top_ - .02, top_ + .03), (1., .95, .85))
def plot(id_):          # outline of a neighbour, less what stands already
    g = Polygon(L.own(np.array(OSM[id_]))).buffer(0).difference(shapely.union_all([Polygon(EDGE).buffer(.4), *[b.buffer(.3) for b in BUILT]])); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area, default=Polygon()).simplify(.25); BUILT.append(g); return g
def block(g, style=0, z1=None):          # neighbours that touch the stadium: height by laser, foot on our paving; arcade (1) with glass, golden eave and mosaic, sports buildings (2)
    if g.area < 40: return
    e = np.array(shapely.segmentize(g, 6.).exterior.coords)[::1 if g.exterior.is_ccw else -1]; m = L.at(np.array([p.coords[0] for p in [g.representative_point()]])); z1 = z1 or float(np.median(L.at(np.array([(x, y) for x, y in np.random.default_rng(1).uniform(g.bounds[:2], g.bounds[2:], (300, 2)) if g.contains(Point(x, y))])))); z = np.minimum([paved(p) for p in e], z1 - 3); f = lambda a, b, o=0: quad(*[np.c_[p, h] for p, h in ((E_(o)[:-1], a[:-1]), (E_(o)[1:], a[1:]), (E_(o)[1:], b[1:]), (E_(o)[:-1], b[:-1]))])
    n_ = np.c_[np.gradient(e[:, 1]), -np.gradient(e[:, 0])]; n_ /= np.hypot(*n_.T)[:, None] + 1e-9; E_ = lambda o: e + n_*o; H = lambda h: np.full(len(e), float(h)); walls(e, float(z.min()) - 1, z1); outerside = np.hypot(*((e[1:] + e[:-1])/2).T) > 118
    if style == 1:
        P_ = lambda T, c, m='paint', l='fn': add(l, m, T, c); base = z + 5.; L_ = np.where(np.hypot(*e.T) > 118, 1.7, .5)[:, None]; two = lambda T: np.concatenate([T, T[:, ::-1]]); n = len(e) - 1; r = np.random.default_rng(2)
        P_(f(z - 1, base), (.03, .05, .045)); P_(f(base, base + 1.2, L_), (.40, .39, .36), 'concrete'); arcade(e, base, outerside, z); lid = lambda h, a, b: quad(*[np.c_[p, h_] for p, h_ in ((E_(a)[:-1], h[:-1]), (E_(b)[:-1], h[:-1]), (E_(b)[1:], h[1:]), (E_(a)[1:], h[1:]))]); P_(two(lid(base, L_, 0)), (.30, .29, .27), 'concrete'); P_(two(lid(base + 1.2, 0, L_)), (.40, .39, .36), 'concrete')
        j = np.cumsum(outerside) % 12; mo = outerside & (j < 3); shop = outerside & (j > 4); glass = outerside & ~mo; plain = ~outerside; at = lambda T, q: T[np.tile(q, len(T)//n)]; b0 = base + 1.2; zt = z1 - 2.9; hz = H(zt)          # tiles, glass, and under some of the glass a row of shop windows: the green band climbs in steps (photos 27, 63, 66)
        whole = f(b0, hz); P_(at(whole, plain), (.045, .068, .064), 'pane'); add('f', 'pane', at(whole, glass), (.05, .075, .07)); add('n', 'mosaic', at(f(b0, b0 + 3.6), mo), (1, 1, 1)); add('n', 'mosaic2', at(f(b0 + 3.6, hz), mo), (1, 1, 1)); add('n', 'fine', at(f(b0 + 3.5, b0 + 3.7, .04), mo), LIME); add('f', 'paint', at(whole, mo), TILES)
        for q, lo in ((glass & ~shop, b0 + .3), (shop, b0 + 3.1)):
            T = at(f(lo + .5, hz), q); add('n', 'mirror', T, (.27, .37, .42)); P_(at(f(lo, lo + .5, .14), q), LIME, l='n'); P_(two(at(lid(lo + .5, 0, .14), q)), LIME, l='n'); P_(two(at(lid(lo, 0, .14), q)), LIME, l='n')
        P_(at(f(b0, b0 + .3, .05), glass), (.40, .39, .36), 'concrete', 'n'); for_ = [i for i in range(n) if glass[i] and glass[(i + 1) % n] and shop[i] != shop[(i + 1) % n]]
        for i in for_: p = e[i + 1] + n_[i + 1]*.07; add('n', 'paint', box(p, n_[i + 1], .16, .5, b0[i + 1] + .3, b0[i + 1] + 3.6), LIME)
        room = -3.2; add('n', 'concrete', at(f(b0, hz, room), glass), np.array((.115, .12, .115))); X = [b0 + .3]          # what stands behind the glass: back wall, floors with a light edge, pillars, doors, lamps
        while (X[-1] + 3.9 < zt - 1.5).all(): X.append(X[-1] + (3.3 if len(X) == 1 else 3.9))
        for h in X: add('n', 'concrete', two(at(lid(h, room, -.25), glass)), (.10, .10, .095)); add('n', 'concrete', at(f(h - .4, h, -.25), glass), (.24, .24, .23)); add('n', 'concrete', two(at(lid(h - .4, room, -.25), glass)), (.12, .12, .115))
        add('n', 'concrete', two(at(lid(hz, room, 0), glass)), (.12, .12, .115)); G_, D_, L2, F = [], [], [], []
        for i in np.flatnonzero(glass):          # the rooms end in a wall where tiles or plain wall begin, or one sees the sky through them
            for j_, m2 in ((i, (i - 1) % n), (i + 1, (i + 1) % n)):
                if not glass[m2]: T = quad(*[np.r_[e[j_] + n_[j_]*o_, h_] for o_, h_ in ((-.02, b0[j_]), (room - .02, b0[j_]), (room - .02, zt), (-.02, zt))]); add('n', 'concrete', np.concatenate([T, T[:, ::-1]]), (.12, .12, .115))
            p, q = e[i], e[i + 1]; l = np.hypot(*(q - p)); u = (q - p)/l; o = np.array([u[1], -u[0]]); c = (p + q)/2; G_.append(box(p - o*1.6, u, .5, .5, b0[i], zt)[:8])
            for h in X:
                h_ = float((h[i] + h[i + 1])/2); top_h = min(h_ + 3.4, zt); L2.append(box(c - o*1.4, u, l*.5, .14, top_h - .12, top_h - .06)) if r.random() < .6 else 0
                if r.random() < .6: D_.append(box(c - o*3.1 + u*r.uniform(-1.2, 1.2), u, r.uniform(1.4, 3.2), .1, h_, h_ + 2.4))
                for x in np.arange(-l/2 + .3, l/2, .75): F.append(box(c - o*.42 + u*x, u, .035, .035, h_, h_ + 1.05)[:8]) if not shop[i] or h is not X[0] else 0
                F.append(box(c - o*.42, u, l, .05, h_ + 1.02, h_ + 1.08))
            for x in (-l/2, -l/6, l/6): lo = b0[i] + (3.6 if shop[i] else .8); F.append(box(c + u*x + o*.05, u, .1, .16, lo, zt)[:8])
            for v in (.36, .68): F.append(box(c + o*.05, u, l, .07, b0[i] + 3.6 + (zt - b0[i] - 3.6)*v, b0[i] + 3.68 + (zt - b0[i] - 3.6)*v))
            if shop[i]:          # the row of windows under the band: lit rooms and plain coloured sheets, no word
                for x in (-l/3, 0, l/3):
                    m_ = c + u*x; zb = float(b0[i]) + .3
                    s_ = r.random(); w_ = l/3 - .16; add('n', 'paint', box(m_ + o*.04, u, w_, .06, zb + 2.15, zb + 2.7), (.04, .34, .07))
                    if s_ < .4:          # a printed sheet, no word, no sign of anybody
                        add('n', 'print', box(m_ + o*.03, u, w_, .05, zb, zb + 2.15), (1, 1, 1))
                    else: add('n', 'clear', quad(*[np.r_[m_ + u*g_*(l/6 - .08), h] for g_, h in ((-1, zb), (1, zb), (1, zb + 2.15), (-1, zb + 2.15))]), (.10, .13, .12)); add('n', 'paint', box(m_ - o*1.5, u, l/3, .08, zb, zb + 2.6), [(.62, .52, .36), (.50, .50, .44), (.30, .42, .28)][r.integers(3)]); add('n', 'lamp', box(m_ - o*.8, u, w_*.8, .3, zb + 2.5, zb + 2.56), (1., .93, .76)); add('n', 'paint', box(m_ - o*1.1 + u*r.uniform(-.3, .3), u, w_*.5, .5, zb, zb + 1.05), [(.42, .24, .10), (.10, .22, .12), (.55, .50, .42)][r.integers(3)])
                    F.append(box(m_ + u*(l/6) + o*.05, u, .1, .16, zb, zb + 2.8)[:8])
        add('n', 'concrete', np.concatenate(G_), (.17, .17, .16)); add('n', 'dark', np.concatenate(D_), (.02, .025, .025)); add('n', 'lamp', np.concatenate(L2), (1., .96, .86)); add('n', 'fine', np.concatenate(F), LIME)
        YEL = (.80, .47, .016); roll = [(.06, -2.95), (.50, -2.75), (.86, -2.2), (.95, -1.5), (.80, -.85), (.42, -.35), (-.15, -.06), (-1.2, .04)]          # the yellow roll along the roof (photo 27)
        for l, R_ in (('n', roll), ('f', roll[::3] + roll[-1:])): add(l, 'roof' if l == 'n' else 'paint', np.concatenate([quad(*[np.c_[E_(o)[s_], np.full(n, z1 + h)] for (o, h), s_ in ((p, slice(None, -1)), (p, slice(1, None)), (q, slice(1, None)), (q, slice(None, -1)))]) for p, q in zip(R_[:-1], R_[1:])]), YEL)
        add('n', 'fine', np.concatenate([beam(np.r_[P0 + N0*(o0 + .015), z1 + h0 + .01], np.r_[P0 + N0*(o1 + .015), z1 + h1 + .01], .05) for i in range(n) for v in (0, .5) for P0, N0 in [(e[i]*(1 - v) + e[i + 1]*v, n_[i]*(1 - v) + n_[i + 1]*v)] for (o0, h0), (o1, h1) in zip(roll[:-1], roll[1:])]), (.52, .29, .010))
        for x, y in r.uniform(g.bounds[:2], g.bounds[2:], (160, 2)):
            if g.buffer(-3).contains(Point(x, y)): add('n', 'concrete', box((x, y), (np.cos(x), np.sin(x)), *r.uniform(1.5, 5, 2), z1, z1 + r.uniform(.8, 2.2)), (.5, .5, .5))
    elif style == 2:          # sports building: white sheets with joints, framed windows, pale green barrel roof (photos 43, 44)
        add('f', 'paint', f(z - 6, H(z1)), (.56, .57, .54)); add('n', 'paint', f(z - 6, z + 1.1, .06), (.20, .21, .21)); add('n', 'paint', f(z - 6, z + 1.), (.4, .4, .38)); rh = np.random.default_rng(44); n_r = max(2, int(round((z1 - float(z.max()) - 1)/2.2)))
        for i in range(n_r):          # rows of sheets, each its own tone, darker low down and under the eave
            lo_, hi_ = ((z + 1.)*(1 - v) + z1*v for v in (i/n_r, (i + 1)/n_r)); T = f(lo_, hi_); t_ = rh.uniform(.90, 1.04, len(e) - 1)*(.84 if i == 0 else .92 if i == n_r - 1 else 1.); add('n', 'paint', T, np.tile(t_, 2)[:, None]*np.array((.56, .575, .54))); add('n', 'fine', f(hi_ - .03, hi_ + .03, .02), (.30, .32, .30)) if i < n_r - 1 else 0
        add('n', 'metal', f(H(z1 - .5), H(z1 + .1), .25), (.16, .34, .20)); J, W_, F = [], [], []
        for p, q in zip(e[:-1], e[1:]):
            d = q - p; n_l = np.hypot(*d); u = d/n_l; o = np.array([u[1], -u[0]]); zb = float(np.median(z))
            J += [box(p + d*v, u, .05, .05, zb - 1, z1)[:8] for v in (0, .5)]
            if n_l > 3.5:
                for b in np.arange(zb + (3.4 if z1 - zb > 9 else 1.5), z1 - 2., 4.2): W_.append(box((p + q)/2 + o*.03, u, n_l*.62, .08, b, b + 1.5)); F += [box((p + q)/2 + o*.05, u, n_l*.62 + .24, .14, v, v + .1) for v in (b - .1, b + 1.5)] + [box((p + q)/2 + o*.05 + u*x*n_l*.31, u, .1, .14, b, b + 1.5)[:8] for x in (-1, 0, 1)]
        add('n', 'fine', np.concatenate(J), (.36, .37, .36)); add('n', 'glass', np.concatenate(W_), (.05, .065, .07)); add('n', 'fine', np.concatenate(F), (.10, .22, .13))
        if g.area < 1500: add('fn', 'roof', flat(g, z1), (.42, .44, .42)); return
        c = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; c = c if np.hypot(*(c[1] - c[0])) > np.hypot(*(c[2] - c[1])) else np.roll(c, -1, 0); v = np.linspace(0, 1, 11); up_ = z1 + 4.2*np.sin(np.pi*v)
        A_, B_ = (np.c_[c[i] + (c[j] - c[i])*v[:, None], up_] for i, j in ((0, 3), (1, 2))); T = quad(A_[:-1], B_[:-1], B_[1:], A_[1:]); T = face(T, (0, 0, 1)); add('fn', 'paint', np.concatenate([T, T[:, ::-1]]), (.17, .36, .215)); s1 = c[1] - c[0]; ns = int(np.hypot(*s1)/2.6); RB = [beam(A_[i] + np.r_[s1*k_/ns, .05], A_[i + 1] + np.r_[s1*k_/ns, .05], .09) for k_ in range(ns + 1) for i in range(len(v) - 1)]; add('n', 'fine', np.concatenate(RB), (.10, .24, .135)); fl = lambda Q: np.c_[Q[:, :2], np.full(len(Q), z1 - .3)]; T = np.concatenate([quad(fl(Q)[:-1], fl(Q)[1:], Q[1:], Q[:-1]) for Q in (A_, B_)]); add('fn', 'paint', np.concatenate([T, T[:, ::-1]]), (.40, .415, .39)); wide_ = np.hypot(*(c[3] - c[0])[:2])
        for Q in (A_, B_):          # gable: green edge along the curve, joints between the sheets
            add('n', 'fine', np.concatenate([beam(Q[i] - (0, 0, .15), Q[i + 1] - (0, 0, .15), .5) for i in range(len(Q) - 1)]), (.05, .20, .10))
            add('n', 'fine', np.concatenate([beam(np.r_[P_[:2], z1 - .3], np.r_[P_[:2], P_[2] - .2], .07) for x in np.arange(1.5, wide_ - 1.4, 1.5) for P_ in [np.array([np.interp(x/wide_, v, Q[:, k_]) for k_ in range(3)])]]), (.24, .26, .24))
    else: add('fn', 'concrete', f(z - 1, H(z1)), (.42, .42, .39)); T = f(z + 4.2, np.maximum(H(z1 - 1.2), z + 4.3), .06); i = np.arange(len(T)) % (len(e) - 1); add('fn', 'glass', T[i % 2 == 0], (.05, .065, .07))
    add('fn', 'roof', flat(g, z1), (.10, .10, .10) if style == 1 else (.30, .36, .30))
bowl(); roof(); front_line()
HU = np.array([.9359, .3523]); HV = np.array([HU[1], -HU[0]]); HO = np.array([-63.9, 119.4]) + 1.3*HV; hp = lambda a, d, z: np.r_[HO + HU*a + HV*d, z]; HALL = Polygon([HO + HU*a + HV*d for a, d in ((1.5, 0), (44, 0), (44, 22), (14, 22), (14, 16), (1.5, 16))])          # the brown hall, see brown_hall()
NEXT = [plot(i) for i in (180926491, 174189905, 1182534528, 1182534527, 1182534523, 1182534524, 1182534525) if i in OSM]
lawn = Polygon(oval(38.6, 56.2, 8, 160)); field(103.5, 68, lawn, Polygon(oval(44.05, 61.05, 5.5, 288)), ((.030, .112, .005), (.043, .146, .007)), True, .45, .3)
boards(37.6, 55.6, LIME)
for y in (-13, 13): bench((-40.6, y), (0, 1), 13, (.01, .12, .055))
def tint(s, i, p, r): return r.choice(3, len(s), p=[.55, .25, .2])
low.chairs(aisles, tint); up.chairs(aisles, tint)
OUT = shapely.union_all([Polygon(EDGE).buffer(29), *[g.buffer(6) for g in NEXT]]).buffer(6).buffer(-6); OUT = smooth(oval_at(np.array(OUT.exterior.segmentize(2).coords)[:-1], np.arange(720)*np.pi/360), 6); reach = R.reach(OUT); # ground: smooth strip along the wall, dark kerb, stone paving with darker lines, reddish concrete before the shops (photos 63, 47)
SHOPS = R.inside(R.grid(4), [(lambda w: (lambda w: (w.min(), w.max()))(np.where(w > half, w - N, w)))(np.array([min(R.k[:-1], key=lambda k: np.hypot(*(R.pt(k, R.edge(k), 0)[:2]/np.hypot(*R.pt(k, R.edge(k), 0)[:2]) - p/np.hypot(*p)))) for p in np.array(NEXT[0].exterior.coords)[::8]]))]); before = lambda s: SHOPS[np.minimum((np.mod(s, N)*4).astype(int), N*4 - 1)]
road = lambda s: (np.mod(s, N) > 9.) & (np.mod(s, N) < 34.6)
LAY = dict(cuts=(np.arange(0, N, 1.)[:, None] + (-.035, .035)).ravel(), belts=[.45, .5, 1.5, 2.5, 2.56, 3.3, 3.36], fields=[
    ('floor_concrete', (.62, .62, .59), lambda s, v: road(s) & (v > 3.3) & (v < 3.36)), ('floor_asphalt', (.085, .086, .088), lambda s, v: road(s) & (v > 2.56)), ('floor_concrete', (.42, .415, .40), lambda s, v: road(s) & (v > 2.5) & (v < 2.56)),
    ('floor_concrete', (.56, .27, .13), lambda s, v: before(s) & (v > 1.)), ('floor_concrete', (.33, .325, .31), lambda s, v: v < .45), ('floor_concrete', (.15, .15, .145), lambda s, v: v < .5),
    ('floor_concrete', (.20, .20, .19), lambda s, v: (np.abs((s + .5) % 1. - .5) < .035) | (v > 2.5) & (v < 2.56) | (v > 3.3) & (v < 3.36)), ('floor_plaza', (.30, .29, .27), lambda s, v: v < 9)])
E = ground_ring(R, L, lambda s: front(s) - .2, lambda s: R._(s, reach[:, None])[..., 0], zg, steep=.06, lay=LAY)
TABLE = np.array([R.spot(s, d) for s in np.arange(0, N, .125) for d in np.linspace(0, 60, 31) if d <= float(R._(s, reach[:, None])[..., 0] - R.edge(s))])
def paved(p): i = np.hypot(*(TABLE[:, :2] - p).T); k = np.argsort(i)[:4]; return float(np.average(TABLE[k, 2], weights=1/(i[k] + .05)))
for g, k in zip(NEXT, (1, 2, 2, 2, 2, 2, 2)): block(g, k)
(P/'data/shells.json').write_text(json.dumps([np.round(L.world(np.array(g.buffer(-.7).exterior.coords)), 2).tolist() for g in [*NEXT, HALL] if g.area > 40 and g.buffer(-.7).geom_type == 'Polygon']))          # for check.mjs: empty inside, nobody may get in
from shapely.ops import unary_union
full_ = unary_union([g.buffer(1.5) for g in [*NEXT, HALL]])
for s in np.arange(.5, N, 1.5):
    p = R.spot(s, 7.); p = R.spot(s, float(R._(s, reach[:, None])[..., 0] - R.edge(s)) - 1.6) if full_.contains(Point(p[:2])) else p
    if not full_.contains(Point(p[:2])) and all(np.hypot(p[0] - q[0], p[1] - q[1]) > 3 for q in posts): lamp_post(p, R.out(s))
for s, n in ((15.2, 6), (18.6, 5), (20.3, 7)):
    for i in range(n):
        if i % 4 != 3: a, b = (R.spot(s + (i + e)*.13, 3.2) for e in (.04, .96)); hurdle(a, b)
for s in (half - .8, half + .8): [bollard(R.spot(s + e, 1.5)) for e in (-.12, -.04, .04, .12)]
parking(P, R, L, lambda s: float(R._(s, reach[:, None])[..., 0] - R.edge(s)), full_, [(9.5, 34)], __name__ == '__main__')
# the broad white steps down to the square in the south east (photos 14, 27; the map's 722411356): the only corner where our ground reaches further out. a along them, b down them, from the middle of the top step
ST, SO, SW, S0, SN = np.array([140.5, -70.]), np.array([.917, -.399])/np.hypot(.917, .399), 19.5, 3.3, 28; SA = np.array([-SO[1], SO[0]]); STREAD, SFOOT = 12.5/SN, -1.5; sp = lambda a, b, z: np.r_[ST + SA*a + SO*b, z]
# the second sports hall beside the white one: brown barrel roof, coloured tiles to the street, a flat part with dark sails at the mast (photos 43, 44; heights by laser). It stands inside our border and changes nothing on the outline
def brown_hall():
    zb, zf, brown = 3., 20.3, (.080, .050, .040); arc = [(0, 17.5), (1.5, 19.6), (4, 22.2), (7, 24.8), (10, 25.7), (13, 25.9), (16, 25.6), (19, 24.1), (22, 22.4)]; Q = lambda *p: quad(*[hp(*q) for q in p]); out = lambda T, w: face(T, np.r_[w, 0]); two = lambda T: np.concatenate([T, T[:, ::-1]])
    for l in 'fn':
        n = l == 'n'; tl = lambda a, b, d, z0, z1, w, m='mosaic': add(l, m if n else 'paint', out(Q((a, d, z0), (b, d, z0), (b, d, z1), (a, d, z1)), w), (1, 1, 1) if n else TILES)
        tl(14, 44, 0, 8.6, 17.5, -HV); add(l, 'concrete', out(Q((14, 0, zb), (44, 0, zb), (44, 0, 8.6), (14, 0, 8.6)), -HV), (.30, .30, .28)); add(l, 'concrete', out(Q((14, 22, zb), (44, 22, zb), (44, 22, 22.4), (14, 22, 22.4)), HV), (.30, .30, .28))
        for (d0, z0), (d1, z1) in zip(arc[:-1], arc[1:]):
            add(l, 'paint', face(Q((13.7, d0, z0), (44, d0, z0), (44, d1, z1), (13.7, d1, z1)), (0, 0, 1)), brown)
            for a, w in ((14, -HU), (44, HU)): add(l, 'pane' if n else 'paint', out(Q((a, d0, zb), (a, d1, zb), (a, d1, z1), (a, d0, z0)), w), (.05, .065, .07))
        pale = (.27, .40, .27)
        for p, q, w in (((1.5, 0), (14, 0), -HV), ((1.5, 0), (1.5, 16), -HU), ((1.5, 16), (14, 16), HV)):
            add(l, 'paint', out(Q((*p, zb), (*q, zb), (*q, zf), (*p, zf)), w), pale); add(l, 'paint', out(np.array(Q((*p, zf - .1), (*q, zf - .1), (*q, zf + .7), (*p, zf + .7))) + np.r_[w*.06, 0], w), (.62, .40, .02)); add(l, 'paint', out(Q((*p, zf - .1), (*q, zf - .1), (*q, zf + .7), (*p, zf + .7)), -w), (.62, .40, .02))
        add(l, 'dark', face(Q((1.5, 0, zf), (14, 0, zf), (14, 16, zf), (1.5, 16, zf)), (0, 0, 1)), (.03, .03, .035))
    F = [beam(hp(a, 0, 3.4), hp(a, 0, 17.4), .1) for a in np.arange(14, 44.1, 5)] + [beam(hp(1.5, d, zb), hp(1.5, d, zf), .08) for d in np.arange(2, 16, 2.8)] + [beam(hp(a, -.02, v), hp(b, -.02, v), .1) for v in (8.6, 13.) for a, b in ((14, 44), (1.5, 14))]
    add('n', 'fine', np.concatenate(F), (.16, .19, .16)); add('n', 'pane', out(Q((3, -.05, 9.6), (12.6, -.05, 9.6), (12.6, -.05, 12.4), (3, -.05, 12.4)), -HV), (.05, .065, .07)); add('n', 'pane', out(Q((1.44, 2, 9.), (1.44, 14, 9.), (1.44, 14, 17.5), (1.44, 2, 17.5)), -HU), (.05, .065, .07))
    add('n', 'fine', np.concatenate([beam(hp(13.7, d0, z0 + .05), hp(13.7, d1, z1 + .05), .35) for (d0, z0), (d1, z1) in zip(arc[:-1], arc[1:])]), (.62, .40, .02)); add('n', 'paint', face(Q((13.8, 9.6, 25.66), (44, 9.6, 25.66), (44, 10.5, 25.82), (13.8, 10.5, 25.82)), (0, 0, 1)), (.62, .22, .08))
    for a in (4.6, 10.6):
        for d in (4.4, 11.4): c = hp(a, d, zf + 3.4); e = [hp(a + i*2.7, d + k*3.1, zf + 2.6) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = np.array([(e[i], e[(i + 1) % 4], c) for i in range(4)]); add('n', 'paint', two(T), (.07, .08, .11)); add('n', 'fine', np.concatenate([beam(np.r_[q[:2], zf], q, .09) for q in e]), (.5, .5, .5))
    for r_ in ([(14, 0), (44, 0), (44, 22), (14, 22), (14, 0)], [(1.5, 0), (14, 0), (14, 16), (1.5, 16), (1.5, 0)]): walls(np.array([hp(*q, 0)[:2] for q in r_]), zb - 1, 26.)
brown_hall()
def cut_at(q, a):          # where the border q crosses the side a of the steps
    q = np.vstack([q, q[:1]]); w = np.c_[(q[:, :2] - ST) @ SA, (q[:, :2] - ST) @ SO]
    i = next(i for i in range(len(q) - 1) if (w[i, 0] - a)*(w[i + 1, 0] - a) < 0 and max(w[i, 1], w[i + 1, 1]) > -40); f = (a - w[i, 0])/(w[i + 1, 0] - w[i, 0]); return i, q[i]*(1 - f) + q[i + 1]*f
half_ = np.asarray(E)[::2]; (ia, pa), (ib, pb) = cut_at(half_, -SW), cut_at(half_, SW); NEW = np.array([pa, sp(-SW, 12.5, SFOOT), sp(-SW, 14.5, SFOOT), sp(SW, 14.5, SFOOT), sp(SW, 12.5, SFOOT), pb]); BORDER = np.vstack([half_[:ia + 1], NEW, half_[ib + 1:]])
def white_steps():
    full = np.asarray(E); w = np.c_[(full[:, :2] - ST) @ SA, (full[:, :2] - ST) @ SO]; q = full[(np.abs(w[:, 0]) < SW - .01) & (w[:, 1] > -40) & (w[:, 1] < 0)]; q = q[np.argsort((q[:, :2] - ST) @ SA)]; q = np.vstack([pa, q, pb]); A_ = (q[:, :2] - ST) @ SA; r = np.random.default_rng(14)
    # plateau: from our old border gently up to the top step
    mid = np.array([sp(a, -5., S0 - .02) for a in A_]); end = np.array([sp(a, 0, S0) for a in A_])
    for p_, q_ in ((q, mid), (mid, end)): T = quad(p_[:-1], q_[:-1], q_[1:], p_[1:]); add('fn', 'floor_plaza', T, np.array((.30, .29, .27))*(1 + .10*glb.noise(T.reshape(-1, 3)[:, :2], 9, 3)).reshape(-1, 3, 1))
    rise = (S0 - SFOOT)/SN; stone = np.array((.80, .772, .704))
    for i in range(SN):          # near: slabs of about 2 m, each its own tone, dirt where tread meets riser; far: one strip
        b, z, z1 = i*STREAD, S0 - (i + 1)*rise, S0 - i*rise; x = np.r_[-SW, np.arange(-SW + (.5, 1.1, .8)[i % 3], SW - .4, 1.35), SW]; k = r.uniform(.86, 1.04, len(x) - 1)[:, None]*stone; dirt = r.uniform(.30, .75, len(x) - 1)[:, None]
        for l, X, c in (('f', np.array([-SW, SW]), stone[None]*.95), ('n', x, k)):
            P_ = lambda b_, z_: np.array([sp(a, b_, z_) for a in X]); strip = lambda p_, q_: quad(p_[:-1], q_[:-1], q_[1:], p_[1:]); two = lambda c_: np.tile(c_, (2, 1))
            if l == 'f': add(l, 'floor_concrete', strip(P_(b, z1), P_(b, z)), two(c*.8)); add(l, 'floor_concrete', strip(P_(b, z), P_(b + STREAD, z)), two(c)); continue
            add(l, 'floor_stone', strip(P_(b, z1), P_(b, z1 - .03)), two(c*.98)); add(l, 'floor_stone', strip(P_(b, z1 - .03), P_(b, z1 - .055)), two(c*.22)); add(l, 'floor_stone', strip(P_(b, z1 - .055), P_(b, z)), two(c)); add(l, 'floor_stone', strip(P_(b, z), P_(b + .06, z)), two(c*dirt*.6)); add(l, 'floor_stone', strip(P_(b + .06, z), P_(b + STREAD, z)), two(c))
            for a in x[1:-1]: add('n', 'fine', np.concatenate([quad(sp(a - .008, b + .003, z), sp(a + .008, b + .003, z), sp(a + .008, b + .003, z1), sp(a - .008, b + .003, z1)), quad(sp(a - .008, b, z + .003), sp(a - .008, b + STREAD, z + .003), sp(a + .008, b + STREAD, z + .003), sp(a + .008, b, z + .003))]), (.16, .15, .13))
    T = quad(sp(-SW, 12.5, SFOOT), sp(-SW, 14.5, SFOOT), sp(SW, 14.5, SFOOT), sp(SW, 12.5, SFOOT)); add('fn', 'floor_plaza', T, (.30, .29, .27))
    for g in (-1, 1):          # side walls, with a parapet: our ground is up to 3 m above the street beside it
        e = pa if g < 0 else pb; b0 = float((e[:2] - ST) @ SO); line = [(b0 + .2, e[2]), (-5., S0 - .02), (0., S0), (12.5, SFOOT)]; low = lambda b: float(e[2] + (SFOOT - e[2])*np.clip((b - b0)/(12.5 - b0), 0, 1)) - .6
        for (b1, z1), (b2, z2) in zip(line[:-1], line[1:]):
            V = lambda b, z, a: sp(g*a, b, z); W_ = [quad(V(b1, low(b1), SW), V(b2, low(b2), SW), V(b2, z2 + .95, SW), V(b1, z1 + .95, SW)), quad(V(b1, z1 - .3, SW - .3), V(b2, z2 - .3, SW - .3), V(b2, z2 + .95, SW - .3), V(b1, z1 + .95, SW - .3)), quad(V(b1, z1 + .95, SW - .3), V(b2, z2 + .95, SW - .3), V(b2, z2 + .95, SW), V(b1, z1 + .95, SW))]
            for j, T in enumerate(W_):
                n_ = np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]); want = np.r_[SA*g, 0] if j == 0 else np.r_[-SA*g, 0] if j == 1 else np.array((0, 0, 1.)); T = T if n_ @ want > 0 else T[:, ::-1]; add('fn', 'concrete', T, (.50, .49, .45) if j < 2 else (.56, .55, .50))
            for a in (SW - .3, SW): p_, q_ = V(b1, 0, a)[:2], V(b2, 0, a)[:2]; wall(p_, q_, min(z1, z2, low(b1), low(b2)) - .5, max(z1, z2) + 2.2)
        T = quad(sp(g*(SW - .3), 12.5, SFOOT - .5), sp(g*SW, 12.5, SFOOT - .5), sp(g*SW, 12.5, SFOOT + .95), sp(g*(SW - .3), 12.5, SFOOT + .95)); T = T if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[:2] @ SO > 0 else T[:, ::-1]; add('fn', 'concrete', T, (.50, .49, .45))
    R_ = []; tread = lambda b: S0 - np.clip(np.ceil(b/STREAD - 1e-6), 0, SN)*rise
    for a, b0, n_ in ((-15.5, .3, 5), (-15.5, 7.6, 4), (-10.5, 4., 5), (-5., .3, 6), (0., 6.8, 5), (0., 2.6, 5), (5.5, .3, 5), (10.5, 5.5, 6), (15.5, .3, 5), (15.5, 7.8, 4)):          # short railings with two bars, staggered (photo 27)
        b1 = b0 + n_*STREAD; top_ = lambda b, h: sp(a, b, S0 - b*rise/STREAD + h); R_ += [tube([top_(b0 - .25, .92), top_(b1 + .15, .92)], .028, 6), tube([top_(b0, .5), top_(b1, .5)], .022, 5)] + [tube([sp(a, b, tread(b) - .05), top_(b, .92)], .028, 6) for b in (b0, (b0 + b1)/2, b1)]
        for e_ in (-.05, .05): p_, q_ = sp(a + e_, b0 - .1, 0)[:2], sp(a + e_, b1 + .1, 0)[:2]; wall(p_, q_, tread(b1) - 1, tread(b0) + 1.2)
    add('n', 'fine', np.concatenate(R_), (.055, .06, .065)); [lamp_post(sp(a, -1.6, S0), SA) for a in (-12.5, 1.5, 13.)]
    WAYS.insert(-1, [[*sp(2.8, b, z).round(3).tolist()] for b, z in ((-16., 2.2), (-5., S0 - .02), (0., S0), (12.5, SFOOT), (14.3, SFOOT))])
before_ = sum(len(v) for p in bag.values() for v in p[0]) if isinstance(next(iter(bag.values())), (list, tuple)) else 0
white_steps(); print('white steps', sum(len(v) for p in bag.values() for v in p[0]) - before_, 'triangles, far and near together')
border(P, np.repeat(BORDER, 2, 0), L, 'Estádio de Alvalade', 'addAlvalade')
if __name__ == '__main__': (P/'data/ways.json').write_text(json.dumps(WAYS)); write(P, L, 'alv', SEATS); print('front row', round(R.length), 'm; rim', top(np.arange(0, N, 3)).round(1), 'ground', zg(np.arange(0, N, 3)).round(1), 'wall top', hi(np.arange(0, N, 3)).round(1))
