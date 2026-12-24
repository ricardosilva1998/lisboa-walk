# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Casa dos Bicos, by hand -> bicos.glb.   $U parts/cebolas/bicos.py
Front from the map (19.1 m) and laser (street -6.65 to -6.92, eave 9.3, three small gable roofs side by side). Frame: u from the left end seen from the square, y into the wall, z up. Openings: bicos_plan.py, read off the photos."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from kit import HERE, Front, Glb, Shape, rgb
import bicos_plan as B
F = Front((379.3, -679.49), (396.14, -688.52)); LIOZ = np.array([1., .97, .90]); GREY = np.array([.30, .285, .26]); r = np.random.default_rng(1523)
def head(u0, u1, z, kind, rise, more=0.):
    """Upper edge of an opening from (u0, z) to (u1, z), left to right; z = springing. more: the same line drawn wider (for the rolls)."""
    m, h, t = (u0 + u1)/2, (u1 - u0)/2, np.linspace(0, 1, 21); arc = lambda c, ru, rz, up, a0, a1, n=9: [(c + (ru + more)*math.cos(q), up + (rz + more)*math.sin(q)) for q in np.linspace(a0*math.pi, a1*math.pi, n)]
    if kind == 'round': return arc(m, h, rise, z, 1, 0, 15)
    if kind == 'ogee': return [(u0 - more + (u1 - u0 + 2*more)*q, z + (rise + more)*(.85*(1 - w**4)**.5 + .15*max(0, 1 - 2.2*w)**2)) for q, w in zip(t, 2*np.abs(t - .5))]
    if kind == 'trefoil': return arc(u0 + h*.40, h*.40, rise*.36, z, 1, .42) + arc(m, h*.62, rise*.62, z + rise*.38, .88, .12, 13) + arc(u1 - h*.40, h*.40, rise*.36, z, .58, 0)      # three arcs, the middle one highest and widest
    if kind == 'twin': return arc(u0 + h*.53, h*.53, rise, z, 1, .13, 13) + arc(u1 - h*.53, h*.53, rise, z, .87, 0, 13)      # two arcs meeting in a hanging point
    return [(u0, z), (u1, z)]
def opening(o): return Polygon([(o['u0'], o['z0']), (o['u1'], o['z0']), *head(o['u0'], o['u1'], o['z1'], o.get('head', 'flat'), o.get('rise', 0))[::-1]]).buffer(0)
def lights(o):
    """The single lights of a window with columns between them."""
    n, c = o.get('n', 1), o.get('col', .12); w = (o['u1'] - o['u0'] - c*(n - 1))/n; return [dict(o, u0=o['u0'] + i*(w + c), u1=o['u0'] + i*(w + c) + w) for i in range(n)]
def face(s, poly, y, mat, col): s.flat(poly, 0, mat, col, lambda u, z, _: (u, y, z))      # shapely plane (u, z) seen from the street: anticlockwise there is anticlockwise for the viewer
def sides(s, poly, y0, y1, mat, col, inward=False):
    """Band along the edge of a plane figure from depth y0 to y1 (y0 in front). inward: seen from inside the figure (a reveal), else from outside."""
    for g in getattr(poly, 'geoms', [poly]):
        c = list(shapely.geometry.polygon.orient(g).exterior.coords)
        for (a, b), (c_, d) in zip(c, c[1:]): q = [(a, y0, b), (c_, y0, d), (c_, y1, d), (a, y1, b)] if inward else [(c_, y0, d), (a, y0, b), (a, y1, b), (c_, y1, d)]; s.quad([q], mat, col)
