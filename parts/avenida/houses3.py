# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What no157.py, mayer.py and no141.py share on top of houses.py and houses2.py: houses whose front runs round a curved corner. Everything is drawn on a front laid flat (o out, t metres along the front from left to right, z up); round() then lays it along the plan line."""
from houses2 import *
import houses
STONES = ('plain', 'stone', 'rough'); LINE = {}
def turn(c, r, a0, a1, step):
    """Points of an arc round c from angle a0 to a1 (radians, measured from o towards y)."""
    n = max(2, math.ceil(abs(a1 - a0) * r / step)); return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]
def line(name, pts):
    """Plan line of a front: its points, length up to each, and the outward direction there (mitred)."""
    p = np.array(pts, float); d = np.diff(p, axis=0); n = np.hypot(*d.T); d /= n[:, None]; e = np.c_[d[:, 1], -d[:, 0]]; q = np.array([e[0]] + [(a + b) / (1 + a @ b) for a, b in zip(e, e[1:])] + [e[-1]]); LINE[name] = (p, np.r_[0, np.cumsum(n)], q); return LINE[name][1]
def spot(name, t, o=0.):
    """Plan point (o, y) at t metres along the line, o metres in front of it."""
    p, s, q = LINE[name]; t = np.asarray(t, float); o = np.asarray(o, float); i = np.clip(np.searchsorted(s, t, 'right') - 1, 0, len(s) - 2); f = ((t - s[i]) / (s[i + 1] - s[i]))[..., None]; return p[i] * (1 - f) + p[i + 1] * f + o[..., None] * (q[i] * (1 - f) + q[i + 1] * f)
def ground(name, t, o=.5): a, b = spot(name, t, o); return pav(b, a)
def round_(m, name, draw):
    """Draws a flat front and lays it along the line. Faces longer than .3 m are cut at the bends, so walls follow them."""
    t = Mesh(); draw(t); p, s, q = LINE[name]; V = np.array(t.v, float); T = [tuple(a) for a in t.t]; v, c, F, M_, S, U = [tuple(a) for a in t.v], list(T), [], [], [], {}; weld = {}
    def new(a, k):
        key = (*np.round(a, 4), *np.round(k, 4))
        if key not in weld: weld[key] = len(v); v.append(tuple(a)); c.append(tuple(k))
        return weld[key]
    for i, (f, mat, sm) in enumerate(zip(t.f, t.m, t.s)):
        A = V[f]; uv = t.uv.get(i); lo, hi = A[:, 1].min(), A[:, 1].max(); cut = [b for b in s[1:-1] if lo + 1e-4 < b < hi - 1e-4] if hi - lo > .3 else []
        if uv is None and mat in STONES and not FAR: n = np.abs(sum(np.cross(A[j] - A[0], A[j + 1] - A[0]) for j in range(1, len(f) - 1))); a = int(np.argmax(n)); uv = [tuple(np.array((k[1], k[2]) if a == 0 else (k[0], k[2]) if a == 1 else (k[1], k[0])) / houses.SIZE[mat]) for k in A]
        if not cut: uv is not None and U.__setitem__(len(F), list(uv)); F.append(list(f)); M_.append(mat); S.append(sm); continue
        w = 2 if uv is not None else 0; full = np.c_[A, np.array([T[j] for j in f]), np.array(uv) if w else np.zeros((len(f), 0))]; tri = [full] if len(f) <= 4 else [full[[0, j, j + 1]] for j in range(1, len(f) - 1)]
        for P_ in tri:
            for b in [*cut, None]:
                if b is None: left, P_ = P_, None
                else:
                    left, right = [], []
                    for x, y in zip(P_, np.roll(P_, -1, 0)):
                        (left if x[1] <= b else right).append(x)
                        if (x[1] - b) * (y[1] - b) < 0: k = x + (y - x) * (b - x[1]) / (y[1] - x[1]); left.append(k); right.append(k)
                        elif x[1] == b: right.append(x)
                    P_ = np.array(right)
                if len(left) > 2: g = [new(x[:3], x[3:6]) for x in left]; w and U.__setitem__(len(F), [tuple(x[6:]) for x in left]); F.append(g); M_.append(mat); S.append(sm)
                if P_ is None or len(P_) < 3: break
    v = np.array(v, float); xy = spot(name, v[:, 1], v[:, 0]); t.v = [(a, b, z) for (a, b), z in zip(xy, v[:, 2])]; t.t, t.f, t.m, t.s, t.uv = c, F, M_, S, U; m.join(t); return m

