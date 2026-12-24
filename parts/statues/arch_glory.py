# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Glory with her two wreaths on the Arco da Rua Augusta: 7.35 m to the star, seen from 25 to 90 m and from below (ARCH.md). Her seat: u 0, v -5.1, z 34.38; block x within 1.26, y -1.05 to 1.15.
PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13, every run through tools/slot.py (SLOT_HERE=1 python3 tools/slot.py $PY parts/statues/arch_glory.py ...)
  look [cell cm] [views]     clay pictures of the fine shape in cache/arch_look/ (names in VIEWS; c407, c488 are the solved cameras of those photos)
  saved near|far [views]     the same of the saved files (<view>_near.png, <view>_near_far.png)
  save [cell cm]             cache/arch_glory{,_far}_new.npz and cache/arch_wreaths{,_far}_new.npz (arch_out.SUFFIX), 14,000 / 3,500 and 1,192 / 288 triangles
How: a calm trunk from cross sections (T) with her right leg and hip pressed through; mantle, turned-over edge, tunic and pleats are one map of heights (heights(): HX, HZ = way round the body, height) pushed out of it,
overlapping layers first, then long ridges (ridge(): steep on one side, running out softly to the next fold). The falling end is two cloths in S-folds, solid from the folded face back to the body (sheet()); sleeves, arms, feet, head are solids.
Points P(x, y) are read by eye off photo 420 (1920 px wide: 118 px = 1 m, middle 950, floor 1165), Q(x, y) off its body crop. Photo 420 cannot tell depth: how far forward head and hands lie comes from the camera of 407."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import cap      # memory guard
import math, numpy as np
import arch_out as A
from sdf import Field, ell, tube, frame, unit, smooth, spline, V
HERE = pathlib.Path(__file__).resolve().parent; TAU = 2 * np.pi
def leaf(b, d, w, u, q, wide, full=True):
    """A closed broad leaf from b along d, length q, across w, its face to u: 12 triangles with a rounded outline, or 8 (full=False)."""
    if full: v = [b, b + d * q * .32 + w * q * wide * .85, b + d * q * .72 + w * q * wide * .72, b + d * q - u * q * .10, b + d * q * .72 - w * q * wide * .72, b + d * q * .32 - w * q * wide * .85, b + d * q * .5 + u * q * .16, b + d * q * .5 - u * q * .07]
    else: v = [b, b + d * q * .5 + w * q * wide, b + d * q - u * q * .10, b + d * q * .5 - w * q * wide, b + d * q * .5 + u * q * .16, b + d * q * .5 - u * q * .07]
    n = len(v) - 2; return v, [t for i in range(n) for t in ((i, (i + 1) % n, n), ((i + 1) % n, i, n + 1))]
# trunk: height, middle x, half width, front y, back y
T = np.array([(-.1, -.03, .97, -.62, .62), (.35, -.03, .97, -.63, .63), (.9, -.02, .96, -.66, .65), (1.5, -.01, .93, -.67, .65), (2.4, .0, .88, -.66, .64), (3.1, .0, .85, -.63, .62), (3.6, .0, .83, -.60, .58), (4.0, .03, .76, -.54, .52), (4.35, .05, .73, -.52, .48),
              (4.8, .03, .78, -.55, .49), (5.15, .01, .80, -.52, .49), (5.42, 0, .78, -.44, .47), (5.62, 0, .70, -.33, .43), (5.80, 0, .52, -.20, .37), (5.94, 0, .30, -.08, .30), (6.1, 0, .18, .0, .22)])
def sec(z): return [np.mean([np.interp(z + o, T[:, 0], T[:, i]) for o in np.linspace(-.18, .18, 9)], 0) for i in range(1, 5)]
R0 = 1.1; HS = .015; NS = round(TAU * R0 / HS); HZ = np.arange(-.1, 6.4, HS); HX = np.arange(NS) * TAU * R0 / NS - np.pi * R0      # the map: s = R0 x angle, 0 in front, + to her left
def P(*pts):
    """Photo points -> (s, z) on the trunk's front."""
    out = []
    for px, py in pts:
        x, z = (px - 950) / 118, (1165 - py) / 112.8
        for _ in range(4): cx, W, yF, yB = sec(np.float64(z)); a = math.asin(np.clip((x - cx) / W, -.97, .97)); y = (yF + yB) / 2 - (yB - yF) / 2 * math.cos(a); z = (1165 - py) / 112.8 + .306 * (y + .78)
        out.append((a * R0, z))
    return np.array(out)
SS, ZZ = np.meshgrid(HX, HZ, indexing='ij')
wrap = lambda a: (a + np.pi * R0) % (TAU * R0) - np.pi * R0
def near(line, n=8):
    """For every point of the map: signed distance to a smooth line and how far along it lies (0..1)."""
    q = spline(np.asarray(line, float), n); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; best = np.full(SS.shape, 9.); along = np.zeros(SS.shape); side = np.ones(SS.shape)
    for a, b, l in zip(q, q[1:], L):
        e = b - a; k = e @ e + 1e-12; x, z = wrap(SS - a[0]), ZZ - a[1]; t = np.clip((x * e[0] + z * e[1]) / k, 0, 1); d = np.hypot(x - t * e[0], z - t * e[1]); m = d < best; best[m] = d[m]; along[m] = ((l + t * math.sqrt(k)) / L[-1])[m]; side[m] = np.sign(e[0] * z - e[1] * x)[m]
    return best * side, along
