# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Conceição Velha, by hand -> church.glb.   $U parts/cebolas/church.py
Front read off ceb-c973 (straight on; numbers are its pixels, three times enlarged), width 21.5 m from the map, heights from the laser (apex 13.4). Frame as in bicos.py: u along, y into the wall, z up."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from kit import HERE, R, Front, Glb, Shape, rgb
from bicos import face, sides
F = Front((244.28, -665.59), (264.88, -671.71)); U = lambda x: (x - 75)*.01575; Z = lambda y: -6.83 + (1455 - y)*.01515
S, PALE = np.array([1., .95, .85]), np.array([1.08, .99, .86]); r = np.random.default_rng(1534)
def arch(x0, x1, foot, spring, top, n=20, more=0.):
    """Opening with a round head, from photo pixels; more: metres wider on every side but the foot."""
    a, b, m, h = U(x0) - more, U(x1) + more, (U(x0) + U(x1))/2, (U(x1) - U(x0))/2 + more; rz = Z(top) - Z(spring) + more; return Polygon([(a, Z(foot)), (b, Z(foot)), *((m + h*math.cos(q), Z(spring) + rz*math.sin(q)) for q in np.linspace(0, math.pi, n + 1))])
def splay(s, a, b, y0, y1, mat, col, w=1.):
    """Slanting reveal from the outline of one arch to another with as many points; picture runs along the arch."""
    P, Q = (np.array(g.exterior.coords)[1:] for g in (a, b)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff((P + Q)/2, axis=0), axis=1))]
    for i in range(len(P) - 1): s.quad([[(P[i + 1][0], y0, P[i + 1][1]), (P[i][0], y0, P[i][1]), (Q[i][0], y1, Q[i][1]), (Q[i + 1][0], y1, Q[i + 1][1])][::-1]], mat, col, [[(0, L[i + 1]), (0, L[i]), (w, L[i]), (w, L[i + 1])][::-1]], True)
def roll(s, g, y, rad, mat='stone', col=S, n=7): p = np.array(g.exterior.coords)[1:]; s.tube([(u, y, z) for u, z in p], rad, mat, n, col)
def shaft(s, x, y0, y1, out, rad, mat='carve', knots=0, n=9):
    """Round shaft standing half in the wall, with rings."""
    z0, z1 = Z(y0), Z(y1); H = z1 - z0; prof = [(rad*1.35, 0), (rad*1.35, .10), (rad, .16), (rad, H - .12), (rad*1.3, H - .05), (rad*1.3, H)]; s.lathe(prof, (U(x), -out, z0), mat, n, S)
    for i in range(knots): z = z0 + H*(i + 1)/(knots + 1); s.lathe([(rad, -.07), (rad*1.45, -.03), (rad*1.45, .03), (rad, .07)], (U(x), -out, z), 'stone', n, S)
def spire(s, x, low, top, out, w):
    """Pinnacle with leaf knobs."""
    z0, H = Z(low), Z(top) - Z(low); k = [(0, 1.), (.10, 1.25), (.16, .7), (.34, .62), (.40, 1.05), (.47, 1.15), (.55, .55), (.68, .42), (.74, .8), (.80, .35), (.92, .22), (.95, .42), (1., 0)]; s.lathe([(w*q, H*t) for t, q in k], (U(x), -out, z0), 'stone', 8, S*.95)
    for t, q in ((.13, 1.2), (.45, 1.1), (.72, .75)):
        for a in np.linspace(math.pi, 2*math.pi, 4): s.lathe([(0, -.4*w), (.32*w, -.1*w), (.30*w, .15*w), (0, .42*w)], (U(x) + w*q*math.cos(a), -out + w*q*math.sin(a), z0 + H*t), 'stone', 6, S*.92)
def carved(s, name, u, y, z, k=1.):
    """Figure of the statues' team (parts/statues/cebolas_portal.py; its +x comes out of the wall), k times its size; colours paler, as the stone picture darkens them."""
    d = np.load(R / f'parts/statues/cache/cebolas_{name}.npz'); v, f = d['v'].astype(float)*k, d['f']; s.tri(np.stack([u + v[:, 1], y - v[:, 0], z + v[:, 2]], -1)[f], 'stone', (d['col']*1.42)[f], smooth=True)
