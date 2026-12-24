# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two fronts of the green former bank, corner Rua do Crucifixo and Rua da Conceição (house w97035329), complete: wall with openings, glass, gates, carved work, balconies, gable, iron rail on the eave. Photos baixa-grid 565, 569, 574; camera of 569 solved (seven axes 3.1 apart, eye 1.6 m up), both photos solved together with 565: eave 19.47 there, 19.40 here; gable top by laser.
Frame: o out of the wall, y to the right seen from the street, h height over z Z0 (street at the corner); world() gives metres of the project.
    sys.path.insert(0, '<root>/parts/carved'); import bank as K
    for mat, (tris, uv, colours) in K.world(lod).items(): ...          # both fronts; K.world(lod, 'crucifixo') or 'conceicao': one
The wall ends at z EAVE = 14.55; the roof up to 18.1 stands .4 m behind it (mansard, not in here). Heads of lions and women: parts/statues/cache/bank_lion.npz, bank_woman.npz as soon as they are there; until then shields.
    uv run -q --with numpy --with pillow python parts/carved/bank.py [lod]          -> cache/look/bank-*.png, shots/10-bank.jpg"""
import math, pathlib
import numpy as np
import carved as C
from madalena import pierced, skin
MINT, STONE, WHITE = dict(mat='plaster', tint=(.47, .62, .52)), dict(mat='plaster', tint=(.52, .49, .43)), dict(mat='plaster', tint=(.72, .71, .66))
IRON, SASH, GLASS = ('paint', (.012, .045, .04)), ('paint', (.66, .66, .62)), ('glass', (.045, .055, .065))
Z0, EAVE = -4.85, 14.55
FRONTS = dict(crucifixo=dict(a=(-85.6, -494.37), b=(-85.52, -469.67), z=(-4.78, -4.58, -4.34, -4.11, -3.87, -3.63, -3.42), win=(2.55, 5.6, 8.7, 16.0, 19.1, 22.15), pier=(.98, 4.05, 7.15, 10.2, 14.5, 17.55, 20.6, 23.72), corner=-1),
              conceicao=dict(a=(-99.99, -494.14), b=(-85.6, -494.37), z=(-4.87, -4.87, -4.87, -4.87, -4.87, -4.87, -4.85), win=(1.75, 4.1, 10.3, 12.65), pier=(.55, 2.92, 5.25, 9.15, 11.48, 13.82), corner=1))
W1, W2, W3, W4 = (5.97, 7.92), (10.0, 11.5), (13.65, 14.55, .5), (16.2, 17.65, .28)          # openings: foot, straight sides up to, rise of the arch
new = lambda k=WHITE: C.Piece(**k)
paint = lambda k: C.Piece(*k)
HEADS = pathlib.Path(__file__).resolve().parents[1] / 'statues/cache'


# --- carved pieces that repeat ---
def crest(w, h, lod=0, dish=True, high=False):
    """Lying ornament: oval dish or shell in the middle, a scroll and leaves to both sides. high: over 14 m up, never seen near, fewer triangles. Zero point: middle of its foot on the wall."""
    m = new(); r = min(h * .46, w * .22)
    if lod == 2: q = [(-w / 2, 0), (w / 2, 0), (w * .22, h * .8), (0, h), (-w * .22, h * .8)]; m.add([(0, y, z) for y, z in q] + [(.13, 0, h * .4)], [[i, (i + 1) % 5, 5] for i in range(5)], .8); return m
    n = 9 if high else (14, 9)[lod]; a = np.arange(n + 1) * math.tau / n; rim = [(1.12, .0, .5), (1.05, .13, 1.), (.80, .14, 1.), (.72, .06, .5), (.35, .11, .95), (.01, .13, 1.)] if dish else [(1.0, 0, .5), (.9, .10, .9), (.4, .17, 1.), (.01, .15, .9)]
    C.grid(m, [[(o, r * 1.25 * k * math.cos(t), h * .52 + r * k * math.sin(t)) for t in a] for k, o, _ in rim], (1, 0, 0), np.array([[t] for *_, t in rim]))
    k = h * .10
    for s in (1, -1):
        L = C.curve([(s * r * .6, h * .10), (s * w * .24, h * .08), (s * w * .34, h * .34), (s * w * .43, h * .22)], 3 if lod == 0 else 1); C.sweep(m, L[::-s], [(-k, 0, .5), (-k * .6, .11), (k * .6, .13), (k, 0, .5)])
        if lod == 0 and high: C.knob(m, (.05, s * w * .42, h * .25), (.12, h * .22, h * .22), 7, 4); C.knob(m, (.05, s * w * .26, h * .56), (.11, h * .16, h * .16), 6, 4)
        elif lod == 0: m.join(C.volute(h * .24, 1.5, hand=-s, back=.12, lod=1, **WHITE), (.06, s * w * .42, h * .25)); m.join(C.volute(h * .17, 1.4, hand=s, back=.12, lod=1, **WHITE), (.07, s * w * .26, h * .56)); C.knob(m, (.07, s * w * .485, h * .09), h * .10, 5, 4)
        else: C.block(m, 0, .10, *sorted((s * w * .36, s * w * .48)), h * .05, h * .42); C.block(m, 0, .11, *sorted((s * w * .21, s * w * .31)), h * .42, h * .70)
        for y0, z0, y1, z1, b in ((.10, .86, .26, .84, .34), (.28, .62, .43, .60, .34), (.17, .20, .33, .10, .26), (.02, .96, .15, 1.12, .28))[:4 if lod == 0 else 2]: C.leaf(m, [(.04, s * w * y0, h * z0), (.17, s * w * (y0 + y1) / 2, h * ((z0 + z1) / 2 + .08)), (.08, s * w * y1, h * z1)], (1, 0, 0), b * h * 1.4, 1, 3 if lod == 0 else 2, tip=False)
    if lod == 0: C.knob(m, (.12, 0, h * .99), r * .28, 6, 4)
    return m
def shield(lod=0, w=1.2, h=1.12, dome=True):
    """Domed boss in a rolled frame with two scrolls at its foot, on the ledge over the ground floor. dome=False: only the frame, for a lion's head. Zero point: middle of the foot, back on the wall."""
    m = new(dict(STONE, tint=(.60, .57, .50)))
    if lod == 2: q = [(-w / 2, 0), (w / 2, 0), (w * .45, h * .7), (0, h), (-w * .45, h * .7)]; m.add([(.02, y, z) for y, z in q] + [(.26, 0, h * .5)], [[i, (i + 1) % 5, 5] for i in range(5)], .85); return m
    k = dict(m_kw(m)); n = (22, 12)[lod]; a = np.arange(n + 1) * math.tau / n; R = [(1., 0, .5), (1.02, .16, .9), (.92, .21, 1.), (.80, .20, .8), (.76, .13, .5), (.70, .13, .6), (.68, .19, .9), (.58, .26, 1.), (.38, .32, 1.), (.18, .35, 1.)][::1 if lod == 0 else 2] + [(.01, .36, 1.)]
    dome and C.grid(m, [[(o + .03, w * .33 * g * math.cos(t), h * .54 + h * .38 * g * math.sin(t)) for t in a] for g, o, _ in R], (1, 0, 0), np.array([[t] for *_, t in R]))
    q = [(-.42, .06), (.42, .06), (.50, .30), (.44, .84), (.22, 1.0), (-.22, 1.0), (-.44, .84), (-.50, .30)]; m.add([(.07, w * y, h * z) for y, z in q], [list(range(8))], .62); C.sweep(m, [(w * y, h * z) for y, z in q], [(-.05, .0, .5), (-.05, .10), (.0, .10), (.0, 0, .5)], True)
    for s in (1, -1):
        m.join(C.volute(.20, 1.8, hand=s, back=.22, lod=1, **k), (.12, s * w * .40, .20)); m.join(C.volute(.19, 1.6, hand=-s, back=.18, lod=1, **k), (.12, s * w * .37, h * .84)); C.sweep(m, C.curve([(s * w * .47, h * .74), (s * w * .52, h * .55), (s * w * .47, h * .34)], 3 if lod == 0 else 1)[::-s], [(-.05, .06, .5), (-.04, .20), (.04, .20), (.05, .06, .5)])
        C.leaf(m, [(.14, s * .05, .06), (.27, s * .16, .10), (.20, s * .32, .05)], (1, 0, 0), .20, 1, 3, tip=False)
        if lod == 0: C.leaf(m, [(.20, s * .06, h * .97), (.30, s * .20, h * 1.0), (.20, s * .34, h * .98)], (1, 0, 0), .20, 1, 3, tip=False)
    return m
