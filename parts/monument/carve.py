# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved ornament drawn as ONE continuous relief per piece (step C3): a canvas of heights in metres on which leaves, bands, ribbons and scrolls are laid over a rounded body,
each with a soft edge into what lies below it, so nothing stands off as a loose chip and there are no see-through gaps. Row 0 is the bottom. numpy only.
Sizes were read from photo 237 straightened onto the plane or drum of the piece (measure/rect.py), shapes from 246 and 204; NOTES.md, section C3, says how sure each one is."""
import numpy as np
from sdf import spline

def smax(a, b, k): return np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k)
def curve(pts, n=6): return spline(np.asarray(pts, float), n) if len(pts) > 2 else np.asarray(pts, float)

def polyline(X, Y, P):
    """Distance to the polyline P, side (+ left of its direction) and place along it (0..1)."""
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); D = np.full(X.shape, 1e9); S = np.zeros(X.shape); T = np.zeros(X.shape)
    for i in range(len(P) - 1):
        ax, ay = P[i, :2]; dx, dy = P[i + 1, :2] - P[i, :2]; l2 = dx * dx + dy * dy + 1e-14; f = np.clip(((X - ax) * dx + (Y - ay) * dy) / l2, 0, 1); ex, ey = X - ax - f * dx, Y - ay - f * dy; d = np.hypot(ex, ey); m = d < D
        D = np.where(m, d, D); S = np.where(m, np.sign(dx * ey - dy * ex), S); T = np.where(m, (L[i] + f * (L[i + 1] - L[i])) / L[-1], T)
    return D, S, T

def polygon_sd(X, Y, P):
    """Signed distance to a closed polygon, negative inside."""
    P = np.asarray(P, float); D, _, _ = polyline(X, Y, np.vstack([P, P[:1]])); m = np.zeros(X.shape, bool); Q = np.roll(P, -1, 0)
    for (ax, ay), (bx, by) in zip(P, Q):
        if ay != by: m ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx - ax) / (by - ay))
    return np.where(m, -D, D)

class Canvas:
    """w wide (centred on x = 0), y from y0 to y1. wrap=True: the left and right edge are the same line (a tile that repeats round a drum)."""
    def __init__(s, w, y0, y1, px, wrap=False):
        s.w, s.wrap = w, wrap; s.X, s.Y = np.meshgrid(np.linspace(-w / 2, w / 2, int(round(w / px)) + 1), np.linspace(y0, y1, int(round((y1 - y0) / px)) + 1)); s.H = np.zeros(s.X.shape); s.E = np.zeros(s.X.shape)      # E: the body the ornament lies on
    def lay(s, pts, r, fn, k=.003):
        """fn(x, y, E) -> heights (nan = nothing here), smoothly joined to what is there; only the box round pts is touched."""
        p = np.asarray(pts, float); xs, ys = s.X[0], s.Y[:, 0]
        for off in ((-s.w, 0, s.w) if s.wrap else (0,)):
            i0, i1 = np.searchsorted(xs, [p[:, 0].min() - r + off, p[:, 0].max() + r + off]); j0, j1 = np.searchsorted(ys, [p[:, 1].min() - r, p[:, 1].max() + r])
            if i1 <= i0 or j1 <= j0: continue
            q = slice(j0, j1), slice(i0, i1); h = fn(s.X[q] - off, s.Y[q], s.E[q]); m = np.isfinite(h); old = s.H[q]; s.H[q] = np.where(m, smax(old, np.where(m, h, -1), k), old)
    def leaf(s, pts, wd, ht, lift=0., body=1., rib=.35, tip=.6, lobes=0, k=.002):
        """Pointed leaf along pts, wd half wide, ht thick; a groove down the middle, highest near the tip (`tip` = share of the height that comes from that tilt), lying `lift` above `body` times E."""
        P = curve(pts)
        def fn(x, y, E):
            d, sd, t = polyline(x, y, P); w = wd * np.clip(2.6 * t, 0, 1) ** .55 * np.clip((1 - t) / .55, 0, 1) ** .60 + .0008
            if lobes: w = w * (1 - .22 * np.abs(np.sin(lobes * np.pi * t)) ** 3)
            v = d / w; return np.where(v < 1, body * E + lift + ht * (1 - tip + tip * t) * (.45 + .55 * np.sqrt(np.clip(1 - v * v, 0, 1))) - rib * ht * np.exp(-(v / .20) ** 2) * np.clip((1 - t) / .3, 0, 1), np.nan)
        s.lay(P[:, :2], wd * 1.1, fn, k)
    def stroke(s, pts, w, ht, lift=0., body=1., flat=2., folds=0, k=.003, n=6):
        """Round (flat=2) or ribbon-like (flat=8) band along pts; w = half width, a number or one per point; folds = lengthwise grooves."""
        W = np.broadcast_to(np.asarray(w, float), len(pts)); P = curve(np.column_stack([np.asarray(pts, float), W]), n); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); L = L / L[-1]
        def fn(x, y, E):
            d, sd, t = polyline(x, y, P); ww = np.interp(t, L, P[:, 2]); v = d / np.maximum(ww, 1e-4); return np.where(v < 1, body * E + lift + ht * np.clip(1 - v ** flat, 0, 1) ** .5 + (ht * .30 * np.cos(np.pi * folds * sd * v) if folds else 0), np.nan)
        s.lay(P[:, :2], P[:, 2].max() * 1.1, fn, k)
    def blob(s, c, a, b, ht, lift=0., body=1., rot=0., k=.003):
        co, si = np.cos(rot), np.sin(rot)
        def fn(x, y, E): u, v = (x - c[0]) * co + (y - c[1]) * si, -(x - c[0]) * si + (y - c[1]) * co; r = (u / a) ** 2 + (v / b) ** 2; return np.where(r < 1, body * E + lift + ht * np.sqrt(np.clip(1 - r, 0, 1)), np.nan)
        s.lay([c], max(a, b) * 1.05, fn, k)
    def spiral(s, c, r, turns, a0, way, w, ht, lift=0., body=1., stem=(), eye=1.5):
        """Rolled-up stem: from the points `stem` it runs into a spiral round c that starts at radius r and angle a0 (degrees) and winds inwards (way = 1 counter-clockwise)."""
        t = np.linspace(0, 1, int(12 * turns) + 1); a = np.radians(a0) + way * 2 * np.pi * turns * t; q = r * (1 - .80 * t); S = np.column_stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)]); P = np.vstack([np.asarray(stem, float).reshape(-1, 2), S]); n0 = len(P) - len(S)
        s.stroke(P, np.concatenate([np.full(n0, w), w * (1 - .45 * t)]), ht, lift, body, k=.0015, n=3); s.blob(c, w * eye, w * eye, ht * 1.25, lift, body)

class Strips:
    """Takes the same calls as Canvas (leaf, stroke, spiral, blob) but builds each piece as a few folded triangles for the light mesh, its edges sunk under the ground: thin leaves and scrolls do not
    survive thinning. ground(x, y) = height they lie on. mesh() -> points (x, y, height) and triangles that look towards +height."""
    def __init__(s, ground=lambda x, y: 0.): s.v, s.f, s.n, s.ground = [], [], 0, ground
    def ribbon(s, P, W, tops, rows, body=1.):      # P (n, 2) centre line, W half widths; tops [(across -1..1, height above the ground)]; body = share of the ground's height that counts
        P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-12; m = len(tops); G = lambda x, y: np.asarray(s.ground(np.asarray(x), np.asarray(y))) * body; g = G(*P.T) * np.ones(len(P))
        s.v += [(x - e[1] * w * k, y + e[0] * w * k, b + h * r if h > 0 else min(b, float(G(x - e[1] * w * k, y + e[0] * w * k))) + h) for (x, y), e, w, b, r in zip(P, d, W, g, rows) for k, h in tops]; q = [(i * m + j + s.n, i * m + j + m + s.n, i * m + j + m + 1 + s.n, i * m + j + 1 + s.n) for i in range(len(P) - 1) for j in range(m - 1)]; s.f += [t for a, b, c, e in q for t in ((a, b, c), (a, c, e))]; s.n += len(P) * m
    def leaf(s, pts, wd, ht, lift=0., body=1., **_): n = 4 if wd > .0125 else 3; P = curve(pts); P = P[np.linspace(0, len(P) - 1, n).round().astype(int)]; s.ribbon(P, wd * np.array([.40, 1, .85, .26] if n == 4 else [.45, 1, .28]), ((-1, -.012), (0, lift + ht), (1, -.012)), (.55, .90, 1, .42) if n == 4 else (.7, 1, .42), body)      # blunt tip, bent down into the ground
    def stroke(s, pts, w, ht, lift=0., n=4, flat=2., body=1., **_):
        W = np.broadcast_to(np.asarray(w, float), len(pts)); P = curve(np.column_stack([np.asarray(pts, float), W]), n); P = P[np.linspace(0, len(P) - 1, max(3, len(pts))).round().astype(int)]; k = .45 if flat <= 2 else .88; s.ribbon(P[:, :2], P[:, 2] * 1.1, ((-1, -.012), (-k, lift + ht), (k, lift + ht), (1, -.012)) if W.max() > .0085 or flat > 2 else ((-1, -.012), (0, lift + ht), (1, -.012)), np.ones(len(P)), body)
    def spiral(s, c, r, turns, a0, way, w, ht, lift=0., stem=(), eye=1.5, **_):
        t = np.linspace(0, 1, int(9 * turns) + 1); a = np.radians(a0) + way * 2 * np.pi * turns * t; q = r * (1 - .80 * t); P = np.vstack([np.asarray(stem, float).reshape(-1, 2), np.column_stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)])]); W = np.concatenate([np.full(len(P) - len(t), w), w * (1 - .45 * t)]); s.ribbon(P, W * 1.1, ((-1, -.012), (-.45, lift + ht), (.45, lift + ht), (1, -.012)), np.ones(len(P))); s.blob(c, w * eye, w * eye, ht * 1.25, lift)
    def blob(s, c, a, b, ht, lift=0., rot=0., body=1., **_):
        m = 6 if a < .0165 else 8 if a < .05 else 12; q = np.linspace(0, 2 * np.pi, m + 1)[:-1]; g = float(s.ground(c[0], c[1])) * body; co, si = np.cos(rot), np.sin(rot); R = ((1, -.012), (.75, lift + .66 * ht)) if m == 6 else ((1, -.012), (.96, lift + .3 * ht), (.6, lift + .8 * ht))
        s.v += [(c[0] + r * (a * np.cos(t) * co - b * np.sin(t) * si), c[1] + r * (a * np.cos(t) * si + b * np.sin(t) * co), g + h) for r, h in R for t in q] + [(c[0], c[1], g + lift + ht)]
        n = s.n; k = (len(R) - 1) * m; s.f += [t for r in range(len(R) - 1) for i in range(m) for a_, b_, c_, d_ in [(n + r * m + i, n + r * m + (i + 1) % m, n + (r + 1) * m + (i + 1) % m, n + (r + 1) * m + i)] for t in ((a_, b_, c_), (a_, c_, d_))] + [(n + k + i, n + k + (i + 1) % m, n + k + m) for i in range(m)]; s.n += k + m + 1
    def mesh(s): return np.array(s.v), np.array(s.f, np.int32)

# ---------------------------------------------------------------- gables on the octagon (246, 204; sizes 237)
GABLE = np.array([(0, .785), (.045, .782), (.09, .770), (.15, .738), (.20, .698), (.245, .648), (.293, .572), (.333, .480), (.367, .385), (.415, .290), (.455, .232), (.51, .180), (.595, .130), (.69, .102), (.78, .092), (.87, .096), (.925, .118), (.965, .150), (1.0, .160),
                  (1.33, .160), (1.37, .146), (1.42, .104), (1.48, .080), (1.54, .072), (1.61, .070)])      # upper outline, height above the cornice; between 1.0 and 1.33 stands the heart
GABLE_END = 1.61; ROLL = (.478, .355, .062)       # roll at mid-slope: x, height, radius
HEART_X = 1.165; _H = np.array([(0, .335), (.028, .300), (.066, .252), (.105, .202), (.135, .152), (.152, .105), (.147, .062), (.122, .026), (.085, .006), (.04, .0)]); HEART = np.vstack([_H, (_H * [-1, 1])[:0:-1]])
def gable_z(x):
    """Height of the gable's upper outline above the cornice at distance x from its middle, heart-shaped palmettes included."""
    x = np.abs(np.asarray(x, float)); z = np.interp(x, *GABLE.T); u = np.abs(x - HEART_X); return np.maximum(z, np.where(u < .152, np.interp(u, _H[:6, 0], _H[:6, 1]), 0))

