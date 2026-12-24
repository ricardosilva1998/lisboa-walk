# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Things that stand in many places and share one mesh: capitals, windows, railings, doors, ceiling coffers.
Every function returns a Mesh round its own origin: y = 0 on the axis, z = 0 at the foot (capitals: at the top), o = 0 on the wall plane. Sizes read from 306, 303 and 339."""
import math, numpy as np
from mesh import Mesh, box, prism, run, strip, tube, ball, lathe, wall, arc
from carve import relief
from clay import curve
S, W, D, I = 'stone', 'joinery', 'door', 'iron'
P = lambda o, line: [(o, y, z) for y, z in line]
on = lambda o: lambda u, v, h: (o + h, u, v)                # nest() on a wall at o
under = lambda z: lambda u, v, h: (v, u, z - h)              # nest() on a ceiling at z, u = y and v = o; h > 0 hangs down
def down(m, t, o, y, z):
    """Join a mesh made on a wall so that it hangs under a ceiling at z."""
    q = Mesh(); q.join(t); q.v = [(c, b, -a) for a, b, c in q.v]; m.join(q, (o, y, z))
def nest(m, f, u0, u1, v0, v1, levels, mat=S, cap=True):
    """Rectangular rings inside each other, levels = [(inset, height)...]: every sunk or raised panel."""
    v = [f(u, w, h) for d, h in levels for u, w in ((u0 + d, v0 + d), (u1 - d, v0 + d), (u1 - d, v1 - d), (u0 + d, v1 - d))]; n = len(levels)
    m.add(v, [[k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i] for k in range(n - 1) for i in range(4)] + ([[4 * n - 4 + i for i in range(4)]] if cap else []), mat)
def hoops(m, z, levels, mat, n=16, a0=0.):
    """Half-round frame about (0, z): levels = [(radius, o)...] from outside to inside."""
    ring = lambda r: [(-r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(a0, math.pi - a0, n + 1)]
    for (r, o), (q, p) in zip(levels, levels[1:]): strip(m, P(p, ring(q)), P(o, ring(r)), mat)
def sector(z, r0, r1, a, b, n=5):
    """Pane between two radii and two angles (from the right, turning left)."""
    q = [(r1 * math.cos(t), z + r1 * math.sin(t)) for t in np.linspace(a, b, n + 1)]
    return q + ([(r0 * math.cos(t), z + r0 * math.sin(t)) for t in np.linspace(b, a, n + 1)] if r0 else [(0, z)])
def half(r, z, up=.08, n=12): a = math.asin(up / r); return [(r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(a, math.pi - a, n + 1)]
def glaze(m, rnd, y, z, o, panes, w, h, cell):
    """The kit's glaze() for panes of any outline: each hangs a touch out of true, the room behind comes from the interiors sheet."""
    cx, cy = cell % 4, cell // 4; flip = rnd.choice((-1, 1))
    for q in panes:
        ty, tz = rnd.gauss(0, .011), rnd.gauss(0, .011); yc, zc = np.mean(q, 0)
        m.add([(o + ty * (p - yc) + tz * (r - zc), y + p, z + r) for p, r in q], [list(range(len(q)))], 'glass', uv=[((cx + .02 + .96 * (.5 + flip * p / w)) / 4, (cy + .01 + .98 * r / h) / 4) for p, r in q])

# ---------------------------------------------------------------- Ionic capitals
U, R = np.arange(11) / 4, (.212, .210, .200, .180, .128, .112, .097, .082, .064, .052, .040)      # radius of the spiral ridge after u turns, from 339
YC, ZC = .555, -.267                                          # eye of the right scroll
def _pt(u, r): return (YC + r * math.sin(math.tau * u), ZC + r * math.cos(math.tau * u))
def _wide(m, a, b, mat):
    """Between a line with 2 n + 1 points and one with n + 1: a round outline at half the cost."""
    n = len(a); m.add(list(a) + list(b), [f for i in range(len(b) - 1) for f in ([2 * i, 2 * i + 1, n + i], [2 * i + 1, n + i + 1, n + i], [2 * i + 1, 2 * i + 2, n + i + 1])], mat, True)
