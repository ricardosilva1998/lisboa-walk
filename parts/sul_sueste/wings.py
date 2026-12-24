# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Low wings of the station, south canopy, courts with their iron fence, wall to the west (photos 25, 26, 28, 213)."""
from base import *
from station import leaf_, consoles, bands, PIERS
TOP = 5.0
def lantern(m, y, h0=2.5, h1=3.7, o=.14):
    """Flat green glass lantern on a pilaster."""
    box(m, o, o + .20, y - .24, y + .24, h0, h1, 'gloss', 0, tint=(.16, .26, .25))
    if FAR: return
    for q in (-.24, 0, .24): box(m, o, o + .225, y + q - .018, y + q + .018, h0, h1, 'iron')
    for h in (h0, h0 + .28, h1 - .28, h1): box(m, o, o + .225, y - .25, y + .25, h - .018, h + .018, 'iron', 0, True)
def pilaster(m, y, big=False):
    for w, o, h in ((.62, .08, 5.12), (.40, .16, 5.36)) if not big else ((1.05, .10, 5.35), (.80, .18, 5.62), (.52, .26, 5.9)): box(m, -.3, o, y - w / 2, y + w / 2, .55, h, 'plaster', L(.012, 0), True, tint=WHITE)
    if big: lantern(m, y, o=.26)
def low_wall(m, l, windows=(), doors=(), pil=(), big=(), room=True, plinth=True):
    """windows (y, width, h0, h1), doors (y, width, head): iron, with a dark room behind."""
    holes = [[(y - w / 2, a), (y + w / 2, a), (y + w / 2, b), (y - w / 2, b)] for y, w, a, b in windows]; D_ = sorted(doors); line = [(0, 0)] + [p for y, w, h in D_ for p in ((y - w / 2, 0), (y - w / 2, h), (y + w / 2, h), (y + w / 2, 0))] + [(l, 0), (l, 4.15), (0, 4.15)]
    slab(m, line, holes, -.38, 0, 'plaster', WHITE, back=False); bands(m, 0, l, (4.10, 4.42, 4.70, TOP), -.05)
    for y, w, a, b in windows: leaf_(m, y - w / 2, y + w / 2, a, b, -.16, 2, 3, 0); box(m, -.02, .05, y - w / 2 - .06, y + w / 2 + .06, a - .07, a, 'plaster', 0, True, tint=WHITE)
    for y, w, h in D_: [leaf_(m, y - w / 2 + w * i / 2, y - w / 2 + w * (i + 1) / 2, .0, h, -.22, 3, 5) for i in range(2)]
    if room and (windows or doors) and not FAR: m.add([(-1.6, 0, .0), (-1.6, l, .0), (-1.6, l, 4.1), (-1.6, 0, 4.1)], [[0, 1, 2, 3]], 'plaster', tint=(.16, .15, .13)); m.add([(-.38, 0, .02), (-.38, l, .02), (-1.6, l, .02), (-1.6, 0, .02)], [[0, 1, 2, 3]], 'stone', tint=(.35, .33, .30))
    [pilaster(m, y) for y in pil]; [pilaster(m, y, True) for y in big]
    if plinth:
        cut = [0] + [q for y, w, h in D_ for q in (y - w / 2, y + w / 2)] + [l]
        for a, b in zip(cut[::2], cut[1::2]):
            n = 1 if FAR else max(1, round((b - a) / .85)); [box(m, 0, .025, a + (b - a) * i / n + .004, a + (b - a) * (i + 1) / n - .004, 0, .55, 'stone', L(.004, 0), tint=tuple(c * (1 + .05 * math.sin(i * 5.1 + a)) for c in PINK)) for i in range(n) if b - a > .1]
