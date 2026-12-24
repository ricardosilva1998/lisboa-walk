# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything that stands on our ground. Each maker(m, fine) fills a Model of parts/terreiro_do_trigo/kit.py; WALLS and POSTS are what one bumps into.
River station with its tower, canopies, ferry pier, footbridge, railway station and line, tile walls, naval association, dock with jetties, filling station, promenade things, trees (as copies), boats (copies)."""
import json, math
import numpy as np, shapely
from scipy.spatial import ConvexHull
from shapely.geometry import LineString, Point, Polygon, box
from study import HERE, ROOT
import floors as F, osm
import kit
from kit import MATS, Front, Model, beam, lathe
from floors import PLAT_Z, height, line
P = ROOT / 'parts'; ONE = (1, 1, 1)
MATS.update(swim=MATS['plain'], white_wall=((1.42, 1.56, 2.06), *MATS['plaster'][1:]), bank=(ONE, .85, HERE / 'tex/bank_c.webp', HERE / 'tex/bank_n.webp', 5), paint=(ONE, .8, None, MATS['plaster'][3], 2.6), rib=(ONE, .6, HERE / 'tex/rib_c.webp', None, 1), clear=((.80, .88, .88), .08, None, None, 1, 'both', .5), boulder=(ONE, .75, P / 'maat/tex/stone_c.webp', P / 'maat/tex/stone_n.webp', 1.3), lawn=(ONE, .95, HERE / 'tex/lawn_c.webp', HERE / 'tex/lawn_n.webp', 5), concrete=(ONE, .9, P / 'docas/tex/concrete_c.webp', P / 'docas/tex/concrete_n.webp', 4), plank=(ONE, .8, P / 'docas/tex/plank_c.webp', P / 'docas/tex/plank_n.webp', 2.5),
    ballast=(ONE, .95, P / 'ccb/tex/ballast_c.webp', P / 'ccb/tex/ballast_n.webp', 2), panel=(ONE, .25, HERE / 'tex/panel_c.webp', None, 1), mesh=((.55, .58, .56), .6, P / 'ccb/tex/mesh_c.webp', None, .5, 'both', .35), steps=MATS['calcada'], platform=MATS['slab'], edge=MATS['kerb'], path=MATS['asphalt'], deck=(ONE, .8, P / 'docas/tex/concrete_c.webp', None, 4), dark=((.02, .022, .025), .5, None, None, 1), steel=(ONE, .35, None, None, 1))
WALLS, POSTS = [], []
WHITE, CREAM, GREY, RED, TILE = (.74, .73, .69), (.72, .66, .50), (.42, .43, .43), (.22, .035, .03), (.95, .62, .42)
def bump(a, b, z0, z1): WALLS.extend([[round(float(v), 2) for v in (*p[:2], *q[:2], z0, z1)] for p, q in ((a, b), (b, a))])
def ground(x, y, top=-4., d=-6.65): h = height(x, y, top); return h[0] if h else d
def frame(o, a):
    """Local (u, v) of a building to metres; a = direction of u in degrees."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return lambda u, v: (o[0] + u*c - v*s, o[1] + u*s + v*c)
def house(m, ring, z0, z1, mat='white_wall', col=WHITE, win=None, roof='plain', rcol=(.38, .37, .35), edge=.25, solid=True, base=None):
    """Block with real openings on every side longer than one bay. win: (width, height, sill above z0, bay)."""
    r = np.array(shapely.geometry.polygon.orient(Polygon(ring)).exterior.coords)
    for a, b in zip(r, r[1:]):
        f = Front(m, a, b); holes = []
        if win and f.L > win[3]*1.05:
            n = int(f.L/win[3]); g = f.L/n; holes = [[(g*(i + .5) - win[0]/2, z0 + win[2]), (g*(i + .5) + win[0]/2, z0 + win[2]), (g*(i + .5) + win[0]/2, z0 + win[2] + win[1]), (g*(i + .5) - win[0]/2, z0 + win[2] + win[1])] for i in range(n)]
        f.wall(mat, z0 - .3, z1, holes, col, .16)
        if not m.light:
            for h in holes: f.bars('white', h, max(1, round(win[0]/.55)), max(1, round(win[1]/.6)), -.12, .045); f.box('stone', h[0][0] - .08, h[1][0] + .08, h[0][1] - .08, h[0][1], 0, .07, (.8, .78, .72))
            f.box(mat if edge else 'plain', -.06, f.L + .06, z1 - edge, z1 + .05, -.2, .1, col)
            if base: f.box('stone', 0, f.L, z0 - .3, z0 + base, 0, .04, (.55, .53, .5))
        if solid: bump(a, b, z0 - .5, z1)
    if roof: m.flat(roof, Polygon(ring), z1 - .12, rcol)
def slab(m, ring, z0, z1, col=WHITE, mat='plain'): m.prism(mat, ring, z0, z1, col, bottom=True)
def rail(m, pts, h=1.05, col=(.72, .72, .70), gap=1.8, net=True, solid=True, r=.028, fine=True):
    """Railing along pts (x, y, z of the floor); net: three bars between top and bottom, else one. Netting broke up into patches from afar."""
    P_ = np.array(pts, float)
    for a, b in zip(P_, P_[1:]):
        L = np.linalg.norm(b - a)
        if L < .05: continue
        if solid: bump(a, b, min(a[2], b[2]) - .1, max(a[2], b[2]) + h)
        if not fine: continue
        up = np.array((0, 0, h)); beam(m, 'steel', a + up, b + up, r, col, 4); beam(m, 'steel', a + up*.12, b + up*.12, r*.7, col, 3)
        for t in np.arange(0, L + .01, gap): p = a + (b - a)*min(1, t/L); beam(m, 'steel', p - (0, 0, .05), p + up, r, col, 4)
        for t in ((.33, .54, .76) if net else (.55,)): beam(m, 'steel', a + up*t, b + up*t, r*.6, col, 3)
def fence(m, pts, h=1.9, col=(.10, .22, .15), fine=True, gap=2.5, solid=True, top=-4.):
    l = shapely.segmentize(LineString(pts), 12); Q = [(x, y, ground(x, y, top)) for x, y in l.coords]; rail(m, Q, h, col, gap, True, solid, .025, fine)
GLYPH = dict(B=[((0, 0), (0, 1)), ((0, 1), (.5, 1)), ((0, .5), (.5, .5)), ((0, 0), (.5, 0)), ((.55, .05), (.55, .45)), ((.5, .55), (.5, .95))], E=[((0, 0), (0, 1)), ((0, 1), (.55, 1)), ((0, .5), (.45, .5)), ((0, 0), (.55, 0))], L=[((0, 0), (0, 1)), ((0, 0), (.55, 0))], M=[((0, 0), (0, 1)), ((.7, 0), (.7, 1)), ((0, 1), (.35, .45)), ((.7, 1), (.35, .45))])
GLYPH['É'] = GLYPH['E'] + [((.24, 1.14), (.36, 1.19))]
def smooth(m, mat, c):      # round bodies without edges: normals of the last lathe point away from its axis
    T, n, uv, col = m.p[mat][-1]; r = T[..., :2] - np.array(c[:2]); r = r/(np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9); k = np.linalg.norm(n[..., :2], axis=-1, keepdims=True); m.p[mat][-1] = (T, np.where(np.abs(n[..., 2:]) < .5, np.concatenate([r*k, n[..., 2:]], -1), n), uv, col)
for k_, v_ in {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}.items(): GLYPH[k_] = [dict(a=((0, 1), (.55, 1)), b=((.55, .5), (.55, 1)), c=((.55, 0), (.55, .5)), d=((0, 0), (.55, 0)), e=((0, 0), (0, .5)), f=((0, .5), (0, 1)), g=((0, .5), (.55, .5)))[c] for c in v_]
def letters(f, word, y, z, s, col=(.03, .03, .03), step=.85, down=False, o=.03, wide=1., w_=.075):
    for i, c in enumerate(word):
        yy, zz = (y, z - i*step*s) if down else (y + i*step*s, z)
        for (a, b), (c_, d) in GLYPH[c]:
            p, q = np.array((yy + a*s*wide, zz + b*s)), np.array((yy + c_*s*wide, zz + d*s)); w = (q - p)/np.linalg.norm(q - p); n = np.array((-w[1], w[0]))*w_*s; w = w*w_*s; f.face('plain', Polygon([p - w - n, q + w - n, q + w + n, p - w + n]), o, col)
