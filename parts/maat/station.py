# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Tejo power station: brick halls with white bands. Every front is a list of windows and bands, drawn as (o out, y to the right, z up) and stood on its wall."""
from common import *
G = -6.4                                                                      # ground
def tone(c, k=1.): return tuple(k * a for a in COL[c])
def flat(m, o, y0, y1, z0, z1, c, k=1.): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], c, tint=L((1, 1, 1), tone(c, k)))
def block(m, o0, o1, y0, y1, z0, z1, c, k=1.): box(m, o0, o1, y0, y1, z0, z1, c, tint=L((1, 1, 1), tone(c, k)))
def window(m, c, w, z0, zt, round_=True, hood=True, sill=True, wide=.42):
    """Far: dark pane with its white arch in front of the wall. c: middle, w: glass width, z0..zt: sill to top."""
    p = ogive(c, w, z0, zt - w / 2, zt, 4) if round_ else [(c + w / 2, z0), (c + w / 2, zt), (c - w / 2, zt), (c - w / 2, z0)]
    pane(m, p, [], .25, 'glass', tone('glass', 1.25))
    if round_ and hood: a, b = (ogive(c, w, z0, zt - w / 2, zt, 4, g)[1:-1] for g in (0., wide)); strip(m, [(.33, *q) for q in b], [(.33, *q) for q in a], 'white', tint=tone('white'))
    elif not round_ and hood: flat(m, .33, c - w / 2 - .3, c + w / 2 + .3, zt, zt + .28, 'white')
    if sill: flat(m, .3, c - w / 2 - .2, c + w / 2 + .2, z0 - .25, z0, 'white')
def band(m, y0, y1, z, h=.4, o=.18): block(m, 0, o, y0, y1, z - h / 2, z + h / 2, 'white')
def links(m, y0, y1, z, W, h=.45):
    """The white band between the arches, at the height where they spring."""
    e = [y0, *[t for c, w in sorted(W) for t in (c - w / 2 - .42, c + w / 2 + .42)], y1]
    for a, b in zip(e[::2], e[1::2]): b > a + .1 and flat(m, .3, a, b, z - h, z, 'white')
def pilasters(m, C, n, zt): pass                                               # near version only
def frames(m, C, w, z0, z1):
    for c in C: [flat(m, .3, *r, 'white') for r in ((c - w / 2 - .5, c + w / 2 + .5, z1, z1 + .3), (c - w / 2 - .2, c - w / 2, z0, z1), (c + w / 2, c + w / 2 + .2, z0, z1))]
def wall(m, a, b, z0, z1, fn=None, mat='brick', top=None):
    """Front from a to b (left end first, seen from outside). top: outline [(y, z)...] from right to left instead of a level top."""
    n = math.hypot(b[0] - a[0], b[1] - a[1]); s = Mesh(); pane(s, [(0, z0), (n, z0), *(top or [(n, z1), (0, z1)])], [], 0, mat, tone(mat)); fn and fn(s, n); stand(m, s, a, b)
def plinth(m, n, z=-2.7, W=(), arched=False):
    block(m, 0, .15, 0, n, G, z, 'white'); [pane(m, [(c + w / 2, a), (c + w / 2, b), (c - w / 2, b), (c - w / 2, a)], [], .36, 'glass', tone('glass')) for c, w, a, b in W]
def top(m, u0, u1, v0, v1, z, c='slabs', k=.6): m.add([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], [[0, 1, 2, 3]], c, tint=L((1, 1, 1), tone(c, k)))
def cornice(m, u0, u1, v0, v1, z, h=.5, o=.45, c='white'): box(m, u0 - o, u1 + o, v0 - o, v1 + o, z - h, z, c, back=True, tint=L((1, 1, 1), tone(c)))
def four(m, u0, u1, v0, v1, z0, z1, south=None, west=None, north=None, east=None, mat='brick'):
    for a, b, f in (((u0, v0), (u1, v0), south), ((u1, v0), (u1, v1), east), ((u1, v1), (u0, v1), north), ((u0, v1), (u0, v0), west)): wall(m, a, b, z0, z1, f, mat)