def points(s, free):
    """Chessboard of stone points and flat squares, half a step on from row to row, between the string courses; a point under a frame is left out."""
    P = shapely.prepared.prep(free); Q, C = [], []; levels = [B.Z0, *sorted(B.STRINGS), B.Z1]
    for z0, z1 in zip(levels, levels[1:]):
        z0, z1 = z0 + .07, z1 - .07; nz = round((z1 - z0)/B.SQ); pz = (z1 - z0)/nz; nu = round(F.L/B.SQ); pu = F.L/nu
        for i in range(nz):
            for j in range(i % 2, nu, 2):
                a, b, c, d = j*pu, (j + 1)*pu, z0 + i*pz, z0 + (i + 1)*pz
                if not P.contains(box(a + .01, c + .01, b - .01, d - .01)): continue
                h = .135*r.uniform(.92, 1.05); m = np.array(((a + b)/2 + r.normal(0, .006), -h, (c + d)/2 + r.normal(0, .006))); K = [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)]; t = LIOZ*r.normal(1, .05)*np.array([1, 1 + r.normal(0, .008), 1 + r.normal(0, .02)])
                if r.random() < .10 and z0 < 0:      # old points with broken tips (ceb-a1346)
                    k = r.uniform(.45, .75); e = [m + (np.array(q) - m)*(1 - k) + (0, 0, r.normal(0, .012)) for q in K]; Q += [(K[q], K[(q + 1) % 4], e[(q + 1) % 4]) for q in range(4)] + [(K[q], e[(q + 1) % 4], e[q]) for q in range(4)] + [(e[0], e[1], e[2]), (e[0], e[2], e[3])]; C += [t]*10
                else: Q += [(K[k], K[(k + 1) % 4], m) for k in range(4)]; C += [t]*4
    s.tri(Q, 'bicos', np.array(C))
def corbel(s, u, z, w):
    """Shell on which the two upper windows stand: ribbed half cone with a knob."""
    n = 26; a = np.linspace(math.pi, 2*math.pi, n + 1); prof = [(.0, -1.18), (.075, -1.12), (.085, -1.04), (.05, -.98), (.10, -.80), (.22, -.52), (.42, -.26), (.66, -.12), (.80, -.05), (.86, .04), (.84, .10), (0, .10)]; P = np.array([[(u + r_*w/.86*math.cos(q)*(1 - .035*(i % 2)), .02 + .42*(r_/.86)*math.sin(q)*(1 - .16*(i % 2)), z + h) for i, q in enumerate(a)] for r_, h in prof]); s.quad(np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2), 'stone', GREY*.62)