# ---------- river station
ST = frame((-5555.4, -392.0), -5.13)
def river_station(m, fine):
    z0 = -6.6; R = lambda u0, u1, v0, v1: [ST(u0, v0), ST(u1, v0), ST(u1, v1), ST(u0, v1)]; w = (1.5, 1.5, 1.0, 2.9)
    house(m, R(0, 14, 0, 8.3), z0, -3.15, mat='paint', col=(.80, .79, .76), win=w, base=.35); house(m, R(14, 42.6, 0, 8.4), z0, -3.0, mat='paint', col=(.80, .79, .76), win=w, roof=None, base=.35); house(m, R(14.5, 27.5, 8.4, 11.6), z0, -3.1, mat='paint', col=(.80, .79, .76), win=(1.1, 2.1, .1, 2.6), base=None)
    e, h = .55, -1.05; a, b, c, d = [(*ST(*q), -3.0) for q in ((14 - e, -e), (42.6 + e, -e), (42.6 + e, 8.4 + e), (14 - e, 8.4 + e))]; r0, r1 = (*ST(18.2, 4.2), h), (*ST(38.4, 4.2), h)      # hipped roof of orange tiles
    for q in ((a, b, r1, r0), (c, d, r0, r1)): m.quad('clay', *q, col=TILE)
    m.tris('clay', [[b, c, r1], [d, a, r0]], TILE)
    for p, q in ((a, b), (b, c), (c, d), (d, a)): m.quad('plain', (*p[:2], -3.18), (*q[:2], -3.18), q, p, WHITE)
    m.flat('plain', Polygon([p[:2] for p in (a, b, c, d)]), -3.18, WHITE, False)
    m.prism('paint', R(-.35, 14, -.35, 8.65), -3.36, -3.08, WHITE, bottom=True, topmat='plain', topcol=(.38, .37, .35))      # cornice of the low part (photo 1780)
    if fine:
        [beam(m, 'clay', p, q, .09, TILE, 5) for p, q in ((a, r0), (d, r0), (b, r1), (c, r1), (r0, r1))]; o = (*ST(4.2, .1), z0); sides = 24
        for mat, prof in (('stone', [(1.19, 0), (1.19, .35)]), ('paint', [(1.15, .3), (1.15, .85), (1.24, .85), (1.24, .93), (1.05, .93)]), ('paint', [(1.05, 2.4), (1.45, 2.4), (1.45, 2.56), (0, 2.58)])): lathe(m, mat, prof, o, sides, (.55, .53, .5) if mat == 'stone' else WHITE); smooth(m, mat, o)
        lathe(m, 'glass', [(1.03, .93), (1.03, 2.4)], o, sides); smooth(m, 'glass', o); ring = [(o[0] + 1.08*math.cos(x), o[1] + 1.08*math.sin(x)) for x in np.arange(sides)*math.tau/sides]      # bay of tall windows with small panes
        for k, p in enumerate(ring): q = ring[(k + 1) % sides]; beam(m, 'white', (*p, z0 + .93), (*p, z0 + 2.4), .055 if k % 4 == 0 else .024, WHITE, 4); [beam(m, 'white', (*p, z0 + h_), (*q, z0 + h_), r_, WHITE, 4) for h_, r_ in ((.97, .05), (1.3, .022), (1.66, .022), (2.02, .022), (2.36, .05))]
    # tower with clock and lantern (photos 1780, 1800): 2.4 m wide, 4.5 times as high; the map's outline is its plinth's, too thick
    t = Polygon(line(1454137072)); c = np.array(t.centroid.coords[0]); fr = frame(c, -5.13); S = lambda k: [fr(-k, -k), fr(k, -k), fr(k, k), fr(-k, k)]; W_, TOP, g = 1.2, 3.4, 3.68; q = np.array(S(W_) + S(W_)[:1]); red, black = (.20, .03, .025), (.02, .02, .02)
    for i, (a, b) in enumerate(zip(q, q[1:])):
        f = Front(m, a, b); f.wall('paint', z0 - .3, TOP, (), WHITE); mid = f.L/2
        if fine: f.box('stone', -.04, f.L + .04, z0 - .3, z0 + .4, 0, .04, (.55, .53, .5))
        if i not in (0, 1, 3): continue
        for k in range(5):
            z = .56 - 1.04*k; f.face('plain', box(mid - .17, z + .16, mid + .17, z + .68), .02, (.05, .05, .055))
            if fine: f.bars('white', [(mid - .17, z + .16), (mid + .17, z + .16), (mid + .17, z + .68), (mid - .17, z + .68)], 1, 2, .035, .03, edge=.04); letters(f, 'BELÉM'[k], mid - (.35*1.15 if k == 4 else .275*1.45)*.76, z + .04, .76, red, o=.09, wide=1.45 if k < 4 else 1.15, w_=.07)
            else: f.face('plain', box(mid - .36, z, mid + .36, z + .84).difference(box(mid - .19, z + .14, mid + .19, z + .70)), .05, red)
        if fine:
            for k in range(1, 13): a_ = k*math.tau/12; n_ = str(k); letters(f, n_, mid + math.sin(a_)*.72 - (.055*len(n_) + .03*(len(n_) - 1)) - (.05 if n_ in ('1', '11') else 0), 2.45 + math.cos(a_)*.66 - .1, .2, black, .85, o=.06, w_=.10)
            for a_, l, w_ in ((5.1, .36, .05), (1.75, .56, .035)): v = np.array((math.sin(a_), math.cos(a_))); n = np.array((-v[1], v[0])); p = np.array((mid, 2.45)); f.face('plain', Polygon([p - v*.1 - n*w_, p + v*l - n*w_, p + v*l + n*w_, p - v*.1 + n*w_]), .07, black)
        bump(a, b, -8, 2)
    m.prism('paint', S(W_ + .5), TOP, g, WHITE, bottom=True); iron, bar = (.42, .45, .43), (.55, .58, .57)      # thin slab, cage of bars one sees through, neck, small lantern, mast
    if fine:
        cage = [(.78, 0), (.78, .75), (.66, 1.1), (.34, 1.42)]; pt = lambda r_, k, h_: (c[0] + r_*math.cos(k*math.tau/12), c[1] + r_*math.sin(k*math.tau/12), g + h_)
        for (r0_, h0), (r1_, h1) in zip(cage, cage[1:]):
            for k in range(12): beam(m, 'plain', pt(r0_, k, h0), pt(r1_, k, h1), .02, bar, 4); beam(m, 'plain', pt(r1_, k, h1), pt(r1_, k + 1, h1), .022, bar, 4)
        for h_ in (.04, .38): [beam(m, 'plain', pt(.78, k, h_), pt(.78, k + 1, h_), .02, bar, 4) for k in range(12)]
        lathe(m, 'plain', [(.05, 0), (.05, .55), (.17, .6), (.17, .95), (0, 1.0)], (*c, g), 8, iron); [beam(m, 'plain', pt(.27, k*1.5, 1.66), pt(.27, k*1.5, 2.2), .022, bar, 4) for k in range(8)]
        rail(m, [(*p, g) for p in S(W_ + .42) + S(W_ + .42)[:1]], 1.0, gap=.85, net=True, solid=False)
    else: lathe(m, 'plain', [(.7, 0), (.7, .75), (.34, 1.42)], (*c, g), 6, (.45, .52, .56)); lathe(m, 'plain', [(.2, 1.66), (.2, 2.2)], (*c, g), 6, (.45, .52, .56))
    lathe(m, 'plain', [(.36, 1.42), (.22, 1.5), (.22, 1.58), (.33, 1.66), (0, 1.67)], (*c, g), 8, iron); lathe(m, 'plain', [(.36, 2.2), (.36, 2.26), (.1, 2.48), (.025, 2.6), (.025, 3.3), (0, 3.32)], (*c, g), 8, iron)