def ridge(H, line, w, h, steep=1, ends=(.25, .3)):
    """A raised fold: one steep side (steep=1: on the left hand when walking along the line), the other running out softly. w, h: one number, or (start, end) for a fold that grows along its way."""
    d, t = near(line); t = np.clip(t, 0, 1); ww = w[0] + (w[1] - w[0]) * t if isinstance(w, tuple) else w * (.55 + .45 * np.sin(np.pi * t)); hh = h[0] + (h[1] - h[0]) * t if isinstance(h, tuple) else h
    q = d * steep / ww; up = np.where(q > 0, np.clip(1 - q / .42, 0, 1), np.clip(1 + q / 2.2, 0, 1)); up = up * up * (3 - 2 * up); g = hh * up * (smooth(0, ends[0], t) if ends[0] else 1) * (smooth(0, ends[1], 1 - t) if ends[1] else 1)
    return np.maximum(H, g) + .35 * np.minimum(H, g)
def Q(*p): return P(*[(760 + x / 2, 420 + y / 2) for x, y in p])      # points read off the body crop of 420 (twice the size, corner at 760, 420)
def inside(poly, soft=.03):
    """1 inside a closed outline, 0 outside, over a soft edge."""
    p = np.asarray(poly, float); hit = np.zeros(SS.shape, bool); D = np.full(SS.shape, 9.)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a; x, z = SS - a[0], ZZ - a[1]; t = np.clip((x * e[0] + z * e[1]) / (e @ e + 1e-12), 0, 1); D = np.minimum(D, np.hypot(x - t * e[0], z - t * e[1]))
        c = (a[1] > ZZ) != (b[1] > ZZ); hit ^= c & (SS < (b[0] - a[0]) * (ZZ - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return smooth(-soft, soft * .4, np.where(hit, D, -D))

def heights():
    r = np.random.default_rng(4); U = np.zeros(SS.shape); round_ = lambda l, *more: np.vstack([Q(*l), *more])
    # undergarment: many thin uneven pleats from under the mantle to the block, where they spread and break
    foot, s = [], -1.78
    while s < 1.8: foot.append((s, 1)); s += r.uniform(.12, .25)
    while s < TAU * R0 - 1.85: foot.append((wrap(np.float64(s)), 0)); s += r.uniform(.34, .50)
    for s, front in foot:
        m, kick, w = r.uniform(-.06, .06), r.uniform(-.10, .10), r.uniform(.07, .14); top = r.uniform(1.45, 1.95)
        U = ridge(U, [(s * .97 + m, top), (s * .985 + m / 2, .9), (s, .34), (s + kick * .35, .13), (s + kick, -.12)], (w * .5, w), (w * .35, w * r.uniform(.75, 1.05)), 1 if r.random() < .62 else -1, (.12, 0))
        if front and r.random() < .6: e = r.choice((-1, 1)); U = ridge(U, [(s - e * .10, r.uniform(.26, .40)), (s, .19), (s + e * .11, .05)], .075, r.uniform(.04, .07), e, (.3, .2))      # the pleat's foot buckles
    # tunic over her right breast and shoulder: folds from the clasps
    for l, w, h in (([(872, 500), (882, 545), (872, 590), (858, 640)], .10, .05), ([(868, 500), (856, 560), (850, 610), (842, 660)], .09, .05), ([(905, 505), (922, 530), (930, 552)], .07, .035), ([(985, 500), (962, 512), (940, 530)], .07, .035), ([(885, 520), (900, 560), (893, 585)], .08, .03)): U = ridge(U, P(*l), w, h)
    for i, s in enumerate(np.cumsum(r.uniform(.08, .15, 8)) - .92): U = ridge(U, [(s, 5.77), (s * 1.08 + r.uniform(-.03, .03), 5.48), (s * 1.15, r.uniform(5.08, 5.28))], .042, r.uniform(.016, .026), 1 if i % 2 else -1, (.1, .5))      # fine gathers under the round neckline
    # mantle: round the whole body, open over the right breast, hem from the right foot up to the falling end
    top = [(1032, 495), (995, 520), (955, 551), (910, 592), (870, 632), (845, 670)]; hem = [(822, 1108), (860, 1090), (905, 1062), (955, 1038), (984, 1012), (1000, 985), (1040, 1010), (1088, 1040)]
    front = np.vstack([P(*top), [(-1.75, 4.2), (-1.75, .62)], P(*hem), [(1.75, 1.2), (1.75, 6.0)], P((1040, 484))]); back = [(1.7, 1.2), (2.4, .9), (3.0, .72), (3.456, .66), (3.456, 5.9), (2.6, 6.1), (1.7, 6.0)]; other = [(-1.7, .62), (-2.6, .60), (-3.456, .66), (-3.456, 5.9), (-2.9, 5.5), (-2.3, 4.8), (-1.7, 4.2)]
    M = np.maximum(np.maximum(inside(front), inside(back, .01)), inside(other, .01)); M = np.maximum(M, (np.abs(np.abs(SS) - 1.73) < .06) * smooth(.6, .66, ZZ) * smooth(4.25, 4.15, ZZ)); G = np.zeros(SS.shape)
    # tight diagonal folds under the turned-over edge, pulled from her left side to her right hip and on round it
    for l, w, h in (([(505, 370), (440, 400), (360, 460), (280, 530), (200, 590)], .085, .038), ([(470, 440), (350, 512), (270, 572), (195, 615)], .055, .024), ([(505, 470), (430, 508), (340, 570), (260, 622), (190, 652)], .095, .042),
                    ([(455, 558), (330, 642), (250, 690), (188, 702)], .060, .024), ([(500, 585), (415, 645), (335, 712), (285, 742)], .080, .030)):
        e = Q(l[-1])[0]; G = ridge(G, round_(l, [(-1.85, e[1] - .03), (-2.3, e[1] + .05)]) if l[-1][0] < 200 else Q(*l), w, h, 1, (.15, .3))
    # long folds from her left hip down to her right foot, wider and higher on the way; two along the outside of the standing leg
    for l, w, h in (([(495, 640), (430, 740), (370, 860), (320, 980), (260, 1120), (190, 1260), (140, 1330)], (.07, .15), (.05, .10)), ([(480, 745), (430, 850), (385, 950), (335, 1080), (280, 1200), (225, 1295)], (.05, .09), (.025, .045)),
                    ([(492, 790), (455, 895), (412, 1010), (370, 1110), (318, 1210), (268, 1285)], (.07, .14), (.045, .095)), ([(470, 905), (448, 975), (418, 1060), (384, 1140), (352, 1222)], (.05, .09), (.025, .05)), ([(486, 950), (462, 1040), (436, 1110), (404, 1185)], (.06, .11), (.035, .065)),
                    ([(470, 700), (400, 790), (350, 900)], (.05, .07), (.025, .03)), ([(300, 1100), (262, 1190), (215, 1280), (170, 1322)], (.04, .08), (.02, .04))): G = ridge(G, Q(*l), w, h, 1, (.2, .12))
    for l, w, h in (([(-1.62, 3.75), (-1.70, 3.0), (-1.72, 2.2), (-1.74, 1.3), (-1.72, .7)], .10, .05), ([(-2.05, 3.9), (-2.10, 3.0), (-2.05, 2.0), (-2.0, .9)], .12, .06)): G = ridge(G, l, w, h, -1)
    G *= 1 - .7 * inside(Q((205, 670), (300, 690), (345, 800), (340, 930), (290, 1020), (250, 1150), (190, 1290), (150, 1180), (165, 950), (185, 780)), .10)      # calm where thigh and shin press through
    for l, w, h in (([(2.2, 5.5), (3.2, 4.7), (4.3, 4.0), (5.3, 3.4)], .20, .08), ([(2.3, 5.0), (3.3, 4.0), (4.4, 3.2), (5.3, 2.7)], .22, .09), ([(2.0, 4.5), (2.9, 3.3), (4.1, 2.3), (5.2, 1.9)], .20, .08), ([(2.1, 3.6), (2.8, 2.4), (3.9, 1.4), (5.0, 1.1)], .22, .09), ([(2.6, 5.7), (3.6, 5.2), (4.6, 4.6), (5.2, 4.3)], .17, .07), ([(2.2, 2.6), (2.7, 1.7), (3.5, .9)], .18, .07), ([(1.75, 3.6), (1.9, 2.4), (1.95, 1.2)], .15, .08), ([(2.15, 5.2), (2.2, 3.8), (2.25, 2.2), (2.3, 1.0)], .16, .08)): G = ridge(G, l, w, .55 * h)
    H = (U - .08 * smooth(1.9, 1.2, ZZ)) * 1.25 * (1 - M) + M * (.06 + 1.2 * G)      # the undergarment lies deeper than the mantle; taken off here, because ridge() flattens what lies below zero
    # its turned-over upper edge across the chest: five folds side by side, the lowest a thick roll with its shadow under it
    E = inside(np.vstack([P(*top), P((842, 716), (856, 700), (878, 664), (905, 640), (942, 618), (965, 598), (992, 588), (1022, 578), (1036, 556), (1034, 500))])); G = np.zeros(SS.shape)
    for l, w, h in (([(460, 215), (380, 275), (290, 360), (215, 440), (175, 500)], .070, .028), ([(540, 198), (465, 243), (385, 300), (300, 380), (225, 460), (180, 520)], .095, .042), ([(535, 242), (465, 276), (390, 326), (310, 400), (235, 480)], .060, .024),
                    ([(530, 275), (460, 305), (395, 350), (320, 420), (245, 500), (190, 555)], .080, .036), ([(525, 312), (455, 333), (395, 370), (325, 438), (250, 518), (195, 568)], .10, .078)):
        e = Q(l[-1])[0]; G = ridge(G, round_(l, [(-1.85, e[1] + .02), (-2.3, e[1] + .14)]) if l[-1][0] < 200 else Q(*l), w, h, 1, (.12, .3))
    H = H * (1 - E) + E * (np.maximum(H * .6, .05) + .05 + G)
    for z in (3.88, 2.24): H -= .02 * np.exp(-((ZZ - z - .012 * np.sin(2.3 * SS + z)) / .017) ** 2) * (.75 + .25 * np.sin(5 * SS + 3 * z))      # the two joints between the blocks of stone
    return H

def trunk(f):
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; cx, W, yF, yB = (a.astype('f4')[None, None] for a in sec(f.ax[2])); ym, D = (yF + yB) / 2, (yB - yF) / 2; k = 2.25
    r = (np.abs((X - cx) / W) ** k + np.abs((Y - ym) / D) ** k) ** (1 / k); d = ((r - 1) * np.minimum(W, D)).astype('f4'); d /= np.clip(np.sqrt(sum(g * g for g in np.gradient(d, f.h))), .6, 2.5); f.d = np.maximum(d, Z - np.float32(6.02)).astype('f4'); add = lambda c, r, k: f.add(ell(c, r), k, m=.3)
    for s in (-1, 1): add((s * .70, .02, 5.40), (.27, .29, .30), .22); add((s * .34, -.40, 4.95), (.33, .23, .32), .22); add((s * .36, .06, 5.70), (.38, .22, .15), .14)
    f.add(tube([(-.46, -.42, 3.55), (-.52, -.50, 2.90), (-.60, -.58, 2.15), (-.72, -.53, 1.30), (-.82, -.47, .45)], [.36, .36, .27, .24, .20], [.30, .30, .25, .24, .20], V(0, -1, 0), n=8), .22, m=.5); add((-.46, -.02, 3.60), (.44, .50, .50), .3)      # her right leg pressing through the cloth: thigh, knee, shin; the hip pushed out over it
    f.add(tube([(0, .06, 5.50), (0, .05, 5.85), (0, .03, 6.20), (0, .02, 6.40)], [.30, .20, .17, .16], [.26, .21, .18, .16], V(0, -1, .3), n=10), .22, m=.3)
    H = heights(); m = np.nonzero(np.abs(f.d) < .45); q = [g[i].astype(float) for g, i in zip(f.ax, m)]; c = lambda t: t.ravel()[m[2]]; a = np.arctan2((q[0] - c(cx)) / c(W), -(q[1] - c(ym)) / c(D)) * R0      # only near the skin: saves memory
    u = (a + np.pi * R0) / (TAU * R0 / NS); w = np.clip((q[2] - HZ[0]) / HS, 0, len(HZ) - 1.001); i, j = u.astype(int), w.astype(int); u, w = u - i, w - j; i0, i1 = i % NS, (i + 1) % NS
    f.d[m] -= ((H[i0, j] * (1 - u) * (1 - w) + H[i1, j] * u * (1 - w) + H[i0, j + 1] * (1 - u) * w + H[i1, j + 1] * u * w) * smooth(5.95, 5.6, q[2])).astype('f4')
    ring = f.hug(np.array([(.46 * math.sin(a), .04 - .30 * math.cos(a), 5.87 - .09 * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1]]), .0); f.add(tube(np.vstack([ring, ring[:1]]), .032), .025); return f      # the tunic's round neckline

def on(s, z, off):
    """Points `off` metres outside the trunk at (s, z) of the map."""
    cx, W, yF, yB = np.array([np.interp(z, HZ, c) for c in SEC]); a = s / R0; r = (np.abs(np.sin(a)) ** 2.25 + np.abs(np.cos(a)) ** 2.25) ** (-1 / 2.25); return np.stack([cx + (W + off) * r * np.sin(a), (yF + yB) / 2 - ((yB - yF) / 2 + off) * r * np.cos(a), z], -1)
SEC = np.array([sec(z) for z in HZ]).T
def sheet(f, left, right, hem, folds, deep=.26, over=2.2, off=.10, k=.012, seed=0.):
    """Falling cloth in S-folds (knife pleats), carved as stone is: solid from its folded face back to the body, hollow only under the hem. left and right edge as (z, s) on the trunk, hem as (u, z) across the cloth.
    Flat at the top, the folds open downwards and lie over each other, so the hem shows as a zigzag with dark hollows. Across the cloth the way round the body is u + a sin(phase) and the way out b sin(phase): a sheared wave, which never cuts through itself."""
    n, m = 48 * folds, 72; u = np.linspace(0, 1, n + 1); top = left[0][0]; hz = np.interp(u, *np.array(hem).T); v = np.linspace(0, 1, m + 1)[:, None]; pin = smooth(0, .06, u) * smooth(1, .94, u); ph = TAU * folds * (u + .09 * np.sin(TAU * 1.3 * u + 1 + seed)) + seed
    def face(hz, folded):
        z = top + (hz - top) * v; L, R = (np.interp(-z, -np.array(e)[:, 0], np.array(e)[:, 1]) for e in (left, right))
        if not folded: return on(L + (R - L) * u, z, -.03)      # the back: flat, inside the body
        amp = .10 + .90 * smooth(.5, 3.0, top - z); s = L + (R - L) * (u + pin * over * amp * np.sin(ph) / (TAU * folds)) + .02 * pin * np.sin(2.2 * z + 9 * u)
        return on(s, z, (off + deep * amp * (.5 + .5 * np.sin(ph - .3)) * (1 + .22 * np.sin(5 * u + 2 + seed))) * (.70 + .30 * pin))      # thinner at its two edges
    G, B = face(hz - .16 * pin * np.sin(ph), True), face(hz + .45, False); w = n + 1; i = np.arange((m + 1) * w).reshape(-1, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); K = i.size      # every fold ends in a point at its outer edge: the zigzag; the hollow under the hem goes .45 up
    e = np.r_[i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]; e2 = np.roll(e, -1); q = np.vstack([q, q[:, ::-1] + K, np.stack([e, e + K, e2 + K, e2], 1)]); v = np.vstack([G.reshape(-1, 3), B.reshape(-1, 3)]); t = A.tris(q); f.solid(v, t if A.volume(v, t) > 0 else t[:, ::-1], k, .06)
def fall(f):
    """The mantle's end from her left shoulder: a long cloth corner in S-folds in front, down to the block; a shorter one over it towards her side."""
    sheet(f, [(5.54, .50), (4.5, .48), (3.0, .40), (1.8, .36), (.15, .40)], [(5.54, .90), (4.5, 1.15), (3.0, 1.40), (1.8, 1.50), (.15, 1.45)], [(0, 2.30), (.14, 2.05), (.30, 1.50), (.46, 1.10), (.64, .55), (.80, .22), (.90, .45), (1, 1.0)], 4, .22, 1.05, .12)
    sheet(f, [(5.64, .72), (4.8, .80), (3.4, .92), (2.0, .95)], [(5.64, 1.12), (4.8, 1.40), (3.4, 1.70), (2.0, 1.78)], [(0, 3.3), (.2, 2.95), (.45, 2.55), (.7, 2.25), (.88, 2.15), (1, 2.5)], 3, .18, 1.0, .19, seed=1.7)      # over about 1: the folds stand upright beside each other; lying over each other (2.4) they had lips thinner than a cell, which came out as saw teeth on the arch
    f.add(tube([(.50, -.10, 5.84), (.58, -.28, 5.71), (.66, -.42, 5.49)], [.12, .16, .20], [.08] * 3, V(.2, -.7, .7)), .04); f.add(ell((.53, -.10, 5.89), (.11, .11, .07)), .02)      # the bunch on the shoulder and its clasp

ARM = {-1: ((-.74, .04, 5.42), (-1.44, .0, 4.60), (-2.03, -.11, 4.11), (-2.36, -.16, 4.07)), 1: ((.74, .04, 5.42), (1.50, .03, 4.72), (2.20, .0, 4.30), (2.54, -.02, 4.22))}      # shoulder, elbow, wrist, knuckles
WREATH = {-1: ((-2.76, -.18, 4.02), 6., 10.), 1: ((2.98, -.02, 4.16), 5., 12.)}; RING = .40      # middle, roll and tilt (front edge up) in degrees
def tilt(s): r, t = (math.radians(a) for a in WREATH[s][1:]); r *= -1; return np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]]) @ np.array([[1, 0, 0], [0, math.cos(t), math.sin(t)], [0, -math.sin(t), math.cos(t)]])
def ring(s, a, r=RING, z=0.): return V(*WREATH[s][0]) + tilt(s) @ V(r * math.cos(a), r * math.sin(a), z)

