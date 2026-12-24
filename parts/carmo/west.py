# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West half of the ruin: front with the portal, nave arcades, aisle walls, floors, churchyard, flying buttress. Same frame and measures as east.py."""
from kit import *
from east import STONE, WARM, GREY, DARK, CREAM, CLAY, LEAD, STAINS, LEAN, soft, string, buttress, pier, free
PLASTER, PALE, RED = L((1.08, 1.05, 1.0), (.93, .87, .78)), (.95, .89, .80), L((1, 1, 1), (.17, .045, .035))
PIERS = (11.6, 20.8, 30.0, 39.2); BAYS = (15.95, 25.2, 34.45, 43.65); FLOOR = 27.85
rag = lambda a, b, amp, step, seed: ragged([a, b], amp, step, seed=seed)

def orders(n, depth, wide):
    """Stepped jamb of n rolls and hollows, thick and thin by turns, from the wall face inwards; the centre of roll i is point 7 i + 3."""
    k = np.array([1.6, .9, 1.1, .6, .95, .6, 1.05, .6, .95, .6, .9, .6][:n]); k = np.cumsum(np.r_[0, k]) / k.sum(); q = []
    for i in range(n):
        a, b = depth * (k[i + 1] - k[i]), wide * (k[i + 1] - k[i]); o, g = -depth * k[i], wide * (1 - k[i]); q += [(o, g), (o + .02, g - .16 * b), (o - .02 * a, g - .36 * b), (o - .20 * a, g - .48 * b), (o - .46 * a, g - .30 * b), (o - .52 * a, g - .70 * b), (o - .72 * a, g - .90 * b)]
    return q + [(-depth, 0), (-depth - .15, 0)]