def make():
    s = Shape(); Z0, Z1 = B.Z0, B.Z1; wall = box(0, Z0 - .4, F.L, Z1); low = lambda o: 0 if o.get('door') else o.get('frame', .22)*(.35 if o.get('grey') else 1); whole = lambda o: box(o['u0'] - o['frame'], o['z0'] - low(o), o['u1'] + o['frame'], o['z1'] + o['rise'] + o['frame']*(.8 if o.get('grey') else 1)); H = unary_union([opening(q) for o in B.OPEN for q in lights(o)]); FR = unary_union([whole(o) for o in B.OPEN]); points(s, box(0, Z0, F.L, Z1).difference(FR.buffer(.01))); face(s, wall.difference(FR), 0, 'bicos', LIOZ*.97)
    for o in B.OPEN:
        g0 = o.get('grey'); col = GREY if g0 else LIOZ*1.02; W = whole(o); L = lights(o); own = unary_union([opening(q) for q in L]); y = -.07 if g0 else -.10; face(s, W.difference(own), y, 'stone', col*(.92 if g0 else 1)); sides(s, W, y, .01, 'stone', col*.9)
        for q in L:
            g = opening(q); a, b, c, d = g.bounds; sides(s, g, y, .30, 'stone', col*.82, inward=True)
            if g0:      # rolls: round the head and down the sides, a second one inside it
                for more, rad, down in ((.13, .062, 0), (.03, .04, 1)):
                    e = head(q['u0'], q['u1'], q['z1'], q['head'], q['rise'], more); e = [(q['u0'] - more, o['z0'] + (.0 if down or o.get('n', 1) > 1 else (q['z1'] - o['z0'])*.72)), *e, (q['u1'] + more, o['z0'] + (.0 if down or o.get('n', 1) > 1 else (q['z1'] - o['z0'])*.72))]; s.tube([(u, y - (.05 if more > .1 else .02), z) for u, z in e], rad, 'stone', 7, GREY*(1.02 if more > .1 else .8))
            else: sides(s, g.buffer(.05, join_style=2), y - .035, y, 'stone', col*.9); face(s, g.buffer(.05, join_style=2).difference(g), y - .035, 'stone', col)
            if o.get('lattice'):
                face(s, g, .28, 'dark', (.012, .012, .014)); pc = rgb('d8d8d4'); nu, nz = round((c - a)/.225), round((d - b)/.225); bars = unary_union([box(a + (c - a)*i/nu - .022, b, a + (c - a)*i/nu + .022, d) for i in range(nu + 1)] + [box(a, b + (d - b)*i/nz - .022, c, b + (d - b)*i/nz + .022) for i in range(nz + 1)]).intersection(g); face(s, bars, .12, 'iron', pc); sides(s, bars, .12, .15, 'iron', pc*.7)
            elif o.get('door'): face(s, g, .14, 'wood', rgb('2a2a29')); s.box(((a + c)/2 - .008, .13, b), ((a + c)/2 + .008, .14, d), 'dark', (.004, .004, .004), 'Yz')
            else:
                pane(s, g, KINDS[B.OPEN.index(o)], 7*B.OPEN.index(o) + L.index(q))
                if o.get('iron'):
                    for i in range(1, 6): s.box((a + (c - a)*i/6 - .009, .04, b), (a + (c - a)*i/6 + .009, .06, d), 'iron', rgb('3a3a38'), 'zZ')
                    for i in range(1, 5): s.box((a, .045, b + (d - b)*i/5 - .008), (c, .055, b + (d - b)*i/5 + .008), 'iron', rgb('3a3a38'), 'xX')
        if o.get('corbel'): corbel(s, (o['u0'] + o['u1'])/2, o['z0'] - .10, (o['u1'] - o['u0'])/2 + o['frame'])
        elif not o.get('door'): s.box((o['u0'] - o['frame']*.95, y - .06, o['z0'] - .09), (o['u1'] + o['frame']*.95, .02, o['z0']), 'stone', col*.95, 'Y')
        if o.get('head') == 'twin': m = (o['u0'] + o['u1'])/2; s.lathe([(0, -.16), (.05, -.12), (.07, -.05), (.05, .03), (0, .05)], (m, y - .03, o['z1'] + .06), 'stone', 8, GREY)      # knot where the two arcs meet
    for z in B.STRINGS:      # string courses: roll under a fillet; they stop at the shells and at the big window's frame
        for a, b in LINE(z, [(U0 - .02, U1 + .02) for U0, za, U1, zb in (whole(o).bounds for o in B.OPEN) if za < z - .07 and zb > z + .07]): s.box((a, -.15, z), (b, .02, z + .075), 'stone', LIOZ, 'Y'); s.tube([(a, -.07, z - .03), (b, -.07, z - .03)], .055, 'stone', 6, LIOZ*.93)
    s.box((-.03, -.16, Z1 - .02), (F.L + .03, .05, Z1 + .08), 'stone', LIOZ*.97, 'Y')
    # tile edge: rolls seen from the street, then the slope up to three roofs whose ridges run back (laser: ridges 10.95, valleys 9.7)
    D, n = 21., round(F.L/.21); pu = F.L/n; red = np.array([1., .92, .86])
    for i in range(n): s.tube([(pu*(i + .5), -.36, Z1 + .12 + r.normal(0, .006)), (pu*(i + .5), .5, Z1 + .32)], pu*.40, 'plain', 6, rgb('b5583c')*r.uniform(.8, 1.15))
    s.quad([[(-.02, -.30, Z1 + .08), (F.L + .02, -.30, Z1 + .08), (F.L + .02, 1.6, Z1 + .62), (-.02, 1.6, Z1 + .62)]], 'tile', red, [[(0, 0), (F.L, 0), (F.L, 2), (0, 2)]]); s.quad([[(-.02, .02, Z1 + .06), (F.L + .02, .02, Z1 + .06), (F.L + .02, -.30, Z1 + .08), (-.02, -.30, Z1 + .08)]], 'plain', rgb('8a4632'))
    edge = [0, F.L/3, 2*F.L/3, F.L]; zv, zr = Z1 + .5, Z1 + 1.72
    for a, b in zip(edge, edge[1:]):
        m = (a + b)/2; L = math.hypot(m - a, zr - zv)
        for p, q in ((a, m), (m, b)): h0, h1 = (zv, zr) if p == a else (zr, zv); s.quad([[(p, 1.6 if p == a else 6.6, h0), (q, 6.6 if p == a else 1.6, h1), (q, D, h1), (p, D, h0)]], 'tile', red, [[(0, 0), (5, L), (D, L), (D, 0)] if p == a else [(5, L), (0, 0), (D, 0), (D, L)]])
        s.tri([[(a, 1.6, zv), (b, 1.6, zv), (m, 6.6, zr)]], 'tile', red, [[(a, 0), (b, 0), (m, 5.15)]])      # sloped back: no gable shows from the square (a1385)
    for x, side in ((0, 'x'), (F.L, 'X')): s.box((x - (0 if side == 'x' else .3), 0, Z0 - .6), (x + (.3 if side == 'x' else 0), D, Z1 + .5), 'plaster', LIOZ*.9, 'yYzZ' + ('X' if side == 'x' else 'x'))
    s.box((0, D - .3, Z0), (F.L, D, Z1 + .5), 'plaster', LIOZ*.9, 'xXyzZ'); return s
