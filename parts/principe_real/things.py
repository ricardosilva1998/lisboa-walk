# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Basin with its glass pyramids, fence and hedge, the two kiosks, two busts and loose benches of Jardim do Príncipe Real -> glb/things.glb, in project coordinates (x east, y north, z up): place it at 0, 0, 0.
Build, needs no Blender:  uv run -q --with numpy --with pillow --with fast-simplification python parts/principe_real/things.py
Pictures with Blender:    /usr/bin/lockf -k parts/principe_real/cache/.blender.lock python3 tools/slot.py blender -b --factory-startup -P parts/principe_real/things.py -- --shot [38 155 163 167 181 south 5]
Plan: data/map.json; heights: data/floor.json (ground.py). Photos 38, 152 to 156, 163 (basin), 167, 181 (kiosks), 5, 49 (busts). Helpers: cedar.py."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cedar; from cedar import *
def ball_(m, p, r, mat='white', tint=(.78, .77, .72), n=10, k=6): return turn(m, [(max(1e-4, r * math.sin(a)), p[2] - r * math.cos(a)) for a in np.linspace(.12, math.pi, k)], n, mat, tint, c=p[:2], smooth=True)
WAYS = {w['id']: np.array(w['line']) for w in json.loads((HERE / 'data/map.json').read_text())['ways'] if w['id'] in (494505293, 160122854, 565877640, 565877633)}
f_ = HERE / 'data/floor.json'; LEVEL = json.loads(f_.read_text())['level'] if f_.exists() else {}
def ring_(k): return WAYS[k][:-1] if np.allclose(WAYS[k][0], WAYS[k][-1]) else WAYS[k]
C = np.array([-690., 503.2]); SHIFT = np.array([*C, LEVEL.get('pond', ground(*C) + .06)]); KN, KS = np.array([-701.47, 587.73]), np.array([-618.58, 487.02]); ZS, ZN = LEVEL.get('kiosks', [ground(*KS) + .06, ground(*KN) + .06])
BUSTS = [((-674.4, 501.4), -5), ((-648.35, 497.9), 185)]                              # shortcut: places guessed on the slabs of the cedar's terrace, move them when a photo tells the place
SEATS = [((-672., 520.12), -68), ((-657.62, 520.5), -127), ((-690., 532.25), -90), ((-712., 540.), -143), ((-720.12, 484.75), 37), ((-666., 484.), 22)]      # on the paths of ground.py, back to a bed, looking over the path
RED, DEEP, TIN, STONE = (.40, .022, .016), (.17, .012, .014), (.40, .47, .52), (.62, .60, .54)
_n, _s = KN - C, KS - C; _b = np.array(BUSTS[0][0]) - C; zn, zs = ZN - SHIFT[2], ZS - SHIFT[2]
VIEWS = {'38': ((-2.5, -13.2, 1.75), (1.5, 0, .35), 28, 1280, 960, .3), '155': ((3, -11.6, 1.9), (-1, 6, .8), 35, 1280, 853, 0), '163': ((-9.5, -14.5, 1.65), (2, 0, .8), 30, 1280, 853, 0), '167': ((*(_n + [5.5, -8.]), zn + 1.6), (*_n, zn + 1.7), 35, 1280, 853, 0), '181': ((*(_n + [-2., -4.6]), zn + 1.5), (*_n, zn + 1.8), 28, 1280, 960, 0), 'south': ((*(_s + [-7., -6.]), zs + 1.6), (*_s, zs + 1.6), 35, 1280, 853, 0), '5': ((*(_b + [2.7, -.6]), .26 + 1.6), (*_b, .26 + 1.25), 40, 853, 1280, .3)}
def floor(x, y): a, b = np.clip(x + C[0] + 860, 0, 378), np.clip(y + C[1] - 360, 0, 358); G = SCAN['ground']; i, j = np.asarray(b).astype(int), np.asarray(a).astype(int); u, v = a - j, b - i; return (G[i, j] * (1 - u) + G[i, j + 1] * u) * (1 - v) + (G[i + 1, j] * (1 - u) + G[i + 1, j + 1] * u) * v + .06 - SHIFT[2]
def offset(P, d):
    """Closed line moved outwards by d (its corners stay corners)"""
    P = np.asarray(P, float); x, y = (P - P.mean(0)).T; P = P if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() > 0 else P[::-1]; e = unit(np.roll(P, -1, 0) - P); n = np.stack([e[:, 1], -e[:, 0]], 1); m = np.roll(n, 1, 0); return P + d * (m + n) / (1 + (m * n).sum(1, keepdims=True))

