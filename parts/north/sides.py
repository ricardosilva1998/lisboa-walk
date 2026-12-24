# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West and east side, back, annexes, roof, and the cornices that run round them.
Kit frame of the west side: o = distance out from the side wall, y = -world y. The east side is its mirror image without letters and coat of arms: no photo shows it."""
from mesh import text, lathe
from front import *
from skin import side_frames, foot_dirt, TILES
W0, W1, M0, M1 = -(Y1 - SIDE), -(WALL - PAV), -SIDE_MID[1], -SIDE_MID[0]      # north and south end of the wall, the part with the arches
OUT = X0 + SIDE - ANNEX_X[0]                              # how far the annex stands out
RECESS_O, ATTIC_O = SIDE_PAV - RECESS.depth, SIDE - INSET # wall with the windows behind the arches; attic wall of the corners and the middle, the links lie SIDE_PAV further back
ENDS, FIVE = (SIDE_BAYS[0], SIDE_BAYS[6]), SIDE_BAYS[1:6]
Y = lambda v: -v
N = {'west': 10, 'east': 8}; ROUND = {10: 18, 8: 10}      # pieces of a window arch; pieces of the big arches of annex and recesses, which are looked at from close by (318)

def turned(m, q):
    """A quarter turn left (q = 1) or right (q = -1) seen from above."""
    t = Mesh(); t.join(m); t.v = [(-q * y, q * o, z) for o, y, z in m.v]; return t
def side(N, ends):
    """ends: how many of the two end parts get the banded ground floor of the front, the southern one first (300)."""
    m = Mesh()
    for i, (a, b) in enumerate(((M1, W1), (W0, M0))):
        ys = [Y(v) for v in ENDS if a < Y(v) < b]; low, up = [(ys[0], GROUND)], [(ys[0], FIRST)]; ops = low + up; rustic(m, a, b, 0, low) if i < ends else pierced(m, a, b, FOOT, STRING[0] + .1, 0, low, N); pierced(m, a, b, STRING[0] + .1, WALLTOP, 0, up, N); surrounds(m, ops, 0, N); plinth(m, a, b, 0); string(m, a, b, 0); panel(m, ys[0], 0, *GARLAND)
    n_, N = N, ROUND[N]; ops = [(Y(v), RECESS) for v in FIVE]; pierced(m, M0, M1, FOOT, WALLTOP, SIDE_PAV, ops, N); surrounds(m, ops, SIDE_PAV, N); step(m, M0, 0, SIDE_PAV, 5.9, WALLTOP); step(m, M1, SIDE_PAV, 0, FOOT, WALLTOP)
    o = RECESS_O; e = [M0] + [v for y, k in sorted(ops) for v in (y - k.a, y + k.a)] + [M1]
    for y, _ in ops: pierced(m, y - 1.45, y + 1.45, TERRACE - .1, 10.8, o, [(y, INNER)], N); band(m, y, INNER, o, TERRACE, N)
    for a, b in zip(e[::2], e[1::2]): run(m, [(SIDE_PAV + d, RECESS.zs + z) for d, z in ((0, -.22), (.03, -.22), (.03, -.14), (.05, -.12), (.05, -.06), (.085, -.03), (.085, 0), (0, .01))], a - (.05 if a != M0 else 0), b + (.05 if b != M1 else 0), S)      # small capital of the pillars between the arches (300)
    N = n_; w = PILASTERS[0][1] - X0; pilaster(m, [(SIDE - w, W0), (SIDE - w, -Y1), (SIDE, -Y1), (SIDE, w - Y1), (0, w - Y1)], FOOT, PLINTH)
    o = ATTIC_O; a = [INSET - Y1, w - INSET - Y1, M0 + INSET, M1 - INSET, INSET - Y0 - w, -Y0 - INSET]      # attic wall: corner, link, middle, link, corner
    for i, (y0, y1) in enumerate(zip(a, a[1:])):
        q = o - SIDE_PAV * (i % 2); ops = [(Y(v), LUNETTE) for v in SIDE_BAYS if y0 < Y(v) < y1]; pierced(m, y0, y1, *ATTIC_WALL, q, ops, N); surrounds(m, ops, q, N)
        if i: step(m, y0, *((o, q) if i % 2 else (o - SIDE_PAV, o)), *ATTIC_WALL)
    for v in SIDE_PILASTERS: attic_pilaster(m, Y(v), .47, o)
    for y in (a[0] + .35, a[5] - .35): attic_pilaster(m, y, .7, o)
    return m

# ---------------------------------------------------------------- annexes
DEEP = .042                                          # joints of the piers: deeper than those of the front
def banded(m, y0, y1, o, near=False):
    """Courses of a pillar below the springing of its arch, a joint every third of a metre. All are hacked rough but the top one: the upper ones with black crust in the hollows, the lower ones washed (318)."""
    n = 12; h = (ANNEX.zs - G) / n; rnd = random.Random(round(y0 * 7 + o * 3)); m.add([(o + .015, y0, FOOT), (o + .015, y1, FOOT), (o + .015, y1, ANNEX.zs), (o + .015, y0, ANNEX.zs)], [[0, 1, 2, 3]], 'joint', tint=mixed(JOINT, .18))
    for i in range(n):
        a, b = G + i * h + .014 if i else FOOT, G + (i + 1) * h - .014; c = mixed(tone(rnd, .1), rnd.uniform(.82, .98) * (.70 if i == 11 else 1) * (.93 if i > 8 else 1)); h_ = DEEP + rnd.uniform(-.004, .004); k = len(m.f)
        if i == 11: box(m, o, o + h_, y0, y1, a, b, 'lioz', .012 * near, tint=c); shift(m, k, rnd); continue
        j = lambda q=.0025: rnd.uniform(-q, q); zm = a + (b - a) * rnd.uniform(.3, .7); line = [(y0 + j(), a + j(.006)), (y1 + j(), a + j(.006)), (y1 + j(), zm), (y1 + j(), b + j(.006)), (y0 + j(), b + j(.006)), (y0 + j(), zm + j(.05))]; q = len(line); m.add(P(o, line) + P(o + h_, line), [[v, (v + 1) % q, q + (v + 1) % q, q + v] for v in range(q)], 'lioz', tint=mixed(c, .28)); m.add(P(o + h_, line), [list(range(q))], 'hewn', tint=c); shift(m, k, rnd, rnd.random() < (0, 0, 0, .05, .25, .45, .65, .8, .9, .9, .9, .9)[i], b)
def shift(m, k, rnd, crust=False, top=0):
    """Every block shows another piece of the rough map. The hewn picture holds two faces, the washed one below, the black one above."""
    a, b, g = rnd.random(), rnd.random(), rnd.choice((-1, 1))
    for i in range(k, len(m.f)):
        if m.m[i] == 'hewn': m.uv[i] = [(a + g * (m.v[p][1] + m.v[p][0]), (crust + .96 - (top - m.v[p][2]) / .5) / 2) for p in m.f[i]]      # the top of every block on the crust painted there
        elif m.m[i] == 'lioz': m.uv[i] = [(a + (m.v[p][1] + m.v[p][0]) / 3.4, b + m.v[p][2] / 3.4) for p in m.f[i]]
def reveal(m, y0, y1, o, back):
    """The blocks of a pier go on round its corner into the arch (318): faces of single tone over the dark plane of the reveal, y0 the side that looks left."""
    n = 12; h = (ANNEX.zs - G) / n; rnd = random.Random(round(y0 * 11 + o))
    for y, g in ((y0, -1), (y1, 1)):
        for i in range(n):
            c = tuple(v * w for v, w in zip(mixed(tone(rnd, .1), rnd.uniform(.92, 1.)), (1, .97, .92))); z0, z1 = G + i * h + .009, G + (i + 1) * h - .009
            o0, o1 = o - back, o + .001; q = [(o0, y + g * .006, z0), (o1, y + g * .006, z0), (o1, y + g * .006, z1), (o0, y + g * .006, z1)]; k = len(m.f); m.add(q[::-g], [[0, 1, 2, 3]], 'lioz', tint=[mixed(c, .52 if p[0] < o - .1 else .72) for p in q[::-g]]); shift(m, k, rnd)      # smooth over its whole depth (318 enlarged)
        q = [(o - back, y + g * .003, FOOT), (o + .001, y + g * .003, FOOT), (o + .001, y + g * .003, ANNEX.zs), (o - back, y + g * .003, ANNEX.zs)]; m.add(q[::-g], [[0, 1, 2, 3]], 'joint', tint=mixed(JOINT, .18))      # dark between the courses, or the pale jamb shows as a dot at every joint
def annex(N, near=False):
    """One storey with a terrace: five arches along the side, one at each end."""
    m = Mesh(); N = ROUND[N]; a, b = -ANNEX_Y[1], -ANNEX_Y[0]; r = ANNEX.a; ops = [(Y(v), ANNEX) for v in FIVE]; e = [a] + [v for y, _ in sorted(ops) for v in (y - r, y + r)] + [b]; sill = lambda m, y, o, k=ANNEX: box(m, o - k.depth, o - .01, y - r, y + r, FOOT, G + .01, 'lioz', tint=(.80, .775, .72))
    pierced(m, a, b, FOOT, 5.9, OUT, ops, N); surrounds(m, ops, OUT, N); [banded(m, p, q, OUT, near) for p, q in zip(e[::2], e[1::2])]; [reveal(m, y + r, y - r, OUT, ANNEX_PANE) for y, _ in ops]; [sill(m, y, OUT) for y, _ in ops]
    for q, y, shift in ((1, -ANNEX_ARCH, b), (-1, ANNEX_ARCH, a)):
        s = Mesh(); y0, y1 = sorted((0, math.copysign(OUT, y))); n = 16 if q > 0 else N; pierced(s, y0, y1, FOOT, 5.9, 0, [(y, ANNEX_SHORT)], n); surrounds(s, [(y, ANNEX)], 0, n); banded(s, y0, y - r, 0, near and q > 0); banded(s, y + r, y1, 0, near and q > 0); reveal(s, y + r, y - r, 0, SHORT_PANE); sill(s, y, 0, ANNEX_SHORT); m.join(turned(s, q), (0, shift, 0))
    line = [(0, a), (OUT, a), (OUT, b), (0, b)]; c0, c1 = ANNEX_CORNICE; sweep(m, line, [(-.4, c0), (0, c0), (.03, c0 + .01), (.03, c0 + .06), (.07, c0 + .11), (.08, c0 + .16), (.13, c0 + .22), (.21, c0 + .26), (.25, c0 + .28), (.25, c0 + .37), (.23, c0 + .39), (0, c1)]); m.add([(0, a, c1 - .015), (OUT, a, c1 - .015), (OUT, b, c1 - .015), (0, b, c1 - .015)], [[0, 1, 2, 3]], S)      # a little lower than the sills of the arches behind it
    for z0, z1, p in ((c1, 6.36, 0), (6.98, ANNEX_TOP, .02)): sweep(m, line, [(-.24 - p, z0), (p, z0), (p, z1), (-.24 - p, z1), (-.24 - p, z0)])
    for o, y in [(OUT - .12, Y(v)) for v in SIDE_PILASTERS] + [(2.2, y) for y in (a + .12, b - .12)]: box(m, o - .14, o + .14, y - .2, y + .2, c1, 7.0, S, .01, True)
    [box(m, o - .05, o + .05, a + .07, a + .17, 6.34, 7.0, S, 0, True) for o in np.arange(16) * .245 + .25]; return m      # square ones at the back, where nobody sees them
def balusters(w, near=True):
    """Row of fat vases round y = 0, foot at z = 0, a quarter of a metre apart, twelve in a gap: belly low down, clear neck (318)."""
    m = Mesh(); n = round(w / .25); prof = [(.070, 0), (.056, .045), (.096, .17), (.084, .28), (.040, .43), (.052, .49), (.074, .56), (.074, .62)] if near else [(.066, 0), (.095, .18), (.042, .44), (.074, .62)]
    [lathe(m, prof, (0, (i + .5) * w / n - w / 2, 0), S, 5, tint=mixed((1, .975, .94), .66 + .18 * math.sin(i * 5.3) ** 2)) for i in range(n)]; return m
def annex_door(mat, pane=ANNEX_PANE):
    """Steel front in an annex arch (300, 306): plain sheet in the half-round, below it two glass leaves between side lights, all with lights above. Returns the steel and its panes; heights are the world's."""
    m = Mesh(); o, r, top = .04 - pane, ANNEX.a, 3.66; bar = lambda y0, y1, z0, z1, d=.04: box(m, o - .05, o + d, y0, y1, z0, z1, mat); [m.add(P(o + d, arched(0, ANNEX, .05, top, 20)[::-1]), [list(range(23))], k) for d, k in ((-.02, 'dusty'), (0, 'glass_top'))]; arc = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 13)]; edge = [[(q, k * c, ANNEX.zs + k * s) for c, s in arc] for q, k in ((o + .05, r + .015), (o + .05, r - .07), (o, r - .07))]; strip(m, edge[1], edge[0], mat); strip(m, edge[2], edge[1], mat); posts = [(-r - .04, -r + .07), (-.68, -.60), (-.035, .035), (.60, .68), (r - .07, r + .04)]      # sheet and frame run a little into the wall: no light round them
    for p in posts: bar(*p, G, top)
    for z0, z1 in ((G, .30), (2.50, 2.60), (top - .06, top + .13)): bar(-r - .04, r + .04, z0, z1, .035 + .04 * (z1 > top))
    for s in (-1, 1): tube(m, [(o + .10, s * .10, .85), (o + .10, s * .10, 1.65)], .017, 'steel', 5, True)
    return m, [[(a, z0), (b, z0), (b, z1), (a, z1)] for (_, a), (b, _) in zip(posts, posts[1:]) for z0, z1 in ((.30, 2.50), (2.60, top - .06))]