def arms(f):
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; F = np.float32
    for s in (-1, 1):
        a, e, w, k = (V(*p) for p in ARM[s]); g = f.like(); L = lambda t: a + (e - a) * t
        # sleeve: a wide soft bag almost to the elbow, pinned along the top of the arm with clasps; from them folds run round the arm, under it the cloth hangs in a deep loop, open towards the hand
        def swags(X, Y, Z, U, s=s): return -.026 * np.maximum(0, np.sin(TAU * (U[0] - .34 * (1 - np.cos(U[1]))) / .30 + s)) ** 1.5 * smooth(.25, 1.0, np.abs(U[1]))
        g.add(tube([L(-.12), L(.25), L(.60), L(1.0)], [.22, .27, .31, .33], [.20, .25, .30, .33], V(0, 0, 1), n=8, info=True), .05, disp=swags, m=.12); c0 = L(.40) + V(0, 0, .1)
        def loops(X, Y, Z, _, c0=c0): d = np.sqrt((X - F(c0[0])) ** 2 + (Y - F(c0[1])) ** 2 * F(.5) + (Z - F(c0[2])) ** 2); return -.05 * np.maximum(0, np.sin(TAU * d / .21 + 1.)) ** 1.5 * smooth(.3, .5, d)
        g.add(ell((s * 1.08, -.04, 4.52 + (.08 if s > 0 else 0)), (.34, .38, .60)), .16, disp=loops, m=.2)
        ct = L(.90) + V(0, 0, .29); nh = unit(V(s * .95, 0, -.30)); g.d = np.maximum(g.d, (X - F(ct[0])) * F(nh[0]) + (Z - F(ct[2])) * F(nh[2]) + .03 * np.sin(9 * Y + 5 * Z)).astype('f4')      # the open end
        g.add(ell(ct + V(-s * .16, 0, -.50), (.20, .27, .40)), .03, sub=True)      # hollow behind the hem: the forearm comes out of its dark
        for t in (.12, .40, .68): g.add(ell(L(t) + V(0, -.05, .30 + .03 * t), (.06, .06, .045)), .015)
        f.merge(g, .06)
        f.add(tube([L(.2), L(.62), e, e + (w - e) * .28, e + (w - e) * .66, w, w + (k - w) * .3], [.24, .235, .215, .215, .165, .118, .115], [.24, .23, .21, .20, .15, .105, .095], V(0, 0, 1), n=8), .03)
        # hand: palm over the ring's inner side, four fingers closing under it together, thumb on top
        c = ring(s, math.pi if s > 0 else 0, RING); r = (c - w) * (1, 1, 1); d = unit(r); b = unit(np.cross(V(0, 0, 1), d)); n = np.cross(d, b); m = w + r * .52
        f.add(ell(m, (.19, .145, .085), np.stack([d, b, n], 1)), .05)
        for i, o in enumerate((-.112, -.040, .034, .102)): p = m + d * .13 + b * o; q = .30 - .03 * abs(i - 1.4); f.add(tube([p, p + d * q * .55 - n * .05, p + d * q * .95 - n * .13, p + d * q * .85 - n * .21], [.045, .044, .040, .032]), .012)
        f.add(tube([m - b * .11 - d * .06, m - b * .15 + d * .10 + n * .05, m - b * .08 + d * .28 + n * .10], [.055, .050, .036]), .02)

