# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The buildings people know here, by hand from laser heights (cache/prof.py) and photos. Every maker takes (m, fine): fine=False is the light far version, fine=True adds frames, bars, mouldings.
Heights are true (Rossio's road = 0): the river front lies near -6.7."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
from kit import Front, Model, arch, beam, crest, lathe, tri
STONE, PALE, WHITE, PINK, ROOF, CONC, DARK = (.62, .57, .48), (.70, .66, .58), (.86, .85, .80), (.62, .29, .26), (.62, .72, 1.0), (.72, .69, .62), (.028, .029, .031)
WALLS, POSTS = [], []
def stop(ring, z0, z1):      # what the walker bumps into: free side on the left of a -> b, so clockwise round a block
    r = list(shapely.geometry.polygon.orient(Polygon(ring), -1).exterior.coords); WALLS.extend([[*(round(float(v), 2) for v in (*a, *b)), round(z0, 1), round(z1, 1)] for a, b in zip(r, r[1:])])
def V(*p): return np.array(p, float)
def gable(m, ring, za, zr, wall, col, over=.35, walls=True, mat='clay', roofcol=ROOF):
    """Pitched roof on a four-sided ring a b c d: eaves on ab and cd, ridge half way; the gable ends closed with the wall's material."""
    a, b, c, d = (V(*p) for p in ring); e, f = (a + d)/2, (b + c)/2; u = (b - a)/np.hypot(*(b - a)); v = (d - a)/np.hypot(*(d - a)); k = (zr - za)/(np.hypot(*(d - a))/2); a1, b1, c1, d1 = a - v*over, b - v*over, c + v*over, d + v*over; zo = za - k*over; q = lambda p, z: (*p, z)
    m.quad(mat, q(a1, zo), q(b1, zo), q(f, zr), q(e, zr), roofcol); m.quad(mat, q(c1, zo), q(d1, zo), q(e, zr), q(f, zr), roofcol); m.tris(wall, [[q(b, za), q(c, za), q(f, zr)], [q(d, za), q(a, za), q(e, zr)]], col)
    m.quad('plain', q(b1, zo), q(a1, zo), q(a, zo), q(b, zo), (.55, .5, .42)); m.quad('plain', q(d1, zo), q(c1, zo), q(c, zo), q(d, zo), (.55, .5, .42))
def windows(f, holes, fine, bars=(2, 3), w=.2, col=PALE, barcol=(.75, .75, .72), deep=.25, grid=None):
    for h in holes:
        f.surround('stone', h, w, .05, col)
        if fine: f.bars('plain', h, *bars, o=-deep + .06, col=barcol)
        if grid and fine:
            y0, z0, y1, z1 = Polygon(h).bounds; [f.box('iron', y - .012, y + .012, z0, z1, -.06, -.03, ends=False, under=False) for y in np.linspace(y0, y1, max(2, round((y1 - y0)/.16)) + 1)[1:-1]]; [f.box('iron', y0, y1, z - .012, z + .012, -.06, -.03, ends=False, under=False) for z in np.linspace(z0, z1, max(2, round((z1 - z0)/.4)) + 1)[1:-1]]
# ---------- Chafariz d'El-Rei and the little palace above it (photos 6 8 9 12 14 28 34)
def urn(m, c, fine, s=1.): lathe(m, 'stone', [(.16*s, 0), (.16*s, .16*s), (.07*s, .24*s), (.10*s, .40*s), (.26*s, .62*s), (.30*s, .86*s), (.22*s, .92*s), (.27*s, 1.0*s), (0, 1.0*s)] if fine else [(.17*s, 0), (.08*s, .3*s), (.28*s, .75*s), (.27*s, 1.0*s), (0, 1.0*s)], c, 10 if fine else 5, PALE)
def needle(m, c, fine, s=1.): lathe(m, 'stone', [(.20*s, 0), (.20*s, .3*s), (.10*s, .36*s), (.21*s, .5*s), (0, 1.5*s)], c, 4, PALE)
def fountain(m, fine):
    f = Front(m, (667.22, -703.18), (687.39, -694.06)); L, z0, zm, zt = f.L, -8.05, 0., 4.4; c = L/2; tone = (.70, .66, .58)
    med = [L*.25, c, L*.75]; slot = [arch(y - .45, y + .45, -5.55, -5.3, 0) for y in med]; f.wall('blocks', z0, zm, slot, tone, .3)
    pil = [(c + s*1.55, .8) for s in (-1, 1)] + [(L*q + s*1.35, .6) for q in (.25, .75) for s in (-1, 1)] + [(.45, .9), (L - .45, .9)]
    for y, w in pil:
        if fine:      # rusticated drums, 3 cm joints
            for z in np.arange(z0, -2.3, .46): f.box('stone', y - w/2, y + w/2, z, min(z + .43, -2.0), 0, .17, PALE, under=False)
        else: f.box('stone', y - w/2, y + w/2, z0, -2.0, 0, .17, PALE, under=False)
        f.box('stone', y - w/2, y + w/2, -1.6, -.35, 0, .15, PALE, under=False)
    for z, h, o in ((-2.0, .22, .26), (-1.78, .18, .42), (-.35, .15, .3), (-.2, .2, .5), (-5.0, .16, .14)): f.box('stone', 0, L, z, z + h, 0, o, PALE)
    apex = [(c - 2.35, -1.6), (c + 2.35, -1.6), (c, -.42)]; f.face('stone', Polygon(apex).buffer(-.22), .3, (.55, .51, .44)); r = Polygon(apex).difference(Polygon(apex).buffer(-.22)); f.face('stone', r, .5, PALE); [m.quad('stone', f.at(*p, .1), f.at(*q, .1), f.at(*q, .5), f.at(*p, .5), PALE) for p, q in zip(apex, apex[1:] + apex[:1])]
    edges = sorted([0, L] + [y + s*w/2 for y, w in pil for s in (-1, 1)]); gaps = [(a + .22, b - .22) for a, b in zip(edges[2::2], edges[3::2]) if b - a > 1.0]; assert len(gaps) == 7, gaps      # raised panels between the pilasters
    for a, b in gaps if fine else ():
        for lo, hi in ((-4.65, -2.25), (-7.0, -5.75)): f.box('stone', a, b, lo, hi, 0, .06, (.74, .71, .64), under=False)
    for y in med:      # coats of arms: the statues team's piece near, ovals from afar
        if fine: crest(f, 'well', y, -3.45, .06, (.84, .82, .78)); continue
        ring = lambda ry, rz, z: [(y + ry*math.cos(t), z + rz*math.sin(t)) for t in np.arange(18)*math.tau/18]
        for ry, rz, o, col in ((.95, 1.02, .16, PALE), (.72, .82, .24, (.5, .46, .39)), (.42, .56, .32, PALE)): f.face('stone', Polygon(ring(ry, rz, -3.4)), o, col); [m.quad('stone', f.at(*p, 0), f.at(*q, 0), f.at(*q, o), f.at(*p, o), col) for p, q in zip(ring(ry, rz, -3.4), ring(ry, rz, -3.4)[1:] + ring(ry, rz, -3.4)[:1])]
    for y in np.linspace(1.6, L - 1.6, 9) if fine else (): f.box('iron', y - .05, y + .05, -6.62, -6.5, .05, .4); f.box('blocks', y - .55, y + .55, z0, -7.35, .06, .75, tone, under=False); f.box('water', y - .43, y + .43, -7.4, -7.342, .16, .64, ends=False, under=False)
    g = Front(m, f.at(0, 0, -1.)[:2], f.at(L, 0, -1.)[:2]); win = [arch(L*q - .5, L*q + .5, 1.35, 2.6, 0) for q in (.15, .28, .72, .85)] + [arch(c - .75, c + .75, .05, 2.9, 0)]; m.quad('slab', f.at(0, zm, .0), f.at(L, zm, 0), g.at(L, zm), g.at(0, zm), PALE)
    g.wall('blocks', zm, zt, win, tone, .35); windows(g, win, fine, w=.18, grid=True)
    for y in [L*q + s*.95 for q in (.15, .28, .72, .85) for s in (-1, 1)] + [c - 1.3, c + 1.3, .3, L - .3]: g.box('stone', y - .16, y + .16, zm, 3.75, 0, .09, PALE, under=False)
    for z, h, o in ((3.75, .2, .15), (3.95, .2, .38), (4.15, .25, .58)): g.box('stone', 0, L, z, z + h, 0, o, PALE)
    g.box('stone', 0, L, 4.4, 5.15, -.32, 0, tone, under=False); m.quad('stone', g.at(L, 4.4, -.32), g.at(0, 4.4, -.32), g.at(0, 5.15, -.32), g.at(L, 5.15, -.32), tone)
    for i, y in enumerate(np.linspace(.5, L - .5, 10)): (urn if i % 2 else needle)(m, g.at(y, 5.15, -.16), fine)
    for i, y in enumerate((c - 4.6, c - 2.2, c + 2.2, c + 4.6, 1.2, L - 1.2)): (urn if i % 2 == 0 else needle)(m, f.at(y, 0, -.35), fine, .9)
    a, b = f.at(0, 0, -14)[:2], f.at(L, 0, -14)[:2]; m.flat('calcada', Polygon([g.at(0, 0)[:2], g.at(L, 0)[:2], b, a]), 4.4, (.55, .53, .49))
    for p, q in (((0, -14), (0, -1)), ((L, -1), (L, -14))): m.quad('lime', (*f.at(p[0], 0, p[1])[:2], -7.5), (*f.at(q[0], 0, q[1])[:2], -7.5), (*f.at(q[0], 0, q[1])[:2], 4.4), (*f.at(p[0], 0, p[1])[:2], 4.4), WHITE)
    for p, q in ((f.at(0, 0, -1), f.at(0, 0, 0)), (f.at(L, 0, 0), f.at(L, 0, -1))): m.quad('blocks', (*p[:2], z0), (*q[:2], z0), (*q[:2], 0), (*p[:2], 0), tone)
    r = Front(m, f.at(0, 0, 2.95)[:2], f.at(L, 0, 2.95)[:2])      # the basin: floor, walls, rail of iron crosses on the pavement
    m.flat('slab', Polygon([f.at(0, 0)[:2], f.at(0, 0, 2.95)[:2], f.at(L, 0, 2.95)[:2], f.at(L, 0)[:2]]), -8.0, (.5, .48, .44)); top = -6.62
    m.quad('blocks', r.at(L, z0), r.at(0, z0), r.at(0, top + .1), r.at(L, top + .1), tone); [m.quad('blocks', f.at(y, z0, a), f.at(y, z0, b), f.at(y, top + .1, b), f.at(y, top + .1, a), tone) for y, a, b in ((0, 2.95, 0), (L, 0, 2.95))]
    r.box('stone', 0, L, top - .2, top + .28, 0, .3, PALE, under=False); m.quad('stone', r.at(L, top - .2), r.at(0, top - .2), r.at(0, top + .28), r.at(L, top + .28), PALE)
    n = 12
    for i in range(n + 1): beam(m, 'iron', r.at(L*i/n, top + .2, .15), r.at(L*i/n, top + 1.15, .15), .035)
    beam(m, 'iron', r.at(0, top + 1.12, .15), r.at(L, top + 1.12, .15), .03)
    for i in range(n):
        a, b = L*i/n, L*(i + 1)/n; [beam(m, 'iron', r.at(p, zp, .15), r.at(q, zq, .15), .018) for p, zp, q, zq in ((a, top + .3, b, top + 1.1), (a, top + 1.1, b, top + .3))[:2 if fine else 1]]
    stop([f.at(-.1, 0, 3.25)[:2], f.at(L + .1, 0, 3.25)[:2], f.at(L + .1, 0, 0)[:2], f.at(-.1, 0, 0)[:2]], -9, -5.4)
def bougain(m, fine):      # the red hedge on the terrace, from afar; near: parts/trees_lamps/trigo_green.glb
    if fine: return
    f = Front(m, (667.22, -703.18), (687.39, -694.06)); R = np.random.default_rng(3)
    for y in np.linspace(1.2, f.L - 4.2, 12): s = R.uniform(.8, 1.15); lathe(m, 'plain', [(.2, 0), (.95*s, .3), (1.05*s, .9), (.6*s, 1.45*s), (0, 1.7*s)], f.at(y, 4.6, -2.3), 7, (.26, .03, .07))
CREAM = (.74, .66, .50)
def balcony(f, y0, y1, z, out, fine, h=1.0):
    f.box('stone', y0, y1, z - .22, z, 0, out, CREAM); n = max(2, round((y1 - y0)/(.13 if fine else .9))); m = f.m
    for y in np.linspace(y0 + .05, y1 - .05, n + 1): beam(m, 'iron', f.at(y, z, out - .06), f.at(y, z + h, out - .06), .012 if fine else .02)
    for a, b in (((y0 + .05, out - .06), (y1 - .05, out - .06)), ((y0 + .05, 0), (y0 + .05, out - .06)), ((y1 - .05, 0), (y1 - .05, out - .06))): beam(m, 'iron', f.at(a[0], z + h, a[1]), f.at(b[0], z + h, b[1]), .025)
def palace(m, fine):
    f = Front(m, (669.13, -695.87), (684.21, -689.14)); L, T, z0, top = f.L, 12.4, 4.35, 10.9; back = 14.5
    lo = [arch(y - w/2, y + w/2, 5.3, 7.55, w/2*.96) for y, w in ((1.7, 1.5), (4.3, 1.25), (9.4, 1.25))] + [arch(5.55, 8.15, 5.3, 7.75, 1.2), arch(10.5, 12.0, 4.5, 7.6, .74), arch(13.2, 15.6, 5.3, 7.7, 1.15)]
    twin = lambda y, w=.62, z=8.95, h=1.55: [arch(y - w - .08, y - .08, z, z + h, w/2*.95), arch(y + .08, y + w + .08, z, z + h, w/2*.95)]; quat = lambda y, z=9.75, r=.34: list(shapely.union_all([shapely.Point(y + dx, z + dz).buffer(r*.9, 3) for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r))]).exterior.coords)[:-1]
    up = [h for y in (1.7, 6.85, 11.25) for h in twin(y)] + [quat(4.3), quat(9.3)] + twin(13.7) + twin(15.1); tower = [[(y + .36*math.cos(t), 11.75 + .36*math.sin(t)) for t in np.arange(12)*math.tau/12] for y in (13.4, 14.4, 15.4)]
    f.wall('rubble', z0, 12.6, lo + up + tower, (.95, .95, .95), .28, shape=box(0, z0, T, top).union(box(T, z0, L, 12.6)), rcol=CREAM); windows(f, lo, fine, (3, 3), .24, CREAM, (.8, .8, .76)); windows(f, up, fine, (1, 3), .13, CREAM, (.3, .32, .3)); windows(f, tower, False, w=.12, col=CREAM)
    f.box('stone', 0, L, 7.98, 8.1, 0, .12, CREAM); f.face('tiles', box(0, 8.1, L, 8.55), .03, (.42, .55, .95)); f.box('stone', 0, L, 8.55, 8.68, 0, .14, CREAM); f.box('stone', 0, T, top - .2, top, 0, .22, CREAM); f.box('stone', T, L, 12.35, 12.6, 0, .2, CREAM)
    for y in (.18, 2.95, 5.05, 8.55, 10.2, T, L - .18): f.box('stone', y - .17, y + .17, z0, top - .2 if y < 12 else 12.35, 0, .07, CREAM, under=False)
    for y in (3.12, 5.25, 8.3, 9.97): f.box('plain', y - .17, y + .17, z0 + .6, 10.4, 0, .05, (.03, .035, .035), under=False)
    f.box('white', 0, T, top, 11.75, -.12, 0, (1.15, 1.12, 1.0), under=False)      # white lattice parapet with stone balls
    if fine: [f.box('plain', y - .04, y + .04, top + .12, 11.6, 0, .03, (.36, .33, .27), ends=False, under=False) for y in np.arange(.25, T, .32)]
    for y in np.linspace(.25, T - .4, 6): lathe(m, 'stone', [(.10, 0), (.10, .12), (.24, .3), (.24, .42), (.1, .6), (0, .66)], f.at(y, 11.75, -.06), 8 if fine else 5, CREAM)
    for y in (1.7, 6.85, 11.25): balcony(f, y - 1.0, y + 1.0, 8.9, .5, fine)
    balcony(f, 12.75, L + .1, 8.9, .75, fine); balcony(f, 12.2, L + .3, 13.0, 1.0, fine)
    q = lambda y, o: f.at(y, 0, o)[:2]; m.prism('lime', [q(0, -.3), q(T, -.3), q(T, -back), q(0, -back)], 0., top + .4, (.70, .42, .38), topmat='plain', topcol=(.4, .37, .33)); m.prism('lime', [q(T, -.3), q(L, -.3), q(L, -5.2), q(T, -5.2)], z0, 12.95, (.70, .42, .38), topmat='plain', topcol=(.4, .37, .33)); m.prism('lime', [q(T, -5.2), q(L - 1.4, -5.2), q(L - 1.4, -back + 3), q(T, -back + 3)], 0., 11.4, (.72, .5, .42), topmat='plain', topcol=(.4, .37, .33))
    for a, b, l in ((q(L, 0), q(L, -.3), 12.6), (q(0, -.3), q(0, 0), top)): m.quad('rubble', (*a, z0), (*b, z0), (*b, l), (*a, l))
    r = [q(T + .45, -1.0), q(L - .35, -1.0), q(L - .35, -4.6), q(T + .45, -4.6)]; o = shapely.geometry.polygon.orient(Polygon(r)).exterior.coords      # the belvedere on the tower
    for a, b in zip(o, o[1:]): g = Front(m, a, b); h = [arch(g.L/2 - .55, g.L/2 + .55, 13.05, 15.2, .5)]; g.wall('tiles', 12.95, 15.8, h, (.9, .95, .95), .15); windows(g, h, fine, (2, 3), .16, CREAM, (.8, .8, .76)); g.box('stone', -.25, g.L + .25, 15.8, 16.0, -.3, .25, CREAM)
    m.flat('plain', Polygon(r), 16.0, (.4, .37, .33))
    for a, b in zip(o, o[1:]): g = Front(m, a, b); [beam(m, 'iron', g.at(y, 16.0, .1), g.at(y, 16.8, .1), .02) for y in np.linspace(0, g.L, 14 if fine else 5)]; beam(m, 'iron', g.at(0, 16.8, .1), g.at(g.L, 16.8, .1), .025)