def gable(m, u0, u1, v0, v1, z, ridge, vr=None, c='tile'):
    """Roof with its ridge along u."""
    r = (v0 + v1) / 2 if vr is None else vr; m.add([(u0, v0, z), (u1, v0, z), (u0, r, ridge), (u1, r, ridge), (u0, v1, z), (u1, v1, z)], [[0, 1, 3, 2], [2, 3, 5, 4]], c, tint=L((1, 1, 1), tone(c)))

HW = [4.2, 9.0, 16.0, 20.9, 25.9, 30.9, 35.6]                                 # tall hall: window middles from its south-west corner
E, TN, CV, CHIM = -5.5, 21.7, 22.9, (-43.1, -31.0, -21.2, -11.7)                # east end of the tall hall, north side of its tower, chimneys: laser and photo 214 (012 and 156 look along one line and leave v open)
def hall(m):
    def side(C, n0, high):
        def f(s, n):
            pilasters(s, C, n, 21 if high else 17.75); plinth(s, n, W=[(c, 2.2 if high else 1.9, -5.4, -3.25 if high else -3.6) for c in C if c != 19.0], arched=bool(high)); [window(s, c, 2.1, 1.4 if c == 19.0 else -1.1, 13.2) for c in C]; links(s, 0, n, 12.1, [(c, 2.1) for c in C]); band(s, 0, n, 14.7); band(s, 0, n, 17.9); frames(s, C, 1.9, 14.92, 17.0)
            [window(s, c, 1.9, 18.7, 20.2, False) for c in high]
        return f
    wall(m, (-50, 14.3), (-13.3, 14.3), G, 21.5, side(HW, 0, HW)); wall(m, (E, 37), (-50, 37), G, 18.2, side([3.6] + [E + 50 - c for c in HW[::-1]], 0, [])); C = [5.7, 10.2, 14.5, 19.0]
    wall(m, (-50, 37), (-50, 14.3), G, 18.2, side(C, 0, [])); wall(m, (-50, 21.2), (-50, 14.3), 18.2, 21.5, lambda s, n: window(s, 3.2, 1.9, 18.7, 20.2, False)); wall(m, (-13.3, 21.2), (-50, 21.2), 18.2, 21.5); top(m, -50, E, 21.2, 37, 18.2)
    top(m, -50, -13.3, 14.3, 21.2, 21.5); cornice(m, -50, -13.3, 14.3, 21.2, 21.7); four(m, -49.5, -16.5, 14.9, 20.6, 21.7, 24.4, mat='steel'); top(m, -49.5, -16.5, 14.9, 20.6, 24.4, 'steel', .8)
    wall(m, (E, TN), (E, 37), G, 18.2, lambda s, n: (plinth(s, n), band(s, 0, n, 14.7), band(s, 0, n, 17.9), flat(s, .25, .6, n - .5, 15.5, 16.9, 'steel')))
    def head(s, n): window(s, n / 2, min(3., n - 4.4), 23.9, 26.1, False)
    def low_(s, n): head(s, n); plinth(s, n); n < 7.75 and band(s, 0, n, 17.9)
    wall(m, (-13.3, 14), (E, 14), G, 27.2, front); wall(m, (E, 14), (E, TN), G, 27.2, low_); wall(m, (E, TN), (-13.3, TN), 18.2, 27.2, lambda s, n: (window(s, n / 2, 2.2, 23.9, 25.8, False), window(s, n / 2, 1.8, 19.6, 21.2, False))); wall(m, (-13.3, TN), (-13.3, 14), 18.2, 27.2, lambda s, n: window(s, n / 2 - .6, 1.9, 23.9, 25.6, False)); wall(m, (-13.3, 14.3), (-13.3, 14), G, 18.2)
    cornice(m, -13.3, E, 14, TN, 27.5, .4, .5); top(m, -13.8, E + .5, 13.5, TN + .5, 27.52)
    for c in CHIM:                                                            # chimneys and their sloping ducts
        r = 1.17; z0 = 18.2; lathe(m, [(r, z0), (r, 33.7), (r - .1, 33.7), (r - .1, 32.5)], (c, CV, 0), 'steel', L(28, 10), tint=L((1, 1, 1), tone('steel', 1.25)))
        q = [(CV + 1.1, z0), (CV + 1.1, 26.2), (CV + 2.3, 26.2), (33.6, 19.6), (33.6, z0)]; n = len(q); V = [(c + e, a, b) for e in (-1.3, 1.3) for a, b in q]; m.add(V, [[i, i + 1, n + i + 1, n + i][::-1] for i in range(n - 1)] + [list(range(n)), [n + i for i in range(n)][::-1]], 'steel', tint=L((1, 1, 1), tone('steel', 1.2)))
