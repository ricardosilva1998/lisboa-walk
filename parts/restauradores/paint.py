# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of the station and the monuments, painted with numpy; nothing is taken from photos. Row 0 is the bottom.
Carving is drawn as heights in metres on one sheet, W x H metres, that repeats along u. The same heights shape the mesh (station.band) and the normal map.
blender -b --factory-startup -P parts/restauradores/paint.py -- [names]     paints them again"""
import importlib.util, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place      # ours, before other parts' folders join: theirs have a place.py too, and Carmo's rewrites its data when it is loaded
[sys.path.insert(1, str(HERE.parent / p)) for p in ('buildings', 'carmo', 'arch')]
import tex, relief
from tex import fbm, smooth, hexc, save
TEX = HERE / 'tex'; CACHE = HERE / 'cache'
SIZE = dict(ashlar=6.4, dressed=2.4, far_ashlar=6.4)
W, H, PX = 4.96, 2.48, 4.96 / 2048                      # the carving sheet
ROW = dict(vine=(.02, .47), leaves=(.52, .16), rosettes=(.71, .50), twist=(1.24, .40), rope=(1.67, .14), motifs=(1.84, .62))      # lower edge and height of each strip
MOTIF = dict(rosette=(.02, .02, .46), king=(.60, .02, .58), leaf=(1.30, .02, .58), cup=(2.0, .02, .58),
             scroll=(2.66, .02, .46), shell=(3.16, .02, .58), profile=(3.80, .02, .46), crown=(4.32, .02, .58))      # u, v from the strip's lower edge, size
def nor(h, px, k=1.):
    g = [np.clip((np.roll(h, -1, a) - np.roll(h, 1, a)) * k / px / 2, -1.8, 1.8) for a in (1, 0)]; n = np.stack([-g[0], -g[1], np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
class Sheet(relief.Pic):
    def leaf(s, u, z, ang, L, w, h, base=0., lobes=0):
        """Leaf from its foot (u, z) in direction ang: raised edges, sunk rib; lobes for oak leaves. Kept here: the arch's own leaf has changed since."""
        S, X, Y = s.win(u - L, u + L, z - L, z + L); c, k = math.cos(ang), math.sin(ang); x = ((X - u) * c + (Y - z) * k) / L; y = np.abs((Y - z) * c - (X - u) * k) / w
        e = np.sin(np.pi * np.clip(x, 0, 1) ** .8) * (1 + (.32 * np.cos(x * math.tau * lobes) if lobes else 0)); q = y / np.maximum(e, 1e-3); s.top(S, np.where((x > 0) & (x < 1) & (q < 1), base + h * np.sqrt(np.maximum(1 - q ** 4, 0)) * (.62 + .38 * np.minimum(q * 1.6, 1)) * (.75 + .25 * x), 0))
def pic(w, h): relief.U0, relief.U1, relief.Z0, relief.Z1 = 0, w, 0, h; return Sheet(PX)
def rosette(p, x, y, s, base=0.):
    """Square flower of eight curled leaves with a button."""
    for i in range(4): a = i * math.pi / 2 + math.pi / 4; p.leaf(x, y, a, s * .66, s * .20, .055, base, 2)
    for i in range(4): a = i * math.pi / 2; p.leaf(x, y, a, s * .46, s * .17, .045, base, 2)
    p.blob(x, y, s * .14, s * .14, .06, base=base); p.stroke([(x + s * .2 * math.cos(t), y + s * .2 * math.sin(t)) for t in np.linspace(0, math.tau, 13)], s * .035, .05, base)