# ---------- Museu do Fado, the pink pumping station (photos 172 173 185 164 170)
def museum(m, fine):
    f = Front(m, (890.77, -587.73), (861.95, -600.94)); L, z0, c0, c1, zc = f.L, -7.3, 10.5, 21.3, -7.0; c = (c0 + c1)/2
    lo = [arch(y - w/2, y + w/2, zc + a, zc + 4.15, .5) for ys in ((1.9, 5.25, 8.6), (L - 1.9, L - 5.0, L - 8.0)) for y, w, a in zip(ys, (1.35, 2.0, 1.35), (1.0, .35, 1.0))]; up = [arch(y - w/2, y + w/2, zc + 5.35, zc + 6.6, 0) for ys in ((1.9, 5.25, 8.6), (L - 1.9, L - 5.0, L - 8.0)) for y, w in zip(ys, (1.35, 1.75, 1.35))]
    gate = arch(c - 2.6, c + 2.6, zc + .15, zc + 11.4, 2.55, 14); shape = box(0, z0, L, zc + 9.2).union(box(c0, z0, c1, zc + 15.4)); f.wall('lime', 0, 0, lo + up + [gate], PINK, .3, shape=shape, rcol=(.55, .5, .42)); windows(f, lo, fine, (2, 3), .26, PALE); windows(f, up, fine, (2, 1), .24, PALE)
    f.surround('stone', gate, .62, .12, PALE, sill=False); f.bars('plain', gate, 8, 14, o=-.2, w=.07, col=(.62, .62, .58)); f.box('stone', c - 2.6, c + 2.6, zc + 7.75, zc + 8.05, -.28, .1, PALE); f.box('plain', c - 2.6, c + 2.6, zc + 2.9, zc + 4.7, -.25, .06, (.015, .10, .065)); f.face('plain', box(c - 2.6, zc + .15, c + 2.6, zc + 2.9), -.19, (.012, .035, .028))
    f.box('stone', c - .3, c + .3, zc + 11.35, zc + 12.3, 0, .24, PALE)
    f.box('stone', 0, L, z0, zc + .8, 0, .06, PALE, under=False) if not fine else [f.box('stone', a, b, z0, zc + .8, 0, .06, PALE, under=False) for a, b in ((0, 4.25), (6.25, c - 2.6), (c + 2.6, L - 6.), (L - 4., L))]
    for y, w in ((c0 + .55, 1.1), (c1 - .55, 1.1), (.45, .9), (L - .45, .9)): f.box('stone', y - w/2, y + w/2, z0, zc + (14.2 if 9 < y < 23 else 7.9), 0, .12, PALE, under=False)
    for y0, y1, z, h, o in ((0, L, 7.9, .3, .18), (0, L, 8.2, .22, .45), (0, c0, 9.2, .18, .16), (c1, L, 9.2, .18, .16), (c0 - .15, c1 + .15, 14.2, .3, .2), (c0 - .3, c1 + .3, 14.5, .25, .5), (c0, c1, 15.4, .2, .18)): f.box('stone', y0, y1, zc + z, zc + z + h, 0, o, PALE)
    line = (.70, .60, .44); hoop = lambda ring, w=.09: f.face('plain', Polygon(ring).difference(Polygon(ring).buffer(-w)), .03, line)      # cream lines on the pink
    for y0, y1 in ((c0 + 1.5, c0 + 2.35), (c1 - 2.35, c1 - 1.5)): [hoop([(y0 + d, zc + 1.3 + d), (y1 - d, zc + 1.3 + d), (y1 - d, zc + 7.3 - d), (y0 + d, zc + 7.3 - d)]) for d in (0, .22)]
    for s in (-1, 1): C = shapely.Point(c, zc + 8.85).buffer(3.75, 24); q = Polygon([(c + s*5.0, zc + 9.7), (c + s*5.0, zc + 13.7), (c + s*.7, zc + 13.7), (c + s*.7, zc + 9.7)]).difference(C); [f.face('plain', q.buffer(-d).difference(q.buffer(-d - .09)), .03, line) for d in (0, .28)]
    for a, b in ((.7, 3.1), (4.0, 6.5), (7.4, 9.9), (L - 3.1, L - .7), (L - 6.4, L - 4.0), (L - 9.7, L - 7.3)): hoop([(a, zc + 8.55), (b, zc + 8.55), (b, zc + 9.08), (a, zc + 9.08)], .07)
    q = lambda y, o: f.at(y, 0, o)[:2]; side = Front(m, f.b, (866.89, -611.65)); h = [arch(y - .6, y + .6, zc + 1.0, zc + 4.1, .5) for y in (2.2, 5.3, 8.4)] + [arch(y - .6, y + .6, zc + 5.35, zc + 6.6, 0) for y in (2.2, 5.3, 8.4)]; side.wall('lime', z0, zc + 9.2, h, PINK, .3); windows(side, h, fine, (2, 3), .24, PALE); [side.box('stone', 0, side.L, zc + z, zc + z + k, 0, o, PALE) for z, k, o in ((7.9, .3, .18), (8.2, .22, .45), (9.2, .18, .16))]; side.box('stone', 0, .9, z0, zc + 7.9, 0, .12, PALE, under=False)
    e = Front(m, (894.66, -596.15), f.a); h = [arch(y - .6, y + .6, zc + 1.0, zc + 4.1, .5) for y in (2.3, 6.2)]; e.wall('lime', z0, zc + 9.2, h, PINK, .3); windows(e, h, fine, (2, 3), .24, PALE); [e.box('stone', 0, e.L, zc + z, zc + z + k, 0, o, PALE) for z, k, o in ((7.9, .3, .18), (8.2, .22, .45), (9.2, .18, .16))]
    for r in ([q(c0, 0), q(c0, -16.6), q(c1, -16.6), q(c1, 0)],):
        o = [V(*p) for p in r]
        for a, b in ((o[1], o[0]), (o[3], o[2]), (o[2], o[1])): g = Front(m, a, b); h = [arch(y - .6, y + .6, zc + 10.2, zc + 11.9, 0) for y in (g.L*.3, g.L*.7)]; g.wall('lime', z0, zc + 15.4, h, PINK, .3); windows(g, h, fine, (2, 2), .22, PALE); g.box('stone', 0, g.L, zc + 14.2, zc + 14.75, 0, .4, PALE)
        gable(m, [o[0], o[1], o[2], o[3]], zc + 15.0, zc + 16.4, 'lime', PINK, 0)
    gable(m, [q(0, -.4), q(c0, -.4), q(c0, -9.2), q(0, -9.2)], zc + 8.6, zc + 10.2, 'lime', PINK, 0); gable(m, [q(c1, -.4), q(L, -.4), q(L, -11.6), q(c1, -11.6)], zc + 8.6, zc + 10.4, 'lime', PINK, 0)
    m.prism('blocks', [(853.88, -621.5), (854.84, -623.59), (849.83, -625.89), (842.37, -609.74), (847.32, -607.47), (852.34, -618.32), (866.89, -611.65), (868.57, -614.77)], z0, .4, (.56, .50, .50), topmat='plain', topcol=(.42, .38, .34))      # stone-clad link with a dark glass strip beside the museum (photo 172)
    k = Front(m, (866.89, -611.65), (852.34, -618.32)); strip = [(.3, z0 + .3), (5.4, z0 + .3), (5.4, .1), (.3, .1)]; k.face('glass', Polygon(strip), .05); k.bars('plain', strip, 3, 4, o=.09, w=.12, col=(.05, .052, .055))
    # the long white wing on the river road stands before the pink museum (photos 189, 39, 67)
    lowhouse(m, fine, [(858.68, -645.56), (900.41, -626.22), (893.48, -611.22), (851.75, -630.56)], z0, -1.6, zc, 2.2, (5.4, 10.6, 15.8, 18.4, 21.0), 3, (0,), (.24, .075, .045), (-3.0, 0, 3.0))
    m.prism('lime', [(871.65, -621.44), (868.57, -614.77), (888.61, -606.23), (890.78, -605.23), (893.48, -611.22)], z0, 2.1, PINK, topmat='plain', topcol=(.42, .38, .34))