WATER = .70                                                                           # over the path; the rim's top is at .93
def basin():
    """Rim of long stones: foot, stained wall, fat rounded top (photo 38). shortcut: no floor under the water, it is not seen through"""
    m = Mesh(); P = ring_(494505293) - C; c = np.linspace(-.35, math.pi + .35, 8); prof = [(.40, -.35), (.40, .11), (.36, .15), (.30, .17), (.30, .56), (.33, .60)] + [(.145 + .215 * math.cos(a), .73 + .20 * math.sin(a)) for a in c] + [(-.03, .60), (-.03, .30)]; L = [offset(P, u) for u, z in prof]; rng = np.random.default_rng(3); n, w = 6, len(prof)
    for i in range(8):
        k = (i + 1) % 8
        for j in range(n):
            a, b = (j + (.004 if j else 0)) / n, (j + 1 - (.004 if j < n - 1 else 0)) / n; t = np.array(STONE) * rng.uniform(.26, .40) * [1, rng.uniform(.96, 1.02), rng.uniform(.88, .98)]; m.add([(*(q[i] + (q[k] - q[i]) * s), z) for s in (a, b) for q, (u, z) in zip(L, prof)], [[g * w + h, (g + 1) * w + h, (g + 1) * w + h + 1, g * w + h + 1] for g in (0,) for h in range(w - 1)], 'stone', True, tuple(t))
        q0, q1 = offset(P, .285)[[i, k]]; m.add([(*q0, -.3), (*q1, -.3), (*q1, .80), (*q0, .80)], [[0, 1, 2, 3]], 'stone', False, (.03, .028, .022))      # dark in the joints
    out = kit(m, angle=50.)
    for p in out: z = p['v'][:, 2]; p['c'] = p['c'] * (.42 + .58 * np.clip((z - .02) / .5, 0, 1) ** .7 * (.8 + .4 * np.clip(noise(p['v'] * [1, 1, .15], 4., 5), -.5, .6)))[:, None] * np.where((z > .55)[:, None], [1.12, 1.12, 1.06], 1)      # damp foot, streaks, paler top
    return out
def water(): P = offset(ring_(494505293) - C, .02); v = np.dstack([np.array([[(0, 0), P[i], P[(i + 1) % 8]] for i in range(8)]), np.full((8, 3), WATER)]); return [solid('water', v, v[..., :2] / 4, np.broadcast_to([.050, .042, .016], v.shape))]
def pyramid():
    """Skylight of the reservoir below: milky glass in a pale frame on a dark plate and a short round post"""
    m = Mesh(); turn(m, [(.24, -.2), (.24, .74), (.27, .76)], 12, 'stone', (.50, .47, .40), smooth=True); block(m, -.55, .55, -.55, .55, .74, .79, tint=(.03, .03, .028)); h, z = 1.45, .79; k = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]; pale = (.62, .62, .56)
    for i in range(4): a, b = np.array(k[i]), np.array(k[(i + 1) % 4]); m.add([(*a, z), (*b, z), (0, 0, h)], [[0, 1, 2]], 'white', False, (.50, .54, .46)); tube(m, [(*a, z), (0, 0, h)], .017, 'iron', 4, tint=pale); tube(m, [(*a, z + .015), (*b, z + .015)], .020, 'iron', 4, tint=pale); tube(m, [(*(a + b) / 2, z), (0, 0, h)], .009, 'iron', 3, tint=pale)
    return turn(m, [(.06, h - .07), (.05, h), (.001, h + .10)], 6, tint=(.45, .45, .42))