def letter_P(X, Y):
    """Slim roman P, .375 high, stem on x = 0 (246): signed distance."""
    box = lambda x0, x1, y0, y1: np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1))
    ser = lambda y0, y1, hw, up: np.maximum(np.maximum(y0 - Y, Y - y1), np.abs(X) - .021 - hw * np.clip((y1 - Y if up else Y - y0) / (y1 - y0), 0, 1) ** 2.2)
    o = np.hypot((X - .024) / .098, (Y - .272) / .103) - 1; i = np.hypot((X - .018) / .060, (Y - .272) / .080) - 1
    bowl = np.maximum(np.maximum(o * .098, -i * .062), .012 - X); arm = box(-.045, .03, .362, .375); return np.minimum.reduce([box(-.021, .021, 0, .375), ser(0, .050, .038, True), box(-.059, .059, 0, .012), bowl, arm, ser(.335, .375, .024, False) + np.where(X > .021, .1, 0)])

def corner_scrolls(c):
    """Acanthus and scrolls in the two corners beside the oval."""
    for s in (-1, 1):      # corner scrolls, one side after the other
        q = lambda *p: [(s * a, b) for a, b in p]
        c.spiral((s * .300, .118), .050, 1.7, 90 if s > 0 else 90, -s, .0125, .034, stem=q((.215, .020), (.250, .035), (.262, .075), (.258, .125)))      # the big one, from the foot of the oval
        for tip, bend, base in (((.236, .318), (.262, .245), (.283, .178)), ((.268, .342), (.272, .262), (.290, .182)), ((.305, .335), (.290, .262), (.298, .184)), ((.336, .300), (.312, .245), (.306, .183)), ((.352, .252), (.328, .222), (.312, .180)), ((.352, .205), (.334, .195), (.315, .172))):
            c.stroke(q(base, bend, tip, (tip[0] + .012, tip[1] - .012)), (.005, .0105, .0095, .004), .030, k=.0015)                                         # palm leaf rising from it
        c.spiral((s * .398, .118), .026, 1.4, 200 if s > 0 else -20, -s, .0075, .028, stem=q((.345, .050), (.365, .075)))
        c.stroke(q((.335, .042), (.38, .046), (.425, .050)), (.018, .014, .017), .034, k=.002)                                                             # sheath the flower grows from
        for a, ln, w in ((62, .070, .012), (40, .090, .013), (20, .115, .014), (4, .135, .014), (-10, .120, .012)):
            a = np.radians(a); c.leaf(q((.425, .045), (.425 + ln * .55 * np.cos(a), .045 + ln * .62 * np.sin(a)), (.425 + ln * np.cos(a * .8), .045 + ln * .85 * np.sin(a * .8))), w, .030, lobes=4)
        for a in (100, 60, 25): a = np.radians(a); c.stroke(q((.205, .010), (.205 + .025 * np.cos(a), .010 + .030 * np.sin(a)), (.205 + .052 * np.cos(a) + .008, .010 + .050 * np.sin(a))), (.004, .008, .004), .024)      # half leaf at the foot of the oval