def terrace(m, fine):
    """White parasols, tables and red chairs between the tower and the bank (photo 1800)."""
    fr = frame((-5574, -390.5), -5.1); R = np.random.default_rng(5)
    for i in range(5):
        for j in range(2):
            x, y = fr(i*3.7 + R.normal(0, .12), j*3.6 + R.normal(0, .12)); z = ground(x, y); POSTS.append([round(x, 2), round(y, 2), .45, z - 1, z + 1.2]); q = [(x + 1.55*math.cos(a), y + 1.55*math.sin(a)) for a in np.arange(8)*math.tau/8 + .3]; beam(m, 'steel', (x, y, z), (x, y, z + 2.75), .03, (.6, .6, .58), 5 if fine else 3)
            for u, v in zip(q, q[1:] + q[:1]): t = [(*u, z + 2.15), (*v, z + 2.15), (x, y, z + 2.8)]; m.tris('paint', [t, t[::-1]], (.80, .79, .75)); k = [(*u, z + 1.98), (*v, z + 1.98), (*v, z + 2.15), (*u, z + 2.15)]; fine and (m.quad('paint', *k, col=(.80, .79, .75)), m.quad('paint', *k[::-1], col=(.80, .79, .75)))
            if not fine: continue
            lathe(m, 'plain', [(.24, 0), (.24, .05), (0, .06)], (x, y, z), 8, (.1, .1, .1)); lathe(m, 'plain', [(.40, .70), (.42, .72), (.40, .74), (0, .74)], (x, y, z), 12, (.62, .62, .60))
            for a in np.arange(4)*math.tau/4 + R.uniform(0, 1.5):
                d = np.array((math.cos(a), math.sin(a))); o = np.array((-d[1], d[0])); c = np.array((x, y)) + d*R.uniform(.72, .95); k = (.42, .035, .03); s = [tuple(c + d*u*.21 + o*v*.21) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.prism('plain', s, z + .42, z + .46, k, bottom=True); m.prism('plain', [tuple(c + d*u + o*v*.21) for u, v in ((.17, -1), (.21, -1), (.21, 1), (.17, 1))], z + .46, z + .86, k); [beam(m, 'plain', (*p, z), (*p, z + .43), .014, k, 3) for p in s]
def canopy(m, fine):
    """Red steel canopy from the river station along the bank to the two landing stages: ribbed light roof on beams, glass panes in red frames towards the road (map 155477752; photos 1800, 1803)."""
    p = Polygon(line(155477752)).buffer(0); z = -3.55; r = np.array(shapely.geometry.polygon.orient(p).exterior.coords); d = np.array((-5476.2 + 5532.6, -415.8 + 410.6)); d /= np.linalg.norm(d); n = np.array((-d[1], d[0])); o = np.array((-5532.6, -410.6))
    for h, up, col in ((z + .16, True, (.62, .62, .60)), (z, False, (.72, .72, .70))):
        for t in F.tri(p): uv = [[((q - o) @ d, (q - o) @ n) for q in t]]; T = np.c_[t, [h]*3]; m.tris('rib', [T if up else T[::-1]], col, uv if up else [uv[0][::-1]])
    for a, b in zip(r, r[1:]): m.quad('plain', (*a, z - .12), (*b, z - .12), (*b, z + .2), (*a, z + .2), RED)
    one = lambda g: max(getattr(g, 'geoms', [g]), key=lambda q: q.area); inner = one(p.buffer(-.7, join_style='mitre'))
    for s in np.arange(0, inner.exterior.length, 7. if fine else 14.):
        x, y = inner.exterior.interpolate(s).coords[0]; g = ground(x, y)
        if g < -7.2: continue
        beam(m, 'plain', (x, y, g - .1), (x, y, z), .07, RED, 6 if fine else 3); POSTS.append([round(x, 2), round(y, 2), .1, -8, z])
    L = np.array([(q - o) @ d for q in r]); N = np.array([(q - o) @ n for q in r])
    if fine:
        for u, v, lo, hi, most in ((d, n, L.min(), L.max(), 12.5), (n, d, N.min(), N.max(), 18.)):      # cross beams every 3.5 m in the strip and in its two wings
            for s in np.arange(lo + .4, hi, 3.5):
                g = p.intersection(LineString([o + u*s - v*90, o + u*s + v*90]))
                for q in getattr(g, 'geoms', [g]):
                    if q.geom_type == 'LineString' and 1 < q.length < most: beam(m, 'plain', (*q.interpolate(.12).coords[0], z - .04), (*q.interpolate(q.length - .12).coords[0], z - .04), .10, RED, 4)
        for k in (.7, 2.1):      # purlins lengthwise
            for q in getattr(p.buffer(-k, join_style='mitre'), 'geoms', [p.buffer(-k, join_style='mitre')]): e = np.array(q.exterior.coords); [beam(m, 'plain', (*x, z - .05), (*y, z - .05), .055, RED, 4) for x, y in zip(e, e[1:])]
    A, B = np.array((-5526.9, -405.0)) - n*.7, np.array((-5466.2, -410.6)) - n*.7; k = int(math.dist(A, B)/3.5); e = (B - A)/k      # panes: two bays closed, one open to walk through
    for i in range(k):
        if i % 3 == 0 or i == k - 1: continue
        a, b = A + e*i, A + e*(i + 1); g = [ground(*a), ground(*b)]; bump(a, b, min(g) - .3, max(g) + 2.2)
        if not fine: continue
        lo, hi = [(*q, h + .12) for q, h in zip((a, b), g)], [(*q, h + 2.2) for q, h in zip((a, b), g)]; m.quad('clear', *lo, *hi[::-1]); beam(m, 'plain', *lo, .035, RED, 4); beam(m, 'plain', *hi, .035, RED, 4)
        for q, h in ((a, g[0]), ((a + b)/2, sum(g)/2), (b, g[1])): beam(m, 'plain', (*q, h - .1), (*q, h + 2.22), .035, RED, 4)
def ferry_pier(m, fine):
    """Floating steel landing stage with its bridge (photos 1777, 1800, 1803, 1832, 1839)."""
    z = -9.32; hull = [q for q in F.PONTOON if q[1] < -430]; m.prism('swim', hull, -11, z - .02, (.035, .033, .032), top=False); r = np.array(shapely.geometry.polygon.orient(Polygon(hull)).exterior.coords)
    a, b = np.array((*F.GANGWAY[0], -6.93)), np.array((-5539.2, -434.6, z)); o = np.array((.993, -.116, 0))*1.6
    for k in (1, -1):
        p, q = a + o*k, b + o*k; rail(m, [p, q], 1.1, (.72, .72, .7), 1.6, False, True, .04, fine)
        if fine: n = 9; [beam(m, 'steel', p + (q - p)*i/n + (0, 0, 1.1*(i % 2)), p + (q - p)*(i + 1)/n + (0, 0, 1.1*((i + 1) % 2)), .025, (.72, .72, .7), 3) for i in range(n)]
    for u, v in zip(r, r[1:]):
        if max(u[1], v[1]) > -434.9 and min(u[0], v[0]) < -5536 and max(u[0], v[0]) > -5544: continue
        rail(m, [(*u, z), (*v, z)], 1.05, (.75, .75, .73), 1.6, False, True, .03, fine)
    k = frame((-5532, -441.3), 5.2); house(m, [k(0, 0), k(8, 0), k(8, 3), k(0, 3)], z, z + 2.5, 'swim', (.30, .05, .04), (1.4, 1.1, .95, 1.9), rcol=(.35, .34, .33), edge=.15)
    for x, y in ((-5557.5, -444.5), (-5521.5, -434), (-5520.5, -447.3)): lathe(m, 'plain', [(.42, -4), (.42, 4.6), (0, 4.75)], (x, y, z), 12 if fine else 6, (.03, .028, .026))
    for x, y in ((-5570, -430), (-5508, -437), (-5497, -434.5)): m.prism('concrete', [(x - 1.6, y - 1.6), (x + 1.6, y - 1.7), (x + 1.7, y + 1.5), (x - 1.5, y + 1.6)], -12.5, -7.35, (.62, .6, .56)); lathe(m, 'plain', [(.28, 0), (.2, .3), (.33, .42), (0, .5)], (x, y, -7.35), 8, (.04, .04, .04))
    if fine:
        for a_, b_ in zip(r, r[1:]):
            for s in np.arange(1.5, math.dist(a_, b_) - 1, 3): p = a_ + (b_ - a_)*s/math.dist(a_, b_); d = (b_ - a_)/math.dist(a_, b_); n = np.array((d[1], -d[0])); lathe(m, 'dark', [(.42, -.12), (.5, 0), (.42, .12)], (*(p + n*.1), -9.75), 8)
PROPS = dict(lamp_two_arm=[], flood_mast=[], bench=[], bin=[], cycle_stand=[])      # (x, y, z, turn[, height]) for the shared models of parts/props/promenade.glb
def furniture(m, fine):
    """Benches facing the river, bins, cycle stands (photos 1558, 1800); keep clear of everything one bumps into, of roads and of the cycle path."""
    PROPS.update(bench=[], bin=[], cycle_stand=[]); hard = shapely.union_all([Point(p[:2]).buffer(p[2] + .7) for p in POSTS] + [LineString([w[:2], w[2:4]]).buffer(.8) for w in WALLS if w[4] < -5 and w[5] > -7]); l = LineString([c[:2] for c in F.CREST])
    def put(kind, p, d, a):
        z = [height(*(p + d*k), -5.9) for k in (-1.2, 0, 1.2)]
        if not all(h and h[1] in ('calcada', 'concrete', 'slab', 'path') for h in z) or max(h[0] for h in z) - min(h[0] for h in z) > .1 or hard.intersects(LineString([p - d*.9, p + d*.9])): return
        PROPS[kind].append((*p, z[1][0], a)); z = z[1][0]
        if kind == 'bin': POSTS.append([round(p[0], 2), round(p[1], 2), .3, z - 1, z + .9])
        else: w = .9 if kind == 'bench' else .37; bump(p - d*w, p + d*w, z - .5, z + .9)
    for i, s in enumerate(np.arange(22, l.length, 20.)):
        p, d, n = crest(s); a = math.atan2(-n[0], n[1]); put('bin' if i % 5 in (1, 3) else 'bench', p + n*3., d, a)
    for o, u, n in CYCLES:
        u = np.array(u)/math.hypot(*u); [put('cycle_stand', np.array(o) + u*k, np.array((-u[1], u[0])), math.atan2(u[0], -u[1])) for k in np.arange(n)*1.]
CYCLES = [((-5500, -387.5), (-1, .08), 5), ((-5511, -296), (.05, 1), 5)]
# ---------- footbridge
NORTH_OPEN = False      # True only in a release that also brings parts/belem_palace: their folded ramp (2.6 m wide) goes on here, without it one looks into 4 m of air
def north_end(l, r):
    """Railings across the north end of the deck: shut, or short pieces left and right of the ramp."""
    if not NORTH_OPEN: return [[l, r]]
    c, u = (l + r)/2, (r - l)/np.linalg.norm(r - l)*1.3; return [[l, c - u], [c + u, r]]
def footbridge(m, fine):
    def girder(l, w, d, solid=True, col=WHITE):
        t, L, R = F.ribbon(l, w); under = t[:, ::-1] - (0, 0, d); m.tris('plain', under, (.6, .6, .58))
        for E, s in ((R, 1), (L, -1)):
            for a, b in zip(E, E[1:]): q = [a - (0, 0, d), b - (0, 0, d), b + (0, 0, .12), a + (0, 0, .12)]; m.quad('plain', *(q if s > 0 else q[::-1]), col=col); m.quad('plain', *((q[1], q[0], q[3], q[2]) if s > 0 else (q[0], q[1], q[2], q[3])), col=(.5, .5, .48))
        return L, R
    g = F.ground0; L, R = girder(F.DECK, F.DECK_W, .95); skip = []
    st = F.stairs(g); mouth = [LineString([st[k][0][:2], st[k][1][:2]]).buffer(F.STAIRS[k][3]/2 + .15, cap_style='square') for k in st] + [LineString(F.RAMP[:2]).buffer(F.RAMP_W/2 + .1), Point(F.ROUND[0]).buffer(1.35)]; mouth = shapely.union_all(mouth)
    def rails(E, cut=None, h=1.15):
        e = LineString(E); q = e if cut is None else shapely.line_merge(e.difference(cut)); [rail(m, l.coords, h, (.78, .78, .76), 2., True, True, .03, fine) for l in getattr(q, 'geoms', [q]) if l.length > .3]
    rails(L, mouth); rails(R, mouth); [rail(m, q, 1.15, (.78, .78, .76), 1.5, True, True, .03, fine) for q in north_end(L[0], R[0])]
    rl = F.ramp(g); A_, B_ = girder(rl, F.RAMP_W, .35); join = Polygon(LineString([p[:2] for p in F.DECK]).buffer(F.DECK_W/2 - .1, cap_style='flat')); rails(A_, join); rails(B_, join)
    for k, l in st.items():
        t, L, R = F.ribbon(l, F.STAIRS[k][3]); n = round((l[0][2] - l[1][2])/.165); a, b = np.array(l[0]), np.array(l[1]); d = (b - a)[:2]/math.dist(a[:2], b[:2]); o = np.array((-d[1], d[0]))*F.STAIRS[k][3]/2; m.tris('plain', t[:, ::-1] - (0, 0, .3), (.6, .6, .58))
        for E, s in ((R, 1), (L, -1)): q = [E[0] - (0, 0, .32), E[1] - (0, 0, .32), E[1] + (0, 0, .12), E[0] + (0, 0, .12)]; m.quad('plain', *(q if s > 0 else q[::-1]), col=WHITE); m.quad('plain', *(q[::-1] if s > 0 else q), col=(.5, .5, .48))
        rails(L, join); rails(R, join)
        if fine:
            for i in range(n):      # treads a little above the slope one walks on
                p, q = a + (b - a)*i/n, a + (b - a)*(i + 1)/n; m.quad('concrete', (*(p[:2] - o), p[2] - .02), (*(q[:2] - o), p[2] - .02), (*(q[:2] + o), p[2] - .02), (*(p[:2] + o), p[2] - .02), (.8, .8, .78)); m.quad('plain', (*(q[:2] - o), q[2] - .02), (*(q[:2] + o), q[2] - .02), (*(q[:2] + o), p[2] - .02), (*(q[:2] - o), p[2] - .02), (.45, .45, .44))
    rs = F.round_stair(g); t, L, R = F.ribbon(rs, 2.); m.tris('plain', t[:, ::-1] - (0, 0, .25), (.6, .6, .58))
    for E, s in ((R, 1), (L, -1)):
        for a, b in zip(E, E[1:]): q = [a - (0, 0, .27), b - (0, 0, .27), b + (0, 0, .1), a + (0, 0, .1)]; m.quad('plain', *q, col=WHITE); m.quad('plain', *q[::-1], col=WHITE)
    under = join; rails(L[1:], None if True else under); rails(R[1:], None); lathe(m, 'concrete', [(.45, -.2), (.45, 5.4)], (-5521.2, -230.7, -6.4), 14 if fine else 6, (.85, .85, .82)); POSTS.append([-5521.2, -230.7, .5, -8, -1])
    for x, y, z in [(-5513.5, -181, -2.6), (-5517, -203.5, -2.2), (-5523.2, -243.3, -1.6), (-5526.3, -262.6, -1.3), (-5529.6, -283.5, -1.3), (-5531.6, -295.2, -1.3)] + [(*(np.array(a[:2])*(1 - t_) + np.array(b[:2])*t_), a[2]*(1 - t_) + b[2]*t_ - .35) for a, b in zip(rl, rl[1:]) if math.dist(a[:2], b[:2]) > 20 for t_ in (.22, .5, .78)]:      # legs
        h = ground(x, y)
        if z - h > .6: lathe(m, 'concrete', [(.32, -.1), (.32, z - h)], (x, y, h), 12 if fine else 5, (.85, .85, .82)); POSTS.append([round(x, 2), round(y, 2), .4, h - 1, z])
# ---------- railway
def _tracks():
    clip = F.OUT; one = lambda ids: max(getattr(q := shapely.line_merge(shapely.union_all([LineString(line(i)) for i in ids]).intersection(clip)), 'geoms', [q]), key=lambda l: l.length)
    A_, B_ = one((822995029, 1520884333)), one((822995028, 1520884332)); return A_, B_
TRACKS = _tracks(); MID = LineString([np.mean([TRACKS[0].interpolate(t, True).coords[0], TRACKS[1].interpolate(t if math.dist(TRACKS[0].coords[0], TRACKS[1].coords[0]) < 50 else 1 - t, True).coords[0]], 0) for t in np.linspace(0, 1, 90)])
if MID.coords[0][0] > MID.coords[-1][0]: MID = LineString(list(MID.coords)[::-1])      # runs west to east
def way(l, s): p, q = np.array(l.interpolate(max(0, s - 1)).coords[0]), np.array(l.interpolate(min(l.length, s + 1)).coords[0]); d = (q - p)/np.linalg.norm(q - p); return np.array(l.interpolate(s).coords[0]), d, np.array((-d[1], d[0]))
def bed(x, y): h = height(x, y, -6.2); return h[0] if h else -6.7
def railway(m, fine):
    """Two tracks, gauge 1.668, contact wire on portals (photos 1519, 1763, 1765). shortcut: our own plain track until parts/santos has its railway repeat."""
    for l in TRACKS:
        S = np.arange(0, l.length, 8. if fine else 40.); S = np.r_[S, l.length]; W = [way(l, s) for s in S]; Z = [bed(*w[0]) for w in W]
        for k in (-.87, .87):
            for (p, d, n), (q, e, o), a, b in zip(W, W[1:], Z, Z[1:]):
                u, v = p + n*k, q + o*k; c = (.32, .30, .28)
                if not fine: m.quad('plain', *((*(x + y_*.06*s), z + .1) for x, y_, s, z in ((u, n, -1, a), (v, o, -1, b), (v, o, 1, b), (u, n, 1, a))), col=c); continue
                m.quad('steel', *((*(x + y_*.036*s), z + .20) for x, y_, s, z in ((u, n, -1, a), (v, o, -1, b), (v, o, 1, b), (u, n, 1, a))), col=(.55, .54, .52))
                for s in (-1, 1): r = [(*(u + n*.036*s), a), (*(v + o*.036*s), b), (*(v + o*.036*s), b + .20), (*(u + n*.036*s), a + .20)]; m.quad('plain', *(r if s < 0 else r[::-1]), col=(.10, .055, .035))
        if fine:
            for s in np.arange(.3, l.length, .62):
                p, d, n = way(l, s); z = np.interp(s, S, Z) + .035; c = np.array((.36, .35, .33))*(.85 + .3*((s*7.3) % 1)); a, b = d*.12, n*1.25; q = [p - a - b, p + a - b, p + a + b, p - a + b]; m.quad('plain', *((*x, z) for x in q), col=c); m.quad('plain', (*q[1], z - .06), (*q[2], z - .06), (*q[2], z), (*q[1], z), c*.7); m.quad('plain', (*q[3], z - .06), (*q[0], z - .06), (*q[0], z), (*q[3], z), c*.7)
    prev = None
    for s in np.r_[np.arange(12, MID.length - 5, 46.)]:      # portals and wires
        p, d, n = way(MID, s); w = 6.6 if -5540 < p[0] < -5240 else 4.6
        if math.dist(p, (-5527, -266)) < 9: s += 12; p, d, n = way(MID, s)
        if -5180 < p[0] < -5150: s += -5150 - p[0]; p, d, n = way(MID, s)      # MAAT's footbridge passes here
        zt = -.55; c = (.34, .36, .37); feet = [p - n*w, p + n*w]; hang = []
        for q in feet: g = ground(*q, -5.2, -6.6); beam(m, 'steel', (*q, g - .1), (*q, zt + .9), .11 if fine else .13, c, 4); POSTS.append([round(q[0], 2), round(q[1], 2), .2, g - 1, zt])
        beam(m, 'steel', (*feet[0], zt), (*feet[1], zt), .09, c, 4)
        for l in TRACKS: q = np.array(l.interpolate(l.project(Point(p))).coords[0]); hang.append(q); fine and beam(m, 'steel', (*q, zt), (*q, zt - .55), .035, c, 4); fine and beam(m, 'plain', (*q, zt - .15), (*q, zt - .4), .07, (.12, .06, .04), 6)
        if fine: beam(m, 'steel', (*feet[0], zt + .9), (*hang[0], zt), .03, c, 3); beam(m, 'steel', (*feet[1], zt + .9), (*hang[1], zt), .03, c, 3)
        if prev and fine:
            for a, b in zip(prev, hang):
                top = lambda t: (*(a + (b - a)*t), zt - .5 - 1.1*(1 - (2*t - 1)**2)*.55); low = lambda t: (*(a + (b - a)*t), zt - 1.35)
                for i in range(6): beam(m, 'dark', top(i/6), top((i + 1)/6), .011, n=3); i and beam(m, 'dark', top(i/6), low(i/6), .006, n=3)
                beam(m, 'dark', low(0), low(1), .011, n=3)
        prev = hang
    # low walls and fences between tracks and avenues, outside the platforms
    for side in (-1, 1):
        for a in np.arange(0, MID.length - 1, 12.):
            q = []
            for s in (a, min(a + 12, MID.length)): p, d, n = way(MID, s); q.append(p + n*side*5.05)
            if any(P_.distance(Point(v)) < 2.6 for P_ in (F.PLAT_N, F.PLAT_S) for v in q): continue
            rail(m, [(*v, ground(*v, -5.9)) for v in q], 1.15, (.12, .24, .17), 2.4, True, True, .025, fine)
def station(m, fine):
    ring = line(98486707); house(m, ring, -6.45, -2.05, 'white_wall', col=CREAM, win=(2.6, 1.0, 2.0, 4.6), base=.9)
    t = [(-5418.6, -275.6), (-5422.3, -274.8), (-5423.2, -279.5), (-5419.5, -280.3)]; house(m, t, -6.45, 1.2, col=CREAM, base=.9)      # square tower
    if fine:
        r = np.array(shapely.geometry.polygon.orient(Polygon(t)).exterior.coords); [letters(Front(m, a, b), 'BELÉM', .75, -.6, .42, step=.9) for a, b in zip(r, r[1:])]; rail(m, [(*p, 1.2) for p in r], .8, gap=1.2, net=False, solid=False); c = Polygon(t).centroid; [beam(m, 'steel', (c.x + d, c.y, 1.1), (c.x + d, c.y, 4.3), .06, WHITE, 6) for d in (-.4, .1, .6)]
    house(m, line(1245997752), -6.45, -1.9, col=CREAM, win=(1.6, .6, 3.0, 5.2), base=.5)      # substation
    for i, z, n in ((1471093994, -2.95, 1), (1471093995, -3.0, 1), (1471093996, -2.75, 0)):      # white platform roofs
        r = line(i)[:4]; r = [np.array(p) for p in r]; slab(m, r, z, z + .28, (.78, .78, .76)); L = max((math.dist(a, b), k) for k, (a, b) in enumerate(zip(r, r[1:] + r[:1])))[1]; a, b, c, d = [r[(L + k) % 4] for k in range(4)]; k = max(2, round(math.dist(a, b)/3.6))
        back = (a, b) if (a[1] > d[1]) == (i != 1471093995) else (d, c); front = (d, c) if back[0] is a else (a, b)
        for t_ in np.linspace(.03, .97, k + 1):
            p = back[0] + (back[1] - back[0])*t_; q = front[0] + (front[1] - front[0])*t_; p = p + (q - p)*.12; beam(m, 'steel', (*p, PLAT_Z - .05), (*p, z), .06, (.62, .63, .62), 4 if fine else 3); POSTS.append([round(p[0], 2), round(p[1], 2), .1, PLAT_Z - 1, z]); fine and beam(m, 'steel', (*p, z - .05), (*(p + (q - p)*.9), z - .02), .045, (.62, .63, .62), 4)
            if fine and t_ < .9:      # benches between the posts
                e = (back[1] - back[0])/np.linalg.norm(back[1] - back[0]); w = (q - p)/np.linalg.norm(q - p); s = p + e*.9 + w*.15; m.prism('plain', [tuple(s), tuple(s + e*1.7), tuple(s + e*1.7 + w*.42), tuple(s + w*.42)], PLAT_Z + .4, PLAT_Z + .47, (.05, .05, .055), bottom=True); m.prism('plain', [tuple(s), tuple(s + e*1.7), tuple(s + e*1.7 + w*.05), tuple(s + w*.05)], PLAT_Z + .5, PLAT_Z + .9, (.05, .05, .055))
    for P_, side in ((F.PLAT_N, 1), (F.PLAT_S, -1)):      # railing at the back, a pale line and a warning strip at the edge
        ends = (-5531.5, -5336) if side > 0 else (-5514.6, -5248.3); xs = np.arange(ends[0] + 1.5, ends[1] - 1, 3.); hut = shapely.union_all([Polygon(line(i)).buffer(.3) for i in (98486707, 1245997752)] + [LineString([F.STAIRS[k][0], F.STAIRS[k][1]]).buffer(1.5) for k in ('north', 'south')])
        B_, E_ = [], []
        for x in xs:
            c = P_.intersection(LineString([(x, -500), (x, -100)]))
            if c.is_empty: continue
            ys = c.bounds[1], c.bounds[3]; B_.append((x, ys[1] - .15 if side > 0 else ys[0] + .15)); E_.append((x, ys[0] if side > 0 else ys[1]))
        z = lambda x: PLAT_Z if side < 0 and x < -5400 else -6.5 + (PLAT_Z + 6.5)*min(1, max(0, min(x - ends[0], ends[1] - x)/9))
        for a, b in zip(B_, B_[1:]):
            if not hut.intersects(LineString([a, b])): rail(m, [(*a, z(a[0])), (*b, z(b[0]))], 1.05, (.72, .73, .72), 1.6, False, True, .03, fine)
        for a, b in zip(E_, E_[1:]):
            bump((a[0], a[1]), (b[0], b[1]), PLAT_Z - .2, PLAT_Z + 1)
            if fine:
                for o0, o1, c in ((.02, .42, (.70, .69, .65)), (.55, .95, (.30, .29, .27)), (1.0, 1.12, (.46, .38, .15))): m.quad('plain', *((x, y + side*o, z(x) + .008) for (x, y), o in ((a, o0), (b, o0), (b, o1), (a, o1))[::side]), col=c)
# ---------- park: two half-round tile walls
DISCS = [((-5583, -303), 12.), ((-5574, -322), 40.)]
def tile_walls(m, fine):
    for k, (c, a) in enumerate(DISCS):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)))); R_ = 4.7; z = ground(*c); f = Front(m, np.array(c) - d*R_, np.array(c) + d*R_); A_ = np.linspace(0, math.pi, 25 if fine else 13); D = Polygon([(R_ - R_*math.cos(t), 4.45*math.sin(t)) for t in A_]).difference(box(R_ - 2.3, -1, R_ - 1.1, 2.35)); b = Front(m, f.at(2*R_, 0)[:2], f.at(0, 0)[:2]); w = .2
        for g in kit.tri(D):
            uv = [[(y/(2*R_), h/4.5) for y, h in g]]; m.tris('panel' if k == 0 else 'white_wall', [[f.at(y, z + h, w) for y, h in g]], ONE if k == 0 else WHITE, uv if k == 0 and fine else None); m.tris('white_wall' if k == 0 else 'panel', [[b.at(2*R_ - y, z + h, w) for y, h in g[::-1]]], WHITE if k == 0 else ONE, None if k == 0 or not fine else [[(y/(2*R_), h/4.5) for y, h in g[::-1]]])
        e = np.array(D.exterior.coords)
        for p, q in zip(e, e[1:]): v = [f.at(p[0], z + p[1], w), f.at(q[0], z + q[1], w), f.at(q[0], z + q[1], -w), f.at(p[0], z + p[1], -w)]; m.quad('white_wall', *v, col=WHITE); m.quad('white_wall', *v[::-1], col=WHITE)
        for y0, y1 in ((0, R_ - 2.3), (R_ - 1.1, 2*R_)): bump(f.at(y0, 0), f.at(y1, 0), z - 1, z + 3)
