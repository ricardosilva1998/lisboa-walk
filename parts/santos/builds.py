# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Buildings by hand: port sheds and restaurants from one generator, office blocks, the halt with its footbridge.     ./run.sh builds.py checks itself.
Port sheds of the whole shore are one type (laser): bays 10.4 m, eaves 5.2 m, ridge 7.1 m. ring = footprint, a -> b = line across the gables (first bay starts at a), so it fits any cut-off plan."""
import functools, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
import study
import kit, floors, quay
from kit import Front, Model, arch, beam, tri
from floors import HOUSE
K = lambda c: tuple(((int(c[i:i + 2], 16)/255 + .055)/1.055)**2.4 if int(c[i:i + 2], 16) > 10 else int(c[i:i + 2], 16)/3295 for i in (1, 3, 5)) if isinstance(c, str) else c
WHITE, DARK, BRICK, CREAM = K('#d8d5cc'), K('#2c3136'), (1, 1, 1), K('#e2d6b4'); PANE = (1, 1, 1)
kit.MATS.update(brick=((1, 1, 1), .85, floors.HERE / 'tex/brick_c.webp', floors.HERE / 'tex/brick_n.webp', 2.), tags=((1, 1, 1), .8, floors.HERE / 'tex/tags_c.webp', None, 1, 'both', .5), darkglass=((.05, .07, .08), .08, None, None, 1))
sq = lambda y0, y1, z0, z1: [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def tone(mat, c): return tuple(np.clip(np.array(c)/kit.flatcol('plaster')*(.98, 1, 1), 0, 1)) if mat == 'plaster' else c      # the plaster picture is yellow: colours are meant as seen
def tag(f, y, z, w, k, o=.02):      # one painted name on a wall, cell k of tex/tags_c.webp
    u, v = (k % 4)/4, 1 - (k//4 + 1)/4; f.m.quad('tags', f.at(y, z, o), f.at(y + w, z, o), f.at(y + w, z + w/2, o), f.at(y, z + w/2, o), uv=[(u + .004, v + .004), (u + .246, v + .004), (u + .246, v + .246), (u + .004, v + .246)])
def spray(f, g, cut, seed, dense=1., gates=()):      # tags wherever a wall is free from the ground up to 3 m, and on closed gates
    r = np.random.default_rng(seed); y = r.uniform(.3, 1.5)
    for y0, z0, y1, z1 in gates:
        w = min(y1 - y0 - .1, 2*(z1 - z0 - .4), 5.)
        if w > 1 and r.random() < dense: tag(f, (y0 + y1 - w)/2, z0 + r.uniform(.15, .4), w, int(r.integers(8)), -.15)
    while y < f.L - 1:
        big = r.random() < .3 + .45*dense; w = r.uniform(2.6, 4.4) if big else r.uniform(.8, 1.7); z = g + (r.uniform(.15, .5) if big else r.uniform(.8, 1.9))
        if y + w < f.L - .2 and r.random() < dense and not any(b[0] - w < y < b[2] and b[1] < z + w/2 for b in cut): tag(f, y, z, w, int(r.integers(8)) + (0 if big else 8))
        y += w*r.uniform(.8, 1.6)
def opening(f, h, kind, col, deep=.22, frame=WHITE):
    """One opening that is already cut out of the wall: sides, pane or door, bars."""
    y0, z0, y1, z1 = Polygon(h).bounds; h = np.array(shapely.geometry.polygon.orient(Polygon(h)).exterior.coords)
    for p, q in zip(h, h[1:]): f.m.quad('plain', f.at(*p), f.at(*q), f.at(*q, -deep), f.at(*p, -deep), (.42, .40, .36))
    if kind == 'gate':      # boarded leaves, a rail and a gap in the middle
        f.face('timber', Polygon(h), -deep, col)
        for y in (*np.linspace(y0, y1, 3)[1:2],): f.box('plain', y - .03, y + .03, z0, z1, -deep, -deep + .03, (.03, .03, .03), under=False)
        for z in (z0 + (z1 - z0)*.33, z0 + (z1 - z0)*.72): f.box('plain', y0, y1, z - .07, z + .07, -deep, -deep + .05, tuple(.8*c for c in col), under=False)
    elif kind == 'shutter':      # rolled metal curtain
        f.face('paint', Polygon(h), -deep, col)
        for z in np.arange(z0 + .2, z1 - .05, .4): f.box('paint', y0, y1, z, z + .05, -deep, -deep + .025, tuple(.7*c for c in col), ends=False, under=False)
    else: f.face('glass', Polygon(h), -deep, PANE); f.bars('plain', h, max(1, round((y1 - y0)/.95)), max(1, round((z1 - z0)/1.15)), -deep + .05, col=frame)
def shed(m, ring, a, b, bay, n, g, eave=5.2, ridge=7.1, wall=WHITE, mat='plaster', trim=DARK, roof=(.80, .66, .58), holes=None, base=None, tiles='clay', paint=0.):
    """holes(bay number, bay width, side) -> [(ring in metres from the bay's left edge, floor 0; kind; colour)]; side: 'front', 'back' (the gables) or 'side'."""
    wall = tone(mat, wall); P = shapely.geometry.polygon.orient(Polygon(ring).simplify(.2)); a, b = np.array(a, float), np.array(b, float); u = (b - a)/np.hypot(*(b - a)); v = np.array([-u[1], u[0]]); far = 200.
    along = lambda p: (np.asarray(p, float) - a)@u; top = lambda s: g + eave + (ridge - eave)*np.clip(1 - np.abs(2*((s/bay) % 1.) - 1), 0, 1)
    ends = lambda s0, s1: sorted({s0, s1, *[k*bay/2 for k in range(-1, 2*n + 3) if min(s0, s1) + .05 < k*bay/2 < max(s0, s1) - .05]}, reverse=s0 > s1)
    c = np.array(P.exterior.coords)
    for p, q in zip(c, c[1:]):
        f = Front(m, p, q)
        if f.L < .3: continue
        s0, s1 = along(p), along(q); S = ends(s0, s1); lev = abs(s1 - s0) > .5*f.L; y = [(s - s0)/(s1 - s0)*f.L for s in S] if abs(s1 - s0) > .05 else [0, f.L]; Z = [float(top(np.clip(s, 1e-6, n*bay - 1e-6))) for s in S] if len(S) > 1 else [g + eave]*2; shape = Polygon([(0, g - .6), (f.L, g - .6), *zip(y[::-1], Z[::-1])]); cut = []
        if holes:
            if lev:
                side = 'front' if (f.o@v) < 0 else 'back'
                for k in range(n):
                    lo, hi = ((k*bay - s0)/(s1 - s0)*f.L, ((k + 1)*bay - s0)/(s1 - s0)*f.L); x0 = min(lo, hi)
                    cut += [([(x0 + y_, g + z_) for y_, z_ in h], *r) for h, *r in holes(k, abs(hi - lo), side)]
            else: w = f.L/max(1, round(f.L/8.)); cut = [([(i*w + y_, g + z_) for y_, z_ in h], *r) for i in range(max(1, round(f.L/8.))) for h, *r in holes(i, w, 'side')]
            inner = shape.buffer(-.18, join_style='mitre'); cut = [(h, *r) for h, *r in cut if inner.union(Polygon([(0.18, g - .5), (f.L - .18, g - .5), (f.L - .18, g + 2), (.18, g + 2)])).contains(Polygon(h))]
        if m.light: f.face(mat, shape, 0, wall); [f.face('glass' if k == 'window' else 'plain', box(*Polygon(h).bounds), .25, PANE if k == 'window' else col) for h, k, col in cut]; continue
        f.face(mat, shape.difference(shapely.union_all([Polygon(h) for h, *_ in cut])) if cut else shape, 0, wall)
        for h, kind, col in cut: opening(f, h, kind, col)
        if paint and f.L > 3: spray(f, g, [Polygon(h).bounds for h, *_ in cut], int(abs(p[0]*7 + p[1]*3)) % 9999, paint, [Polygon(h).bounds for h, k, _ in cut if k != 'window'])
        if base: f.box('plaster', 0, f.L, g - .3, g + base[0], 0, .03, base[1], under=False) if not cut else [f.box('plaster', e0, e1, g - .3, g + base[0], 0, .03, base[1], under=False) for e0, e1 in gaps(f.L, [Polygon(h).bounds for h, *_ in cut if Polygon(h).bounds[1] < g + base[0]])]
        for y0, y1, z0, z1 in zip(y, y[1:], Z, Z[1:]):      # board along the roof edge
            o0, o1 = .0, .16; p_ = [f.at(y0, z0 - .26, o1), f.at(y1, z1 - .26, o1), f.at(y1, z1 + .07, o1), f.at(y0, z0 + .07, o1)]; m.quad('plain', *p_, col=trim); m.quad('plain', f.at(y0, z0 - .26, o0), f.at(y1, z1 - .26, o0), f.at(y1, z1 - .26, o1), f.at(y0, z0 - .26, o1), col=trim); m.quad('plain', f.at(y0, z0 + .07, o1), f.at(y1, z1 + .07, o1), f.at(y1, z1 + .07, -.1), f.at(y0, z0 + .07, -.1), col=trim)
            if not lev: f.box('plain', y0, y1, z0 - .12, z0, .16, .3, (.35, .34, .32))      # gutter
    for k in range(2*n):      # roof slope by slope
        s0, s1 = k*bay/2 - (.4 if k == 0 else 0), (k + 1)*bay/2 + (.4 if k == 2*n - 1 else 0); q = P.buffer(.02, join_style='mitre').intersection(Polygon([a + u*s0 - v*far, a + u*s1 - v*far, a + u*s1 + v*far, a + u*s0 + v*far]))
        for t in tri(q):
            z = np.array([g + eave + (ridge - eave)*(1 - abs(2*np.clip(along(p)/bay - k//2, 0, 1) - 1)) + .05 for p in t]); uv = np.c_[(t - a)@v, along(t)*1.06]/kit.MATS[tiles][4] if tiles == 'clay' else None; w = .85 + .3*quay.cloud(t[:, 0], t[:, 1], 91); m.tris(tiles, [np.c_[t, z]], [np.clip(np.array(roof)*w[:, None], 0, 1)], None if uv is None else [uv])
def gaps(L, B):
    B = sorted((b[0], b[2]) for b in B); e = [0, *[x for b in B for x in b], L]; return [(p, q) for p, q in zip(e[::2], e[1::2]) if q - p > .05]
def rect(i):      # long side q0 -> q1, then the short one
    q = np.array(shapely.geometry.polygon.orient(HOUSE[i].minimum_rotated_rectangle).exterior.coords)[:4]; return q if np.hypot(*(q[1] - q[0])) > np.hypot(*(q[2] - q[1])) else np.roll(q, -1, 0)
def gable(m, i, g, eave, ridge, n=1, **k):      # a hall whose ridge follows the long side; its front looks to the river
    q = rect(i); q = q if q[0]@(1, 1) < q[1]@(1, 1) else np.roll(q, -2, 0); w = np.hypot(*(q[3] - q[0])); shed(m, HOUSE[i].exterior.coords, q[3], q[0], w/n, n, g, eave, ridge, **k)
def white(k, w, s):      # the three white gables with black doors (photo 143)
    c = w/2
    if s == 'side': return [(sq(w/2 - .6, w/2 + .6, 2.0, 3.2), 'window', PANE)]
    return [[(sq(c - 1.3, c + 1.3, 3.7, 4.9), 'window', PANE), (sq(.8, w - .8, .9, 1.7), 'window', PANE)], [(sq(c - 1.7, c + 1.7, 0, 3.3), 'gate', DARK), (sq(c - .9, c + .9, 3.9, 4.8), 'window', PANE)], [(sq(c - 1.8, c + 1.8, 0, 3.2), 'window', PANE), (sq(.7, c - 2.2, .1, 3.2), 'shutter', DARK), (sq(c + 2.2, w - .7, .1, 3.2), 'shutter', DARK), (sq(c - 1.2, c + 1.2, 3.8, 5.), 'window', PANE)]][k]
def small(k, w, s):      # the lower white ones further on: arched door, two little windows, round light above
    c = w/2; blue = K('#3a5a72')
    if s == 'side': return [(arch(c - .55, c + .55, 1.2, 2.5, .3), 'window', PANE)]
    return [(arch(c - 1.05, c + 1.05, 0, 2.8, .7), 'gate', blue), (sq(1., 2.4, 1.2, 2.1), 'window', PANE), (sq(w - 2.4, w - 1., 1.2, 2.1), 'window', PANE), ([(c + .33*math.cos(t), 3.75 + .33*math.sin(t)) for t in np.arange(10)*math.tau/10], 'window', PANE)]
def port(door, every=1, high=True):
    def holes(k, w, s):
        c = w/2
        if s == 'side': return [(sq(c - 1.5, c + 1.5, 2.7, 3.9), 'window', PANE)]
        return ([(sq(c - 1.9, c + 1.9, 0, 3.7), 'gate' if k % 3 else 'shutter', door)] if k % every == 0 else [(sq(c - 3.2, c - 1.6, 1.1, 2.6), 'window', PANE), (sq(c + 1.6, c + 3.2, 1.1, 2.6), 'window', PANE)]) + ([(sq(c - 1.3, c + 1.3, 4.5, 5.5), 'window', PANE)] if high else [])
    return holes
def sheds(m, G):
    done = []; add = lambda i: (done.append(i), float(G(i)))[1]
    for k, i in enumerate((243052305, 243052304, 243052302)): gable(m, i, add(i), 4.1, 6.2, wall=K('#dcdcd8'), roof=(.95, .74, .60), holes=lambda _, w, s, k=k: white(k, w, s), paint=.6)
    for i in (242864977, 243052303):      # dark gables, painted fronts, one magenta side
        gable(m, i, add(i), 3.7, 5.9, wall=K('#3c4a4e') if i == 242864977 else K('#b8316f'), roof=(.72, .45, .38), holes=lambda _, w, s: [(sq(.6, w - .6, 0.1, 3.), 'shutter', K('#4a6a78'))] if s != 'side' else [(sq(w/2 - 1.1, w/2 + 1.1, 0, 2.6), 'gate', K('#8c2456'))], paint=1.)
    for i in (242864975, 1245930913, 1245930914, 1245930915): gable(m, i, add(i), 3.1, 4.8, wall=K('#d9d8d2'), trim=K('#b9b4a6'), roof=(.72, .60, .50), holes=small, paint=1.)
    # the long rows along the avenue: gables of 10.4 m with green or brown gates; the last row is white with dark boards and red roofs
    i = 155614405; shed(m, HOUSE[i].exterior.coords, (-1610.2, -426.4), (-1487., -439.6), 10.32, 12, add(i), wall=K('#d6d2c8'), roof=(.62, .42, .34), base=(.9, K('#3f6a56')), holes=port(K('#4c5a50'), 2), paint=.4)
    i = 155614408; shed(m, HOUSE[i].exterior.coords, (-1435.9, -475.), (-1347., -483.6), 10.4, 9, add(i), wall=K('#dedad0'), roof=(.70, .27, .22), base=(1., K('#a34a38')), holes=port(K('#33393d'), 1), paint=.25)
    # the old hall beside the poem path (a ruin on the map) and the two yards behind it: same port sheds, older and lower
    i = 213844286; shed(m, HOUSE[i].exterior.coords, (-1366.4, -544.4), (-1263.4, -553.8), 12.93, 8, add(i), 3.9, 5.7, wall=K('#c6b28c'), trim=K('#6d6353'), roof=(.62, .44, .34), base=(.7, K('#7d7466')), holes=port(K('#5a4a3c'), 2, False), paint=.9)
    i = 155614410; shed(m, HOUSE[i].exterior.coords, (-1496., -469.4), (-1445.2, -474.), 10.2, 5, add(i), 4.6, 6.4, wall=K('#cfcabd'), roof=(.60, .42, .34), holes=port(K('#3f6a56'), 2, False), paint=.5)
    i = 155614401; shed(m, HOUSE[i].exterior.coords, (-1479.3, -432.), (-1441., -435.7), 9.62, 4, add(i), 3.9, 5.2, wall=K('#d6d2c8'), roof=(.62, .42, .34), base=(.8, K('#3f6a56')), holes=port(K('#4c5a50'), 1, False), paint=.5)
    i = 242864972; shed(m, HOUSE[i].exterior.coords, (-1160.2, -545.5), (-1115.6, -549.6), 11.2, 4, add(i), wall=K('#c9c9c4'), roof=(.66, .60, .56), holes=port(K('#5b7a84'), 2))
    # traction substation of the railway: steel gates with air grilles beside and above them
    bays = lambda k, w, s: [h for j in range(max(1, int(w//3.4))) for y in [w/2 + (j - (max(1, int(w//3.4)) - 1)/2)*3.4] for h in ([(sq(y - 1.05, y + 1.05, .02, 2.5), 'gate', K('#4f5f63')), (sq(y - 1.05, y + 1.05, 2.95, 3.65), 'shutter', K('#7c8486'))] if j % 3 == 1 else [(sq(y - .8, y + .8, 1.1, 1.9), 'shutter', K('#7c8486')), (sq(y - .8, y + .8, 2.95, 3.65), 'shutter', K('#7c8486'))])]
    i = 691543966; gable(m, i, add(i), 4.6, 5.0, wall=K('#cfcabd'), trim=K('#8f8b80'), base=(.55, K('#8b8a84')), roof=(.55, .53, .5), holes=bays)
    return done
def montemar(m, i, g):
    """Five brick bays, black steel and glass in the gables over a wide glass front (photo 150)."""
    def holes(k, w, s):
        if s == 'side': return [(sq(w/2 - .7, w/2 + .7, 1., 5.6), 'window', PANE)]
        if k in (0, 4): return [(sq(w/2 - 1.6, w/2 + 1.6, .1, 3.4), 'window', PANE), ([(w/2 - 1.9, 4.6), (w/2 + 1.9, 4.6), (w/2 + 1.9, 7.6), (w/2, 8.2), (w/2 - 1.9, 7.6)], 'window', PANE)]
        return [(sq(.95, w - .95, .1, 3.7), 'window', PANE), ([(.95, 4.4), (w - .95, 4.4), (w - .95, 7.25), (w/2, 8.65), (.95, 7.25)], 'window', PANE)]
    shed(m, HOUSE[i].exterior.coords, (-1047.8, -586.1), (-1016.1, -618.3), 9.03, 5, g, 7.6, 9.4, wall=(.80, .72, .68), mat='brick', trim=(.02, .022, .025), roof=(.60, .36, .29), holes=lambda k, w, s: [(h, d, c) for h, d, c in holes(k, w, s)])
def portugalia(m, i, g):
    """Low brick hall with two gables to the river, blue awnings, long tiled roof."""
    def holes(k, w, s):      # narrow bays keep brick beside the door: smaller side windows, or none
        c = w/2; e = min(1.1, w/2 - 2.9); r = min(3.3, c - 1.95)
        if w < 4.4: return [(sq(c - .7, c + .7, .8, 2.9), 'window', PANE)]
        return [(arch(c - 1.6, c + 1.6, 0, 3.3, .5), 'window', PANE)] + ([(sq(e, r, .8, 2.9), 'window', PANE), (sq(w - r, w - e, .8, 2.9), 'window', PANE)] if r - e > .8 else []) + ([([(c + .6*math.cos(t), 5. + .6*math.sin(t)) for t in np.arange(12)*math.tau/12], 'window', PANE)] if s != 'side' else [])
    a, b = (-1109., -576.7), (-1073., -579.9); shed(m, HOUSE[i].exterior.coords, a, b, 11.8, 3, g, 5.1, 7.3, wall=(.86, .74, .68), mat='brick', trim=K('#3a2a24'), roof=(.88, .60, .47), holes=holes)
    if m.light: return
    f = Front(m, a, (-1085.4, -578.7))
    for k in range(2):
        for y in (2.2, 9.6): p = [f.at(y - 1.3 + 11.8*k, g + 3.15, .05), f.at(y + 1.3 + 11.8*k, g + 3.15, .05), f.at(y + 1.3 + 11.8*k, g + 2.35, 1.3), f.at(y - 1.3 + 11.8*k, g + 2.35, 1.3)]; m.quad('plain', *p[::-1], col=K('#1f4fa0')); m.quad('plain', *p, col=K('#173a78'))
def parasol(m, x, y, z, r=1.6, c=K('#dfdcd2'), turn=0.):
    beam(m, 'plain', (x, y, z), (x, y, z + 2.75), .03, (.4, .4, .38)); q = [np.array((x + r*1.41*math.cos(turn + t), y + r*1.41*math.sin(turn + t), z + 2.2)) for t in np.arange(4)*math.tau/4 + math.tau/8]; t = np.array((x, y, z + 2.8))
    for p, o in zip(q, q[1:] + q[:1]): m.tris('plain', [[p, o, t], [o, p, t - (0, 0, .03)]], [c, tuple(.8*k for k in c)]); m.quad('plain', p - (0, 0, .2), o - (0, 0, .2), o, p, c); m.quad('plain', o - (0, 0, .2), p - (0, 0, .2), p, o, c)
def table(m, x, y, z, turn):
    kit.lathe(m, 'plain', [(.02, .73), (.36, .73), (.36, .76), (0, .76)], (x, y, z), 8, (.5, .48, .44)); beam(m, 'plain', (x, y, z), (x, y, z + .74), .03, DARK)
    for t in (turn, turn + math.pi):
        d = np.array([math.cos(t), math.sin(t), 0]); n = np.array([-d[1], d[0], 0]); c = np.array((x, y, z)) + d*.72
        quay.box(m, 'plain', c, d, n, .21, .21, .43, .46, (.55, .53, .48)); quay.box(m, 'plain', c + d*.2, d, n, .015, .21, .5, .86, (.55, .53, .48))
        for i in (-.18, .18):
            for j in (-.18, .18): beam(m, 'plain', c + d*i + n*j, c + d*i + n*j + (0, 0, .44), .013, DARK, 3)
def terrace(m, a, b, rows, z, posts, every=4.2):      # parasols with tables under them along a line, rows deep to the left
    a, b = np.array(a, float), np.array(b, float); l = np.hypot(*(b - a)); d = (b - a)/l; n = np.array([-d[1], d[0]])
    for r in range(rows):
        for i in range(int(l//every)):
            p = a + d*(i + .5)*every + n*r*3.9; h = z(*p); parasol(m, *p, h, turn=math.atan2(d[1], d[0])); posts.append((*p, .1, h, h + 2.2))
            for s in (-.95, .95): c = p + d*s; table(m, *c, h, math.atan2(n[1], n[0]) + (i % 3)*.12); posts.append((*c, .42, h, h + 1.))
def edp(m, i, g, top, r):
    """The two white office blocks: glass behind upright fins that step in length, on a set-back foot (photo 113)."""
    P = shapely.geometry.polygon.orient(HOUSE[i].simplify(.3)); foot = P.buffer(-1.6, join_style='mitre'); c = np.array(P.exterior.coords); levels = np.linspace(g + 4.2, top - 1.2, 8); m.prism('plain', foot.exterior.coords, g - .5, g + 4.2, (.05, .06, .065), top=False); m.flat('plain', P, g + 4.2, (.55, .55, .53), up=False); m.flat('plain', P, top - 1.2, (.42, .42, .41))
    for p, q in zip(c, c[1:]):
        f = Front(m, p, q); f.face('darkglass', box(0, g + 4.2, f.L, top - 1.2), 0, PANE)
        if m.light: [f.face('plain', box(y, g + 4.2, min(f.L, y + 2.3), top), .3, (.60, .61, .61)) for y in np.arange(0, f.L - .4, 4.)]; continue
        for z in levels: f.box('plain', 0, f.L, z - .16, z + .16, 0, .05, (.34, .36, .37), ends=False)
        for y in np.linspace(.15, f.L - .15, max(2, round(f.L/1.36) + 1)):
            e = [0, *sorted(r.choice(np.arange(1, 7), 2, replace=False)), 7]
            for k, (z0, z1) in enumerate(zip(e, e[1:])): f.box('plain', y - .07, y + .07, levels[z0] - (.9 if k == 0 else 0), levels[z1] + (1.3 if k == 2 else 0), .06, (.42, .62, .34)[(k + int(y)) % 3], (.66, .67, .67))
def street(f, g, plan, every, shops, stone):
    """Ground floor to the square, one letter per axis: h house door, w shop window, s shop door. shops: {first letter's place: (how many, colour, awning)}. Returns the holes; name boards stay empty."""
    at = [f.L/2 + (j - (len(plan) - 1)/2)*every for j in range(len(plan))]; own = {j: c for a, (n, c, _) in shops.items() for j in range(a, a + n)}; H = []; doors = []
    for j, (y, t) in enumerate(zip(at, plan)):
        r = .68 if t == 'h' else 1.08; z0, z1 = g + (.5 if t == 'w' else 0), g + (2.75 if t == 'h' else 2.8); h = box(y - r, z0, y + r, z1); H.append(h); e = np.array(shapely.geometry.polygon.orient(h).exterior.coords)
        for a, b in zip(e, e[1:]): f.m.quad('plain', f.at(*a), f.at(*b), f.at(*b, -.2), f.at(*a, -.2), (.42, .40, .36))
        if t != 'w': doors.append((y - r, y + r))
        if t == 'h':      # boarded door with six panels, light over it, stone frame, step, number
            c = K('#2f4a3c'); f.face('timber', box(y - r, g, y + r, g + 2.15), -.2, c); f.face('glass', box(y - r, g + 2.22, y + r, z1), -.2, PANE); f.box('plain', y - r, y + r, g + 2.13, g + 2.24, -.2, -.12, tuple(.7*v for v in c)); f.box('plain', y - .012, y + .012, g, g + 2.13, -.2, -.17, (.02, .03, .02))
            for a in (-1, 1):
                for u, v in ((.2, .75), (.88, 1.35), (1.48, 2.0)): f.box('plain', y + a*.35 - .2, y + a*.35 + .2, g + u, g + v, -.2, -.175, tuple(1.25*q for q in c))
            f.box('plain', y + .07, y + .11, g + 1.02, g + 1.12, -.2, -.12, (.55, .42, .14)); f.surround('plain', list(h.exterior.coords)[:-1], .2, .06, stone); f.box('plain', y - .95, y + .95, g - .3, g + .13, -.2, .34, stone)
            f.box('plain', y + 1.02, y + 1.28, g + 1.9, g + 2.1, 0, .02, K('#1f3f8a')); [f.box('plain', y + 1.02 + a, y + 1.02 + b, g + 1.9 + u, g + 1.9 + v, .02, .025, (.85, .85, .85), under=False) for a, b, u, v in ((.09, .18, .145, .17), (.155, .18, .03, .145))]
            continue
        c = own[j]; f.face('glass', box(y - r, z0, y + r, z1), -.2, PANE); bar = lambda a, b, u, v, o=-.12: f.box('plain', a, b, u, v, -.2, o, c)
        bar(y - r, y - r + .07, z0, z1); bar(y + r - .07, y + r, z0, z1); bar(y - r, y + r, z1 - .08, z1); bar(y - r, y + r, z0, z0 + .09)
        if t == 's':      # leaf in the middle: stiles, foot panel, rail over it, handle
            bar(y - .52, y - .45, g, g + 2.8); bar(y + .45, y + .52, g, g + 2.8); bar(y - .52, y + .52, g + 2.15, g + 2.23); bar(y - .45, y + .45, g, g + .32, -.14); f.box('plain', y + .34, y + .38, g + .85, g + 1.35, -.2, -.07, (.62, .62, .60)); f.box('plain', y - .7, y + .7, g - .3, g + .06, -.2, .16, stone)
    for a, (n, c, awn) in shops.items():      # name board over the whole shop, awning under it
        y0, y1 = at[a] - 1.2, at[a + n - 1] + 1.2; f.box('plain', y0, y1, g + 2.95, g + 3.42, 0, .09, c); f.box('plain', y0, y1, g + 3.42, g + 3.48, 0, .14, tuple(.8*v for v in c))
        if awn:
            A, B, C, D = (y0 + .1, g + 2.93, .05), (y1 - .1, g + 2.93, .05), (y1 - .1, g + 2.45, 1.15), (y0 + .1, g + 2.45, 1.15); q = [f.at(y, z, o) for y, z, o in (A, B, C, D)]; f.m.quad('plain', q[3], q[2], q[1], q[0], awn); f.m.quad('plain', *q, tuple(.6*v for v in awn)); f.box('plain', y0 + .1, y1 - .1, g + 2.27, g + 2.46, 1.13, 1.15, awn)
    x = [0., *[v for d in sorted(doors) for v in (d[0] - .2, d[1] + .2)], f.L]; [f.box('plain', a, b, g - .5, g + .46, 0, .05, stone, under=False) for a, b in zip(x[::2], x[1::2])]
    return H
def block(m, i, g, top, style):
    """Ordinary block: floors of real windows on every side longer than 3 m."""
    s = dict(wall=CREAM, mat='plaster', w=1.3, h=1.7, every=3.2, storey=3.6, shop=4.2, frame=WHITE, sur=(.66, .62, .54), balcony=0, band=None, roof=None, arched=0, street=None) | style; s['wall'] = tone(s['mat'], s['wall']); P = shapely.geometry.polygon.orient(HOUSE[i].simplify(.4)); g = min(g, float(floors.H(*np.array(P.exterior.coords).T).min())); c = np.array(P.exterior.coords); up = top - (3.0 if s['roof'] else 1.); n = round((up - g - s['shop'])/s['storey']); n = n if n > 0 else int(s['shop'] <= 3); s['shop'] = s['shop'] if n else up - g; st = (up - g - s['shop'])/max(n, 1); head = min(3.1, up - g - .4)      # a low house: ground floor only
    for p, q in zip(c, c[1:]):
        f = Front(m, p, q); k = int((f.L - .8)//s['every']) if f.L > 3 else 0; H = []
        for j in range(k):
            y = f.L/2 + (j - (k - 1)/2)*s['every']; a = s['w']/2
            if (s['shop'] > 3 or not n) and not (s['street'] and not m.light and f.o[0] > .7): H.append((arch(y - 1.05, y + 1.05, g + (.0 if j % 3 == 1 else .5), g + head, .5 if s['arched'] else 0), 'shop'))
            for l in range(n): z = g + s['shop'] + l*st; b = s['balcony'] and l % 2 == 0; H.append((arch(y - a, y + a, z + (.12 if b else .85), z + min(.85 + s['h'], st - .45), s['arched']), 'door' if b else 'window'))
        shape = box(0, g - .6, f.L, up + 1. if not s['roof'] else up); assert all(max(q[1] for q in h) < up for h, _ in H), ('opening above the wall', i)
        if m.light:
            f.face(s['mat'], shape, 0, s['wall'])
            if s['band'] or not H: [f.face('darkglass' if s['band'] else 'glass', box(.6, g + s['shop'] + l*st + .9, f.L - .6, g + s['shop'] + l*st + 2.6), .25, PANE) for l in range(n if f.L > 4 else 0)]
            else: [f.face('glass', box(*Polygon(h).bounds), .25, PANE) for j, (h, _) in enumerate(H) if f.L > 11 and j % 2 == 0]
            continue
        if s['band'] and f.L > 6:      # open floors behind white slabs and rails
            f.face('plain', box(0, g - .6, f.L, up), -1.3, (.30, .31, .31)); f.face('darkglass', box(.4, g, f.L - .4, up - .3), -1.25, PANE)      # a whole storey of glass: no rooms and curtains from parts/windows
            for l in range(n + 1): z = g + s['shop'] + l*st; f.box(s['mat'], 0, f.L, z - .34, z + .16, -1.3, .04, s['wall']); l < n and (f.box('plain', .3, f.L - .3, z + 1.02, z + 1.07, -.08, -.02, DARK), [f.box('plain', y - .012, y + .012, z + .16, z + 1.02, -.06, -.035, DARK, ends=False, under=False) for y in np.arange(.3, f.L, .16)])
            for y in np.linspace(.2, f.L - .2, max(2, round(f.L/6.4) + 1)): f.box(s['mat'], y - .2, y + .2, g - .6, up + .3, -1.3, .05, s['wall'], under=False)
            f.box(s['mat'], 0, f.L, up, up + 1., -.3, .04, s['wall']); continue
        low = street(f, g, *s['street'], s['sur']) if s['street'] and f.o[0] > .7 and f.L > 3 else []
        f.face(s['mat'], shape.difference(shapely.union_all([*low, *[Polygon(h) for h, _ in H]])) if H else shape, 0, s['wall'])
        for h, kind in H:
            opening(f, h, 'window', PANE, .2, s['frame'] if kind != 'shop' else DARK)
            if s['sur'] and kind != 'shop': f.surround('plain', h, .16, .04, s['sur'])
            if kind == 'door': y0, z0, y1, _ = Polygon(h).bounds; f.box('plain', y0 - .3, y1 + .3, z0 - .16, z0 - .02, 0, .55, s['sur'] or WHITE); f.box('plain', y0 - .28, y1 + .28, z0 + .92, z0 + .96, .5, .54, DARK); [f.box('plain', y - .01, y + .01, z0 - .02, z0 + .92, .51, .53, DARK, ends=False, under=False) for y in np.arange(y0 - .28, y1 + .3, .13)]
        for z, h, o in ((g + s['shop'] - .2, .3, .1), (up - .15, .45, .28))[not n:]: f.box('plain', 0, f.L, z, z + h, 0, o, s['sur'] or s['wall'])
    if s['roof']:      # tiled hip by insetting the plan
        a = min(3., .75*shapely.maximum_inscribed_circle(P).length); h = 2.9*a/3      # small houses: the slopes must not cross
        for p, q in zip(c, c[1:]):
            d = (q - p)/max(1e-6, np.hypot(*(q - p))); o = np.array([-d[1], d[0]])
            if np.hypot(*(q - p)) > 1: e = [np.r_[p, up + .2], np.r_[q, up + .2], np.r_[q + (o - d)*a, up + h], np.r_[p + (o + d)*a, up + h]]; m.quad('clay', *e, col=s['roof'])
        m.flat('clay', P.buffer(.05 - a, join_style='mitre'), up + h, s['roof'])
    else: m.flat('plain', P, up, (.36, .35, .33)); [[Front(m, q, p).box('plain', 0, np.hypot(*(q - p)), up, up + 1., -.25, 0, s['wall'], ends=False, under=False)] for p, q in zip(c, c[1:]) if np.hypot(*(q - p)) > .5 and not m.light]
BLOCKS = {100545041: dict(wall=K('#3a3a3c'), storey=3.4, shop=4.2, w=2.2, h=1.8, every=2.6, sur=None), 696458614: dict(band=1, mat='plain', wall=K('#d9dad6'), storey=3.4), 96358484: dict(wall=K('#b9b9b2'), storey=4., arched=.35, h=2.1), 9679525: dict(wall=K('#d8b04a'), storey=3.5, balcony=1, roof=(.92, .60, .45), sur=(.72, .68, .58)), 9679524: dict(wall=K('#aeb6bd'), storey=4., arched=.5, h=2.2, w=1.5, every=3.3, balcony=1), 96358478: dict(wall=K('#d8cba8'), storey=3.4, w=1.25, h=1.95, every=2.6, balcony=1, roof=(.92, .60, .45), sur=(.74, .70, .61), street=('wswhwssw', 2.6, {0: (3, K('#24463a'), K('#c9c2ae')), 4: (2, K('#6a2326'), None), 6: (2, K('#27374a'), K('#8c3a34'))})), 696458611: dict(wall=K('#a9adb0'), storey=3.7, arched=.45, h=2.0, every=3.0), 96358437: dict(wall=K('#d6cdb8'), storey=3.5, balcony=1),
    996748135: dict(wall=K('#cfc3ac'), storey=3.2, w=1.9, h=1.9, every=2.9, sur=None), 830436884: dict(wall=K('#d5cbb6'), storey=3.2, w=1.9, h=1.9, every=2.9, sur=None), 244350060: dict(wall=K('#cfc3ac'), storey=3.2, w=1.9, h=1.9, every=2.9, sur=None), 98390322: dict(wall=K('#c9b08a'), storey=3.4), 98390336: dict(wall=K('#d9d2c4'), storey=3.3),
    430399069: dict(wall=K('#c69a4c'), storey=3.4, shop=3.6, h=1.6, w=1.8, sur=K('#e2ddd0'), frame=WHITE), 714614150: dict(wall=K('#dcdad4'), storey=3.4, shop=3.), 1151175360: dict(wall=K('#a3322c'), storey=4.4, shop=0, sur=None, w=2.2, h=2.2, every=4.), 243066630: dict(wall=K('#e0dccf'), storey=3.4, shop=3.4), 243066631: dict(wall=K('#d8c9a4'), storey=3.4, shop=3.4), 243066629: dict(wall=K('#c9ccc9'), storey=3.4, shop=3.4)}
if __name__ == '__main__':      # every wall looks away from the middle, every roof up; holes are really open
    m = Model(); ring = [(0, 0), (20.8, 0), (20.8, 15), (0, 15)]; shed(m, ring, (0, 0), (20.8, 0), 10.4, 2, 0., holes=port(DARK)); T, N = (np.concatenate([q[i] for q in m.p['plaster']]) for i in range(2)); c = T.mean(1) - (10.4, 7.5, 0); assert (np.einsum('ij,ij->i', c[:, :2], N[:, 0, :2]) > 0).all(); R = m.p['clay']; assert all((q[1][:, 0, 2] > .8).all() for q in R); z = np.concatenate([q[0] for q in R]).reshape(-1, 3)[:, 2]; assert abs(z.max() - 7.15) < .01 and abs(z.min() - 5.25) < .1
    area = sum(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()/2 for t, *_ in m.p['plaster']); full = 2*(20.8*6.75) + 2*15*5.8; assert full - 90 < area < full - 40, (area, full); print('builds fine', m.count())