SHORT = X0 + SIDE - ANNEX_ARCH, X1 - SIDE + ANNEX_ARCH    # x of the arches on the annexes' short sides
def mirror(m, rnd, y, o, panes):
    """Annex panes: see-through glass that mirrors the street, dark behind; behind some hangs a pale frosted sheet, right down or to breast height (318)."""
    low = {0: (1, 2), 1: (1, 2), 2: (0, 3), 3: (0, 1, 2, 3), 4: (0,)}[abs(int(y)) % 5]; foot = rnd.choice((.30, 1.15, 1.55))
    for i, q in enumerate(panes):
        k = len(m.f); lit = abs(int(y)) % 5 in (0, 1, 4); (y0, z0), (y1, z1) = q[0], q[2]; glaze(m, rnd, y, 0, o + .02, [q], 1, 1, 0); m.m[k] = 'glass_annex'; m.uv.pop(k)
        if i // 2 in low: c = max(z0, foot) if i % 2 == 0 else z0; m.add(P(o, [(y + y0, c), (y + y1, c), (y + y1, z1), (y + y0, z1)]), [[0, 1, 2, 3]], 'blind')
        elif lit: at = abs(int(y)) % 2 / 2; m.add(P(o, [(y + y0, z0), (y + y1, z0), (y + y1, z1), (y + y0, z1)]), [[0, 1, 2, 3]], 'foyer', uv=[(at + (u + 1.27) / 2.54 / 2, (z - .3) / 3.4) for u, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))])