def feet(f):
    """Toes peeping out under the pleats: her right foot turned out, the left one straight; inside the block (x within 1.26, front edge y -1.05)."""
    for p, side in (([(-.78, -.50, .20), (-.95, -.66, .15), (-1.10, -.80, .085)], V(.62, -.78, 0)), ([(.14, -.48, .20), (.17, -.68, .15), (.19, -.84, .085)], V(-1, -.12, 0))):
        f.add(tube(p, [.15, .165, .15], [.14, .11, .07], V(0, 0, 1)), .03); a, b = V(*p[1]), V(*p[2]); d = unit((b - a) * (1, 1, 0)); w = np.cross(d, V(0, 0, 1)) * np.sign(np.cross(d, V(0, 0, 1)) @ side)      # w: towards the big toe
        for i, (o, q, r) in enumerate(((.105, .10, .062), (.035, .105, .048), (-.03, .085, .044), (-.085, .055, .040), (-.13, .02, .036))): f.add(ell(b + w * o + d * q + V(0, 0, r - .085), (r, r * 1.5, r * .9), np.stack([w, d, V(0, 0, 1)], 1)), .012)

HEAD = dict(at=(0, -.16, 6.72), size=2.2 * np.array((.93, 1, 1.10)), nod=-13, turn=-3)      # size: a longer oval than the shared face
HAIR = dict(line=[(-.010, -.012, .118), (.014, -.014, .121), (.052, -.010, .112), (.092, .014, .082), (.122, .050, .036), (.138, .095, -.012), (.135, .140, -.062), (.105, .190, -.105), (.05, .225, -.130)], r=[.028, .033, .042, .050, .055, .060, .062, .058, .05], locks=7, wave=.11, swing=.34, deep=.62)
def band(a, r=.0): return V((.158 + r) * math.sin(a), .125 - (.125 + r) * math.cos(a), .172 - .062 * (1 - math.cos(a)))      # from over the forehead down behind the ears to the nape
def crown(f):
    """Hair over the skull, a low knot at the nape and the band the leaves stand in."""
    for s in (-1, 1): f.add(tube([(s * .026, -.046, -.018), (s * .056, -.040, -.024), (s * .088, -.018, -.016)], [.005, .008, .005]), .006, sub=True)      # deeper over and under the lids: the eyes must read at 30 m
    f.add(ell((0, .110, .035), (.158, .155, .165)), .03, disp=lambda X, Y, Z, _: .007 * np.sin(26 * np.arctan2(X, Y - np.float32(.05)) / 2 + 30 * Z)); f.add(ell((0, .250, -.110), (.095, .075, .085)), .04, disp=lambda X, Y, Z, _: .008 * np.sin(60 * X + 45 * Z)); f.add(ell((0, .235, -.19), (.07, .045, .08)), .04)
    f.add(tube([band(a) for a in np.linspace(0, TAU, 25)], .017), .02); f.add(ell((0, -.094, -.124), (.06, .024, .034)), .004, sub=True)      # the band; a smaller, flatter mouth than the shared face