def m_kw(m): return dict(mat=m.mat, tint=m.tint) if hasattr(m, 'mat') else dict(STONE, tint=(.60, .57, .50))
def head(name, lod=0, far=False):
    """Head of the statues session on the wall; None far away or while it is not there."""
    f = HEADS / f'bank_{name}{"_far" if far else ""}.npz'
    if lod == 2 or not f.exists(): return None
    d = np.load(f); m = new(dict(STONE, tint=(.60, .57, .50)) if name == 'lion' else WHITE); g = np.asarray(d['col']).mean(1); m.add([tuple(p) for p in d['v']], [list(map(int, t)) for t in d['f']], np.clip(g / np.percentile(g, 90), 0, 1), True); return m
def lady(lod=0):
    """Bracket with the woman's head between the windows of the second floor, 1.9 high. Zero point: middle of its foot."""
    m = new(); m.join(C.console(.36, .30, .72, max(lod, 1), **WHITE), (0, 0, .74)); h = head('woman', lod); C.block(m, 0, .22, -.17, .17, 0, .12)
    if h:
        return m.join(h, (.10, 0, 1.19), scale=1.1)
    C.knob(m, (.20, 0, 1.22), (.17, .15, .22), *((10, 7), (7, 5), (5, 3))[lod]); C.knob(m, (.10, 0, 1.36), (.20, .27, .24), *((10, 6), (7, 5), (5, 3))[lod], .85)
    if lod == 2: return m
    for s in (1, -1): m.join(C.volute(.17, 1.5, hand=s, back=.14, lod=1, **WHITE), (.12, s * .27, 1.02)); m.join(C.volute(.12, 1.4, hand=-s, back=.12, lod=1, **WHITE), (.12, s * .25, 1.62)); C.leaf(m, [(.16, s * .05, .92), (.24, s * .16, .80), (.14, s * .27, .74)], (1, 0, 0), .20, 1, 3, tip=False)
    if lod == 0: C.knob(m, (.375, 0, 1.20), (.03, .025, .05), 5, 4); C.leaf(m, [(.14, 0, 1.55), (.24, 0, 1.72), (.18, 0, 1.86)], (1, 0, 0), .34, 1, 3, tip=False)
    return m