def front(s, n): window(s, n / 2, 2.9, 23.5, 26.1, False); band(s, 0, n, 17.9)                  # river side of the tower; near: station_near.py
def steeltower(m, u0, u1, v0, v1, z0, ze, zr, floors, south=False):
    """Far: brick panels in a grey steel frame, on legs, with gables to west and east, or to south and north."""
    def f(gab):
        def g(s, n):
            for y in (0, n / 2, n): block(s, 0, .08, max(0, y - .12), min(n, y + .12), z0, ze, 'steel')
            for z in floors: block(s, 0, .08, 0, n, z - .1, z + .1, 'steel')
            for c in ((n * .3, n * .7) if n > 6 else (n / 2,)): flat(s, .3, c - 1.2, c + 1.2, ze - 1.9, ze - .6, 'glass')
        return g
    for k, (a, b) in enumerate((((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0)))): n = abs(a[0] - b[0]) + abs(a[1] - b[1]); wall(m, a, b, z0, ze, None if k == 1 else f(0), 'brick2', [(n, ze), (n / 2, zr), (0, ze)] if (k % 2 == 0) == south else None)
    block_ = lambda *a: box(m, *a, 'steel', back=True, tint=L((1, 1, 1), tone('steel'))); o = .3; r = (u0 + u1) / 2
    if south: m.add([(u, v, z) for v in (v0 - o, v1 + o) for u, z in ((u0 - o, ze), (r, zr + .1), (u1 + o, ze))], [[0, 1, 4, 3], [1, 2, 5, 4]], 'steel', tint=L((1, 1, 1), tone('steel')))
    else: gable(m, u0 - o, u1 + o, v0 - o, v1 + o, ze, zr + .1, c='steel')
    block_(u0, u1, v0, v1, z0 - .7, z0)
    for u in (u0 + .15, u1 - .15): [block_(u - .15, u + .15, v - .15, v + .15, G, z0 - .7) for v in (v0 + .15, v1 - .15)]