def bust(p, u, v, s):
    """Man with a full moustache in a uniform with a high collar, seen a little from his right (photo 531): fills a round field s wide. Lengths are parts of s from the middle."""
    x0, y0 = u + s / 2, v + s / 2; B = lambda x, y, a, b, h, base=0., rot=0., flat=.5: p.blob(x0 + x * s, y0 + y * s, a * s, b * s, h, rot, base, flat); S = lambda q, w, h, base=0., g=0.: p.stroke([(x0 + a * s, y0 + b * s) for a, b in q], np.multiply(w, s), h, base, groove=g)
    for g in (-1, 1): S([(g * .05, -.30), (g * .20, -.355), (g * .315, -.42)], [.085, .085, .05], [.055, .045, .02])      # shoulders, cut off in a curve
    B(0, -.375, .24, .085, .05); S([(-.02, -.44), (0, -.37), (.005, -.30)], .012, .010, .05); [B(.004, -.42 + i * .05, .012, .012, .012, .055) for i in range(3)]
    S([(-.105, -.265), (0, -.285), (.105, -.262)], .05, .075); S([(-.11, -.235), (0, -.255), (.11, -.232)], .012, .088)       # collar
    B(0, -.17, .10, .13, .062); B(.005, .06, .165, .235, .080, flat=.42); B(.01, .02, .135, .20, .094, flat=.45); B(.012, -.095, .115, .115, .092, flat=.45)        # neck, skull, face, jaw
    B(.012, .165, .115, .075, .098, flat=.45); [B(.012 + g * .070, -.005, .062, .080, .092, flat=.9) for g in (-1, 1)]                            # forehead, cheeks
    for g in (-1, 1):
        S([(.012 + g * .022, .092), (.012 + g * .065, .101), (.012 + g * .118, .080)], .020, .108); B(.012 + g * .064, .046, .040, .026, -.008, .098); B(.012 + g * .064, .044, .026, .015, .100); S([(.012 + g * .028, .050), (.012 + g * .062, .066), (.012 + g * .100, .048)], .007, .108)      # brow, deep socket, eye, lid
        S([(.012 + g * .006, -.054), (.012 + g * .060, -.066), (.012 + g * .118, -.094)], [.030, .032, .014], [.128, .124, .108], g=.10)      # moustache
    S([(.014, .09), (.016, .045), (.018, -.012)], [.014, .018, .028], [.112, .124, .138]); [B(.018 + g * .026, -.018, .017, .015, .122) for g in (-1, 1)]     # nose
    S([(-.030, -.112), (.012, -.118), (.054, -.112)], .013, .110); B(.012, -.168, .052, .038, .112, flat=.8)                                                     # lip, chin
    for g in (-1, 1): S([(g * .03, -.29), (g * .10, -.33), (g * .17, -.44)], .009, .066); [B(g * (.20 + i * .035), -.375 - i * .012, .016, .024, .062) for i in range(3)]      # edges of the coat, epaulettes
    for g in (-1, 1): B(g * .158, .010, .020, .036, .066)       # ears, close to the head
    r = np.random.default_rng(3)
    for i in range(15): a = -1.45 + i * .207; q = .012 + .142 * math.sin(a), .125 + .125 * math.cos(a); w = r.uniform(-.25, .25); S([(q[0] * .86, q[1] - .045), q, (q[0] + .035 * math.sin(a + w), q[1] + .028 * math.cos(a + w))], [.020, .022, .014], [.101, .097, .082], g=.05)      # short combed hair