def sprigs(c):
    """Laurel left and right of the letter."""
    for pts, w in (((.0, .30), (-.050, .352), (-.095, .388), (-.128, .430)), .0055), (((.010, .30), (.050, .245), (.080, .190), (.088, .135)), .0055): c.stroke(pts, (w * 1.3, w, w, w * .7), .012)      # two laurel sprigs passing behind the stem
    for x, y, an, ln, w in ((-.050, .352, 185, .085, .020), (-.050, .352, 110, .070, .015), (-.090, .384, 165, .075, .015), (-.092, .386, 80, .075, .014), (-.122, .425, 130, .060, .012), (-.122, .425, 65, .060, .012), (-.070, .366, 215, .060, .014),
                            (.050, .245, 40, .080, .017), (.050, .245, 205, .055, .016), (.066, .215, 15, .080, .016), (.078, .195, 215, .062, .016), (.040, .258, 75, .070, .014), (.080, .185, 330, .045, .012)):
        an = np.radians(an); c.leaf([(x, y), (x + ln * .5 * np.cos(an + .15), y + ln * .5 * np.sin(an + .15)), (x + ln * np.cos(an), y + ln * np.sin(an))], w, .018, lift=.002, lobes=3)
    for x, y in ((-.040, .392), (-.052, .398), (.098, .232), (.108, .226)): c.blob((x, y), .008, .008, .014)