def lettering():
    """White lines on the steel over the south doors (306): the same three on both, although 306 shows only a large D. M beside the west pilaster."""
    m = Mesh()
    for x in SHORT:
        for i, s in enumerate(('TEATRO', 'NACIONAL', 'D. MARIA II')): text(m, s, x - .45, 4.56 - .118 * i, .16, WALL - ANNEX_Y[0] - SHORT_PANE + .045, 'white', depth=0, res=1, align='LEFT', space=1.05)
    return m

# ---------------------------------------------------------------- the rest of the walls
def letters():
    m = Mesh(); z0, z1 = LETTERS_Z; text(m, LETTERS, Y(LETTERS_Y), z0, (z1 - z0) / .503, SIDE + .02, 'letter', 'Georgia.ttf', 0, res=1, space=1.15); return m
BACK_X = np.linspace(X0 + 3.2, X1 - 3.2, 12)              # no photo shows the back: simple windows at an even pitch
def back_window(shut=False):
    """Plain window in a hole of the wall: stone frame, reveal, white cross, dark pane. 1.3 x 2.4. shut: inside shutters closed in the lower part."""
    m = Mesh(); nest(m, on(0), -.80, .80, -.15, 2.55, [(0, 0), (0, .06), (.15, .06), (.15, -.24)], S, False); m.add(P(-.24, [(-.65, 0), (.65, 0), (.65, 2.4), (-.65, 2.4)]), [[0, 1, 2, 3]], 'panel')
    if shut: m.add(P(-.235, [(-.57, .08), (.57, .08), (.57, 1.62), (-.57, 1.62)]), [[0, 1, 2, 3]], 'blind')
    for a, b, c, d in ((-.65, -.57, 0, 2.4), (.57, .65, 0, 2.4), (-.04, .04, 0, 2.4), (-.57, .57, 0, .08), (-.57, .57, 1.62, 1.70), (-.57, .57, 2.32, 2.4)): m.add(P(-.20, [(a, c), (b, c), (b, d), (a, d)]), [[0, 1, 2, 3]], 'white')
    return m