def profile(p, u, v, s):
    """Head seen from the side, looking to the right (photo 412), cut off at the neck."""
    x0, y0 = u + s / 2, v + s / 2; X = lambda q: [(x0 + a * s, y0 + b * s) for a, b in q]
    line = [(-.16, -.36), (-.03, -.40), (.12, -.36), (.09, -.25), (.10, -.21), (.205, -.215), (.225, -.165), (.205, -.135), (.235, -.105), (.225, -.075), (.215, -.05), (.275, -.02), (.225, .085), (.215, .11), (.235, .20), (.18, .31), (.05, .385), (-.12, .375), (-.25, .27), (-.285, .10), (-.23, -.05), (-.155, -.15), (-.15, -.26)]
    P = relief.smooth(np.array(X(line + line[:1])), 4)[:-1]; A, Y, Z = p.win(x0 - s * .5, x0 + s * .5, y0 - s * .5, y0 + s * .5); Y, Z = np.broadcast_arrays(Y, Z); d = np.full(Y.shape, 9.); ins = np.zeros(Y.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; t = np.clip(((Y - a[0]) * e[0] + (Z - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(Y - a[0] - t * e[0], Z - a[1] - t * e[1])); ins ^= ((a[1] > Z) != (b[1] > Z)) & (Y < e[0] * (Z - a[1]) / (e[1] + 1e-12) + a[0])
    p.top(A, np.where(ins, .018 + .056 * np.sqrt(np.clip(1 - (1 - np.minimum(d / (s * .20), 1)) ** 2, 0, 1)), 0).astype(np.float32)); S = lambda q, w, h, b=0., g=0.: p.stroke(X(q), np.multiply(w, s), h, b, groove=g)
    S([(.15, .115), (.20, .125), (.225, .108)], .014, .012, .062); p.blob(x0 + .165 * s, y0 + .070 * s, .030 * s, .014 * s, .012, base=.062); S([(.17, -.055), (.205, -.048)], .014, .010, .062); S([(.15, -.115), (.21, -.112)], .007, .010, .062); p.blob(x0 - .035 * s, y0 + .0 * s, .032 * s, .055 * s, .016, base=.070)
    for i in range(11): a = .15 + i * .29; r0, r1 = .11, .285; S([(-.03 + r0 * math.cos(a), .10 + r0 * math.sin(a)), (-.05 + .2 * math.cos(a + .25), .11 + .2 * math.sin(a + .25)), (-.05 + r1 * .9 * math.cos(a + .45), .10 + r1 * .93 * math.sin(a + .45))], [.022, .034, .016], [.072, .070, .040], .008, .14)
def scroll(p, u, v, s):
    """Acanthus leaf that climbs from the lower left and rolls up into a knob at the upper right."""
    x0, y0 = u + s / 2, v + s / 2; T = np.linspace(2.75, -3.6, 14); R = np.linspace(.29, .07, 14); c = (.10, .10); q = [(-.36, -.42), (-.31, -.24), (-.22, -.02)] + [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t, r in zip(T, R)]; X = lambda q: [(x0 + a * s, y0 + b * s) for a, b in q]
    p.blob(x0 + c[0] * s, y0 + c[1] * s, .30 * s, .30 * s, .035, flat=.2); p.stroke(X(q), np.multiply([.05, .075, .085] + list(np.linspace(.085, .045, 14)), s), [.03, .05, .065] + list(np.linspace(.075, .085, 14)), n=5, groove=.30); p.blob(x0 + c[0] * s, y0 + c[1] * s, .085 * s, .085 * s, .10)
    for i, t in enumerate(np.linspace(2.9, -1.3, 8)): p.leaf(x0 + (c[0] + .25 * math.cos(t)) * s, y0 + (c[1] + .25 * math.sin(t)) * s, t - .75, .17 * s, .085 * s, .062)
    for a, b, t, l in ((-.32, -.33, 2.2, .15), (-.29, -.19, 2.3, .18), (-.22, -.02, 2.3, .20), (-.33, -.34, -.1, .26), (-.26, -.16, -.35, .24), (-.33, -.40, .5, .30)): p.leaf(x0 + a * s, y0 + b * s, t, l * s, .095 * s, .055, lobes=1)
def shell(p, u, v, s):
    """Carved crown on the two outer balustrades: a pair of rolled acanthus leaves, a cup and a pointed top (photo 412)."""
    x0 = u + s / 2; X = lambda q, g=1: [(x0 + g * a * s, v + b * s) for a, b in q]
    p.blob(x0, v + .22 * s, .17 * s, .22 * s, .075, flat=.35); p.blob(x0, v + .56 * s, .17 * s, .12 * s, .075, flat=.35)
    for g in (1, -1):
        T = np.linspace(-1.9, 4.6, 14); R = np.linspace(.200, .05, 14); c = (.225, .265); q = [(.02, .075), (.09, .07)] + [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t, r in zip(T, R)]; p.blob(x0 + g * c[0] * s, v + c[1] * s, .19 * s, .20 * s, .045, flat=.25)
        p.stroke(X(q, g), np.multiply([.05, .055] + list(np.linspace(.07, .035, 14)), s), [.05, .07] + list(np.linspace(.085, .10, 14)), n=5, groove=.35); p.blob(x0 + g * c[0] * s, v + c[1] * s, .05 * s, .05 * s, .115)
        for t in np.linspace(-1.3, 1.9, 7): a = c[0] + .15 * math.cos(t), c[1] + .15 * math.sin(t); w = t + .5; p.leaf(x0 + g * a[0] * s, v + a[1] * s, w if g > 0 else math.pi - w, .115 * s, .055 * s, .080)
        for i, (a, b, t, l) in enumerate(((.02, .44, .95, .26), (.03, .47, .45, .24), (.03, .52, .0, .20), (.02, .42, 1.3, .26))): p.leaf(x0 + g * a * s, v + b * s, t if g > 0 else math.pi - t, l * s, .085 * s, .085, lobes=1)
        p.stroke(X([(.03, .10), (.075, .22), (.03, .36)], g), .02 * s, .10); p.stroke(X([(0, .68), (.10, .665), (.15, .69)], g), [.024 * s, .026 * s, .015 * s], .09)
    for y, w, h in ((.40, .10, .02), (.71, .105, .022), (.765, .085, .022), (.80, .07, .025)): p.stroke([(x0 - w * s, v + y * s), (x0 + w * s, v + y * s)], h * s, .09)
    p.stroke([(x0, v + .80 * s), (x0, v + .97 * s)], [.055 * s, .018 * s], [.085, .05]); p.blob(x0, v + .955 * s, .032 * s, .032 * s, .075); p.leaf(x0, v + .06 * s, math.pi / 2, .30 * s, .07 * s, .095)
def crown(p, u, v, s):
    """Leaf crown on the tip of the first-floor arches: a ring, two storeys of leaves that roll outwards, a bud between them."""
    x0 = u + s / 2; p.blob(x0, v + .40 * s, .25 * s, .34 * s, .05, flat=.25); [p.stroke([(x0 - w * s, v + y * s), (x0, v + (y - .02) * s), (x0 + w * s, v + y * s)], .032 * s, .085) for y, w in ((.06, .13), (.13, .17))]; p.stroke([(x0, v + .15 * s), (x0, v + .95 * s)], [.05 * s, .035 * s], .095)
    for g in (1, -1):
        for y, r, h in ((.30, .115, .08), (.60, .135, .085)):
            c = (.235, y + .06); T = np.linspace(3.6, -2.6, 12); q = [(.05, y - .15), (.10, y - .02)] + [(c[0] + k * math.cos(t), c[1] + k * math.sin(t)) for t, k in zip(T, np.linspace(r, .035, 12))]; p.stroke([(x0 + g * a * s, v + b * s) for a, b in q], np.multiply([.04, .05] + list(np.linspace(.052, .03, 12)), s), [.06, .075] + list(np.linspace(h, h + .02, 12)), n=5, groove=.3); p.blob(x0 + g * c[0] * s, v + c[1] * s, .04 * s, .04 * s, h + .03)
            for t in (2.5, 1.5, .5, -.5): p.leaf(x0 + g * (c[0] + .08 * math.cos(t)) * s, v + (c[1] + .08 * math.sin(t)) * s, t if g > 0 else math.pi - t, .10 * s, .055 * s, h)
    p.leaf(x0, v + .30 * s, math.pi / 2, .34 * s, .07 * s, .11, lobes=1)
def carving():
    """Heights of all strips, drawn from photos 446, 459 and 531 by eye."""
    f = CACHE / 'carving.npy'; key = (HERE / 'paint.py').read_bytes().split(b'def carved')[0]; k = CACHE / 'carving.key'
    if f.exists() and k.exists() and k.read_bytes() == key: return np.load(f)
    A = np.zeros((1024, 2048), np.float32)
    def lay(row, w, draw, n):
        """Draw one stretch of w metres with its neighbours' overlaps, repeat it n times."""
        y0, h = ROW[row]; p = pic(3 * w, h); [draw(p, w * i, h) for i in range(-1, 4)]; m = 2048 // n; a = p.H[:, m:2 * m]; j = round(y0 / PX); A[j:j + a.shape[0]] = np.tile(a, (1, n))[:, :2048]
    def vine(p, x, h):
        c = h / 2; g = .44
        for s in (1, -1):
            v = lambda *q: [(x + a, c + s * b) for a, b in q]
            p.stroke(v((0, .035), (.07, .10), (.17, .165), (.29, .175), (.385, .12), (.40, .06), (.35, .035)), [.026, .034, .036, .036, .034, .026, .018], [.05, .065, .07, .07, .07, .06, .05], groove=g); p.stroke(v((.33, .165), (.44, .150), (.53, .09), (.62, .035)), [.03, .034, .034, .028], [.05, .07, .07, .055], groove=g)
            p.leaf(x + .42, c + s * .15, s * .9, .12, .035, .05); p.leaf(x + .10, c + s * .12, math.pi - s * .9, .11, .035, .05); p.blob(x + .345, c + s * .04, .028, .028, .065)
            for a, b in ((.60, .055), (.62, .02)): p.blob(x + a, c + s * b, .022, .035, .085)
        p.leaf(x + .10, c, .45, .17, .045, .06); p.leaf(x + .10, c, -.45, .17, .045, .06); p.leaf(x + .09, c, 0, .16, .05, .07); p.stroke([(x, c), (x + .11, c)], .02, .055)
        for i in range(6):
            for j in range(-2, 3):
                if abs(j) <= 2.4 - i * .42: p.blob(x + .235 + i * .024, c + j * .024 + (i % 2) * .012, .0155, .0155, .066 - .004 * abs(j))
    lay('vine', .62, vine, 8)
    def leaves(p, x, h):
        p.stroke([(x, h * .5), (x + .08, h * .72), (x + .155, h * .5), (x + .235, h * .28), (x + .31, h * .5)], .011, .035); 
        for a, b, s in ((.05, .62, 1), (.20, .38, -1)): p.leaf(x + a, h * b, s * 1.0, .085, .032, .04, 0, 2); p.leaf(x + a + .02, h * b, -s * .95, .085, .030, .036, 0, 2); p.blob(x + a + .075, h * (b - .02 * s), .014, .014, .04)
        for v in (.012, h - .012): p.stroke([(x, v), (x + .31, v)], .010, .03)
    lay('leaves', .31, leaves, 16)
    lay('rosettes', .62, lambda p, x, h: rosette(p, x + .31, h / 2, .30), 8)
    def twist(p, x, h):
        for i in (0, 1): p.stroke([(x - .08, h * (i - .2)), (x + .39, h * (i + 1.2))], .012, .022); p.stroke([(x - .08, h * (1.2 + i)), (x + .39, h * (i - .2))], .012, .022)
        for u, v in ((.155, 0), (.155, 1), (0, .5), (.31, .5), (.155, .5), (0, 0), (0, 1), (.31, 0), (.31, 1)): p.blob(x + u, h * v, .03, .035, .02)
    lay('twist', .31, twist, 16)
    lay('rope', .155, lambda p, x, h: [p.stroke([(x + i * .0775 - .06, -.02), (x + i * .0775, h / 2), (x + i * .0775 + .06, h + .02)], .041, .030) for i in range(-1, 3)], 32)
    y0, h = ROW['motifs']; p = pic(W, h); u, v, s = MOTIF['rosette']; rosette(p, u + s / 2, v + s / 2, s * .92)
    bust(p, *MOTIF['king']); profile(p, *MOTIF['profile']); scroll(p, *MOTIF['scroll']); shell(p, *MOTIF['shell']); crown(p, *MOTIF['crown'])
    for n in ('king', 'profile', 'scroll', 'shell', 'crown'):               # hand-worn: no edge sharper than a few millimetres
        a, c, e = MOTIF[n]; q = np.s_[int(c / PX):int((c + e) / PX), int(a / PX):int((a + e) / PX)]; g = p.H[q]
        for ax in (0, 1, 0, 1): g = (np.roll(g, 1, ax) + 2 * g + np.roll(g, -1, ax)) / 4
        g[:2] = g[-2:] = 0; g[:, :2] = g[:, -2:] = 0; p.H[q] = g
    u, v, s = MOTIF['leaf']; p.stroke([(u + s / 2, v), (u + s / 2, v + s * .9)], .02, .06)                # curled leaf standing upright
    for i, (a, l) in enumerate(((.45, .30), (.8, .30), (1.2, .22))): [p.leaf(u + s / 2, v + .05 + i * .12, math.pi / 2 - q * a, l, .07, .07, 0, 3) for q in (1, -1)]
    p.leaf(u + s / 2, v + .1, math.pi / 2, .46, .09, .09, 0, 3)
    u, v, s = MOTIF['cup']; [p.leaf(u + s / 2, v + .02, math.pi / 2 - a, .5, .075, .07, 0, 2) for a in (-.9, -.45, 0, .45, .9)]
    j = round(y0 / PX); A[j:j + p.h] = p.H[:1024 - j]
    CACHE.mkdir(exist_ok=True); np.save(f, A); k.write_bytes(key); return A
def carved():
    """Colour: the wall's cream stone, dirt in the hollows, worn tops lighter."""
    A = carving(); n = 1024; tex.R = np.random.default_rng(5)
    def blur(a, s): f = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * f, a.shape)
    low = blur(A, 9) - A; near = blur(A, 3) - A; g, f = np.tile(fbm(n, n, 1.4, 3), (1, 2)), np.tile(fbm(n, n, .7, 60), (1, 2))
    c = hexc('deceb4') * (1 + .02 * g + .02 * f)[..., None]; hollow = np.clip(low * 34 + near * 30 + .10 * g, 0, 1) * (1 - np.exp(-A.max() * 9)); hollow[A < 1e-4] *= .75
    c += (.62 * hollow)[..., None] * (hexc('6f6353') - c)
    j = round(ROW['motifs'][0] / PX); m = c[j:].mean((0, 1)); B = blur(A, .8); dark = np.clip((blur(A, 2.) - B) * 170, 0, 1) * .34 + np.clip((np.roll(B, -1, 0) - np.roll(B, 1, 0)) / PX * .12, -.08, .18); c[j:] *= (1 - dark[j:])[..., None]; c[j:] *= m / c[j:].mean((0, 1))      # heads and scrolls: lines and undersides stay readable from the street
    save(c, 'carved_c', 86); save(nor(A + .0004 * f, PX, .9), 'carved_n', 70)
def carmo():
    """The Carmo painter: its stone courses and its clock face."""
    s = importlib.util.spec_from_file_location('carmo_paint', HERE.parent / 'carmo/paint.py'); C = importlib.util.module_from_spec(s); s.loader.exec_module(C); tex.TEX = TEX; return C
def blocks(n, size, rows, long, seed):
    """Straight courses of sawn stone: block number and distance in metres to the nearest joint for each pixel."""
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) * size / n; ch = size / rows; row = (y / ch).astype(int); dz = np.minimum(y - row * ch, (row + 1) * ch - y); dx = np.zeros_like(y); idx = np.zeros(y.shape, int); k = 0
    for i in range(rows):
        q = row == i; m = round(size / long); w = r.uniform(.7, 1.3, m); c = np.r_[0, np.cumsum(w / w.sum())] * size; u = (x[q] + r.uniform(0, size)) % size; j = np.clip(np.searchsorted(c, u) - 1, 0, m - 1); dx[q] = np.minimum(u - c[j], c[j + 1] - u); idx[q] = k + j; k += m
    return idx, np.minimum(dz, dx), k
ASHLAR, DRESSED = (.8621, .8007, .6978), (.8656, .8034, .7010)      # mean colours; avenida.py corrects for them, so they stay when the pattern changes
def ashlar():
    """Pale limestone blocks of the wall: courses of 40 cm, fine joints, every block its own tone (+-3 %, from pale to warm, never green), soft clouds, faint rust and grey (photo 412)."""
    n, S = 2048, SIZE['ashlar']; idx, d, k = blocks(n, S, 16, 1.05, 61); r = np.random.default_rng(62); a, b, f, g = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 14), fbm(n, n, .7, 70), fbm(n, n, 1.3, 5); t, hue = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(2)]
    joint = smooth(.0045, .0015, d + .0008 * f) * (.45 + .55 * smooth(-1., 1., g)); c = hexc('deceb4') * (1 + .018 * np.clip(t, -1.9, 1.9) + .006 * a + .006 * b + .010 * f)[..., None]; c *= 1 + np.array((.002, -.001, -.004)) * (hue + .8 * a)[..., None]; c += (.07 * smooth(.9, 2.4, a + .5 * b))[..., None] * (hexc('a89c8a') - c); c += (.45 * joint)[..., None] * (hexc('83786a') - c); c *= 1 - (.10 * smooth(1.6, 2.6, f + .4 * b))[..., None]
    save(c * np.array(ASHLAR) / c.mean((0, 1), dtype=float), 'ashlar_c', 85); save(nor(.0006 * b + .0004 * f - .003 * joint + .0010 * t, S / n), 'ashlar_n', 45)