OVAL = (.250, .345, .375); CROWN = (0, .498, .188)      # oval: half width, half height, height of its middle; crown: x, foot, width
def dome(X, Z): a, b, z0 = OVAL; return .066 + .062 * np.sqrt(np.clip(1 - (np.hypot(X / (a - .036), (Z - z0) / (b - .036))) ** 2, 0, 1))
def gable_strips():
    """Corner scrolls, letter, laurel sprigs and crown of a gable for the light mesh."""
    a = Strips(); corner_scrolls(a); b = Strips(dome); sprigs(b); z = .112; letter = dict(ht=.034, lift=.004, flat=8)      # letter_P in strokes
    b.stroke([(0, z + .004), (0, z + .19), (0, z + .371)], .020, **letter); b.stroke([(-.057, z + .007), (0, z + .007), (.057, z + .007)], .0085, **letter); b.stroke([(-.045, z + .368), (-.012, z + .368), (.030, z + .368)], .0075, **letter)
    t = np.radians(np.linspace(100, -100, 11)); b.stroke(np.column_stack([.021 + .079 * np.cos(t), z + .272 + .091 * np.sin(t)]), .006 + .014 * np.clip(np.cos(t), 0, 1), n=1, **letter); crown(b, *CROWN)
    (v, f), (w, g) = a.mesh(), b.mesh(); return np.vstack([v, w]), np.vstack([f, g + len(v)])