def on(m, a, b, *k, **kw): s = Mesh(); low_wall(s, float(np.hypot(b[0] - a[0], b[1] - a[1])), *k, **kw); face(m, s, a, b)
NE, NW, SE, SW = at(W, 0), at(0, 0), at(W, DEEP), at(0, DEEP); O = [tuple(p) for p in D['bodies']['station_outline']['ring']]
def walls(m):
    three = lambda q: [(q + i * 1.6, .92, 1.4, 2.9) for i in range(3)]
    on(m, O[0], NE, three(1.35), pil=(2.15, 3.75), big=(.55,)); on(m, NW, O[3], three(.75), pil=(1.55, 3.15), big=(4.35,))
    six = [(d, 1.0, 1.45, 2.95) for d in (4.7, 7.7, 10.6, 13.7, 16.8, 20.0)]; on(m, O[3], O[4], six); l = 16.2; on(m, O[14], O[0], [(l - d, 1.0, 1.45, 2.95) for d in (4.7, 7.7, 10.6, 13.7)])
    on(m, O[4], O[6], [(2.2, 1.0, 1.45, 2.95), (5.2, 1.0, 1.45, 2.95)], pil=(3.7, 6.7), big=(9.2, 14.7)); on(m, O[6], O[7], [(3.2, 1.0, 1.45, 2.95), (6.6, 1.0, 1.45, 2.95)], pil=(1.4, 4.9, 8.4))
    a = [(2.4 + i * 3.6, 2.43, 2.93) for i in range(5)]; on(m, O[7], SW, doors=a, pil=[y + 1.8 for _, (y, *_) in enumerate(a)]); on(m, SE, O[11], doors=[(2.3 + i * 3.6, 2.43, 2.93) for i in range(4)], pil=[4.1 + i * 3.6 for i in range(3)])
    on(m, O[13], O[14], [(2.2, 1.0, 1.45, 2.95), (5.6, 1.0, 1.45, 2.95)], pil=(3.9, 7.3))
    for r in ([NW, O[3], O[4], O[6], O[7], SW], [O[0], NE, SE, O[11], O[13], O[14]]): plate(m, r, -2.48, 'concrete', (.66, .66, .63))
    for k in ('lantern_west', 'lantern_east'):
        (x0, y0), (x1, y1) = D['bodies'][k]['box']; y0, y1 = min(y0, y1), max(y0, y1); z = D['bodies'][k]['top']; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; plate(m, c, z, 'concrete', (.7, .7, .68)); [m.add([(*a, -2.5), (*b, -2.5), (*b, z), (*a, z)], [[0, 1, 2, 3]], 'plaster', tint=WHITE) for a, b in zip(c, c[1:] + c[:1])]
def canopy_south(m):
    """Beams with strips of glass between them along the whole south side (photo 396)."""
    s = Mesh(); a, b, out = -13.7, W + 14.3, 3.1
    for o0, o1 in ((0, .30), (out - .32, out)): box(s, o0, o1, a, b, 3.10, 3.50, 'plaster', L(.012, 0), True, tint=WHITE)
    n = round((b - a) / 1.8)
    for i in range(n + 1): y = a + (b - a - .2) * i / n; box(s, .3, out - .32, y, y + .2, 3.16 if i % 2 else 3.10, 3.50, 'plaster', 0, True, tint=WHITE)
    s.add([(.3, a, 3.44), (out - .32, a, 3.44), (out - .32, b, 3.44), (.3, b, 3.44)], [[0, 1, 2, 3], [3, 2, 1, 0]], L('clearglass', 'plaster'), tint=(.6, .66, .66)); box(s, 0, out + .04, a - .03, b + .03, 3.50, 3.54, 'paint', 0, tint=(.50, .57, .55)) if FAR else box(s, out - .01, out + .04, a - .03, b + .03, 3.46, 3.55, 'paint', 0, True, tint=(.50, .57, .55))
    if not FAR: consoles(s, [*PIERS, *(a + 1.6 + i * 3.6 for i in range(4)), *(W + 2.2 + i * 3.6 for i in range(4))]); [box(s, out - .04, out + .06, y - .26, y + .26, 3.02, 3.60, 'plaster', .012, True, tint=WHITE) for y in PIERS]
    face(m, s, at(0, DEEP), at(W, DEEP))