# ---------- the granary of Terreiro do Trigo (photos 193, 39) and the low customs house (photo 189)
def granary(m, fine):
    NW, NE, SE, SW = (741.08, -666.06), (839.89, -620.01), (853.18, -648.3), (754.37, -694.35); z0, eave = -7.4, 7.0; g0 = -6.8
    s = Front(m, SW, SE); L = s.L; c = L/2
    def rows(f, skip=lambda y: False, n=24): return [arch(y - w/2, y + w/2, g0 + a, g0 + b, 0) for y in (np.arange(n) + .5)*f.L/n if not skip(y) for w, a, b in ((1.15, 2.1, 3.6), (1.35, 6.4, 8.3), (1.35, 10.3, 12.0))]
    a, b = c - 9.6, c + 9.6; mid = lambda y: a - .6 < y < b + .6; hs = rows(s, mid); s.wall('lime', z0, eave, hs, WHITE, .3, shape=box(0, z0, a, eave).union(box(b, z0, L, eave))); windows(s, hs, fine, (2, 3), .24, STONE)
    p = Front(m, s.at(0, 0, .35)[:2], s.at(L, 0, .35)[:2]); gate = arch(c - 1.7, c + 1.7, g0, g0 + 6.1, .5); hp = [arch(c + x - .85, c + x + .85, g0 + lo, g0 + hi, .3) for x in (-5.3, 5.3) for lo, hi in ((2.4, 5.6), (7.1, 9.6), (11.0, 13.2))] + [arch(c - .95, c + .95, g0 + 11.2, g0 + 13.2, 0), arch(c - .8, c + .8, g0 + 8.5, g0 + 10.0, 0)]; ov = [[(c + x + .32*math.cos(t), z + .5*math.sin(t)) for t in np.arange(12)*math.tau/12] for x in (-3.1, 3.1) for z in (g0 + 4.2, g0 + 7.6, g0 + 12.0)]
    p.wall('lime', z0, 0, hp + ov + [gate], WHITE, .35, shape=Polygon([(a, z0), (b, z0), (b, eave), (c, eave + 3.6), (a, eave)])); windows(p, hp, fine, (2, 4), .28, STONE); windows(p, ov, False, w=.18, col=STONE); p.surround('stone', gate, .7, .22, STONE, sill=False); p.face('plain', Polygon(gate), -.3, (.02, .035, .035))
    if fine: [p.box('plain', c + x - .04, c + x + .04, g0, g0 + 6., -.3, -.24, (.012, .022, .022)) for x in (-1.1, -.55, 0, .55, 1.1)]
    p.box('stone', c - 2.9, c + 2.9, g0 + 6.8, g0 + 7.15, 0, .5, STONE); p.face('stone', Polygon([(c - 2.2, g0 + 7.15), (c + 2.2, g0 + 7.15), (c + 1.3, g0 + 8.3), (c - 1.3, g0 + 8.3)]), .12, STONE)
    for y in (a + .5, b - .5, c - 7.7, c + 7.7): p.box('stone', y - .5, y + .5, z0, eave - .5, 0, .14, STONE, under=False)
    p.box('stone', a - .2, b + .2, eave - .5, eave - .1, 0, .45, STONE); tri_ = Polygon([(a - .3, eave - .1), (b + .3, eave - .1), (c, eave + 3.75)]); p.face('stone', tri_.difference(tri_.buffer(-.42)), .4, STONE); t = [(a - .3, eave - .1), (c, eave + 3.75), (b + .3, eave - .1)]; [m.quad('stone', p.at(*v, .4), p.at(*u, .4), p.at(*u, 0), p.at(*v, 0), STONE) for u, v in zip(t[1:], t)]
    if fine: crest(p, 'granary', c, eave + 1.35, 0, (.74, .71, .65))      # the royal arms
    else: p.face('stone', shapely.Point(c, eave + 1.35).buffer(.85, 6), .16, STONE); p.face('stone', shapely.Point(c, eave + 1.35).buffer(.5, 6), .26, PALE)
    for y in (a - .1, b + .1): urn(m, p.at(y, eave + .1, .2), fine, 1.2)
    n = Front(m, NE, NW); hn = rows(n); door = [arch(n.L/2 - 1.5, n.L/2 + 1.5, g0, g0 + 4.6, 1.4)]; hn = [h for h in hn if abs(np.mean([q[0] for q in h]) - n.L/2) > 3 or h[0][1] > 1]; n.wall('lime', z0, eave, hn + door, WHITE, .3); windows(n, hn, fine, (2, 3), .24, STONE); n.surround('stone', door[0], .5, .15, STONE, sill=False); n.face('plain', Polygon(door[0]), -.26, (.02, .035, .035))
    v = (V(*SW) - V(*NW))/np.hypot(*(V(*SW) - V(*NW))); W = np.hypot(*(V(*SW) - V(*NW))); u = (V(*NE) - V(*NW))/L; hip = 4.6; ridge = [(0, eave, 0), (6.6, 9.3, hip), (11.6, eave, 0), (15.6, 9.5, 0), (19.9, eave, 0), (24.8, 9.2, hip), (W, eave, 0)]
    for f, x in ((Front(m, NW, SW), 0), (Front(m, SE, NE), 1)):      # a level cornice; only the middle ridge reaches the wall, as a pediment (photos 9, 164, 189 and the laser)
        h = rows(f, n=7); g = Polygon([(y if not x else W - y, z) for y, z in ((11.4, eave), (19.9, eave), (15.6, 9.6))]); f.wall('lime', z0, 0, h, WHITE, .3, shape=box(0, z0, W, eave).union(g)); windows(f, h, fine, (2, 3), .24, STONE)
        f.box('stone', 0, W, eave - .35, eave + .05, 0, .35, STONE); f.box('stone', 0, W, z0, g0 + .9, 0, .05, STONE, under=False); rim = g.buffer(.25, join_style='mitre'); f.face('stone', rim.difference(g.buffer(-.3, join_style='mitre')).intersection(box(0, eave, W, 99)), .3, STONE)
        top = max(rim.exterior.coords, key=lambda q: q[1]); foot = [(g.bounds[0] - .5, eave), (g.bounds[2] + .5, eave)]; m.quad('stone', f.at(*foot[0], .3), f.at(*top, .3), f.at(*top, -.3), f.at(*foot[0], -.3), STONE); m.quad('stone', f.at(*top, .3), f.at(*foot[1], .3), f.at(*foot[1], -.3), f.at(*top, -.3), STONE)
        for y in (.4, W - .4): f.box('stone', y - .4, y + .4, z0, eave - .35, 0, .1, STONE, under=False); urn(m, f.at(y, eave + .05, -.1), fine, 1.2)
    over = lambda y: -.45 if y == 0 else W + .45 if y == W else y; k = lambda y, z: z - .16 if y in (0, W) else z; P = lambda r, e: (*((V(*NE) - u*r[2] if e else V(*NW) + u*r[2]) + v*over(r[0])), k(r[0], r[1]))
    for r, q in zip(ridge, ridge[1:]): m.quad('clay', P(q, 0), P(q, 1), P(r, 1), P(r, 0), ROOF)
    for r, t, q in (ridge[:3], ridge[4:]): m.tris('clay', [[P(q, 0), P(t, 0), P(r, 0)], [P(r, 1), P(t, 1), P(q, 1)]], ROOF)
    for y, o0, o1 in ((a, -.35, 0), (b, 0, -.35)): m.quad('lime', p.at(y, z0, o0), p.at(y, z0, o1), p.at(y, eave, o1), p.at(y, eave, o0), WHITE)      # the middle block's sides; without them one looks through the house
    A, B = p.at(a, eave - .05, .3), p.at(b, eave - .05, .3); top = p.at(c, eave + 3.6, .3); e = p.at(c, eave + 3.6, -7.5); m.quad('clay', A[:2] + (eave,), top, e, (*p.at(a, 0, -4)[:2], eave), ROOF); m.quad('clay', top, B[:2] + (eave,), (*p.at(b, 0, -4)[:2], eave), e, ROOF); m.tris('clay', [[(*p.at(b, 0, -4)[:2], eave), (*p.at(a, 0, -4)[:2], eave), e]], ROOF)
    for f in (s, n):
        for y0, y1 in (((0, a), (b, L)) if f is s else ((0, L),)): f.box('stone', y0, y1, eave - .35, eave - .05, 0, .3, STONE); f.box('stone', y0, y1, z0, g0 + .9, 0, .05, STONE, under=False)
        for y in (.4, L - .4): f.box('stone', y - .4, y + .4, z0, eave - .35, 0, .1, STONE, under=False)