def cap(s, c, z, w): block(s, -.35, .22, c - w * .5, c + w * .5, z, z + .42, 'white'); block(s, -.3, .16, c - w * .34, c + w * .34, z + .42, z + .85, 'white')
def fronts(m):
    """West fronts of the low hall, on the square: wide gable, flat middle part, small gables (photo 201 through its solved camera, moved 2 m so that the roofs fit the laser)."""
    U_ = -1.8; W = 'white'
    def big(s, n):
        A = [(1.5, 2.2, 10.95), (4.95, 2.55, 11.5), (8.4, 2.2, 10.95)]; [window(s, c, w, 8.75, t) for c, w, t in A]; links(s, 0, n, 9.95, [(c, w) for c, w, t in A], .4)
        for c, w, t in A: window(s, c, w - .1, -.98, 6.85, False)
        band(s, 0, n, 7.1, .34, .1); e = [0, *[q for c, w, t in A for q in (c - w / 2 - .02, c + w / 2 + .02)], n]; [block(s, 0, .06, a, b, 3.2, 3.5, W) for a, b in zip(e[::2], e[1::2])]
        for y in (0, 11.6 - 4.55): block(s, -.35, .16, y if y else 2.75, (y if y else 2.75) + .36, 13.6, 15.35, W)
        block(s, -.35, .22, 2.6, 7.55, 15.2, 15.6, W); cap(s, 5.05, 15.6, 2.4); block(s, 0, .16, n - 1., n, 10.9, 11.3, W); plinth(s, n, -3.4)
    wall(m, (U_, -3.9), (U_, -15.5), G, 12, big, top=[(11.6, 11.75), (7.45, 13.55), (7.45, 15.25), (2.75, 15.25), (2.75, 13.55), (0, 12.2)])
    def mid(s, n):
        window(s, 3.3, 1.35, 1.2, 7.35); links(s, 1.75, 4.85, 6.45, [(3.3, 1.35)], .3); block(s, 0, .06, 0, n, 3.2, 3.5, W); block(s, -.3, .16, -.02, n + .02, 11.3, 11.95, W); block(s, -.35, .26, -.1, n + .1, 11.95, 12.2, W); cap(s, 3.3, 12.2, 2.6)
        for a, b in ((.1, 1.4), (5.2, 6.5)): block(s, 0, .16, a, b, 8.4, 11.3, W); block(s, 0, .24, a - .1, b + .1, 8.05, 8.4, W); block(s, 0, .20, a - .1, b + .1, 4.8, 5.6, W); block(s, 0, .07, a, b, 5.6, 8.05, 'brick')
        flat(s, .25, 1.7, 4.3, -3.25, -.85, 'glass'); block(s, 0, .1, 1.5, 4.5, -.75, -.45, 'brick'); plinth(s, n, -3.4)
    wall(m, (U_, 2.8), (U_, -3.9), G, 12.1, mid)
    def small(w):
        def f(s, n):
            C = [(n / 2 - 2.7), n / 2, n / 2 + 2.7]; [window(s, c, 1.6, -1., 7.5) for c in C]; links(s, 0, n, 6.6, [(c, 1.6) for c in C], .4); block(s, -.35, .18, n / 2 - 2.1, n / 2 + 2.1, 11.6, 12.05, W); cap(s, n / 2, 12.05, 3.); [block(s, -.35, .14, a, a + .36, 10.6, 11.6, W) for a in (n / 2 - 2.05, n / 2 + 1.69)]; plinth(s, n, -3.4)
        return f
    for v1, v0 in ((12.2, 2.8), (22.4, 12.2), (28.5, 22.4), (38, 28.5)): n = v1 - v0; c = n / 2; wall(m, (U_, v1), (U_, v0), G, 10, small(n) if n > 8 else lambda s, n: plinth(s, n, -3.4), top=[(n, 9.6), (c + 2.05, 10.7), (c + 2.05, 11.65), (c - 2.05, 11.65), (c - 2.05, 10.7), (0, 9.6)])