def _face(m, o, seg, deep=.032, start=0.):
    """Right half of the front: one ridge runs from the middle of the top along the band and winds into the scroll, the channel between its turns is hollow. start: where the channel begins, its outline has 2 seg corners."""
    assert seg % 2 == 0      # half turns must fall on a point
    r = lambda u: np.interp(u, U, R); w = lambda u: .008 + .046 * r(u); us = np.arange(round(2.5 * seg) + 1) / seg; k = round(1.5 * seg) + 1; ys = np.linspace(start, YC, 4)[:-1]; fine = np.arange(2 * seg + 1) / seg / 2
    top, low = [(y, ZC + R[0]) for y in ys], [(y, ZC + R[4] - .014 * (1 - (y / YC) ** 2)) for y in ys]; edge0 = lambda y, z: (y, z - w(0))
    out, inn = top + [_pt(u, r(u)) for u in us], [edge0(y, z) for y, z in top] + [_pt(u, r(u) - w(u)) for u in us]
    nxt = low + out[3 + seg:3 + seg + k]; a = inn[:3 + k]; mid = [((p + s) / 2, (q + t) / 2) for (p, q), (s, t) in zip(a, nxt)]
    strip(m, P(o, [(0, edge0(*top[0])[1]), *inn[1:4]] if start else inn[:4]), P(o, [(0, top[0][1]), *out[1:4]] if start else out[:4]), S); _wide(m, P(o, [_pt(u, r(u)) for u in fine])[::-1], P(o, inn[3:4 + seg])[::-1], S); strip(m, P(o, inn[3 + seg:]), P(o, out[3 + seg:]), S)
    strip(m, P(o - deep, mid), P(o, a), S, True); strip(m, P(o, nxt), P(o - deep, mid), S, True)
    edge = [(y, z - w(1)) for y, z in low] + [_pt(1, R[4] - .003)]; strip(m, P(o, edge), P(o, low + [_pt(1, R[4])]), S); strip(m, P(o - .22, edge), P(o, edge), S)      # lower rim of the band; it runs out above the inner side of the scroll's ridge, or its underside shows there as a black line
    q = [u for u in us if .75 <= u <= 1]; strip(m, P(o - .003, [_pt(u, r(u)) for u in q]), P(o - .003, [_side(u, ZC + .123) for u in q]), S)      # corner between band and scroll, half hidden by the leaf
    e = inn[2 + k:]; strip(m, P(o - deep * .7, [_pt(u, .024) for u in us[k - 1:]]), P(o, e), S, True)
    c = [(o, *out[-1]), (o, *inn[-1]), (o - deep * .7, *_pt(us[-1], .024)), (o - deep, *mid[-1])]; c.append((o, *inn[2 + k])); m.add(c, [f[::d] for f in ([0, 3, 2, 1], [4, 3, 2]) for d in (1, -1)], S)      # end of the ridge at the eye
    q = [_pt(u, 1) for u in np.arange(8) / 8]; ring = lambda s, p: [(p, YC + (y - YC) * s, ZC + (z - ZC) * s) for y, z in q][::-1]; m.add(ring(.038, o - deep) + ring(.019, o - .004) + [(o + .006, YC, ZC)], [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)] + [[8 + i, 8 + (i + 1) % 8, 16] for i in range(8)], S, True)
def _side(u, low=ZC + .128 - .014):
    """Outline of the scroll from the side; towards the middle it stops under the band."""
    y, z = _pt(u, np.interp(u, (0, .25, .5, .75, 1), (.212, .210, .200, .180, .212))); return y, min(z, low) if u > .75 else z