def pier_head(lod=0):
    """Head of a ground-floor pier: roll with spirals on top, long shield under it, a round boss in a scroll to each side, drops. 1.1 wide, 1.55 high; zero point: middle of its top, face of the pier."""
    k = dict(STONE, tint=(.58, .55, .48)); m = C.Piece(**k); C.block(m, 0, .08, -.44, .44, -1.30, -.02, .8); n = (14, 8, 6)[lod]; a = np.arange(n + 1) * math.tau / n
    if lod == 2: C.block(m, 0, .34, -.30, .30, -.40, 0); C.block(m, 0, .22, -.52, .52, -1.35, -.75); return m
    m.join(C.console(.46, .46, .95, 1, front=False, slab=False, **k)); C.grid(m, [[(o, .19 * g * math.cos(t), -.66 + .40 * g * math.sin(t) * (1 if math.sin(t) > 0 else 1.15)) for t in a] for g, o in ((1.15, .20), (1.05, .33), (.86, .30), (.5, .34), (.01, .36))], (1, 0, 0), np.array([[.45], [1.], [.6], [1.], [1.]]))
    for s in (1, -1):
        R = [(1., .06, .5), (.96, .20, .9), (.74, .22, 1.), (.66, .15, .55), (.34, .22, 1.), (.01, .27, 1.)][::1 if lod == 0 else 2] + ([] if lod == 0 else [(.01, .27, 1.)]); C.grid(m, [[(o, s * .37 + .21 * g * math.cos(t), -1.00 + .29 * g * math.sin(t)) for t in a] for g, o, _ in R], (1, 0, 0), np.array([[t] for *_, t in R]))
        m.join(C.volute(.16, 1.5, hand=-s, back=.16, lod=1, **k), (.16, s * .38, -.55)); C.leaf(m, [(.18, s * .04, -1.16), (.27, s * .12, -1.36), (.16, s * .22, -1.50)], (1, 0, 0), .26, 1, 3, tip=False)
        if lod == 0: C.leaf(m, [(.22, s * .20, -.26), (.30, s * .36, -.20), (.16, s * .48, -.34)], (1, 0, 0), .24, 1, 3, tip=False); C.leaf(m, [(.18, s * .28, -.72), (.26, s * .44, -.70), (.12, s * .56, -.80)], (1, 0, 0), .18, 1, 2, tip=False)
    return m


# --- windows, gates, iron ---
def sash(w, foot, spring, rise, lod, o=-.20, bent=False):
    """Glass, dark green frame, white wings and bars. bent: the cross bar swings up as on the first floor."""
    m = paint(GLASS); t = np.linspace(0, math.pi, (11, 7, 5)[lod]); L = [(w / 2, foot)] + ([(w / 2 * math.cos(q), spring + rise * math.sin(q)) for q in t] if rise else [(w / 2, spring), (-w / 2, spring)]) + [(-w / 2, foot)]; m.add([(o, y, z) for y, z in L], [list(range(len(L)))])
    if lod == 2: return m
    q = paint(IRON); C.sweep(q, L, [(-.05, o, .8), (-.05, o + .06), (0, o + .06)], True); h = spring - foot; zc = foot + h * (.70 if bent else .72 if not rise else 1.); m.join(q); q = paint(SASH); up = .10 if bent else 0
    for a, b in ((-w / 2 + .05, -.0), (.0, w / 2 - .05)): C.sweep(q, [(b, foot + .02), (b, zc + up * (1 - abs(b) * 2 / w)), (a, zc + up * (1 - abs(a) * 2 / w)), (a, foot + .02)], [(-.075, o + .005, .8), (-.075, o + .045), (0, o + .045)], True)
    if lod == 0:
        for y in (-w * .25, w * .25): C.block(q, o + .005, o + .035, y - .014, y + .014, foot + .08, zc); C.block(q, o + .005, o + .035, y - .014, y + .014, zc, spring + (rise * .8 if rise else 0) - .04)
        C.block(q, o + .005, o + .035, -w / 2 + .05, w / 2 - .05, foot + h * .52 - .014, foot + h * .52 + .014); C.block(q, o + .005, o + .035, -.014, .014, zc, spring + rise - .04)
    m.join(q); q = paint(IRON); K = [(y, zc + up * (1 - (2 * y / w) ** 2)) for y in np.linspace(w / 2, -w / 2, 7 if bent and lod == 0 else 3)]; C.sweep(q, K, [(-.05, o, .8), (-.05, o + .10), (.04, o + .10), (.04, o, .8)]); return m.join(q)
