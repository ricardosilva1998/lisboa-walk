# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hand models of the Bica street in plain Python (no Blender): lower station with its hall, ramp walls, two cars, wires, poles, lanterns -> cache/models.npz.   $U parts/bica/models.py   (after paving.py)
Read off photos 401, 440, 461, 473, 482, 486, 518. Units metres; colours are sRGB hex in the code, linear in the file. Left out on purpose: graffiti, stickers, the station's sign text."""
import numpy as np, shapely
from shapely.geometry import Polygon, box as rect
import paving as G
H = G.H; T, C, M = [], [], []
def lin(h): return np.array([((int(h[i:i + 2], 16)/255 + .055)/1.055)**2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16)/255/12.92 for i in (0, 2, 4)])
class Place:
    """Local axes -> world: x, y, z along three given world directions."""
    def __init__(s, o, x, y, z=(0, 0, 1.)): s.o, s.A = np.asarray(o, float), np.array([x, y, z], float)
    def __call__(s, p): return s.o + np.asarray(p, float) @ s.A
def add(t, col, mat): t = np.asarray(t, float).reshape(-1, 3, 3); T.append(t); C.append(np.broadcast_to(lin(col), (len(t), 3))); M.extend([mat]*len(t))
def box(P, a, b, col, mat='paint'):
    (x0, y0, z0), (x1, y1, z1) = np.minimum(a, b), np.maximum(a, b); v = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]); q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; w = P(v); t = np.array([[w[a_], w[b_], w[c]] for f in q for a_, b_, c in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])
    add(t if np.linalg.det(P.A) > 0 else t[:, ::-1], col, mat)
def panel(P, poly, y0, y1, col, mat='paint', back=False):
    """A plate in the local x-z plane from depth y0 (front, seen from -y) to y1, with the edges of its outline and holes."""
    flip = np.linalg.det(P.A) < 0
    for g in shapely.get_parts(poly):
        if g.geom_type != 'Polygon' or g.area < 1e-5: continue
        f = np.array([np.array(shapely.geometry.polygon.orient(k).exterior.coords)[:3] for k in shapely.constrained_delaunay_triangles(g).geoms])
        for y, turn in ((y0, False),) + (((y1, True),) if back else ()): t = P(np.stack([f[..., 0], np.full(f.shape[:2], y), f[..., 1]], -1)); add(t[:, ::-1] if turn != flip else t, col, mat)
        if y1 != y0:
            g = shapely.geometry.polygon.orient(g)
            for r in (g.exterior, *g.interiors): c = np.array(r.coords); a, b = c[:-1], c[1:]; q = lambda p, y: P(np.c_[p[:, 0], np.full(len(p), y), p[:, 1]]); A, B, B1, A1 = q(a, y0), q(b, y0), q(b, y1), q(a, y1); t = np.concatenate([np.stack([A, A1, B1], 1), np.stack([A, B1, B], 1)]); add(t[:, ::-1] if flip else t, col, mat)
def rod(P, a, b, r, col, mat='iron', n=6, r1=None):
    a, b = P(a), P(b); d = (b - a)/np.linalg.norm(b - a); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); w = np.linspace(0, 2*np.pi, n + 1); ring = np.outer(np.cos(w), u) + np.outer(np.sin(w), v); A, B = a + ring*r, b + ring*(r if r1 is None else r1); add(np.concatenate([np.stack([A[:-1], B[1:], B[:-1]], 1), np.stack([A[:-1], A[1:], B[1:]], 1)]), col, mat)
def path(P, pts, r, col, mat='iron', n=5):
    for a, b in zip(pts, pts[1:]): rod(P, a, b, r, col, mat, n)
def arch(x, w, z0, spring, rise, n=20): a = np.linspace(0, np.pi, n + 1); return Polygon([(x - w/2, z0), (x + w/2, z0), *zip(x + w/2*np.cos(a), spring + rise*np.sin(a))])
WORLD = Place((0, 0, 0), (1, 0, 0), (0, 1, 0)); GREEN = '1f3a2e'; STONE = 'cdc3b0'; YEL = 'fcdb90'; WHITE = 'f6f4ee'; LAMP = 'ffdf9a'
def window(P, x, w, z0, h, rise=.18, frame=.17):
    """Stone surround, green frame, white sashes, dark glass; the wall's hole is given back."""
    o = arch(x, w, z0, z0 + h - rise, rise, 8); panel(P, o.buffer(frame, join_style='mitre').difference(o), -.05, .02, STONE, 'stone'); inn = o.buffer(-.07, join_style='mitre'); panel(P, o.difference(inn), .12, .2, GREEN)
    sash = inn.difference(shapely.unary_union([rect(x - w/2 + .13, z0 + .13, x - .04, z0 + h*.62), rect(x + .04, z0 + .13, x + w/2 - .13, z0 + h*.62), rect(x - w/2 + .13, z0 + h*.62 + .06, x - .04, z0 + h - rise - .02), rect(x + .04, z0 + h*.62 + .06, x + w/2 - .13, z0 + h - rise - .02)])); panel(P, sash, .15, .19, WHITE); panel(P, inn, .19, .19, '20262b', 'glass'); return o