# ---- pieces drawn on the flat front
def shut(t, c, w, z0, z1, o, sash, zt=None, rows=(), foot=.14, head=None, k=.9, wood=None, cell=None):
    """Glass with a pair of casements and a fixed pane over the bar at zt; head: outline of the opening where it is not square."""
    q = head or rect(c, w, z0, z1)
    if FAR:
        pane(t, q, [], .02, 'paint', sash); top = zt or z1; [face(t, .03, c + s * w / 4 - w * .17, c + s * w / 4 + w * .17, z0 + foot + .06, top - .09, 'glass') for s in (-1, 1)]
        if zt: face(t, .03, c - w * .4, c + w * .4, zt + .07, z1 - .10, 'glass')
        return
    glass(t, q, o, cell, k); border(t, q, o, .065, .07, sash)
    if zt: bar(t, o, o + .085, c - w / 2, c + w / 2, zt - .045, zt + .045, 'paint', sash)
    leaves(t, c, w - .11, z0 + .03, (zt - .04) if zt else z1 - .05, o, sash, rows, .055, .12, foot, .055)
def reveal(t, q, o, tint=STONE, mat='stone'): FAR or hole(t, q, .0, o, mat, tint)
def panel(t, a, b, z, h, o, wide=1.2, tint=IRON):
    """Iron rail picture between a and b (an object of its own: the check for backs looks through it), hand rail and foot bar."""
    if FAR: return
    n = max(1, round((b - a) / wide * 2) / 2); t.add([(o, a, z), (o, b, z), (o, b, z + h), (o, a, z + h)], [[0, 1, 2, 3]], 'lace', tint=ONE, uv=[(0, .005), (n, .005), (n, .995), (0, .995)]); bar(t, o - .03, o + .03, a, b, z + h - .01, z + h + .035, 'paint', tint, True)
def side(t, y, o0, o1, z, h, tint=IRON, wide=1.2):
    """Short end of a balcony rail."""
    if FAR: return
    n = (o1 - o0) / wide; t.add([(o0, y, z), (o1, y, z), (o1, y, z + h), (o0, y, z + h)], [[0, 1, 2, 3]], 'lace', tint=ONE, uv=[(0, .005), (n, .005), (n, .995), (0, .995)]); bar(t, o0, o1, y - .03, y + .03, z + h - .01, z + h + .035, 'paint', tint, True)
def slabs(t, a, b, o, z0, z1, tint=STONE, cs=(), h=.45):
    """Balcony slab with a rounded edge on scrolled brackets at cs."""
    k = z1 - z0; box(t, 0, o - .05, a + .05, b - .05, z0, z0 + k * .45, 'stone', 0, False, mul(tint, .9)); bar(t, 0, o, a, b, z0 + k * .45, z1, tint=tint, b=.02); [console(t, c, .20, z0 - h, z0, 0, o * .8, tint, False) for c in cs]
def hoodmould(t, c, w, z, o=.17, h=.16, tint=STONE):
    """Flat cornice over a window, w wide, from z up."""
    r = h / .16; ledge(t, c - w / 2, c + w / 2, .01, [(0, z), (o * .35, z + .02 * r), (o * .5, z + .07 * r), (o, z + .10 * r), (o, z + h)] if not FAR else [(0, z), (o, z + h * .6), (o, z + h)], tint=tint)