def _roll(m, levels, n, rim=False):
    """Side roll behind a scroll: levels = [(o, scale)...] from the front backwards. The part that touches a scroll needs as many corners as the scroll's outline, or dark slits show between them. rim: the first two levels have twice the corners."""
    sec = lambda n: [_side(u) for u in np.arange(n + 1) / n]; rows = [[(o, YC + (y - YC) * s, ZC + (z - ZC) * s + .08 * (1 - s)) for y, z in sec(2 * n if rim and i < 2 else n)] for i, (o, s) in enumerate(levels)]      # its upper side stays under the slab
    for a, b in zip(rows, rows[1:]): strip(m, a, b, S) if len(a) == len(b) else _wide(m, a, b, S)
def _leaf(m, o):
    """Three-lobed leaf that grows from the scroll over the round moulding: only the front half of every lobe, in steps under the smoothing angle."""
    ts = np.linspace(-1.4, 1.4, 5)
    for i in range(3):
        z = ZC + .115 - .062 * i; rows = [[(o + d + r * math.cos(t), YC - y, z - q + r * math.sin(t)) for t in ts] for d, y, q, r in ((-.030, .172, -.006, .024), (-.030, .212, .0, .035), (-.040, .256, .012, .035), (-.072, .294 - .012 * i, .030, .020))]
        for a, b in zip(rows, rows[1:]): strip(m, a, b, S)
HALF = [(.36, .85), (.27, .67), (.17, .54), (.08, .49), (.075, .575), (.045, .585), (.038, .48)]      # side roll from the front to its middle: a trumpet that narrows to half, then a double ring (339)
def capital(column):
    h = Mesh(); f = .46 if column else .33
    if column:
        half_ = [(f - .038, .85), (f - .038, .99)] + HALF; _face(h, f, 20); _roll(h, [(f, 1), (f - .04, .985)], 40); _roll(h, [(.04 - f, .985), (-f, 1)], 20); _roll(h, half_ + [(-.038, .48)], 20); _roll(h, [(-.01, .47)] + [(-o, s) for o, s in half_[::-1] if s != .54], 20); _leaf(h, f)      # each half has the corners of its own scroll; they meet in the neck
        b = Mesh(); _face(b, f, 10); h.v += [(-o, y, z) for o, y, z in b.v]; k = len(h.v) - len(b.v); h.f += [[k + i for i in q[::-1]] for q in b.f]; h.m += b.m; h.s += b.s; h.t += b.t      # the back is only seen from the steps
    else: _face(h, f, 18, start=.36); _roll(h, [(f, 1), (f - .04, .97), (.17, .70), (0, .52)], 18, True); _leaf(h, f + .042)
    for i, (o, y, z) in enumerate(h.v):
        k = 1 + .12 * min(1, max(0, (y - .25) / .15)); h.v[i] = (o, YC + (y - YC) * k, ZC + R[0] + (z - ZC - R[0]) * k)      # scrolls a little heavier (303), the band above them stays level
        if f - .04 < o < f - .012 and math.hypot(y - YC, z - ZC) < .26: h.t[i] = (.50, .46, .40)      # dirt in the turns
    m = Mesh(); m.join(h); m.join(h, mirror=True); d = .52 if column else .37; back = -d if column else 0
    for q in ((back, d - .05, .52, -.055, -.02), (back, d, .565, -.022, 0)): box(m, q[0], q[1], -q[2], q[2], q[3], q[4], S, .012, True)      # thin slab under the architrave
    ech = [(-.56, -.004), (-.405, -.001), (-.40, .018), (-.38, .026), (-.36, .018), (-.355, .004), (-.32, .032), (-.27, .070), (-.215, .092), (-.16, .094)]
    if column: lathe(m, [(.416 + d, z) for z, d in (ech[1], ech[3], ech[5], ech[7], ech[8], ech[9])], (0, 0, 0), S, 40); box(m, -.40, .40, -.42, .42, -.20, -.05, S, 0, True)
    else:      # round bar between the scrolls, under it a double moulding (303)
        run(m, [(.25, -.312), *[(.296 + .046 * math.cos(t), -.194 + .118 * math.sin(t)) for t in np.linspace(-1.45, 1.35, 7)], (.300, ZC + R[0] - .018), (.33, ZC + R[0] - .018)], -.40, .40, S); run(m, [(0, -.412), (.225, -.412), (.252, -.398), (.252, -.376), (.236, -.362), (.236, -.350), (.266, -.340), (.272, -.322), (.255, -.300), (0, -.300)], -.51, .51, S)
    return m

