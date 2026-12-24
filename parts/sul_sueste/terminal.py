# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The newer terminal in the same style: five closed glass bays, a windowless box of grey-blue tiles, the long gallery along the river (photo 27; river side from the scan only)."""
from base import *
from station import leaf_, bands
from wings import pilaster, lantern, on, fence_lines
B = D['bodies']; V = lambda k: [tuple(p) for p in B[k]['ring']]
def solid(m, ring, z1, mat='plaster', tint=WHITE, roof=(.66, .66, .63), z0=G0, skip=()):
    r = ccw(ring); [m.add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [[0, 1, 2, 3]], mat, tint=tint) for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])) if i not in skip and math.dist(a, b) > .05]; plate(m, r, z1 - .25 if roof else z1, 'concrete', roof or tint)
    [m.add([(*b, z1 - .3), (*a, z1 - .3), (*a, z1), (*b, z1)], [[0, 1, 2, 3]], mat, tint=tint) for a, b in zip(r, r[1:] + r[:1])]
def north(m):
    s = Mesh(); l = 21.2; c = l / 2; P = [c + (i - 2.5) * 3.9 for i in range(6)]; bays_ = [c + (i - 2) * 3.9 for i in range(5)]
    line = [(0, 0)] + [p for y in bays_ for p in ((y - 1.35, 0), (y - 1.35, 2.85), (y + 1.35, 2.85), (y + 1.35, 0))] + [(l, 0), (l, 4.15), (0, 4.15)]; slab(s, line, (), -.4, 0, 'plaster', WHITE, back=False); bands(s, 0, l, (4.10, 4.42, 4.70, 5.0), -.05)
    for y in bays_: [leaf_(s, y - 1.35 + .9 * i, y - .45 + .9 * i, 0, 2.85, -.2, 2, 4, .35) for i in range(3)]; box(s, 0, .03, y - 1.66, y + 1.66, 2.88, 3.18, 'paint', 0, tint=(.045, .030, .22))
    for y in P: pilaster(s, y, True); box(s, 0, .28, y - .55, y + .55, 0, .55, 'stone', L(.01, 0), tint=PINK)
    s.add([(-1.8, 0, .02), (-1.8, l, .02), (-1.8, l, 4.1), (-1.8, 0, 4.1)], [[0, 1, 2, 3]], 'plaster', tint=(.15, .14, .12)); face(m, s, (250.9, -870.75), (229.75, -871.55))
SIDES = (((256.2, -870.55), (250.9, -870.75), 0.), ((229.7, -871.55), (224.5, -873.3), .72))      # left and right end seen from the street, height of the sill
def beside(m):
    """Both ends of the street front (photo 27): the parapet runs on over an opening with scrolled iron, a gate in the east, on a stone wall in the west; a dark porch behind."""
    for a, b, sill in SIDES:
        s = Mesh(); l = math.dist(a, b); y0, y1 = .35, l - .35; line = [(0, sill), (y0, sill), (y0, 3.15), (y1, 3.15), (y1, sill), (l, sill), (l, 4.15), (0, 4.15)] if sill else [(0, 0), (y0, 0), (y0, 3.15), (y1, 3.15), (y1, 0), (l, 0), (l, 4.15), (0, 4.15)]
        slab(s, line, (), -.4, 0, 'plaster', WHITE, back=False); bands(s, 0, l, (4.10, 4.42, 4.70, 5.0), -.05); box(s, 0, .05, y0 - .1, y1 + .1, 3.15, 3.30, 'plaster', 0, tint=WHITE); [box(s, o0, o1, p, q, 0, h, 'plaster', 0, True, tint=t) for o0, o1, h, t, e in ((-.45, -.01, 4.98, WHITE, 0), (-1.65, -.45, 4.1, (.28, .27, .24), .1)) for p, q in ((e, .3), (l - .3, l - e))]
        if sill: box(s, -.4, .06, 0, l, 0, sill - .06, 'stone', 0, tint=PINK); box(s, -.4, .10, 0, l, sill - .06, sill, 'stone', L(.01, 0), tint=PINK)
        else: [box(s, 0, .06, p, q, 0, .55, 'stone', 0, tint=PINK) for p, q in ((0, y0), (y1, l))]; [box(s, -.24, -.18, y0 + (y1 - y0) * i / 4 + .02, y0 + (y1 - y0) * (i + 1) / 4 - .02, .03, .5, 'iron', 0, True) for i in range(4)]
        s.add([(-1.6, 0, 0), (-1.6, l, 0), (-1.6, l, 4.1), (-1.6, 0, 4.1)], [[0, 1, 2, 3]], 'plaster', tint=(.15, .14, .12)); s.add([(-.2, y0, .02), (-.2, y1, .02), (-1.6, y1, .02), (-1.6, y0, .02)], [[0, 1, 2, 3]], 'stone', tint=(.35, .33, .30))
        if FAR: [box(s, -.22, -.18, y, y + .05, sill, 3.15, 'iron', 0, True) for y in np.arange(y0 + .2, y1, .6)]
        face(m, s, a, b)