def pane(s, g, kind, seed):
    """Glass of one light as in ceb-a466 and a1385: dark, the sky mirrored in its upper part, the square in its lower one; behind it a pale green blind, a curtain at one side or a strip of light. Painted per band, so it holds without a mirror."""
    a, b, c, d = g.bounds; q = np.random.default_rng(seed); H, W = d - b, c - a; cut = q.uniform(.22, .40)
    for i in range(12):
        t0, t1 = i/12, (i + 1)/12; t = (i + .5)/12; sky = np.array([.075, .11, .16])*max(0, t - .35)*1.5; col = np.array([.010, .013, .016]) + sky + np.array([.03, .032, .025])*max(0, .22 - t)
        if kind == 'blind' and t > cut: col = np.array([.13, .235, .22])*(.72 + .45*t)
        band = g.intersection(box(a, b + H*t0, c, b + H*t1))
        if kind in ('curtain', 'strip'):
            w = W*(.20 if kind == 'strip' else .27); x = (c - w, c) if kind == 'strip' or seed % 2 else (a, a + w); side = box(x[0], b, x[1], d); face(s, band.intersection(side), .205, 'glass', np.array([.20, .25, .25])*(.45 + .5*t)); band = band.difference(side)
        face(s, band, .20, 'glass', col)
    for w, y, col in ((.05, .15, rgb('34373a')), (.018, .165, rgb('6d7173'))): f = g.difference(g.buffer(-w, join_style=2)); face(s, f, y, 'iron', col); sides(s, g.buffer(-w, join_style=2), y, .20, 'iron', col*.7, inward=True)      # thin steel frame
    if kind == 'blind': e = box(a, b + H*(int(cut*12 + .5)/12) - .02, c, b + H*(int(cut*12 + .5)/12) + .02).intersection(g); face(s, e, .17, 'iron', rgb('7d8583'))
KINDS = ['blind', 'blind', 'curtain', 'curtain', 'curtain', 'dark', 'curtain', 'curtain', 'strip', 'strip', 'dark', 'strip', 'strip']      # in the order of bicos_plan.OPEN
def LINE(z, gaps):
    """Pieces of the front's length outside the gaps."""
    g = LineString([(0, 0), (F.L, 0)]).difference(unary_union([box(a, -1, b, 1) for a, b in gaps] or [Polygon()])); return [(q.bounds[0], q.bounds[2]) for q in getattr(g, 'geoms', [g]) if q.length > .05]
def far(s):
    """Light version: a flat front with its openings in colour, and the roofs."""
    o = Shape(); wall = box(0, B.Z0 - .5, F.L, B.Z1); H = unary_union([opening(q).simplify(.04) for w in B.OPEN for q in lights(w)]); fr = lambda grey: unary_union([box(w['u0'] - .25, w['z0'] - .08, w['u1'] + .25, w['z1'] + w['rise'] + .22) for w in B.OPEN if bool(w.get('grey')) == grey]).intersection(wall); G, S = fr(True), fr(False); face(o, wall.difference(G).difference(S), 0, 'plain', (.40, .36, .30)); face(o, G.difference(H), 0, 'plain', (.11, .105, .095)); face(o, S.difference(H).difference(G), 0, 'plain', (.52, .49, .43)); face(o, H.intersection(wall), 0, 'plain', (.05, .075, .08)); out = Shape()
    T, U, C, M, S_ = s.all(); m = M == 'tile'; o.tri(T[m], 'plain', (.33, .125, .07)); m = M == 'plaster'; o.tri(T[m], 'plain', (.55, .52, .46)); return out.put(o, F.world)
if __name__ == '__main__':
    s = make(); w = Shape().put(s, F.world); g = Glb(); g.shape('bicos', w); g.save(HERE / 'bicos.glb'); f = far(s); T, U, C, M, S = f.all(); np.savez_compressed(HERE / 'cache/far_bicos.npz', T=T.astype('f4'), C=C.astype('f4')); print('far', len(T))