BACK_AT = [(x, z) for x in BACK_X for z in (2.0, 7.0)]; SHUT = {1, 6, 7, 12, 17, 22}
def back():
    m = Mesh(); wall(m, SIDE - X1, -SIDE - X0, FOOT, WALLTOP, [(-x - .65, -x + .65, z, z + 2.4) for x, z in BACK_AT], S, 16); s = Mesh(); wall(s, INSET - X1, -INSET - X0, *ATTIC_WALL, [], S, 16); m.join(s, (SIDE - INSET, 0, 0)); return m
def crown():
    m = Mesh(); nw = 19; sweep(m, ENT, ENTABLATURE, (nw, len(ENT)), ease=0); sweep(m, ENT, ENTABLATURE[:-1:2] + ENTABLATURE[-1:], (9, nw), ease=0); attic(m, (9, len(ATT))); sweep(m, ATT, [(.17, 13.85), (.19, 13.85), (.19, 14.0), (0, 14.015)], (9, len(ATT)), 'lead'); return side_frames(m)      # lead strip at the foot of the attic (300)
def mirrored(m): t = Mesh(); t.join(m, mirror=True); return t

# ---------------------------------------------------------------- roof
PITCH, ROW = .23, .40                                     # one tile column, one row; the UV counts them, so that step 7 can lay rows in the texture
def slope(m, e0, e1, r0, r1, seg, course):
    """Roof face from the eave e0 -> e1 to the ridge r0 -> r1, one rippled strip per tile column, cut at the hips. course: height range of the row of real tiles at the eave."""
    e0, e1, r0, r1 = (np.array(p, float) for p in (e0, e1, r0, r1)); w = np.linalg.norm(e1 - e0); a = (e1 - e0) / w; up = r0 - e0; ua = up @ a; up = up - ua * a; h = np.linalg.norm(up); up /= h; out = np.cross(a, up); ub = (r1 - e0) @ a; out *= np.sign(out[2]); n = round(w / PITCH); p = w / n
    top = lambda s: h * min(1, s / ua if ua > 0 else 1, (w - s) / (w - ub) if ub < w else 1); at = lambda s, t, k: e0 + a * s + up * t + out * k
    wave = ((0, 0), (.24, .055), (.5, .072), (.76, .055), (1, 0)) if seg != 2 else ((0, 0), (.5, .066), (1, 0)); rnd = random.Random(seg + round(w)); slow = [rnd.gauss(0, 1) for _ in range(n // 6 + 3)]
    if not seg: v = [at(0, 0, .03), at(w, 0, .03), at(ub, h, .03), at(ua, h, .03)]; m.add(v, [[0, 1, 2, 3]], 'roof', uv=[(q / p / TILES, r / ROW / TILES) for q, r in ((0, 0), (w, 0), (ub, h), (ua, h))]); return      # behind: one flat sheet
    for i in range(n):
        if i % 9 == 0: row = rnd.randrange(TILES)      # nine columns side by side keep their rows, so that dark patches stay whole
        g = rnd.gauss(0, .06) + .06 * (slow[i // 6] + (slow[i // 6 + 1] - slow[i // 6]) * (i % 6) / 6); lo, hi = [mixed((1, .985, .97), min(1, max(.28, v + .8 * g))) for v in (.35, .45)]
        q = [((i + c) * p, k) for c, k in wave]; v = [at(s, 0, k) for s, k in q] + [at(s, max(top(s), .001), k) for s, k in q]; m.add(v, [[j, j + 1, seg + 2 + j, seg + 1 + j] for j in range(seg)], 'roof', tint=[lo] * len(wave) + [hi] * len(wave), uv=[(s / p / TILES, row / TILES) for s, _ in q] + [(s / p / TILES, (row + top(s) / ROW) / TILES) for s, _ in q])
        if course and min(top(i * p), top((i + 1) * p)) > course[1]: q = [((i + c) * p, k) for c, k in ((.10, .02), (.28, .088), (.5, .106), (.72, .088), (.90, .02))]; m.add([at(s, course[0], k) for s, k in q] + [at(s, course[1], k - .02) for s, k in q], [[j, j + 1, 6 + j, 5 + j] for j in range(4)] + [[4, 3, 2, 1, 0]], 'roof', tint=lo, uv=[(s / p / TILES, (row + .12) / TILES) for s, _ in q] + [(s / p / TILES, (row + .95) / TILES) for s, _ in q])
def caps(m, a, b):
    """Half-round tiles that cover a ridge or hip, each over the end of the one below."""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); d = (b - a) / l; x = np.cross(d, (0, 0, 1)); x /= np.linalg.norm(x); u = np.cross(x, d); n = round(l / .42)
    rnd = random.Random(7)
    for i in range(n): c, e = rnd.randrange(TILES), rnd.randrange(TILES); r = [[a + d * t + x * R * math.cos(w) + u * (R * math.sin(w) + .02) for w in (-.25, .9, 2.24, 3.39)] for t, R in ((i * l / n - .03, .135), ((i + 1) * l / n, .11))]; m.add(r[0] + r[1], [[j, j + 1, 5 + j, 4 + j] for j in range(3)], 'cap', True, mixed((.33, .215, .165), rnd.uniform(.7, 1.15)), uv=[((c + .12 + .25 * j) / TILES, (e + g) / TILES) for g in (.12, .95) for j in range(4)])
VENTS = [(-15.5, 24.1), (-9.6, 24.1), (-3.0, 24.0), (3.6, 24.0), (9.2, 23.2), (17.6, 23.2), (-20.3, 21.4), (-14.1, 21.5), (-8.2, 21.5), (3.6, 21.4), (9.2, 21.4), (14.8, 21.4), (20.3, 21.5)]      # x and z of the clay ventilators, from 306
WEST_VENTS = [(114.2, 23.3), (114.1, 20.95), (119.5, 21.0), (108.7, 21.0)]      # y and z, from 300
GREY = (-7.2, .2, 21.25, 22.05)                            # x from, to, z from, to (306, 315)
PIPES = [(-26.2, 19.45), (-9.1, 19.7), (24.6, 20.2)]       # round clay pipes near the eave (306, 344)
def roof():
    m = Mesh(); e = .5; f, k = WALL - Y0 - e, WALL - BACK_EAVE; a, b = X0 + e, X1 - e; r = WALL - 114.2; A, B, C, D_ = [(o, y, EAVE) for o, y in ((f, a), (f, b), (k, b), (k, a))]; R0, R1 = [(r, y, RIDGE) for y in RIDGE_X]
    sweep(m, [(f, a), (f, b), (k, b), (k, a)], [(0, PARAPET - .02), (0, EAVE + .02)], (0, 4), 'lead', ease=0); slope(m, A, B, R0, R1, 4, (-.06, .40)); slope(m, B, C, R1, R1, 2, None); slope(m, C, D_, R1, R0, 0, None); slope(m, D_, A, R0, R0, 2, (-.06, .40))
    v = [(o, y, z - .05) for o, y, z in (A, B, C, D_, R0, R1)]; m.add(v, [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], 'roof', tint=(.3, .3, .3), uv=[(0, 0)] * 6)      # closed skin under the tiles: no light through the seams
    for p, q in ((R0, R1), (A, R0), (B, R1), (D_, R0)): caps(m, p, q)
    g = WALL - Y1 + .4; m.add([(k, a - .3, EAVE), (k, b + .3, EAVE), (g, b + .3, PARAPET), (g, a - .3, PARAPET)], [[0, 1, 2, 3]], 'lead')      # gutter behind
    s = (RIDGE - EAVE) / (f - r); on_roof = lambda z: f - (z - EAVE) / s
    for x, z in VENTS: o = on_roof(z); box(m, o - .3, o + .10, x - .13, x + .13, z + .05, z + .25, 'clay', .02); box(m, o - .3, o + .15, x - .17, x + .17, z + .25, z + .30, 'clay', .01, True)
    for y, z in WEST_VENTS: o = X0 + e + (z - EAVE) / (RIDGE - EAVE) * (RIDGE_X[0] - X0 - e); box(m, WALL - y - .13, WALL - y + .13, o - .10, o + .3, z + .05, z + .25, 'clay', .02, True); box(m, WALL - y - .17, WALL - y + .17, o - .15, o + .3, z + .25, z + .30, 'clay', .01, True)
    n = round((b - a) / PITCH); p = (b - a) / n; face = lambda x, z, h: (on_roof(z) + h * s / math.hypot(1, s), x, z + h / math.hypot(1, s))      # a point h above the front slope
    i0, i1 = round((GREY[0] - a) / p), round((GREY[1] - a) / p); rnd = random.Random(315)      # strip of newer grey tiles, laid over the ripples of the slope
    for i in range(i0, i1): c = [((i + u) * p + a, h) for u, h in ((0, .012), (.24, .067), (.5, .084), (.76, .067), (1, .012))]; e_ = rnd.randrange(TILES); m.add([face(x, GREY[2], h) for x, h in c] + [face(x, GREY[3] + rnd.choice((0, 0, .03)), h) for x, h in c], [[j, j + 1, 6 + j, 5 + j] for j in range(4)] + [[4, 3, 2, 1, 0]], 'cap', True, mixed((.135, .098, .080), rnd.uniform(.55, 1.15)))
    for r_, z in enumerate((19.6, 21.0, 22.5, 23.9)):      # small ventilation tiles, dark mouths in rows (306, 314)
        for x in np.arange(a + (z - EAVE) * 1.9 + 2 + .9 * (r_ % 2), b - (z - EAVE) * 1.9 - 2, 1.84):
            i = round((x - a) / p); x = a + (i + .5) * p
            if GREY[0] - .3 < x < GREY[1] + .3 and GREY[2] - .4 < z < GREY[3] + .2: continue
            q = [face(x + u, z + v, h) for u, v, h in ((-.10, 0, .05), (.10, 0, .05), (.075, 0, .17), (-.075, 0, .17), (0, .20, .075))]; m.add(q, [[0, 1, 2, 3]], 'cap', tint=(.016, .013, .011)); m.add(q, [[3, 2, 4], [2, 1, 4], [0, 3, 4]], 'cap', tint=(.17, .10, .075))
    for x, z in PIPES: o = on_roof(z); tube(m, [(o, x, z), (o + .02, x, z + .42)], .075, 'clay', 7); tube(m, [(o + .02, x, z + .40), (o + .02, x, z + .52)], [.075, .13], 'clay', 7, True)
    x0, x1, y0, y1, z0, z1 = -8.5, 1.2, 119.3, 128.6, 24.7, 21.8; q = [(WALL - y, x, z) for x in (x0, x1) for y, z in ((y0, 18.4), (y1, 18.4), (y1, z1), (y0, z0))]      # plain box of the stage behind the ridge
    m.add(q, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 3, 7, 4], [1, 5, 6, 2], [3, 2, 6, 7]], S, tint=(.6, .58, .55)); m.add([(o, y, FOOT) for o in (WALL - Y0, WALL - Y1) for y in (X0, X1)], [[0, 2, 3, 1]], S); return m      # the last face closes the building underneath

# ---------------------------------------------------------------- everything that stands in copies
LIGHT = dict(win_ground=(casement, (GROUND.zs - GROUND.z0, .39)), win_first=(casement, (FIRST.zs - FIRST.z0, .68)), win_attic=(lunette, ()))
def fittings(sgn, frame, tag):
    """Joinery, railings, carving and glass of one side; sgn = -1 west, 1 east. Meshes named by a string are those of the front."""
    y = lambda v: sgn * v; rnd = random.Random(17 + sgn); g = Mesh(); out = []; attic = [(ATTIC_O - SIDE_PAV * (v in ENDS), y(v), SILL) for v in SIDE_BAYS]; mid = (GARLAND[1] + GARLAND[2]) / 2
    panes = [f(*a, near=False)[1] for f, a in LIGHT.values()]; rows = [('win_ground', [(0, y(v), GROUND.z0) for v in ENDS], GROUND, panes[0]), ('win_first', [(0, y(v), FIRST.z0) for v in ENDS] + [(RECESS_O, y(v), INNER.z0) for v in FIVE], FIRST, panes[1]), ('win_attic', attic, LUNETTE, panes[2])]
    for name, at, k, panes in rows:
        out.append((f'side_{name}_{tag}', f'side_{name}_w' if sgn > 0 else LIGHT[name][0](*LIGHT[name][1], near=False)[0], frame, at))
        for o, v, z in at: glaze(g, rnd, v, z, o - (.21 if k is LUNETTE else .255), panes, 2 * k.a, k.zs + k.rise - k.z0, room(rnd))
    panes = annex_door('door')[1]
    for v in FIVE: mirror(g, rnd, y(v), OUT - ANNEX_PANE + .05, panes)
    put = lambda name, at: (f'side_{name}_{tag}', name, frame, at)
    return out + [(f'side_glass_{tag}', g, frame), put('railing', [(0, y(ENDS[0]), STRING[1])]), put('garland_3', [(0, y(ENDS[0]), mid)]), put('garland_2', [(0, y(ENDS[1]), mid)])] + [put(n, [(ATTIC_O - SIDE_PAV, y(v), MASK_Z) for v in SIDE_MASKS[i::3]]) for i, n in enumerate(('mask_b', 'mask_c', 'mask_a'))]
def shared():
    """Pieces that only the sides use, on both of them."""
    row = [(OUT - .12, -v, 6.36) for v in FIVE]; doors = [(OUT, -v, 0) for v in FIVE]; wr = [(OUT, -v, 5.0) for v in SIDE_PILASTERS[1:5]]; ly = [(SIDE_PAV, -v, LYRE_Z) for v in SIDE_PILASTERS]; east = lambda at: [(o, -y, z) for o, y, z in at]; out = []
    for name, m, at in (('balusters', balusters(3.0), row), ('annex_door', annex_door('steel')[0], doors), ('wreath', relief('wreath'), wr), ('lyre', relief('lyre'), ly)): out += [('side_' + name, m, 'west', at), (f'side_{name}_e', balusters(3.0, False) if name == 'balusters' else 'side_' + name, 'east', east(at))]
    m, panes = annex_door('steel', SHORT_PANE); g = Mesh(); rnd = random.Random(3); o, p = WALL - ANNEX_Y[0], ANNEX_Y[1] - (Y1 - SIDE)
    h = Mesh(); [mirror(g, rnd, x, o - SHORT_PANE + .05, panes) or mirror(h, rnd, -x, p - SHORT_PANE + .05, panes) for x in SHORT]
    ends = [(WALL - ANNEX_Y[0] - .12, x, 6.36) for x in (X0 + SIDE - 1.1, X0 + SIDE - 3.25, X1 - SIDE + 1.1, X1 - SIDE + 3.25)]; out += [('side_balusters_end', balusters(1.8), 'front', ends[:2]), ('side_balusters_end_e', balusters(1.8, False), 'front', ends[2:])]
    return out + [('side_annex_front', m, 'front', [(o, x, 0) for x in SHORT]), ('side_annex_back', 'side_annex_front', 'back', [(p, -x, 0) for x in SHORT]), ('side_glass_front', g, 'front'), ('side_glass_back', h, 'back'), ('side_lettering', lettering(), 'front'),
                  ('side_arms', relief('arms'), 'west', [(SIDE, -LETTERS_Y, 12.70)])]
def build():
    (s, a), (t, b) = [(side(n, k), annex(n, k == 2)) for n, k in ((N['west'], 2), (N['east'], 1))]; w = PILASTERS[0][1] - X0; at = [(0, w / 2 - Y1, ARCHI), (0, -Y0 - w / 2, ARCHI)]
    return [('cap_side_w', 'cap_front', 'west', at), ('cap_side_e', 'cap_front', 'east', [(o, -y, z) for o, y, z in at]), ('side_w', s, 'west'), ('side_e', mirrored(t), 'east'), ('annex_w', a, 'west'), ('annex_e', mirrored(b), 'east'), ('letters', letters(), 'west'), ('back', back(), 'back'),
            *[(n, back_window(q), 'back', [(0, -x, z) for i, (x, z) in enumerate(BACK_AT) if (i in SHUT) == q]) for n, q in (('back_window', False), ('back_window_shut', True))], *[('crown_' + k, q, dict(w='west', e='east', b='back')[k]) for k, q in crown().items()], ('roof', roof(), 'front')] + fittings(-1, 'west', 'w') + fittings(1, 'east', 'e') + shared()