def pots(t, y, o, z0, z1, r=.075, tint=STONE, n=7):
    """Baluster."""
    if FAR: return
    h = z1 - z0; lathe(t, [(r * a, h * b) for a, b in ((.95, 0), (.95, .09), (.5, .14), (1., .34), (.85, .50), (.42, .76), (.8, .84), (.8, 1.))], (o, y, z0), 'stone', n, tint)
def balustrade(t, a, b, o, z0, z1, posts, wide=.4, step=.24, tint=STONE, foot=.12, rail=.13, deep=.26, solid=()):
    """Stone balustrade with its front at o: foot, rail, posts at their middles; solid: stretches (index) that are a plain panel."""
    bar(t, o - deep, o, a, b, z0, z0 + foot, tint=tint, back=True); bar(t, o - deep - .02, o + .03, a, b, z1 - rail, z1, tint=tint, back=True, b=.012)
    for y in posts: bar(t, o - deep + .01, o - .005, y - wide / 2, y + wide / 2, z0 + foot, z1 - rail, tint=tint, back=True)
    for i, (y0, y1) in enumerate(zip(posts, posts[1:])):
        p, q = y0 + wide / 2, y1 - wide / 2
        if q - p < .1: continue
        if i in solid: bar(t, o - deep + .04, o - .05, p, q, z0 + foot, z1 - rail, tint=mul(tint, .97), back=True); continue
        if FAR: face(t, o - deep / 2, p, q, z0 + foot, z1 - rail, tint=mul(tint, .6)); continue
        n = max(1, round((q - p) / step)); [pots(t, p + (j + .5) * (q - p) / n, o - deep / 2, z0 + foot, z1 - rail, step * .33, tint) for j in range(n)]
def urn(t, y, o, z, h, tint=STONE, ball_=False):
    """Vase with a lid and a bud; ball_: egg on a short foot."""
    k = [(.10, 0), (.10, .10), (.05, .18), (.16, .36), (.21, .55), (.19, .72), (.10, .92), (.01, 1.)] if ball_ else [(.13, 0), (.13, .08), (.05, .17), (.17, .34), (.25, .52), (.20, .58), (.11, .66), (.05, .76), (.07, .84), (.01, 1.)]
    if FAR: k = k[::3] + [k[-1]]
    lathe(t, [(a * h / .9, b * h) for a, b in k], (o, y, z), 'stone', L(10, 4), tint)
def pediment(t, c, w, z, h, o=.22, tint=STONE, bow_=False, base=.15):
    """Three-cornered or bent gable on a flat cornice; h: height over the cornice."""
    hoodmould(t, c, w, z, o, base, tint); z += base; a = w / 2 + o * .9; p = [(c - a, z)] + [(c - a + 2 * a * q, z + h * (math.sin(PI * q) ** .7 if bow_ else 1 - abs(2 * q - 1))) for q in (np.linspace(0, 1, L(13, 5))[1:-1] if bow_ else (.5,))] + [(c + a, z)]
    if FAR: pane(t, p, [], o * .8, 'stone', tint); return      # shortcut: no upper side, seen from 95 m on and from below only
    e = .13; i = [(c + (y - c) * (1 - 2.4 * e / w), z + max(0, (v - z) - e)) for y, v in p]; pane(t, p, [], .06, 'stone', mul(tint, .82)); n = len(p); m_ = [(0, 0), (o, 0), (o, 1), (.06, 1)]
    P_ = [[(0, *p[j]), (o, *p[j]), (o, *i[j]), (.06, *i[j])] for j in range(n)]; t.add([x for r in P_ for x in r], [[j * 4 + k, j * 4 + k + 1, j * 4 + k + 5, j * 4 + k + 4] for j in range(n - 1) for k in range(3)], 'stone', tint=tint)
def grooves(t, o, y0, y1, zs, gaps, tint, w=.016, course=0., k=1.):
    """Joints as in houses.joints, in a colour of their own."""
    joints(t, o, y0, y1, zs, gaps, mul(tint, k / .45), w, course)