VENTS = (.2, 8.9, 17.3); ANNEX = (7.2, 22.4, -20, -1.15); BOX = (10.3, 17.9, -19.9, -16.4, -.75, 1.25)          # three roof vents (photo 231); annex and the grey container on it (photo 218 and the laser)
def low(m):
    """Low boiler hall: gabled halls side by side."""
    n = 32.8; C = [5.1, 7.3, 9.5, 13.7, 15.9, 18.0, 22.3, 24.5, 26.6]
    def south(s, n): band(s, 0, n, 7.5); band(s, 0, n, 11.6, .6, .3); [window(s, c, 1.4, .4, 5.9) for c in C]; links(s, 0, n, 5.2, [(c, 1.4) for c in C]); [window(s, c, 1.5, 8.4, 9.9, False) for c in C]
    wall(m, (-1.8, -15.5), (31, -15.5), G, 11.9, south)
    fronts(m)
    R = [(-15.5, 11.6, -9.7, 15.1), (-3.9, 12.0, None, 0), (2.8, 9.5, 7.5, 12.), (12.2, 9.5, 17.3, 12.), (22.4, 9.5, 25.45, 11.6), (28.5, 9.5, 33.25, 12.), (38, 9.5, None, 0)]          # valley v, z, ridge v, z
    for (v0, z0, r, h), (v1, z1, *_) in zip(R, R[1:]):
        if r is None: r, h = (v0 + v1) / 2, (z0 + z1) / 2
        m.add([(-1.8, v0, z0), (31, v0, z0), (-1.8, r, h), (31, r, h), (-1.8, v1, z1), (31, v1, z1)], [[0, 1, 3, 2], [2, 3, 5, 4]], 'tile', tint=L((1, 1, 1), tone('tile')))
    for u in VENTS: box(m, u, u + 6, -11.5, -7.9, 13.6, 15.5, 'tile', back=True, tint=L((1, 1, 1), tone('tile', 1.45))); FAR and box(m, u - .3, u + 6.3, -12, -7.4, 15.5, 15.8, 'tile', back=True, tint=tone('tile', 1.3))
    K = [7.2, 11.4, 16, 20.4, 24.6, 29]; wall(m, (31, 38), (-1.8, 38), G, 10.4, lambda s, n: (pilasters(s, K, n, 7.2), plinth(s, n, W=[(c, 1.3, -5.4, -3.7) for c in K[::2]]), [window(s, c, 1.4, 8.05, 9.4, False) for c in K[::2]], [flat(s, .25, c - .9, c + .9, a, a + .2, 'white') for c in K[1::2] for a in (7.95, 9.35)], [window(s, c, 1.6, -.8, 6.2) for c in K], links(s, 0, n, 5.4, [(c, 1.6) for c in K]), band(s, 0, n, 7.6), band(s, 0, n, 10.2, .5, .3)))
    q = [(0, G), (53.5, G)]; wall(m, (31, -15.5), (31, 38), G, 11, lambda s, n: [window(s, c, w, a, 8.8, False) for c, w, a in ((51.7, 1.7, 6.2), (48.4, 1.6, 7.4), (45.4, 1.6, 7.4))], top=[(53.5, 9.6), (48.75, 12.1), (44, 9.6), (40.95, 11.7), (37.9, 9.6), (32.8, 12.1), (27.7, 9.6), (23, 12.1), (18.3, 9.6), (18.3, 12.05), (11.6, 12.05), (5.8, 15.2), (0, 11.7)]); four(m, 20, 29, 15, 30, 11, 15, mat='dark'); top(m, 20, 29, 15, 30, 15, 'dark')
    a, b, c, z = ANNEX; four(m, a, b, c, -15.5, G, z); cornice(m, a, b, c, -15.5, z + .15, .35, .25); FAR and box(m, *BOX, 'steel', back=True, tint=tone('steel'))          # annex with the grey water tank on it
    four(m, 31, 37, -8, 34, G, 6); top(m, 31, 37, -8, 34, 6)
    def corner(C, door):                                                      # corner building on the city side, white cornice, arched windows (photo 156)
        return lambda s, n: ([window(s, c, 1.5, -.9, 3.1) for c in C], links(s, 0, n, 2.3, [(c, 1.5) for c in C]), plinth(s, n, -2.0, [(door, 1.7, -4.9, -3.5)], True))
    four(m, 26, 37, 34, 40.4, G, 4.6, north=corner((4.2, 7.4), 7.9), east=corner((4.4,), 4.3), west=lambda s, n: plinth(s, n, -2.0)); cornice(m, 26, 37, 36.6, 40.4, 5.4, 1.0, .3); top(m, 25.9, 37, 34, 40.5, 5.41)
def turbines(m):
    """Turbine hall: tiled roof between two show gables."""
    n = 15.
    def end(s, n):
        W = [(n / 2 - 3.5, 2.1, 7.0), (n / 2, 2.1, 8.65), (n / 2 + 3.5, 2.1, 7.0)]; [window(s, c, w, -.7, t) for c, w, t in W]; links(s, 0, n, 5.9, [(c, w) for c, w, t in W]); plinth(s, n, -2.0, [(c, 2., -4.9, -3.45) for c, *_ in W], True)
        for y in (0, n - 1.7): block(s, -1.4, .25, y - .015, y + 1.715, 5.2, 10.3, 'brick'); block(s, -1.5, .4, y - .1, y + 1.8, 10.3, 10.85, 'white'); block(s, 0, .33, y + .55, y + 1.15, 7.6, 10.3, 'white'); block(s, 0, .36, y - .05, y + 1.75, 7.9, 8.5, 'white')
        block(s, -.7, .3, n / 2 - 1.6, n / 2 + 1.6, 11.9, 12.9, 'white'); block(s, -.8, .45, n / 2 - 1.8, n / 2 + 1.8, 12.9, 13.3, 'white')
        for a, b in (((1.7, 9.2), (n / 2 - 1.6, 12.2)), ((n / 2 + 1.6, 12.2), (n - 1.7, 9.2))): m_ = [(o, y, z + d) for o, d in ((.25, -.45), (.25, .12), (-.6, .12), (-.6, -.45)) for y, z in (a, b)]; s.add(m_, [[0, 1, 3, 2], [2, 3, 5, 4], [7, 6, 4, 5], [6, 7, 1, 0], [0, 2, 4, 6], [1, 7, 5, 3]], 'white', tint=L((1, 1, 1), tone('white')))
    T = [(n, 10.3), (n - 1.7, 9.2), (n / 2 + 1.6, 12.1), (n / 2 - 1.6, 12.1), (1.7, 9.2), (0, 10.3)]; wall(m, (37, -10.5), (52, -10.5), G, 0, end, top=T); wall(m, (52, 36.4), (37, 36.4), G, 0, end, top=T); u0, u1, z, h = 37, 52, 8.8, 11.5
    def side(s, n): [window(s, c, 1.7, 5.6, 7.4, False) for c in np.arange(4, n - 2, 4.6)]; band(s, 0, n, 8.5, .6, .3)
    wall(m, (52, -10.5), (52, 36.4), G, z, side); wall(m, (37, 36.4), (37, -10.5), G, z, side); m.add([(u0, -10, z), (u0, 36, z), (44.5, -10, h), (44.5, 36, h), (u1, -10, z), (u1, 36, z)], [[0, 2, 3, 1], [2, 4, 5, 3]], 'tile', tint=L((1, 1, 1), tone('tile'))); four(m, 52, 56.5, -7, 34, G, 4.7, north=lambda s, n: ([window(s, c, 1., 2., 3.5) for c in (1.35, 3.1)], links(s, 0, n, 2.8, [(c, 1.) for c in (1.35, 3.1)]), window(s, 2.2, 1.3, -1.5, 0., False), window(s, 2.2, 1.2, -6., -3.4, False, False, False), plinth(s, n, -6.2))); four(m, 52.1, 56.4, 33.6, 34.25, 4.2, 5.2, mat='white'); top(m, 52, 56.5, -7, 34, 4.7)