def grilles():
    """Two rows of the fence's own bays in each opening; the upper row's points end behind the lintel."""
    out = []
    for a, b, sill in SIDES:
        a, b = np.array(a), np.array(b); l = math.dist(a, b); d = (b - a) / l; n = np.array((-d[1], d[0])); n = n if n[1] < 0 else -n      # n: into the building, south
        out += [(*(a + d * (l / 2 + s * 1.12) + n * .2), G0 + (sill or .5) + z, math.degrees(math.atan2(d[1], d[0]))) for s in (-1, 1) for z in (0, 1.28)]
    return out
def tiles_(s, o, y0, y1, h0, h1, seed):
    """Blue-grey glazed tiles 20 x 10 cm from the picture 'bluetile', with slow changes of tone over the wall."""
    R_ = np.random.default_rng(seed); nu, nv = (1, 1) if FAR else (max(1, round((y1 - y0) / 1.6)), max(1, round((h1 - h0) / 1.4))); v = [(o, y, h) for h in np.linspace(h0, h1, nv + 1) for y in np.linspace(y0, y1, nu + 1)]
    s.add(v, [[k * (nu + 1) + i, k * (nu + 1) + i + 1, (k + 1) * (nu + 1) + i + 1, (k + 1) * (nu + 1) + i] for k in range(nv) for i in range(nu)], 'bluetile', tint=[tuple(R_.uniform(.88, 1.10) * c for c in (1, 1, 1)) for _ in v])
def tilebox(m):
    r = V('terminal_hall'); r = ccw(r)
    for k, (a, b) in enumerate(zip(r, r[1:] + r[:1])): l = math.dist(a, b); s = Mesh(); tiles_(s, 0, 0, l, 4.2, 8.14, 27 + k); box(s, -.2, .06, -.06, l + .06, 8.14, 8.20, 'metal', 0, True); face(m, s, a, b)
    plate(m, r, 1.17, 'concrete', (.5, .5, .49))