def nozzle(): m = Mesh(); block(m, -.42, .42, -.42, .42, -.1, .62, 'stone', (.40, .37, .30)); return turn(m, [(.10, .6), (.10, .80), (.13, .84), (.20, 1.05), (.25, 1.12), (.24, 1.14), (.15, 1.10)], 12, tint=(.022, .020, .018), smooth=True)
def level(p): return float(floor(*np.asarray(p, float)))
def fence():
    """Green bars with spear heads, two rails (photos 152, 156)"""
    m = Mesh(); P = offset(ring_(160122854) - C, 0); green = (.014, .056, .036); c = np.array([(math.cos(w), math.sin(w)) for w in (math.pi / 6, math.pi * 5 / 6, math.pi * 1.5)])
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = np.linalg.norm(b - a); n = round(L / .202); za, zb = level(a), level(b)
        for z in (.14, .84): bar(m, (*a, za + z), (*b, zb + z), .035, .022, green)
        for i in range(n):
            p = a + (b - a) * i / n; z = za + (zb - za) * i / n; e = .021 if i % 12 == 0 else .010; m.add([(*(p + e * s * q), z + h) for s, h in ((1, -.12), (1, .93), (2.4, .95)) for q in c] + [(*p, z + 1.08)], [f for k in range(3) for f in ([k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k], [6 + k, 6 + (k + 1) % 3, 9])], 'iron', True, green)
    return m
def hedge():
    """Clipped hedge outside the fence, from the closed corner of the fig's leaf picture and small sprays of it on top, open at the way down into the reservoir"""
    Q = Quads(); O, D, N = [], [], []; r = np.random.default_rng(8); P = offset(ring_(160122854) - C, .55)
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = np.linalg.norm(b - a); n = max(1, round(L / .7)); d = np.array([*(b - a) / L, 0]); s = np.array([d[1], -d[0], 0]); at = lambda t, u, z: np.array([*(a + (b - a) * t), level(a + (b - a) * t) + z]) + s * u
        rows = [[at(j / n, u, z) + r.normal(0, .025, 3) for u, z in ((-.24, -.1), (-.25, .40), (-.16, .58), (.16, .58), (.25, .40), (.24, -.1))] for j in range(n + 1)]
        gap = [bool(np.linalg.norm(a + (b - a) * (j + .5) / n + C - [-705.3, 509.6]) < 1.9) for j in range(n)]
        for j in range(n):
            if gap[j]: continue
            A, B = np.array(rows[j]), np.array(rows[j + 1]); c = rel((.020, .036, .012))
            for i, e in zip(range(5), (-s, Z - s, Z, Z + s, s)): Q.add([A[i], B[i], B[i + 1], A[i + 1]][::-1], unit(e), trees.SOLID, c)
            for q, e, end in ((A[::-1], -d, j == 0 or gap[j - 1]), (B, d, j == n - 1 or gap[(j + 1) % n])):
                if end: Q.add([[q[0], q[1], q[4], q[5]], [q[1], q[2], q[3], q[4]]], e, trees.SOLID, c)
            for _ in range(round(L / n * 26)):
                q = r.uniform(0, 1.6); u, z, e = (-.28, r.uniform(.06, .52), -s) if q < .5 else (.28, r.uniform(.06, .52), s) if q < 1 else (r.uniform(-.2, .2), .61, Z); g = unit(e + r.normal(0, .35, 3)); w = unit(np.cross(g, r.normal(0, 1, 3)) + .5 * Z); O.append(at((j + r.random()) / n, u, z) - w * .15); D.append(w); N.append(g)
    O, D, N = map(np.array, (O, D, N)); l = r.uniform(.34, .48, len(O)); Q.cards(O, D, N, l, l * .95, r.integers(0, 4, len(O)), rel((.036, .066, .020))[None] * r.uniform(.6, 1.25, (len(O), 1)), unit(N + .6 * Z), r.random(len(O)) < .5); return [leaves(Q, 'trees_leaf_fig')]

