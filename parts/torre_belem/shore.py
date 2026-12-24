# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Footbridge, arc of steps, quays on both sides, sand of the cove (heights from the laser), low walls in the water and rocks. Outlines: map; see NOTES.md."""
from shapes import *
from bastion import RIM, SKIRT
MID = (.72, -18.35); E0, W0 = 44., 130.                                                   # centre of the arc; the steps lie between these angles
QUAY, WALK = -6.6, -7.88
COPING = L([(0, QUAY - .30), (.09, QUAY - .26), (.09, QUAY + .02), (.06, QUAY + .05), (-1.3, QUAY + .05), (-1.3, QUAY - .02)], [(0, QUAY), (.05, QUAY + .05), (-1.3, QUAY + .05), (-1.3, QUAY - .02)])
polar = lambda r, a: (MID[0] + r * math.cos(math.radians(a)), MID[1] + r * math.sin(math.radians(a)))
BRIDGE = [(48., 31.5, -7.85), (26.3, 4.4, -7.85), (12.3, 3.6, -7.65)]
RIM_E = [(48.0, 20.9), (48.5, 18.1), (49.3, 15.3), (51.2, 12.9), (54.0, 10.4), (58.3, 9.1), (62.0, 8.2), (73.3, 10.6)]                  # edges of the quays: laser, about 25 cm
RIM_W = [(-41.5, 25.4), (-41.0, 22.4), (-40.4, 19.0), (-40.7, 15.4), (-41.2, 11.8), (-42.5, 8.4), (-44.8, 5.5), (-47.2, 2.9), (-49.8, .3), (-53.2, -2.0), (-57.0, -3.1), (-60.0, -4.0), (-67.9, -6.7), (-76.4, -8.6)]
TOE_W = [(-39.2, 25.7), (-38.7, 22.5), (-38.1, 18.9), (-38.3, 15.1), (-38.9, 11.1), (-40.5, 7.3), (-43.2, 4.1), (-45.4, 1.3), (-48.4, -1.4), (-52.5, -4.1), (-56.6, -5.4), (-59.4, -6.2), (-67.2, -9.0), (-75.8, -10.9)]
LAWN = [polar(78, 135.2), (-49.3, 31.9), (-47.2, 29.0), (-45.3, 25.2), (-45.0, 22.1), (-44.8, 19.1), (-45.4, 13.4), (-47.1, 10.1), (-48.9, 7.1), (-54.9, 12.0), (-60.0, 8.3), (-61.6, 7.8), (-60.9, 5.3), (-65.5, 3.9), (-74.8, 1.4)]      # map
BUNKER = [(-64.6, 2.2), (-68.4, 1.1), (-67.8, -2.4), (-67.0, -3.9), (-65.2, -4.4), (-63.8, -3.2), (-63.6, -1.4)]      # map: disused, 3 m high; no photo found, so only a plain concrete box
WEIRS = [[(12.6, 7.0), (17.0, 4.9), (20.2, 4.5), (21.3, 3.7), (21.7, 2.4), (21.5, -.1), (21.8, -2.2), (22.8, -3.9), (24.5, -5.4), (26.8, -6.6), (29.8, -6.9), (33.4, -6.2), (60.6, 5.3), (59.9, 8.1)], [(-53.6, -3.9), (-27.8, 5.3), (-25.1, 5.8), (-22.3, 5.5), (-19.8, 4.2), (-14., -1.5), (-12.6, -2.9)]]
def offset(p, d):
    p = np.asarray(p, float); t, a, k = sides(np.c_[p[:, :2], np.zeros(len(p))], False); q = p.copy(); q[:, :2] += a[:, :2] * (k * d)[:, None]; return q