def make():
    s = Shape(); L = F.L; g0 = -7.35; eave = Z(512); door = arch(553, 943, 1455, 1088, 893, 32); inner = arch(613, 885, 1455, 1088, 952, 32); W = [(arch(225, 420, 1310, 948, 850), arch(298, 400, 1285, 976, 925), 322, 215, 432), (arch(1080, 1283, 1310, 924, 822), arch(1100, 1207, 1285, 956, 903), 1180, 1065, 1288)]
    wall = box(0, g0, L, eave); holes = unary_union([door, *(w[0] for w in W)]); up = box(0, Z(1330), L, eave).difference(holes); low = box(0, g0, L, Z(1330)).difference(holes); face(s, up, 0, 'ashlar', np.ones(3)); face(s, low, -.04, 'ashlar', np.array([.90, .885, .86])); m = Z(1330)
    for a, b in ((0, U(500)), (U(1000), L)): s.box((a, -.14, m - .05), (b, .02, m + .06), 'stone', S*.9, 'Y')
    # side windows: slanting carved reveals, iron lattice, a statue on either side, thin shafts and pinnacles
    for a, b, mid, x0, x1 in W:
        splay(s, a, b, 0, .85, 'carve', S, .8); roll(s, a, -.03, .085); roll(s, arch(*((225, 420, 1310, 948, 850) if x0 < 700 else (1080, 1283, 1310, 924, 822)), more=-.13), .12, .05); roll(s, b, .80, .05); lo, hi = np.array(a.bounds), np.array(b.bounds); s.quad([[(lo[0], -.06, lo[1] - .02), (lo[2], -.06, lo[1] - .02), (hi[2], .86, hi[1]), (hi[0], .86, hi[1])]], 'stone', S*.72); face(s, b, .95, 'dark', (.012, .011, .010)); sides(s, b, .84, .95, 'stone', S*.6, inward=True); u0, z0, u1, z1 = b.bounds
        bars = unary_union([box(u, z0, u + .022, z1) for u in np.arange(u0 + .05, u1, .105)] + [box(u0, z, u1, z + .022) for z in np.arange(z0 + .05, z1, .115)]).intersection(b); face(s, bars, .88, 'iron', rgb('4a3a30'))
        for k, u in ((-1, (lo[0] + hi[0])/2), (1, (lo[2] + hi[2])/2)): carved(s, f'saint{(2 if k < 0 else 3) if x0 < 700 else (3 if k < 0 else 1)}', u + .02*k, .22, Z(1105)); s.lathe([(.03, -.45), (.10, -.30), (.09, -.18), (.22, -.04), (.23, 0), (0, 0)], (u + .02*k, .22, Z(1105)), 'carve', 8, S); s.lathe([(.10, 0), (.24, .05), (.22, .20), (.12, .42), (.05, .62), (0, .66)], (u + .02*k, .25, Z(1105) + 1.42), 'carve', 8, S)
        for x in (x0, x1): shaft(s, x, 1335, 880, .07, .085, 'stone', 6); spire(s, x, 880, 830 if x0 < 700 else 805, .07, .11)
        spire(s, mid, 845 if x0 < 700 else 818, 780 if x0 < 700 else 745, .07, .13)
    # main door: three carved orders stepping in, relief field, two doors under small arches
    order = [arch(553, 943, 1455, 1088, 893, 32, -d) for d in (0, .26, .30, .58, .62)]; ys = (-.32, -.06, .10, .30, .46)
    for i, (a, b) in enumerate(zip(order, order[1:])): splay(s, a, b, ys[i], ys[i + 1], 'carve' if i % 2 == 0 else 'stone', S*(1 if i % 2 == 0 else .8), .4)
    splay(s, order[-1], inner, ys[-1], .85, 'carve', S, .4); sides(s, door, -.32, .02, 'stone', S*.9); [roll(s, g, y - .02, q) for g, y, q in ((order[0], -.32, .085), (order[2], .10, .06), (order[4], .46, .055), (inner, .84, .05))]
    D = [arch(637, 734, 1455, 1278, 1228), arch(766, 863, 1455, 1278, 1228)]; field = inner.difference(unary_union(D)); face(s, field, .85, 'carve', S*.98)
    for lo, hi, y, c in ((1138, 1134, .62, .82), (1134, 1127, .54, .93), (1127, 1124, .47, .80), (1124, 1115, .38, .97)): s.box((U(608), y, Z(lo)), (U(890), .86, Z(hi)), 'stone', S*c, 'Y')      # moulded ledge, stepping out under the relief
    s.lathe([(0, -.62), (.06, -.60), (.05, -.50), (.15, -.38), (.17, -.30), (.12, -.24), (.26, -.10), (.32, 0)], (U(748), .74, Z(1134)), 'stone', 14, S*.92)      # corbel under the Virgin
    for x in (682, 818):      # half-rounds over the doors, filled with carving
        rim = [(U(x) + .98*math.cos(q), Z(1140) + .92*math.sin(q)) for q in np.linspace(math.pi, 2*math.pi, 17)]; face(s, Polygon(rim).difference(unary_union(D)), .82, 'carve', S*.86); s.tube([(u, .80, z_) for u, z_ in rim], .05, 'stone', 7, S)
        for k, (du, dz, w) in enumerate(((0, -.34, .19), (-.48, -.22, .13), (.48, -.22, .13), (-.26, -.58, .10), (.26, -.58, .10))): s.lathe([(w*1.25, 0), (w*1.2, .022), (w*.85, .012), (w*.75, .034), (w*.42, .018), (w*.34, .042), (0, .05)], (0, 0, 0), 'stone', 12, S*.86); P_ = s.T[-1]; s.T[-1] = np.stack([U(x) + du + P_[..., 0], .82 - P_[..., 2], Z(1140) + dz + P_[..., 1]], -1)      # flat rosettes in rings, laid into the wall
    for g, x in zip(D, (685, 815)):
        sides(s, g, .80, 1.25, 'stone', S*.8, inward=True); roll(s, g, .80, .065); roll(s, arch(x - 48, x + 48, 1455, 1278, 1228, more=.17), .82, .045); face(s, g, 1.2, 'wood', rgb('33302d')); u0, z0, u1, z1 = g.bounds
        for a, b, c, d in ((.17, .35, .83, .80), (.17, .92, .83, 1.05), (.17, 1.20, .83, 2.15)): e = box(u0 + a*(u1 - u0), z0 + b, u0 + c*(u1 - u0), z0 + d); face(s, e, 1.16, 'wood', rgb('3b3733')); sides(s, e, 1.16, 1.2, 'wood', rgb('24211f'))
        e = Point((u0 + u1)/2, Z(1278)).buffer(.45); face(s, e.intersection(g.buffer(-.12)), 1.15, 'wood', rgb('3d3935')); sides(s, e.intersection(g.buffer(-.12)), 1.15, 1.2, 'wood', rgb('24211f'))
    shaft(s, 750, 1455, 1245, -.72, .085, 'carve', 3)
    carved(s, 'mantle', U(748), .84, Z(1116))      # the Virgin's mantle held open over the kneeling people, angels above
    # tall shafts on both sides with statues and pinnacles; crest and long middle finial
    for x in (530, 970):
        u = U(x); s.box((u - .50, -.62, g0), (u + .50, .02, Z(1420)), 'stone', S*.9, 'Yz'); s.box((u - .42, -.50, Z(1420)), (u + .42, .02, Z(1000)), 'carve', S, 'YzZ'); s.box((u - .50, -.58, Z(1000)), (u + .50, .02, Z(985)), 'stone', S, 'Y'); T_ = Z(765) - Z(985); s.lathe([(.27, 0), (.25, T_*.5), (.23, T_*.86), (.34, T_*.93), (.38, T_*.97), (.38, T_), (.2, T_ + .08)], (u, -.18, Z(985)), 'carve', 12, S)      # slender carved shaft with thin rods and rings (c973)
        for a_ in (-2.6, -2.0, -1.14, -.54): s.tube([(u + .28*math.cos(a_), -.18 + .28*math.sin(a_), Z(985) + h) for h in (0, T_*.9)], .035, 'stone', 6, S*.95)
        for h in (.04, .27, .50, .73): s.lathe([(.27, -.09), (.36, -.04), (.37, .03), (.31, .07), (.27, .13)], (u, -.18, Z(985) + T_*h), 'stone', 12, S*.92)
        for i, h in enumerate((.155, .385, .615)): carved(s, f'saint{(i + (x > 700)) % 3 + 1}', u, -.46, Z(985) + T_*h - .22, .37)
        carved(s, 'saint1' if x < 700 else 'saint2', u, -.72, Z(1205), 1.16); s.lathe([(.04, -.55), (.16, -.35), (.14, -.2), (.32, -.05), (.34, 0), (0, 0)], (u, -.62, Z(1205)), 'carve', 9, S); s.lathe([(.14, 0), (.34, .06), (.30, .26), (.18, .6), (.07, .95), (0, 1.)], (u, -.66, Z(1205) + 1.62), 'carve', 9, S); spire(s, x, 768, 612, .18, .25)
        for k in (-1, 1): shaft(s, x + k*26, 1420, 1000, .50, .06, 'stone', 5)
    a, b = U(562), U(938); s.box((a, -.30, Z(806)), (b, .02, Z(786)), 'stone', S*.95, 'Y'); s.box((a, -.40, Z(786)), (b, .02, Z(772)), 'stone', S, 'Y')
    for i in range(14):
        u = a + (b - a)*(i + .5)/14; s.tube([(u + .115*math.cos(q), -.22, Z(772) + .15 + .12*math.sin(q)) for q in np.linspace(0, 2*math.pi, 11)], .035, 'stone', 5, S*.93)
        s.lathe([(.05, 0), (.03, .10), (.085, .18), (.06, .28), (0, .36)], (u, -.22, Z(772) + .27), 'stone', 6, S*.95)
    spire(s, 747, 893, 780, .34, .24); s.lathe([(.10, 0), (.13, .3), (.10, .8), (.12, 1.1)], (U(747), -.30, Z(785)), 'stone', 8, S); spire(s, 747, 716, 603, .30, .26)
    for q in (28, 52, 74, 106, 128, 152): a_ = math.radians(q); s.lathe([(0, -.14), (.13, -.06), (.17, .05), (.10, .18), (0, .25)], (U(748) + 3.25*math.cos(a_), -.34, Z(1088) + 3.13*math.sin(a_)), 'stone', 7, S*.93)
    # end pilasters, frieze, cornice, gable
    for a, b in ((90, 162), (1340, 1416)): a, b = U(a), U(b); s.box((a - .18, -.42, g0), (b + .18, .02, Z(1372)), 'stone', S*.92, 'Yz'); s.box((a, -.24, Z(1372)), (b, .02, Z(520)), 'stone', PALE, 'YzZ'); s.box((a - .06, -.30, Z(600)), (b + .06, .02, Z(590)), 'stone', S*.9, 'Y')
    s.box((U(162), -.10, Z(600)), (U(1340), .02, Z(590)), 'stone', S*.9, 'Y')
    for h0, h1, o, c in ((548, 520, .22, .86), (520, 503, .50, 1.), (503, 490, .62, .62)): s.box((-.10, -o, Z(h0)), (L + .10, .05, Z(h1)), 'stone', S*c, 'Y')
    e, top, m = Z(490), 13.4, L/2; gable = Polygon([(0, e), (L, e), (m, top - .55)]); eye = shapely.affinity.scale(Point(U(748), Z(418)).buffer(1, 12), 1.12, .74); face(s, gable.difference(eye), .10, 'plaster', PALE*.98); sides(s, eye, .10, .55, 'stone', S*.8, inward=True); face(s, shapely.affinity.scale(eye, 1.22, 1.3).difference(eye), .05, 'stone', PALE); sides(s, shapely.affinity.scale(eye, 1.22, 1.3), .05, .11, 'stone', S*.8); face(s, eye, .5, 'glass', (.10, .13, .15))
    bars = unary_union([box(U(748) + u - .02, -9, U(748) + u + .02, 20) for u in np.arange(-1., 1.05, .25)] + [box(-1, Z(418) + z - .02, 30, Z(418) + z + .02) for z in np.arange(-.6, .65, .24)]).intersection(eye); face(s, bars, .42, 'iron', rgb('8d4336'))
    for k in (-1, 1):      # raking cornice: three steps, dark on top
        x0 = -.10 if k < 0 else L + .10; d = np.array([m - x0, top - e]); n = np.array([-d[1], d[0]])*(1 if k < 0 else -1)/np.hypot(*d)
        for lo, hi, o, c in ((-.95, -.62, .10, .95), (-.62, -.30, .34, .80), (-.30, .02, .62, .55)):
            g = Polygon([(x0, e) + n*lo, (m, top + lo/abs(n[1])), (m, top + hi/abs(n[1])), (x0, e) + n*hi]).buffer(0).intersection(box(-.2, e - .02, L + .2, top + 1)); face(s, g, -o, 'stone', S*c); sides(s, g, -o, .10, 'stone', S*c*.9)
    s.tube([(m, 0, top - .1), (m, 0, top + .95)], .03, 'iron', 6, (.05, .05, .06)); s.tube([(m - .48, 0, top + .52), (m + .48, 0, top + .52)], .03, 'iron', 6, (.05, .05, .06))
    B = 23.; s.quad([[(-.1, -.62, e + .02), (m, -.62, top + .03), (m, B, top + .03), (-.1, B, e + .02)][::-1]], 'tile', (1, .93, .88), [[(0, 0), (0, 11.5), (B, 11.5), (B, 0)][::-1]]); s.quad([[(m, -.62, top + .03), (L + .1, -.62, e + .02), (L + .1, B, e + .02), (m, B, top + .03)][::-1]], 'tile', (1, .93, .88), [[(0, 11.5), (0, 0), (B, 0), (B, 11.5)][::-1]])
    s.box((0, 0, g0), (.01, B, e), 'plaster', S*.85, 'XyYzZ'); s.box((L - .01, 0, g0), (L, B, e), 'plaster', S*.85, 'xyYzZ'); s.quad([[(L, B, g0), (0, B, g0), (0, B, e), (L, B, e)]], 'plaster', S*.85); s.tri([[(L, B, e), (0, B, e), (m, B, top)]], 'plaster', S*.85); return s