def lowhouse(m, fine, ring, z0, eave, g0, ridge, bays, ends, gates, red=ROOF, poles=()):
    """Long low white house with a stone gate block (photo 189). ring: SW SE NE NW; bays: window places from the middle; gates: which long sides have the gate."""
    SW, SE, NE, NW = ring
    for i, (f, long) in enumerate(((Front(m, SW, SE), True), (Front(m, NE, NW), True), (Front(m, NW, SW), False), (Front(m, SE, NE), False))):
        c = f.L/2; gate = i in gates; ys = [c + s*b for b in bays for s in (-1, 1)] + ([] if gate else [c]) if long else (np.arange(ends) + .5)*f.L/ends; h = [arch(y - .75, y + .75, g0 + 1.35, min(g0 + 3.45, eave - .75), .3) for y in ys]; f.wall('lime', z0, eave, h, WHITE, .3); windows(f, h, fine, (2, 3), .24, STONE, grid=True); f.box('stone', 0, f.L, eave - .3, eave - .04, 0, .22, STONE)
        for y in (.35, f.L - .35): f.box('stone', y - .35, y + .35, z0, eave - .3, 0, .08, STONE, under=False)
        if gate: f.box('stone', c - 2.6, c + 2.6, z0, eave + .65, 0, .3, STONE); f.box('stone', c - 2.8, c + 2.8, eave + .65, eave + .95, -.3, .5, STONE); f.face('plain', Polygon(arch(c - 1.5, c + 1.5, g0, g0 + 3.9, .5)), .31, (.035, .022, .018)); f.surround('stone', arch(c - 1.5, c + 1.5, g0, g0 + 3.9, .5), .3, .42, PALE, sill=False)
        if gate and fine: [f.box('plain', c + p - .04, c + p + .04, eave + .95, eave + 6.6, .06, .14, (.5, .5, .5)) for p in poles]
    gable(m, [SW, SE, NE, NW], eave, ridge, 'lime', WHITE, roofcol=red)