def leaves(far=False):
    """The crown's leaves and star, each a closed piece of few triangles rooted in the hair (thinned from a fine shape they turn into lumps): v, f, colours, normals on the finished head."""
    from women import held
    vs, fs, cs, k = [], [], [], 0; r = np.random.default_rng(3)
    def put(v, f, col): nonlocal k; v, f = np.array(v, float), np.array(f); f = f if A.volume(v, f) > 0 else f[:, ::-1]; vs.append(v); fs.append(f + k); cs.append(np.array(col, float)); k += len(v)
    for n, z0, off, big, up in ((9, .010, 0, 1.45, -.04), (9, .040, .5, 1.45, .14)) if far else ((11, .010, 0, 1.25, -.04), (11, .040, .5, 1.25, .14)):
        for i in range(n):      # two rows of broad leaves lying on the hair one over the other, tips towards the brow, the lower row slanting down and the upper one up
            a = TAU * (i + off) / n + r.uniform(-.06, .06); o = V(math.sin(a), -math.cos(a), 0); t = V(math.cos(a), math.sin(a), -.35 * math.sin(a)) * (-1 if a % TAU < np.pi else 1); q = .135 * big * r.uniform(.9, 1.1); d = unit(t + o * r.uniform(.05, .16) + V(0, 0, up + r.uniform(-.12, .12)))
            w = unit(np.cross(d, o + V(0, 0, .2))); u = np.cross(w, d); u = u if u @ o > 0 else -u; v, f = leaf(band(a, .002) + V(0, 0, z0), d, w, u, q, .46 if far else .38, not far); put(v, f, [A.DEEP] + [A.OPEN * r.uniform(.90, .97)] * (len(v) - 2) + [A.DEEP])
    c = V(-.012, -.055, .258); P5 = [c + V(math.sin(a), -.10, math.cos(a)) * (.025 if i % 2 else .060) for i, a in enumerate(np.linspace(0, TAU, 11)[:-1])]; put(P5 + [c + V(0, -.022, 0), c + V(0, .035, -.01)], [t for i in range(10) for t in ((i, (i + 1) % 10, 10), ((i + 1) % 10, i, 11))], [A.OPEN] * 11 + [A.DEEP])
    v, f = held(np.vstack(vs), HEAD['turn'], HEAD['nod']) * HEAD['size'] + HEAD['at'], np.vstack(fs); return v, f, np.vstack(cs), A.normals(v, f)