# ---------- naval association, halls, kiosks
def halls(m, fine):
    W_ = lambda i: osm.line(i); z = -6.65; blue, pale = (.34, .38, .42), (.60, .61, .60)
    big = [(-5880, -298), (-5879.5, -293), (-5894, -292), (-5898, -330), (-5906, -329.3), (-5906.4, -336), (-5899, -336.3), (-5884, -338)]; house(m, big, z, 2.7, 'concrete', (.80, .84, .88), (1.8, 1.5, 1.2, 4.4), base=.4)
    house(m, [(-5884, -338), (-5899, -336.5), (-5901, -359), (-5903, -367), (-5887, -368), (-5886, -364)], z, 2.1, 'concrete', (.95, .96, .97), (2.2, 1.6, 1.1, 5.), base=.4); house(m, [(-5880, -299), (-5884, -338), (-5852, -340.6), (-5851, -338), (-5863.6, -337), (-5862, -323), (-5870, -322), (-5868.6, -312), (-5861, -312), (-5860, -300)], z, -2.5, 'white_wall', pale, (1.8, 1.2, 1.4, 5.5), rcol=(.45, .30, .22))
    house(m, [(-5886, -364), (-5884, -338.3), (-5852, -340.8), (-5852, -348), (-5843, -349), (-5842, -340.4), (-5827, -341.4), (-5828, -354), (-5857, -352), (-5857, -367)], z, -2.6, 'white_wall', (.70, .70, .66), (1.6, 1.4, 1.2, 4.6)); house(m, [(-5827, -341.2), (-5818, -342), (-5819, -355), (-5828, -354)], z, -4.1, 'white_wall', WHITE, (1.4, 1.2, 1.2, 3.8), rcol=TILE, roof='clay')
    n, s = [(-5892, -268), (-5891, -260), (-5765, -271), (-5766, -284), (-5773, -283), (-5773, -288), (-5845, -282), (-5844, -272)], None      # long halls for boats: roller doors all along
    house(m, n, z, -1.3, 'white_wall', (.66, .66, .62), (3.2, 3.0, .15, 5.4), rcol=(.40, .41, .41)); house(m, [(-5940.2, -243.5), (-5940.9, -251.4), (-5928.7, -252.5), (-5927.9, -244.7)], -6.65, -3.45, 'white_wall', WHITE, (2.6, 1.7, .7, 3.9))
    k = line(1053294281)[:4]; house(m, k, -6.55, -3.0, 'plain', (.70, .70, .68), (2.6, 2.3, .2, 3.1), rcol=(.6, .6, .58)); r = Polygon(k).buffer(1.3, join_style='mitre'); slab(m, list(r.exterior.coords)[:-1], -3.0, -2.8, WHITE)
    # filling station: roof on four legs, two pumps, hut
    r = line(155477753)[:4]; slab(m, r, -1.95, -1.3, (.78, .78, .76)); c = np.mean(r, 0)
    for p in r: q = c + (np.array(p) - c)*.62; beam(m, 'plain', (*q, -7), (*q, -1.9), .16, WHITE, 6); POSTS.append([round(q[0], 2), round(q[1], 2), .2, -8, -2])
    house(m, line(297713682)[:4], -6.85, -4.2, 'white_wall', WHITE, (1.2, 1.1, 1., 1.9))
    if fine:
        for d in (-3.2, 3.2): x, y = c[0] + d, c[1] + .3; m.prism('plain', [(x - .5, y - .28), (x + .5, y - .28), (x + .5, y + .28), (x - .5, y + .28)], -6.75, -5.0, (.62, .62, .60)); m.prism('dark', [(x - .4, y - .3), (x + .4, y - .3), (x + .4, y + .3), (x - .4, y + .3)], -5.7, -5.2); POSTS.append([round(x, 2), round(y, 2), .5, -8, -5])
    for i, w in osm.W.items():
        if w.get('tags', {}).get('barrier') == 'fence' and len(line(i)) > 1 and F.LAND.buffer(-.5).contains(LineString(line(i)).centroid) and line(i)[0][0] < -5700:
            q = LineString(line(i)).difference(shapely.union_all([LineString(line(j)).buffer(3) for j, v in osm.W.items() if v.get('tags', {}).get('highway') in ('service', 'cycleway', 'living_street') and LineString(line(j)).distance(F.LAND) < 1]))      # open where a road goes through
            for l in getattr(q, 'geoms', [q]): l.length > 1 and fence(m, l.coords, 1.9, (.40, .42, .42), fine)