def kiosk(n, body, roof, red, eave):
    """Refreshment kiosk with n sides: stone foot and counter, red corner posts and lintels, grey roller shutters, a wide tin roof with a zigzag edge, a second small roof with a point, white balls (photos 167, 181). body, roof: from the middle to a side"""
    m = Mesh(); f = math.tan(math.pi / n); k = 1 / math.cos(math.pi / n); half = body * f; H = eave + .22; dark = tuple(.75 * q for q in red); EDGE = (.55, .56, .52); up = eave + .46; u = body * .62; v = u * 1.28
    turn(m, [(body + .16, -.3), (body + .16, .10), (body + .07, .13), (body + .07, .84), (body + .10, .87)], n, 'stone', STONE); turn(m, [(body + .10, .90), (body + .26, .90), (body + .28, .93), (body + .26, .965), (body - .3, .965)], n, 'stone', (.70, .68, .62)); turn(m, [(body - .42, .95), (body - .42, H)], n, tint=(.012, .010, .009))
    for i in range(n):
        w = i * tau / n; X, Y = np.array([math.cos(w), math.sin(w), 0]), np.array([-math.sin(w), math.cos(w), 0]); d = np.array([math.cos(w + math.pi / n), math.sin(w + math.pi / n)]); e = half - .10
        def at(o, y, z): return tuple(X * o + Y * y + Z * z)
        def quad(q, tint, mat='iron'): m.add(q, [list(range(len(q)))], mat, False, tint)
        def slope(r0, z0, r1, z1): quad([at(r0, -r0 * f, z0), at(r0, r0 * f, z0), at(r1, r1 * f, z1), at(r1, -r1 * f, z1)], TIN); bar(m, at(r0, -r0 * f, z0 + .012), at(r1, -r1 * f, z1 + .012), .04, .035, TIN)
        def teeth(r, z, h, g): y = np.linspace(-r * f, r * f, g + 1); m.add([p for a, b in zip(y, y[1:]) for p in (at(r, a, z), at(r, b, z), at(r, (a + b) / 2, z + h))], [[3 * j, 3 * j + 1, 3 * j + 2][::1 if h > 0 else -1] for j in range(g)], 'av_leaf', False, EDGE)
        turn(m, [(.095, .96), (.095, 1.06), (.075, 1.09), (.075, H - .12), (.10, H - .06)], 5, tint=red, c=d * body * k)
        a = np.linspace(0, math.pi, 9); y_, z_ = -e * np.cos(a), eave - .26 + .24 * np.sin(a)      # lintel with a flat arch, its under side, the shutter behind
        for p in range(8): quad([at(body, y_[p], z_[p]), at(body, y_[p + 1], z_[p + 1]), at(body, y_[p + 1], H), at(body, y_[p], H)], red); quad([at(body, y_[p], z_[p]), at(body - .09, y_[p], z_[p]), at(body - .09, y_[p + 1], z_[p + 1]), at(body, y_[p + 1], z_[p + 1])], dark)
        for g in (-1, 1): quad([at(body, g * e, .96), at(body, g * half, .96), at(body, g * half, H), at(body, g * e, H)][::g], red); quad([at(body, g * e, .96), at(body, g * e, eave - .26), at(body - .16, g * e, eave - .26), at(body - .16, g * e, .96)][::-g], dark)      # beside the opening, behind the corner post, and its reveal
        for g in (1, -1): quad([(*d * (body - .42) * k, .95), (*d * body * k, .95), (*d * body * k, H), (*d * (body - .42) * k, H)][::g], (.012, .010, .009))      # walls inside, so that nobody sees out through two openings
        low = (1.62, .97, 1.55, 1.70, .97, 1.60, 1.66, .97)[i]; zz = np.linspace(low, eave - .02, max(3, round((eave - low) / .12)) + 1)
        for z0, z1 in zip(zz, zz[1:]): h = z0 + .6 * (z1 - z0); quad([at(body - .055, -e, z0), at(body - .055, e, z0), at(body - .07, e, h), at(body - .07, -e, h)], (.30, .31, .30)); quad([at(body - .07, -e, h), at(body - .07, e, h), at(body - .055, e, z1), at(body - .055, -e, z1)], (.21, .22, .21))
        tube(m, [at(body - .05, -e, low), at(body - .05, e, low)], .018, 'iron', 4, tint=dark)
        if low > 1.2:                                                                # open: shelves with bottles in the dark
            r = np.random.default_rng(i)
            for z in (1.12,): bar(m, at(body - .36, -e, z), at(body - .36, e, z), .09, .02, (.10, .05, .02)); [turn(m, [(.033, z + .01), (.033, z + .15), (.012, z + .24)], 4, tint=tuple([(.02, .06, .02), (.10, .045, .01), (.16, .15, .11), (.20, .02, .015)][r.integers(4)]), c=at(body - .36, y, 0)[:2], smooth=True) for y in np.arange(-e + .1, e - .05, .16) if r.random() < .7]
        # roof: under side, sheets with standing seams, zigzag hanging and a small crest standing on the edge; above it a red drum and the pointed second roof
        t = roof * f; quad([at(roof, t, eave), at(body - .05, half, H), at(body - .05, -half, H), at(roof, -t, eave)], (.52, .50, .40)); slope(roof, eave + .03, u, up)
        for s in np.linspace(-.8, .8, max(3, round(t * 4))): q = max(u, abs(s) * roof); bar(m, at(roof, s * t, eave + .045), at(q, s * t, eave + .045 + (up - eave - .03) * (roof - q) / (roof - u)), .02, .03, TIN)
        quad([at(roof + .012, -t, eave - .05), at(roof + .012, t, eave - .05), at(roof + .012, t, eave + .035), at(roof + .012, -t, eave + .035)], EDGE, 'av_leaf'); g = max(8, round(2 * t/ .13)); teeth(roof + .012, eave - .05, -.10, g); teeth(roof + .012, eave + .035, .065, g)
        quad([at(u * .93, -u * .93 * f, up - .02), at(u * .93, u * .93 * f, up - .02), at(u * .93, u * .93 * f, up + .20), at(u * .93, -u * .93 * f, up + .20)], red); quad([at(v, v * f, up + .17), at(.05, 0, up + .20), at(v, -v * f, up + .17)], (.40, .40, .34)); teeth(v, up + .18, -.10, max(4, round(2 * v * f/ .13)))
        slope(v, up + .17, u * .70, up + .37); slope(u * .70, up + .37, u * .30, up + .62); slope(u * .30, up + .62, .03, up + .98)
        R = body * k; o = min(R + .62, roof * k - .18); P = lambda q, z: (*(d * q), z); tube(m, [P(R + .07, eave - .42), P(R + .13, eave - .53), P(R + .24, eave - .54), P(R + .36, eave - .42), P(o - .14, eave - .14), P(o - .04, eave - .11), P(o, eave - .20)], .011, 'iron', 3, tint=BLACK, up=(-d[1], d[0], 0)); ball_(m, P(o, eave - .32), .125)
    ball_(m, (0, 0, eave + 1.47), .07, 'iron', TIN, 8, 6); return turn(m, [(.03, eave + 1.40), (.02, eave + 1.60), (.001, eave + 1.78)], 5, tint=TIN)

