# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Robed stone figures for the portals, 1 unit tall, looking out of the wall (o out, y to the right, z up). Right in outline and folds first; the statues session can replace any of them later.
saint(kind...) returns a Mesh; put(m, fig, o, y, z, h, turn, mirror) stands it somewhere."""
import math, pathlib
import numpy as np
from kit import *
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grid(m, P, mat, shade=None, close=True, cap=True):
    """Surface over a grid of points [ring][around]."""
    r, n = P.shape[:2]; s = np.ones((r, n)) if shade is None else shade
    m.add(P.reshape(-1, 3).tolist(), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(r - 1) for j in range(n if close else n - 1)] + ([[(r - 1) * n + j for j in range(n)]] if cap else []), mat, True, [(a, a * .99, a * .97) for a in s.ravel()])
def saint(seed=0, beard=True, hat=None, hold='book', knee=1, mantle=True, long=True, mat='dressed', nr=34, na=36):
    """hat: None, 'mitre', 'crown', 'veil', 'hood'; hold: 'book', 'staff', 'crozier', 'sword', 'child', 'scroll', 'pray', 'shield', None (body and head only); knee: side of the bent leg."""
    coarse = nr < 20; r = np.random.default_rng(seed); m = Mesh(); h = np.linspace(0, .838, nr)[:, None]; b = np.linspace(-1, 1, na, endpoint=False)[None]; a = math.pi * (.52 * b + .48 * b ** 3); ph = r.uniform(0, 6, 4); H = [0, .04, .15, .30, .44, .55, .66, .75, .795, .82, .838]      # a: twice as many points in front as behind
    rx = np.interp(h, H, [.166, .152, .138, .136, .138, .128, .138, .146, .118, .072, .042]); ry = np.interp(h, H, [.128, .116, .102, .102, .104, .096, .106, .102, .080, .054, .040]); sway = .024 * knee * np.sin((h - .1) * 3.6)
    fold = lambda x, p=1.25: np.abs(np.cos(x + .32 * np.sin(2 * x))) ** p      # hanging fold: narrow ridge leaning to one side, broad hollow
    low = step(.72, .10, h); g = fold((3.5 + .5 * low) * a + .9 * np.sin(1.7 * a + ph[0]) + .22 * np.sin(3 * h + ph[1])) * (.75 + .25 * np.sin(2.3 * a + ph[2])); f, d = (.032 + .062 * low) * (g - .45), .30 + .70 * g ** .6      # gown: pipes that hang straight down and deepen to the hem
    c = 0 * h * a; kn = np.exp(-((a - .52 * knee) / .30) ** 2 - ((h - .27) / .11) ** 2); f = f * (1 - .8 * kn) + .040 * kn; d = np.maximum(d, kn)
    if mantle:
        e = .62 + .10 * np.sin(5 * h + ph[2]) - .28 * step(.55, .78, h); q = np.abs(a) - e; hem = .10 + .035 * np.sin(2 * a + ph[3]); M = step(0, .10, q) * step(-.006, .010, h - hem); g = fold(3.7 * a + .7 * np.sin(1.3 * a + ph[3]) + .3 * np.sin(3 * h + ph[1])); f = f * (1 - M) + M * (.026 + .085 * (g - .45) * (.35 + .65 * low)); d = d * (1 - M) + M * (.40 + .60 * g); f += .012 * np.exp(-((q - .10) / .07) ** 2) * M; d *= 1 - .45 * np.exp(-((q + .05) / .06) ** 2) * (h > hem)      # cloak open in front, its edge raised
        if seed % 5 == 0: x = (a + .30 * knee) / 1.25; L_ = .30 + .15 * x ** 2 + .05 * knee * x; w = h - L_; S = step(-.004, .012, w) * step(.62, .56, h) * step(1.5, 1.25, np.abs(a)); g = fold(math.pi * w / .088 + .5, .8); f = f * (1 - S) + S * (.030 + .034 * (g - .45)); d = d * (1 - S) + S * (.38 + .62 * g); d *= 1 - .5 * np.exp(-((w + .014) / .012) ** 2) * (np.abs(a) < 1.3)      # its end drawn across the lap in hanging bows
    k = step(.838, .76, h); f, d = f * k, 1 - (1 - d) * k
    o = (ry + f) * np.cos(a); y = (rx + f) * np.sin(a) + sway; grid(m, np.stack([o, y, h + 0 * a], -1), mat, .22 + .80 * d)
    k = float(np.interp(.8, h[:, 0], sway[:, 0]))
    if hold is None: tube(m, [(.02, k - .17, .70), (.10, k - .06, .58), (.10, k + .06, .60), (.02, k + .17, .70)], .045, mat, 5, True); ball(m, (.01, k, .915), (.058, .055, .085), mat, 8, 6); return m      # for the portal seen from 70 m on
    def arm(s, elbow, hand, big=1.):
        elbow = (elbow[0] + .012, elbow[1] - .010, elbow[2] - .012); hand = (hand[0] + .022, hand[1] * 1.12, hand[2]); p = np.array([(.0, s * .115 + k, .775), (elbow[0] * .5, s * (.105 + elbow[1]) / 2 + s * .012 + k, (.775 + elbow[2]) / 2), (elbow[0], s * elbow[1] + k, elbow[2]), ((elbow[0] + hand[0]) / 2, (s * elbow[1] + hand[1]) / 2 + k, (elbow[2] + hand[2]) / 2 - .008), (hand[0], hand[1] + k, hand[2])]); tube(m, p, [.046, .056, .054 * big, .048 * big, .034 * big], mat, 6 if coarse else 9, True)
        c_, q_ = (14, 4) if coarse else (26, 7); t = np.linspace(0, math.tau, c_, endpoint=False); x = (1 - np.cos(t)) / 2; e = np.sin(t) * .5; g = p[2] + (p[4] - p[2]) * (x * .82)[:, None]; n = np.array([-(p[4] - p[2])[1], (p[4] - p[2])[0], 0]); n /= np.linalg.norm(n); ln = r.uniform(.17, .27); rings = []                   # cloth hanging from the forearm
        for i, q in enumerate(np.linspace(0, 1, q_)): c = g.mean(0) * (.55 * q ** 2) + g * (1 - .55 * q ** 2); rings.append(c + n * (e * (.062 - .02 * q) + .014 * q ** .5 * np.sin(9 * x + 2 * q))[:, None] - np.array([.03 * q, 0, 0]) - np.array([0, 0, 1]) * (ln * q * (1.05 - .55 * x))[:, None])
        P = np.array(rings[::-1]); lo = P[-1, :, :2] - P[-1, :, :2].mean(0); P = P[:, ::-1] if (lo[:, 0] * np.roll(lo[:, 1], -1) - lo[:, 1] * np.roll(lo[:, 0], -1)).sum() < 0 else P; grid(m, P, mat, np.linspace(.85, 1, q_)[:, None] * (.78 + .22 * np.sin(9 * x)), True, False); m.add(P[0].tolist(), [list(range(c_))[::-1]], mat, tint=(.3, .29, .27))
        v = p[-1] - p[-2]; v /= np.linalg.norm(v); w = p[-1]; tube(m, [w - v * .004, w + v * .022], [.021, .019], mat, 7, True); ball(m, w + v * .038, (.030, .033, .027), mat, *((5, 4) if coarse else (8, 6))); coarse or [tube(m, [w + v * .044 + (.004, e * .015, .010 - .006 * abs(e)), w + v * .076 + (.008, e * .016, .014 - .008 * abs(e)), w + v * .098 + (.0, e * .015, .002 - .008 * abs(e))], [.0115, .0110, .0085], mat, 5, True) for e in (-1.5, -.5, .5, 1.5)]; return w + v * .05
    R, Lh = 1, -1
    if hold == 'book': w = arm(-1, (.045, .165, .60), (.120, -.055, .615)); arm(1, (.05, .165, .585), (.120, .060, .55)); t = Mesh(); box(t, -.020, .014, -.054, .058, -.072, .072, mat, .004, True, (.80, .77, .72)); box(t, -.025, .019, -.058, .058, -.080, -.066, mat, .003, True); box(t, -.025, .019, -.058, .058, .066, .080, mat, .003, True); box(t, .012, .023, -.042, .042, -.052, .052, mat, .003, True); out(m, _tilt(t, .30), (0, 0), 0) if 0 else moved(m, _tilt(t, .30), .172, -.030 + k, .645)
    elif hold == 'child':
        arm(-1, (.045, .17, .59), (.115, -.105, .60)); arm(1, (.05, .165, .585), (.125, .02, .56)); c = saint(seed + 7, False, hold=None, mantle=False, nr=16, na=20); put(m, c, .150, -.125 + k, .49, .34, 25, False, 1.35, stone=False)      # small, sitting on the arm, head below the mother's chin
    elif hold == 'pray': arm(-1, (.045, .155, .60), (.150, -.018, .665), .9); arm(1, (.045, .155, .60), (.150, .018, .665), .9)
    elif hold == 'shield':
        arm(-1, (.02, .185, .58), (.075, -.135, .50)); arm(1, (.03, .18, .59), (.115, .10, .60)); tube(m, [(.10, -.13 + k, .56), (.13, -.12 + k, .02)], [.011, .008], mat, 6, True); tube(m, [(.10, -.17 + k, .50), (.10, -.09 + k, .50)], .009, mat, 6, True)
    elif hold == 'scroll': arm(-1, (.045, .165, .60), (.120, -.07, .56)); arm(1, (.05, .165, .59), (.125, .05, .66)); tube(m, [(.150, -.06 + k, .60), (.158, 0 + k, .565), (.150, .05 + k, .50), (.135, .05 + k, .40), (.145, .06 + k, .37)], .013, mat, 6, True, (1, 1, 1), 2.4) if 0 else plank3(m, [(0.180, -.06 + k, .61), (0.188, -.01 + k, .575), (0.180, .035 + k, .50), (0.168, .045 + k, .41), (0.180, .055 + k, .37)], .055, mat)
    else:
        w = arm(1, (.03, .185, .60), (.105, .150, .60)); arm(-1, (.045, .165, .60), (.120, -.045, .60)); y1 = .172 + k
        if hold == 'sword': tube(m, [(.14, y1, .60), (.17, y1 + .01, .03)], [.020, .011], mat, 6, True); tube(m, [(.14, y1, .60), (.14, y1, .69)], .012, mat, 6, True); tube(m, [(.14, y1 - .055, .61), (.14, y1 + .055, .61)], .012, mat, 6, True); ball(m, (.14, y1, .70), .018, mat, 7, 5)
        else:
            top = 1.0 if hold == 'crozier' else .97; tube(m, [(.15, y1, .02), (.14, y1, .5), (.13, y1, top)], .019, mat, 7, True)
            if hold == 'crozier': t = np.linspace(-.3, 5.2, 14); tube(m, [(.13, y1 - .035 + .038 * (1 - i / 9) * math.cos(i), top + .03 + .045 * (1 - i / 9) * math.sin(i)) for i in t], .013, mat, 6, True); ball(m, (.13, y1, top - .02), .021, mat, 7, 5)
            else: tube(m, [(.13, y1 - .05, .91), (.13, y1 + .05, .91)], .012, mat, 6, True); ball(m, (.13, y1, .975), .018, mat, 7, 5)
        t = Mesh(); box(t, -.014, .012, -.036, .036, -.048, .048, mat, .005, True, (.86, .83, .78)); moved(m, _tilt(t, .3), .172, -.028 + k, .628)
    tube(m, [(.0, k, .80), (.012, k, .875)], [.043, .034], mat, 9, True); face(m, k * .9, .922, r, beard, hat, mat, coarse)
    for s in (-1, 1): ball(m, (.125, s * .060 + sway[0, 0], .014), (.055, .028, .020), mat, *((6, 4) if coarse else (8, 5)))                    # toes under the hem
    return m
_kept = {}
def carved(name, level=0):
    """A saint of robes.py (figs/<name>.npz) as a Mesh; level 0 for a visitor's eye, 1 high up, 2 for the small ones."""
    if (name, level) not in _kept: d = np.load(pathlib.Path(__file__).with_name('figs') / f'{name}.npz'); m = _kept[name, level] = Mesh(); s = .40 + .60 * np.clip(d[f's{level}'] * 1.2, 0, 1); m.add(d[f'v{level}'].tolist(), d[f'f{level}'].tolist(), 'dressed', True, np.stack([s, s ** 1.04, s ** 1.12], 1).tolist())      # darker and a little warmer in the hollows
    return _kept[name, level]