def front(m):
    N = 9.3; Y = lambda v: N - v; F, F0 = -.6, .7                       # y runs south along the front; the middle block stands 1.3 m forward
    # side fronts with their gables and big empty windows
    for v0, v1, top, wc, sd in ((9.3, 2.7, [(9.3, 44.3), (5.9, 48.45), (2.7, 44.4)], 5.25, 51), (-8.5, -15.06, [(-8.5, 44.4), (-11.8, 48.55), (-15.06, 44.15)], -11.25, 52)):
        s = Mesh(); q = [(v0 - v, z) for v, z in top]; ln = v0 - v1; y = v0 - wc; hole = [(y - 1.02, 37.75), (y + 1.02, 37.75), (y + 1.02, 41.9)] + arc(y - 1.02, y + 1.02, 41.9, .32, L(6, 2))[-2:0:-1] + [(y - 1.02, 41.9)]
        low = [(0, 29.3), (ln, 29.3), (ln, 42.9), (0, 42.9)]; pane(s, low, [hole], 0, 'ashlar', PALE); pane(s, [(0, 42.9), (ln, 42.9), *q[::-1]], [], 0, 'rubble', WARM); slab(s, [(0, 29.3), (ln, 29.3), *q[::-1]], [hole], -1.7, -.01, 'rubble', GREY)
        for a, b, c, d in ((y - 1.36, y - 1.0, 37.7, 42.65), (y + 1.0, y + 1.36, 37.7, 42.65), (y - 1.36, y + 1.36, 42.27, 42.66), (y - 1.55, y + 1.55, 37.35, 37.72)): box(s, -.35, .10 if c < 42 and d > 38 else .16, a, b, c, d, 'dressed', .02, True)
        for (a, za), (b, zb) in zip(q, q[1:]): sweep(s, [(b, zb), (a, za)], [(-.05, -.5), (.09, -.5), (.09, .10), (-.05, .06)], 'worn', GREY)
        ya, za = q[1]; box(s, -.30, -.06, ya - .09, ya + .09, za + .1, za + 1.05, 'dressed', .03, True); box(s, -.30, -.06, ya - .36, ya + .36, za + .55, za + .73, 'dressed', .03, True)
        stand(m, s, (F0, v0), (F0, v1))
    s = Mesh()                                                       # south corner: battered foot, east return of the wall end
    for i, (o, z) in enumerate(((.42, 30.55), (.30, 31.0), (.18, 31.45))): box(s, -.5, o, 0, 6.6 + o, 29.3, z, 'ashlar', .03, True, PALE)
    stand(m, s, (F0, -8.5), (F0, -15.06)); s = Mesh(); slab(s, [(0, 28.), (9.3, 28.), *rag((9.3, 36.3), (3., 36.6), .2, .6, 53), *rag((2.9, 43.6), (0, 44.2), .2, .5, 54)], (), -1.2, 0, 'ashlar', PALE); stand(m, s, (F0, -15.06), (F0 + 9.3, -15.06))
    # middle block
    a, b = 2.9, -8.7; ln = a - b; c = ln / 2; s = Mesh(); P = orders(L(12, 7), 2.15, 2.40)
    h = opening(s, c, 3.75, 30.05, 33.75, 36.55, P, 'crust', fill=None, sill=0, n=L(12, 5), tint=L((1., 1., 1.), (.85, .72, .55)), shade=[.8] if FAR else [np.array(t) * x for t in ((1.0, 1.08, 1.26), (.94, 1.0, 1.14), *[(q, q, q) for q in (1.08, .98, 1.04, .88, .96, .80, .85, .72, .72, .60)]) for x in (1, 1.05, .9, .35, .22, .7, .55)] + [np.ones(3) * .5]); pane(s, [(0, 29.3), (ln, 29.3), (ln, 43.35), (0, 43.35)], [h], 0, 'ashlar', (.76, .75, .73))
    for y in (0, ln): s.add([(0, y, 29.3), (-1.6, y, 29.3), (-1.6, y, 43.35), (0, y, 43.35)], [[0, 1, 2, 3][::1 if not y else -1]], 'ashlar', tint=PALE)
    door(s, c, 3.75, 30.05, 33.75, 36.55, P[-1][0]); portal_trim(s, c, P)
    run(s, [(0, 43.25), (.10, 43.32), (.22, 43.44), (.22, 43.52), (-.62, 43.72)], -.08, ln + .08, 'worn', GREY, 1e9)
    # wall above, with the lower half of the round window
    k = lambda v: a - v; r = 3.32; cz, cy = 47.72, k(-3.0); dip = [(cy + r * math.cos(t), cz + r * math.sin(t)) for t in np.linspace(math.pi + .10, math.tau - .06, L(18, 8))]
    top = [(.08, 43.5), (11.5, 43.5), (11.5, 47.25), (10.95, 47.78), *rag((10.6, 47.72), (dip[-1][0] + .2, 47.25), .10, .5, 55), *dip[::-1], *rag((dip[0][0] - .2, 47.62), (.55, 47.68), .03, .7, 56), (.08, 47.25)]; t = Mesh(); slab(t, top, (), -1.6, -.6, 'ashlar', (.74, .73, .70))          # broad shoulders beside the broken rose (photo 210)
    for g, o in ((0, -.6), (.32, -.62)): sweep(t, dip, [(-.02, o - .28), (.22, o - .28), (.22, o + .10), (.10, o + .10), (-.02, o - .04)] if not g else [(.25, o), (.52, o), (.48, o + .13), (.30, o + .13)], 'worn', GREY)
    s.join(t)
    for v, w in ((2.25, 1.5), (-8.08, 1.55)):
        q = Mesh(); SOOTY.append((F - .6, v, 38.9, 2.2, 2.4, 4.6, .42)); run(q, [(0, 29.3), (.72, 29.3), (.66, 31.), (.58, 38.45), (0, 38.8)], -w / 2, w / 2, 'ashlar', (.60, .59, .56), 1e9); box(q, .3, .70, -.52, .52, 32.5, 33.1, 'dressed', .02, tint=(1.1, 1.08, 1.04)); s.join(q, (0, k(v), 0))
    stand(m, s, (F, a), (F, b))
    for v, z, rv, rz, t_ in ((.9, 40.8, 2.2, 3.2, .66), (-5.6, 39.6, 2.6, 3.8, .70), (-2.9, 44.5, 3.5, 2.2, .72), (-7.6, 34.5, 1.6, 3.5, .74), (1.9, 33.5, 1.4, 2.6, .76), (-11.6, 46., 2.8, 2.4, .72), (5.9, 46., 2.6, 2.3, .74)): SOOTY.append((F0 - .6, v, z, 2.4, rv, rz, t_))
    s = Mesh(); box(s, 0, .07, 1.1, 4.3, 33.5, 36.1, 'iron', .01, True); box(s, .05, .08, 1.2, 2.75, 33.65, 35.95, 'rubble', 0, True, (.42, .40, .38)); [box(s, .05, .085, 2.92, 2.92 + q, z, z + .045, 'white', 0, True, (.55, .55, .55)) for z, q in zip(np.arange(35.75, 33.7, -.14), (1.2, 1.0, .0, 1.1, .7, .9, .0, 1.2, .8, 1.0, .0, .6, 1.1, .9, .5)) if q]; stand(m, s, (F0, -8.5), (F0, -15.06))          # the museum's banner (photo 210)
    if not FAR:
        s = Mesh(); y = 9.3 - 5.25; box(s, -.02, .025, y - .9, y + .7, 42.75, 43.25, 'rubble', 0, True, (.85, .50, .38)); stand(m, s, (F0, 9.3), (F0, 2.7))          # brick patch over the north window
        s = Mesh()
        for v in (2.3, -8.1): box(s, .68, 1.05, a - v - .03, a - v + .03, 36.35, 36.41, 'iron', 0); box(s, .93, 1.17, a - v - .12, a - v + .12, 35.95, 36.33, 'iron', .03)          # lamps on the buttresses
        stand(m, s, (F, a), (F, b))
        r_ = np.random.default_rng(210)
        for t in (math.pi + .25, math.pi + .35, math.tau - .45, math.tau - .3, math.tau - .22):          # plants that have taken root along the broken round window
            for i in range(14): q_ = t + r_.uniform(-.06, .06); leaf(m, F + .55 + r_.uniform(0, .3), -3.0 - (r - .15) * math.cos(q_), cz + r * math.sin(q_) + r_.uniform(-.05, .3), r_.uniform(0, math.tau), .45, 'grass', (.5, .6, .35))
    for v0, h in ((4.7, ((3., 47.5), (2.2, 47.45), (.3, 46.15), (0, 46.1))), (-7.3, ((3., 46.1), (2.7, 46.15), (.8, 47.55), (0, 47.6)))):        # solid wall that slopes from the shoulders to the gables
        s = Mesh(); slab(s, [(0, 43.), (3., 43.), *h], (), -1.0, -.02, 'rubble', WARM); sweep(s, h, [(-.05, -.5), (.09, -.5), (.09, -.03), (-.05, -.03)], 'worn', GREY); stand(m, s, (F0, v0), (F0, v0 - 3.))
    for v in np.arange(2.3, -8.2, -.45):                              # rain has run down from the ledge for five hundred years
        w = RND.uniform(1.6, 3.2); q = v + RND.uniform(-.3, .3); STAINS.append(((F, a), (F, b), min(max(k(q), w / 2 + .1), ln - w / 2 - .1), 43.25, w, min(RND.uniform(5., 11.), 43.2 - np.interp(max(0, abs(q + 2.9) - w / 2), [0, 1.5, 3, 4.3, 4.6], [42.6 if abs(q + 2.9) < 1.3 else 40.4, 39.6, 37.7, 34.5, 31.]))))      # none hangs over the arch
    for v0, v1, zt in ((9.3, 2.9, 43.6), (-8.7, -15.0, 43.6)):
        for k in (-1.4, 1.4): soft((F0, v0), (F0, v1), (4.05 if v0 > 0 else 2.55) + k, 37.36, RND.uniform(.5, .9), RND.uniform(2., 4.5))          # below the ends of the window sills; higher up only a broad grey wash
        SOOTY.append((F0, (v0 + v1) / 2 + 2.6, 41.5, 2., 1.3, 3.2, .74)); SOOTY.append((F0, (v0 + v1) / 2 - 2.6, 40.6, 2., 1.2, 3.6, .78))
    inside(m)