def lantern(P, x, z, reach=.75, lit=False):
    """Wall lantern on an iron bracket, standing out along -y."""
    y = -reach; path(P, [(x, 0, z), (x, y, z)], .022, '18201c'); path(P, [(x, 0, z - .42), (x, -.18, z - .4), (x, -.42, z - .2), (x, y + .08, z)], .016, '18201c'); box(P, (x - .06, -.02, z - .5), (x + .06, 0, z + .1), '18201c', 'iron'); rod(P, (x, y, z), (x, y, z + .08), .05, '18201c')
    Q = Place(P((x, y, z + .08)), *P.A[:2]); k = lambda r, h: [(r*np.cos(a), r*np.sin(a), h) for a in np.arange(6)*np.pi/3 + .52]
    for i in range(6): j = (i + 1) % 6; a, b, c, d = k(.12, 0)[i], k(.12, 0)[j], k(.22, .46)[j], k(.22, .46)[i]; f = [(a, b, c), (a, c, d)]; t = Q(np.array(f)); add(t if np.linalg.det(P.A) > 0 else t[:, ::-1], LAMP if lit else 'c9c6b4', 'glow' if lit else 'lamp'); rod(Q, a, d, .012, '18201c', n=4); rod(Q, d, c, .014, '18201c', n=4)
    rod(Q, (0, 0, .46), (0, 0, .68), .27, '18201c', n=6, r1=.09); rod(Q, (0, 0, .68), (0, 0, .82), .06, '18201c', n=6, r1=.01)