def customs(m, fine):
    lowhouse(m, fine, [(685.28, -726.53), (743.14, -700.78), (738.08, -689.51), (680.24, -715.28)], -7.2, -1.0, -6.75, 3.1, [4.22*k for k in range(1, 8)], 3, (0, 1))
# ---------- the cruise terminal: a folded shell of pale concrete (photos 63 64 65 66 67 68)
def terminal(m, fine):
    A, E, S, W = V(889.27, -723.04), V(987.73, -684.01), V(1008.24, -735.76), V(909.76, -774.91); LU, LV = np.hypot(*(E - A)), np.hypot(*(W - A)); u, v = (E - A)/LU, (W - A)/LV; q = lambda a, b, z: (*(A + u*a + v*b), z); T, G = 4.9, -8.3; k = LU/106
    # north side: one bent sheet; it touches the ground 29 m from the west corner and lifts to both ends
    n = Front(m, E, A); y = lambda a: LU - a*k; edge = [(y(106), -3.3), (y(29), -7.3), (y(0), -.4), (y(0), T), (y(13), T), (y(43), 2.4), (y(100), T), (y(106), T)]; sheet = Polygon(edge); n.face('plain', sheet, 0, CONC)
    m.quad('plain', n.at(y(106), -3.3), n.at(y(106), -3.3, -5), n.at(y(29), -7.3, -5), n.at(y(29), -7.3), tuple(.7*c for c in CONC)); m.quad('plain', n.at(y(29), -7.3), n.at(y(29), -7.3, -5), n.at(y(0), -.4, -5), n.at(y(0), -.4), tuple(.7*c for c in CONC)); n.face('plain', box(0.5, G, LU - .5, 2.2), -5, DARK)
    if fine: [n.box('plain', y(a) - .012, y(a) + .012, lo, hi, 0, .004, (.42, .40, .36), ends=False, under=False) for a in np.arange(4, 105, 4.8) for g in [sheet.intersection(LineString([(y(a), -9), (y(a), 9)]))] if not g.is_empty for lo, hi in [(g.bounds[1] + .02, g.bounds[3] - .02)]]
    P = lambda a, b, z: q(a*k, b, z); up = lambda *t: m.tris('plain', [[t[0], *t[i:i + 2]] if np.cross(np.subtract(t[i], t[0]), np.subtract(t[i + 1], t[0]))[2] > 0 else [t[0], t[i + 1], t[i]] for i in range(1, len(t) - 1)], (.66, .64, .59))
    up(P(0, 0, T), P(13, 0, T), P(13, 24, T), P(0, 24, T)); up(P(13, 0, T), P(39, 0, 2.6), P(39, 24, 2.6), P(13, 24, T)); up(P(39, 0, -1.5), P(51, 0, -1.4), P(54, 24, -.9), P(39, 24, -1.5)); up(P(51, 0, -1.4), P(97, 0, T), P(54, 24, -.9)); up(P(97, 0, T), P(80, 24, T), P(54, 24, -.9)); up(P(97, 0, T), P(106, 0, T), P(106, 24, T), P(80, 24, T)); m.flat('plain', Polygon([p[:2] for p in (P(0, 24, 0), P(106, 24, 0), P(106, LV, 0), P(0, LV, 0))]), T, (.66, .64, .59))
    w2 = lambda *t: (m.tris('plain', [[t[0], *t[i:i + 2]] for i in range(1, len(t) - 1)], CONC), m.tris('plain', [[t[0], t[i + 1], t[i]] for i in range(1, len(t) - 1)], CONC))      # walls of the dip, seen from both sides
    w2(P(39, 0, -1.5), P(39, 24, -1.5), P(39, 24, 2.6), P(39, 0, 2.6)); w2(P(39, 24, -1.5), P(54, 24, -.9), P(80, 24, T), P(39, 24, T)); w2(P(13, 24, T), P(39, 24, 2.6), P(39, 24, T)); w2(P(13, .3, T), P(39, .3, 2.6), P(39, .3, -1.5), P(51, .3, -1.4), P(97, .3, T), P(43, .3, 2.4))
    c = q(18*k, 22, 0)[:2]; m.prism('plain', [(c[0] + 7.4*math.cos(t), c[1] + 7.4*math.sin(t)) for t in np.arange(28)*math.tau/28], T, 7.7, (.68, .67, .63))
    m.quad('plain', q(-.04, 0, -12), q(-.04, LV, -12), q(-.04, LV, -6.6), q(-.04, 0, -6.6), DARK); m.quad('plain', q(-.04, LV, -12), q(-.04, 0, -12), q(-.04, 0, -6.6), q(-.04, LV, -6.6), DARK)      # stands in the dock
    # the two open ends: dark behind a pale frame, with the terrace half way up
    for f, s in ((Front(m, A, W), 1), (Front(m, S, E), -1)):
        d = 5.5; f.box('plain', 0, LV, 3.6, T, -d, 0, CONC); f.box('plain', LV - 1.1 if s > 0 else 0, LV if s > 0 else 1.1, -1.2, 3.6, -d, 0, CONC); f.face('plain', box(0, G, LV, 3.6), -d, DARK); f.box('plain', .0, LV, -1.6, -.9, -d, 0, CONC); f.box('plain', 3. if s > 0 else 0, LV if s > 0 else LV - 3., G, -1.6, -d, -2.4, DARK, under=False)
        f.box('shopglass', 1.2, LV - 1.2, -.9, .15, -.12, -.06, ends=False, under=False); f.face('glass', box(5, -.7, LV - 3, 2.9), -d + .05)
        if fine: [f.box('plain', a - .04, a + .04, -.7, 2.9, -d + .05, -d + .15, (.02, .02, .022), under=False) for a in np.arange(5, LV - 3, 2.4)]
    f = Front(m, W, S); f.wall('plain', G, T, [arch(6, LU - 6, -.6, 1.9, 0), arch(20, LU - 30, -6.7, -3.6, 0)], CONC, 1.2)
    if fine: [f.box('plain', a - .05, a + .05, lo, hi, -1.15, -1.0, (.02, .02, .022), under=False) for lo, hi, a0, a1 in ((-.6, 1.9, 6, LU - 6), (-6.7, -3.6, 20, LU - 30)) for a in np.arange(a0 + 3, a1, 3)]
    stop([A, E, S, W], -9, T)