def head(h=.006):
    import women
    v, q = women.woman_head(gear=(crown,), hair=HAIR, at=V(0, 0, 0), turn=HEAD['turn'], nod=HEAD['nod'], h=h); return v * HEAD['size'] + HEAD['at'], q

def bigger_face(v):
    """The face 2.2 times larger, for the thinning only."""
    q = (v - HEAD['at']) / HEAD['size']; w = smooth(.10, -.02, q[:, 1]) * smooth(.17, .07, np.abs(q[:, 0])) * smooth(.14, .06, q[:, 2]) * smooth(-.26, -.16, q[:, 2]); c = V(0, .10, -.05); return (c + (q - c) * (1 + 1.2 * w[:, None])) * HEAD['size'] + HEAD['at']
def front_first(v):
    """The back pressed flat, for the thinning only: it keeps fewer triangles, the front more."""
    w = np.array(v); w[:, 1] = np.where(w[:, 1] > .1, .1 + (w[:, 1] - .1) * .35, w[:, 1]); return w
def figure(h=.02):
    """Two closed pieces: the body, and the head on its neck (finer), its foot buried in the body."""
    f = Field((-3.25, -1.2, -.12), (3.0, 1.15, 7.55), h); trunk(f); fall(f); arms(f); feet(f); f.d = np.maximum(f.d, -f.ax[2]).astype('f4'); v, q = f.mesh(); del f; w, r = head(); return (v, A.tris(q)), (w, A.tris(r))