def ramp_top(s): return np.maximum(.72, G.terrace(s, 0.) + .28 - G.zs(s))          # coping a little above the lanes, down with them before the station (486)
def ramp():
    """Two walls of glazed black and white tiles between the tracks and the lanes, stone coping, iron railing."""
    e = np.linspace(G.RAMP, G.END + .15, 86); r = np.random.default_rng(3); W = .2; n = int((G.END + .15 - G.RAMP)/(W/2))
    for g in (1, -1):
        u = 1.36; pt = lambda s, h, w=u: G.pt(s, g*w, h)[0]
        for k in range(24):          # tiles 20 x 20 cm, each row half a tile further, every third one black: steep black steps from the coping to the ground (482, 486)
            z0, z1 = k*W, (k + 1)*W; i = -(k % 2)
            while i < n:
                a, b = G.RAMP + max(i, 0)*W/2, min(G.RAMP + (i + 2)*W/2, G.END + .15); ta, tb = float(ramp_top(a)) - .1, float(ramp_top(b)) - .1; dark = ((i - k)//2) % 3 == 0; i += 2
                if z0 > max(ta, tb) or b - a < .01: continue
                f = [pt(a, min(z0, ta)), pt(b, min(z0, tb)), pt(b, min(z1, tb)), pt(a, min(z1, ta))]; t = np.array([[f[0], f[1], f[2]], [f[0], f[2], f[3]]]); add(t if g > 0 else t[:, ::-1], '0c0c0e' if dark else ('f1f0ea', 'e8e7e1', 'f6f5f0')[r.integers(3)], 'tile')
        for a, b in zip(e[::5], np.r_[e[5::5], e[-1]]): f = [pt(a, 0), pt(b, 0), pt(b, float(ramp_top(b)) - .1), pt(a, float(ramp_top(a)) - .1)]; t = np.array([[f[0], f[1], f[2]], [f[0], f[2], f[3]]]); add(t if g > 0 else t[:, ::-1], 'b5b4b0', 'fartile')          # from far: one grey
        q = e[::5] if e[::5][-1] == e[-1] else np.r_[e[::5], e[-1]]
        for a, b in zip(q, q[1:]):          # coping
            v = [[pt(s, ramp_top(s) + dz, w) for w in (u - .05, u + .34)] for s, dz in ((a, -.1), (b, -.1), (b, .06), (a, .06))]; (A0, A1), (B0, B1), (D0, D1), (E0, E1) = v
            for f in ((A0, B0, D0, E0), (B1, A1, E1, D1), (E0, D0, D1, E1)): t = np.array([[f[0], f[1], f[2]], [f[0], f[2], f[3]]]); add(t if g > 0 else t[:, ::-1], 'b9b4a6', 'stone')
            low = [pt(a, ramp_top(a) - 1.9, u + .3), pt(b, ramp_top(b) - 1.9, u + .3), pt(b, ramp_top(b) - .1, u + .3), pt(a, ramp_top(a) - .1, u + .3)]; t = np.array([[low[0], low[1], low[2]], [low[0], low[2], low[3]]]); add(t[:, ::-1] if g > 0 else t, 'cfc8b8', 'stone')
        t = np.array([pt(G.RAMP, -.3), pt(G.RAMP, -.3, u + .3), pt(G.RAMP, ramp_top(G.RAMP), u + .3), pt(G.RAMP, ramp_top(G.RAMP))])[[[0, 1, 2], [0, 2, 3]]]; add(t if g < 0 else t[:, ::-1], 'cfc8b8', 'stone')          # closes the head of the wall behind the bollard
        for h in (.16, .86): path(WORLD, [pt(s, ramp_top(s) + h, u + .15) for s in q], .016, '17191a')
        for s in np.arange(G.RAMP + .3, G.END - .1, .15): rod(WORLD, pt(s, ramp_top(s) + .06, u + .15), pt(s, ramp_top(s) + 1., u + .15), .009, '17191a', n=4, r1=.004)
        s0 = G.RAMP - .15; rod(WORLD, pt(s0, -.1, u + .16), pt(s0, 1.0, u + .16), .13, 'd8d0c2', 'stone', 12, .11); rod(WORLD, pt(s0, 1.0, u + .16), pt(s0, 1.16, u + .16), .14, 'd8d0c2', 'stone', 12, .02)
        p0 = pt(G.RAMP - .8, -.1, u + .55); rod(WORLD, p0, p0 + (0, 0, .5), .11, '2f5a41', n=10); rod(WORLD, p0, p0 + (0, 0, 6.2), .07, '2f5a41', n=8, r1=.05); rod(WORLD, p0 + (0, 0, 6.2), p0 + (0, 0, 6.55), .05, '2f5a41', n=6, r1=.004)
def edge_railing():
    """Plain railing on the edge between the strip along the ramp and the lower lane (photo 461, left)."""
    q = np.arange(207.5, 224.6, 1.); at = lambda s, h: np.r_[G.pt(s, 3.8)[0][:2], float(G.terrace(s, 3.8)) + h]
    for h in (.12, .9): path(WORLD, [at(s, h) for s in q], .018, '17191a')
    for s in np.arange(207.5, 224.55, .15): rod(WORLD, at(s, 0), at(s, .92), .009, '17191a', n=4)
def station():
    """Front to the ramp, hall with the platform, closing wall with a glazed door; the front to Rua de São Paulo plain with an arch."""
    p, t, e = (v[0] for v in G.frame([228.15])); P = Place((*p, 0), (*-e, 0), (*t, 0)); x0, x1 = -2.55, 13.55; low, corn, attic, eave = -.6, 10.95, 11.75, 13.35; sp = 5.35          # x to the right seen from the street, y inwards
    door = arch(0, 3.0, 0, sp, 1.5, 24); holes = [door]; bays = [4.55, 7.25, 9.95, 12.4]
    panel(P, arch(0, 3.64, .6, sp, 1.82, 24).difference(arch(0, 3.0, .5, sp, 1.5, 24)), -.09, .02, STONE, 'stone'); box(P, (-.17, -.15, sp + 1.46), (.17, .02, sp + 1.95), STONE, 'stone')
    for g in (-1, 1): box(P, (g*1.45, -.14, sp - .16), (g*1.95, .02, sp + .06), STONE, 'stone')
    for x in (0, *bays): holes.append(window(P, x, 1.0, 8.35, 1.7))
    for i, x in enumerate(bays):
        if i in (0, 2):
            o = rect(x - .6, 1.6, x + .6, 5.0); holes.append(o); panel(P, o.buffer(.2, join_style='mitre').difference(o), -.06, .02, STONE, 'stone'); box(P, (x - .95, -.13, 5.2), (x + .95, .02, 5.3), STONE, 'stone'); panel(P, o, .14, .14, '234434')
            for a in (-.55, .04):
                for z in (2.55, 3.55, 4.35): box(P, (x + a, .1, z), (x + a + .5, .14, z + (.8 if z < 4 else .5)), '2a4f3c')
        else: holes.append(window(P, x, 1.15, 3.9, 1.15))
        holes.append(window(P, x, 1.05, 6.0, .95, .16)) if i in (0, 2) else None
    panel(P, rect(x0, low, x1, corn).difference(shapely.unary_union(holes)), 0, .22, YEL, 'plaster')
    for x, w in ((x0, .42), (2.25, .5), (x1 - .5, .5)): panel(P, rect(x, low, x + w, corn), -.05, .01, WHITE, 'plaster')
    box(P, (x0 - .1, -.12, corn - .28), (x1 + .1, .02, corn - .12), WHITE, 'plaster'); box(P, (x0 - .18, -.24, corn - .12), (x1 + .18, .02, corn), WHITE, 'plaster'); panel(P, rect(x0, corn, x1, attic), 0, .2, YEL, 'plaster'); box(P, (x0 - .08, -.1, attic - .1), (x1 + .08, .1, attic + .04), WHITE, 'plaster')
    att = [arch(x, .95, attic + .35, attic + 1.3, .15, 6) for x in (0, *bays)]; panel(P, rect(x0 + .1, attic, x1 - .1, eave).difference(shapely.unary_union(att)), .1, .25, '7d838a', 'paint')
    for x in np.arange(x0 + .35, x1 - .2, .42): box(P, (x, .07, attic + .04), (x + .03, .1, eave), '6f757c')
    for x in (0, *bays): Q = Place(P((0, .1, 0)), *P.A[:2]); window(Q, x, .95, attic + .35, 1.1, .15, .09)
    box(P, (x0 - .02, -.05, eave), (x1 + .02, .3, eave + .14), '8a9096')
    rod(P, (x0 + .62, -.09, 1), (x0 + .62, -.09, corn - .3), .05, WHITE, 'paint', 8)
    lantern(P, -2.1, 6.25); lantern(P, 2.5, 6.25); box(P, (3.35, -.05, 4.45), (3.75, 0, 4.72), '15181a')          # plate without its lettering
    # body: sides, back, roof with hips
    z0, z1 = -7.2, eave; ring = [(x1, 0), (12.55, 11.75), (9.82, 29.3), (-2.39, 27.75), (x0, 0)]
    for n, ((xa, ya), (xb, yb)) in enumerate(zip(ring, ring[1:])):
        if n == 2: continue          # front on Rua de Sao Paulo: below
        f = np.array([[(xa, ya, z0), (xb, yb, z0), (xb, yb, z1)], [(xa, ya, z0), (xb, yb, z1), (xa, ya, z1)]]); add(P(f), 'ecd189', 'plaster')
    r0, r1, zr = (5.5, 6.2, eave + 2.3), (3.8, 23., eave + 2.3), eave + .14; c = [(x0 - .15, -.1, zr), (x1 + .15, -.1, zr), (12.7, 11.75, zr), (9.95, 29.6, zr), (-2.5, 28., zr)]
    for f in ((c[0], c[1], r0), (c[1], c[2], r0), (c[2], r1, r0), (c[2], c[3], r1), (c[3], c[4], r1), (c[4], c[0], r0), (c[4], r0, r1)): add(P(np.array([f])), 'b86a48', 'roof')
    for a, b in ((c[0], r0), (c[1], r0), (c[2], r1), (c[2], r0), (c[3], r1), (c[4], r1), (c[4], r0), (r0, r1)): rod(P, a, b, .12, 'a85c3e', 'paint', 6)          # ridge tiles
    # inside of the hall: tiles to 1.8 m above the slope, pale walls, lamps; stairs lie in paving.py
    zf = lambda y: max(float(G.zs(228.15 + y)), G.LOW); inn = G.HALL_IN - 228.15; xl, xr = -G.HALL_L, -G.HALL_R; ends = lambda x: G.gate(-x) - 228.15
    def side(x, ya, yb, turn):
        y = np.linspace(ya, yb, max(2, int((yb - ya)/.8)))
        for a, b in zip(y, y[1:]):
            for h0, h1, col, m in ((-.4, 1.9, 'f2efe2', 'azulejo'), (1.9, None, 'e2dcc6', 'plaster')):
                f = np.array([(x, a, zf(a) + h0), (x, b, zf(b) + h0), (x, b, 7 if h1 is None else zf(b) + h1), (x, a, 7 if h1 is None else zf(a) + h1)]); t = np.array([f[[0, 1, 2]], f[[0, 2, 3]]]); add(P(t[:, ::-1] if turn else t), col, m)
    side(xl, .2, ends(xl), False); side(-xl, .2, inn, True); side(xr, inn, ends(xr), True)
    Q = Place(P((0, inn, 0)), *(-P.A[:2])); panel(Q, rect(-xr, zf(inn) + 1.9, xl, 7), 0, .1, 'e2dcc6', 'plaster'); panel(Q, rect(-xr, zf(inn) - .4, xl, zf(inn) + 1.9), 0, .1, 'f2efe2', 'azulejo')
    yl, yr = ends(xl) - .3, ends(xr) - .3; q = lambda x, y, v: (x, .2 + (y - .2)*v, 7); vs = np.linspace(0, 1, 14); f = np.concatenate([[(q(xl, yl, a), q(xl, yl, b), q(xr, yr, b)), (q(xl, yl, a), q(xr, yr, b), q(xr, yr, a))] for a, b in zip(vs, vs[1:])]); add(P(f), 'b9b6a6', 'plaster'); Q = Place(P((0, .23, 0)), *(-P.A[:2])); panel(Q, rect(-1.62, -.6, 1.62, 7).difference(arch(0, 3., -1, sp, 1.5, 24)), 0, 0, 'e2dcc6', 'plaster')
    for y in (7., 15., 23.): lantern(Place(P((xl, y, zf(y) + 3.4)), P.A[1], -P.A[0]), 0, 0, .6, True); lantern(Place(P((xr, y, zf(y) + 3.4)), -P.A[1], P.A[0]), 0, 0, .6, True)
    path(P, [(1.32, y, zf(y) + 1.) for y in np.linspace(inn + .3, 25., 8)], .02, '2f5a41'); [rod(P, (1.32, y, zf(y) - .05), (1.32, y, zf(y) + 1.), .014, '2f5a41') for y in np.linspace(inn + .3, 25., 24)]
    fan = arch(0, 3.0, sp - .06, sp, 1.5, 24); panel(P, fan, .2, .2, '39424a', 'glass'); panel(P, fan.difference(fan.buffer(-.07)), .1, .18, GREEN)          # glazed half circle
    for a in np.linspace(.35, np.pi - .35, 6): rod(P, (.2*np.cos(a), .15, sp + .2*np.sin(a)), (1.46*np.cos(a), .15, sp + 1.46*np.sin(a)), .013, GREEN, n=4)
    path(P, [(.85*np.cos(a), .15, sp + .85*np.sin(a)) for a in np.linspace(0, np.pi, 13)], .013, GREEN, n=4); box(P, (-1.5, .08, sp - .1), (1.5, .16, sp), WHITE)
def street_front():
    """Front on Rua de Sao Paulo (photo 528): stone arch with the white bow of the sign over it, the lettering left out; one door leaf stands open, the way through the hall is free."""
    a, b = np.array((-802.1, -346.6)), np.array((-791.7, -353.2)); L = np.linalg.norm(b - a); d = (b - a)/L; P = Place((*a, G.LOW), (*d, 0), (-d[1], d[0], 0)); c, top = 9.9, 13.35 - G.LOW; w0 = 2.3; bow = lambda x, w, z, r: arch(x, w, 0, z, r, 24); holes = []
    for x in (c, c - 4.4, c - 8.6):
        o = bow(x, w0, 3.1, .85); holes.append(o); ring = bow(x, w0 + .66, 3.1, 1.18).difference(o); panel(P, ring, -.09, .05, STONE, 'stone')
        for g in (-1, 1): box(P, (x + g*(w0/2 - .02), -.16, 3.02), (x + g*(w0/2 + .42), .04, 3.2), STONE, 'stone'); box(P, (x + g*(w0/2), -.14, 0), (x + g*(w0/2 + .4), .04, .5), STONE, 'stone')
        box(P, (x - .16, -.2, 3.85), (x + .16, .04, 4.42), STONE, 'stone'); fan = arch(x, w0, 3.05, 3.1, .85, 24); panel(P, fan, .3, .3, '39424a', 'glass'); panel(P, fan.difference(fan.buffer(-.07)), .2, .28, GREEN); box(P, (x - w0/2, .16, 3.), (x + w0/2, .3, 3.1), GREEN)
        for v in np.linspace(.4, np.pi - .4, 6): rod(P, (x + .2*np.cos(v), .24, 3.1 + .15*np.sin(v)), (x + 1.1*np.cos(v), .24, 3.1 + .8*np.sin(v)), .013, GREEN, n=4)
        if x == c:
            for g in (-1, 1): R = Place(P((x + g*w0/2, .25, 0)), (*(-d[1]*1., d[0]*1.), 0), (*(d*-g), 0)); leaf(R)
        else: panel(P, rect(x - w0/2, 0, x + w0/2, 3.), .22, .22, '234434'); [box(P, (x + v, .17, z), (x + v + .42, .22, z + h), '2d5440') for v in (-1.05, -.5, .08, .63) for z, h in ((.15, .8), (1.1, 1.7))]
    sign = arch(c, 4.3, 3.1, 3.1, 1.95, 30).difference(arch(c, 3.42, 3., 3.1, 1.5, 30)); panel(P, sign, -.16, .02, WHITE, 'paint'); panel(P, sign.difference(sign.buffer(-.05)), -.19, -.16, 'd9d6cc', 'paint'); lantern(P, c - 2.2, 3.0, .4); lantern(P, c + 2.2, 3.0, .4)
    rows = (5.5, 9.0, 12.4, 15.6)
    for i, z in enumerate(rows):
        for x in (c + 1.08, c - 1.12, c - 3.32, c - 5.52, c - 7.72):
            h = 2.6 if i < 3 else 2.2; holes.append(window(P, x, 1.05, z + (.05 if i < 2 else .7), h if i < 2 else h - .7, .12, .15))
            if i < 2:
                box(P, (x - .85, -.5, z - .14), (x + .85, .02, z), STONE, 'stone')
                for yz in (.06, .95): path(P, [(x - .82, 0, z + yz), (x - .82, -.46, z + yz), (x + .82, -.46, z + yz), (x + .82, 0, z + yz)], .016, '18201c')
                for v in np.linspace(-.82, .82, 15): rod(P, (x + v, -.46, z + .06), (x + v, -.46, z + .95), .009, '18201c', n=4)
    panel(P, rect(0, -.4, L, top).difference(shapely.unary_union(holes)), 0, .25, 'fcd68a', 'plaster'); box(P, (0, -.16, 5.3), (L, .02, 5.46), STONE, 'stone'); panel(P, rect(0, -.4, L, .55).difference(shapely.unary_union(holes)), -.04, .01, STONE, 'stone')
    Q = Place(P((0, .34, 0)), (*-d, 0), (d[1], -d[0], 0)); panel(Q, rect(-c - 1.7, -.1, 3.05 - c, 7 - G.LOW).difference(bow(-c, w0, 3.1, .85)), 0, 0, 'e2dcc6', 'plaster')
    for x in (0, L - .75): panel(P, rect(x, -.4, x + .75, top), -.1, .01, STONE, 'stone')
    box(P, (-.1, -.35, top - .3), (L + .1, .02, top), STONE, 'stone')
def leaf(R):
    """Door leaf 1.1 m wide, open: green frame, panes above, a panel below."""
    g = rect(0, .02, 1.1, 3.); panes = shapely.unary_union([rect(.14, z, .96, z + .52) for z in (1.15, 1.74, 2.33)]); panel(R, g.difference(panes), 0, .05, GREEN, back=True); panel(R, panes, .02, .02, '8f9a96', 'glass', True); box(R, (.16, -.02, .2), (.94, .07, .95), '2d5440')
def car(s, u):
    """One car (473, 518, 529): three level compartments, each lower than the one before; rounded ends, glass one sees through, benches, double current collector."""
    L, W = 3.85, 1.0; p, t, e = (v[0] for v in G.frame([s])); z = float(G.zs(s)); k = float(G.zs(s + 3.) - G.zs(s - 3.))/6; o = np.r_[p + e*u, z]; WOOD, YE, WH, RED = '8a5230', 'ffd257', 'f7f5ee', '4a1518'; X = (-L, -1.28, 1.28, L); LEVEL = Place(o, (*t, 0), (*e, 0))
    nose = [(-.38, W), (-.24, .97), (-.12, .88), (0, .42), (0, -.42), (-.12, -.88), (-.24, -.97), (-.38, -W)]          # plan of a rounded end, from its left to its right side
    for j in range(3):
        x0, x1 = X[j], X[j + 1]; xc = (x0 + x1)/2; zc = k*xc; S = Place(o + (0, 0, zc), (*t, 0), (*e, 0)); low = lambda x: .32 + k*(x - xc)          # low: the sill, along the slope
        A = [[(x0, -W), (x1, -W)], [(x1, W), (x0, W)]] if j == 1 else [[(x1 + a, b) for a, b in nose[::-1]], [(x1 - .38, W), (x0, W)], [(x0, -W), (x1 - .38, -W)]] if j == 2 else [[(x0 - a, b) for a, b in nose], [(x0 + .38, -W), (x1, -W)], [(x1, W), (x0 + .38, W)]]
        for line in A:
            for i, (a, b) in enumerate(zip(line, line[1:])):
                a, b = np.array(a), np.array(b); l = np.hypot(*(b - a)); d = (b - a)/l; n = np.array([-d[1], d[0]]); n = n if n @ ((a + b)/2 - (xc, 0)) < 0 else -n; w = lambda v: np.r_[t*v[0] + e*v[1], 0]; P = Place(S((*a, 0)), w(d), w(n)); end = len(line) > 2; cells = np.linspace(0, l, 2 if end else 4); holes = []; h0, h1 = low(a[0]), low(b[0])
                if not end or l > .4:
                    for c, (c0, c1) in enumerate(zip(cells, cells[1:])):
                        m = .06; g = rect(c0 + m, 1.52, c1 - m, 2.56).union(arch((c0 + c1)/2, c1 - c0 - 2*m, 2.4, 2.56, .1, 8)); holes.append(g); panel(P, g.difference(g.buffer(-.05, join_style='mitre')), .01, .05, WOOD, back=True); panel(P, g.buffer(-.04), .03, .03, 'b9c4c4', 'pane')
                        if end and l > .8: box(P, (c0 + m, .005, 1.94), (c1 - m, .045, 2.01), WOOD)
                        if not end and c == 1: q = rect(c0 + .05, max(h0, h1) + .2, c1 - .05, 1.48); holes.append(q); panel(P, q, .03, .05, '6b3c22', back=True); panel(P, q.buffer(-.1), .015, .03, '87502c')
                cut = shapely.unary_union(holes); skin = lambda q, y, c: panel(P, Polygon(q).difference(cut), y, .06, c, 'body'); skin([(0, h0 + .16), (l, h1 + .16), (l, 1.42), (0, 1.42)], 0, YE); skin([(0, h0), (l, h1), (l, h1 + .16), (0, h0 + .16)], -.012, RED); skin([(0, 1.42), (l, 1.42), (l, 1.475), (0, 1.475)], -.015, RED); skin([(0, 1.475), (l, 1.475), (l, 3.24), (0, 3.24)], 0, WH); skin([(0, 2.78), (l, 2.78), (l, 2.81), (0, 2.81)], -.012, 'dcd9d0'); skin([(0, 3.2), (l, 3.2), (l, 3.29), (0, 3.29)], -.035, '55585a')
                panel(P, rect(0, .5, l, 3.2).difference(cut), .06, .06, 'd9d2c0', back=True)          # lining
                if end and l > .8:
                    v = np.linspace(0, 2*np.pi, 25)[:-1]; ring = lambda r: Polygon([(l/2 + r*np.cos(q), 1.02 + r*np.sin(q)) for q in v]); panel(P, ring(.17).difference(ring(.12)), -.06, .0, RED); panel(P, ring(.12), -.02, -.02, 'ffcf80', 'glow')
                    for q in (-.075, -.025, .025, .075): h = (.0145 - q*q)**.5; rod(P, (l/2 + q, -.05, 1.02 - h), (l/2 + q, -.05, 1.02 + h), .005, '2a2320', n=4); rod(P, (l/2 - h, -.05, 1.02 + q), (l/2 + h, -.05, 1.02 + q), .005, '2a2320', n=4)
                g = 1. if end else 0.; rr = [[(v[0] - np.sign(v[0] - xc)*g*q1, v[1]*q2, h) for q1, q2, h in ((0, 1.02, 3.29), (.10, .84, 3.44), (.34, .45, 3.53), (.6, 0, 3.56))] for v in (a, b)]; F_ = []
                for m in range(3): F_ += [(rr[0][m], rr[1][m], rr[1][m + 1]), (rr[0][m], rr[1][m + 1], rr[0][m + 1])]
                F_ = S(np.array(F_)); up = np.cross(F_[:, 1] - F_[:, 0], F_[:, 2] - F_[:, 0])[:, 2] > 0; F_[~up] = F_[~up][:, ::-1]; add(F_, '8f9190', 'body')
        ends = (x0 + (.3 if j == 0 else 0), x1 - (.3 if j == 2 else 0)); box(S, (ends[0], -.93, .5), (ends[1], .93, .56), '3a2a20'); box(S, (ends[0], -.93, 3.18), (ends[1], .93, 3.2), 'e6e0d0')
        for g in (-1, 1): box(S, (ends[0] + .45, g*.55, .92), (ends[1] - .45, g*.92, .97), '9a6a3c'); box(S, (ends[0] + .45, g*.86, .97), (ends[1] - .45, g*.92, 1.42), '9a6a3c'); box(S, (ends[0] + .5, g*.6, .56), (ends[1] - .5, g*.64, .92), '6e4526')
        if j < 2:          # wall to the next compartment, seen above its roof as the white step
            Q = Place(S((x1, 0, 0)), (*e, 0), (*t, 0)); arc = Polygon([(-W, .32 - 1.3*abs(k)), (W, .32 - 1.3*abs(k)), (W, 3.29), (.84, 3.44), (.45, 3.53), (0, 3.56), (-.45, 3.53), (-.84, 3.44), (-W, 3.29)]); panel(Q, arc.difference(shapely.unary_union([rect(-.36, .56, .36, 2.5), rect(-.86, 1.52, -.46, 2.5), rect(.46, 1.52, .86, 2.5)])), 0, .05, WH, 'body', back=True)
    path_ = [(-L - a, b) for a, b in nose] + [(L + a, b) for a, b in nose[::-1]]; f = np.array([[(*a, .3 + k*a[0]), (*b, .3 + k*b[0]), (0, 0, .3)] for a, b in zip(path_, path_[1:] + path_[:1])]); f = LEVEL(f); up = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2] < 0; f[~up] = f[~up][:, ::-1]; add(f, '1a1a1a', 'iron')
    Q = Place(o, (*t, k), (*e, 0)); R = '5a2a22'
    for x in (-2.4, 2.4):
        for y in (-.45, .45): rod(Q, (x, y, .3), (x, y + .001, .3 - .29), .06, '1a1a1a'); a_ = np.linspace(0, 2*np.pi, 15); add(Q(np.array([[(x, y, .27), (x + .27*np.cos(a), y, .27 + .27*np.sin(a)), (x + .27*np.cos(b), y, .27 + .27*np.sin(b))][::h] for a, b in zip(a_, a_[1:]) for h in (1, -1)])), '2a2523', 'iron')
    for x in (-.45, .45):          # frame on the roof and the two collectors
        for y in (-.42, .42): rod(Q, (x, y, 3.5), (x*.8, y*.9, 4.45), .025, R)
    for y in (-.4, .4): rod(Q, (-.4, y, 4.45), (.4, y, 4.45), .025, R)
    for x in (-.36, .36): rod(Q, (x, -.75, 4.47), (x, .75, 4.47), .03, R)
    for y in (-.55, .55):
        for x in (-.3, .3): rod(Q, (x, y, 4.47), (x, y, 4.66), .05, '3b2f2a', n=8); path(Q, [(x, y - .2, 4.68), (x*2.0, y - .2, 5.0), (x*.4, y - .2, 5.42)], .012, '2c2a29', n=4); path(Q, [(x, y + .2, 4.68), (x*2.0, y + .2, 5.0), (x*.4, y + .2, 5.42)], .012, '2c2a29', n=4)
        for z, x in ((5.42, -.12), (5.42, .12), (4.68, -.3), (4.68, .3), (5.0, -.6), (5.0, .6)): rod(Q, (x, y - .27, z), (x, y + .27, z), .012, '2c2a29', n=4)