def walkway(m, fine):
    """White steel gallery along the quay, 9 m high, with its links to the terminal (photos 41 64 65, laser)."""
    pts = [V(743, -853), V(1018, -772), V(1115.3, -709.7)]; links = [(V(918.3, -771.6), V(930.2, -797.8)), (V(985.2, -745), V(1000.5, -777)), (V(1000.1, -739), V(1012.6, -773.5))]; W_ = (.75, .77, .78)
    def gallery(a, b, w, every, posts=True):
        f = Front(m, a, b); f.a = f.a - f.o*w/2; f.box('white', 0, f.L, -1.75, -1.45, 0, w, W_); f.box('white', -.1, f.L + .1, 2.2, 2.42, -.25, w + .25, W_)
        for y in np.arange(.2, f.L, every): [beam(m, 'white', f.at(y, -7.1 if posts else -1.5, o), f.at(y, 2.2, o), .11, W_, 6 if fine else 3) for o in (.12, w - .12)]; posts and [POSTS.append([round(float(v), 2) for v in (*f.at(y, 0, o)[:2], .2, -8, 2)]) for o in (.12, w - .12)]
        for o in (.06, w - .06): [beam(m, 'white', f.at(0, z, o), f.at(f.L, z, o), .03, W_, 6 if fine else 3) for z in ((-.4,) if not fine else (-.4, -.75, -1.1))]
    for a, b in zip(pts, pts[1:]): gallery(a, b, 4., 9. if fine else 18.)
    for a, b in links: gallery(a, b, 2.8, 8., False)