def gable_tile(px=.0035, fine=True):
    """Whole front of one gable. Ground 0 is the recessed field; the moulded band, the heart palmettes, the domed oval with P, crown and laurel, and the corner scrolls stand on it. fine=False: without what gable_strips builds."""
    c = Canvas(2 * GABLE_END, 0, .81, px); X, Z = c.X, c.Y; zo = gable_z(X); inside = Z < zo; H = np.zeros(X.shape)
    xs = np.concatenate([np.linspace(0, .7, 57), np.linspace(.72, GABLE_END, 60)]); P = np.column_stack([xs, np.interp(xs, *GABLE.T)]); q = curve(P, 2); d = np.where(Z < np.interp(np.abs(X), *GABLE.T), 1, -1) * polyline(np.abs(X), Z, q)[0]
    band = np.interp(d, [0, .003, .016, .0175, .026, .0275, .045, .064, .066, .074, .0755], [.036, .042, .042, .020, .020, .038, .030, .038, .046, .046, 0]); H = np.where((d >= 0) & (d < .0755), band, 0)      # outer lip, dark groove, wide hollow band, inner fillet
    c.H = H
    if fine: corner_scrolls(c)
    c.H = np.where(d < .0755, H, np.where(d > .078, c.H, np.minimum(c.H, .02)))                                                                             # scrolls stay inside the band
    a, b, z0 = OVAL; rho = np.hypot(X / a, (Z - z0) / b); e = (1 - rho) * np.interp(np.abs(Z - z0) / b, [0, 1], [a, b])      # tall oval: e = depth inside its edge
    oval = np.interp(e, [0, .003, .020, .0215, .030, .0315], [.050, .058, .058, .046, .046, .060]); body = np.where(e > .0315, dome(X, Z), oval); c.H = np.where(e > 0, np.maximum(body, 0), c.H); c.E = np.where(e > 0, body, 0)
    if fine: sprigs(c)
    p = letter_P(X, Z - .112) if fine else np.ones(X.shape); c.H = np.where(p < 0, np.maximum(c.H, c.E + .004 + .034 * np.clip(-p / .007, 0, 1)), c.H)
    if fine: crown(c, *CROWN)
    for s in (-1, 1):      # heart-shaped palmettes standing in the band
        x = X - s * HEART_X; h = polygon_sd(x, Z, curve(np.vstack([HEART, HEART[:1]]), 3)[:-1]); m = h < 0; hh = np.interp(-h, [0, .003, .020, .0215, .027, .0285, .040, .0415], [.050, .058, .058, .044, .044, .052, .052, .016]); c.H = np.where(m, hh, c.H); keep = c.H.copy()
        for an in (-75, -50, -25, 0, 25, 50, 75):
            r = np.radians(an); L = .165 - .070 * abs(np.sin(r)) ** 1.3; c.stroke([(s * HEART_X + .012 * np.sin(r), .085 + .01 * np.cos(r)), (s * HEART_X + .55 * L * np.sin(r), .085 + .55 * L * np.cos(r)), (s * HEART_X + L * np.sin(r), .085 + L * np.cos(r))], (.0045, .0100, .0125), .026, lift=.012, k=.001)
        c.H = np.where(h < -.0415, c.H, keep)
        for t in (-1, 1): c.blob((s * HEART_X + t * .047, .062), .031, .031, .058, lift=.012)
    return np.where(inside, np.maximum(c.H, .0), -1)