WIRE = 5.45
def wires():
    """Two contact wires over each track, held every 24 m by a wire across the street with its insulators."""
    q = np.r_[np.arange(2, G.END + 14, 8.)]
    for g in (-1, 1):
        for d in (-.55, .55): path(WORLD, [G.pt(s, g*G.gap(s) + d, WIRE)[0] for s in q], .007, '1c1c1c', 'iron', 3)
    import place; from shapely.geometry import LineString, Point
    F = shapely.unary_union([v for v, *_ in place.feet().values()]); n = 0
    def wall(s, g): p, _, e = G.frame(s); r = LineString([p[0], p[0] + g*e[0]*5.2]).intersection(F); return None if r.is_empty else r.distance(Point(p[0]))
    for s in np.arange(10, 205, 16.):
        a, b = wall(s, 1), wall(s, -1)
        if a is None or b is None: continue
        A, B = G.pt(s, a, WIRE + .55)[0], G.pt(s, -b, WIRE + .55)[0]; m = [G.pt(s, u, WIRE + .06)[0] for u in (G.gap(s) + .55, -G.gap(s) - .55)]; path(WORLD, [A, *m, B], .007, '1c1c1c', 'iron', 3)
        for v in np.linspace(.1, .9, 4): c = m[0]*(1 - v) + m[1]*v; rod(WORLD, c - (0, 0, .05), c + (0, 0, .07), .035, '2f3a36', n=6)
    for i, s in enumerate((20., 47, 72, 103, 132, 168, 197)):
        g = 1 if i % 2 else -1; w = wall(s, g)
        if w is None: continue
        p = G.pt(s, g*w, 3.7)[0]; _, t, e = (v[0] for v in G.frame([s])); lantern(Place(p, (*(t*g), 0), (*(e*g), 0)), 0, 0); n += 1
    for s in (60., 140., 176.):          # green cross beams (470)
        a, b = wall(s, 1), wall(s, -1)
        if a and b: rod(WORLD, G.pt(s, a, 5.95)[0], G.pt(s, -b, 5.95)[0], .035, '2f5a41', n=8)
    print('lanterns', n)
def main():
    station(); street_front(); ramp(); edge_railing(); wires(); car(17., -float(G.gap(17.))); car(236.5, float(G.gap(236.5)))
    t, c = np.concatenate(T), np.concatenate(C); np.savez_compressed(H / 'cache/models.npz', T=t.astype('f4'), C=c.astype('f4'), M=np.array(M)); print(len(t), {k: M.count(k) for k in sorted(set(M))})
if __name__ == '__main__': main()
