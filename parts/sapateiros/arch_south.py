# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""South face of the Arco do Bandeira (1016, 1949, 1004) and the groined passage behind it (1018, 1025). Frame A: o = towards the south, s = x, z up; the passage lies at o -0.6 to -9.5."""
from base import *
import roofs
A, PA = S.ARCH, S.PASS
def basket(x0, x1, spring, crown, n=20, e=2.15):
    """Points of a basket arch from the left springer over the crown to the right one."""
    c, a = (x0 + x1) / 2, (x1 - x0) / 2; return [(c - a * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), spring + (crown - spring) * math.sin(t) ** (2 / e)) for t in np.linspace(0, math.pi, n + 1)]
def hole(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def sheet(m, a, b, mat, flip=False, smooth=False):
    """Band between two rows of points."""
    n = len(a); m.add(a + b, [[i, i + 1, n + i + 1, n + i][::-1 if flip else 1] for i in range(n - 1)], mat, smooth=smooth)
def scroll_panel(m, o, s0, s1, z, h, r=.0085, side=None):
    """Iron between two posts. Wide: two waves that cross and curls between them; narrow: a pair of brackets that bend to each other. side: runs back to the wall at this s instead."""
    w = s1 - s0; P = (lambda x, y: (o, s0 + x * w, z + y * h)) if side is None else (lambda x, y: (s0 + x * w, side, z + y * h)); up = (1, 0, 0) if side is None else (0, 1, 0); T = lambda pts: tube(m, [P(*p) for p in pts], r, 'iron', 3, up=up)
    curl = lambda cx, cy, a0, turns, R, n=7: [(cx + R * (1 - .7 * t) * math.cos(a0 + turns * math.tau * t) * (h / w), cy + R * (1 - .7 * t) * math.sin(a0 + turns * math.tau * t)) for t in np.linspace(0, 1, n)]
    if w > .5:
        for q in (1, -1): T([(t, .5 + q * .42 * math.cos(math.tau * t)) for t in np.linspace(0, 1, 15)])
        for x in (.13, .37, .63, .87):
            for y in (.14, .86): T(curl(x, y, math.pi * (x % .5 > .25) + (.5 if y > .5 else -.5), .8 * (1 if (x % .5 > .25) == (y > .5) else -1), .13, 6))
    else:
        for g in (lambda x: x, lambda x: 1 - x): T([(g(x), y) for x, y in ((.16, .95), (.32, .93), (.38, .84), (.32, .75), (.20, .70), (.20, .62), (.42, .48), (.20, .36), (.20, .26), (.32, .21), (.38, .13), (.30, .05), (.14, .04))])
def balcony(u, slab, posts, back):
    x0, x1, z0, z1, d = slab; m, k = u['wall'], u['iron']; p = [(x0, 0), (x0, d), (x1, d), (x1, 0)]; mould(m, p, [(-.30, z0 - .06), (-.12, z0 - .06), (-.10, z0), (-.03, z0 + .03), (0, z0 + .07), (0, z1 - .02), (-.02, z1), (-d, z1)], 'stone'); m.add([(0, x0 + .3, z0 - .06), (0, x1 - .3, z0 - .06), (d - .3, x1 - .3, z0 - .06), (d - .3, x0 + .3, z0 - .06)], [[0, 1, 2, 3]], 'stone')
    o = d - .06; h = A['rail']; a, b = posts[0], posts[-1]
    for z, r in ((h, .017), (h - .055, .008), (.07, .010)): tube(k, [(0, a, z1 + z), (o, a, z1 + z), (o, b, z1 + z), (0, b, z1 + z)], r, 'iron', 4, flat=.7)
    for s in posts: tube(k, [(o, s, z1), (o, s, z1 + h)], .013, 'iron', 4)
    for s in (a, b): lathe(k, [(.0, 0), (.022, .01), (.024, .035), (.0, .06)], (o, s, z1 + h), 'iron', 5); scroll_panel(k, 0, .05, o - .03, z1 + .07, h - .125, side=s)
    for s, e in zip(posts, posts[1:]): scroll_panel(k, o, s, e, z1 + .07, h - .125)
def console(m, s, z1, h, d, w=.40):
    """Fluted bracket under a balcony: block, tapering body with two grooves, drop."""
    box(m, 0, d, s - w / 2, s + w / 2, z1 - .10, z1, 'stone', .012); box(m, 0, d - .05, s - w / 2 + .04, s + w / 2 - .04, z1 - h * .40, z1 - .10, 'stone', .01)
    c = z1 - h * .40; n = 5; a = w / 2 - .06
    for i in range(3): q = -a + i * a * 2 / 3; prof = [(d - .08 - (d - .20) * t ** 1.6, c - (h * .52) * t) for t in np.linspace(0, 1, n)]; v = [(o * f, s + q + e, z) for o, z in prof for f, e in ((0, .008), (.93, .008), (1, a / 3), (.93, a * 2 / 3 - .008), (0, a * 2 / 3 - .008))]; m.add(v, [[j * 5 + i_, (j + 1) * 5 + i_, (j + 1) * 5 + i_ + 1, j * 5 + i_ + 1] for j in range(n - 1) for i_ in range(4)] + [[(n - 1) * 5 + i_ for i_ in range(5)]], 'stone')
    lathe(m, [(0, -.07), (.05, -.05), (.07, 0), (.05, .04)], (.08, s, c - h * .52), 'stone', 7)
def south_face(u):
    m = u['wall']; x0, x1 = A['jamb']; w0, w1, wz0, wz1 = A['win']; u0, u1, uz0, uz1 = A['upper']; e0, e1 = A['ears']; f0, f1 = S.WX - .02, S.EX + .02
    line = basket(x0, x1, A['spring'], A['crown']); full = [(x0, -1), (x1, -1)] + line[::-1]
    # wall in three storeys, each with its opening
    pierced(m, f0, f1, -1, A['slab'][2], [full], 'field'); pierced(m, f0, f1, A['slab'][2], 11.5, [hole(w0, w1, wz0, wz1)], 'field'); pierced(m, f0, f1, 11.5, 14.75, [hole(u0, u1, uz0, uz1)], 'field')
    # portal: sooty stone from the ground up to the balcony, moulded edge round the arch, blocks at the springing, keystone
    p0, p1 = A['portal']; top = A['slab'][2] - .05; pierced(m, p0, p1, -1, top, [[(x0, -1), (x1, -1)] + line[::-1]], 'stone', .07)
    for s, g in ((p0, 1), (p1, -1)): sheet(m, [(0, s, -1), (0, s, top)], [(.07, s, -1), (.07, s, top)], 'stone', g > 0)
    mould(m, line, [(0, -.62), (0, .10), (.03, .125), (.17, .125), (.20, .07)], 'stone', 'face')
    for a, b in ((p0 - .05, x0 + .04), (x1 - .04, p1 + .05)): i0, i1 = A['impost']; box(m, -.62, .17, a, b, i0, i1, 'stone', .02, True); box(m, -.62, .21, a - .02 * (a < 0), b + .02 * (a > 0), i1 - .10, i1, 'stone', .015); box(m, -.62, .11, a + .03 * (a < 0), b - .03 * (a > 0), -1, .52, 'stone', .015, True)
    sheet(m, [(-.62, x0, -1), (-.62, x0, A['spring'])], [(.07, x0, -1), (.07, x0, A['spring'])], 'stone'); sheet(m, [(-.62, x1, -1), (-.62, x1, A['spring'])], [(.07, x1, -1), (.07, x1, A['spring'])], 'stone', True)
    k0, k1 = A['key']; console(m, (k0 + k1) / 2, top, .78, .50, k1 - k0)
    for s in S.CONSOLES: console(m, s, top, .95, .55)
    for s in S.CONSOLES2: console(m, s, A['slab2'][2] - .05, .85, .50, .34)
    # corner pilasters with capital, foot and the step at impost height
    for a, b in ((f0, A['field'][0]), (A['field'][1], f1)): box(m, 0, .10, a, b, 3.95, 5.92, 'stone', .01); box(m, 0, .10, a, b, 5.92, 14.02, 'stone', .01); box(m, 0, .15, a, b, -1, 3.70, 'stone', .012); box(m, 0, .20, a, b, 3.70, 3.95, 'stone', .02); box(m, 0, .16, a, b, 14.02, 14.10, 'stone', .015); box(m, 0, .21, a, b, 14.10, 14.20, 'stone', .02); box(m, 0, .10, a, b, 14.20, 14.75, 'stone')
    # windows: surround with ears and pointed cap, wooden window in the reveal
    og = S.OGEE; c = og[-1][0]; cap = og + [(2 * c - x, z) for x, z in og[:-1][::-1]]; low = 9.75; J = .33; t = .06

    ring(m, [(e0 + .05, wz0), (e0 + .05, low), (e0, low)] + cap[1:-1] + [(e1, low), (e1 - .05, low), (e1 - .05, wz0)], (w0, w1, wz0, wz1), t); v0, v1 = A['upears']; ring(m, [(v0 + .06, uz0), (v0 + .06, 13.9), (v0, 13.9), (v0, 14.74), (v1, 14.74), (v1, 13.9), (v1 - .06, 13.9), (v1 - .06, uz0)], (u0, u1, uz0, uz1), t)
    for (a, b, c0, c1), fan, rows, foot in (((w0, w1, wz0, wz1), True, 4, .55), ((u0, u1, uz0, uz1), False, 3, .42)):
        for s, g in ((a, True), (b, False)): sheet(m, [(-.32, s, c0), (-.32, s, c1)], [(t, s, c0), (t, s, c1)], 'stone', not g)
        m.add([(-.32, a, c1), (-.32, b, c1), (t, b, c1), (t, a, c1)], [[0, 1, 2, 3]], 'stone'); q, G = sash(b - a, c1 - c0, rows, fan, foot); u['windows'].join(q, (-.22, (a + b) / 2, c0)); seen(u, a, b, c0, c1)
        for g0, g1, h0, h1 in G: u['glass'].add([(-.28, (a + b) / 2 + g0, c0 + h0), (-.28, (a + b) / 2 + g1, c0 + h0), (-.28, (a + b) / 2 + g1, c0 + h1), (-.28, (a + b) / 2 + g0, c0 + h1)], [[0, 1, 2, 3]], 'pane')
    balcony(u, A['slab'], S.ARCH['posts'], w0); balcony(u, A['slab2'], S.ARCH['posts2'], u0)
    # main cornice and the tiled roof up to the foot of the urn
    mould(m, [(f0, 0), (f1, 0)], [(0, 14.62), (.06, 14.64), (.10, 14.74), (.12, 14.80), (.16, 14.82), (.20, 14.92), (.34, 14.99), (.46, 15.01), (.48, 15.07), (.57, 15.08), (0, 15.09)], 'stone')
    z, ap = 15.09, (.55, 16.95, -4.1); o0 = .56; B = -8.5; lf = lambda q: f0 + (ap[0] - f0) * (q - z) / (ap[1] - z); rt = lambda q: f1 + (ap[0] - f1) * (q - z) / (ap[1] - z)
    roofs.tiles(u, 'arch', [(o0, z), (o0 + (ap[2] - o0) / 2, (z + ap[1]) / 2), (ap[2], ap[1])], lf, rt, seed=3)
    m.add([(o0, f0, z), (o0, f1, z), (ap[2], ap[0], ap[1]), (B, ap[0], ap[1]), (B, f1, z), (B, f0, z)], [[1, 4, 3, 2], [5, 0, 2, 3], [0, 1, 2]], 'clay')
def ring(m, out, win, t, mat='stone'):
    """Flat stone surround: outline from the left foot over the top to the right foot, minus the window; its outer edge stands t out of the wall."""
    a, b, z0, z1 = win; n = len(out); sheet(m, [(0, *p) for p in out], [(t, *p) for p in out], mat, True)
    l = [p for p in out if p[1] < z1 and p[0] < a]; r = [p for p in out if p[1] < z1 and p[0] > b][::-1]; l.append((l[-1][0], z1)); r.append((r[-1][0], z1)); up = [p for p in out if p[1] >= z1]
    sheet(m, [(t, *p) for p in l], [(t, a, p[1]) for p in l], mat, True); sheet(m, [(t, *p) for p in r], [(t, b, p[1]) for p in r], mat); up = [(l[-1][0], up[0][1])] * (up[0][0] > l[-1][0]) + up; sheet(m, [(t, x, z1) for x, _ in up], [(t, *p) for p in up], mat)
def passage(u):
    m, k = u['passage'], u['bars']; x0, x1 = PA['x']; N, B = -(PA['y'][0] - S.Y0), -(PA['y'][1] - S.Y0); N, B = min(N, B), max(N, B); cx, a, co, b = (x0 + x1) / 2, (x1 - x0) / 2, (N + B) / 2, (B - N) / 2; zs, zc = PA['spring'], PA['crown']; g = np.sin(np.linspace(-math.pi / 2, math.pi / 2, 15))
    # groined vault: two barrels crossing, their crease is the diagonal; the grid hits it exactly
    H = lambda t: zs + (zc - zs) * max(0, 1 - t * t) ** .5; n = len(g); v = [(co + b * p, cx + a * q, max(H(q), H(p))) for p in g for q in g]; Q = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(n - 1) for j in range(n - 1)]; m.add(v, [t for k_, (a_, b_, c_, d_) in enumerate(Q) for t in (([a_, b_, c_], [a_, c_, d_]) if (k_ // (n - 1) < n // 2) == (k_ % (n - 1) < n // 2) else ([a_, b_, d_], [b_, c_, d_]))], 'vault')
    arch = lambda x0, x1, sp, cr: basket(x0, x1, sp, cr)[::-1]
    # end walls round the two arches: seen from inside
    lune = [(cx + a * q, H(q)) for q in g]
    for o, (h0, h1, sp, cr), out in ((B, (*A['jamb'], A['spring'], A['crown']), False), (N, PA['front'], True)):
        A_ = arch(h0, h1, sp, cr)[::-1]; X = sorted({*(s for s, _ in lune if not h0 < s < h1), *(s for s, _ in A_), *(s for s, _ in lune)}); top = lambda s: H((s - cx) / a) if abs(s - cx) < a else zs; low = lambda s: float(np.interp(s, *zip(*A_)))
        for part, foot in (([s for s in X if s <= h0 + 1e-6], lambda s: -1), ([s for s in X if h0 - 1e-6 <= s <= h1 + 1e-6], low), ([s for s in X if s >= h1 - 1e-6], lambda s: -1)): sheet(m, [(o, s, foot(s)) for s in part], [(o, s, max(top(s), foot(s))) for s in part], 'vault', not out)
    # side walls: stone foot, plastered dado, sloping sill, then dark glass behind iron bars up to the vault
    for s, q in ((x0, 1), (x1, -1)):
        L = lambda z0, z1, d0, d1, mat: sheet(m, [(N, s + q * d0, z0), (B, s + q * d0, z0)], [(N, s + q * d1, z1), (B, s + q * d1, z1)], mat, q > 0)
        L(-1, .55, .08, .08, 'stone'); L(.55, .60, .08, .02, 'stone'); L(.60, PA['sill'] - .06, .02, .02, 'cream'); L(PA['sill'] - .06, PA['sill'] - .06, .02, .10, 'stone'); L(PA['sill'] - .06, PA['sill'], .10, .08, 'stone'); L(PA['sill'], PA['sill'] + .10, .08, -.14, 'stone')
        e = [(co + b * p, H(p)) for p in g]; sheet(u['glass'], [(o, s - q * .14, PA['sill'] + .1) for o, _ in e], [(o, s - q * .14, z) for o, z in e], 'pane', q > 0); sheet(m, [(o, s - q * .14, z) for o, z in e], [(o, s, z) for o, z in e], 'vault', q > 0)
        for o, back in ((B, True), (N, False)): w0, w1 = sorted((s, s - q * .16)); sheet(m, [(o, w0, .9), (o, w1, .9)], [(o, w0, zs + .02), (o, w1, zs + .02)], 'vault', back)
        nb = round((B - N) / .125)
        for i in range(1, nb): o = N + (B - N) * i / nb; box(k, o - .011, o + .011, s - q * .03 - .011, s - q * .03 + .011, PA['sill'] + .03, H((o - co) / b) - .02, 'iron', 0, True) if i % 9 else box(k, o - .03, o + .03, s - q * .03 - .03, s - q * .03 + .03, PA['sill'], H((o - co) / b), 'iron', 0, True)
        for z in (1.62, 3.48): box(k, N, B, s - q * .03 - .02, s - q * .03 + .02, z - .02, z + .02, 'iron', 0, True)
    tube(k, [(co, cx, zc), (co, cx, zc - .16), (co, cx + .05, zc - .24), (co, cx + .02, zc - .31), (co, cx - .05, zc - .27)], .014, 'iron', 5)
    box(u['things'], B - .95, B - .31, x0 - .10, x0 + .15, 3.37, 3.81, 'grey', .015, True); [box(u['things'], B - .91, B - .35, x0 + .15, x0 + .162, z, z + .03, 'dark') for z in np.arange(3.42, 3.76, .06)]      # air conditioner between the bars [1025]
def small(u):
    m = u['things']; box(m, 0, .42, 2.84, 3.84, -1, 1.17, 'grey', .012); box(m, 0, .36, 4.02, 4.38, -1, 1.15, 'grey', .012); [box(m, .42, .425, 3.34 - .004 + e, 3.34 + .004 + e, .15, 1.1, 'dark') for e in (0,)]
    box(m, 0, .04, 3.12, 3.67, 2.02, 2.72, 'grey', .01); box(m, 0, .02, 3.20, 3.52, 3.36, 3.56, 'white', .004)
    for s, g in ((A['field'][0] - .22, 1), (A['field'][1] + .26, -1)): lead = [(.30, s, 15.05), (.26, s, 14.85), (.17, s - g * .02, 14.35), (.17, s, 14.0), (.17, s, .15)]; tube(m, lead, .045, 'grey', 6)
    c = [(.10, S.WX + .05, 4.02), (.14, -2.95, 3.98), (.10, -2.45, 3.42), (.20, -1.9, 3.80), (.18, -1.2, 4.0)]; tube(m, c[:4], .012, 'cable', 3); tube(m, [(.20, 2.75, 3.80), (.16, 3.1, 3.68), (.13, 3.25, 3.95), (.12, 3.9, 4.12), (.18, 4.38, 4.08)], .012, 'cable', 3)
def arch(): u = Unit(); south_face(u); passage(u); small(u); return u