# ---------------------------------------------------------------- windows
def casement(h, foot, near=True):
    """White round-headed window: h from foot to springing, `foot` the height of its solid panel; near=False is the light one for the sides. Returns the joinery and its panes."""
    m, panes = Mesh(), []; b = lambda y0, y1, z0, z1, o1, c=0: box(m, -.30, o1, y0, y1, z0, z1, W, c * near); top = h - .30; zs = np.linspace(foot, top, 4)
    run(m, [(-.30, h - .24), (-.175, h - .24), (-.175, h - .17), (-.155, h - .15), (-.155, h - .09), (-.115, h - .045), (-.105, h - .04), (-.105, h - .005), (-.17, h + .06), (-.30, h + .06)][::1 if near else 3], -.66, .66, W, step=9)
    hoops(m, h, [(.66, -.17), (.63, -.17), (.62, -.20), (.585, -.20), (.57, -.25)] if near else [(.66, -.17), (.585, -.19), (.57, -.25)], W, (18 if foot < .5 else 12) if near else 10); b(-.56, .56, h + .05, h + .085, -.205); b(-.022, .022, 0, h - .24, -.172, .006)
    for s in (-1, 1):
        q = lambda y0, y1, *a: b(min(s * y0, s * y1), max(s * y0, s * y1), *a)
        q(.625, .66, 0, h - .24, -.17, .006); q(.585, .625, 0, h - .24, -.195); q(.02, .09, 0, h - .24, -.192, .006); q(.09, .585, 0, foot, -.195); q(.09, .585, top, h - .24, -.195)      # wood and panes measured in 325
        for z in zs[1:3]: q(.09, .585, z - .015, z + .015, -.222)
        y0, y1 = sorted((s * .125, s * .555)); near and nest(m, on(-.195), y0, y1, .09, foot - .11, [(0, 0), (.012, .014), (.03, .014), (.045, .004)], W)
        y0, y1 = sorted((s * .09, s * .585)); panes += [[(y0, p), (y1, p), (y1, r), (y0, r)] for p, r in zip(zs, zs[1:])]
    return m, panes + [half(.58, h, n=18 if near and foot < .5 else 12)]
def lunette(near=True):
    """Half-round attic window: centre post, inner half circle, one slanted bar a side."""
    m = Mesh(); r, q = 1.08, .43; hoops(m, 0, [(r, -.14), (r - .05, -.14), (r - .06, -.17), (r - .09, -.17), (r - .09, -.24)][::1 if near else 2], W, 18 if near else 12); hoops(m, 0, [(q + .02, -.24), (q + .02, -.19), (q - .02, -.19), (q - .02, -.24)][0 if near else 1:4 if near else 3], W, 10 if near else 8)
    box(m, -.3, -.165, -.055, .055, 0, r - .06, W, .006); box(m, -.3, -.15, -r + .05, r - .05, 0, .045, W, .006); c, d = math.cos(math.pi / 4), .016
    for s in (-1, 1): line = [(s * p * c - e * c, p * c + s * e * c) for p, e in ((q, -d), (q, d), (r - .06, d), (r - .06, -d))]; prism(m, line[::-1], -.24, -.19, W)
    flat = 1.02 / 1.08; m.v = [(o, y, z * flat) for o, y, z in m.v]      # the stone arch is a little lower than a half circle
    a = math.pi / 4; return m, [[(y, z * flat) for y, z in q] for q in [sector(0, *t) for t in ((q, .99, 0, a), (q, .99, a, 2 * a), (q, .99, 2 * a, 3 * a), (q, .99, 3 * a, 4 * a), (0, q, 0, 2 * a), (0, q, 2 * a, 4 * a))]]