def pedestal():
    """Tapered white pillar with a hollow foot on two steps and a slab (photo 5); without its lettering"""
    m = Mesh(); [turn(m, p, 4, 'stone', (.86, .85, .80)) for p in ([(.75, -.25), (.75, .06)], [(.46, .05), (.46, .28), (.445, .295)], [(.43, .29), (.43, .42), (.415, .435)], [(.40, .43), (.36, .52), (.325, .66), (.305, .85), (.265, 1.44)], [(.275, 1.43), (.33, 1.47), (.34, 1.49), (.34, 1.55), (.33, 1.56)])]; return m
def bust():
    """Head and shoulders of parts/alfama/church_bust.npz (nobody's portrait), thinned out"""
    import fast_simplification
    q = np.load(ROOT / 'parts/alfama/church_bust.npz'); v, f, c = q['v'].astype(float), q['f'], q['c'].astype(float)[:, :3]; V, F = fast_simplification.simplify(v.astype('f4'), f.astype('i4'), target_count=1300); near = np.array([((v - p) ** 2).sum(1).argmin() for p in V]); V = (V - [v[:, 0].mean(), v[:, 1].mean(), v[:, 2].min()]) * .80 / np.ptp(v[:, 2]); m = np.clip(c[near] / c.mean() * np.array([.050, .043, .036]) * (1 + .25 * noise(V, 9.))[:, None], 0, 1); return [solid('bronze', V[F], V[F][..., :2], m[F], 65)]