def door(s, c, w, z0, zs, za, o):
    """Two oxblood leaves (photo 210): framed panels above, two ways in below that stand open on a dim ticket lobby."""
    t = L((.78, .74, .74), (.17, .045, .035)); H = [[(y0, z0 + .03), (y1, z0 + .03), (y1, 32.5), (y0, 32.5)] for y0, y1 in ((c - 1.57, c - .19), (c + .19, c + 1.57))]
    pane(s, ogive(c, w, z0, zs, za, L(12, 5)), H, o, 'door', t)
    if FAR: pane(s, [(c - 1.9, z0 - .1), (c + 1.9, z0 - .1), (c + 1.9, 32.8), (c - 1.9, 32.8)], [], o - .42, 'lead', (.02, .02, .02))
    else: lobby(s, c, z0, o)
    for h in H: s.add([(o, *q) for q in h] + [(o - .16, *q) for q in h], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i][::-1] for i in range(4)], 'door', tint=t); FAR and box(s, o - .41, o - .34, h[0][0], h[1][0], z0, z0 + 1.05, 'door', 0, tint=t)
    box(s, o - .5, o, c - w / 2, c + w / 2, z0 - .2, z0 + .03, 'dressed', 0, tint=GREY); box(s, o, o + .09, c - w / 2, c + w / 2, 33.60, 33.86, 'door', .02, tint=t); box(s, o, o + .07, c - .17, c + .17, z0, za - .25, 'door', .02, tint=t); box(s, o, o + .05, c - w / 2, c + w / 2, 32.52, 32.70, 'door', .015, tint=t)
    if FAR: return
    for k in (-1, 1):
        for a, b, z, q in ((.28, .86, 32.80, .70), (.94, 1.52, 32.80, .70)): panel(s, o + .01, *sorted((c + k * a, c + k * b)), z, z + q, tint=t)
        A = [(y, z) for y, z in arch(0, w, zs, za, 12, -.16) if y >= 0]; at = lambda z: np.interp(z, [q[1] for q in A], [q[0] for q in A]); top = lambda y: np.interp(-y, [-q[0] for q in A], [q[1] for q in A])          # the upper ones follow the arch
        for q in ([(.28, 34.0), (.88, 34.0), (.88, 34.72), (.28, 34.72)], [(.96, 34.0), (at(34.0), 34.0), (at(34.36), 34.36), (at(34.72), 34.72), (.96, 34.72)], [(.28, 34.82), (.88, 34.82), (.88, top(.88)), (.58, top(.58)), (.28, top(.28))], [(.96, 34.82), (at(34.82), 34.82), (at(35.1), 35.1), (.96, top(.96))]): panel_poly(s, o + .01, [(c + k * y, z) for y, z in q], tint=t)
        box(s, o, o + .06, *sorted((c + k * 1.62, c + k * w / 2)), z0, 33.6, 'door', .015); studs(s, o + .06, [(c + k * 1.74, z) for z in np.arange(30.2, 33.5, .30)]); studs(s, o + .07, [(c + k * .11, z) for z in np.arange(30.2, 36.0, .30)]); studs(s, o + .09, [(c + k * y, 33.73) for y in np.arange(.3, 1.8, .24)]); studs(s, o + .05, [(c + k * y, 32.61) for y in np.arange(.3, 1.6, .24)])
def lobby(s, c, z0, o):
    """The way in (photo 210): leaves folded in, notice boards, a dim passage through the wall to the inner door, where the stairs go down into the nave."""
    b = -2.95; D = (.045, .038, .033)          # dim: the low sun reaches into this passage and not into the real one
    assert o - b > .45, o
    box(s, b, o - .02, c - 1.9, c + 1.9, 32.56, 32.70, 'lime', 0, tint=D)          # ceiling
    box(s, b, o - .45, c - 1.9, c + 1.9, z0 - .2, z0 + .02, 'worn', 0, tint=GREY)  # floor, up to the sill
    for k in (-1, 1):
        box(s, b, o - .02, *sorted((c + k * 1.75, c + k * 1.95)), z0, 32.6, 'lime', 0, tint=D); box(s, b + .06, o - .17, *sorted((c + k * 1.56, c + k * 1.62)), z0 + .05, 32.5, 'door', .01, tint=(.5, .46, .46))
    for y, x0, x1, z, q, t in ((-1.75, -2.5, -2.0, 31.4, 32.3, (.17, .16, .14)), (1.73, -2.6, -2.2, 31.5, 32.1, (.03, .03, .05))): box(s, x0, x1, c + y, c + y + .02, z, q, 'lime', 0, tint=t)          # notices on the side walls
def portal_trim(s, c, P):
    """Bases, shafts and leafy capitals of the seven orders, the ogee over the arch with its finial."""
    a, b = np.array(P[14] if not FAR else (-.53, 1.8)), np.array((-2.15, 0.)); ln = math.dist(a, b); e = (a - b) / ln; n = np.array((e[1], -e[0]))          # straight slanted side, from the door outwards (photo 210)
    def side(pts, sg):
        q = [b + e * t + n * d for t, d in pts]; q = [(o, c + sg * (3.75 / 2 + g)) for o, g in q]; return q if sg > 0 else q[::-1]
    mid = [ln * (i + .5) / 6 for i in range(6)]; r = np.random.default_rng(88); line = [(-.05, .10), (ln + .03, .10)]
    for sg in (-1, 1):
        skirt(s, side(line, sg), [(0, 29.9), (0, 33.2)], 'crust', (.62, .58, .52)); skirt(s, side([(-.05, .10), (ln + .14, .10)], sg), [(-.1, 33.68), (.20, 33.70), (.23, 33.73), (.23, 33.79), (.17, 33.81), (.17, 33.84), (.27, 33.87), (.27, 33.94), (-.35, 34.0)], 'worn', (.78, .71, .58))          # cornice
        if not FAR:
            for t in np.arange(.07, ln + .1, .14): o, y = side([(t, .36)], sg)[0]; lathe(s, [(.062, 0), (0, .13)], (o, y, 33.71), 'worn', 4, (.70, .63, .50))          # its zigzag
        skirt(s, side(line, sg), [(0, 33.17), (.03, 33.2), (.02, 33.5), (.08, 33.69)], 'crust', (.40, .34, .26))          # the shadowed stone behind the capitals
        if FAR: continue
        zig = [q for t in mid for q in ((t - .17, .15), (t - .09, .27), (t + .09, .27), (t + .17, .15))]
        skirt(s, side(zig, sg), [(.24, 29.9), (.24, 30.17), (.28, 30.20), (.28, 30.27), (.17, 30.33), (.15, 30.44), (.19, 30.48), (.19, 30.55), (.07, 30.62), (.06, 30.70), (.09, 30.73), (.09, 30.77), (-.2, 30.80)], 'worn', (.80, .73, .63))          # wavy plinth courses
        for i, t in enumerate(mid):
            for t_, d, q, B in ((t, .18, .105, .165), (t + ln / 12, .13, .06, .10)):
                if t_ > ln: continue
                o, y = side([(t_, d)], sg)[0]; w = .93 + .09 * r.random(); tint = (w * .96, w * .90, w * .79)
                loft(s, o, y, [(B, 0), (B, .30), (B * .9, .34), (q + .035, .37), (q + .05, .41), (q + .01, .46)], 30.76, mat='worn', tint=(.84, .77, .66)); tube(s, [(o, y, 31.2), (o, y, 33.2)], q, 'worn', 10, tint=tint)
                lathe(s, [(q + .02, 0), (q + .035, .04), (q * .9, .07), (q + .01, .16), (q + .075, .36), (q + .095, .40)], (o, y, 33.17), 'worn', 8, (.80, .72, .57)); box(s, o - q - .11, o + q + .11, y - q - .10, y + q + .10, 33.57, 33.66, 'worn', .008, tint=(.74, .67, .54))
                s.join(carving.portal_leaves(q, 0 if q > .1 else 1, -41.9 * sg), (o, y, 33.17))
                if t_ > t: ball(s, (o + q * .6, y, 33.02), (.07, .065, .085), 'worn', 8, 6, (.66, .58, .45))
    SOOTY.append((-1.9, -2.9, 36.2, 1.6, 1.9, 1.5, .34))          # the top of the arch is nearly black
    A = arch(c, 3.75, 33.75, 36.55, L(14, 6), 2.45); sec = [(0, 0), (.38, 0), (.36, .10), (.26, .13), (.22, .24), (.10, .24), (.05, .14)] if not FAR else [(0, 0), (.38, 0), (.22, .24), (.05, .14)]; sweep(s, [(A[0][0], 30.1)] + A + [(A[-1][0], 30.1)], sec, 'worn', WARM)
    k = next(i for i, p in enumerate(A) if p[0] - c < 2.35); k += 1; p0 = np.array(A[k]); T = p0 - A[k - 1]; T = T / np.hypot(*T); p1 = p0 + T * (p0[0] - c - .40) / -T[0]; p2 = np.array((c + .10, 42.05)); B = [tuple(q) for q in A[max(0, k - 3):k]] + [tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2) for t in np.linspace(0, 1, L(12, 5))]
    for q in (B, [(2 * c - y, z) for y, z in B][::-1]): sweep(s, q, [(-.02, 0), (.30, 0), (.29, .10), (.20, .20), (.14, .12), (.08, .20), (0, .12)], 'worn', WARM)
    box(s, 0, .34, c - .30, c + .30, 42.0, 42.22, 'dressed', .04, tint=WARM); s.join(carving.finial(L(0, 2)), (.17, c, 42.22))
