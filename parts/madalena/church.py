# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone of the church front on Largo da Madalena: pilasters, cornice, gable, late-Gothic portal, laid on the plain front of houses.py. No free photo of it was at hand: portal and order of the front from general knowledge, sizes from the map and the laser."""
import json, math, place
import numpy as np
def stone(H):
    """Triangles (n, 3, 3) in project metres and their uv in metres."""
    f = next(f for f in json.loads((H / 'data/houses.json').read_text()) if f['id'] == 'w96319771_1'); a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); T = []
    def quad(*p): T.extend([(p[0], p[1], p[2]), (p[0], p[2], p[3])])
    def box(u0, u1, z0, z1, o): quad((u0, o, z0), (u1, o, z0), (u1, o, z1), (u0, o, z1)); quad((u0, -.05, z0), (u0, o, z0), (u0, o, z1), (u0, -.05, z1)); quad((u1, o, z0), (u1, -.05, z0), (u1, -.05, z1), (u1, o, z1)); quad((u0, o, z1), (u1, o, z1), (u1, -.05, z1), (u0, -.05, z1)); quad((u0, -.05, z0), (u1, -.05, z0), (u1, o, z0), (u0, o, z0))
    def tube(P, r, o, n=8, twist=0):      # a rod along the points P (u, z), its middle o in front of the wall; twist: turns a metre, a rope
        P = np.array(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.arange(n)/n*2*np.pi; R = []
        for p, k, l in zip(P, t, s): w = r*(1 + (.16*np.cos(3*(g + l*twist*2*np.pi)) if twist else 0)); R.append(np.c_[p[0] + k[1]*np.cos(g)*w, o + np.sin(g)*w, p[1] - k[0]*np.cos(g)*w])
        for A, B in zip(R, R[1:]):
            for i in range(n): j = (i + 1) % n; quad(A[i], B[i], B[j], A[j])
    def arch(c, r, foot, spring, rise=1., n=20): g = np.linspace(np.pi, 0, n); return [(c - r, z) for z in np.linspace(foot, spring, 12)[:-1]] + [(c + r*math.cos(x), spring + r*rise*math.sin(x)) for x in g] + [(c + r, z) for z in np.linspace(spring, foot, 12)[1:]]
    c = L/2; foot = min(f['z']) - f['base'] - .1
    for u in (.55, c - 3.55, c + 3.55, L - .55): box(u - .5, u + .5, foot, 14.2, .16); box(u - .6, u + .6, foot, .95, .24); box(u - .58, u + .58, 13.55, 13.75, .23); box(u - .64, u + .64, 13.95, 14.2, .3)
    box(0, L, 14.2, 14.55, .2); box(0, L, 14.55, 15.15, .12); box(0, L, 15.15, 15.35, .4); box(-.1, L + .1, 15.35, 15.55, .62)
    for u0, u1 in ((0, 2.6), (4.1, c - 1.05), (c + 1.05, L - 4.1), (L - 2.6, L)): box(u0, u1, foot, .62, .07)
    G = 15.55; top = 18.9; w = 4.1      # gable with a raised rim, a round window and a cross
    T.append(((c - w, .1, G), (c + w, .1, G), (c, .1, top - .2)))
    for s in (-1, 1):
        for h0, h1, o in ((0, .2, .55), (-.24, 0, .34)):
            e = [(c + s*(w + .2), G + h0), (c, top + h0), (c, top + h1), (c + s*(w + .2), G + h1)]; e = e if s < 0 else e[::-1]; quad(*((u, o, z) for u, z in e))
            for i in range(4): (u, z), (v, y) = e[i], e[(i + 1) % 4]; quad((u, o, z), (u, -.4, z), (v, -.4, y), (v, o, y))
    tube([(c + .62*math.cos(x), 16.75 + .62*math.sin(x)) for x in np.linspace(0, 2*np.pi, 25)], .11, .12); box(c - .09, c + .09, top + .1, top + 1.5, .12); box(c - .42, c + .42, top + .85, top + 1.02, .12)
    for r, k, o, tw in ((1.12, .1, .12, 0), (1.36, .12, .2, 1.1), (1.63, .11, .16, 0), (1.9, .14, .24, .8)): tube(arch(c, r, foot, 2.75, .95), k, o, 9, tw)      # the portal: rods and ropes round a half circle
    for A, B in zip(*(lambda x, y: (list(zip(x, y)), list(zip(x[1:], y[1:]))))(arch(c, 1.1, foot, 2.75, .95), arch(c, 1.95, foot, 2.75, .95))): quad(*((u, .07, z) for u, z in (A[0], B[0], B[1], A[1])))
    g = np.linspace(np.pi, 0, 15); m = [(c + 1.1*math.cos(x), .05, 2.75 + 1.05*math.sin(x)) for x in g]; T.extend(((c, .05, 2.75), p, n) for n, p in zip(m, m[1:]))
    tube([(c + s, z) for s, z in ((-1.6, 3.75), (-1.2, 4.7), (-.6, 5.35), (-.15, 6.0), (0, 6.9))], .1, .2, 8, 1.); tube([(c + s, z) for s, z in ((1.6, 3.75), (1.2, 4.7), (.6, 5.35), (.15, 6.0), (0, 6.9))], .1, .2, 8, 1.)
    for z, r in ((6.55, .2), (6.9, .26), (7.2, .13)): tube([(c - .01, z - r), (c, z - r*.4), (c, z + r*.4), (c + .01, z + r)], r, .2, 8)
    for s in (-1, 1): tube([(c + s*2.3, z) for z in np.linspace(foot, 5.4, 16)], .15, .2, 8, .7); box(c + s*2.3 - .22, c + s*2.3 + .22, 2.6, 2.8, .4); box(c + s*2.3 - .24, c + s*2.3 + .24, foot, .5, .42); tube([(c + s*2.3 + .001*i, z) for i, z in enumerate((5.4, 5.7, 6.2))], .1, .2, 6)
    for u in (L/6 + .25, L*5/6 - .25): box(u - 1.05, u - .7, foot, 3.2, .12); box(u + .7, u + 1.05, foot, 3.2, .12); box(u - 1.05, u + 1.05, 3.0, 3.4, .12); box(u - 1.25, u + 1.25, 3.4, 3.62, .34)
    N = len(T)      # from here on wood: three pairs of door leaves, all of one colour
    for u, w, h in ((L/6 + .25, .7, 3.0), (c, 1.05, 2.75), (L*5/6 - .25, .7, 3.0)):
        box(u - w, u + w, foot + .1, h, .015)
        for s in (-1, 1):
            for x0, x1 in ((.03, .14), (w - .14, w - .02)): box(*sorted((u + s*x0, u + s*x1)), foot + .1, h, .1)      # stiles and rails stand out, the panels lie back with a raised middle
            for z in (foot + .2, .82, 1.02, 1.95, h - .16): box(*sorted((u + s*.14, u + s*(w - .14))), z, z + .14, .095)
            for z0, z1 in ((.34, .82), (1.16, 1.95), (2.09, h - .16)): box(*sorted((u + s*.2, u + s*(w - .2))), z0 + .07, z1 - .07, .06)
        box(u - .03, u + .03, .3, h, .125); box(u + .07, u + .1, 1.2, 1.42, .16)
    T = np.array(T, float); uv = np.stack([T[..., 0] + T[..., 1], -T[..., 2]], -1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); W = np.concatenate([a + T[..., :1]*d + T[..., 1:2]*q, T[..., 2:] + f['base']], -1)
    return W, uv, N
def ramp(H):
    """The wall between Rua da Madalena and the upper street at the Largo, with posts and a green railing (photos 21, 23): stone, iron."""
    Y, lo, up = np.array(json.loads((H / 'data/ramp.json').read_text())).T; X = 230.4; S, G = [], []; z = lambda y: float(np.interp(y, Y, up))
    def bar(out, x0, x1, y0, y1, a0, a1, b0, b1):      # a box whose ends have their own heights: bottom a, top b at y0, y1
        if out is S: C.extend([np.array(PALE)*1.12]*12)
        v = [(x, y, h) for y, g0, g1 in ((y0, a0, b0), (y1, a1, b1)) for h in (g0, g1) for x in (x0, x1)]
        for f in ((0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)): a, b, c, d = (v[i] for i in f); out += [(a, b, c), (a, c, d)]
    C = []; rnd = np.random.default_rng(23)
    def blocks(x, out, y0, y1, bot, top, h, w, col):      # one side of a wall, block by block in level courses, each stone a little different, darker at the foot
        n = max(1, round((y1 - y0)/w*2)); ys = np.linspace(y0, y1, n + 1); tone = {}; e = .007
        def put(x, *v): v = [(x, *p) for p in v]; v = v if out > 0 else (v[1], v[0], v[3], v[2]); S.extend(((v[0], v[1], v[2]), (v[0], v[2], v[3])))
        for i in range(n):
            a, b = ys[i], ys[i + 1]; ba, bb, ta, tb = bot(a), bot(b), top(a), top(b); streak = rnd.uniform(.72, 1); put(x - out*.012, (a, ba), (b, bb), (b, tb), (a, ta)); C.extend([np.array(col)*.3]*2)      # behind the stones: the joints
            for c in range(int(min(ba, bb)//h), int(max(ta, tb)//h) + 1):
                p, q, r, s = (float(np.clip(v, l, max(l, u))) for v, l, u in ((c*h + e, ba, ta), (c*h + e, bb, tb), (c*h + h - e, bb, tb), (c*h + h - e, ba, ta)))
                if r - q + s - p < .01: continue
                k = (c, (i + c % 2)//2); tone.setdefault(k, rnd.uniform(.94, 1.05)); t = tone[k]*(.8 if c*h < min(ba, bb) + .35 else 1)*(streak if c*h + h > min(ta, tb) - h else 1); half = (i + c % 2) % 2; put(x, (a + e*(half == 0), p), (b - e*(half == 1), q), (b - e*(half == 1), r), (a + e*(half == 0), s)); C.extend([np.array(col)*t]*2)
    PALE, GREY = (.40, .365, .30), (.27, .27, .26); f = lambda q, e: lambda y: float(np.interp(y, Y, q)) + e
    for s in (-1, 1): blocks(X + s*.14, s, Y[1], Y[-1], f(lo, -.3), f(up, .1), .42, .95, PALE)
    for i in range(1, 30): bar(S, X - .2, X + .2, Y[i], Y[i + 1], up[i] + .1, up[i + 1] + .1, up[i] + .24, up[i + 1] + .24)
    P = np.linspace(Y[1] + .1, Y[-1] - .4, 5)
    for y in P: bar(S, X - .22, X + .22, y - .22, y + .22, z(y) - .4, z(y) - .4, z(y) + 1.2, z(y) + 1.2); bar(S, X - .28, X + .28, y - .28, y + .28, z(y) + 1.2, z(y) + 1.2, z(y) + 1.32, z(y) + 1.32); bar(S, X - .26, X + .26, y - .26, y + .26, z(y) - .4, z(y) - .4, z(y) + .4, z(y) + .4)
    for a, b in zip(P, P[1:]):
        a, b = a + .22, b - .22
        for h, r in ((.36, .02), (1.1, .035), (.98, .015)): [bar(G, X - r, X + r, p, q, z(p) + h - r, z(q) + h - r, z(p) + h + r, z(q) + h + r) for g in [np.linspace(a, b, max(2, round((b - a)/.5) + 1))] for p, q in zip(g, g[1:])]
        for y in np.arange(a + .08, b, .125): bar(G, X - .011, X + .011, y - .011, y + .011, z(y) + .36, z(y) + .36, z(y) + 1.09, z(y) + 1.09)
    def wall(x, half, y0, y1, a, b, col):      # free-standing: both sides block by block, ends, coping; top a at y0, b at y1
        g = lambda y: float(np.interp(y, (y0, y1), (a, b)))
        for s in (-1, 1): blocks(x + s*half, s, y0, y1, lambda y: 19.6, g, .3, .62, col)
        for y, e in ((y0, -1), (y1, 1)): v = [(x - e*half, y, 19.6), (x + e*half, y, 19.6), (x + e*half, y, g(y)), (x - e*half, y, g(y))][::-1]; S.extend([(v[0], v[1], v[2]), (v[0], v[2], v[3])]); C.extend([np.array(col)]*2)
        bar(S, x - half - .08, x + half + .08, y0 - .08, y1, a, b, a + .12, b + .12)
    wall(239.85, .2, -286., -269.2, 22.15, 25.4, GREY)      # the high wall between the upper street and the lane (23, right)
    n = len(S); a, b = map(np.array, place.HILL); L = np.linalg.norm(b - a); e = (a - b)/L; o = np.array([e[1], -e[0]]); wall(-place.HILL_W/2, place.HILL_W/2, 0, L, place.HILL_TOP, place.HILL_TOP, GREY); S[n:] = [[(*(b + o*x + e*y), z) for x, y, z in t] for t in S[n:]]      # its return along the end of the lane, along the outline
    S, G = np.array(S, float), np.array(G, float); return S, np.stack([S[..., 0] + S[..., 1], -S[..., 2]], -1), G, np.array(C)
def gate(H):
    """The vaulted stair passage under house w96313049: a stone arch at both ends, walls and vault between -> triangles, uv, colours."""
    D = json.loads((H / 'data/gate.json').read_text()); P = np.array(D['ends']); r = D['w']/2 - .02; F = [next(f for f in json.loads((H / 'data/houses.json').read_text()) if 'open' in f and f['id'].startswith('w96313049') and np.linalg.norm(np.cross(np.r_[np.subtract(f['b'], f['a']), 0], np.r_[p - f['a'], 0]))/math.dist(f['a'], f['b']) < .3) for p in P]; T, C = [], []
    tan = [np.subtract(f['b'], f['a'])/math.dist(f['a'], f['b']) for f in F]; out = [np.array([t[1], -t[0]]) for t in tan]; tan[1] = -tan[1]      # both run the same way across
    g = np.linspace(0, np.pi, 21); S = np.array([(1, -.5), (1, .8), *zip(np.cos(g), 2.1 + .85*np.sin(g)), (-1, .8), (-1, -.5)]); S[:, 0] *= r
    m = np.maximum(np.abs(np.cos(g)), np.abs(np.sin(g))); O = np.array([(1.5, -.5), (1.5, .8), *zip(1.5*np.cos(g)/m, 2.1 + 1.35*np.sin(g)/m), (-1.5, .8), (-1.5, -.5)])
    def quad(a, b, c, d, toward, col):
        v = [np.array(q, float) for q in (a, b, c, d)]; n = np.cross(v[1] - v[0], v[2] - v[0]) + np.cross(v[2] - v[0], v[3] - v[0]); v = v if n @ (np.array(toward) - np.mean(v, 0)) > 0 else v[::-1]; T.extend(((v[0], v[1], v[2]), (v[0], v[2], v[3]))); C.extend([np.array(col)]*2)
    at = lambda i, q, o: np.r_[P[i] + tan[i]*q[0] + out[i]*o, D['z'][i] + q[1]]; rnd = np.random.default_rng(5); n = 10
    ring = [[(1 - k/n)*at(0, q, .17) + k/n*at(1, q, .17) for q in S] for k in range(n + 1)]
    for k in range(n):
        mid = (ring[k][12] + ring[k + 1][12])/2 - (0, 0, 1.6); dark = 1 - .45*math.sin(math.pi*(k + .5)/n)
        for j in range(len(S) - 1): quad(ring[k][j], ring[k + 1][j], ring[k + 1][j + 1], ring[k][j + 1], mid, np.array((.40, .365, .30) if j in (0, len(S) - 2) else (.50, .47, .40))*dark*rnd.uniform(.93, 1.05))
    for i in (0, 1):
        for j in range(len(S) - 1):
            e = P[i] + out[i]*9; e = np.r_[e, D['z'][i] + 1.5]; c = np.array((.40, .365, .30))*rnd.uniform(.85, 1.1); quad(at(i, S[j], .17), at(i, S[j + 1], .17), at(i, O[j + 1], .17), at(i, O[j], .17), e, c)
            quad(at(i, O[j], .17), at(i, O[j + 1], .17), at(i, O[j + 1], -.1), at(i, O[j], -.1), at(i, (O[j] + O[j + 1])*(.75, .5) + (0, 1.5 if O[j][1] > 2.2 else O[j][1]/2) + (O[j] + O[j + 1])*(.5, .25), 0), c)
    T = np.array(T); return T, np.stack([T[..., 0] + T[..., 1], -T[..., 2]], -1), np.array(C)
if __name__ == '__main__':
    import pathlib
    from PIL import Image, ImageDraw
    W, *_ = stone(pathlib.Path(__file__).resolve().parent); n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; d = np.array([-.716, -.698]); q = np.array([-.698, .716]); im = Image.new('RGB', (1000, 1000), (205, 200, 190)); D = ImageDraw.Draw(im); a = W[..., :2] - [247.34, -497.77]; u, o = a @ d, a @ q
    for i in np.argsort(o.mean(1)):
        f = n[i, :2] @ q; s = max(0, .55*f + .3*n[i, 2] + .25*(n[i, :2] @ d)); D.polygon([(30 + x*48 + y*14, 985 - (z - 1.6)*48 - y*14) for x, y, z in zip(u[i], o[i], W[i, :, 2])], fill=tuple(int(90 + 150*s) for _ in range(3)) if f > -.35 else (255, 0, 255))
    im.save(pathlib.Path(__file__).parent / 'cache/church.png'); print(len(W), 'triangles')