def far(s):
    """Light version: flat front with dark openings and the gable."""
    o = Shape(); L, e = F.L, Z(490); body = Polygon([(0, -7.35), (L, -7.35), (L, e), (L/2, 13.4), (0, e)]); door, D = arch(553, 943, 1455, 1088, 893), unary_union([arch(637, 734, 1455, 1278, 1228), arch(766, 863, 1455, 1278, 1228)]); W = unary_union([arch(298, 400, 1285, 976, 925), arch(1100, 1207, 1285, 956, 903)]); sp = unary_union([arch(225, 420, 1310, 948, 850), arch(1080, 1283, 1310, 924, 822), door, box(U(498), -7.35, U(1002), Z(775))]).difference(D).difference(W); cor = body.difference(shapely.affinity.scale(body, 1, 1).buffer(-.7)).intersection(box(0, e, L, 14)).union(box(0, Z(520), L, e)); face(o, body.difference(sp).difference(D).difference(W).difference(cor), 0, 'plain', (.50, .47, .41)); face(o, sp, 0, 'plain', (.36, .33, .27)); face(o, D.union(W), 0, 'plain', (.03, .028, .025)); face(o, cor, 0, 'plain', (.24, .23, .21))
    T, _, C, M, _ = s.all(); o.tri(T[M == 'tile'], 'plain', (.33, .125, .07)); k = (M == 'plaster') & (np.ptp(T[:, :, 1], axis=1) > 1) | (M == 'plaster') & (T[:, :, 1].min(1) > 20); o.tri(T[k], 'plain', (.50, .47, .41)); return Shape().put(o, F.world)
if __name__ == '__main__':
    s = make(); g = Glb(); g.shape('church', Shape().put(s, F.world)); g.save(HERE / 'church.glb'); T, U_, C, M, S_ = far(s).all(); np.savez_compressed(HERE / 'cache/far_church.npz', T=T.astype('f4'), C=C.astype('f4')); print('far', len(T))