def crown(c, x, z, w):
    """Royal crown (246, 204): a bowed circlet with a rolled edge that stands well forward, so that its hollow lies in the dark; on it leaves of three lobes and pearls, arches up to an orb."""
    h = w / 2; g = .90; arc = lambda y, k: [(x + h * t, z + g * (y - k * t * t)) for t in np.linspace(-1, 1, 7)]
    c.blob((x, z + g * .105), h * .92, .072, .058, lift=.020)      # the cap: what lies between arches and leaves stays shut
    for i in range(5):
        t = (i - 2) / 2.2; c.stroke([(x + h * 1.02 * t, z + g * (.070 - .016 * t * t)), (x + h * .98 * t, z + g * (.120 - .02 * t * t)), (x + h * .55 * t, z + g * .170), (x, z + g * .186)], (.012, .013, .012, .010), .034, lift=.050, k=.004)
    for i in range(7):
        t = (i - 3) / 2.7; X = x + h * 1.08 * t; y = z + g * (.056 - .022 * t * t)
        if i % 2: c.blob((X, y + .010), .012, .013, .042, lift=.052)
        else: c.blob((X, y + .034), .0155, .023, .044, lift=.056); [c.blob((X + q * .020, y + .016), .016, .013, .042, lift=.050, rot=q * .5) for q in (-1, 1)]
    c.blob((x, z + g * .200), .019, .019, .050, lift=.036); c.stroke([(x, z + g * .21), (x, z + g * .238)], .006, .028, lift=.03)
    c.stroke(arc(.022, .018), .022, .052, lift=.046, flat=5); c.stroke(arc(.042, .019), .0062, .060, lift=.046); c.stroke(arc(.003, .017), .0062, .060, lift=.046)

# ---------------------------------------------------------------- column foot
SWAG = np.array([(.10, 9.505, .030, .034), (.20, 9.482, .046, .046), (.32, 9.430, .076, .058), (.45, 9.375, .104, .066), (.60, 9.335, .126, .070), (.72, 9.322, .134, .072), (.83, 9.320, .136, .072)])      # middle line of a swag: place beside the wreath, height, half thickness, depth
def swag_E(X, Z):
    ax = np.abs(X); zc, T, D = (np.interp(ax, SWAG[:, 0], SWAG[:, k]) for k in (1, 2, 3)); v = (Z - zc) / T; return np.where((np.abs(v) < 1) & (ax > .10), D * np.sqrt(np.clip(1 - v * v, 0, 1)), 0)