def rail(w, h, out, lod=0):
    """Iron balcony: flat rail, posts, S-curls between them, swelling front. out 0: a low rail inside the opening. Zero point: middle of the foot on the wall."""
    m = paint(IRON); e = out or .04; run = [(e, -w / 2), (e, w / 2)] if not out else [(0, -w / 2), (e, -w / 2), (e, w / 2), (0, w / 2)]
    if lod == 2: C.ledge(m, run, [(0, h - .05), (.02, h), (-.02, h)]); C.ledge(m, run, [(0, .02), (.01, h * .55), (-.01, h * .55)], tone=1.); return m
    for z, d in ((h, .022), (.06, .014)): C.ledge(m, run, [(-d, z - .02), (d, z - .02), (d, z + .015), (-d, z + .015)])
    n = max(2, round(w / (.34 if lod == 0 else .19))); ys = np.linspace(-w / 2, w / 2, n + 1); s = [(-.010, -.008), (-.010, .008), (.010, .008), (.010, -.008)]
    for y in ys: C.block(m, e - .009, e + .009, y - .009, y + .009, .0, h)
    if lod == 0:
        b = (h - .10) / 2; q = paint(IRON)
        for i, (y0, y1) in enumerate(zip(ys, ys[1:])): c, d, g = (y0 + y1) / 2, (y1 - y0) * .40, 1 if i % 2 else -1; C.sweep(q, C.curve([(c - g * d * .2, .08 + b * .55), (c - g * d, .08 + b * .35), (c - g * d * .3, .07), (c + g * d * .7, .08 + b * .7), (c - g * d * .7, .05 + b * 1.4), (c + g * d * .3, .06 + b * 1.95), (c + g * d, .02 + b * 1.6), (c + g * d * .2, b * 1.45)], 2)[::1], s)
        m.join(q, (e, 0, 0))
    if out: C.block(m, 0, e + .02, -w / 2 - .03, w / 2 + .03, -.05, 0)
    return m
def gate(w, foot, spring, rise, lod, o=-.42):
    """Dark green iron gate with glass behind."""
    m = paint(('paint', (.010, .022, .019))); t = np.linspace(0, math.pi, (11, 7, 5)[lod]); m.add([(o, y, z) for y, z in [(w / 2, foot), *[(w / 2 * math.cos(q), spring + rise * math.sin(q)) for q in t], (-w / 2, foot)]], [list(range(len(t) + 2))])
    if lod == 2: return m
    q = paint(IRON); H = spring - foot; [C.block(q, o, o + .05, y - .035, y + .035, foot, spring + (rise * .9 if abs(y) < .1 else 0)) for y in (-w / 2 + .04, 0, w / 2 - .04)]; [C.block(q, o, o + .045, -w / 2, w / 2, foot + H * k - .03, foot + H * k + .03) for k in (.02, .22, .74, .99)]
    if lod == 0:
        for y in np.linspace(-w / 2, w / 2, 9)[1:-1]: abs(y) > .05 and C.block(q, o, o + .025, y - .010, y + .010, foot, spring)
        for s in (1, -1):
            for z in (.33, .50, .62): C.sweep(q, C.curve([(s * w * .25 + .02, foot + H * z), (s * w * .25 + .10, foot + H * (z + .03)), (s * w * .25, foot + H * (z + .07)), (s * w * .25 - .14, foot + H * z), (s * w * .25, foot + H * (z - .07)), (s * w * .25 + .16, foot + H * (z - .03))], 2), [(-.013, o + .02), (-.013, o + .05), (.013, o + .05), (.013, o + .02)])
    return m.join(q)