def beam(m, a, b, w, h, mat, tint=WHITE):
    """Timber between two points; h upwards, w across."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.linalg.norm(d); d /= n; s = np.cross(d, (0, 0, 1.)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > .1 else np.array((1., 0, 0)); u = np.cross(s, d); c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; o = (a[0] * 7.3 + a[1] * 3.1) % 1
    v = [p + s * x + u * y for p in (a, b) for x, y in c]
    for i in range(4): j = (i + 1) % 4; e = w if i % 2 == 0 else h; m.add([v[i], v[j], v[4 + j], v[4 + i]], [[0, 1, 2, 3]], mat, tint=tint, uv=[(o, 0), (o + e, 0), (o + e, n), (o, n)])
    m.add(v, [[3, 2, 1, 0], [4, 5, 6, 7]], mat, tint=tint)
def paling(m, line, step=2.05, ends=True):
    """Railing: thick posts with slanted tops and two weathered rails (photos 104, 170)."""
    p = walk(line, step, False); r = np.random.default_rng(int(abs(p[0][0] * 10)) + 1)
    for i, q in enumerate(p):
        if FAR and i % 2: continue
        beam(m, q + (0, 0, -.25), q + (r.uniform(-.02, .02), r.uniform(-.02, .02), .97 + r.uniform(-.035, .045)), r.uniform(.10, .13), .11, 'rail', times(WHITE, r.uniform(.55, 1)))
    q = p if not FAR else np.asarray(line, float)
    for a, b in zip(q, q[1:]):
        for z, h in ((1.0, .055), (.50, .09)): beam(m, a + (0, 0, z), b + (0, 0, z), .15 if z == 1. else .055, h, 'rail', times(WHITE, r.uniform(.8, 1)))
def pile(m, x, y, z0, z1, r=.16):
    lathe(m, [(r, z0), (r, -9.6), (r, -8.9), (r * .97, z1)] if not FAR else [(r, z0), (r, z1)], (x, y, 0), 'deck', L(10, 5), times(WHITE, .8)); m.t[-L(40, 10):] = [(.10, .12, .07)] * (L(40, 10) // 2) + ([(.13, .14, .085)] * L(10, 0) if not FAR else []) + [(.27, .235, .20)] * L(10, 5)
def planks(m, r0, r1, l0, l1, n, s0, seed):
    """Deck of one straight piece: single uneven boards with gaps and ragged ends (photo 170)."""
    if FAR: m.add([r0, r1, l1, l0], [[0, 1, 2, 3]], 'deck', uv=[(s0 / 2, 0), ((s0 + n) / 2, 0), ((s0 + n) / 2, 1), (s0 / 2, 1)]); return
    g = np.random.default_rng(170 + seed); side = (r0 - l0) / np.linalg.norm(r0 - l0); N = round(n / .19)
    for j in range(N):
        t0, t1 = j / N, (j + 1) / N - .014 / n; e0, e1 = g.uniform(-.02, .07, 2); up = np.array((0, 0, g.uniform(-.007, .009))); k = int(g.integers(14)); u0, u1 = (k + .1) / 14, (k + .9) / 14; v = g.random()
        m.add([r0 + (r1 - r0) * t0 + side * e0 + up, r0 + (r1 - r0) * t1 + side * e0 + up, l0 + (l1 - l0) * t1 - side * e1 + up, l0 + (l1 - l0) * t0 - side * e1 + up], [[0, 1, 2, 3]], 'deck', tint=times((1, .98, .95), g.uniform(.6, 1.08)), uv=[(u0, v), (u1, v), (u1, v + 1), (u0, v + 1)])
def bridge(m):
    c = np.array(BRIDGE); l, r = offset(c, -1.0), offset(c, 1.0)
    for i in range(len(c) - 1):
        n = np.linalg.norm(c[i + 1] - c[i]); s0 = sum(np.linalg.norm(c[j + 1] - c[j]) for j in range(i)); planks(m, r[i], r[i + 1], l[i], l[i + 1], n, s0, i); m.add([q - (0, 0, .05) for q in (r[i], r[i + 1], l[i + 1], l[i])], [[3, 2, 1, 0]], 'deck', tint=(.35, .33, .3))
        for q in (l, r): beam(m, q[i] - (0, 0, .16), q[i + 1] - (0, 0, .16), .10, .26, 'deck', (.92, .92, .90))
        if not FAR: [beam(m, l[i] * (1 - k) + r[i] * k - (0, 0, .18), l[i + 1] * (1 - k) + r[i + 1] * k - (0, 0, .18), .10, .22, 'deck', (.5, .48, .45)) for k in (.33, .67)]
        N = max(2, round(n / L(3.0, 4.4))); d = (c[i + 1] - c[i]) / n
        for j in range(1 if i else 0, N):
            t = (j + .5) / N; a, b = l[i] * (1 - t) + l[i + 1] * t, r[i] * (1 - t) + r[i + 1] * t; e = (b - a) / np.linalg.norm(b - a); beam(m, a - e * .25 - (0, 0, .40), b + e * .25 - (0, 0, .40), .16, .24, 'deck', (.45, .42, .38)); [pile(m, *(q + e * s)[:2], -11.7, q[2] - .5) for q, s in ((a, .12), (b, -.12))]
    paling(m, [tuple(q) for q in offset(c, .93)]); paling(m, [tuple(q) for q in offset(c, -.93)][:-1] + [(12.35, 2.65, -7.65)])      # north, and south as far as the landing
    g = [(7.05, 1.4, -7.62), (7.05, -2.85, -7.45), (9.75, -2.85, -7.45), (9.75, 1.4, -7.62)]; m.add(g, [[0, 1, 2, 3]], 'deck', tint=(.62, .56, .50), uv=[(p[1] / 2, p[0] / 2) for p in g]); beam(m, (9.72, 1.4, -7.78), (9.72, -2.85, -7.61), .10, .26, 'deck'); m.add([(x, y, z - .06) for x, y, z in g], [[3, 2, 1, 0]], 'deck', tint=(.3, .28, .26))              # gangway to the door
    paling(m, [(12.35, 2.45, -7.65), (12.35, 1.50, -7.65), (9.66, 1.50, -7.62), (9.66, -2.70, -7.46)], 1.45)
def steps(m):
    """Boundaries of all treads: a side line, an arc and a side line; between two of them lies a tread."""
    N = L(64, 18)
    def edge(r, e, w, r0): return [polar(r0 + (r - r0) * i / 2, e) for i in range(2)] + [polar(r, a) for a in np.linspace(e, w, N)] + [polar(r + (r0 - r) * (i + 1) / 2, w) for i in range(2)]
    def tread(a, b, z, z0, g=1.):
        k = len(a); A = [(*p, z) for p in a]; B = [(*p, z) for p in b]; r = np.random.default_rng(int(z * -1000)); e = np.arange(0, k + 3, 3); w = np.interp(np.arange(k), e, r.uniform(.80, 1.02, len(e))) if not FAR else np.ones(k); C = A; tone = lambda c: [times(times(c, g), x) for x in w]; F = [[i, i + 1, k + i + 1, k + i][::-1] for i in range(k - 1)]
        if not FAR:                                                    # worn nosing: the front edge has sunk and is rounded off
            C = [tuple(np.array(p) + (np.array(q) - p) * .05 / max(.2, math.dist(p, q))) for p, q in zip(A, B)]; A = [(x, y, z - .012 - q) for (x, y, _), q in zip(A, r.uniform(.004, .020, k))]; m.add(A + C, F, 'steps', True, tone((.72, .69, .62)) + tone((.84, .82, .77)))
        m.add(C + B, F, 'steps', tint=tone(L((.84, .82, .77), (.94, .92, .88))) + tone(L((.54, .52, .46), (.94, .92, .88))))      # dirt gathers at the back
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(a), axis=0).T))] / 3; m.add([(*p, z0) for p in a] + A, [[i, k + i, k + i + 1, i + 1] for i in range(k - 1)], 'steps', tint=times((.74, .72, .67), g), uv=[(x, 0) for x in s] + [(x, (z - z0) / 3) for x in s])
    n = L(8, 3); up = [edge(73 + 5 * i / n, E0 - .55 * 8 / n * i, W0 + .55 * 8 / n * i, 62.) for i in range(n + 1)]; h = (QUAY - .02 - WALK) / n
    for i in range(n):
        tread(up[i], up[i + 1], WALK + h * (i + 1), WALK + h * i, .82 + .18 * i / n)
        for j in (0, -1): a, b = up[i][j], up[i + 1][j]; z = WALK + h * (i + 1); m.add([(*a, -10.6), (*b, -10.6), (*b, z), (*a, z)], [[0, 1, 2, 3][::-1 if j == 0 else 1]], 'steps', tint=(.7, .68, .62))
    k = L(5, 2); lo = [[polar(64.2 + 3.8 * i / k, a) for a in np.linspace(E0, W0, N)] for i in range(k)] + [[polar(73, a) for a in np.linspace(E0, W0, N)]]
    for i in range(k): z = WALK - .15 * 5 / k * (k - 1 - i); tread(lo[i], lo[i + 1], z, z - .15 * 5 / k if i else -10.4, .62 + .18 * i / k)
    for a in (E0, W0): p, q = polar(62, a), polar(64.2, a); r = polar(68, a); m.add([(*p, -10.6), (*r, -10.6), (*r, WALK), (*p, WALK)], [[0, 1, 2, 3][::1 if a == E0 else -1]], 'steps', tint=(.7, .68, .62)) if a == E0 else None
    return up[-1]
def quays(m):
    a = E0 - 4.4; p = [polar(78, x) for x in np.linspace(math.degrees(math.atan2(RIM_E[-1][1] - MID[1], RIM_E[-1][0] - MID[0])) + .3, a, 5)] + [polar(62, a)] + RIM_E; plate(m, p, QUAY, 'steps', (.50, .50, .49)); line = [polar(62, a)] + RIM_E
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(line), axis=0).T))]; k = len(line); rows = [(-11.7, (.22, .23, .17)), (-9.7, (.26, .27, .19)), (-9.0, (.62, .55, .42)), (-8.4, (.93, .90, .84)), (QUAY, WHITE)]
    for (z0, t0), (z1, t1) in zip(rows, rows[1:]): m.add([(*q, z0) for q in line] + [(*q, z1) for q in line], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'steps', tint=[t0] * k + [t1] * k, uv=[(x / 3, z0 / 3) for x in s] + [(x / 3, z1 / 3) for x in s])
    skirt(m, line, COPING, 'steps')      # flat pale coping, no parapet (photos 166, 169, laser)
    for a in (E0, W0): e = a + (-4.4 if a == E0 else 4.4); plate(m, [polar(62, e - 1), polar(79, e - 1), polar(79, e + 1), polar(62, e + 1)], QUAY - .045, 'steps', (.8, .78, .74))      # closes the joint between quay and steps
    a = W0 + 4.4; edge = LAWN[::-1]; rim = [polar(62, a)] + RIM_W; plate(m, rim + [polar(78, 172.4)] + edge + [polar(78, a)], QUAY, 'steps', (.86, .85, .83))      # paved strip between lawn and river
    plate(m, LAWN + [polar(78, x) for x in np.linspace(163, 136, 6)], QUAY + .04, 'sand', (.23, .42, .20))
    A, B = np.array(rim), np.array([(-41., 28.)] + TOE_W); k = len(A); s = np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))] / 3.2
    for t0, t1, c0, c1 in ((0, .55, (.92, .88, .78), (.85, .78, .62)), (.55, 1, (.70, .68, .52), (.42, .44, .34)), (1, 1.22, (.42, .44, .34), (.30, .32, .25))):
        q0, q1 = A + (B - A) * t0, A + (B - A) * t1; m.add([(*q, QUAY - 4.2 * t0) for q in q0] + [(*q, QUAY - 4.2 * t1) for q in q1], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)], 'skirt', tint=[c0] * k + [c1] * k, uv=[(x, -1.9 * t0) for x in s] + [(x, -1.9 * t1) for x in s])
    skirt(m, rim[::-1], COPING, 'steps')
    skirt(m, ccw(BUNKER) + ccw(BUNKER)[:1], [(0, QUAY - .1), (.0, QUAY + 2.6), (.18, QUAY + 2.6), (.18, QUAY + 2.95)], L('crust', 'steps'), (.72, .74, .76)); plate(m, BUNKER, QUAY + 2.95, L('crust', 'steps'), (.55, .55, .52))
def within(u, v, poly):
    r = np.zeros(np.shape(u), bool); p = np.array(poly)
    for (a, b), (c, d) in zip(p, np.roll(p, -1, 0)): r ^= ((b > v) != (d > v)) & (u < (c - a) * (v - b) / (d - b + 1e-12) + a)
    return r
def heights():
    """Bed of the cove: laser ground, 50 cm grid; what the scanner saw as water becomes bed."""
    d = np.load(HERE / 'cache/laser.npz'); return d['g'], float(d['x0']), float(d['y1']), float(d['step'])
def bed(u, v, G=[]):
    from place import world
    if not G: G.extend(heights())
    g, x0, y1, s = G; x, y = world(np.asarray(u, float), np.asarray(v, float)); i, j = np.clip((y1 - y) / s, 0, g.shape[0] - 2), np.clip((x - x0) / s, 0, g.shape[1] - 2); a, b = i.astype(int), j.astype(int); fi, fj = i - a, j - b
    z = np.nan_to_num(g[a, b] * (1 - fi) * (1 - fj) + g[a + 1, b] * fi * (1 - fj) + g[a, b + 1] * (1 - fi) * fj + g[a + 1, b + 1] * fi * fj, nan=-10.3); z = np.minimum(z, -8.15)
    w = np.array(WEIRS[0][:12]); z = np.where(np.asarray(u) > 6, np.minimum(z, -9.85 + 1.7 * np.clip((v - np.interp(u, w[:, 0], w[:, 1]) + .3) / 1.2, 0, 1)), z)      # the scanner hit the footbridge there, not the ground
    pool = np.clip((u - 12.5) / 5, 0, 1) * np.clip((-8.6 - z) / .8, 0, 1); z = np.where(z < -10.15, -10.9, z) - 1.1 * pool + .035 * np.sin(u * 1.1 + 2 * np.sin(v * .3)) * np.sin(v * .9 + np.sin(u * .5))
    z = z - .3 * np.clip(np.sin(u * .55 + 2 * np.sin(v * .37)) * np.sin(v * .62 + 1.6 * np.sin(u * .41)) * 2.6 - 1.2, 0, 1) * np.clip((-9.45 - z) / .3, 0, 1)      # thin pools on the flat sand (photos 34, 99)
    away = np.hypot(np.maximum(np.maximum(12.6 - u, u - 18.3), 0), np.maximum(np.maximum(1.7 - v, v - 3.5), 0)); return np.where((np.asarray(u) > 11) & (away < 2.6), np.maximum(z, -9.55 - .16 * np.clip(np.asarray(u) - 14, 0, 9) - .55 * away), z)      # the old stairs stand on ground, not over water (photos 34, 109)
def sand(m):
    s = L(1.0, 3.2); U, V = np.arange(-60, 61.5, s), np.arange(-46, 48, s); u, v = np.meshgrid(U, V); z = bed(u, v)
    if not FAR: z = (z + np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 5
    far_out = np.hypot(u, v + 14) > 52; keep = (np.hypot(u - MID[0], v - MID[1]) < 67) & ~(far_out & (z < -10.6)); inside = (np.abs(u) < 11.5) & (v < -5) & (v > -27); poly = [polar(63, x) for x in np.linspace(E0 - 5, W0 + 5, 30)]; W = len(U)
    in_quay = within(u, v, [polar(62, E0 - 4.4)] + RIM_E + [(80, 40)]) | within(u, v, [tuple((np.array(a) + b) / 2) for a, b in zip(RIM_W, TOE_W)] + [(-80, 40)]); z = np.where(in_quay, np.minimum(z, -9.95), z)      # ends inside the wall, below its foot
    wet = np.clip((-9.2 - z) / .7, 0, 1); T_ = np.stack([1 - .46 * wet, 1 - .44 * wet, 1 - .38 * wet], 2) * (1 - .06 * np.sin(u * .21 + 1.3) * np.sin(v * .17))[..., None]; near = np.clip(1.4 - np.hypot(np.maximum(np.maximum(6.5 - u, u - 16.5), 0), np.maximum(np.maximum(-30 - v, v - 6), 0)) / 2.2, 0, 1)[..., None]; T_ = T_ * (1 - near * (1 - np.array((.36, .39, .36)))); q = np.sin(u * .37 + 2.1 * np.sin(v * .23)) * np.sin(v * .41 + 1.7 * np.sin(u * .29)) + .45 * np.sin(u * 1.3 + v * .7) * np.sin(v * 1.1 - u * .5); edge = np.clip((-9.72 - z) / .1, 0, 1)[..., None]; T_ = T_ * (1 - edge * (1 - np.array((.55, .55, .52)))); weed = (np.clip((q - .35) * 2.5, 0, 1) * np.clip((-9.1 - z) / .3, 0, 1))[..., None]; T_ = T_ * (1 - weed * (1 - np.array((.50, .66, .34)))); T_ = T_ * (.82 + .14 * np.sin(u * .83 + v * .47) * np.sin(v * .71 - u * .31) + .08 * np.sin(u * 2.3 - v * 1.1) * np.sin(v * 1.9 + u * .9))[..., None]; green = np.clip((-10.3 - z) / .3, 0, 1)[..., None]; T_ = T_ * (1 - green) + np.array((.30, .33, .22)) * green
    f = [[i * W + j, i * W + j + 1, i * W + W + j + 1, i * W + W + j] for i in range(len(V) - 1) for j in range(W - 1) if keep[i, j] and keep[i + 1, j + 1] and not (inside[i, j] and inside[i + 1, j + 1]) and not (in_quay[i, j] and in_quay[i + 1, j + 1])]
    m.add(np.stack([u, v, z], 2).reshape(-1, 3).tolist(), f, 'sand', True, T_.reshape(-1, 3).tolist(), (np.stack([u, v], 2) / 3).reshape(-1, 2).tolist())
def reef(u, v):
    """How far inside the rubble fields a point is, about 0 at the edge and 1 well inside: outside both low walls and round the foot of the bastion (photos 32, 109)."""
    u, v = np.asarray(u, float), np.asarray(v, float); e, w = np.array(WEIRS[0]), np.array(WEIRS[1][::-1]); line = lambda p: np.interp(u, *p[np.argsort(p[:, 0])].T)
    n = 2.2 * np.sin(u * .23 + 1) + 1.6 * np.sin(u * .61 + v * .3); east = np.minimum.reduce([(line(e[4:-1]) - v) / 1.2, (v + 41 - .20 * (u - 14) + n) / 9, (57 - u) / 6, (u - 12.5) / 1.])
    west = np.minimum.reduce([(line(w) - v) / 1.2, (v + 24 + .12 * (u + 14) + n) / 8, (u + 52) / 6, (-12.5 - u) / 1.]); south = np.minimum.reduce([(v + 41 + n) / 6, (14.5 - np.abs(u)) / 1.5, (-33. - v) / 2.]); return np.clip(np.maximum.reduce([east, west, south]), -1, 1)
def hollow(u, v): return .42 * np.clip(np.sin(u * .55 + 1.7 * np.sin(v * .31)) * np.sin(v * .72 + 1.3 * np.sin(u * .27 + 2)) * 2.2 - .75, 0, 1)      # basins that keep their water at low tide (photos 32, 105)
def corner(u, v): return 1 - np.hypot((u - 13.5) / 7.5, (v - 8.) / 7.) + .10 * np.sin(u * 1.3 + 1) + .10 * np.sin(v * 1.1 + u * .4)
def rubble(m):
    """The stones between the boulders: one bumpy skin, pools in the hollows."""
    s = L(.42, 2.4); U, V = np.arange(-56, 60, s), np.arange(-44, 8, s); u, v = np.meshgrid(U, V); r = np.random.default_rng(7); d = reef(u, v); h = r.random(u.shape); big = np.sin(u * .9 + 2 * np.sin(v * .5)) * np.sin(v * 1.1 + np.sin(u * .7)); z = -11.0 + 1.13 * np.clip(d + .15, 0, 1) + L(.07, .30) * (h - .5) + .16 * big - hollow(u, v)
    u, v = u + (r.random(u.shape) - .5) * s * .7, v + (r.random(u.shape) - .5) * s * .7; g = L(.17 + .06 * r.random(u.shape), .32 + .34 * r.random(u.shape)); W = len(U); k = d > -.15; inner = (np.abs(u) < 11.5) & (v > -31)
    f = [q for i in range(len(V) - 1) for j in range(W - 1) if k[i, j] and k[i + 1, j + 1] and not (inner[i, j] and inner[i + 1, j + 1]) for a in [i * W + j] for q in ([a, a + 1, a + W + 1], [a, a + W + 1, a + W])]; m.add(np.stack([u, v, z], 2).reshape(-1, 3).tolist(), f, 'cobble', not FAR, [(x, x * .97, x * .92) for x in g.ravel()], (np.stack([u, v], 2) / 3).reshape(-1, 2).tolist())
    s = L(.5, 2.); U, V = np.arange(6, 23, s), np.arange(-3, 19, s); u, v = np.meshgrid(U, V); d = corner(u, v); z = bed(u, v) + .09 * np.clip(d * 3, -1.2, 1) + L(.05, 0) * (r.random(u.shape) - .5); W = len(U)      # stones at the north-east foot (photo 152)
    f = [[a, a + 1, a + W + 1, a + W] for i in range(len(V) - 1) for j in range(W - 1) if max(d[i, j], d[i + 1, j + 1], d[i + 1, j], d[i, j + 1]) > -.3 and not (U[j] < 12 and V[i] < 6) for a in [i * W + j]]; m.add(np.stack([u, v, z], 2).reshape(-1, 3).tolist(), f, 'cobble', True, WHITE, (np.stack([u, v], 2) / 3).reshape(-1, 2).tolist())
def rocks(m):
    """Far version: dark boulders half sunk in the rubble. Near version: stones() instead."""
    if not FAR: return
    r = np.random.default_rng(2022)
    def stone(x, y, z, k):
        s, g = (4, 3); t = Mesh(); ball(t, (0, 0, 0), 1, 'rock', s, g); v = np.array(t.v); q = r.normal(0, 1, (9, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; d = np.minimum(1.25, (r.uniform(.62, 1., 9) / np.maximum(v @ q.T, .05)).min(1))
        v = v * d[:, None] * (k * r.uniform(.8, 1.3), k * r.uniform(.7, 1.1), k * r.uniform(.5, .8)); w = r.uniform(0, T); c, s_ = math.cos(w), math.sin(w); g = r.uniform(.55, 1); m.add([(x + a * c - b * s_, y + a * s_ + b * c, z + e) for a, b, e in v], t.f, 'rock', False, (g, g * .98, g * .94))
    n = 95
    while n:
        x, y = r.uniform(-54, 58), r.uniform(-44, 7); d = float(reef(x, y))
        if d < r.uniform(.05, 1.1) or abs(x) < 14.3 and y > -36 + max(0, abs(x) - 5) * .85: continue
        k = min(.95, .13 + r.exponential(.13)) * 2.1; stone(x, y, -11.0 + 1.13 * min(1, d + .15) + r.uniform(-.05, .2) + .2 * k, k); n -= 1
    for _ in range(10): x = r.uniform(12.8, 21) if r.random() < .6 else r.uniform(-9.5, 12); y = r.uniform(-2, 1.2) if x > 12 else 7.6 + abs(r.normal(0, .5)); stone(x, y, float(bed(x, y)) + .02, min(.4, .07 + r.exponential(.07)) * 1.8)
TYPES = (4, 4, 3)                                                                         # worn stones: large (108 triangles), middle (48), small (20)
def lump(r, level):
    """Corners and faces of a worn boulder: a rounded box (level 2, 1) or twelve-cornered pebble (0), knocked about, with a few broad broken faces."""
    if level:
        n = level + 1; P, F, seen = [], [], {}
        def put(p):
            k = tuple(np.round(p, 4))
            if k not in seen: seen[k] = len(P); P.append(p / np.linalg.norm(p))
            return seen[k]
        for ax in range(3):
            for s in (-1., 1.):
                for i in range(n):
                    for j in range(n):
                        q = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): p = np.zeros(3); p[ax] = s; p[(ax + 1) % 3] = 2 * a / n - 1; p[(ax + 2) % 3] = 2 * b / n - 1; q.append(put(p))
                        q = q if s > 0 else q[::-1]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        P = np.array(P); P /= ((P ** 4).sum(1) ** .25)[:, None] ** .8
    else:
        g = (1 + 5 ** .5) / 2; P = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float); P /= np.linalg.norm(P, axis=1)[:, None]
        F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
    P = P * r.uniform(.75, 1.25, 3)
    for q in r.normal(0, 1, (6, 3)): q /= np.linalg.norm(q); P = P - np.clip(P @ q - r.uniform(.55, .85), 0, None)[:, None] * q * .85
    return P * (1 + r.normal(0, .13, len(P)))[:, None], F
def broken(i):
    """One loose stone about 2 m across (photos 32, 105): rounded and worn, wet and nearly black."""
    r = np.random.default_rng(3300 + i); level = 2 if i < TYPES[0] else 1 if i < TYPES[0] + TYPES[1] else 0; P, F = lump(r, level); m = Mesh(); k = r.uniform(0, T, 3)
    g = np.clip(.95 + .22 * np.sin(P[:, 0] * 3 + k[0]) * np.sin(P[:, 1] * 4 + k[1]) + .25 * P[:, 2], .6, 1.25); m.add(P.tolist(), F, 'rock', True, [(x, x, x) for x in g]); return m
def stones():
    """Every loose stone of the shore as a copy of one of the types: [type, u, v, z, turn, size u, v, z, red, green, blue]. Photos 32, 105: black, packed, 10 cm to 1.5 m; pale pebbles at the north-east foot (152)."""
    r = np.random.default_rng(2022); rows = []
    def put(x, y, z, k, tone, hue): i = int(r.integers(TYPES[0])) if k > .34 else TYPES[0] + int(r.integers(TYPES[1])) if k > .16 else TYPES[0] + TYPES[1] + int(r.integers(TYPES[2])); rows.append([i, x, y, z, r.uniform(0, T), k * r.uniform(.8, 1.35), k * r.uniform(.65, 1.05), k * r.uniform(.5, .95), *(tone * h for h in hue)])
    HUE = ((.96, .97, .99), (.88, .95, 1.04), (.93, .99, .90), (1.0, .97, .94)); n = 7000; tries = 0
    while n and tries < 90000:
        tries += 1; x, y = r.uniform(-54, 58), r.uniform(-44, 7); d = float(reef(x, y))
        if d < r.uniform(-.05, .75) or abs(x) < 14.3 and y > -36 + max(0, abs(x) - 5) * .85: continue
        k = min(.95, .085 + r.exponential(.11)); tone = r.choice((.22, .36, .55, .9, 1.6), p=(.28, .36, .24, .09, .03)); put(x, y, -11.0 + 1.13 * min(1, d + .15) + .16 * math.sin(x * .9 + 2 * math.sin(y * .5)) * math.sin(y * 1.1 + math.sin(x * .7)) - float(hollow(x, y)) + r.uniform(-.06, .08) + .12 * k, k, tone, HUE[int(r.integers(4))]); n -= 1
    for _ in range(2200):
        x, y = r.uniform(5, 22), r.uniform(-3, 17)
        if corner(x, y) > r.uniform(-.15, .5) and not (x < 12.9 and y < 7.5): k = min(.24, .055 + r.exponential(.045)); put(x, y, float(bed(x, y)) + .05, k, r.uniform(.8, 2.6), HUE[int(r.integers(4))])
    for _ in range(260): x = r.uniform(12.8, 21) if r.random() < .6 else r.uniform(-9.5, 12); y = r.uniform(-2, 1.2) if x > 12 else 7.6 + abs(r.normal(0, .5)); put(x, y, float(bed(x, y)) + .02, min(.4, .07 + r.exponential(.07)), r.uniform(.6, 2.2), HUE[int(r.integers(4))])
    for _ in range(800): x, y = r.uniform(0, 16), r.uniform(-5, 6); put(x, y, float(bed(x, y)) + .04, min(.38, .09 + r.exponential(.07)), r.choice((.45, .65, .9)), HUE[int(r.integers(4))])      # wet dark stone under the bridge by the bastion foot (photo 170)
    return rows
def boulder(m, x, y, z, k):
    """One loose stone as a real shape, for places where the list of copies does not reach."""
    r = np.random.default_rng(int(abs(x * 97 + y * 31) * 10)); t = broken(TYPES[0] + int(r.integers(TYPES[1]))); w = r.uniform(0, T); c, s = math.cos(w), math.sin(w); k = min(k, .45); g = r.uniform(.5, 1.2); m.add([(x + k * (a * c - b * s), y + k * (a * s + b * c), z + .7 * k * d) for a, b, d in t.v], t.f, 'rock', True, (g, g, g * .97))
def weirs(m):
    for w in WEIRS:
        p = np.array([(*q, 0) for q in w]) if FAR else walk([(*q, 0) for q in w], 1.2, False); q = [tuple(x[:2]) for x in p]; skirt(m, q, [(.30, -11.7), (.17, -9.80), (.10, -9.75), (-.10, -9.75), (-.17, -9.80), (-.30, -11.7)], 'skirt', (.34, .34, .31))
        if not FAR: r = np.random.default_rng(32); [boulder(m, x + r.normal(0, .22), y + r.normal(0, .22), -9.84 + r.uniform(-.08, .06), .07 + r.exponential(.07)) for x, y, _ in walk([(*q, 0) for q in w], .42, False)]
def foot(m):
    """Stone apron round the tower's own foot."""
    skirt(m, [(6.8, 1.4), (6.8, 6.8), (-6.8, 6.8), (-6.8, -3.)], [(1.6, -11.7), (.75, -9.35), (.12, -8.62), (0, -8.55)], 'skirt', (.36, .35, .28))