def eastwall(s, rows, E, n): rows(s, E, n)
EPAIR = {4.4: (.47, .68), 8.6: (.57, .9), 11.85: (.57, .9), 19.9: (.62, .95), 36.6: (.68, 1.1)}
def substation(m):
    """The office and substation wing: three floors, flat roof, white strip with the letters on the south front."""
    P = lambda c: (lambda d, w: ((c - d, w), (c + d, w)))(*EPAIR.get(c, (.85, 1.3)))
    def rows(s, C, n): 
        for c in C: (d, w_) = EPAIR.get(c, (.85, 1.3)); [window(s, y, w, 3.0, 4.9, wide=d - w / 2 + .01) if c in EPAIR else window(s, y, w, 3.0, 4.9) for y, w in P(c)]; [flat(s, .3, c - d - w_ / 2 - .2, c + d + w_ / 2 + .2, a, a + .28, 'white') for a in (1.9, -1.2)]; [window(s, y, w, a, b, False, False, True) for y, w in P(c) for a, b in ((0., 1.9), (-3.2, -1.2))]
        links(s, 0, n, 4.25, [q for c in C for q in P(c)]); band(s, 0, n, 6.15, .45, .22)
    def south(s, n): rows(s, (3.1, 8.4), n); block(s, 0, .2, n / 2 - .75, n / 2 + .75, -1.6, 6.9, 'white'); plinth(s, n, -3.7)
    wall(m, (56.5, -10.3), (68, -10.3), G, 6.3, south); wall(m, (56.5, 36.8), (56.5, -10.3), G, 6.3, lambda s, n: band(s, 0, n, 6.15, .45, .22)); top(m, 56.5, 68, -10.3, 36.8, 6.1)
    def north(s, n): [(window(s, c, 1.7, 2.6, 4.9), window(s, c, 1.7, -.6, 1.6, False), window(s, c, 1.7, -3.6, -1.4, False)) for c in (2.4, 5.75, 9.1)]; links(s, 0, n, 4.05, [(c, 1.7) for c in (2.4, 5.75, 9.1)]); band(s, 0, n, 6.15, .45, .22); plinth(s, n, -4.2); [(block(s, 0, .34, y + .5, y + 1.1, 4.5, 6.6, 'white'), block(s, 0, .33, y, y + 1.6, 5.1, 5.6, 'white'), block(s, -1.2, .4, y - .05, y + 1.65, 6.6, 7.2, 'white')) for y in (0, n - 1.6)]
    wall(m, (68, 36.8), (56.5, 36.8), G, 6.3, north); E = [4.4, 8.6, 11.85, 19.9, 36.6]; wall(m, (68, -10.3), (68, 36.8), G, 6.3, lambda s, n: eastwall(s, rows, E, n)); block(m, 68, 68.6, 15.4, 19.4, G, 6.9, 'brick')
    s = Mesh(); window(s, 2, 1.3, 2.2, 5.5); window(s, 2, 1.3, -1.3, .8, False); window(s, 2, 1.3, -4.7, -2.4, False); stand(m, s, (68.6, 15.4), (68.6, 19.4))
    four(m, 68, 72.6, -8.8, 1.8, G, 0, east=lambda s, n: (plinth(s, n, -3.6, [(c, 1.1, -6, -4.2) for c in (2.4, 5.3, 8.2)]), [window(s, y, .8, -2.9, -1.1, False) for c in (2.4, 5.3, 8.2) for y in (c - .55, c + .55)])); four(m, 68, 71.5, 1.8, 29, -1.85, 0); [box(m, 68, 71.5, v, v + .8, G, -1.85, 'brick', back=True, tint=L((1, 1, 1), tone('brick'))) for v in (14.2, 23.6, 28.2)]
    cornice(m, 68, 72.6, -8.8, 1.8, .25, .45, .25); cornice(m, 68, 71.5, 1.8, 29, .25, .45, .25); FAR and m.add([(71.4, 1.8, G), (71.4, 29, G), (71.4, 29, -1.85), (71.4, 1.8, -1.85)], [[0, 1, 2, 3]], 'dark', tint=L((1, 1, 1), tone('dark')))
    four(m, 68, 73, 29, 37, G, 4.9, east=lambda s, n: (window(s, n / 2, 1.8, -.6, 3.6), links(s, 0, n, 2.7, [(n / 2, 1.8)]), flat(s, .25, n / 2 - 2, n / 2 + 2, -5.8, -2.4, 'dark'), block(s, 0, .2, n / 2 - 2.3, n / 2 + 2.3, -2.4, -2.1, 'white')), south=lambda s, n: window(s, n / 2, 1.8, -.6, 3.6), north=lambda s, n: (window(s, n / 2, 1.8, -.6, 3.6), links(s, 0, n, 2.7, [(n / 2, 1.8)]), window(s, n / 2, 1.8, -3.9, -1.9, False), plinth(s, n, -5.2))); cornice(m, 68, 73, 29, 37, 5.3, .9, .3)