def swag_leaves(c):
    """Leaves, twigs and ribbons of the two half swags beside a wreath; c = Canvas (fine) or Strips (light mesh), the same numbers for both."""
    line = SWAG; rng = np.random.RandomState(11)
    for s in (-1, 1):
        for i, u in enumerate(np.linspace(.88, .23, 9)):      # bunches from the middle outwards, tips towards the ring, each over the foot of the next
            zz, t = np.interp(u, line[:, 0], line[:, 1]), np.interp(u, line[:, 0], line[:, 2]); slope = np.arctan2(np.interp(u - .05, line[:, 0], line[:, 1]) - np.interp(u + .05, line[:, 0], line[:, 1]), -.1); n = 5 if t > .09 else 3 if t > .05 else 2
            for j in rng.permutation(n):
                f = (j + .5) / n * 2 - 1; a = slope - f * .70 + rng.uniform(-.12, .12); L = rng.uniform(.150, .190) * (.62 + .38 * t / .136); x0, y0 = u + rng.uniform(-.015, .015), zz + f * t * .72; b = rng.uniform(-.010, .010)
                p = [(x0, y0), (x0 + .5 * L * np.cos(a) + b * np.sin(a), y0 + .5 * L * np.sin(a) - b * np.cos(a)), (x0 + L * np.cos(a), y0 + L * np.sin(a))]; c.leaf([(s * x, y) for x, y in p], rng.uniform(.0255, .0320) * (.7 + .3 * t / .136), .034, lift=rng.uniform(-.006, .008), body=.80, rib=.30)
        for x0, y0, a0 in ((.52, 9.235, -80), (.60, 9.205, -70), (.74, 9.185, -95)):      # twigs hanging out below it
            for da in (-48, -16, 18, 50): a = np.radians(a0 + da); L = .085; c.leaf([(s * x0, y0), (s * (x0 + .5 * L * np.cos(a + .2)), y0 + .5 * L * np.sin(a + .2)), (s * (x0 + L * np.cos(a)), y0 + L * np.sin(a))], .0190, .026, body=.5)
        for x0, y0, a0 in ((.42, 9.500, 60), (.60, 9.480, 75), (.74, 9.475, 100)):      # and above it
            for da in (-40, 0, 40): a = np.radians(a0 + da); L = .068; c.leaf([(s * x0, y0 - .02), (s * (x0 + .5 * L * np.cos(a)), y0 - .02 + .5 * L * np.sin(a)), (s * (x0 + L * np.cos(a)), y0 - .02 + L * np.sin(a))], .0170, .024, body=.5)
        for x0, x1 in ((.285, .375), (.50, .625)):      # ribbons across the swag
            y0, y1 = np.interp(x0, line[:, 0], line[:, 1] + line[:, 2] * .85), np.interp(x1, line[:, 0], line[:, 1] - line[:, 2] * 1.0); m = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (0, .33, .67, 1)]; c.stroke([(s * a, b) for a, b in m], .026, .012, lift=.020, body=.95, flat=8, k=.0015)
def garland_tile(w, z0=8.985, z1=9.555, px=.0032, fine=True):
    """One quarter of the band under the victories (237 unrolled, 246, 204): a fat upright ring of dimpled scales tied with ribbon bands, a square block at the top of its hole; from the top of
    the ring to both sides a heavy laurel swag, thickest halfway to the next ring, wound with ribbons; ribbon ends hang beside the ring. Heights above the foot, as in model.py."""
    c = Canvas(w, z0, z1, px, wrap=True); X, Z = c.X, c.Y
    for s in (-1, 1):      # straps first: they come out from under everything else
        q = lambda *p: [(s * a, b) for a, b in p]
        c.stroke(q((.285, 9.44), (.288, 9.25), (.292, 9.10), (.305, 9.045), (.335, 9.05), (.352, 9.10)), (.028, .029, .029, .027, .022, .015), .026, flat=6, folds=1); c.stroke(q((.345, 9.17), (.385, 9.205), (.425, 9.165), (.455, 9.095), (.505, 9.050), (.545, 9.065)), (.022, .034, .036, .032, .026, .010), .028, flat=5, folds=1)
    c.E = E = swag_E(X, Z); c.H = np.maximum(c.H, (.62 if fine else .78) * E)      # body of the swag; the leaves lie above it, so what is left between them is a dark hollow
    if fine: swag_leaves(c)
    # the ring
    R, S, rt, cz = .176, .194, .067, 9.283; an = np.arctan2((Z - cz) / S, X / R); rho = np.hypot(X, Z - cz); rc = R * S / np.hypot(S * np.cos(an), R * np.sin(an)); v = (rho - rc) / rt; core = .062 * np.sqrt(np.clip(1 - v * v, 0, 1)); g = np.arcsin(np.clip(v, -1, 1)) * rt; p = .0305
    n = int(round(2 * np.pi * .185 / p)); a_ = an * n / (2 * np.pi); row = np.round(g / (p * .86)); da = (a_ + .5 * (row % 2)) - np.round(a_ + .5 * (row % 2)); f = np.hypot(da * p, g - row * p * .86) / (p * .5)      # scales in staggered rows, each a disc with a raised edge round a dimple
    ring = core + .010 * np.exp(-((f - .72) / .22) ** 2) - .009 * np.clip((f - .92) / .15, 0, 1); 
    for a0, w_, sl in ((90 - 17, 9, .5), (90 + 17, 9, -.5), (-90 - 17, 8, .4), (-90 + 17, 8, -.4), (4, 9, .0), (176, 9, .0)):      # ribbon bands round it
        da = np.degrees((an - np.radians(a0) + np.pi) % (2 * np.pi) - np.pi) + sl * v * 14; ring = np.where(np.abs(da) < w_, core + .013 - .004 * (da / w_) ** 2, ring)
    if not fine: ring = np.maximum(core, ring - .010 * np.exp(-((f - .72) / .22) ** 2))
    c.H = np.where(np.abs(v) < 1, np.maximum(ring, 0), np.where(rho < rc, 0, c.H)); b = np.maximum(np.abs(X) - .023, np.abs(Z - 9.385) - .062); c.H = np.where(b < 0, np.maximum(c.H, .036 + .022 * np.clip(-b / .004, 0, 1)), c.H)
    return c.H