# ---------------------------------------------------------------- fence
BAY = 2.30
def bay(m):
    """One bay of the iron fence, 2.30 long, drawn along x round its middle, foot at z 0 = top of the stone wall (h .60): posts in threes, crossing diagonals, spirals."""
    r = .019; h = 1.30; T = lambda p, q=r, n=5: tube(m, [(x, 0, z) for x, z in p], q, 'iron', n, up=(0, 1, 0)); X = BAY / 2
    for z in (.06, h): box(m, -X, X, -.02, .02, z - .016, z + .016, 'iron', 0, True)
    for x, t in ((-X + .06, 1.70), (-X + .15, 1.52), (-X + .24, 1.70), (0, 1.52), (.09, 1.70), (-.09, 1.70)):
        box(m, x - .018, x + .018, -.018, .018, 0, t, 'iron', 0, True); m.add([(x - .03, -.02, t), (x + .03, -.02, t), (x + .03, .02, t), (x - .03, .02, t), (x, 0, t + .13)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'iron')
    for a, b in ((-X + .24, -.09), (.09, X)):
        c, w = (a + b) / 2, b - a; T([(a, .06), (c, .68), (b, h)]); T([(a, h), (c, .68), (b, .06)])
        for s in (-1, 1):
            for z0, f in ((.36, 1), (1.0, -1)): T([(c + s * (.20 - .165 * k / 22) * math.cos(t) + s * .22, z0 + f * (.20 - .165 * k / 22) * math.sin(t)) for k, t in enumerate(np.linspace(-1.2, 1.9 * math.pi, 23))])
YARD = [((305.7, -868.3), (312.1, -867.7)), ((338.1, -868.6), (354.0, -868.6))]      # closes the yard behind the terminal; same fence, guessed
def fence_lines():
    W_ = D['walls']; w = [tuple(p) for p in W_[0]['line']]; court = [tuple(p) for p in W_[2]['line']]
    return [(w[0], (143.9, -896.87)), ((136.0, -897.07), w[-1]), (court[0], court[1]), (court[1], (170.98, -884.4)), ((171.02, -886.0), court[3]), (tuple(W_[1]['line'][0]), tuple(W_[1]['line'][1])), ((264.7, -870.15), (256.5, -870.4)), *YARD]      # open: the ways at x 134 to 136 (joined with 138.7) and 142.6
def fence_walls(m):
    for a, b in fence_lines():
        a, b = np.array(a), np.array(b); l = float(np.hypot(*(b - a))); n = 1 if FAR else max(1, round(l / 1.3))
        for i in range(n):
            s = Mesh(); y0, y1 = l * i / n + .003, l * (i + 1) / n - .003; k = 1 + .06 * math.sin(i * 3.7 + a[0]); t = tuple(c * k for c in PINK); box(s, -.17, .17, y0, y1, 0, .52, 'stone', 0, True, tint=t); box(s, -.20, .20, y0, y1, .52, .60, 'stone', L(.01, 0), True, tint=tuple(c * 1.05 for c in t)); face(m, s, a, b)
        if FAR: s = Mesh(); [box(s, -.02, .02, 0, l, h, h + .05, 'iron', 0, True) for h in (.75, 1.85)]; [box(s, -.02, .02, y, y + .05, .6, 2.2, 'iron', 0, True) for y in np.arange(.1, l, 1.15)]; face(m, s, a, b)
        for q in (a, b): s = Mesh(); box(s, -.22, .22, -.22, .22, 0, 2.05, 'stone', L(.015, 0), True, tint=PINK); face(m, s, q, q + (b - a))
def bays():
    out = []
    for a, b in fence_lines():
        a, b = np.array(a), np.array(b); l = np.hypot(*(b - a)); d = (b - a) / l; n = round((l - .3) / BAY); step = min(BAY, (l - .3) / max(n, 1))      # no hole left beside the posts
        if n: out += [(*(a + d * (l / 2 + (i - (n - 1) / 2) * step)), G0 + .60, math.degrees(math.atan2(d[1], d[0]))) for i in range(n)]
    return out
def gate(m):
    """Large four-leaf gate at the west end of the café arm: open iron, dark porch behind."""
    a, b = (171.0, -896.0), (165.9, -896.1); s = Mesh(); l = 5.1; [leaf_(s, l * i / 4, l * (i + 1) / 4, 0, 3.4, .16, 3, 4) for i in range(4)]; box(s, .08, .24, 0, l, 3.4, 3.55, 'iron', 0, True); box(s, .02, .06, 0, l, 0, 3.5, 'room', 0); face(m, s, a, b)
GATES = (((170.98, -884.6), (171.02, -885.8)), ((224.45, -871.95), (224.55, -873.35)), ((141.3, -896.93), (140.0, -896.97)))      # small iron gates, all shut
def small_gates(m):
    for a, b in GATES:
        s = Mesh(); l = math.dist(a, b); [box(s, -.025, .025, 0, l, h, h + .05, 'iron', 0, True) for h in (.08, .95, 1.85)]; [box(s, -.03, .03, y - .03, y + .03, 0, 2.0, 'iron', 0, True) for y in (.03, l - .03)]
        [box(s, -.011, .011, y - .011, y + .011, .1, 1.98, 'iron', 0, True) for y in np.linspace(0, l, L(12, 5))[1:-1]]; face(m, s, a, b)
def pieces(b):
    b.piece('wings', walls); b.piece('canopy_south', canopy_south); b.piece('fence_walls', fence_walls, gate, small_gates)
    if not FAR: import terminal; b.copies('fence_bay', bay, bays() + terminal.grilles(), weather=False)