def mother(level=0): m = Mesh(); m.join(carved('virgin', level)); put(m, carved('child', max(level, 1)), .155, -.085, .575, .36, 30, False, 1.1, False); return m      # the Child on her right arm
def _tilt(t, a): c, s = math.cos(a), math.sin(a); t.v = [(o * c - z * s, y, o * s + z * c) for o, y, z in t.v]; return t
def plank3(m, pts, w, mat): p = np.array(pts); n = len(p); m.add([tuple(q + (0, s * w / 2, 0)) for s in (-1, 1) for q in p] + [tuple(q + (-.012, s * w / 2, 0)) for s in (-1, 1) for q in p], [[n + i, n + i + 1, i + 1, i][::-1] for i in range(n - 1)] + [[2 * n + i, 2 * n + i + 1, i + 1, i] for i in range(n - 1)] + [[n + i, n + i + 1, 3 * n + i + 1, 3 * n + i] for i in range(n - 1)], mat, True)
def face(m, y, z, r, beard, hat, mat, coarse=False):
    """Head with brow, nose, sockets, hair in locks and beard; 0.15 high."""
    n, j = (14, 11) if coarse else (28, 20); b = np.linspace(.05, math.pi - .05, j)[:, None]; a = np.linspace(-math.pi, math.pi, n, endpoint=False)[None]; o, s, c = np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), -np.cos(b) + 0 * a; g = lambda ca, cc, wa, wc: np.exp(-((a - ca) / wa) ** 2 - ((c - cc) / wc) ** 2)
    d = .030 * g(0, -.05, .17, .23) - .022 * (g(.42, .13, .24, .12) + g(-.42, .13, .24, .12)) + .012 * (g(.40, .35, .36, .09) + g(-.40, .35, .36, .09)) + .007 * (g(.66, -.18, .26, .18) + g(-.66, -.18, .26, .18)) + .008 * g(0, -.46, .30, .06) - .013 * g(0, -.35, .34, .04) + .010 * g(0, -.72, .4, .16)
    P = np.stack([(.058 + d) * o + .010, (.049 + d) * s + y, .070 * c + z], -1); grid(m, P, mat, np.clip(1 + 26 * np.minimum(d, .001), .5, 1), True, False)
    ha = np.linspace(-math.pi, math.pi, 14 if coarse else 20, endpoint=False)[None]; hb = np.linspace(.55 if beard or hat == 'veil' else .9, math.pi, 7 if coarse else 10)[:, None]; back = step(.55, 1.15, np.abs(ha) + .9 * step(1.7, 2.6, hb)); lock = .0065 * np.abs(np.sin(5 * ha + 3 * hb + r.uniform(0, 6))); q = (.052 + .012 * back + lock * back); grid(m, np.stack([(q + .006) * np.sin(hb) * np.cos(ha) + .004, q * np.sin(hb) * np.sin(ha) * 1.0 + y, -(.066 + .012 * back + lock * back) * np.cos(hb) + z], -1), mat, np.clip(.84 + 30 * lock, .84, 1), True, False)
    if beard:
        n2 = 10 if coarse else 16; t = np.linspace(0, 1, 6 if coarse else 9)[:, None]; a2 = np.linspace(-1.5, 1.5, n2)[None]; w = .010 * np.abs(np.sin(4 * a2 + 5 * t + r.uniform(0, 6))); R = .049 * (1 - .60 * t ** 1.6) + w; grid(m, np.stack([.014 + R * np.cos(a2) * 1.12 + .004 * np.sin(3 * t), R * .92 * np.sin(a2) + y, z - .040 - .095 * t + 0 * a2], -1)[::-1], mat, np.clip(.80 + 22 * w[::-1], .80, 1), False, False); tube(m, [(.064, y - .030, z - .036), (.079, y, z - .024), (.064, y + .030, z - .036)], [.004, .008, .004], mat, 6, True)
    if hat == 'mitre':
        for s in (1, -1): t = Mesh(); prism(t, [(-.047, 0), (.047, 0), (.052, .035), (0, .105), (-.052, .035)], 0, .012, mat); t.v = [((o + .040 - .35 * abs(yy) + (-.10 * zz)) * s, yy * s, zz) for o, yy, zz in t.v]; moved(m, t, 0, y, z + .038)
        lathe(m, [(.055, 0), (.060, .003), (.060, .018), (.055, .022)], (.004, y, z + .034), mat, 14); ball(m, (.004, y, z + .055), (.042, .046, .06), mat, 10, 6)
    if hat == 'crown':
        lathe(m, [(.053, 0), (.059, .004), (.057, .020), (.062, .030), (.050, .030)], (.002, y, z + .040), mat, 14)
        for i in range(8): w = i * math.pi / 4; ball(m, (.002 + .060 * math.cos(w), y + .060 * math.sin(w), z + .080), (.009, .009, .017), mat, 6, 5)
    if hat in ('veil', 'hood'):
        n2 = 16 if coarse else 28; t = np.linspace(0, 1, 7 if coarse else 12)[:, None]; a2 = np.linspace(.62, math.tau - .62, n2)[None]; up = np.sin(t * 1.57) ; R = np.interp(t, [0, .25, .5, .75, 1], [.004, .050, .064, .072, .098]); w = .004 * np.abs(np.sin(6 * a2 + 2 * t)) * t; grid(m, np.stack([(R + w) * np.cos(a2) - .004, (R + w) * np.sin(a2) + y, z + .086 - .20 * t ** 1.55 + 0 * a2], -1)[::-1], mat, np.clip(.8 + 60 * w[::-1], .7, 1), False, False)