def wreaths(ring_sides, tube_sides, leaves, size, thick=.05):
    """Both wreaths, built from few triangles: a closed ring each and closed leaves rooted in it, in uneven pairs that point along the ring and outwards."""
    vs, fs, c, k = [], [], [], 0; r = np.random.default_rng(7)
    def put(v, f, col): nonlocal k; v, f = np.array(v), np.array(f); f = f if A.volume(v, f) > 0 else f[:, ::-1]; vs.append(v); fs.append(f + k); c.append(np.tile(col, (len(v), 1))); k += len(v)
    for s in (-1, 1):
        n, m = ring_sides, tube_sides; v = [ring(s, TAU * i / n, RING + thick * math.cos(TAU * j / m), thick * math.sin(TAU * j / m)) for i in range(n) for j in range(m)]
        put(v, [t for i in range(n) for j in range(m) for a, b, c_, d in [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + (j + 1) % m, i * m + (j + 1) % m)] for t in ((a, b, c_), (a, c_, d))], A.GREEN * .72)
        for i in range(leaves):      # broad leaves lying flat in the ring's plane, by turns to the outside and the inside, all pointing the same way round
            a = TAU * (i + r.uniform(-.3, .3)) / leaves; side = 1 if i % 2 else -1; o = V(math.cos(a), math.sin(a), 0); t = V(-math.sin(a), math.cos(a), 0); up = V(0, 0, 1); d = unit(t * .85 + o * side * r.uniform(.25, .55) + up * r.uniform(-.14, .14)); w = unit(np.cross(d, up + o * r.uniform(-.3, .3))); u = np.cross(w, d); q = size * r.uniform(.8, 1.15)
            b = V(RING * math.cos(a), RING * math.sin(a), 0) + o * side * .03 + up * r.uniform(-.03, .03); v, f = leaf(b, d, w, u if (i // 2) % 2 else -u, q, .46 if leaves > 20 else .75, leaves > 20); put([V(*WREATH[s][0]) + tilt(s) @ p for p in v], f, A.GREEN * r.uniform(.85, 1.3))
    v, f, c = np.vstack(vs), np.vstack(fs), np.vstack(c); return v, f, c, A.normals(v, f)
WR = {'': (10, 4, 43, .23, .06), '_far': (8, 3, 12, .34, .09)}

SUN = (-.36, -.50, .79)      # as in photo 420: high, a little from her right
VIEWS = dict(front=((0, -108, -31.7), (0, 0, 3.75), 8., .95), body=((0, -108, -31.7), (0, 0, 3.0), 6.53, .50), below=((24, -41, -31.7), (0, 0, 3.75), 8.2, .9), p412=((-30, -42, -31.7), (0, 0, 3.75), 8.2, .9), west=((-24, -8, -31.7), (0, 0, 3.75), 8., .7), back=((10, 40, -20), (0, 0, 3.75), 8., .9), head=((0, -108, -31.7), (0, -.4, 6.75), 1.9, 1.),
             hand=((-6, -22, -14), (-2.3, -.3, 4.4), 2.6, 1.3), feet=((9, -24, -16), (.3, -.3, 1.6), 3.6, 1.), at30=((6, -30, -31.7), (0, 0, 3.75), 8.2, .9), c407=((.01, -43.33, -32.72), (0, -.1, 3.675), 6.4, 1.3), c488=((-.72, -64.19, -32.71), (0, -.1, 3.675), 6.4, 1.3),      # c407, c488: the solved cameras of those photos (parts/arch/cams.json) for her seat u 0, v -5.1, z 34.38
             shot=((12, -26, 0), (0, 0, 3.7), 8.2, .9))
def block():
    """The block she stands on, for the pictures only."""
    c = np.array([(x, y, z) for x in (-1.26, 1.26) for y in (-1.05, 1.15) for z in (-.9, 0)]); v = np.vstack([c[list(i)] for i in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]); f = np.array([(4 * i + a, 4 * i + b, 4 * i + c_) for i in range(6) for a, b, c_ in ((0, 1, 2), (0, 2, 3))])
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f[(n * (v[f].mean(1) - c.mean(0))).sum(1) < 0] = f[(n * (v[f].mean(1) - c.mean(0))).sum(1) < 0][:, ::-1]; return v, f, np.tile(A.OPEN * .97, (len(v), 1)), A.normals(v, f)
def look(want, px=620, h=.025, saved=None):
    out = HERE / 'cache/arch_look'; out.mkdir(parents=True, exist_ok=True)
    if saved is None: g = [*figure(h), leaves()[:2]]; m = np.cumsum([0] + [len(p[0]) for p in g]); v, f = np.vstack([p[0] for p in g]), np.vstack([p[1] + i for p, i in zip(g, m)]); parts = [(v, f, np.full((len(v), 3), 196.), A.normals(v, f)), wreaths(*WR[''])]
    else: parts = [A.read('arch_glory' + saved), A.read('arch_wreaths' + saved)]
    print('box', np.vstack([p[0] for p in parts]).min(0).round(2), np.vstack([p[0] for p in parts]).max(0).round(2), sum(len(p[1]) for p in parts), flush=True); parts.append(block()); m = np.cumsum([0] + [len(p[0]) for p in parts]); v, f, c, n = (np.vstack([p[i] + (k if i == 1 else 0) for p, k in zip(parts, m)]) for i in range(4))
    for k in want: e, a, m, wide = VIEWS[k]; A.picture(out / f'{k}{"" if saved is None else "_near" + saved}.png', v, f, e, a, m, px, wide, n, c, sun=SUN)
if __name__ == '__main__':
    a = sys.argv[1:]; h = float(a[1]) / 100 if a[0] != 'saved' and len(a) > 1 else .02
    if a[0] == 'look': look(a[2:] or ['front', 'below'], h=h)
    if a[0] == 'saved': look(a[2:] or ['front', 'below'], saved='_far' if a[1] == 'far' else '')
    if a[0] == 'save':
        body, top = figure(h); more = {'': leaves(), '_far': leaves(True)}; n, m = (len(more[t][1]) for t in ('', '_far')); A.save_parts('arch_glory', [(*body, 10400 - n, 2600 - m), (*top, 3600, 900)], add=more, warp={0: front_first, 1: bigger_face})
        for t, k in WR.items(): A.write('arch_wreaths' + t, *wreaths(*k))