LAUREL_H = (12.10, 12.41)
def laurel_E(X, Z): zm, hh = sum(LAUREL_H) / 2, (LAUREL_H[1] - LAUREL_H[0]) / 2; return .042 * np.sqrt(np.clip(1 - ((Z - zm) / hh) ** 2, 0, 1))
def laurel_leaves(c, w):
    """One sixteenth of the ring under the shaft (246, 237 unrolled): a wide ribbon in three folds climbs across it, no higher than the leaves; behind it a bunch of leaves
    hangs fanwise from one point near the top, the uppermost running along to the next ribbon. c = Canvas or Strips."""
    rng = np.random.RandomState(5); z0, z1 = LAUREL_H
    for x0, y0, fan in ((-.045, 12.215, ((-100, .11), (-72, .12), (-40, .14), (-12, .16), (14, .15))), (.050, 12.250, ((-118, .12), (-92, .14), (-62, .15), (-34, .15), (-8, .15))), (.125, 12.300, ((-120, .13), (-95, .15), (-70, .16))),
                        (.040, 12.365, ((-70, .13), (-44, .14), (-22, .16), (-4, .16))), (-.115, 12.365, ((-96, .16), (-76, .17), (-56, .17), (-38, .18), (-20, .19), (-4, .19)))):
        for i in rng.permutation(len(fan)):
            a, L = fan[i]; a = np.radians(a + rng.uniform(-6, 6)); b = rng.uniform(-.010, .010); p = [(x0 + .012 * np.cos(a), y0 + .012 * np.sin(a)), (x0 + .5 * L * np.cos(a) - b * np.sin(a), y0 + .5 * L * np.sin(a) + b * np.cos(a)), (x0 + L * np.cos(a), y0 + L * np.sin(a))]; c.leaf(p, rng.uniform(.0215, .0265), .032, lift=rng.uniform(-.004, .006), body=.85, rib=.32)
        c.blob((x0, y0), .014, .012, .036, body=.85)
    for _ in range(5): x, y = rng.uniform(-w / 2, w / 2), rng.uniform(12.15, 12.30); c.blob((x, y), .009, .009, .024, body=.8)      # berries
    c.stroke([(-.262, z0 - .01), (-.232, 12.18), (-.192, 12.27), (-.148, 12.36), (-.118, z1 + .01)], .040, .012, lift=.012, flat=6, folds=2, k=.0015)
def laurel_tile(w, px=.0032):
    """The ring as heights: a fat roll of laurel."""
    c = Canvas(w, *LAUREL_H, px, wrap=True); c.E = laurel_E(c.X, c.Y); c.H = .60 * c.E; laurel_leaves(c, w); zm, hh = sum(LAUREL_H) / 2, (LAUREL_H[1] - LAUREL_H[0]) / 2
    return c.H * np.clip((hh - np.abs(c.Y - zm)) / .006, 0, 1)

def leaf_string(c, w, h):
    """Leaf string lying on the sloping top of the lip (246, 204): a stem that swings from side to side, a pointed leaf in every swing. One repeat, w wide."""
    m = h / 2; c.stroke([(w * t, m + .012 * np.sin(2 * np.pi * t)) for t in np.linspace(-.5, .5, 13 if isinstance(c, Canvas) else 6)], .0060, .015)
    for x, s in ((-.32, 1), (.18, -1)): c.leaf([(w * x, m), (w * (x + .20), m + s * .017), (w * (x + .44), m + s * .008)], .0180, .027, tip=.2); c.leaf([(w * x, m), (w * (x + .08), m - s * .014), (w * (x + .22), m - s * .024)], .0120, .021, tip=.2)
def string_tile(w, h=.062, px=.0025): c = Canvas(w, 0, h, px, wrap=True); leaf_string(c, w, h); return c.H