# --- one front ---
def front(name='crucifixo', lod=0):
    """Whole front. Zero point: its left end, h over Z0."""
    S = FRONTS[name]; L = math.dist(S['a'], S['b']); M = L / 2 if name == 'crucifixo' else 7.2; B = 2.0 if name == 'crucifixo' else 1.72; B0 = .42; f = lod < 2; up = max(lod, 1); m = new(MINT);          # up: over 9 m high nobody gets nearer than 8 m
    street = lambda y: np.interp(y / L, np.linspace(0, 1, 7), S['z']) - Z0
    ax = sorted([*S['win'], M]); side = [y for y in S['win']]; mid = [(a + b) / 2 for a, b in zip(ax, ax[1:])]; wide = lambda y, k=0: 1.12 if y != M else 2.0; cut = lambda y: (0 if y == ax[0] else M + B if y > M and y == min(q for q in side if q > M) else mid[ax.index(y) - 1], L if y == ax[-1] else M - B if y < M and y == max(q for q in side if q < M) else mid[ax.index(y)]); c0 = S['corner'] < 0
    run = [(-.35, 0), (0, 0), (0, L)] if c0 else [(0, 0), (0, L), (-.35, L)]; bay = lambda: ([(-.35, 0)] if c0 else []) + [(0, 0), (0, M - B), (B0, M - B), (B0, M + B), (0, M + B), (0, L)] + ([] if c0 else [(-.35, L)]); led = lambda k, plan, prof: m.join(C.capped(new(k), plan, prof))
    # ground floor, stone
    g = new(STONE); P = S['pier']; n = (10, 6, 4)[lod]; head_ = pier_head(0 if f else 2); E = [0, *[(a + b) / 2 for a, b in zip([], [])]]; bounds = [0.] + [float(p) for p in P[1:-1]] + [L]
    for y0, y1, c in zip(bounds, bounds[1:], ax):
        wd = min(y1 - P[0] if y0 == 0 else y1 - y0, P[-1] - y0 if y1 == L else 9, y1 - y0) - 1.02; c = (max(y0, P[0]) + min(y1, P[-1])) / 2; ft = max(street(c - wd / 2), street(c + wd / 2)) + (.05 if c == M or abs(c - M) < .4 else .72); pierced(g, 0, y0, y1, -.6, 5.34, c, wd, ft, 4.25, .46, .42, n); q = gate(wd, ft, 4.25, .46, lod); m.join(q, (0, c, 0))
        for s in (1, -1): C.block(g, -.30, .07, *sorted((c + s * (wd / 2 - .012), c + s * (wd / 2 + .24))), 3.98, 4.22); f and C.block(g, 0, .05, *sorted((c + s * (wd / 2 + .02), c + s * (wd / 2 + .34))), 4.62, 4.86, .8)
        ft > street(c) + .4 and C.block(g, -.05, .10, c - wd / 2 - .05, c + wd / 2 + .05, ft - .12, ft); f and C.sweep(g, [(c + (wd / 2 + .05) * math.cos(t), 4.27 + .50 * math.sin(t)) for t in np.linspace(.35, math.pi - .35, n)], [(0, 0, .5), (0, .05), (.10, .07), (.13, 0, .5)])
    for p in P:
        z = street(p); h_ = min(.42, p - .02, L - p - .02); C.block(g, 0, .12, p - h_, p + h_, -.6, 4.30); g.join(head_, (.12, p, 4.38)); e = min(.50, p, L - p); C.ledge(g, [(0, p - e), (.12, p - e), (.12, p + e), (0, p + e)], [(.10, -.6), (.10, z + .86), (.0, z + 1.02, .8)] if f else [(.08, -.6), (.08, z + .9)])
        if f:
            for q in (-1, 1): C.sweep(g, [(p + q * .42 - .23, 4.62), (p + q * .42 + .23, 4.62)][::-1], [(-.14, 0, .5), (-.14, .20, .7), (-.07, .29), (.07, .29), (.14, .20), (.14, 0)])
            if z > .75: continue
            C.sweep(g, [(p + .27, z + 1.25), (p + .27, 2.42), *[(p + .27 * math.cos(t), 2.42 + .27 * math.sin(t)) for t in np.linspace(.4, math.pi - .4, 5)], (p - .27, 2.42), (p - .27, z + 1.25)], [(-.06, .19), (0, .17), (0, .11, .6)], True); g.add([(.19, p + y, h) for y, h in [(.21, z + 1.31), (.21, 2.42), *[(.21 * math.cos(t), 2.42 + .21 * math.sin(t)) for t in np.linspace(.4, math.pi - .4, 5)], (-.21, 2.42), (-.21, z + 1.31)]], [list(range(9))]); g.add([(.195, p + .055 * math.cos(t), 2.36 + .085 * math.sin(t)) for t in np.arange(8) * math.tau / 8], [list(range(8))], .15)
            C.block(g, .12, .22, p - .13, p + .13, z + 1.12, z + 1.42); C.knob(g, (.22, p, z + 1.27), (.09, .10, .10), 4, 3)
    if f:          # joints of the blocks: thin dark lines on piers and band
        J = lambda o, y0, y1, z0, z1: g.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], .42); turn = lambda y, s, z: g.add([(0, y, z), (.12, y, z), (.12, y, z + .012), (0, y, z + .012)][::s], [[0, 1, 2, 3]], .35)
        for p in P:
            h_ = min(.42, p - .02, L - p - .02)
            for i, z in enumerate(np.arange(street(p) + 1.62, 2.9, .62)): J(.1215, p - h_, p + h_, z, z + .012); turn(p + h_ + .0015, -1, z); turn(p - h_ - .0015, 1, z)
        for i, y in enumerate(np.arange(.62, L - .3, 1.24)): J(.0415, y, y + .012, 5.43, 5.93); J(.0015, y + .62, y + .632, 4.90, 5.30)
    m.join(g); led(STONE, run, [(0, 5.30, .6), (.10, 5.34, .8), (.10, 5.40), (.04, 5.42), (.04, 5.93), (-.02, 5.95), (-.1, 5.95)]); s0, l0 = shield(lod), head('lion', lod)
    s1 = shield(lod, dome=not l0)
    for i, p in enumerate(P):
        lion = l0 and (i in (1, 3, 4, 6) if name == 'crucifixo' else i in (2, 3)); m.join(s1 if lion else s0, (.04, p, 5.42)); lion and m.join(l0, (.09, p, 6.02))
    # walls with their openings
    for y in ax:
        a, b = cut(y) if y != M else (M - B, M + B); w = wide(y); o = 0 if y != M else B0
        for i, ((z0, z1), W) in enumerate(zip(((5.93, 8.55), (8.55, 13.0), (13.0, 15.9), (15.9, 19.0)), (W1, W2, W3, W4))):
            d = o if i else 0; r = W[2] if len(W) > 2 else 0; ww = w * (.62 if y == M and i == 3 else 1); pierced(m, d, a, b, z0, z1, y, ww, W[0], W[1], r, .20, n); m.join(sash(ww, W[0], W[1], r, lod, bent=i == 0), (d, y, 0))
    for s in (1, -1): C.grid(m, [[(0, M + s * B, z), (B0, M + s * B, z)] for z in (8.3, 19.4)], (0, s, 0), .9, False)
    m.add([(o, y, 8.3) for o, y in ((0, M - B), (0, M + B), (B0, M + B), (B0, M - B))], [[0, 1, 2, 3]], .5)
    if name == 'crucifixo': C.grid(m, [[(0, L, z), (-1.5, L, z)] for z in (-.6, 19.0)], (0, 1, 0), .9, False)
    else: C.grid(m, [[(0, 0, z), (-1.5, 0, z)] for z in (-.6, 19.0)], (0, -1, 0), .9, False)
    # first floor: ledges between the windows with lying shields, the zigzag ledge, crests under its peaks
    k1, k2, k3, k4 = crest(1.45, .56, lod, high=True), crest(.95, .72, lod, False, True), crest(1.40, .60, lod, high=True), crest(1.5, .62, up, False); w1 = 1.12 / 2; gaps = []; ed = [0.] + [q for y in side for q in (y - w1, y + w1)] + [L]
    for a, b in zip(ed[::2], ed[1::2]):
        for a, b in ((a, b),) if not a < M < b else ((a, M - B), (M + B, b)):
            if b - a > .5: gaps.append((a, b)); C.block(m_ := new(), 0, .20, a if a == 0 else a + .06, b if b == L else b - .06, 7.72, 7.96); m.join(m_); b - a > .9 and m.join(k1 if b - a > 1.5 else crest(1.0, .56, lod, high=True), (.02, (a + b) / 2 if 0 < a and b < L else S['pier'][0] if a == 0 else S['pier'][-1], 7.96))
    zig = [(0, 8.62)] + [q for y in side for q in ((y - .85, 8.62), (y, 9.22), (y + .85, 8.62))] + [(L, 8.62)]; j = [i for i, q in enumerate(zig) if q[0] > M][0]; sec = [(0, 0, .5), (.02, .10, .6), (.10, .12), (.12, .20, .7), (.20, .26), (.30, .26), (.33, .0)] if f else [(0, 0, .5), (.10, .22), (.33, .24), (.33, 0)]; lift = [(y, z - .30) for y, z in zig]; z_ = new(); C.sweep(z_, [(M - B, 8.32), *lift[:j][::-1]], sec) ; C.sweep(z_, [*lift[j:][::-1], (M + B, 8.32)], sec); C.ledge(z_, [(0, M - B - .02), (B0, M - B - .02), (B0, M + B + .02), (0, M + B + .02)], [(e, 8.32 + r, *t) for r, e, *t in sec]); m.join(z_)
    for y in side: m.join(k2, (.02, y, 8.02)); f and [m.join(C.roundel(.12, .10, max(lod, 1), **WHITE), (.0, y + s * .66, 8.16)) for s in (1, -1)]; m.join(rail(1.12, .52, 0, lod), (-.06, y, W1[0])); C.block(m, -.02, .05, y - .60, y + .60, 5.93, 5.98)
    # second floor: sills, slabs with crests, heads between the windows
    lady_ = lady(lod); r1 = rail(1.35, .72, .30, up)
    for y in side:
        q = new(); C.block(q, 0, .16, y - .72, y + .72, 9.82, 10.0); C.block(q, 0, .20, y - .70, y + .70, 11.62, 11.82); C.block(q, 0, .16, y - .72, y + .72, 13.47, 13.65); m.join(q); m.join(k3, (.03, y, 11.82)); m.join(k4, (.04, y, 14.98))
        q = new(MINT); C.sweep(q, [(y + .74 * math.cos(t), 14.55 + .66 * math.sin(t)) for t in np.linspace(0, math.pi, (10, 7, 4)[lod])], [(0, 0, .6), (.02, .12), (.13, .12), (.15, 0, .6)]); m.join(q); m.join(r1, (0, y, 16.14)); q = new(MINT); [C.block(q, 0, .18, *sorted((y + s * .56, y + s * .80)), 17.55, 17.85) for s in (1, -1)]; C.sweep(q, [(y + .60 * math.cos(t), 17.70 + .34 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, (7, 5, 3)[lod])], [(0, 0, .6), (.0, .18), (.12, .18), (.12, 0, .6)]); m.join(q)
    for p in P: (abs(p - M) > B + .8) and m.join(lady_, (0, p, 10.75))
    # ledges under the attic, broken by the arches; the eave
    A = [0.] + [q for y in side for q in (y - .92, y + .92)] + [L]; pr = [(0, 15.02, .6), (.04, 15.06), (.04, 15.14), (.13, 15.22, .7), (.15, 15.30), (0, 15.34, .9)]
    for a, b in zip(A[::2], A[1::2]):
        for a, b in ((a, b),) if not a < M < b else ((a, M - B), (M + B, b)): b - a > .2 and led(MINT, [(0, a), (0, b)], pr if f else pr[::2] + pr[-1:])
    for a, b in ((0, M - B), (M + B, L)): led(MINT, [(0, a), (0, b)], [(0, 15.94, .6), (.10, 16.02), (.10, 16.10), (0, 16.12, .9)])
    for i, p in enumerate(P): abs(p - M) > B + .3 and (m.join(crest(1.15, .5, up), (.10, p, 17.72)), C.block(q := new(), 0, .14, p - .62, p + .62, 17.58, 17.72), m.join(q))
    top = [(.02, 18.42, .7), (.06, 18.46), (.06, 18.56), (.12, 18.62, .6), (.16, 18.80), (.42, 18.92, .55), (.50, 19.10), (.55, 19.25), (.55, 19.40), (-.45, 19.42)] if f else [(0, 18.45, .7), (.12, 18.7, .5), (.55, 19.2), (.55, 19.4), (-.45, 19.42)]; [led(WHITE, l, top) for l in (([(-.35, 0)] if c0 else []) + [(0, 0), (0, M - B - .05)], [(0, M + B + .05), (0, L)] + ([] if c0 else [(-.35, L)]))]
    crown = paint(IRON); y0, y1 = (-.45, L) if c0 else (0, L + .45)
    if f:
        for a, b in ((y0, M - B - .1), (M + B + .1, y1)):
            for z in (19.48, 19.92): C.block(crown, .43, .47, a, b, z, z + .03)
            n_ = max(2, round((b - a) / (.95 if lod == 0 else 1.9)))
            for y in np.linspace(a, b, n_ + 1): C.block(crown, .435, .465, y - .015, y + .015, 19.40, 20.05); lod == 0 and C.sweep(crown, [(y + .10 * math.cos(t), 20.16 + .14 * math.sin(t)) for t in np.arange(8) * math.tau / 8], [(0, .44), (0, .46), (.018, .46), (.018, .44)], True)
            for u, v in zip(*(lambda q: (q, q[1:]))(np.linspace(a, b, max(2, round((b - a) / .48)) + 1))) if lod == 0 else (): C.sweep(crown, [(u, 19.51), ((u + v) / 2, 19.90), (v, 19.51)][::-1], [(-.009, .44), (-.009, .46), (.009, .46), (.009, .44)])
    m.join(crown)
    # middle bay: two great consoles, balcony, carved frames, gable
    q = new(); con = C.console(.52, B0 + .22, 2.05, 0 if f else 2, **WHITE); [q.join(con, (.0, M + s * (B - .32), 8.32)) for s in (1, -1)]; C.block(q, 0, B0 - .02, M - .30, M + .30, 7.98, 8.32); q.join(rail(2.7, .95, .42, lod), (B0, M, 8.72)); w = 1.0
    q.join(C.frame(C.rect(2.0, W2[1] - W2[0] + .0), .14, .07, lod=lod, **WHITE), (B0, M, W2[0])); q.join(crest(2.3, 1.05, lod, high=True), (B0 + .04, M, 11.72)); C.block(q, B0, B0 + .34, M - .42, M + .42, 11.62, 11.86); C.block(q, B0, B0 + .30, M - .5, M + .5, 12.72, 12.92)
    for s in (1, -1): v_ = crest(1.55, .62, lod, high=True); v_.v = [(o * 1.4, s * z, y) for o, y, z in v_.v]; v_.f = v_.f if s < 0 else [x[::-1] for x in v_.f]; q.join(v_, (B0 + .02, M + s * (B - .75), 11.0)); C.block(q, B0, B0 + .20, *sorted((M + s * (B - .72), M + s * (B - .20))), 9.92, 10.12)
    C.block(q, B0, B0 + .14, M - 1.15, M + 1.15, 13.47, 13.65); C.block(q, B0, B0 + .50, M - .62, M + .62, 12.92, 13.10); q.join(crest(2.4, 1.0, lod, high=True), (B0 + .04, M, 14.98)); a_ = B - .62          # ledge on the two strips of the bay, white leaves above it
    for s in (1, -1):
        for prof in ([(0, 14.95, .5), (.10, 15.02), (.10, 15.12, .7), (.24, 15.24), (.26, 15.42), (0, 15.52)],): q.join(C.ledge(new(MINT), ([(0, M - B), (B0, M - B), (B0, M - a_)] if s < 0 else [(B0, M + a_), (B0, M + B), (0, M + B)]), prof if f else prof[::2] + prof[-1:]))
        v_ = crest(1.5, .55, up); v_.v = [(o * 1.2, -z, y) for o, y, z in v_.v]; v_ = v_ if s < 0 else v_.mirror(); q.join(v_, (B0, M + s * (B - .10), 16.35))
    # gable: tall attic behind, two concave wings that end in scrolls, shield with a lion's face between them, bowed cornice (laser: top 20.1 over sea level)
    G = new(MINT); g0, g1 = 23.55, B - .12; C.block(G, -.6, B0 - .22, M - g1, M + g1, 18.9, g0); C.block(G, B0 - .22, B0 - .10, M - .75, M + .75, 20.9, 23.2)
    for s in (1, -1): C.block(G, B0 - .22, B0 - .06, *sorted((M + s * g1, M + s * (g1 - .42))), 19.2, 23.2); f and q.join(crest(.62, .40, up), (B0 - .08, M + s * (g1 - .55), 22.7))
    m.join(G); q.join(C.gable('arc', 2 * g1 + .7, .85, .40, .24, .05, lod=lod, **MINT), (B0 - .22, M, 23.85)); q.join(C.ledge(new(MINT), [(-.6, M - g1), (B0 - .22, M - g1), (B0 - .22, M + g1), (-.6, M + g1)], [(0, 23.2, .5), (.16, 23.36), (.18, 23.5, .7), (.36, 23.62), (.38, 23.85), (0, 23.87)])); q.join(crest(1.5, .42, up), (B0 - .12, M, 23.95))
    bk = new(MINT); L_ = [(M + y, 23.8 + z) for y, z in C.hood_line('arc', 2 * g1 + .7, .85, 8)]; C.grid(bk, [[(-.6, y, 23.8), (-.6, y, z + .42)] for y, z in L_], (-1, 0, 0), .8, False); C.grid(bk, [[(-.6, y, z + .42), (B0 + .02, y, z + .42)] for y, z in L_], (0, 0, 1), .9, False); [C.grid(bk, [[(-.6, M + s * (g1 + .35), z), (B0 + .02, M + s * (g1 + .35), z)] for z in (23.8, 24.22)], (0, s, 0), .8, False) for s in (1, -1)]; m.join(bk)
    for s in (1, -1):
        w_ = C.scroll([(B + .42, 0), (B + .10, .38), (B - .55, .95), (B - .95, 1.75)], .52, .62, .62, hand=-1, lod=up, **WHITE); w_ = w_ if s > 0 else w_.mirror(); q.join(w_, (B0 - .15, M, 18.75)); C.grid(q, [[(B0 + .12, M + s * y, 18.70), (B0 + .12 + .10 * (h > .2), M + s * y, 18.75 + h)] for y, h in ((B + .3, .05), (B, .5), (B - .55, 1.0), (.4, 1.6), (0, 1.8))], (1, 0, 0), (.6, .95), False)
        if f: v_ = crest(1.5, .6, up); v_ = v_ if s > 0 else v_.mirror(); q.join(v_, (B0 + .16, M + s * 1.05, 18.78))
    l_ = head('lion', lod, far=True); sh = shield(up, 1.5, 1.6, dome=not l_); sh.t = [tuple(c * k for c, k in zip(t, (1.2, 1.25, 1.32))) for t in sh.t]; q.join(sh, (B0 + .25, M, 19.75)); l_ and q.join(l_, (B0 + .30, M, 20.6), scale=1.3); return m.join(q)