def fence(m, line, z, h=1.9, gap=.125):      # grey steel pickets (photo 41); only in the full version
    from shapely.geometry import LineString as LS
    l = LS(line); P = lambda s: np.array(l.interpolate(s).coords[0]); c = (.30, .31, .32)
    for a, b in zip(line, line[1:]):
        L = math.dist(a, b); d = (V(*b) - V(*a))/L; [beam(m, 'plain', (*a, z(*a) + k), (*b, z(*b) + k), .02, c, 4) for k in (.12, h - .1)]
        for s in np.arange(0, L, gap): p = V(*a) + d*s; q = z(*p); w = .035 if round(s/gap) % 20 == 0 else .011; [m.quad('plain', *((*(p + d*w*i*f), q + k) for i, k in ((-1, .02), (1, .02), (1, h), (-1, h))), c) for f in (1, -1)]
def sheds(m, fine):
    """The plain buildings of the harbour."""
    r = [(746.88, -779.29), (728.4, -786.55), (744.65, -827.59), (763.14, -820.33)]
    for f in (Front(m, a, b) for a, b in zip(r, r[1:] + r[:1])): h = [arch(y - 1.5, y + 1.5, z, z + 1.5, 0) for y in np.arange(3, f.L - 2, 4.1) for z in (-5.4, -1.6)]; f.wall('lime', -7.2, 1.0, h, (.66, .66, .63), .2); f.box('stone', 0, f.L, 1.0, 1.25, -.2, .12, CONC)
    m.flat('plain', Polygon(r), 1.02, (.40, .39, .36)); stop(r, -8, 1); r = [(1006.14, -642.22), (1009.7, -651.02), (1034.9, -640.83), (1033.1, -636.42)]; m.prism('plain', r, -7.6, -3.5, (.33, .33, .32)); stop(r, -8, -3)
    c = V(904, -631.4); ring = lambda q: [(c[0] + q*math.cos(t), c[1] + q*math.sin(t)) for t in np.arange(8)*math.tau/8 + .39]; m.prism('plain', ring(1.75), -6.8, -4.1, (.03, .09, .06), top=False); lathe(m, 'plain', [(2.7, -4.2), (1.7, -3.5), (.5, -2.9), (0, -2.2)], (*c, 0), 8, (.035, .10, .07)); lathe(m, 'plain', [(1.7, -4.18), (2.7, -4.2)], (*c, 0), 8, (.03, .08, .055)); stop(ring(1.8), -8, -3)
    for f in (Front(m, a, b) for a, b in list(zip(ring(1.76), ring(1.76)[1:] + ring(1.76)[:1]))[::2]): f.face('glass', box(.15, -5.7, f.L - .15, -4.45), .01)