def low(m):
    ring = [(229.7, -871.9), (224.5, -873.5), (225.4, -902.9), (231.6, -902.7), (306.9, -900.5), (305.9, -878.8), (305.3, -868.4), (286.1, -869.6), (264.9, -870.5), (265.5, -886.1), (256.7, -886.5), (256.2, -870.9)]; r = ccw(ring); street = {(256.2, -870.9), (229.7, -871.9), (224.5, -873.5)}
    solid(m, ring, -1.97, skip=[i for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])) if tuple(a) in street and tuple(b) in street])      # the street side is drawn by north and beside
    solid(m, V('annex_east'), -3.94); r = V('terminal_point_roof'); plate(m, r, -4.05, 'concrete', (.8, .8, .77)); plate(m, r, -4.35, 'plaster', SHADE); [m.add([(*a, -4.35), (*b, -4.35), (*b, -4.05), (*a, -4.05)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'plaster', tint=WHITE) for a, b in zip(r, r[1:] + r[:1])]
def tiled(m):
    """Street wall east of the court (photo 162): the same tiles, pale foot, one wide entrance behind a grille, blue band above; behind it dark turnstile hall."""
    a, b = (305.3, -867.95), (264.9, -870.05); l = math.dist(a, b); y0, y1 = l * (305.3 - 289) / 40.4, l * (305.3 - 279) / 40.4; s = Mesh(); top = 4.62
    tiles_(s, .10, 0, y0 - .2, .4, top, 162); tiles_(s, .10, y1 + .2, l, .4, top, 163); tiles_(s, .10, y0 - .2, y1 + .2, 3.1, top, 164)
    [box(s, 0, .13, p, q, 0, .4, 'stone', 0, tint=(1.02, 1.0, .95)) for p, q in ((0, y0), (y1, l))]; box(s, -.2, .16, 0, l, top, top + .07, 'metal', 0, True)
    [box(s, -.3, .16, p, q, 0, 2.62, 'stone', 0, True, tint=(1.05, 1.03, .98)) for p, q in ((y0 - .2, y0), (y1, y1 + .2))]; box(s, -.3, .16, y0 - .2, y1 + .2, 2.5, 2.68, 'stone', 0, True, tint=(1.05, 1.03, .98)); box(s, .08, .17, y0 - .2, y1 + .2, 2.68, 3.1, 'paint', 0, True, tint=(.03, .06, .25)); mid = (y0 + y1) / 2
    s.add([(.012, y0, 0), (.012, y1, 0), (.012, y1, 2.5), (.012, y0, 2.5)], [[0, 1, 2, 3]], 'paint', tint=[(.10, .10, .10), (.10, .10, .10), (.28, .27, .24), (.28, .27, .24)])
    if not FAR: [box(s, .05, .075, y0, y1, .08 + .115 * i, .10 + .115 * i, 'metal', 0, True) for i in range(21)]; [box(s, .04, .09, y0 + (y1 - y0) * i / 4 - .03, y0 + (y1 - y0) * i / 4 + .03, 0, 2.5, 'metal', 0, True) for i in range(1, 4)]
    face(m, s, a, b)
def gallery(m):
    """River gallery: white posts, large panes, plain band above. Its east end stands on a footing over the bank."""
    a, b = (224.5, -919.7), (335.0, -914.9); l = math.dist(a, b); n = 28; s = Mesh(); w = l / n; line = [(0, 0), (l, 0), (l, 5.4), (0, 5.4)]; holes = [[(w * i + .22, .45), (w * (i + 1) - .22, .45), (w * (i + 1) - .22, 3.3), (w * i + .22, 3.3)] for i in range(n)]
    slab(s, line, holes, -.35, 0, 'plaster', WHITE, back=False); [leaf_(s, w * i + .22, w * (i + 1) - .22, .45, 3.3, -.2, 3, 2, 0) for i in range(n)]; box(s, 0, .12, 0, l, 3.55, 3.75, 'plaster', L(.01, 0), tint=WHITE); s.add([(-2, 0, 0), (-2, l, 0), (-2, l, 5), (-2, 0, 5)], [[0, 1, 2, 3]], 'plaster', tint=(.16, .16, .15)); box(s, -.1, .02, 0, l, -3.5, 0, 'concrete', 0, tint=(.7, .7, .66)); face(m, s, a, b)
    for p, q in (((335.0, -914.9), (334.4, -899.6)), ((334.4, -899.6), (307.0, -900.8)), ((225.6, -903.8), (224.5, -919.7))): m.add([(*p, G0 - 3), (*q, G0 - 3), (*q, -1.57), (*p, -1.57)], [[0, 1, 2, 3]], 'plaster', tint=WHITE)
    plate(m, [(225.6, -903.0), (334.4, -899.6), (335.0, -914.9), (224.5, -919.7)], -1.62, 'concrete', (.66, .66, .63)); solid(m, V('terminal_gallery_head'), -.57)
def pieces(b): b.piece('terminal_front', north, beside); b.piece('terminal_low', low, gallery); b.piece('terminal_box', tilebox, tiled, weather=False)