COAL = -12.5, -6.1, 5.2, 11.85, -1.75, 10.6, 12.0; TICKET = -8.4, -3.2, -16.4, -12.2, -1., 6.9, 7.8               # u0 u1 v0 v1, foot of the brick, eaves, ridge (photos 201 and 214 crossed, laser)
def yard(m):
    """What stands round the halls: the small house, the round tank with its stair, the steel towers."""
    steeltower(m, *COAL, (1.23, 4.55, 8.)); steeltower(m, *TICKET, (3.4,), True);  u0, u1, v0, v1 = -4.2, 5, -27.8, -20.5
    four(m, u0, u1, v0, v1, G, -3.3, mat='cream'); f = lambda s, n: [window(s, c, 1.3, -1.9, 1.2, False) for c in ((n * .28, n * .72) if n > 8 else (n / 2,))]; four(m, u0, u1, v0, v1, -3.3, 2.2, f, f, f, f, 'cream'); m.add([(u0 - .5, v0 - .5, 2.2), (u1 + .5, v0 - .5, 2.2), (u1 + .5, v1 + .5, 2.2), (u0 - .5, v1 + .5, 2.2), (u0 + 3.2, -24, 3.9), (u1 - 3.2, -24, 3.9)], [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], 'tile', tint=L((1, 1, 1), tone('tile')))
    c, k, w = (-74, -17.5, 0), L(96, 32), L((1, 1, 1), tone('white', 1.05)); lathe(m, [(15.1, G), (15.1, 1.), (14.9, 1.), (14.9, -6.35), (.1, -6.35)], c, 'white', k, tint=w); lathe(m, [(11.2, -6.4), (11.2, 9.9), (.1, 11.2)], c, 'white', k, tint=w)          # tank in its ring wall
def all_(m):
    if FAR: [f(m) for f in (hall, low, turbines, substation, yard)]
    else: import station_near; station_near.all_(m)