def railing():
    """Railing between the jambs, dark iron (303): hand rail and foot rail are real, what is between them is the see-through picture skin.rail."""
    m = Mesh(); a, o, z0, z1 = .655, -.03, .085, .935; box(m, o - .014, o + .014, -a, a, .05, z0, I, 0, True); box(m, o - .024, o + .024, -a, a, z1, .98, I, .006, True)
    m.add(P(o, [(-a, z0), (a, z0), (a, z1), (-a, z1)]), [[0, 1, 2, 3]], 'rail', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); return m

# ---------------------------------------------------------------- doors
def _fan(m, h):
    """Black fanlight: heavy post, quarter rings with two rays a side. Returns its panes."""
    hoops(m, h, [(.79, -.24), (.735, -.24), (.715, -.27), (.665, -.27), (.655, -.33)], D, 16); box(m, -.4, -.235, -.045, .045, h, h + .76, D, .008); box(m, -.4, -.25, -.74, .74, h + .02, h + .10, D, .008); hoops(m, h + .09, [(.205, -.33), (.205, -.28), (.175, -.28), (.175, -.33)], D, 10)
    for t in (30, 62, 118, 150): c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); tube(m, [(-.30, .19 * c, h + .09 + .19 * s), (-.30, .67 * c, h + .02 + .67 * s)], .011, D, 4)
    return [sector(h, 0, .68, .13, math.pi / 2, 6), sector(h, 0, .68, math.pi / 2, math.pi - .13, 6)]