def carpark(m, fine):
    """Walls and tunnel mouths of the two car park ramps in Campo das Cebolas."""
    from floors import HALF, RAMPS
    for a, b in RAMPS:
        a, b = np.array(a), np.array(b); d = (b - a)[:2]; L = np.hypot(*d); d /= L; o = np.array([d[1], -d[0]])*HALF; tone = (.72, .69, .62)
        for s in (1, -1):
            p, q = a[:2] + o*s, b[:2] + o*s; k = o*s/HALF*.28; r = [tuple(p), tuple(q), tuple(q + k), tuple(p + k)]; m.prism('blocks', r if Polygon(r).exterior.is_ccw else r[::-1], -9.2, -5.75, tone); stop([*r, r[0]], -9.5, -5.7)
        r = [tuple(b[:2] - o), tuple(b[:2] + o), tuple(b[:2] + o + d*.3), tuple(b[:2] - o + d*.3)]; r = r if Polygon(r).exterior.is_ccw else r[::-1]; m.prism('blocks', r, -9.2, -5.75, tone); stop([*r, r[0]], -9.5, -5.7)
        u = b[:2] - d*.02; c = [(*(u - o*.93), -9.1), (*(u + o*.93), -9.1), (*(u + o*.93), -6.95), (*(u - o*.93), -6.95)]; m.quad('plain', *c, DARK); m.quad('plain', *c[::-1], DARK)
MAKERS = dict(carpark=carpark, fountain=fountain, bougain=bougain, palace=palace, museum=museum, granary=granary, customs=customs, terminal=terminal, walkway=walkway, sheds=sheds)
if __name__ == '__main__':
    for n, f in MAKERS.items():
        c = []
        for fine in (False, True): m = Model(not fine); f(m, fine); c.append(m.count()); T = np.concatenate([q[0] for l in m.p.values() for q in l]); assert np.isfinite(T).all()
        print(f'{n:9s} light {c[0]:6d} full {c[1]:6d}  z {T[..., 2].min():.1f} {T[..., 2].max():.1f}')