def solids():
    """data/solid.json, form of parts/sky/NOTES.md: benches (also the cedar's ring), busts, fence with hedge, roots of the fig. near.js has the basin's rim, the kiosks, both trunks, the cedar's fence and trellis posts itself. fig.py changed: run this again"""
    import fig
    foot = [np.array(w['line'], float) for w in json.loads((HERE / 'data/map.json').read_text())['ways'] if w['tags'].get('highway') in ('footway', 'path', 'pedestrian') and len(w['line']) > 1]; A, B = (np.concatenate([l[k] for l in foot]) for k in (slice(None, -1), slice(1, None)))
    def far_(q): p = np.array([q['x'], q['y']]); t = np.clip(((p - A) * (B - A)).sum(1) / np.maximum(((B - A) ** 2).sum(1), 1e-9), 0, 1)[:, None]; return np.linalg.norm(A + t * (B - A) - p, axis=1).min()
    posts = [q for q in fig.solids((-690.7, 549.1), LEVEL['fig']) if far_(q) > 2.4]      # where near.js puts the fig; a mapped path runs through its trunk and must stay open: roots stop nobody near it
    def seat(x, y, z, a): posts.extend(dict(x=x + s * math.cos(a), y=y + s * math.sin(a), r=.32, z0=z - .3, z1=z + .9) for s in (-.62, 0, .62))      # a: direction of its length
    for r, a, _ in BENCHES: seat(cedar.AT[0] + r * math.cos(a), cedar.AT[1] + r * math.sin(a), LEVEL['cedar'], a + math.pi / 2)
    for p, a in SEATS: seat(*p, height_(p), math.radians(a) + math.pi / 2)
    posts += [dict(x=p[0], y=p[1], r=.5, z0=height_(p) - .3, z1=height_(p) + 2.4) for p, a in BUSTS]
    P = offset(ring_(160122854) - C, .80); walls = [dict(ax=b[0], ay=b[1], bx=a[0], by=a[1], z0=height_(a) - 1, z1=height_(a) + 1.1) for a, b in zip(P + C, np.roll(P, -1, 0) + C)]      # outer face of the hedge, free side outside
    (HERE / 'data/solid.json').write_text(json.dumps({k: [{n: round(float(v), 2) for n, v in q.items()} for q in l] for k, l in dict(walls=walls, posts=posts).items()})); print('solid.json', len(walls), 'walls', len(posts), 'posts')
def height_(p): return level(np.array(p) - C) + SHIFT[2]
def main():
    M = {k: kit(p) if isinstance(p, Mesh) else p for k, p in dict(basin=basin(), basin_water=water(), basin_pyramid=pyramid(), basin_nozzle=nozzle(), basin_fence=fence(), basin_hedge=hedge(), kiosk_north=kiosk(6, 1.12, 1.82, RED, 2.42), kiosk_south=kiosk(8, 1.62, 2.68, DEEP, 2.50), pedestal=pedestal(), bust=bust()).items()}; M['bench'] = kit(bench(), wear=.3)
    def corner(way, c, n): d = ring_(way)[0] - c; return math.atan2(d[1], d[0]) - math.pi / n      # turned so that its corners lie on the map's
    z = height_
    P = [(k, k, tuple(SHIFT), 0) for k in ('basin', 'basin_water', 'basin_nozzle', 'basin_fence', 'basin_hedge')] + [(f'basin_pyramid_{i}', 'basin_pyramid', (C[0] + 5.4 * math.cos(.5 + i * tau / 5), C[1] + 5.4 * math.sin(.5 + i * tau / 5), SHIFT[2]), .5 + i * tau / 5) for i in range(5)] + [('kiosk_north', 'kiosk_north', (*KN, ZN), corner(565877640, KN, 6)), ('kiosk_south', 'kiosk_south', (*KS, ZS), corner(565877633, KS, 8))]
    for i, (p, a) in enumerate(BUSTS): r = math.radians(a); P += [(f'pedestal_{i}', 'pedestal', (*p, z(p)), r), (f'bust_{i}', 'bust', (*p, z(p) + 1.56), r + math.pi / 2)]
    P += [(f'bench_{i}', 'bench', (*p, z(p)), math.radians(a) - math.pi / 2) for i, (p, a) in enumerate(SEATS)]; n = save('things', M, P); assert n <= 25000 and (GLB / 'things.glb').stat().st_size < 3e6, n; solids()
if __name__ == '__main__': shot(['things'], VIEWS, C, SHIFT[2], floor) if cedar.bpy and '--shot' in sys.argv else main()
