# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The big buildings straight to GLB, no Blender: Teatro São Carlos by hand (photos 285, 299, 300, 65, 221), São Luiz, museum, art school and gallery house in their true size with plain window grids -> big.glb, walk-big.json (piers of the arcade).
parts/sao_carlos/run.sh big.py      Colours: one value each in COLOUR."""
import json, math
import numpy as np, shapely
import shapely.ops
from shapely import LineString, Point, Polygon, box
import field as V
from field import HERE, polys, only
from laser import at
from houses import fronts      # before floors: that one puts other folders first, one with a houses.py of its own
from floors import LOOK, Pile, T1, T2, save, SIZE
COLOUR = {'opera': (.06, .15, .38), 'opera_side': (.93, .80, .52), 'luiz': (.90, .84, .74), 'museum': (.88, .84, .76), 'school': (.90, .74, .47), 'gallery': (.92, .77, .46)}      # opera: dark blue since the last repaint, photos 299 and 300 (April 2022), 285 (banner of the season 2024/25); older photos show it yellow. Sides: yellow, from a newspaper of March 2021 (front blue, sides stay yellow for now); no later photo of a side seen
STONE, OLD, BLACK, SHADE = (.95, .93, .88), (.88, .85, .79), (.80, .77, .71), (.66, .64, .60)
LOOK = LOOK | {'sc_cut': dict(col=(.66, .625, .555), n=T1/'dressed_n.webp', rough=.8), 'sc_wall': dict(c=T2/'plaster_c.webp', n=T2/'plaster_n.webp', rough=.9), 'sc_glass': dict(col=(.035, .045, .05), rough=.07), 'sc_water': dict(col=(.035, .045, .05), rough=.07), 'sc_white': dict(col=(.72, .71, .67), rough=.55), 'sc_dark': dict(col=(.018, .016, .014), rough=.6), 'sc_leafgreen': dict(col=(.018, .05, .032), rough=.6), 'sc_tile': dict(c=T2/'clay_c.webp', n=T2/'clay_n.webp', rough=.85), 'sc_dial': dict(col=(.30, .42, .42), rough=.4)}
SIZE.update(sc_wall=3., sc_tile=2., sc_cut=2.)      # sc_cut: pale limestone like the carvings and photo 300; the dressed picture of the ground is too yellow for it
W = 'sc_wall'; CUTSTONE = 'sc_cut'; BLOCK = 'sc_stone'; pile = Pile(); stops = []; carved = []; LIGHT = False      # True: the version seen from other places, same shapes without relief
class Wall:
    """A wall from a to b, a = left end seen from outside. t along it, h height above plan zero, o metres out of it."""
    def __init__(s, a, b, o=0):
        a, b = np.array(a[:2], float), np.array(b[:2], float); s.L = math.dist(a, b); s.d = (b - a)/s.L; s.out = np.array([s.d[1], -s.d[0]]); s.a = a + s.out*o; s.b = b + s.out*o
    def p(s, t, h, o=0): return (*(s.a + s.d*t + s.out*o), h)
    def face(s, c, n, mat, tint=(1, 1, 1)):      # corners (t, h, o); n = the way it looks, in the same axes
        q = [np.array(s.p(*v)) for v in c]; way = np.array([*(s.d*n[0] + s.out*n[2]), n[1]]); g = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
        if g@way < 0: q = q[::-1]
        pile.quad(*map(tuple, q), mat, tint) if len(q) > 3 else pile.tri(*map(tuple, q), mat, tint)
    def rect(s, t0, t1, h0, h1, o, mat, tint=(1, 1, 1), n=(0, 0, 1)):
        if t1 - t0 > .004 and h1 - h0 > .004: s.face([(t0, h0, o), (t1, h0, o), (t1, h1, o), (t0, h1, o)], n, mat, tint)
    def box(s, t0, t1, h0, h1, o0, o1, mat, tint=(1, 1, 1), sides='lrtb'):
        s.rect(t0, t1, h0, h1, o1, mat, tint)
        for k, c, n in (('l', [(t0, h0, o0), (t0, h0, o1), (t0, h1, o1), (t0, h1, o0)], (-1, 0, 0)), ('r', [(t1, h0, o0), (t1, h0, o1), (t1, h1, o1), (t1, h1, o0)], (1, 0, 0)), ('t', [(t0, h1, o0), (t1, h1, o0), (t1, h1, o1), (t0, h1, o1)], (0, 1, 0)), ('b', [(t0, h0, o0), (t1, h0, o0), (t1, h0, o1), (t0, h0, o1)], (0, -1, 0))):
            if k in sides: s.face(c, n, mat, tint)
    def sheet(s, t0, t1, h0, h1, holes, mat, tint=(1, 1, 1), o=0, n=(0, 0, 1)):      # flat wall without its holes (t0, t1, h0, h1)
        holes = [q for q in holes if q[1] > t0 and q[0] < t1 and q[3] > h0 and q[2] < h1]; T = sorted({t0, t1, *[min(max(v, t0), t1) for q in holes for v in q[:2]]}); H = sorted({h0, h1, *[min(max(v, h0), h1) for q in holes for v in q[2:4]]})
        for h, k in zip(H, H[1:]):
            run = None
            for t, u in zip(T, T[1:]):
                free = not any(q[0] < (t + u)/2 < q[1] and q[2] < (h + k)/2 < q[3] for q in holes)
                if free: run = [run[0] if run else t, u]
                if run and (not free or u == T[-1]): s.rect(*run, h, k, o, mat, tint, n); run = None
    def hole(s, q, depth, mat, tint, o=0):      # the four sides of a hole
        t0, t1, h0, h1 = q; i = o - depth
        for c, n in (([(t0, h0, i), (t0, h0, o), (t0, h1, o), (t0, h1, i)], (1, 0, 0)), ([(t1, h0, i), (t1, h0, o), (t1, h1, o), (t1, h1, i)], (-1, 0, 0)), ([(t0, h1, i), (t1, h1, i), (t1, h1, o), (t0, h1, o)], (0, -1, 0)), ([(t0, h0, i), (t1, h0, i), (t1, h0, o), (t0, h0, o)], (0, 1, 0))): s.face(c, n, mat, tint)
    def window(s, t, w, h0, h1, cap=False, frame=.17, kind='window', depth=.24, stone=STONE):
        q = (t - w/2, t + w/2, h0, h1)
        if LIGHT: s.rect(*q, -.01, 'sc_dark' if kind in ('door', 'bars', 'gate') else 'sc_glass'); return q
        s.hole(q, depth + .5*(kind in ('bars', 'gate')), CUTSTONE, SHADE); i = -depth
        if kind == 'door': s.rect(*q, i, 'sc_dark'); [s.box(q[0] + w*k + .06, q[0] + w*(k + .5) - .06, h0 + .15 + (h1 - h0)*r, h0 + (h1 - h0)*(r + .46), i, i + .035, 'sc_dark', sides='') for k in (0, .5) for r in (0, .5)]
        elif kind == 'gate': s.rect(*q, i - .5, 'sc_dark')      # its bars: parts/windows/gallery.js
        elif kind == 'bars': s.rect(*q, i - .5, 'sc_dark'); [s.box(q[0] + v - .015, q[0] + v + .015, h0, h1, -.08, -.05, 'sc_iron', sides='lr') for v in np.arange(.12, w, .14)]
        else:
            s.rect(*q, i, 'sc_glass'); b = .055; e = i + .05; n = max(2, round((h1 - h0)/.75)); [s.box(x0, x1, h0, h1, i, e, 'sc_white', sides='lr') for x0, x1 in ((q[0], q[0] + b), (q[1] - b, q[1]), (t - b*.8, t + b*.8))]; [s.box(q[0] + b, q[1] - b, y - .025, y + .025, i, e - .01, 'sc_white', sides='tb') for y in np.linspace(h0 + .03, h1 - .03, n + 1)]
        if frame:
            s.box(q[0] - frame, q[0], h0, h1 + frame, 0, .06, CUTSTONE, stone, 'lrt'); s.box(q[1], q[1] + frame, h0, h1 + frame, 0, .06, CUTSTONE, stone, 'lrt'); s.box(q[0], q[1], h1, h1 + frame, 0, .06, CUTSTONE, stone, 'b')
            if kind != 'door': s.box(q[0] - frame - .05, q[1] + frame + .05, h0 - .13, h0, 0, .12, CUTSTONE, stone)
        if cap: s.box(q[0] - frame, q[1] + frame, h1 + frame, h1 + frame + .28, 0, .05, CUTSTONE, stone, 'lr'); s.box(q[0] - frame - .1, q[1] + frame + .1, h1 + frame + .28, h1 + frame + .36, 0, .20, CUTSTONE, stone); s.box(q[0] - frame - .2, q[1] + frame + .2, h1 + frame + .36, h1 + frame + .46, 0, .32, CUTSTONE, stone)
        return q
    def cornice(s, t0, t1, h, out, tall, tint=STONE):      # three steps under one lip, its top at h
        if LIGHT: return s.box(t0 - out, t1 + out, h - tall*.55, h, 0, out, CUTSTONE, tint)
        for k, (a, b, o) in enumerate(((0, .34, .35), (.34, .62, .68), (.62, 1, 1))): s.box(t0 - out*o, t1 + out*o, h - tall*(1 - a), h - tall*(1 - b), 0, out*o, CUTSTONE, tint if k < 2 else tuple(v*.8 for v in tint))
    def courses(s, t0, t1, h0, h1, out, gaps=lambda h: [], tall=.5, tint=STONE):      # rustication: a course of blocks, an open joint, a course ...
        if LIGHT: return
        n = max(1, round((h1 - h0)/tall)); e = (h1 - h0)/n
        for i in range(n):
            lo, hi = h0 + i*e + .035, h0 + (i + 1)*e; x = t0
            for a, b in sorted(gaps(lo + e/2)) + [(t1, t1)]:
                if a - x > .05: s.box(x, a, lo, hi, 0, out, BLOCK, tint)
                x = max(x, b)
    def arch(s, t, w, foot, spring, depth, o=0, n=12):      # round arch through a wall: the spandrels and the soffit; the hole itself is the rectangle up to its crown
        r = w/2; a = np.linspace(np.pi, 0, n + 1); x, y = t + r*np.cos(a), spring + r*np.sin(a); top = spring + r
        for i in range(n):
            for oo, nn in ((o, 1), (o - depth, -1)): s.face([(x[i], y[i], oo), (x[i + 1], y[i + 1], oo), (x[i + 1], top, oo), (x[i], top, oo)], (0, 0, nn), BLOCK, STONE)
            m = (a[i] + a[i + 1])/2; s.face([(x[i], y[i], o), (x[i + 1], y[i + 1], o), (x[i + 1], y[i + 1], o - depth), (x[i], y[i], o - depth)], (-np.cos(m), -np.sin(m), 0), CUTSTONE, SHADE)
        for side, k in ((t - r, 1), (t + r, -1)): s.face([(side, foot, o), (side, spring, o), (side, spring, o - depth), (side, foot, o - depth)], (k, 0, 0), CUTSTONE, SHADE)
        return (t - r, t + r, foot, top)
def spin(c, prof, mat, tint=(1, 1, 1), n=14):      # turned round an upright axis: prof = [(radius, height)]
    n = 6 if LIGHT else n; a = np.linspace(0, 2*np.pi, n + 1); u = np.stack([np.cos(a), np.sin(a)], 1)
    if LIGHT: prof = prof[::3] + prof[-1:]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(n): pile.quad((*(c + u[i]*r0), h0), (*(c + u[i + 1]*r0), h0), (*(c + u[i + 1]*r1), h1), (*(c + u[i]*r1), h1), mat, tint)
def balustrade(w, t0, t1, h, o, tint=OLD):      # stone, 1.05 high, turned balusters between pedestals (photo 65)
    if LIGHT: w.box(t0 - .2, t1 + .2, h, h + 1.05, o - .34, o, CUTSTONE, SHADE); return w.rect(t0 - .2, t1 + .2, h, h + 1.05, o - .34, CUTSTONE, SHADE, (0, 0, -1))
    n = max(1, round((t1 - t0)/3.4)); T = np.linspace(t0, t1, n + 1); w.box(t0 - .2, t1 + .2, h, h + .16, o - .34, o, CUTSTONE, tint, 'lrt'); w.rect(t0 - .2, t1 + .2, h, h + .16, o - .34, CUTSTONE, tint, (0, 0, -1)); w.box(t0 - .24, t1 + .24, h + .88, h + 1.05, o - .38, o + .04, CUTSTONE, BLACK); w.rect(t0 - .24, t1 + .24, h + .88, h + 1.05, o - .38, CUTSTONE, BLACK, (0, 0, -1))
    for t in T: w.box(t - .32, t + .32, h + .16, h + .88, o - .32, o - .02, CUTSTONE, tint, 'lr'); w.rect(t - .32, t + .32, h + .16, h + .88, o - .32, CUTSTONE, tint, (0, 0, -1))
    for a, b in zip(T, T[1:]):
        m = max(1, round((b - a - .64)/.27))
        for i in range(m): c = np.array(w.p(a + .32 + (b - a - .64)*(i + .5)/m, 0, o - .17)[:2]); spin(c, [(.075, h + .16), (.075, h + .24), (.045, h + .30), (.10, h + .46), (.05, h + .70), (.075, h + .78), (.075, h + .88)], CUTSTONE, tint, 6)
def roof(poly, eave, slope=.42, most=99., over=.35, mat='sc_tile'):      # every point as high as it lies inside the outline: hips and ridges come by themselves
    import triangle
    g = only(poly.buffer(over, join_style='mitre')); fine = 4.5 if LIGHT else 1.6; lines = shapely.segmentize(g.boundary, 9. if LIGHT else 3.); c = shapely.get_coordinates(shapely.get_parts(lines), return_index=True); s = np.stack([c[0][:-1], c[0][1:]], 1)[c[1][1:] == c[1][:-1]]; v, I = np.unique(np.round(s.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); x0, y0, x1, y1 = g.bounds; q = np.stack(np.meshgrid(np.arange(x0, x1, fine), np.arange(y0, y1, fine)), -1).reshape(-1, 2); q = q[shapely.contains_xy(g.buffer(-fine/2), *q.T)]
    r = triangle.triangulate(dict(vertices=np.r_[v, q], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; f = f[shapely.contains_xy(g, *v[f].mean(1).T)]; h = eave + np.minimum(shapely.distance(g.boundary, shapely.points(v)), most)*slope; q = np.c_[v, h]
    for t in f:
        a = q[t]; a = a if (a[1, 0] - a[0, 0])*(a[2, 1] - a[0, 1]) - (a[1, 1] - a[0, 1])*(a[2, 0] - a[0, 0]) > 0 else a[::-1]; pile.tri(*map(tuple, a), mat)
    for a, b in zip(s[:, 0], s[:, 1]): pile.quad((*b, eave - .12), (*a, eave - .12), (*a, eave), (*b, eave), CUTSTONE, SHADE)
def ground(w, t, o=.6):
    p = np.array(w.p(t, 0, o)[:2]); return float(V.Z(p, p + w.out)[0]) if V.OUT.buffer(-.2).contains(Point(p)) and not V.houses.contains(Point(p)) else at(*p, 1)
def plain(poly, k, eave, rows, colour, step=3.3, foot='block', cap=.42, most=99., bands=()):      # k: None for a house that stands free, windows on all sides
    """A house part: windows in rows (sill, head, width, cap) on every side that looks onto the street, plain walls elsewhere. Openings that would lie in the ground stay shut."""
    g = max(polys(poly), key=lambda q: q.area); c = np.array(shapely.orient_polygons(g).exterior.simplify(.1).coords); n = 0; runs = [(a, b) for a, b, *_ in fronts(k, V.HOUSE[k])[1]] if k else list(zip(c, c[1:])); street = shapely.union_all([LineString([a, b]) for a, b in runs]).buffer(.25) if runs else Point(0, 0)
    for a, b in zip(c, c[1:]):
        if math.dist(a, b) < .05: continue
        w = Wall(a, b); z = [v for v in (ground(w, t) for t in np.linspace(0, w.L, max(2, int(w.L/3)))) if np.isfinite(v)]; low = min(z or [10.]) - .7
        if LineString([a, b]).intersection(street).length < .5*w.L or w.L < 2.2: w.rect(0, w.L, low, eave, 0, W, colour); continue
        m = max(1, round(w.L/step)); holes = []; T = (np.arange(m) + .5)*w.L/m; base = ground(w, w.L/2) + 1.
        for r, (h0, h1, wide, top) in enumerate(rows):
            for t in T:
                gz = ground(w, t); wd = min(wide, w.L/m - .7)
                if h0 < gz + .7: h0_ = gz + .9
                else: h0_ = h0
                if h1 - h0_ < .9 or wd < .5: continue
                holes.append(w.window(t, wd, round(h0_, 3), h1, top)); n += 1
        door = np.argmin(abs(T - w.L*.5)); dz = ground(w, T[door])
        w.sheet(0, w.L, low, eave, holes, W, colour); [w.box(0, w.L, h - .12, h + .12, 0, .09, CUTSTONE, STONE, 'tb') for h in bands if h > max(z) + .3]; w.cornice(0, w.L, eave, .42, .5) if cap else None      # cap 0: the wall goes on over it (the museum's terrace)
        if foot: 
            s = np.linspace(0, w.L, max(2, int(w.L/1.5) + 1)); y = np.array([ground(w, t) for t in s])
            for i in range(len(s) - 1): cut = [q for q in holes if q[0] < s[i + 1] and q[1] > s[i] and q[2] < max(y[i:i + 2]) + .75]; (w.face([(s[i], low, .05), (s[i + 1], low, .05), (s[i + 1], y[i + 1] + .7, .05), (s[i], y[i] + .7, .05)], (0, 0, 1), CUTSTONE, OLD), w.face([(s[i], y[i] + .7, .05), (s[i + 1], y[i + 1] + .7, .05), (s[i + 1], y[i + 1] + .7, 0), (s[i], y[i] + .7, 0)], (0, 1, 0), CUTSTONE, OLD)) if not cut else None
    roof(g, eave, cap, most); return n
# ---------- Teatro Nacional de São Carlos
def opera():
    NW, NE, SE, SW = (-355.78, -364.93), (-320.72, -372.27), (-334.86, -434.81), (-367.99, -427.18); Y = COLOUR['opera']; deck, eave, attic = 30.1, 39.3, 44.; f = Wall(NE, NW); PL, PR = np.array((-329.75, -362.88)), np.array((-344.09, -359.87)); pl, pr = ((q - f.a)@f.d for q in (PL, PR)); c, half = (pl + pr)/2, (pr - pl)/2; deep = float((PL - f.a)@f.out); strip = 2.9
    def chains(w, t0, t1, h0, h1, tint=STONE):      # a stone strip of ribbed courses round tall yellow panels
        side = .78; mid = (h0 + h1)/2 - .3
        if LIGHT: return w.sheet(t0, t1, h0, h1, [(t0 + side, t1 - side, h0 + .9, mid - .35), (t0 + side, t1 - side, mid + .35, h1 - .6)], CUTSTONE, STONE, .02)
        hole = lambda h: [(t0 + side, t1 - side)] if (h0 + .9 < h < mid - .35 or mid + .35 < h < h1 - .6) else []; w.courses(t0, t1, h0, h1, .09, hole, .46, tint)
    def level_wall(w, low):      # what runs round the whole house: ribbed foot, band, cornice
        w.box(0, w.L, deck - .32, deck, 0, .16, CUTSTONE, STONE, 'tb')
    # front: foot of cut stone, doors under the arcade
    low = 21.4; holes = []; x = [pl + half*(2*i + 1)/3 for i in range(3)]; g0 = ground(f, c, deep*.5)
    for t in x: holes.append(f.window(t, 2.1, round(g0 - .05, 2), g0 + 4.6, False, .22, 'door', .5))
    corner = 1.9; wings = [(0, pl - strip), (pr + strip, f.L)]; two = lambda a, b: [((a + corner + b)/2 if a == 0 else (a + b - corner)/2) + v for v in (-1.45, 1.45)]
    for a, b in wings:
        gz = ground(f, (a + b)/2); holes += [f.window(m, 1.3, round(gz - .05, 2), gz + 2.75, False, .12, 'door') for m in two(a, b)] + [f.window(m, 1.2, 27.35, 28.45, False, .17) for m in two(a, b)]
    f.sheet(0, f.L, low, deck, holes, BLOCK, STONE)
    for a, b in ((0, pl), (pr, f.L)): f.courses(a, b, ground(f, (a + b)/2) - .3, deck - .32, .08, lambda h: [(q[0] - .24, q[1] + .24) for q in holes if q[2] - .2 < h < q[3] + .35], .52)
    level_wall(f, low); up = [f.window(t, 1.5, deck + .22, 33.6, True, .2) for t in x]
    for a, b in wings: up += [f.window(m, 1.25, 30.95, 33.65, True, .17) for m in two(a, b)] + [f.window(m, 1.2, 35.75, 36.85, False, .22) for m in two(a, b)]
    f.sheet(0, f.L, deck, eave, up, W, Y)
    for a, b in ((pl - strip, pl - .1), (pr + .1, pr + strip)): chains(f, a, b, deck, eave - 1.5); f.box(a, b, eave - 1.5, eave, 0, .12, CUTSTONE, STONE, 'lr')
    chains(f, 0, corner, deck, eave - .55); chains(f, f.L - corner, f.L, deck, eave - .55)
    for t in (pl + .75, pl + half*2/3, pr - half*2/3, pr - .75):      # four Tuscan columns, stone pilaster behind
        q = np.array(f.p(t, 0, .42)[:2]); f.box(t - .52, t + .52, deck, 37.3, 0, .1, CUTSTONE, STONE, 'lr'); f.box(t - .66, t + .66, deck, deck + .22, 0, 1.06, CUTSTONE, STONE, 'lrt'); f.box(t - .64, t + .64, 37.05, 37.32, 0, 1.04, CUTSTONE, STONE, 'lrb'); spin(q, [(.60, deck + .22), (.62, deck + .33), (.50, deck + .46), (.505, 32.6), (.43, 36.55), (.50, 36.6), (.50, 36.68), (.44, 36.72), (.44, 36.85), (.60, 37.05)], CUTSTONE, STONE, 18)
    f.box(pl, pr, 37.32, 37.95, 0, .95, CUTSTONE, STONE, 'lrb'); f.box(pl, pr, 37.95, 38.75, 0, .88, CUTSTONE, (.90, .85, .73), 'lr'); f.cornice(pl - .1, pr + .1, eave, 1.35, .62, OLD)
    for a, b in wings + [(pl - strip, pl), (pr, pr + strip)]: f.cornice(a, b, eave, .6, .55, OLD)
    if not LIGHT: carving('panel', f, *[(t, 35.6, 0) for t in (x[0], x[2])])
    for i, t in enumerate(x):
        if i != 1 and not LIGHT: continue
        w_, h_ = (1.15, .72) if i == 1 else (1.05, .85); m = 35.6; f.box(t - w_, t + w_, m - h_, m + h_, 0, .07, CUTSTONE, (.86, .80, .70)); f.box(t - w_ + .14, t + w_ - .14, m - h_ + .14, m + h_ - .14, .07, .1, CUTSTONE, (.80, .72, .62))
    # attic with the clock
    al, ar = pl - strip, pr + strip; back = -5.6; f_ = Wall(f.p(al, 0)[:2], f.p(ar, 0)[:2]); F = f_.L; mid = F/2
    aw = [f_.window(mid + k*4.9, 1.45, 40.45, 42.75, False, .24) for k in (-1, 1)]; f_.sheet(0, F, eave, attic, aw, CUTSTONE, STONE); f_.box(0, F, eave, eave + .55, 0, .14, CUTSTONE, OLD, 'lrt'); f_.cornice(0, F, attic, .62, .5, OLD)
    for a in (.75, F - 2.05): f_.box(a, a + 1.3, 40.45, 42.95, 0, .015, W, Y, '')
    for t in (strip, F - strip): f_.box(t - .35, t + .35, eave + .55, attic - .5, 0, .10, CUTSTONE, STONE, 'lr')
    f_.box(mid - 1.55, mid + 1.55, eave + .55, attic - .5, 0, .1, CUTSTONE, STONE, 'lr'); disc(f_, mid, 41.75, .75, .16, 'sc_dial'); ring(f_, mid, 41.75, .75, 1., .1, .24)
    for k in range(12): u = k*np.pi/6; f_.box(mid + .61*np.sin(u) - .035, mid + .61*np.sin(u) + .035, 41.75 + .61*np.cos(u) - .07, 41.75 + .61*np.cos(u) + .07, .16, .175, 'sc_dark', sides='')
    f_.box(mid - .025, mid + .025, 41.75, 42.27, .16, .185, 'sc_dark', sides=''); f_.box(mid, mid + .42, 41.72, 41.78, .16, .185, 'sc_dark', sides='')
    if not LIGHT: carving('clock', f_, (mid, 41.68, .1))
    s1, s2, s3 = Wall(f_.p(F, 0), f_.p(F, 0, back)), Wall(f_.p(F, 0, back), f_.p(0, 0, back)), Wall(f_.p(0, 0, back), f_.p(0, 0)); [w.rect(0, w.L, eave - .5, attic, 0, CUTSTONE, STONE) for w in (s1, s2, s3)]; [w.cornice(0, w.L, attic, .5, .5, OLD) for w in (s1, s3)]; f_.face([(0, attic, 0), (F, attic, 0), (F, attic, back), (0, attic, back)], (0, 1, 0), CUTSTONE, SHADE); f_.box(1., F - 1., attic, attic + .42, -.5, -.08, CUTSTONE, STONE); f_.rect(1., F - 1., attic, attic + .42, -.5, CUTSTONE, STONE, (0, 0, -1))
    if not LIGHT: carving('urn', f_, *[(t, attic + .95, -.3) for t in (strip + .3, F - strip - .3)]); carving('arms', f_, (mid, attic + 1.43, -.3))
    for t in (strip + .3, F - strip - .3):
        q = np.array(f_.p(t, 0, -.3)[:2]); f_.box(t - .4, t + .4, attic, attic + .95, -.7, .1, CUTSTONE, STONE); f_.rect(t - .4, t + .4, attic, attic + .95, -.7, CUTSTONE, STONE, (0, 0, -1))
        if LIGHT: spin(q, [(.16, attic + .95), (.12, attic + 1.1), (.34, attic + 1.35), (.42, attic + 1.7), (.40, attic + 1.85), (.44, attic + 1.9), (.30, attic + 2.05), (.10, attic + 2.2), (.12, attic + 2.32), (.01, attic + 2.45)], CUTSTONE, STONE, 12)
    if LIGHT: f_.box(mid - 1.3, mid + 1.3, attic + .42, attic + .75, -.6, .05, CUTSTONE, STONE); [spin_disc(f_, mid, attic + h, r, -.55, .1, 16) for r, h in ((.62, 1.55), (.5, .98), (.44, 2.12))]      # royal arms from far
    # the arcade before it: three arches, one on each side, terrace with balustrade
    left, right = Wall(f.p(pl, 0), PL), Wall(PR, f.p(pr, 0)); fr = Wall(PL, PR); th = .95; foot = 21.8; aw_, spring = 3.05, 26.35; n = fr.L
    fx = [n*(i + .5)/3 for i in range(3)]; fx = [n/2 + (t - n/2)*.93 for t in fx]
    for w, xs in ((fr, fx), (left, [left.L*.52]), (right, [right.L*.48])):
        hs = [w.arch(t, aw_, foot, spring, th) for t in xs]; w.sheet(0, w.L, foot, deck - .3, hs, BLOCK, STONE); w.sheet(0, w.L, foot, deck - 1.2, hs, BLOCK, SHADE, -th, (0, 0, -1))
        def gap(h, xs=xs): r = aw_/2 if h < spring else math.sqrt(max((aw_/2)**2 - (h - spring)**2, 0)); return [(t - r - .02, t + r + .02) for t in xs] if r > .1 else []
        w.courses(-.07 if w is fr else 0, w.L + (.07 if w is fr else 0), foot + .2, deck - .75, .07, gap, .5); w.cornice(0, w.L, deck, .38, .5, BLACK)
        cuts_ = sorted([(h[0], h[1]) for h in hs]); e = 0.
        for a, b in cuts_ + [(w.L, w.L)]:      # piers stop the walker, all round
            if a - e > .05: r = [w.p(e, 0)[:2], w.p(a, 0)[:2], w.p(a, 0, -th)[:2], w.p(e, 0, -th)[:2]]; stops.extend([[*r[j], *r[(j + 1) % 4], 20., 29.] for j in range(4)])
            e = b
    balustrade(fr, .3, fr.L - .3, deck, .0); balustrade(left, .3, left.L - .4, deck, .0); balustrade(right, .4, right.L - .3, deck, .0)
    fr.face([(0, deck, 0), (n, deck, 0), (n, deck, -deep), (0, deck, -deep)], (0, 1, 0), CUTSTONE, SHADE); fr.face([(th, deck - 1.2, -th), (n - th, deck - 1.2, -th), (n - th, deck - 1.2, -deep), (th, deck - 1.2, -deep)], (0, -1, 0), W, (.8, .77, .7))
    for t in (n*.18, n*.62): a, b = np.array(fr.p(t, deck + .9, .0)), np.array(fr.p(t - .6, deck + 7.6, 1.5)); pole(a, b, .035)
    for w in (Wall(NW, SW), Wall(SW, SE), Wall(SE, NE)):      # sides and back: ribbed stone foot, corner strips, two rows of windows
        z = [ground(w, t) for t in np.linspace(1, w.L - 1, 12)]; lo = min(z) - .7; H = []; m = max(3, round((w.L - 2*strip)/4.3)); T = strip + (np.arange(m) + .5)*(w.L - 2*strip)/m; H2 = []
        for i, t in enumerate(T):
            gz = ground(w, t)
            if V.houses.buffer(-.1).contains(Point(w.p(t, 0, 1.2)[:2])): continue      # a neighbour stands there
            if i % 4 == 2 and gz < 27.: H.append(w.window(t, 1.4, round(gz - .05, 2), gz + 2.7, False, .2, 'door'))
            for h0, h1 in ((28., 29.2), (24.6, 26.6)):
                if h0 > gz + 1.1 and not (i % 4 == 2 and h0 < gz + 3.2): H.append(w.window(t, 1.2, h0, h1, False, .16, 'bars' if h0 < gz + 2.2 else 'window'))
            H2 += [w.window(t, 1.25, 31., 33.5, True, .17), w.window(t, 1.15, 35.5, 36.6, False, .16)]
        w.sheet(0, w.L, lo, deck, H, BLOCK, STONE); w.courses(0, w.L, lo, deck - .32, .06, lambda h, H=H: [(q[0] - .2, q[1] + .2) for q in H if q[2] - .2 < h < q[3] + .3], .52); level_wall(w, lo); w.sheet(0, w.L, deck, eave, H2, W, COLOUR['opera_side']); chains(w, .0, strip, deck, eave - .55); chains(w, w.L - strip, w.L, deck, eave - .55); w.cornice(0, w.L, eave, .6, .55, OLD)
    roof(Polygon([NW, SW, SE, NE]), eave, .42)
def disc(w, t, h, r, o, mat, tint=(1, 1, 1), n=24):
    a = np.linspace(0, 2*np.pi, n + 1); [w.face([(t, h, o), (t + r*np.cos(p), h + r*np.sin(p), o), (t + r*np.cos(q), h + r*np.sin(q), o)], (0, 0, 1), mat, tint) for p, q in zip(a, a[1:])]
def ring(w, t, h, r0, r1, o0, o1, n=24):
    a = np.linspace(0, 2*np.pi, n + 1); c = lambda r, p, o: (t + r*np.cos(p), h + r*np.sin(p), o)
    for p, q in zip(a, a[1:]): m = (p + q)/2; w.face([c(r0, p, o1), c(r1, p, o1), c(r1, q, o1), c(r0, q, o1)], (0, 0, 1), CUTSTONE, STONE); w.face([c(r1, p, o0), c(r1, q, o0), c(r1, q, o1), c(r1, p, o1)], (np.cos(m), np.sin(m), 0), CUTSTONE, STONE); w.face([c(r0, p, o0), c(r0, q, o0), c(r0, q, o1), c(r0, p, o1)], (-np.cos(m), -np.sin(m), 0), CUTSTONE, STONE)
def spin_disc(w, t, h, r, o0, o1, n=8):      # a round lump, like a leaf or fruit of a garland: a cone frustum looking out
    if LIGHT and r < .4: return
    a = np.linspace(0, 2*np.pi, n + 1); c = lambda s, p, o: (t + r*s*np.cos(p), h + r*s*np.sin(p), o); mid = o0 + (o1 - o0)*.6
    for p, q in zip(a, a[1:]): m = (p + q)/2; w.face([c(1, p, o0), c(1, q, o0), c(1, q, mid), c(1, p, mid)], (np.cos(m), np.sin(m), 0), CUTSTONE, STONE); w.face([c(1, p, mid), c(1, q, mid), c(.45, q, o1), c(.45, p, o1)], (np.cos(m), np.sin(m), 1), CUTSTONE, STONE)
    for p, q in zip(a, a[1:]): w.face([(t, h, o1), c(.45, p, o1), c(.45, q, o1)], (0, 0, 1), CUTSTONE, STONE)
def carving(name, w, *places):      # a finished piece of the statues session set on wall w at (t, h, o); all copies in one item. Near only: the light version keeps our plain lumps
    q = np.load(HERE.parent/f'statues/cache/crest_carlos_{name}.npz'); v, f = q['v'].astype(float), q['f']; n = np.zeros_like(v); np.add.at(n, f, np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, None]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    R = np.stack([[*w.out, 0], [*w.d, 0], [0, 0, 1.]]); P = np.concatenate([(v@R + w.p(*at_))[f] for at_ in places]); k = len(places); assert np.linalg.det(R) > .999, 'mirrored'; m = f'sc_carlos_{name}'
    carved.append(dict(name=f'big_carlos_{name}', mat=m, P=P, N=np.tile((n@R)[f], (k, 1, 1)), uv=np.tile(q['uv'], (k, 1, 1)))); tex = {'baseColorTexture': '', 'metallicRoughnessTexture': '_orm', 'normalTexture': '_n', 'occlusionTexture': '_orm'}; i = {'index': 0}
    LOOK[m] = dict(raw=dict(doubleSided=name in ('clock', 'panel'), pbrMetallicRoughness=dict(baseColorTexture=i, metallicRoughnessTexture=i, metallicFactor=0.), normalTexture=i, occlusionTexture=i), pics={a: HERE.parent/f'statues/tex/crest_carlos_{name}{b}.webp' for a, b in tex.items()})      # both sides drawn where leaves on a wall have no backs; arms and urns are closed
def pole(a, b, r, mat='sc_white', n=6):
    u = (b - a)/np.linalg.norm(b - a); v = np.cross(u, [1., 0, 0]); v /= np.linalg.norm(v); w = np.cross(u, v); A = np.linspace(0, 2*np.pi, n + 1); R = [v*np.cos(t)*r + w*np.sin(t)*r for t in A]
    for i in range(n): pile.quad(tuple(a + R[i]), tuple(a + R[i + 1]), tuple(b + R[i + 1]*.6), tuple(b + R[i]*.6), mat)
# ---------- the other four: true size, plain (their order for later: ORDERS.md)
def cutby(g, a, b):      # (left of the line a -> b, right of it)
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/math.dist(a, b); n = np.array([-d[1], d[0]]); p, q = a - 900*d, a + 900*d; s = Polygon([p, q, q + 900*n, p + 900*n]); return only(g.intersection(s)), only(g.difference(s))
def others():
    n = {}; g = V.HOUSE['w146784835']; a, b = np.array((-401.74, -377.85)), np.array((-425., -431.31)); d = (b - a)/math.dist(a, b); r = np.array([-d[1], d[0]]); at_ = lambda s: (tuple(a + d*s), tuple(a + d*s + r))      # São Luiz: north wing, house, stage tower
    north, rest = cutby(g, *at_(.5)); hall, stage = cutby(rest, *at_(39.)); parts = sorted([north, hall, stage], key=lambda q: -q.centroid.y)
    n['São Luiz'] = [plain(parts[0], 'w146784835', 42.4, [(38.4, 40.6, 1.2, False), (34.4, 37., 1.2, True), (30.6, 33., 1.3, False)], COLOUR['luiz'], cap=.3, bands=(33.7,)), plain(parts[1], 'w146784835', 46.9, [(42.4, 44.6, 1.3, False), (37.2, 40.6, 1.5, True), (32.4, 35.4, 1.7, False), (28., 30.6, 1.5, False)], COLOUR['luiz'], 3.6, cap=.3, bands=(36.2, 41.6)), plain(parts[2], 'w146784835', 52.4, [(42.4, 44.6, 1.2, False), (37.2, 40.6, 1.4, True), (32.4, 35.4, 1.4, False), (27.5, 30.2, 1.4, False)], COLOUR['luiz'], 3.9, cap=.4, bands=(36.2, 41.6))]
    g = V.HOUSE['w96321716']; s0, s1 = np.array((-321.58, -415.15)), np.array((-343.19, -519.82)); d = (s1 - s0)/math.dist(s0, s1); o = np.array([-d[1], d[0]]); o = o if g.contains(Point(s0 + d*30 + o*3)) else -o; quad = lambda a, b, t0, t1: only(g.intersection(Polygon([s0 + d*a + o*t0, s0 + d*b + o*t0, s0 + d*b + o*t1, s0 + d*a + o*t1]))); C = COLOUR['museum']      # museum: street wing, sculpture terrace behind its wall, south block, old convent behind
    R = [(24.4, 26.4, 1.15, True), (20.9, 22.9, 1.15, False), (17.4, 19.4, 1.1, False)]; n['museum'] = [plain(quad(-6, 56, -2, 8.5), 'w96321716', 28., R, C, 3.6, cap=.12, bands=(23.6,)), plain(quad(56, 92, -2, 11.5), 'w96321716', 18.8, [], C, cap=0.), plain(quad(92, 130, -2, 14), 'w96321716', 27.9, R + [(13.4, 15.6, 1.1, False)], C, 3.6, cap=.12, bands=(23.6,)), plain(quad(-6, 56, 8.5, 60), 'w96321716', 29.6, [], C, cap=.3), plain(quad(56, 92, 11.5, 60), 'w96321716', 29.6, R, C, cap=.3), plain(quad(92, 130, 14, 60), 'w96321716', 29.4, [], C, cap=.3)]
    w = Wall(s0 + d*56, s0 + d*92) if Wall(s0 + d*56, s0 + d*92).out@o < 0 else Wall(s0 + d*92, s0 + d*56); w.box(0, w.L, 18.7, 21.6, -.45, 0, W, C, 'lr'); w.rect(0, w.L, 18.7, 21.6, -.45, W, C, (0, 0, -1)); w.box(-.05, w.L + .05, 21.6, 21.75, -.55, .1, CUTSTONE, STONE)
    g = V.HOUSE['r3264274']; low = only(g.intersection(box(-330, -530, -291, -496))); C = COLOUR['school']; R = [(38.3, 40.1, 1.05, False), (34., 36.1, 1.1, False), (29.6, 32., 1.15, False), (25.6, 27.8, 1.15, False), (21.6, 23.8, 1.1, False), (17.4, 19.6, 1.1, False), (13.2, 15.4, 1.1, False)]
    n['art school'] = [plain(only(g.difference(low)), 'r3264274', 41.6, R, C, 3.5, cap=.3, most=6.), plain(low, 'r3264274', 36.6, R[2:], C, 3.5, cap=.3, most=6.)]
    g = V.HOUSE['w481297693']; w = Wall((-213.06, -510.99), (-206.13, -496.16)); w = w if not g.contains(Point(w.p(w.L/2, 0, .5)[:2])) else Wall(w.b, w.a); z = min(ground(w, t) for t in (1, w.L/2, w.L - 1)); C = COLOUR['gallery']; sill = z + 6.6; gate = w.window(w.L*.62, 5., round(ground(w, w.L*.62) - .1, 2), sill - 1.5, False, .3, 'gate'); w.sheet(0, w.L, z - .8, sill, [gate], W, C); [w.box(t - .22, t + .22, z - .5, sill, 0, .1, CUTSTONE, STONE, 'lr') for t in (.3, w.L*.27, w.L - .3)]      # gallery house (166): ochre wall with a barred gate, dark green louvred gallery above; near by, shutters, balcony and bars are parts/windows/gallery.js (added in near.js)
    if LIGHT: w.box(0, w.L, sill - .25, sill, 0, .9, 'sc_leafgreen', (1, 1, 1)); w.rect(0, w.L, sill - .1, 35.7, -.05, 'sc_leafgreen'); w.box(0, w.L, sill + .98, sill + 1.03, .83, .89, 'sc_iron')
    if LIGHT:
        w.face([(0, sill, .02), (w.L, sill, .02), (w.L, sill + .15, -.05), (0, sill + .15, -.05)], (0, .3, 1), 'sc_leafgreen'); [w.box(t - .01, t + .01, sill, sill + 1., .85, .87, 'sc_iron', sides='lr') for t in (.15, 9.15)]
        for t in np.linspace(.06, w.L - .06, 9): w.box(t - .06, t + .06, sill, 35.7, -.05, .07, 'sc_leafgreen', sides='lr'); w.box(t - .02, t + .02, sill, sill + 1., .84, .88, 'sc_iron')
    c = np.array(shapely.orient_polygons(g).exterior.coords)
    for a, b in zip(c, c[1:]):
        v = Wall(a, b)
        if abs(v.d@w.d) < .99 or (Point(a).distance(Point(w.a)) > 1 and Point(a).distance(LineString([w.a, w.b])) > .4): v.rect(0, v.L, at(*v.p(v.L/2, 0, 1.)[:2], 1) - 1.5, 35.7, 0, W, C)
    roof(g, 35.7, .12); return n
LOW = Polygon([(-358.6, -347.5), (-351.7, -322.3), (-359.2, -320.2), (-358.7, -318.3), (-369., -315.4), (-369.6, -317.5), (-377.6, -315.2), (-386.6, -336.), (-387.1, -339.4)])      # one storey with a flat top at 33.0 on the tram street, Rua Paiva de Andrada 1-15B: city survey and laser; dark awnings (photo 44), tall trees behind it (221). Not in the map, so not in V.HOUSE
YARDHOUSE = Polygon([(-396.5, -527.), (-386.8, -501.2), (-384.4, -494.7), (-387.6, -493.5), (-396.3, -490.2), (-408.6, -522.3), (-402.2, -524.8)])      # Rua dos Duques de Bragança 6-6B, not in the map: city survey; laser: eaves 35, ridge 38.3, stands free in its yard
def low():
    c = np.array(shapely.orient_polygons(LOW).exterior.coords); C = COLOUR['museum']; n = 0
    for a, b in zip(c, c[1:]):
        w = Wall(a, b); z = [float(v) for v in V.Z(np.array([w.p(t, 0, .4)[:2] for t in np.linspace(0, w.L, max(2, int(w.L/2)))]))]; foot = min(z) - .8; stops.append([*a, *b, foot, 33.5])      # every side: until 24 December one could walk in through the short ones
        if w.L < 24 or w.out[0] < .5: w.rect(0, w.L, foot, 33., 0, W, C); continue
        m = 7; e = w.L/m; holes = []
        for i in range(m):
            t = (i + .5)*e; g = float(V.Z(np.array([w.p(t, 0, .4)[:2]]))[0]); holes.append(w.window(t, 1.3 if i in (2, 5) else 2.3, round(g + (.02 if i in (2, 5) else .55), 3), 30.5, False, .17, 'door' if i in (2, 5) else 'window')); n += 1
            if i not in (2, 5): w.face([(t - 1.5, 30.95, .03), (t + 1.5, 30.95, .03), (t + 1.5, 30.2, 1.25), (t - 1.5, 30.2, 1.25)], (0, 1, 1), 'sc_iron'); w.face([(t - 1.5, 30.93, .03), (t + 1.5, 30.93, .03), (t + 1.5, 30.18, 1.25), (t - 1.5, 30.18, 1.25)], (0, -1, -1), 'sc_iron'); w.rect(t - 1.5, t + 1.5, 29.98, 30.2, 1.25, 'sc_iron'); w.rect(t - 1.5, t + 1.5, 29.98, 30.2, 1.24, 'sc_iron', n=(0, 0, -1))
        w.sheet(0, w.L, foot, 33., holes, W, C); w.cornice(0, w.L, 32.2, .22, .3); w.box(-.05, w.L + .05, 33., 33.1, -.3, .06, CUTSTONE, STONE); w.rect(-.05, w.L + .05, 32.6, 33.1, -.3, CUTSTONE, STONE, (0, 0, -1))
    for k in (.08, .16, .24): q = np.array(shapely.orient_polygons(LOW.buffer(-k, join_style='mitre')).exterior.coords); stops.extend([*np.round(a, 2).tolist(), *np.round(b, 2).tolist(), 26.3, 33.5] for a, b in zip(q, q[1:]))      # 30 cm thick: to the walk a line is 10 cm wide and a step 10 cm long, so where walls meet one could slip through (Sky, 24 December)
    roof(LOW, 32.65, 0., over=0., mat=BLOCK); n += plain(YARDHOUSE, None, 35., [(h, h + 1.95, 1.1, False) for h in (32.1, 28.9, 25.7, 22.5, 19.4)], COLOUR['luiz'], 3.4); g = np.array(shapely.orient_polygons(YARDHOUSE).exterior.coords); stops.extend([*a, *b, 14., 35.] for a, b in zip(g, g[1:])); return n
def skirt():      # upright faces along our outline where our ground and the simple city's stand at different heights, parapets where it falls away: skirt.py
    d = json.loads((HERE/'data/skirt.json').read_text()); C = COLOUR['museum']
    for ax, ay, bx, by, z0, z1 in d['face']: w = Wall((ax, ay), (bx, by)); w.rect(0, w.L, z0, z1, 0, W, C)
    for ax, ay, bx, by, z0, za, zb in [*d['parapet'], (-240.62, -593.38, -238.87, -593.38, 10.7, 15.54, 15.54)]:      # the last one: on to the corner house, over Município's strip
        w = Wall((ax, ay), (bx, by)); L = w.L; f = lambda t0, o0, h0, t1, o1, h1, n, m, c: w.face([(t0, h0[0], o0), (t1, h0[1], o1), (t1, h1[1], o1), (t0, h1[0], o0)], n, m, c); foot, neck, tip = (z0, z0), (za - .08, zb - .08), (za, zb)
        for o, e, s in ((0, .05, 1), (-.25, -.3, -1)): f(0, o, foot, L, o, neck, (0, 0, s), W, C); f(0, e, neck, L, e, tip, (0, 0, s), CUTSTONE, STONE)
        for q, h, s in ((0, za, -1), (L, zb, 1)): f(q, -.25, foot, q, 0, (h, h), (s, 0, 0), W, C)
        w.face([(0, za, -.3), (L, zb, -.3), (L, zb, .05), (0, za, .05)], (0, 1, 0), CUTSTONE, STONE)
    s = np.array([(-240.62, -593.6, 14.44), (-240.62, -591.4, 14.51), (-240.62, -589.6, 14.53), (-240.62, -587.8, 14.52), (-240.62, -586., 14.42), (-240.62, -583.99, 14.10), (-239., -582.5, 13.83), (-237.4, -581.2, 13.59), (-235.9, -579.9, 13.28), (-234.26, -578.43, 12.92), (-232.63, -577.01, 12.51), (-229.51, -574.28, 11.74)])      # the same towards Município: 2 cm under the lower of both footways, 45 cm to each side
    d_ = np.gradient(s[:, :2], axis=0); n = np.stack([-d_[:, 1], d_[:, 0]], 1)/np.hypot(*d_.T)[:, None]*.45; l, r = np.c_[s[:, :2] + n, s[:, 2]], np.c_[s[:, :2] - n, s[:, 2]]
    for i in range(len(s) - 1): pile.quad(tuple(r[i]), tuple(r[i + 1]), tuple(l[i + 1]), tuple(l[i]), CUTSTONE, SHADE)
    e = shapely.get_coordinates(shapely.segmentize(V.OUT.exterior.intersection(box(-349.5, -314.6, -346., -309.6)), .7), return_index=True)      # a slit of some cm between Chiado's paving and ours: a narrow stone under both
    for (p, q) in ((e[0][k], e[0][k + 1]) for k in range(len(e[0]) - 1) if e[1][k] == e[1][k + 1]):
        n = np.array([-(q - p)[1], (q - p)[0]])/max(math.dist(p, q), 1e-9)*.16; h = [float(v) - .03 for v in V.Z(np.array([p, q]))]; pile.quad((*(p - n), h[0]), (*(q - n), h[1]), (*(q + n), h[1]), (*(p + n), h[0]), CUTSTONE, SHADE)
def fountain():      # square basin let into the slabs, 3 x 3 m (285, 299); the jet comes with the water of the specialists
    c = np.array((-333.7, -346.7)); u = np.array((.978, -.208)); v = np.array((.208, .978)); z = float(V.Z(c)[0]); q = [c + u*a + v*b for a, b in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))]
    for a, b in zip(q, q[1:] + q[:1]): w = Wall(a, b); w.box(0, w.L, z - .3, z + .09, -.42, 0, CUTSTONE, STONE, 't'); w.rect(.42, w.L - .42, z, z + .09, -.42, CUTSTONE, SHADE, (0, 0, -1)); stops.append([*a, *b, z - 1, z + 1.5])
    pile.quad(*[(*(c + (p - c)*.73), z + .03) for p in q], 'sc_water')      # not sc_glass: the windows kit takes that for a window
def bookman():      # bronze man with an open book for a head (216, 218), by the statues session: front +x, origin on the ground, plinth 1.12 x .94; his back to the cream house
    c = np.array((-318., -338.5)); house = V.HOUSE['w96494557']; n = c - np.array(shapely.ops.nearest_points(house, Point(c))[0].coords[0]); n /= np.linalg.norm(n); s = np.array([-n[1], n[0]]); q = [c + n*a*.47 + s*b*.56 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; h = V.Z(np.array(q)); z = float(h.min()) + .05; assert np.ptp(h) < .2, ('the slabs are too steep for his plinth', h)
    d = np.load(HERE.parent/f"statues/cache/bookman{'_far' if LIGHT else ''}.npz"); R = np.stack([[*n, 0], [*s, 0], [0, 0, 1.]]); top = float(d['col'].max()); LOOK['sc_bronze'] = dict(col=(top*.5, top*.52, top*.56), rough=.5, metal=.5)      # the colours are dark: spread over the full range, or 8 bits show as bands
    carved.append(dict(name='big_bookman', mat='sc_bronze', P=(d['v']@R + [*c, z])[d['f']], N=(d['n']@R)[d['f']], uv=np.zeros((len(d['f']), 3, 2)), tint=(d['col']/top)[d['f']])); stops.extend([*q[j], *q[(j + 1) % 4], z - 1, z + 3] for j in range(4))
def green():      # places of the small-objects session's trees (parts/trees_lamps/trees_sao_carlos.glb, 9 m high models): where the laser sees a crown over street, square, island or garden, the trunk off the road -> data/plants.json [x, y, z, size, turn, kind, width]. A crown stays out of the house beside it: narrower than high, at least half
    out = []; free = V.open_.difference(V.houses.buffer(1.6))
    for x, y, z, top, area in json.loads((HERE/'data/trees.json').read_text()):
        p = Point(x, y); road = V.road.buffer(.6)
        if area < 9 or top - z < 4 or not V.OUT.contains(p) or V.houses.contains(p): continue
        if road.contains(p) or not free.contains(p): q = shapely.ops.nearest_points(free.difference(road), p)[0]; p = q if q.distance(p) < 3.5 else None      # a crown leans over the road, its trunk stands beside it
        if p is None or any(math.hypot(p.x - o[0], p.y - o[1]) < 3 for o in out): continue
        g = float(V.Z([p.x, p.y])[0]) + .05; kind, wide = ('lime', 3.3) if len(out) % 3 == 2 else ('celtis', 4.1); size = min(top - g, 20)/9
        out.append([round(p.x, 2), round(p.y, 2), round(g, 2), round(size, 3), round(len(out)*2.4 % 6.28, 2), kind, round(min(size, max((V.houses.distance(p) + .5)/wide, size/2)), 3)])
        if V.street.contains(p): stops.extend([[p.x + .3*math.cos(a), p.y + .3*math.sin(a), p.x + .3*math.cos(a + 1.571), p.y + .3*math.sin(a + 1.571), g - 1, g + 4] for a in (0, 1.571, 3.142, 4.712)])
    front = LineString([(-351.7, -322.3), (-358.6, -347.5)]); out = [o for o in out if not (LOW.contains(Point(o[:2])) and front.distance(Point(o[:2])) < 4.5) and not YARDHOUSE.buffer(.8).contains(Point(o[:2]))]      # not through the front of the low house; those further back stand in its yard
    (HERE/'data/plants.json').write_text(json.dumps(out)); return len(out)
def build():
    opera(); a = sum(len(v) for v in pile.q.values()); n = others(); n['missing houses'] = low(); skirt(); fountain(); bookman(); items = pile.items('big') + carved; P = np.concatenate([i['P'].reshape(-1, 3) for i in items]); assert np.isfinite(P).all() and P[:, 2].max() < 60 and P[:, 2].min() > -9; return items, a, n
if __name__ == '__main__':
    items, a, n = build(); used = {i['mat'] for i in items}; save(HERE/'big.glb', items, {m: v for m, v in LOOK.items() if m in used}); trees = green(); (HERE/'walk-big.json').write_text(json.dumps(dict(walls=[[round(float(v), 2) for v in (*s[2:4], *s[:2], *s[4:])] for s in stops]))); print('opera', a, 'triangles; windows', n, '; trees', trees)
    LIGHT, pile, carved = True, Pile(), []; items, a, _ = build(); save(HERE/'big_light.glb', items, {m: {k: v for k, v in LOOK[m].items() if k != 'n'} for m in {i['mat'] for i in items}})