def knight(mat='dressed'):
    """Man in armour with tabard, sword and shield: the figure on the middle pillar (photo 1423)."""
    m = Mesh()
    for s in (-1, 1): tube(m, [(.02 + .02 * (s > 0), s * .055, .02), (.012 + .02 * (s > 0), s * .056, .13), (.03 + .03 * (s > 0), s * .058, .26), (.01, s * .055, .44)], [.026, .036, .034, .052], mat, 10, True); ball(m, (.055 + .02 * (s > 0), s * .062, .018), (.052, .022, .018), mat, 8, 5); ball(m, (.045 + .03 * (s > 0), s * .058, .27), (.030, .032, .036), mat, 8, 6)
    h = np.linspace(.36, .84, 22)[:, None]; a = np.linspace(-math.pi, math.pi, 32, endpoint=False)[None]; H = [.36, .42, .52, .58, .70, .77, .80, .825, .84]; rx = np.interp(h, H, [.128, .122, .108, .100, .128, .140, .122, .07, .04]); ry = np.interp(h, H, [.096, .092, .082, .080, .098, .088, .07, .05, .038]); f = .010 * step(.58, .40, h) * (np.abs(np.sin(6 * a)) - .5); grid(m, np.stack([(ry + f) * np.cos(a), (rx + f) * np.sin(a), h + 0 * a], -1), mat, np.clip(1 + 10 * f, .7, 1))
    tube(m, [(.0, -.125, .78), (.02, -.180, .64), (.07, -.120, .53)], [.044, .038, .026], mat, 9, True); tube(m, [(.0, .125, .78), (.03, .185, .65), (.10, .10, .58)], [.044, .038, .026], mat, 9, True); [ball(m, (.0, s * .135, .775), (.05, .045, .045), mat, 9, 6) for s in (-1, 1)]; ball(m, (.09, -.112, .52), .02, mat, 7, 5); ball(m, (.115, .092, .575), .02, mat, 7, 5)
    tube(m, [(.10, -.10, .60), (.105, -.105, .52), (.12, -.075, .02)], [.008, .012, .006], mat, 6, True); tube(m, [(.10, -.145, .53), (.10, -.065, .525)], .008, mat, 6, True); shield(m, .11, .13, .30, .22, mat) if 0 else None
    tube(m, [(0, 0, .81), (.012, 0, .88)], [.045, .036], mat, 9, True); face(m, 0, .922, np.random.default_rng(3), True, None, mat); return m
def put(m, fig, o, y, z, h=1., turn=0., mirror=False, fat=1., stone=True):
    """Stand a figure: h metres tall, fat: broader than drawn, turned (degrees, + = to its right seen from the front). Figures wear a stone of their own without a picture (its tone is in the points), or grain hides folds and faces."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); t = Mesh(); t.join(fig, (0, 0, 0), mirror); w = h * fat
    if stone: t.m = ['figure' if a == 'dressed' else a for a in t.m]; t.t = [(a * .89, b * .87, e * .80) for a, b, e in t.t]
    t.v = [((a * c - b * s) * w, (a * s + b * c) * w, q * h) for a, b, q in t.v]; m.join(t, (o, y, z))