# ---------- bank and promenade
def crest(s):
    l = LineString([c[:2] for c in F.CREST]); p, d, n = way(l, s); return p, d, -n if (F.WATERSIDE.contains(Point(p + n))) else n      # n looks inland
def promenade(m, fine):
    R = np.random.default_rng(3); l = LineString([c[:2] for c in F.CREST]); end = l.project(Point(-5986, -370.3)); heads = shapely.union_all([Polygon(h).buffer(2) for h, _ in F.HEADS])
    if fine:      # loose black rocks at the foot
        shapes = []      # blunt broken boulders: hulls of scattered points, the top cut off on a slant
        for _ in range(4):
            v = R.normal(size=(13, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.minimum(v[:, 2], .42 + v[:, 0]*R.uniform(-.25, .25) + v[:, 1]*R.uniform(-.25, .25)); h = ConvexHull(v); I = h.simplices.copy(); turn = np.einsum('ij,ij->i', np.cross(v[I[:, 1]] - v[I[:, 0]], v[I[:, 2]] - v[I[:, 0]]), h.equations[:, :3]) < 0; I[turn] = I[turn][:, ::-1]; shapes.append(v[I])
        for s in np.arange(1, l.length - 1, .26):
            p, d, n = crest(s); w = 1 if s < end else .62; o = R.normal(8.15, .42)*w; q = p - n*o + d*R.uniform(-.5, .5)
            if R.random() > .62 + .38*math.sin(s*.9 + 2*math.sin(s*.23)) or heads.contains(Point(q)) or F.FUEL.buffer(1).contains(Point(q)): continue      # in clumps
            z = np.interp(o/w, [a for a, _ in F.PROFILE], [b for _, b in F.PROFILE]) + np.interp(s, *zip(*[(l.project(Point(c[:2])), c[2]) for c in F.CREST])); k = R.uniform(.14, .30) if R.random() < .75 else R.uniform(.3, .55); a = R.uniform(0, 6.3); T = shapes[R.integers(4)]*k*(1.15, R.uniform(.75, 1.), R.uniform(.6, .85)) @ np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1)))
            N = T/np.linalg.norm(T, axis=2, keepdims=True); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; N = N*.45 + g[:, None]*.55; N /= np.linalg.norm(N, axis=2, keepdims=True); m.tris('boulder', T + (*q, z + k*.16), np.array((.115, .105, .085))*R.uniform(.6, 1.4), None, N)
    for s in np.arange(14, end, 31.):      # tall lamps with two arms, their back to the river road (photos 1779, 1804)
        p, d, n = crest(s); q = p + n*4.4; h = height(*q, -5)
        if h is None: continue
        g = (.42, .43, .43); z = h[0]; POSTS.append([round(q[0], 2), round(q[1], 2), .16, z - 1, z + 9]); PROPS['lamp_two_arm'].append((*q, z, math.atan2(-n[0], n[1])))
        if fine: continue      # near: parts/props
        beam(m, 'steel', (*q, z - .1), (*q, z + 10.5), .085 if fine else .1, g, 6 if fine else 3)
        for k in (-1, 1): e = q + n*k*1.7; beam(m, 'steel', (*q, z + 10.4), (*e, z + 10.6), .045, g, 4); fine and m.prism('steel', [tuple(e - d*.16 - n*.42), tuple(e + d*.16 - n*.42), tuple(e + d*.16 + n*.42), tuple(e - d*.16 + n*.42)], z + 10.55, z + 10.68, g, bottom=True)
    for s in (70, 205, 330, 455, 560):      # tapering stone lamp with a round disc in the edge of the bank (photo 1905)
        p, d, n = crest(s); q = p + n*.25; z = F.height(*(p + n*.8), -5)[0]; c = (.62, .59, .52); lo, hi = .27, .13; A_ = [[(*(q + d*a*k + n*b*k), zz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, zz in ((.45, z - .4), (.4, z + .25), (lo, z + .5), (hi, z + 3.1))]
        for a, b in zip(A_, A_[1:]):
            for i in range(4): j = (i + 1) % 4; v = (a[i], a[j], b[j], b[i]); m.quad('stone', *v, col=c); m.quad('stone', *v[::-1], col=c)
        t = np.arange(17)*math.tau/16; D = [(*(q + d*.33*math.cos(a)), z + 3.4 + .33*math.sin(a)) for a in t]
        for a, b in zip(D, D[1:]):
            for k in (.09, -.09): x = [np.array(v) + (*n*k, 0) for v in ((*q, z + 3.4), a, b)]; m.tris('stone', [x if k < 0 else x[::-1]], c); m.tris('stone', [x[::-1] if k < 0 else x], c)
            m.quad('stone', *(np.array(v) + (*n*k, 0) for v, k in ((a, .09), (a, -.09), (b, -.09), (b, .09))), col=c); m.quad('stone', *(np.array(v) + (*n*k, 0) for v, k in ((b, .09), (b, -.09), (a, -.09), (a, .09))), col=c)
        POSTS.append([round(q[0], 2), round(q[1], 2), .3, z - 1, z + 3])
    for s in np.arange(120, end - 20, 21.):      # old mooring posts, painted once in bands, now mostly rust (photos 1804, 1832)
        p, d, n = crest(s); q = p + n*1.9; h = height(*q, -5)
        if h is None or h[1] in ('asphalt', 'cycle', 'slab'): continue
        z = h[0]; c = [(.20, .075, .03), (.05, .09, .15), (.36, .10, .03), (.16, .07, .035), (.20, .08, .035)]
        for i, k in enumerate(c if fine else []): lathe(m, 'plain', [(.24, .2*i), (.24, .2*i + .2)], (*q, z), 10 if fine else 5, k)
        lathe(m, 'plain', [(.29, 1.0), (.29, 1.06), (0, 1.08)] if fine else [(.24, 0), (.24, 1.05)], (*q, z), 10 if fine else 4, (.15, .065, .035)); POSTS.append([round(q[0], 2), round(q[1], 2), .3, z - 1, z + 1])
    for l_, (a, b), k in ((F.CREST, F.ENDS[0], 0), (F.CREST2, F.ENDS[1], 1)):      # one can stand on the bank down to z -9.5, dry above the water at -10
        G = F.bank(l_, a, b); q = [(p + r)/2 for p, r in zip(G[3], G[4])]; [bump(u, v, -12, -8.0) for u, v in zip(q, q[1:])]
    for h, z in F.HEADS + [(list(F.FUEL.exterior.coords)[:-1], -6.85)]:
        r = np.array(shapely.geometry.polygon.orient(Polygon(h)).exterior.coords)
        for a, b in zip(r, r[1:]):
            mid = (a + b)/2; d = (b - a)/np.linalg.norm(b - a); o = mid + np.array((d[1], -d[0]))*.6
            if math.dist(mid, (-5537.8, -420.6)) < 3: a1, b1 = a + d*4.6, b; rail(m, [(*(b - d*5.0), z), (*b, z)], 1.05, gap=1.6, net=False, fine=fine); rail(m, [(*a, z), (*(a + d*3.9), z)], 1.05, gap=1.6, net=False, fine=fine); continue
            if F.LAND.contains(Point(o)) or F.OUT.contains(Point(o)) and (height(*o, -5) or (-99,))[0] > z - .3: continue
            rail(m, [(*a, z), (*b, z)], 1.05, gap=1.6, net=False, fine=fine)
    for l_, w in F.SLIP: a, b = np.array(l_[0]), np.array(l_[1]); d = (b - a)/np.linalg.norm(b - a); o = np.array((-d[1], d[0]))*w/2; e = a + d*7; bump(e - o, e + o, -12, -5)
FLAGS = [((.45, .02, .03), (.75, .75, .73), (.45, .02, .03)), ((.02, .09, .34), (.72, .50, .03), (.02, .09, .34)), ((.03, .22, .08), (.75, .75, .73), (.50, .03, .03)), ((.42, .02, .03), (.75, .75, .73), (.03, .08, .30)), ((.02, .07, .30), (.66, .48, .04), (.46, .02, .03)), ((.75, .75, .73), (.03, .16, .40), (.75, .75, .73))]
def flag(m, x, y, z, i, fine):
    """Three bands of colour in the west wind, waving a little."""
    n = 6 if fine else 1; c = FLAGS[i % 6]; P_ = [(x + 1.55*k/n, y + .12*math.sin(k*1.5 + i) + .25*k/n, z - .10*k/n) for k in range(n + 1)]
    for a, b in zip(P_, P_[1:]):
        for j in range(3): q = [(*a[:2], a[2] - .33*(j + 1)), (*b[:2], b[2] - .33*(j + 1)), (*b[:2], b[2] - .33*j), (*a[:2], a[2] - .33*j)]; m.quad('plain', *q, col=c[j]); m.quad('plain', *q[::-1], col=c[j])
def masts(m, fine):
    """High masts with a crown of floodlights (photos 1759, 1939, 1974) and the poles for flags."""
    g = (.20, .21, .22)
    for x, y, h in ((-5590, -355, 17), (-5698, -372, 17), (-5606, -281, 17), (-5912, -268, 17), (-5911, -333, 17), (-5962, -358, 17), (-5958, -247, 17), (-5480, -363, 17), (-5488, -342, 14), (-5510, -330, 14), (-5795, -372, 17), (-5752, -266, 17)):
        z = ground(x, y); POSTS.append([x, y, .22, z - 1, z + h]); PROPS['flood_mast'].append((x, y, z, x % 1.05, h/17))
        if fine: continue
        beam(m, 'steel', (x, y, z - .1), (x, y, z + h), .13, g, 3)
        for a in np.arange(6)*math.tau/6: c, s = math.cos(a), math.sin(a); beam(m, 'steel', (x, y, z + h - .1), (x + .9*c, y + .9*s, z + h), .035, g, 3); fine and m.prism('plain', [(x + .75*c - .2*s, y + .75*s + .2*c), (x + .75*c + .2*s, y + .75*s - .2*c), (x + 1.15*c + .2*s, y + 1.15*s - .2*c), (x + 1.15*c - .2*s, y + 1.15*s + .2*c)], z + h - .12, z + h + .16, (.09, .09, .10), bottom=True)
    q = Polygon(line(418053203)); w = LineString([(-5692, -372), (-5684.8, -291)])      # flag poles along the west and south side of the square
    for l, o in ((w, 2.2), (w, 6.0), (LineString([(-5682, -384.4), (-5616, -390.8)]), 3.0)):
        l = l.offset_curve(o)
        for i, s in enumerate(np.arange(1, l.length, 4.4)): x, y = l.interpolate(s).coords[0]; z = ground(x, y); beam(m, 'steel', (x, y, z - .05), (x, y, z + 9.5), .045 if fine else .06, (.76, .76, .75), 5 if fine else 3); POSTS.append([round(x, 2), round(y, 2), .1, z - 1, z + 9]); o == 3. and flag(m, x, y, z + 9.35, i, fine)
def mole_light(m, fine):
    """Green harbour light at the tip of the mole."""
    x, y = -5984.5, -362.; z = ground(x, y); n = 14 if fine else 6; g = (.03, .22, .10); lathe(m, 'stone', [(1.1, -.1), (1.1, .45), (.55, .5)], (x, y, z), n, (.8, .78, .72)); lathe(m, 'plain', [(.42, .5), (.34, 4.8), (.8, 4.9), (.8, 5.0), (.3, 5.02), (.3, 5.7), (.36, 5.72), (.05, 6.0)], (x, y, z), n, g); POSTS.append([x, y, 1.1, z - 1, z + 4])
    if fine: a = np.arange(9)*math.tau/8; p = [(x + .75*math.cos(t), y + .75*math.sin(t), z + 5.0) for t in a]; rail(m, p, .8, (.55, .57, .55), 9, False, False, .02)
# ---------- dock
PIERS = {i: line(i) for i in (155477757, 155477758, 155477760, 155477761, 155477762, 155477763, 155477764, 155477765, 749240418, 749240419)}; DECK_Z = -9.45
def jetties(m, fine):
    """Floating wooden jetties on concrete floats, black piles with yellow caps (photos 1934, 1940, 1948)."""
    for i, l in PIERS.items():
        w = 1.5 if i in (155477760, 155477761, 155477762, 155477763) else 2.2; l = [(*p, DECK_Z) for p in l]
        if i == 155477765: l = l[1:]
        t, L, R = F.ribbon(l, w); m.tris('plank', t, (.80, .76, .70)); s = [(E, k) for E, k in ((R, 1), (L, -1))]
        for E, k in s:
            for a, b in zip(E, E[1:]): v = [a - (0, 0, .16), b - (0, 0, .16), b, a]; m.quad('plain', *(v if k > 0 else v[::-1]), col=(.20, .16, .12))
        c = LineString([p[:2] for p in l])
        for u in np.arange(1.2, c.length - .8, 2.3 if fine else 18): p, d, n = way(c, u); e = d*.75, n*w*.47; m.prism('concrete', [tuple(p - e[0] - e[1]), tuple(p + e[0] - e[1]), tuple(p + e[0] + e[1]), tuple(p - e[0] + e[1])], -10.6, DECK_Z - .15, (.62, .61, .57), top=False)      # square floats with gaps between them
        for j, u in enumerate(np.arange(3, c.length - 1, 9) if fine and w > 2 else []):      # blue power posts on the edge of the deck (photo 1940)
            p, d, n = way(c, u); p = p + n*(1 if j % 2 else -1)*(w/2 - .14); q = lambda r: [tuple(p - d*r - n*r), tuple(p + d*r - n*r), tuple(p + d*r + n*r), tuple(p - d*r + n*r)]; m.prism('plain', q(.09), DECK_Z, DECK_Z + .92, (.02, .09, .30)); m.prism('plain', q(.11), DECK_Z + .92, DECK_Z + 1.02, (.62, .62, .60))
        for u in np.arange(4, c.length, 17): p, d, n = way(c, u); p = p + n*(w/2 + .4); lathe(m, 'plain', [(.3, 0), (.3, 7.0)], (*p, -13), 10 if fine else 5, (.03, .028, .026)); lathe(m, 'plain', [(.32, 7.0), (.32, 7.25), (0, 7.55)], (*p, -13), 10 if fine else 5, (.62, .42, .03))
    g = [(-5914, -274.4, -6.9), (-5929.8, -273, DECK_Z)]; t, L, R = F.ribbon(g, 1.4); m.tris('plank', t, (.75, .72, .66)); m.tris('plain', t[:, ::-1] - (0, 0, .1), (.3, .3, .3)); [rail(m, E, 1.0, (.7, .7, .7), 1.6, False, False, .03, fine) for E in (L, R)]; bump((-5914, -271), (-5914, -278), -9, -4)      # the marina's gate stays shut
NAVAL = [(-5880, -291), (-5894, -291), (-5907, -330), (-5903, -368), (-5851, -368), (-5842, -350), (-5842, -339), (-5851, -337), (-5859, -299)]
def berths():
    """Boats of the dock and on the hard standing: (kind, x, y, z, turn)."""
    R = np.random.default_rng(21); out = []; S = {n: b for n, b in zip(('sail_a', 'sail_b', 'sail_c', 'sail_d', 'sail_e', 'motor_a', 'motor_b', 'motor_c'), ((11.7, 3.9), (12.7, 4.1), (10, 3.4), (10.7, 3.6), (8.1, 2.9), (7.9, 3), (6.6, 2.6), (7.6, 2.8)))}; names = list(S); pr = np.array([.14, .10, .17, .17, .20, .09, .06, .07]); solid = shapely.union_all([LineString(l).buffer(1.3) for l in PIERS.values()] + [F.LAND.buffer(6)]); used = []
    for i, l in PIERS.items():
        c = LineString(l)
        if i in (155477760, 155477761, 155477762, 155477763): continue
        for side in (1, -1):
            u = 2.5
            while u < c.length - 2:
                k = names[R.choice(8, p=pr/pr.sum())]; L_, W_ = S[k]; p, d, n = way(c, u + W_/2); n = n*side; q = p + n*(1.5 + L_/2); a = math.atan2(-n[0], n[1]) + (math.pi if R.random() < .35 else 0); foot = LineString([p + n*1.6, p + n*(1.5 + L_)]).buffer(W_/2 - .1, cap_style='flat'); u += W_ + R.uniform(.5, 1.1)
                if R.random() < .12 or foot.intersects(solid) or any(foot.intersects(o) for o in used): continue
                used.append(foot); out.append((k, round(q[0], 2), round(q[1], 2), -10., round(a + R.normal(0, .025), 3)))
    dock = len(out)      # on the hard standing: rows on cradles between the yard lanes
    halls_ = shapely.union_all([Polygon(q).buffer(4.5) for q in (NAVAL, [(-5892, -268), (-5891, -260), (-5765, -271), (-5766, -284), (-5773, -288), (-5845, -282)], [(-5828, -341), (-5818, -341), (-5818, -356), (-5828, -356)])])
    for y0 in np.arange(-296, -376, -15.5):
        for x in np.arange(-5838, -5740, 5.2):
            q = (x + R.normal(0, .2), y0 - (x + 5790)*.085 + R.normal(0, .3)); foot = box(q[0] - 2.2, q[1] - 6.2, q[0] + 2.2, q[1] + 6.2); f = [F.height(*c, -5) for c in foot.exterior.coords]
            if R.random() < .16 or halls_.intersects(foot) or any(h is None or h[1] != 'concrete' for h in f): continue
            k = names[R.choice(8)]; out.append((k, round(q[0], 2), round(q[1], 2), round(ground(*q) + 1.15, 2), round(R.normal(0, .05) + .085 + (math.pi if R.random() < .5 else 0), 3)))
    return out, dock
SIZE = dict(sail_a=(11.7, 3.9), sail_b=(12.7, 4.1), sail_c=(10, 3.4), sail_d=(10.7, 3.6), sail_e=(8.1, 2.9), motor_a=(7.9, 3), motor_b=(6.6, 2.6), motor_c=(7.6, 2.8))
def berth_list():
    """For parts/boats: [x, y, z, turn, length, width, "dock" or "yard", end at the jetty: 1 bow, -1 stern, 2 along the left side, 0 ashore; then the kind, if it is fixed]."""
    b, n = berths(); jetty = shapely.union_all([LineString(l) for l in PIERS.values()]); out = []
    for i, (k, x, y, z, a) in enumerate(b): L, W = SIZE[k]; d = np.array((-math.sin(a), math.cos(a)))*L/2; bow, stern = (jetty.distance(Point(x + s*d[0], y + s*d[1])) for s in (1, -1)); out.append([float(x), float(y), float(z), float(a), L, W, 'dock' if i < n else 'yard', (1 if bow < stern else -1) if i < n else 0]); assert i >= n or min(bow, stern) < 2
    return out + SMALL
SMALL = [[-5932.4, -325.0, -10, -.093, 5.4, 2.2, 'dock', 2, 'rib'], [-5931.4, -314.2, -10, -.093, 5.4, 2.2, 'dock', 2, 'open'], [-5930.8, -308.2, -10, -.093, 5.4, 2.2, 'dock', 2, 'rib']]      # asked for by parts/boats; 2: the jetty lies along the left side
def cradles(m, fine):
    b, n = berths()
    for k, x, y, z, a in b[n:]:
        L_ = 3.; d = np.array((-math.sin(a), math.cos(a))); o = np.array((d[1], -d[0])); g = z - 1.15; POSTS.append([round(x, 2), round(y, 2), 1.3, g - 1, g + 3]); POSTS.extend([[round(float(x + d[0]*s), 2), round(float(y + d[1]*s), 2), .9, g - 1, g + 3] for s in (-2.8, 2.8)])
        if fine:
            for s in (-1.6, 1.6):
                c = np.array((x, y)) + d*s; beam(m, 'plain', (*(c - o*1.2), g + .06), (*(c + o*1.2), g + .06), .06, (.10, .16, .30), 4); [beam(m, 'plain', (*(c + o*k_*1.15), g + .06), (*(c + o*k_*.75), g + 1.35), .045, (.10, .16, .30), 4) for k_ in (-1, 1)]
            m.prism('plain', [tuple(np.array((x, y)) + d*s + o*t) for s, t in ((-1.8, -.12), (1.8, -.12), (1.8, .12), (-1.8, .12))], g, g + .85, (.10, .08, .06))
MAKERS = dict(river_station=river_station, terrace=terrace, canopy=canopy, ferry_pier=ferry_pier, footbridge=footbridge, railway=railway, station=station, tile_walls=tile_walls, halls=halls, promenade=promenade, masts=masts, mole_light=mole_light, jetties=jetties, cradles=cradles, furniture=furniture)