def old_stairs(m):
    """Below the end of the footbridge: stone steps going down east behind a sloping wall, and a second flight north along the small front building (photos 34, 109)."""
    G = (.60, .58, .50); z0, z1 = -8.25, -10.75; n = L(14, 4); h = (z1 - z0) / n
    def flight(u, v, du, dv, wu, wv):      # from (u, v) running along d, as wide as w
        for i in range(n):
            a, b = np.array((u, v)) + np.array((du, dv)) * i / n, np.array((u, v)) + np.array((du, dv)) * (i + 1) / n; w = np.array((wu, wv)); z = z0 + h * (i + 1); g = 1 - .5 * i / n; q = [a, b, b + w, a + w]
            m.add([(*p, z) for p in (q if du * wv - dv * wu > 0 else q[::-1])], [[0, 1, 2, 3]], 'steps', tint=times(G, g)); p = [(*a, z), (*(a + w), z), (*(a + w), z - h), (*a, z - h)]; m.add(p if du * wv - dv * wu > 0 else p[::-1], [[0, 1, 2, 3]], 'steps', tint=times(G, .6 * g))
    m.add([(12.6, 1.6, z0), (14.1, 1.6, z0), (14.1, 4.2, z0), (12.6, 4.2, z0)], [[0, 1, 2, 3]], 'steps', tint=G)
    flight(14.1, 1.7, 4.0, 0, 0, 1.4); flight(12.62, 4.2, 0, 3.3, 1.3, 0)
    for v, s in ((3.1, 1), (3.45, 1), (1.7, -1)):                      # sloping side walls: masonry down into the ground, dark and weedy at its foot
        top = .12 if v != 1.7 else 0; lv = [(-11.9, (.25, .27, .20)), (-10.1, (.28, .30, .21)), (-9.45, (.55, .52, .42)), (-8.9, (.95, .88, .74)), (9, (1., .95, .84))]; hi = lambda x, z: min(z, z0 + top + .1 + (z1 - z0 - .1) * (x - 14.1) / 4.2)
        X = np.linspace(14.1, 18.3, 9); q = [(x, v, hi(x, z)) for z, _ in lv for x in X]; m.add(q, [[i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9][::-s] for i in range(4) for j in range(8) if q[i * 9 + j + 9][2] - q[i * 9 + j][2] > 1e-4], 'skirt', tint=[t for _, t in lv for _ in X], uv=[(a / 3.2, c / 3.2) for a, _, c in q])
    m.add([(14.1, 3.1, z0 + .22), (18.3, 3.1, z1 + .12), (18.3, 3.45, z1 + .12), (14.1, 3.45, z0 + .22)], [[0, 1, 2, 3]], 'steps', tint=times(G, .9)); m.add([(18.3, 1.7, -11.2), (18.3, 3.45, -11.2), (18.3, 3.45, z1 + .12), (18.3, 1.7, z1)], [[0, 1, 2, 3]], 'skirt', tint=(.4, .4, .34))
    m.add([(13.92, 4.2, z0), (13.92, 7.5, z1), (13.92, 7.5, -11.4), (13.92, 4.2, -11.4)], [[0, 3, 2, 1][::-1]], 'skirt', tint=(.5, .5, .43)); m.add([(12.62, 4.2, z0), (13.92, 4.2, z0), (13.92, 4.2, -11.2), (12.62, 4.2, -11.2)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'skirt', tint=(.4, .4, .34)); m.add([(14.1, 1.6, z0), (14.1, 4.2, z0), (14.1, 4.2, -11.2), (14.1, 1.6, -11.2)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'skirt', tint=(.45, .45, .38))
def wrack(m):
    """Seaweed, twigs and pebbles that the tide left on the sand (photos 109, 152)."""
    if FAR: return
    r = np.random.default_rng(109); n = 0
    while n < 620:
        x, y = r.uniform(-36, 42), r.uniform(6, 42); z = float(bed(x, y)); line = abs(z + 9.25 + .12 * math.sin(x * .5))
        if math.hypot(x - MID[0], y - MID[1]) > 60 or z > -8.4 or z < -9.95 or r.random() < min(.97, line * 2.4) or within(x, y, [(-6.8, -40), (12.6, -40), (12.6, 7.5), (-6.8, 7.5)]): continue
        n += 1; a, k = r.uniform(0, T), r.uniform(.10, .34)
        if n % 4 == 0: ball(m, (x, y, z), k * .28, 'rock' if n % 8 else 'trim', 5, 3, (1., .97, .9)); continue
        p = [(x + k * (t * math.cos(a) + .3 * math.sin(3 * t + a)), y + k * (t * math.sin(a) + .3 * math.cos(2 * t)), z + .018 + .02 * r.random()) for t in np.linspace(-1, 1, 4)]; tube(m, p, r.uniform(.008, .02), 'rock', 3, False, (.75, .60, .38), .6)
def pieces(piece): piece('shore_bridge', bridge); piece('shore_steps', steps, quays); piece('shore_sand', sand, lightmap=False); piece('shore_rocks', rubble, rocks, weirs, foot, wrack, lightmap=False); piece('shore_stairs', old_stairs)