def inside(m):
    """Back of the front: rough courses black with rain, the raised door and the steps down into the nave."""
    s = Mesh(); a, b = -8.2, 2.4; ln = b - a; c = -2.9 - a; hole = [(c - 1.95, 30.1), (c + 1.95, 30.1), (c + 1.95, 34.3)] + arc(c - 1.95, c + 1.95, 34.3, .75, L(8, 3))[-2:0:-1] + [(c - 1.95, 34.3)]
    pane(s, [(0, 27.8), (ln, 27.8), (ln, 43.7), (0, 43.7)], [hole], 0, 'ashlar', GREY); s.add([(0, *q) for q in hole] + [(-.12, *q) for q in hole], [[i, (i + 1) % len(hole), len(hole) + (i + 1) % len(hole), len(hole) + i][::-1] for i in range(len(hole))], 'dressed'); pane(s, [(c - 1.95, 32.56), (c + 1.95, 32.56), *hole[2:]], [], -.12, 'door', RED)
    box(s, -.12, -.04, c - .08, c + .08, 32.56, 35.0, 'door', .01, tint=RED); [box(s, -.55, 0, *sorted((c + k * 1.89, c + k * 1.95)), 30.1, 32.5, 'door', .01, tint=RED) for k in (-1, 1)]; [panel(s, -.12, c + y, c + y + .54, z, z + .62) for y in (-1.80, -1.21, -.65, .11, .67, 1.26) for z in np.arange(30.3, 34.2, .68) if not FAR and z > 32.6]; stand(m, s, (2.35, a), (2.35, b)); STAINS.extend(((2.35, a), (2.35, b), c + y, 43.4, w, h) for y, w, h in ((0, 2.4, 8.0), (-2.6, 1.6, 6), (2.7, 1.8, 6.5), (-4.4, 1.2, 5), (4.3, 1.3, 7)))
    s = Mesh(); box(s, 0, 1.54, c - 3.2, c + 3.2, 27.7, 30.08, 'dressed', .005); stair(s, c - 3.2, c + 3.2, 5.3, FLOOR, 1.5, 30.08, tint=GREY); stand(m, s, (2.35, a), (2.35, b))
    # low rooms over the first bay of both aisles
    for v0, v1, sg in ((7.7, 2.75, 1), (-8.25, -13.9, -1)):
        s = Mesh(); ln = v0 - v1; q = [[(y - .4, z), (y + .4, z), (y + .4, z + 1.1), (y - .4, z + 1.1)] for y in (ln * .5,) for z in (29.4, 33.2)]; slab(s, [(0, 27.8), (ln, 27.8), *rag((ln, 36.1), (0, 36.1), .1, .6, 60 + sg)], q, -.6, 0, 'rubble', WARM); [pane(s, h, [], -.3, 'glass') for h in q]; stand(m, s, (10.2, v1), (10.2, v0)); plate(m, [(2.3, v0), (2.3, v1), (10.0, v1), (10.0, v0)], 36.0, 'lead', LEAD)
    for v, sg in ((2.75, -1), (-8.25, 1)): s = Mesh(); slab(s, [(0, 27.8), (7.9, 27.8), (7.9, 36.1), (0, 36.1)], (), -.6, 0, 'rubble', WARM); stand(m, s, *(((2.3, v), (10.2, v)) if sg < 0 else ((10.2, v), (2.3, v))))

RIB = [(0, .15), (.05, .18), (.03, .25), (.11, .33), (.08, .41), (.17, .46), (.27, .48), (.25, .56), (.34, .64), (.46, .64), (.52, .56)]          # half of the arch moulding: (away from the opening, sideways)
def arcade(m, v, sg, sd):
    """Row of five arches on bundled piers; sg: side of the nave (+1 = nave lies north)."""
    U = [2.3, *PIERS, 48.5]; s = Mesh(); a, b = (48.5, 2.3) if sg > 0 else (2.3, 48.5); y = lambda u: abs(u - a); ln = 46.2; low = [(0, 38.1)]; arcs = []
    for u0, u1 in sorted((sorted((y(p), y(q))) for p, q in zip(U, U[1:]))): c = (u0 + u1) / 2; w = u1 - u0 - 1.5; q = arch(c, w, 38.25, 43.85, L(12, 6), .44); arcs.append((c, w)); low += q[::-1]
    low = [low[0], *[p for p in low[1:]], (ln, 38.1)]; top = ragged([(ln, 45.7), (ln * .62, 45.9), (ln * .3, 45.65), (0, 45.8)], .10, .7, seed=sd); slab(s, low + top, (), -.5, .5, 'rubble', WARM)
    for c, w in arcs:
        q = arch(c, w, 38.25, 43.85, L(12, 6)); sweep(s, [(q[0][0], 38.1)] + q + [(q[-1][0], 38.1)], [(r_, -o_) for r_, o_ in RIB] + [(r_, o_) for r_, o_ in RIB[::-1]] if not FAR else [(0, -.25), (.3, -.62), (.52, -.62), (.52, .62), (.3, .62), (0, .25)], 'soot', (1.05, 1.02, .97), smooth=True)
    stand(m, s, (a, v), (b, v)); r = np.random.default_rng(sd)
    for u in np.arange(3.2, 47.6, .85):                              # long runs over the piers, short ones over the arches
        near_ = min(abs(u - q) for q in U); w = r.uniform(.8, 1.7); e = min(max(u + r.uniform(-.3, .3), w / 2 + 2.4), 48.4 - w / 2)
        for side in (.505, -.505): STAINS.append((((2.3, v - side), (48.5, v - side)) if side > 0 else ((48.5, v - side), (2.3, v - side))) + ((e - 2.3) if side > 0 else (48.5 - e), 45.65, w, r.uniform(3., 4.6) if near_ < .9 else r.uniform(1.0, 1.7)))
    for u in PIERS: pier(m, u, v, FLOOR, 38.12)