def courses():
    """Faint picture for the light version of the station: the same blocks as ashlar(), neutral, to be multiplied with the wall's colour. Its mean is .94, FARCOL makes up for it."""
    n = 512; idx, d, k = blocks(n, SIZE['ashlar'], 16, 1.05, 61); t = np.random.default_rng(62).normal(0, 1, k)[idx]; c = (1 + .022 * np.clip(t, -1.9, 1.9)) * (1 - .13 * smooth(.020, .006, d)); save(c * .94 / c.mean(), 'courses_c', 80)
def dressed():
    n, S = 1024, SIZE['dressed']; tex.R = np.random.default_rng(71); a, b, f = fbm(n, n, 1.6), fbm(n, n, 1.1, 9), fbm(n, n, .7, 50); c = hexc('deceb4') * (1 + .010 * a + .010 * b + .014 * f)[..., None]; c += (.08 * smooth(1., 2.4, a + .5 * b))[..., None] * (hexc('968b79') - c); save(c * np.array(DRESSED) / c.mean((0, 1), dtype=float), 'dressed_c', 85); save(nor(.0007 * b + .0004 * f, S / n), 'dressed_n', 45)
def clock():
    """The station's dial (photo 531): Roman hours with feet, IIII for four, a double line in twelve bows round them, black edge, ornamental hands."""
    n = 1024; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; r = np.hypot(x, y); w = np.degrees(np.arctan2(x, y)) % 360; c = np.ones((n, n, 3)) * hexc('ccd3d6'); ink = hexc('1d2025'); on = np.zeros((n, n), bool)
    for h, s in enumerate('I II III IIII V VI VII VIII IX X XI XII'.split(), 1):
        a = math.radians(h * 30); tx, tz = x * math.cos(a) - y * math.sin(a), (x * math.sin(a) + y * math.cos(a) - .60) / .22; wide = [dict(I=.050, V=.092, X=.092)[q] for q in s]; k = -sum(wide) / 2
        for q, b in zip(s, wide):
            u = tx - k - b / 2; k += b; t = np.clip(tz, 0, 1); d = np.abs(u) - .012 if q == 'I' else np.minimum(np.abs(u - .034 * (2 * t - 1)) - .013, np.abs(u + .034 * (2 * t - 1)) - .007) if q == 'X' else np.minimum(np.abs(u + .034 * t) - .013, np.abs(u - .034 * t) - .007); foot = (np.minimum(np.abs(tz), np.abs(tz - 1)) < .045) & (np.abs(u) < b * .46) & ~((q == 'V') & (tz < .5)); on |= ((d < 0) & (tz > 0) & (tz < 1)) | foot
    e = np.abs((w % 30) - 15) / 15; bow = .955 - .10 * (1 - np.sqrt(np.clip(1 - e ** 2, 0, 1))) * 1.0; on |= (np.abs(r - bow) < .006) | (np.abs(r - bow + .022) < .0035) | ((e > .93) & (r < .86) & (r > .80) & (np.abs(e - 1) * r < .035))
    for deg, l, t in ((304, .52, .040), (62, .80, .026)):
        a = math.radians(deg); u, v = x * math.sin(a) + y * math.cos(a), np.abs(x * math.cos(a) - y * math.sin(a)); f = u / l; on |= (f > 0) & (f < 1) & (v < t * np.interp(f, [0, .35, .42, .50, .58, .70, .78, .86, 1], [.5, .55, 1.3, .6, 1.25, .5, 1.1, .5, .05])); on |= (np.hypot(u + .24, v) < .062) & (np.hypot(u + .275, v) > .050) | ((u < 0) & (u > -.19) & (v < .016))
    on |= (r < .045) | (r > .975); c[on] = ink; save(c, 'clock_c', 90)
ALL = [carved, ashlar, dressed, clock, courses]
def paint(only=()):
    tex.TEX = TEX; TEX.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
    for f in ALL:
        if f.__name__ in only or not any(TEX.glob(f'{f.__name__}_*')): tex.R = np.random.default_rng(1890); f(); print('painted', f.__name__, flush=True)
if __name__ == '__main__': paint(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ())