def _shield(m, o, y, z):
    """Coat of arms with its crown, .25 x .45 (303): moulded rim, seven castles, in the middle the small shield, open crown of five bows."""
    from mesh import inset
    def rings(line, levels):
        v = [(o + h, y + p, z + q) for d, h in levels for p, q in inset(line, d)]; n = len(line); m.add(v, [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in range(len(levels) - 1) for i in range(n)] + [list(range(len(v) - n, len(v)))], D)
    round_ = lambda line, n=2: [tuple(q) for q in curve([p for p in line for _ in range(1 + (p[1] > .1 * abs(p[0]) / .123))], n, True)]      # its two upper corners stay corners
    half = [(.050, -.198), (.096, -.178), (.120, -.140), (.125, -.05), (.123, .118)]; whole = lambda h, k=1., dz=0.: [(0, -.212 * k + dz)] + [(p * k, q * k + dz) for p, q in h] + [(-p * k, q * k + dz) for p, q in h[::-1]]
    rings(round_(whole(half)), [(0, 0), (0, .020), (.006, .027), (.013, .027), (.019, .014)]); rings(whole([(.04, -.18), (.10, -.12), (.104, .10)], .52, -.018), [(0, .012), (0, .024), (.007, .027), (.012, .021)])
    for p, q in ((-.082, .085), (0, .088), (.082, .085), (-.082, -.025), (.082, -.025), (-.062, -.128), (.062, -.128)): m.add([(o + .034, y + p, z + q)] + [(o + .012, y + p + .018 * a, z + q + .019 * b) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [[0, 1 + i, 1 + (i + 1) % 4] for i in range(4)], D)
    box(m, o, o + .034, y - .100, y + .100, z + .140, z + .162, D, .006)      # crown
    for e in (-1, 1): c = curve([(.084, .158, .012), (.122, .186, .013), (.112, .220, .013), (.060, .236, .012), (.0, .214, .009)], 2); tube(m, [(o + .014, y + e * p, z + q) for p, q, _ in c], list(c[:, 2]), D, 4)
    tube(m, [(o + .030, y, z + .158), (o + .044, y, z + .190), (o + .024, y, z + .222)], [.011, .012, .010], D, 4)
    ball(m, (o + .020, y, z + .236), .013, D, 5, 4)
def door(h, zs):
    """Black panelled door: h from its foot to the springing, zs = foot and top of the three panels a leaf. Returns the joinery and the panes of the fanlight."""
    m = Mesh(); o = -.30; run(m, [(-.4, h - .21), (-.28, h - .21), (-.27, h - .17), (-.225, h - .15), (-.225, h - .07), (-.20, h - .045), (-.20, h - .005), (-.235, h + .03), (-.4, h + .03)], -.79, .79, D, step=9); panes = _fan(m, h)
    for s in (-1, 1):
        y0, y1 = sorted((s * .16, s * .60)); a, b = sorted((s * .008, s * .745)); leaf = Mesh(); wall(leaf, a, b, 0, h - .2, [(y0, y1, *z) for z in zs], D, 9); m.join(leaf, (o, 0, 0)); box(m, -.4, -.27, *sorted((s * .745, s * .79)), 0, h - .2, D, .008)
        for z in zs: nest(m, on(o), y0, y1, *z, [(0, 0), (.008, .018), (.030, .018), (.052, -.012), (.085, -.018), (.115, -.004)], D)
        box(m, o, o + .014, a, b, 0, zs[0][0] - .17, D, .006); c = s * .38
        for z0, z1 in (zs[0], zs[2]):
            z = (z0 + z1) / 2; tube(m, [(o + .012, c + .056 * math.cos(t), z + .056 * math.sin(t)) for t in np.linspace(0, math.tau, 8)], .015, D, 3, up=(1, 0, 0))
            for e in (-1, 1): box(m, o - .004, o + .012, c + e * .055 - .014, c + e * .055 + .014, z + .05, z + .068, D)
        _shield(m, o - .004, c, sum(zs[1]) / 2 - .06); prism(m, [(s * .085 + p, zs[1][0] - .14 + q) for p, q in ((0, -.05), (.024, 0), (0, .05), (-.024, 0))], o, o + .012, D, .005)
    return m, panes
def glass_door(h, foot):
    """White glazed inner door far back in the arch, the black leaves folded open against the jambs, black fanlight above. z = 0 at its foot."""
    m = Mesh(); panes = _fan(m, h); run(m, [(-.4, h - .10), (-.225, h - .10), (-.2, h - .045), (-.2, h - .005), (-.235, h + .03), (-.4, h + .03)], -.79, .79, D, step=9); o, t = -.62, h - .19
    b = lambda y0, y1, z0, z1, o1, c=.006: box(m, o - .06, o1, y0, y1, z0, z1, W, c); b(-.79, .79, t - .10, t, o + .05); m.add([(o + .05, -.79, t), (o + .05, .79, t), (-.4, .79, t), (-.4, -.79, t)], [[0, 1, 2, 3]], D); gz = np.linspace(.22, t - .22, 6); glass = []
    m.add([(-.4, y, z) for y in (-.79, .79) for z in (h - .10, h + .79)], [[0, 2, 3, 1]], D)      # nothing shows between fanlight and inner door
    for s in (-1, 1):
        q = lambda y0, y1, *a: b(min(s * y0, s * y1), max(s * y0, s * y1), *a); q(.72, .79, 0, t - .1, o + .04); q(.62, .715, 0, t - .1, o); q(.008, .11, 0, t - .1, o); q(.11, .62, 0, gz[0], o); q(.11, .62, gz[5], t - .1, o)
        q(.352, .378, gz[0], gz[5], o - .02, 0); [q(.11, .62, z - .013, z + .013, o - .022, 0) for z in gz[1:5]]
        for u, v in ((.11, .352), (.378, .62)): y0, y1 = sorted((s * u, s * v)); glass += [[(y0, c), (y1, c), (y1, d), (y0, d)] for c, d in zip(gz, gz[1:])]
        box(m, o, o + .012, *sorted((s * .045, s * .08)), 1.0, 1.24, 'lead', .004); tube(m, [(o + .012, s * .062, 1.17), (o + .05, s * .062, 1.17), (o + .05, s * .15, 1.17)], .009, 'lead', 5)
        y0, y1 = sorted((s * .735, s * .79)); box(m, o + .06, -.27, y0, y1, 0, t, D, .008)      # open black leaf, seen edge on, with its panels
        f = (lambda u, v, h_: (u, .735 - h_, v)) if s > 0 else (lambda u, v, h_: (-u, h_ - .735, v))
        for z0, z1 in ((.32, .74), (.93, 1.9), (2.07, 2.42)): nest(m, f, *((o + .1, -.31) if s > 0 else (.31, -o - .1)), z0, z1, [(0, 0), (.008, .014), (.03, .014), (.05, .002)], D)
    return m, panes, glass

# ---------------------------------------------------------------- ceiling and small things
def coffers(w, l):
    """One bay of the portico ceiling, w wide (y) and l deep (o, from 0): stepped rim, 2 x 4 square coffers, in each a round hollow with a carved flower (339). z = 0 at the field."""
    m = Mesh(); f = under(0); nest(m, f, -w / 2, w / 2, 0, l, [(0, .30), (0, .20), (.035, .20), (.05, .16), (.05, .10), (.09, .09), (.12, .045), (.12, .02), (.14, .02), (.14, 0)], S, False)
    e = .14; u, v = (w - 2 * e) / 2, (l - 2 * e) / 4; rib = .055; n = 16; cs = [(math.cos(t), math.sin(t)) for t in np.arange(n) * math.tau / n + math.tau * 5 / 8]; flower = relief('coffer'); flower.v = [(o, y * .92, z * .92) for o, y, z in flower.v]
    for i in range(2):
        for j in range(4):
            y, o = (i - .5) * u, e + (j + .5) * v; a, b = u / 2, v / 2; nest(m, f, y - a, y + a, o - b, o + b, [(0, 0), (.034, 0), (.038, -.012), (rib, -.012), (rib + .008, -.045), (rib + .075, -.05), (rib + .083, -.085)], S, False)      # bars with a thin raised middle
            d = rib + .083; k = [(-a + d, -b + d), (a - d, -b + d), (a - d, b - d), (-a + d, b - d)]; R0 = min(a, b) - d - .06; ring = lambda r, h: [f(y + r * c, o + r * s, h) for c, s in cs]
            m.add([f(y + p, o + q, -.085) for p, q in k] + ring(R0, -.085), [[s, (s + 1) % 4] + [4 + (4 * (s + 1) - t) % n for t in range(5)] for s in range(4)], S)
            m.add(ring(R0, -.085) + ring(R0 * .98, -.165), [[t, (t + 1) % n, n + (t + 1) % n, n + t] for t in range(n)] + [[n + t for t in range(n)]], S); down(m, flower, o, y, .165)
    knob = Mesh(); knob.add([(.038, 0, 0)] + [(0, .043 * math.sin(t), .043 * math.cos(t)) for t in np.arange(6) * math.tau / 6], [[0, 1 + (j + 1) % 6, 1 + j] for j in range(6)], S)
    for y in (-u, 0, u):
        for j in range(5): down(m, knob, e + j * v, y, 0)      # buttons on the crossings
    return m
def poster_case(i):
    """Framed poster case, .97 x 1.58, with sheet i of skin.poster behind its glass."""
    m = Mesh(); nest(m, on(0), -.485, .485, 0, 1.58, [(0, 0), (0, .075), (.012, .085), (.05, .085), (.058, .06)], 'steel', False); m.add(P(.06, [(-.427, .058), (.427, .058), (.427, 1.522), (-.427, 1.522)]), [[0, 1, 2, 3]], 'poster', uv=[(i / 2, 0), (i / 2 + .5, 0), (i / 2 + .5, 1), (i / 2, 1)]); return m