def band(s, q, k, n):
    """Arch moulding of the aisles: a flat hood and one thick roll in front of it, a thin ring on every other stone (photo 357)."""
    sec = [(-.02, 0), (.54, 0), (.54, .07), (.46, .11), (.36, .11), (.33, .20), (.25, .28), (.15, .31), (.05, .27), (-.01, .18)]; sec = [(a * k, o * k) for a, o in sec]; sweep(s, q, sec, 'dressed', smooth=True, tint=(1.03, 1.02, 1.0)); p = np.array(q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; at = lambda x: (np.interp(x, d, p[:, 0]), np.interp(x, d, p[:, 1]))
    for x in (np.arange(n) + .5) * d[-1] / n: sweep(s, [at(x - .035), at(x + .035)], [(a, o) for a, o in ((-.03 * k, .10 * k), (.36 * k, .10 * k), (.37 * k, .22 * k), (.27 * k, .32 * k), (.14 * k, .35 * k), (.02 * k, .30 * k))], 'dressed', GREY)
def aisle(m, v, sg, sd):
    """Aisle wall: blind niches below, windows above the string, bundled wall shafts, brackets. sg +1: the south wall, looking north."""
    a, b = (48.0, 2.0) if sg > 0 else (2.0, 48.0); y = lambda u: abs(u - a); s = Mesh(); holes = []; wins = []; south = sg > 0; eave = 41.95 if south else 43.6
    for i, u in enumerate(BAYS):
        c = y(u); holes.append(opening(s, c, 4.0, 27.85, 34.0, 37.2, [(0, .30), (-.10, .12), (-.16, 0), (-.62, 0)], 'worn', fill='lime', sill=0, n=L(8, 4), back=PLASTER)); jamb = [(0, .38), (-.08, .26), (-.12, .10), (-.16, 0), (-.34 if not south else -1.1, 0)]; ww, zs, za = (1.25, 41.15, 42.35) if south else (1.60, 41.05, 41.87)          # north: wide, round-headed, red frames (photo 269)
        h = opening(s, c, ww, 38.55, zs, za, jamb, 'worn' if south else 'dressed', fill=None if south else 'glass', sill=.1, n=L(8, 4), shade=[1, .9, .6, .22] if south else None); wins.append((c, h))
        if not south: q = L((1, 1, 1), (.34, .05, .04)); [box(s, -.31, -.19, c + e - w, c + e + w, 38.6, 41.2 if e else 41.8, 'red', 0, tint=q) for e, w in ((-.74, .07), (0, .05), (.74, .07))]; [box(s, -.31, -.20, c - .78, c + .78, z - .04, z + .04, 'red', 0, tint=q) for z in np.arange(38.7, 41.6, .7)]; sweep(s, arch(c, 1.48, 41.05, 41.80, 6), [(-.08, -.31), (.08, -.31), (.08, -.19), (-.08, -.19)], 'red', q); box(s, 0, .16, c - 1.0, c + 1.0, 37.75, 38.45, 'dressed', .02); [ball(s, (.16, c + e, z), (.012, .07, .09), 'iron', 4, 4) for e in (-.45, .45, 0) for z in (37.98, 38.22) if not FAR]
        if FAR: continue
        band(s, arch(c, 4.0, 34.0, 37.2, 12, .14), .92, 8)          # broad smooth band with rings round the niche
        band(s, arch(c, ww, zs, za, 10, .28), .72, 5)
        for k in (-1, 1): y_ = c + k * (ww / 2 + .42); roll(s, [(.03, y_, 38.5), (.03, y_, 41.0)], .12, .85, .5); loft(s, .03, y_, [(.12, 0), (.15, .03), (.14, .12), (.21, .24), (.21, .30), (.12, .34)], 40.95)
    L_ = 46.0; top = [(L_, eave)]
    if south:
        for i, (c, h) in enumerate(sorted(wins, reverse=True)): q = arch(c, 1.25, 41.15, 42.35, L(8, 4), .62); q = [p for p in q if p[1] > 42.0]; top += rag(top[-1], (q[0][0] + .05, 41.85), .10, .5, sd + i); top += [(q[0][0], 41.9), *q, (q[-1][0], 41.9)]
        top += rag((top[-1][0] - .05, 41.9), (0, 42.1), .12, .5, sd + 9)
    else: top += [(0, eave)]
    line = [(0, 27.7), (L_, 27.7), *top]; hs = [h for _, h in wins]; pane(s, line, holes + hs, 0, 'lime', PLASTER)
    if not south:                                                    # bare rubble between the shafts, plaster lost (photo 367)
        for u in (20.6, 29.85, 39.05):
            for z0, z1 in ((29.9, 37.95), (38.3, 43.55)): c = y(u); pane(s, [(c - 1.36, z0), (c + 1.36, z0), (c + 1.36, z1), (c - 1.36, z1)], [], .012, 'rubble', (1.12, 1.09, 1.03))
    if south: pane(s, line, hs, -1.2, 'rubble', WARM, True); n = len(top); s.add([(0, *p) for p in top] + [(-1.2, *p) for p in top], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'rubble', tint=GREY)
    if south and not FAR:
        for c, h in wins: t = Mesh(); sweep(t, arch(0, 1.25, 41.15, 42.35, 8, .30), [(0, 0), (.24, 0), (.18, .14), (.04, .14)], 'dressed'); u = a - c if sg > 0 else a + c; stand(m, t, (u, v - 1.2), (u + 1, v - 1.2))
    run(s, string(38.05, .16), 0, L_, 'dressed', STONE, 1e9)
    for u in BAYS:                                                    # wall shafts in three stages: pedestal, two ringed shafts, slim pilaster (photo 357)
        for e in (-1, 1):
            c, ci, z1 = y(u + e * 2.88), y(u + e * 2.30), eave + (.35 if south else -1.6); box(s, -.02, .06, c - .46, c + .46, 30.0, z1 - .1, 'worn', .01)
            if FAR: box(s, 0, .4, c - .46, c + .46, 27.8, 30., 'worn'); box(s, 0, .28, c - .3, c + .3, 30., z1, 'worn'); continue
            for yy, R, r, o in ((c, .44, .30, .04), (ci, .30, .17, .03)):
                loft(s, o, yy, [(R * 1.18, 0), (R * 1.18, .38), (R * 1.06, .46), (R * 1.10, .54), (R, .62), (R, 1.62), (R * 1.22, 1.80), (R * 1.24, 1.92), (R, 1.98)], 27.95, mat='worn'); lathe(s, [(r + .11, 0), (r + .11, .08), (r + .04, .14), (r + .08, .22), (r, .34)], (o, yy, 29.92), 'dressed', L(12, 6), GREY)
                roll(s, [(o, yy, 30.2), (o, yy, 34.62)], r, .95, .75); loft(s, o, yy, [(r, 0), (r + .05, .05), (r + .13, .17), (r + .13, .25), (r, .31)], 34.52, tint=GREY)
            roll(s, [(.04, c, 34.8), (.04, c, 38.0)], .28, .98, 1.2); h = z1 - 38.2; loft(s, .02, c, [(.25, 0), (.25, h - .75), (.32, h - .68), (.32, h - .60), (.26, h - .54), (.27, h - .18), (.38, h - .06), (.38, h)], 38.2, mat='worn')
            if not FAR: [ball(s, (.31, c + q, z), (.05, .045, .06), 'dressed', 6, 4) for q in (-.13, 0, .13) for z in (35.05, 35.2)]; [loft(s, .02, c, [(.25, 0), (.31, .03), (.31, .09), (.25, .12)], z) for z in (38.4, 38.75, 39.1) if z < z1 - 1]
    for u in (20.6, 29.85, 39.05): c = y(u); box(s, -.02, .05, c - 1.42, c + 1.42, 27.9, 29.75, 'worn', .02); run(s, [(.04, 29.72), (.14, 29.78), (.14, 29.86), (0, 29.95)], c - 1.42, c + 1.42, 'dressed', GREY, 1e9)          # low course of cut stone
    for u in (20.6, 29.85, 39.05): c = y(u); prism_ = [(-.02, 40.9), (.12, 40.95), (.22, 41.3), (.50, 41.75), (.52, 41.95), (-.02, 41.95)]; run(s, prism_, c - .34, c + .34, 'dressed', GREY, 1e9); box(s, 0, .55, c - .75, c + .75, 30.75, 30.95, 'dressed', .05); run(s, [(0, 30.2), (.15, 30.3), (.42, 30.75), (0, 30.75)], c - .4, c + .4, 'dressed', STONE, 1e9)
    if south and not FAR: tomb(s, y(BAYS[0]))
    stand(m, s, (a, v), (b, v))
    for q in np.linspace(1.5, 44.5, 24):
        if min(abs(q - y(u)) for u in BAYS) > 1.6: STAINS.append(((a, v), (b, v), q + RND.uniform(-.6, .6), eave - .1, RND.uniform(.8, 2.0), RND.uniform(2.5, 6.5)))
    if south:
        s = Mesh(); pane(s, [(0, 26.4), (46, 26.4), (46, 27.8), (0, 27.8)], [], 0, 'rubble', WARM); stand(m, s, (2, v - 1.2), (48, v - 1.2))
        for u in (11.65, 20.85, 30.05, 39.25): buttress(m, (u, v - 1.2), -90, .72, [(-.3, 26.6), (1.5, 26.6), (1.45, 33.), (1.1, 33.8), (1.1, 38.6), (.1, 40.2), (-.3, 40.2)], WARM, False)
    else:
        s = Mesh(); q = [(7 if sg < 0 else 0, eave), (46 if sg < 0 else 39, eave), (46 if sg < 0 else 39, 46.4), (7 if sg < 0 else 0, 46.4)]; pane(s, q, [], -1.0, 'plaster', (1.0, .97, .88)); stand(m, s, (a, v), (b, v))
        for x0, z, o0, o1, dz in ((2, eave, .24, -1.05, .5), (9, 46.4, -.80, -3.4, .9)): m.add([(x0, v - o0, z), (48, v - o0, z), (48, v - o1, z + dz), (x0, v - o1, z + dz)], [[0, 1, 2, 3]], 'tile', tint=CLAY, uv=[(0, 0), (46 / 3.44, 0), (46 / 3.44, math.hypot(o0 - o1, dz) / 4), (0, math.hypot(o0 - o1, dz) / 4)]); m.add([(x0, v - o0, z - .02), (48, v - o0, z - .02), (48, v, z - .02), (x0, v, z - .02)], [[3, 2, 1, 0]], 'lead', tint=(.06, .05, .045)); m.add([(x0, v - o0, z - .09), (48, v - o0, z - .09), (48, v - o0, z), (x0, v - o0, z)], [[0, 1, 2, 3]], 'lead', tint=(.10, .07, .055))
def tomb(s, c):
    """Late Gothic wall tomb: chest, ogee canopy, two pinnacles; the lying figure is one of CARVED."""
    o = -.55; box(s, o, .35, c - 1.25, c + 1.25, 27.9, 28.75, 'dressed', .04, tint=WARM); box(s, o, .40, c - 1.30, c + 1.30, 28.75, 28.88, 'dressed', .03, tint=WARM)
    for g, w_, d in ((.0, .28, .16), (.26, .26, .26), (.50, .16, .12)): q = arch(c, 2.5, 30.4, 31.9, 10, g); sweep(s, [(q[0][0], 28.0)] + q + [(q[-1][0], 28.0)], [(0, o), (w_, o), (w_, d - .06), (w_ * .5, d), (.02, d - .08)], 'dressed', WARM)
    for k in (-1, 1):
        y = c + k * 1.95; box(s, o, .25, y - .16, y + .16, 27.9, 31.6, 'dressed', .04, tint=WARM); lathe(s, [(.20, 0), (.16, .1), (.17, .6), (.22, .65), (.12, .9), (.05, 1.5), (.09, 1.6), (0, 1.75)], (.05, y, 31.6), 'dressed', 8, WARM)
        for i in range(5): a = .5 + i * .42; ball(s, (.02, c + k * (1.65 - .30 * i), 31.5 + .32 * i), .12, 'dressed', 6, 4, WARM)
    lathe(s, [(.10, 0), (.2, .15), (.1, .3), (.22, .5), (0, .75)], (.05, c, 32.6), 'dressed', 8, WARM)
    for g, rad, o_ in ((.0, .07, .10), (.55, .055, .06)):          # lobed outer frame, pierced: two ropes with stone knots between them (photo 357)
        t = np.linspace(0, math.pi, 41); q = [(c - (1.55 + g * .5) * math.cos(a), 30.9 + (1.9 + g) * math.sin(a) ** .7 + .16 * abs(math.sin(5 * a))) for a in t]
        tube(s, [(o_, y, z) for y, z in q], rad, 'dressed', 6, True)
    for k_, a in enumerate(np.linspace(.12, math.pi - .12, 17)): ball(s, (.08, c - 1.72 * math.cos(a), 30.9 + 2.15 * math.sin(a) ** .7 + .13 * abs(math.sin(5 * a))), (.07, .10, .10), 'dressed', 6, 4, WARM if k_ % 2 else GREY)
    for k in (-1, 1):
        lathe(s, [(.11, 0), (.09, .1), (.13, .2), (.07, .3), (.06, 1.4), (.11, 1.5), (.05, 1.62), (0, 2.3)], (.10, c + k * 1.95, 32.3), 'dressed', 6, WARM)
        for z in np.arange(32.6, 34.2, .28): ball(s, (.16, c + k * 1.95, z), (.06, .13, .05), 'dressed', 5, 3, WARM)
    CARVED.append(('knight', BAYS[0], -13.975, 28.88, 90, 1.))          # stands in the south aisle only
def aisle_arch(m, u, sd):
    """Pointed arch across the south aisle with what is left of the wall on it."""
    s = Mesh(); a, b = -8.2, -15.4; y = lambda v: a - v; c = y(-10.75); w = 4.75; q = arch(c, w, 41.4, 45.25, L(12, 5), .32); r0, l0 = q[0], q[-1]
    slab(s, [(0, 41.2), l0, *q[::-1][1:-1], r0, (r0[0] + .05, 41.2), (y(-15.3), 41.2), *rag((y(-15.5), 42.9), (y(-12.4), 45.2), .12, .42, sd), *rag((y(-12.2), 45.5), (y(-10.4), 46.35), .08, .42, sd + 1), (0, 46.3)], (), -.40, .40, 'rubble', WARM)
    sweep(s, arch(c, w, 41.4, 45.25, L(12, 5)), [(0, -.18), (.12, -.34), (.40, -.46), (.40, .46), (.12, .34), (0, .18)], 'worn'); stand(m, s, (u, a), (u, b))

def nave_north(m): arcade(m, 2.2, -1, 71); aisle(m, 7.7, -1, 81)
def nave_south(m): arcade(m, -7.7, 1, 72); aisle(m, -13.9, 1, 82); aisle_arch(m, 29.6, 91); aisle_arch(m, 38.9, 93)
def arms(m):
    """North arm of the transept and the arches from the aisles into both arms."""
    s = Mesh(); slab(s, [(0, 27.8), (11.4, 27.8), *rag((11.4, 46.2), (0, 46.4), .34, .55, 95)], (), 0, .9, 'ashlar', (.72, .70, .66)); stand(m, s, (47.8, 14.9), (59.2, 14.9))
    s = Mesh(); slab(s, [(0, 27.8), (6.4, 27.8), *rag((6.4, 46.3), (0, 46.0), .12, .7, 96)], (), -1., 0, 'ashlar', (.72, .70, .66)); stand(m, s, (48.9, 8.6), (48.9, 15.)); s = Mesh(); slab(s, [(0, 27.8), (6.4, 27.8), *rag((6.4, 46.3), (0, 46.0), .12, .7, 97)], (), -.8, 0, 'ashlar', (.72, .70, .66)); stand(m, s, (58.4, 15.), (58.4, 8.6))
    for a_, b_, ln, seed in (((47.8, 14.0), (59.2, 14.0), 11.4, 201), ((48.9, 8.6), (48.9, 15.), 6.4, 202), ((58.4, 15.), (58.4, 8.6), 6.4, 203)):
        r = np.random.default_rng(seed); STAINS.extend((a_, b_, float(r.uniform(.5, ln - .5)), float(z), float(r.uniform(.8, 2.2)), float(r.uniform(3, 10))) for z in (45.9, 45.9, 38., 32.) for _ in range(2 if ln > 8 else 1))
    for v in (-14.0, 2.2): free(m, (48.45, v), (48.45, v + 6.3), 40.5, 45.0, .6, .9); s = Mesh(); c = 3.15; q = arch(c, 5.2, 40.5, 45.0, L(10, 5), .3); slab(s, [(-.5, 40.2), *q[::-1], (6.8, 40.2), *ragged([(6.8, 49.1), (4.6, 48.4), (4.2, 46.9), (-.5, 46.6)] if v < 0 else [(6.8, 46.8), (2.1, 46.7), (1.7, 48.5), (-.5, 49.0)], .20, .42, seed=98 + int(v))], (), -.52, .52, 'rubble', WARM); stand(m, s, (48.45, v), (48.45, v + 6.3))
GROUND = lambda u, v: float(np.interp(u, [10, 15, 36, 46, 57, 64], [30.35, 30.35, 28.5, 27.85, 27.05, 27.2]))
def floors(m):
    P = lambda u0, u1, v0, v1, z, mat, t=STONE: plate(m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z, mat, t)
    P(2.3, 58.8, -14., 14.2, FLOOR, 'paving'); P(47.8, 59.2, -21., -13.9, FLOOR, 'paving')
    for v0, v1 in ((1.0, 3.1), (-8.6, -6.5)): P(13.2, 47., v0, v1, FLOOR + .03, 'grass', L((.62, .80, .66), (.09, .14, .06)))
    for v0, v1, k in ((-13.9, -9.7, -9.7), (4.2, 7.7, 4.2)):
        P(10.2, 47.6, v0, v1, FLOOR + .14, 'paving'); s = Mesh(); box(s, -.12, .10, 0, 37.4, FLOOR - .02, FLOOR + .17, 'dressed', .02, True, GREY); stand(m, s, *(((47.6, k), (10.2, k)) if k < 0 else ((10.2, k), (47.6, k))))
def finds(m):
    """The museum's stones along the aisle walls (photos 357, 367): coats of arms, capitals on lattice stands, fonts, slabs, gravestones, a broken column."""
    if FAR: return
    r = np.random.default_rng(140); z = FLOOR + .14; shield = lambda u, v, h, deg, k: CARVED.append((f'shield{sum(c[0][0] == "s" for c in CARVED) % 6 + 1}', u, v, h, deg, .8 * k))
    for u, h, k in ((20.6, 33.3, 1.1), (20.6, 35.4, 1.0), (29.85, 34.4, .9), (39.05, 33.5, 1.0), (25.2, 34.7, .7), (43.65, 34.9, .7)): shield(u, -13.92 if u in (20.6, 29.85, 39.05) else -14.54, h, 90, k)
    for u, h, k in ((20.6, 33.0, .9), (29.85, 35.0, .8), (39.05, 33.6, .9), (25.2, 34.3, .7), (34.45, 34.8, .7)): shield(u, 7.71 if u in (20.6, 29.85, 39.05) else 8.34, h, -90, k)
    for u, v in ((14.2, 6.3), (15.0, 6.5), (16.9, 6.2), (24.0, 6.4), (32.6, 6.3), (17.4, -12.5), (18.3, -12.6), (24.2, -12.6), (25.2, -12.4), (33.3, -12.6), (34.3, -12.5), (43.0, -12.5), (43.9, -12.6)):
        h = r.uniform(1.0, 1.35)
        for e in (-.11, .11): box(m, u + e - .022, u + e + .022, v - .04, v + .04, z, z + h, 'iron', .005, True)
        for q in np.arange(.08, h - .25, .26):
            for a, b in ((-.11, .11), (.11, -.11)): tube(m, [(u + a, v, z + q), (u + b, v, z + q + .24)], .014, 'iron', 4)
        box(m, u - .2, u + .2, v - .14, v + .14, z + h, z + h + .05, 'iron', .005, True)
        lathe(m, [(.13, 0), (.14, .05), (.11, .09), (.19, .26), (.20, .30)], (u, v, z + h + .05), 'dressed', 8, GREY); box(m, u - .22, u + .22, v - .22, v + .22, z + h + .35, z + h + .43, 'dressed', .02, True, GREY)
        for k in range(6): a = k * math.tau / 6 + u; ball(m, (u + .16 * math.cos(a), v + .16 * math.sin(a), z + h + .24), (.055, .055, .08), 'dressed', 5, 3, (.8, .78, .72))
    lathe(m, [(.30, 0), (.30, .15), (.19, .22), (.17, 2.1), (.19, 2.15), (.15, 2.3), (.05, 2.36), (0, 2.34)], (21.9, -12.4, z), 'worn', 12, (.75, .72, .66))          # broken column
    for i, (u, v, h) in enumerate(((27.3, -13.35, 1.55), (36.2, -13.3, 1.35), (22.8, 7.1, 1.4), (36.0, 7.15, 1.2), (30.9, 7.2, 1.6))): CARVED.append((f'grave{i % 2 + 1}', u, v - .08 * (1 if v < 0 else -1), z, 90 if v < 0 else -90, h / 1.45))          # gravestones
    CARVED.extend((('corbel', 43.65, 8.34, 31.4, -90, 1.), ('beast', 15.95, 8.34, 31.0, -90, 1.)))
    for u, v in ((12.4, 5.9), (28.4, -12.3)): lathe(m, [(.34, 0), (.34, .10), (.17, .18), (.15, .42), (.40, .58), (.56, .86), (.60, .95), (.52, .95), (.42, .72), (0, .66)], (u, v, z), 'dressed', 20, WARM)
    for u, v, w, d, h in ((20.6, 7.2, .9, .16, 1.7), (29.6, 7.1, 1.1, .5, .55), (38.7, 7.2, .8, .16, 1.5), (21.2, -13.3, .9, .5, .6), (30.2, -13.4, .8, .18, 1.9), (39.2, -13.3, 1.3, .55, .6), (37.8, -13.3, .7, .45, 1.2)): box(m, u - w / 2, u + w / 2, v - d / 2, v + d / 2, z, z + h, 'dressed', .04, True, (.80 + .15 * r.random(),) * 3)
def yard(m):
    """Churchyard along the south side, falling from the square to the flying buttress, and the landing behind it."""
    U = [-.2, 10, 15, 22, 29, 36, 41, 46, 52, 57, 64]; z = [30.15, *[GROUND(u, 0) for u in U[1:]]]; n = len(U)
    for v0, v1 in ((-33.6, -27.), (-27., -20.9), (-20.9, -16.2)): m.add([(u, v0, h) for u, h in zip(U, z)] + [(u, v1, h) for u, h in zip(U, z)], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1 if v1 < -17 else 7)], 'paving')
    m.add([(46, -20.9, 27.85), (47.9, -20.9, 27.72), (47.9, -16.2, 27.72), (46, -16.2, 27.85)], [[0, 1, 2, 3]], 'paving'); m.add([(-.2, -16.2, 30.15), (.9, -16.2, 30.15), (.9, -15, 30.15), (-.2, -15, 30.15)], [[0, 1, 2, 3]], 'paving')