def world(lod=0, name=None, normals=False):
    """{material: (triangles (n, 3, 3) in project metres, uv in metres, colours (n, 3, 3))} of both fronts or one; normals=True adds the directions (n, 3, 3) as a fourth part: use it, else rounded stone shows facets."""
    from madalena import world as place; out = {}
    for k in (name,) if name else FRONTS:
        p = front(k, lod); p.v = [(o, y, h + Z0) for o, y, h in p.v]
        for mat, t in place(p, FRONTS[k]['a'], FRONTS[k]['b'], normals).items(): out.setdefault(mat, []).append(t)
    return {mat: tuple(np.concatenate([t[i] for t in l]) for i in range(3 + normals)) for mat, l in out.items()}


if __name__ == '__main__':
    import look, sys; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; lod = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    for i in (0, 1, 2): print('lod', i, *(f'{k} {p.count()}' for k, p in dict(crest=crest(1.4, .6, i), shield=shield(i), pier_head=pier_head(i), lady=lady(i), sash=sash(1.12, 6, 8, 0, i, bent=True), rail=rail(1.35, .7, .3, i), gate=gate(2, 1, 4.2, .4, i), crucifixo=front('crucifixo', i), conceicao=front('conceicao', i)).items()))
    for name, k, az, el in (('front', 'crucifixo', 0, -8), ('street', 'crucifixo', -42, -34), ('conceicao', 'conceicao', 0, -8)): im = look.draw(front(k, lod), 1500, az, el, True, sun=(.62, -.35, .70))[0]; f = out / f'bank-{name}.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
    a, b = (Image.open(out / f'bank-{n}.png') for n in ('front', 'street')); b = b.resize((b.width * a.height // b.height, a.height)); o = Image.new('RGB', (a.width + b.width, a.height)); o.paste(a, (0, 0)); o.paste(b, (a.width, 0)); o.resize((o.width // 2, o.height // 2)).save(out.parents[1] / 'shots/10-bank.jpg', quality=84)