def tiled(t, pts, tint=(.40, .13, .07), ribs=0):
    """Sloping tile face: four corners (eave left, eave right, ridge right, ridge left) with rolls up the slope."""
    t.add(pts, [[0, 1, 2, 3]], 'matt', tint=tint); a, b, c, d = (np.array(p, float) for p in pts); [tube(t, [tuple(a + (b - a) * f), tuple(d + (c - d) * f)], .05, 'matt', 4, tint=mul(tint, 1.12)) for f in (np.arange(L(ribs, 0)) + .5) / max(ribs, 1)]

# ---- weather on painted plaster
def weather(seed, base, pale, grime, foot, ledges):
    """Colour of a plastered wall at (y, z): bleached by the sun in patches and more towards the top, darker under every ledge, dirty above its foot."""
    r = np.random.default_rng(seed); W = [(r.uniform(-1, 1, 7) * 2 * PI / k, r.uniform(-1, 1, 7) * 2 * PI / k * .7, r.uniform(0, 6.3, 7)) for k in (5.5, 2.6, 1.5)]; base, pale, grime = map(np.array, (base, pale, grime)); H_ = max(ledges) - foot
    n = lambda k, y, z: float(np.sin(W[k][0] * y + W[k][1] * z + W[k][2]).sum() / 2.6)
    def f(y, z):
        a, b, c = (n(k, y, z) for k in range(3)); p = min(.72, max(0, .24 + .22 * a + .12 * b + .22 * (z - foot) / H_)); s = 1 + .055 * b + .035 * c
        for q in ledges:
            if 0 <= q - z < 1.3: k = 1 - (q - z) / 1.3; p *= 1 - .5 * k; s *= 1 - (.15 + .07 * c) * k
        d = min(1, max(0, 1 - (z - foot) / 2.2)) ** 1.6 * (.44 + .12 * a + .10 * c); return ((base * (1 - p) + pale * p) * (1 - d) + grime * d) * s
    return f
def wear(m, base, f, step=.55):
    """Cuts the plaster faces painted in base (or a shade of it) into squares and colours their corners with f(y, z). The far version keeps one colour."""
    if FAR: return
    F, M_, S, U, weld = [], [], [], {}, {}
    def cut(P, i, q): return [P] if not P[:, i].min() + 1e-4 < q < P[:, i].max() - 1e-4 else [np.array([c for a, b in zip(P, np.roll(P, -1, 0)) for c in ([a] if s * (a[i] - q) <= 0 else []) + ([a + (b - a) * (q - a[i]) / (b[i] - a[i])] if (a[i] - q) * (b[i] - q) < 0 else [])]) for s in (1, -1)]
    for i, (g, mat, sm) in enumerate(zip(m.f, m.m, m.s)):
        P = np.array([m.v[j] for j in g], float); k = np.array(m.t[g[0]]) / base
        if mat != 'plain' or i in m.uv or np.ptp(k) > .02 or np.ptp(P[:, 2]) < .02: i in m.uv and U.__setitem__(len(F), m.uv[i]); F.append(g); M_.append(mat); S.append(sm); continue
        a = 1 if np.ptp(P[:, 1]) >= np.ptp(P[:, 0]) else 0; Q = [P] if len(P) < 4 else [P[[0, j, j + 1]] for j in range(1, len(P) - 1)] if len(P) > 4 else [P]
        for ax in (2, a):
            for q in np.arange(math.floor(P[:, ax].min() / step) + 1, math.ceil(P[:, ax].max() / step)) * step: Q = [x for p in Q for x in cut(p, ax, q)]
        for p in Q:
            h = []
            for v in p:
                key = (*np.round(v, 4), round(float(k[0]), 3))
                if key not in weld: weld[key] = len(m.v); m.v.append(tuple(map(float, v))); m.t.append(tuple(float(min(1, c)) for c in f(v[a], v[2]) * k[0]))
                if weld[key] not in h: h.append(weld[key])
            if len(h) > 2: F.append(h); M_.append(mat); S.append(sm)
    m.f, m.m, m.s, m.uv = F, M_, S, U