def largo(m): m.add([(-9, -33.6, 30.05), (-.2, -33.6, 30.15), (-.2, 14, 30.15), (-9, 14, 30.05)], [[0, 1, 2, 3]], 'paving')          # strip of the square before the front, an object of its own: hide it where the square itself is built
def flying(m):
    """The great buttress in the churchyard: a quarter arch from the transept corner down to a pier; the way to the lift passes under it."""
    Y = lambda v: -21.9 - v; q = [(Y(-23.1) + 8.3 * math.sin(t) ** .92, 27.6 + 8.6 * math.cos(t) ** .92) for t in np.linspace(0, math.pi / 2, L(18, 8))]; line = [(0, 36.2), *q, (q[-1][0], 26.4), (Y(-33.4), 26.4), (Y(-33.4), 32.7), (Y(-32.6), 32.9), (0, 39.0)]
    s = Mesh(); slab(s, line, (), -1.5, 0, 'rubble', (1.0, .96, .90)); sweep(s, [(q[-1][0], 26.5), *q[::-1]], [(-.05, -1.53), (.36, -1.53), (.36, -1.18), (.20, -1.12), (.20, -.38), (.36, -.32), (.36, .03), (-.05, .03)], 'soot', (1.05, 1.02, .96)); sweep(s, [(Y(-33.42), 32.68), (Y(-32.6), 32.9), (0, 39.0)], [(-.06, -1.52), (.05, -1.52), (.05, .02), (-.06, .02)], 'dressed', PALE); stand(m, s, (58.6, -21.9), (58.6, -33.4))
    top = lambda y: np.interp(y, [0, 10.7, 11.5], [39.0, 32.9, 32.7]) - .06; under = lambda y: np.interp(y, [p[0] for p in q], [p[1] for p in q]) + .4 if y < q[-1][0] else 28.
    for y in np.arange(.6, 11.0, .5):                               # black runs down both faces, their tops along the slope (photo 792)
        for u, k in ((58.588, 1), (60.112, -1)):
            h = min(RND.uniform(1.2, 5.5), top(y + .5) - under(y - .5)); w = [(u, -21.9 - y + k * .5), (u, -21.9 - y - k * .5)]
            if h > .5: LEAN.append(([(*p, top(-21.9 - p[1]) - h) for p in w] + [(*p, top(-21.9 - p[1])) for p in w[::-1]], 1))
def pieces(piece): piece('front', front); piece('nave_north', nave_north, cell=2.5); piece('nave_south', nave_south, cell=2.5); piece('arms', arms, cell=2.4); piece('flying', flying); piece('floor', floors, finds, cell=0); piece('yard', yard, cell=0); piece('largo', largo, cell=0)
