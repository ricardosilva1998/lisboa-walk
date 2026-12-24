# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The heroine beside the column of Pinheiro Chagas, bronze: woman(h), garland(h) -> Field, h = cell in metres. Frame: model.py; stones: cache/STATE_woman.md; read by eye from photos 274 and 230 with solved cameras (cache/womanfit.py). In the original the neckline is open; here a pleated kerchief closes it up to the neck. Face, sides and back are invented.
Alone, for looking in cells of .010 to .014: woman_head(h), woman_hand_r(h), woman_hand_l(h), woman_top(h)."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca', 'arch_men') if str(P_ / k) not in sys.path]
from group import *      # posed bodies, march, cloth, column, garb, headframe, locks, fingers, done ...
from marques import mantle
pi, D, Y = np.pi, np.pi / 180, A(0, 1, 0)
deg = lambda pts: [(a * D, z) for a, z in pts]
fold = lambda pts, H, w: (deg(pts), H, w)

# ---- stones, only as far as the bronze touches them: (half width, middle x, y, z from, z to[, half width at the top])
SLAB = .699; CX, CY = .045, .277
COLUMN = [(.325, .699, 1.03, .325), (.27, 1.03, 1.12, .27), (.313, 1.10, 1.195, .313), (.23, 1.19, 1.29, .21), (.20, 1.28, 1.39, .234), (.234, 1.39, 2.545, .181), (.186, 2.54, 2.60, .186), (.176, 2.59, 2.74, .176), (.192, 2.74, 2.78, .192), (.237, 2.775, 2.845, .237), (.263, 2.845, 2.897, .263), (.175, 2.89, 2.996, .175)]
def pillar(F):
    """Distance to the column."""
    x, y, z = np.abs(F.ax[0][:, None, None] - f4(CX)), np.abs(F.ax[1][None, :, None] - f4(CY)), F.ax[2][None, None, :]; m = np.maximum(x, y); r = np.hypot(x, y); d = np.full(F.n, 9, f4)
    for w0, z0, z1, w1 in COLUMN: w = w0 + (w1 - w0) * np.clip((z - z0) / (z1 - z0), 0, 1); np.minimum(d, np.maximum(m - w.astype(f4), np.maximum(f4(z0) - z, z - f4(z1))), out=d)
    w = np.interp(z, [2.99, 3.0, 3.10, 3.12, 3.145, 3.17, 3.2], [.17, .17, .125, .14, .150, .135, .117]).astype(f4); return np.minimum(d, np.maximum(r - w, np.maximum(f4(2.99) - z, z - f4(3.2))))
def stones(h=.03):
    F = Field((-1.12, -1.25, -.05), (1.12, 1.25, 3.26), h); x, y, z = F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, :]; F.d = np.minimum(F.d, pillar(F))
    for x0, x1, y0, y1, z0, z1 in ((-1.07, 1.07, -1.17, 1.17, 0, .327), (-1.035, 1.035, -1.10, 1.10, .3, .511), (-.81, .84, -.60, 1.0, .5, SLAB)): F.d = np.minimum(F.d, np.maximum(np.maximum(np.maximum(f4(x0) - x, x - f4(x1)), np.maximum(f4(y0) - y, y - f4(y1))), np.maximum(f4(z0) - z, z - f4(z1)))).astype(f4)
    return F

# ---- the woman
S, SOLE = 1.17, .725; WR, WL = A(-.275, -.40, 1.950), A(.060, -.085, 1.655)      # her wrists
FACE_ = {**SOFT, 'big': .97}
def she():
    a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)), ((-.03, -1, 0), (.02, .02, 1)), ((-.05, -1, .02), (.02, .03, 1)), ((-.06, -1, .0), (.03, -.10, 1)), ((-.13, -1, -.10), (.03, -.08, 1)))]
    do = lambda wr, wl: person('female', S, (-.265, -.155, SOLE + .885 * S), *a, {-1: dict(wrist=wr, pole=(-1, .5, -.25), hand=unit((1, -.24, -.30)), palm=(-.1, .60, -1), curl=[(.12, .22, .12), (.26, .32, .2), (.38, .42, .25), (.46, .48, .3)], spread=-.06, thumb=(.3, .3), girdle=.12),
        1: dict(wrist=wl, pole=(.4, 1, -.1), hand=unit((.42, .02, -.95)), palm=(-.35, .75, -.2), curl=[(-.02, .10, .08), (.14, .26, .15), (.32, .36, .2), (.34, .38, .2)], spread=-.07, thumb=(.4, .2), girdle=.05)},
        {-1: (A(-.40, -.28, SOLE + .10), A(-.05, -1, .05), A(-.35, -1, -.25)), 1: (A(-.22, -.27, SOLE + .10), A(.1, -1, .1), A(.02, -1, -.25))}, FACE_, (('hand', 1.05), ('neck', .90)), 1.04, lambda b: b.soften(.9))
    r, l = WR, WL
    for _ in range(4): b, W = do(r, l)[1:]; r, l = r + WR - W(b.head_of('handR')), l + WL - W(b.head_of('handL'))
    return do(r, l)

# overdress: (z, x, y, half width, depth in front, depth behind, open from, to) from the waist down; underskirt inside it
OVER = [(1.995, -.265, -.150, .132, .125, .110, -4, 8), (1.965, -.270, -.160, .185, .165, .135, -4, 8), (1.92, -.287, -.170, .252, .210, .165, -5, 9), (1.84, -.300, -.170, .292, .240, .190, -9, 18), (1.63, -.300, -.170, .320, .262, .205, -21, 40), (1.40, -.300, -.170, .350, .278, .220, -35, 54), (1.15, -.305, -.170, .388, .290, .235, -41, 60), (.95, -.310, -.170, .420, .298, .250, -45, 63), (.72, -.310, -.170, .432, .300, .265, -47, 64)]
OHEM = [(-180, .735), (-120, .745), (-95, .78), (-75, .84), (-50, .862), (0, .86), (60, .872), (80, .85), (100, .80), (125, .745), (180, .735)]
OFOLDS = [fold(((-78, 1.86), (-76, 1.4), (-77, .8)), .030, .055), fold(((-106, 1.86), (-104, 1.3), (-105, .7)), .055, .070), fold(((-135, 1.90), (-133, 1.3), (-134, .7)), .062, .080), fold(((-163, 1.90), (-160, 1.3), (-162, .7)), .055, .070), fold(((172, 1.90), (174, 1.3), (171, .7)), .062, .080), fold(((143, 1.90), (146, 1.3), (143, .7)), .056, .080), fold(((112, 1.88), (118, 1.3), (116, .7)), .050, .075), fold(((84, 1.84), (91, 1.35), (92, .7)), .038, .060)]
UNDER = [(z, x, y, w - .022, f - .026, b - .03) for z, x, y, w, f, b, *_ in OVER]
G1, G2, G3 = 1.372, 1.235, 1.162      # heights of the gathered bands of the underskirt
def radial(p, X_, Y_, Z_):
    """(angle, distance outwards) from an oval column p = (z, x, y, half width, front, behind), z rising."""
    cx, cy, rx, rf, rb = (np.interp(Z_, p[:, 0], p[:, j]).astype(f4) for j in range(1, 6)); x, y = X_ - cx, Y_ - cy; a = np.arctan2(x, -y); return a, np.hypot(x, y) - ((np.abs(np.sin(a)) / rx) ** 2.3 + (np.abs(np.cos(a)) / np.where(y < 0, rf, rb)) ** 2.3) ** f4(-1 / 2.3)
def under(F):
    """Underskirt: smooth above, a frill, tight gathers down to a double band, below that wide folds to a hem over the shoes."""
    p = spline(np.asarray(UNDER, float)[::-1], 8); wav = np.random.default_rng(7); ph = wav.uniform(0, 6.28, 8)
    def fn(X_, Y_, Z_):
        a, r = radial(p, X_, Y_, Z_)
        s = a * f4(.33); g = np.sin(s * 150 + 1.6 * np.sin(s * 31 + ph[0]) + .8 * np.sin(Z_ * 40 + s * 20)); w = np.sin(s * 62 + 1.4 * np.sin(s * 17 + ph[1]) + 1.2 * Z_)      # tight gathers, wide folds
        low = 1 - smooth(G3 - .30, G3, Z_); mid = smooth(G2, G2 + .05, Z_) * (1 - smooth(G1 - .06, G1, Z_)); on = (Z_ < G1) * smooth(1.75, 1.45, np.abs(a))
        h = on * (.010 + .010 * mid + .012 * low) + on * (g * (.0050 + .0045 * mid) * (1 - .8 * low) + (np.maximum(w, -.75) + .1) * (.004 + .011 * mid + .017 * low))
        h = h + .017 * np.exp(-((Z_ - G1 - .004 * g) / .012) ** 2) * (1 + .5 * g) - .013 * np.exp(-((Z_ - G2) / .010) ** 2) - .013 * np.exp(-((Z_ - G3) / .010) ** 2) + .006 * np.exp(-((Z_ - (G2 + G3) / 2) / .022) ** 2)
        h = h + (Z_ > G1) * (.009 * np.sin(a * 7 + .6 + .5 * np.sin(3 * a)) * smooth(1.92, 1.6, Z_) + .0055 * np.sin(a * 24 + 2 * np.sin(4 * a)) * smooth(1.80, 1.90, Z_))
        h = h * smooth(1.5, 1.25, np.abs(a))      # nothing shows through the side of the overdress
        return np.maximum((r - h.astype(f4)) * f4(.75), np.maximum(Z_ - f4(1.985), f4(.915) + f4(.006) * g + f4(.02) * np.abs(a) - Z_)).astype(f4)
    F.add((A(-.78, -.55, .88), A(.18, .18, 2.02), fn), .004)
    column(F, [(1.00, -.31, -.165, .36, .225), (.90, -.31, -.165, .375, .225), (.80, -.31, -.165, .36, .215), (.70, -.31, -.165, .31, .185)], [(-1.2, -1.15, .02, .10, -.1), (-.55, -.5, .02, .09, -.1), (.35, .4, .02, .08, -.1), (1.0, 1.05, .025, .1, -.1)], .01)      # dark petticoat over the shoes
def ruche(F, path, out, w, t, pitch=.030, k=.006):
    """Gathered ribbon: crosswise puffs with a scalloped edge."""
    def disp(X_, Y_, Z_, U): l, a, r = U; e = np.abs(np.sin(a)); c = np.sin(2 * pi * l / pitch + 1.5 * np.sin(l * 37) + 1.1 * np.sin(l * 83 + 1) + 1.6 * np.sin(a) * np.sin(l * 29)); return (-(.0085 * c * (.75 + .45 * np.sin(l * 53)) + .0035 * np.sin(l * 2 * pi / pitch * 1.9 + 2.5 * a)) * (1 - .3 * e) + .004 * np.sin(l * 71 + 3 * a) * (1 - e) + .004 * np.exp(-((e - .75) / .12) ** 2)).astype(f4)
    F.add(tube(path, w, t, out, 4, info=True), k, disp=disp)
def over(F):
    prof = [(*q[:6], q[6] * D, q[7] * D) for q in OVER]; G = F.like(); at = mantle(G, prof, deg(OHEM), OFOLDS, .046, .01, 2.3); F.merge(G, .004); z = np.linspace(1.945, .885, 12); p = np.asarray(OVER, float)[::-1]
    for j, s in ((6, -1), (7, 1)):
        e = np.interp(z, p[:, 0], p[:, j]) * D; r = np.interp(z, p[:, 0], p[:, 3]); w = np.interp(z, [.9, 1.3, 1.8, 1.97], [.066, .056, .044, .024]); a = e + s * w / (r * .95); P = at(a, z, .004); N = P - at(a, z, -.05); N[:, 2] = 0; ruche(F, P, N, w, np.full(12, .022), .036)
def feet(F):
    for x, y, t in ((-.405, -.330, -.40), (-.235, -.375, .04)):
        f = unit(A(t, -1, 0)); p = A(x, y, SOLE); F.add(tube([p - f * .02 + Z * .045, p + f * .04 + Z * .040, p + f * .095 + Z * .027, p + f * .125 + Z * .020], [.040, .044, .040, .024], [.045, .040, .027, .018], Z, 6), .02)
def XYZ(F): return F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, :]
BY = -.135      # middle of the upper body
BODICE = [(2.392, -.250, BY + .012, .074, .070, .074), (2.365, -.254, BY + .008, .122, .090, .094), (2.33, -.258, BY, .184, .112, .114), (2.27, -.262, BY, .200, .126, .118), (2.20, -.268, BY, .186, .152, .112), (2.15, -.270, BY, .168, .160, .106), (2.08, -.268, BY, .138, .140, .100), (2.02, -.265, BY, .118, .122, .098), (1.96, -.265, BY - .01, .135, .130, .10)]
def neckline(a): return np.interp(np.abs(a), [0, .5, 1.0, 1.5, 2.2, pi], [2.193, 2.202, 2.250, 2.315, 2.300, 2.275])
def bodice(F):
    """Tight, gathered crosswise in front with a seam in the middle; above the oval neckline a pleated kerchief up to the neck."""
    G = F.like(); at = mantle(G, BODICE, None, (), .5, .01, 2.2); x, y, z = XYZ(F); x, y = x + f4(.267), y - f4(BY); a = np.arctan2(x, -y); zz = z + 0 * a; n = neckline(a)
    low = smooth(n + .004, n - .010, zz); mid = smooth(.80, .55, np.abs(a)) * low; side = np.abs(a)
    w = zz + .007 * np.sin(5 * side + 1 + 21 * zz) - .010 * side; h = mid * .0085 * np.sin(w * 2 * pi / .032 + 1.3 * np.sin(7 * a + 17 * zz) + .8 * np.sin(13 * a - 40 * zz)) * (.8 + .4 * np.sin(5 * a + 50 * zz)); h -= .008 * np.exp(-(a / .045) ** 2) * low + .007 * np.exp(-((side - .70) / .06) ** 2) * low      # gathers, seam, edges of the panel
    h += .004 * np.sin(zz * 95 + 5 * side) * smooth(.8, 1.0, side) * smooth(1.7, 1.3, side) * low - .006 * np.exp(-((np.abs(a) - pi) / .04) ** 2) * low      # pulls at the side, seam behind
    c = np.arctan2(x, -(y - .03) - .9 * (zz - 2.40)); up = 1 - low; h += up * (-.004 + .0075 * np.sin(c * 34 + .7 * np.sin(5 * c)) * smooth(2.375, 2.335, zz)) - up * .013 * np.exp(-((x + .35 * (zz - 2.30)) / .009) ** 2) * (y < 0) * smooth(2.39, 2.35, zz)      # pleats fan out from the neck; the two sides cross in front
    G.d -= h.astype(f4) * (np.abs(G.d) < .06); F.merge(G, .006)
    q = np.linspace(-pi, pi, 41); P = at(q, neckline(q), .004); N = P - A(-.267, BY, 0); N[:, 2] = .25 * np.abs(N[:, 1]); ruche(F, P, N, .021, .013, .024, .004)      # ruched edge
    return at
def beads(F):
    """Two rows of beads and a small pendant, on the kerchief."""
    c = A(-.252, BY + .010, 0); q = np.linspace(-pi, pi, 121)
    for w, r in ((.096, .0125), (.122, .0140)):
        P = march(F, c + np.stack([np.sin(q) * w, -np.cos(q) * w * (1 + .10 * np.cos(q)), 0 * q + 2.52], 1), -Z, .0); P[:, 2] = np.convolve(np.pad(P[:-1, 2], 9, 'wrap'), np.ones(17) / 17, 'same')[9:130] + .006; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(l[-1] / (1.95 * r)); [F.add(ell([np.interp(t, l, P[:, k]) for k in range(3)], r), .002) for t in np.arange(n) * l[-1] / n]
    for x, z in ((0, 2.300), (.014, 2.281), (-.014, 2.281), (0, 2.262)): F.add(ell(march(F, [(c[0] + x, -.55, z)], Y, .003)[0], .0145), .002)
def puff(F, pts, r, n, H, k=.012, seed=0, **kw):
    """Solid sleeve with gathers along it."""
    def disp(X_, Y_, Z_, U): l, a, _ = U; g = np.sin(n * a + 1.5 * np.sin(2 * a + seed) + 1.2 * np.sin(l * 25 + seed)); return (-H * np.maximum(g, -.7) - .25 * H * np.sin(2.3 * n * a + l * 40)).astype(f4)
    F.add(tube(pts, r, None, None, 6, info=True), k, disp=disp, **kw)
def frill(F, c, u, r, w, t=.013, pitch=.028):
    """Standing ruffle round a limb at c along u."""
    u = unit(u); e1 = unit(np.cross(u, (.3, .9, .2))); e2 = np.cross(u, e1); q = np.linspace(0, 2 * pi, 25); o = np.outer(np.cos(q), e1) + np.outer(np.sin(q), e2); ruche(F, c + o * r, o * .8 + u * .35, w, t, pitch, .004)
def arms(F, J):
    s, e, w = J('upperL'), J('foreL'), J('handL'); d = e - s; f = w - e      # photo right: two puffs with frills, then a close sleeve to the middle of the forearm
    puff(F, [s + A(-.045, .0, .045), s + d * .12 + A(.004, 0, .0), s + d * .35, s + d * .60], [.062, .076, .070, .066], 5, .006); frill(F, s + d * .60, d, .072, .021); puff(F, [s + d * .62, s + d * .80, s + d * 1.0, e + f * .08], [.064, .078, .078, .056], 8, .009, .006, 2); frill(F, e + f * .07, d + f, .060, .019)
    puff(F, [e + f * .05, e + f * .25, e + f * .50], [.050, .049, .044], 3, .005, .01, 4)
    s, e, w = J('upperR'), J('foreR'), J('handR'); d = e - s; f = w - e      # photo left: the same down to the elbow, the forearm under the scarf
    puff(F, [s + A(.045, .0, .045), s + d * .12 + A(-.004, 0, 0), s + d * .35, s + d * .55], [.062, .078, .074, .070], 5, .006, seed=1); frill(F, s + d * .55, d, .076, .022); puff(F, [s + d * .57, s + d * .78, s + d * 1.0], [.068, .086, .080], 8, .010, .006, 3); F.add(tube([e, e + f * .5, w - f * .06], [.075, .060, .036], .055, Z), .02)
def scarf(F):
    cloth(F, [[(-.285, -.375, 1.990), (-.285, -.425, 1.982), (-.285, -.436, 1.945), (-.290, -.410, 1.920)], [(-.35, -.290, 2.035), (-.35, -.400, 2.015), (-.355, -.430, 1.945), (-.36, -.390, 1.890)], [(-.43, -.200, 2.065), (-.435, -.345, 2.035), (-.445, -.390, 1.950), (-.45, -.330, 1.865)], [(-.515, -.110, 2.075), (-.535, -.260, 2.050), (-.550, -.315, 1.955), (-.55, -.250, 1.850)], [(-.555, -.030, 2.055), (-.595, -.150, 2.030), (-.605, -.200, 1.950), (-.595, -.130, 1.850)]], .016,
          lines=[(.25, .22, .012, .030, -.3), (.45, .47, .020, .030, -.3), (.62, .68, .016, .028, -.2), (.82, .88, .024, .035, -.3)], sway=.015, flip=-1, hem=.004, k=.010, crush=.004, creases=8, seed=3)
    c = A(-.272, -.402, 1.950); [frill(F, c + A(o, 0, 0), A(1, -.15, 0), .036, .014, .012, .020) for o in (-.010, .012)]      # gathered at the wrist
    # the overdress bunched up on the hip, one pointed end of the scarf
    puff(F, [(-.33, -.385, 1.865), (-.43, -.395, 1.850), (-.535, -.340, 1.850), (-.600, -.225, 1.860), (-.600, -.09, 1.875)], [.030, .046, .052, .050, .035], 4, .012, .025, 5); puff(F, [(-.40, -.375, 1.805), (-.50, -.350, 1.795), (-.585, -.250, 1.805)], [.022, .034, .028], 3, .008, .03, 1)
    F.add(tube([(-.560, -.335, 1.875), (-.585, -.325, 1.80), (-.580, -.330, 1.735)], [.058, .045, .014], [.018, .018, .012], (-.7, -1, 0), 6), .015)
FLAP = [(-.236, 1.900), (.075, 1.900), (.060, 1.838), (-.100, 1.672), (-.138, 1.664), (-.225, 1.765)]
def flap(F):
    """The corner of the overdress, turned over and held in the hand: a smooth flat piece on the front of the skirt, its outer end standing off."""
    p = spline(np.array([q[:6] for q in OVER])[::-1], 8); P = np.array(FLAP)
    def fn(X_, Y_, Z_):
        a, r = radial(p, X_, Y_, Z_); e = [((X_ - f4(u[0])) * f4(v[1] - u[1]) - (Z_ - f4(u[1])) * f4(v[0] - u[0])) / f4(-np.hypot(*(v - u))) for u, v in zip(P, np.roll(P, -1, 0))]; e = np.maximum.reduce(np.broadcast_arrays(*e)) if (e[0].min() < 0) else e[0]
        off = .030 + .030 * smooth(-.09, .03, X_) * smooth(1.77, 1.88, Z_) + .005 * np.sin((X_ + .8 * Z_) * 38) * smooth(1.70, 1.80, Z_) + .006 * np.exp(-((e + .012) / .008) ** 2); return np.maximum(np.maximum(np.abs(r - off.astype(f4) / 2) - off.astype(f4) / 2, e), Y_ + f4(.17)).astype(f4)
    F.add((A(-.28, -.50, 1.62), A(.10, -.12, 1.94), fn), .004)
def carpet(F):
    """Bronze cloth over the front and left edges of the slab, a border of scrolls in low relief."""
    x, y, z = XYZ(F); d = smooth(.71, .575, z); ox = f4(-.812) - f4(.062) * d - x; oy = f4(-.602) - f4(.020 + .012 * np.sin(1)) * d - f4(.008) * np.sin(x * 17 + .6) * d - y; q = np.sqrt(np.maximum(ox, 0) ** 2 + np.maximum(oy, 0) ** 2 + np.maximum(z - f4(SLAB), 0) ** 2); m = np.maximum(np.maximum(ox, oy), z - f4(SLAB)); e = np.where(m > 0, q, m)
    u = x * f4(2 * pi / .085); r = .004 * np.maximum(np.sin(u + 2.2 * np.sin((z - .645) * 60)), 0) * smooth(.022, .012, np.abs(z - .640)) + .004 * np.exp(-((np.abs(z - .640) - .032) / .005) ** 2); r = r * (oy > -.01)
    edge = f4(.592) + f4(.008) * np.sin(x * 9) - f4(.020) * smooth(-.60, -.86, x); c = np.maximum(np.maximum(e - f4(.022) - r.astype(f4), f4(-.012) - m), np.maximum(edge - z, np.maximum(x - f4(.088) - f4(.012) * np.sin(y * 14), y - f4(.10)))); F.d = np.minimum(F.d, c).astype(f4)
def kit(F, b, W):
    """Drawing in the head at rest: metres from the point between the eyes, x to her left, y back, z up."""
    o = W(b.to('head', b.eye)); M = np.stack([W(b.to('head', b.eye + e)) - o for e in np.eye(3)], 1); s = np.linalg.norm(M[:, 0]); R = b.rot_of('head'); H = lambda q: o + np.asarray(q, float) @ M.T
    return o, s, H, lambda c, r, k=.012, **kw: F.add(ell(H(c), A(*r) * s, R), k * s, **kw), lambda q, w, k=.008, **kw: F.add(tube([H(p) for p in q], np.asarray(w) * s, None, None, 5), k * s, **kw)
def face(F, b, W):
    """Young, oval, friendly: full cheeks, small straight nose, large calm eyes that look a little down, closed lips with their corners up."""
    o, s, H, E, T = kit(F, b, W); fy = np.linspace(-.075, .07, 150); sk = lambda x, z, o=0.: (x, fy[np.argmax(F.at(np.array([H((x, y, z)) for y in fy])) < 0)] - o, z); zm = -.0700
    E((0, -.066, zm), (.040, .040, .030), .010, sub=True); E((0, .036, .040), (.062, .059, .056), .015); E((0, .005, zm + .002), (.033, .0245, .030), .020); E((0, -.0035, -.0985), (.0190, .0185, .0155), .020); E((0, .020, -.050), (.050, .045, .044), .02)      # brow, lower face, small round chin
    u = np.linspace(-1, 1, 9); e_ = np.array([.3, .7, 1, 1, 1, 1, 1, .7, .3])
    for d in (1, -1):
        E((d * .036, .009, -.034), (.022, .022, .024), .022); E((d * .0325, -.0240, -.0010), (.0235, .0150, .0140), .008, sub=True)      # cheek, hollow of the eye
        arc = lambda y, z0, z1: [(d * .0325 + .0205 * x, y + .0125 * x * x, z0 + z1 * (1 - x * x) + d * .0018 * x) for x in u]
        E((d * .0325, .0040, -.0010), (.0205, .0170, .0160), .002); T(arc(-.0165, .0040, .0072), .0050 * e_, .001); T(arc(-.0140, -.0062, -.0050), .0040 * e_, .003); E((d * .0325 - .0015, -.0150, .0005), (.0058, .0060, .0062), .001, sub=True)      # ball, thick lids, small drilled pupil
        T([sk(d * .011, .0250), sk(d * .024, .0305), sk(d * .040, .0290), sk(d * .054, .0190)], [.0030, .0056, .0052, .0028], .008)      # thin arched brow
    T([(0, -.012, .014), (0, -.0215, -.008), (0, -.0315, -.027), (0, -.0330, -.0345)], [.0054, .0054, .0070, .0076], .008); [E((d * .0092, -.0215, -.0390), (.0056, .0088, .0056), .004) for d in (1, -1)]      # nose
    y0 = sk(0, zm)[1]; x5 = (-.0190, -.014, -.007, 0, .007, .014, .0190); L = lambda z, o, w, k: T([(x, y0 + 24 * x * x + o, z + 11 * x * x) for x in x5], np.array([.35, .8, 1, .92, 1, .8, .35]) * w, k)
    L(zm + .0062, .0014, .0054, .006); L(zm - .0074, .0012, .0066, .006); T([(x, y0 + 24 * x * x - .0060, zm + 12 * x * x) for x in (-.0225, -.015, -.007, 0, .007, .015, .0225)], np.array([.7, 1, 1, 1, 1, 1, .7]) * .0036, .001, sub=True); T([sk(-.010, zm - .0190), sk(0, zm - .0200), sk(.010, zm - .0190)], .0036, .010, sub=True)
def hair(F, b, W):
    """Waves drawn from the middle of the forehead over the temples, two heavy rolls over each ear to the jaw, a high roll and a wide knot on the crown, locks at the neck."""
    o, s, H, E, T = kit(F, b, W)
    E((0, .094, .040), (.080, .092, .080), .010); E((0, .056, .080), (.066, .042, .030), .012); E((0, .118, .118), (.052, .050, .034), .006)      # skull, high roll, knot
    for d in (1, -1):
        T([(d * .002, .000, .068), (d * .028, .000, .061), (d * .056, .014, .044), (d * .080, .040, .014), (d * .088, .056, -.022), (d * .080, .064, -.052)], [.011, .017, .021, .024, .026, .018], .004); T([(d * .020, .060, .092), (d * .066, .064, .070), (d * .092, .092, .028), (d * .096, .102, -.018), (d * .086, .104, -.062)], [.018, .024, .026, .026, .018], .003)
        T([(d * .050, .135, -.030), (d * .048, .142, -.075), (d * .054, .130, -.115), (d * .052, .108, -.140)], [.024, .020, .017, .009], .006)      # locks at the neck
    D_, i, (x, y, z), s = headframe(F, b, W); d = np.abs(x); u = .75 * y + .95 * z * smooth(.030, .075, d) + .30 * d + .006 * np.sin(38 * y + 22 * z) + .004 * np.sin(70 * z + 3); n = locks(u, 10, -.12, .20, 6, 2.2, .22) + .55 * locks(u + .004 * np.sin(60 * y), 27, -.13, .21, 8, 2.2, .2)
    kn = smooth(.100, .108, z) * smooth(.060, .072, y); g = np.arctan2(x, y - .118); q = np.hypot(x, y - .118); u2 = np.sin(3 * g + q * 90) ; h = .0110 * n - .0080; h = h * (1 - kn) + kn * .005 * u2; D_[i] -= (h * s).astype(f4)
SLIM, SMALL = .87, .96      # her head against the body's own
def head(F, M, b, W):
    """Worked out apart, twice as fine, then made narrower."""
    e = W(b.to('head', b.eye)); G = Field(e + A(-.21, -.15, -.24), e + A(.21, .30, .24), max(F.h * .5, .005)); [G.solid(v, f, .003) for v, f in M]; face(G, b, W); Q = G.like(); hair(Q, b, W); G.merge(Q, .002)
    for ax in range(3): G.d[(slice(None),) * ax + ([0, -1],)] = .05
    v, q = done(G).mesh(); rt = b.rot_of('head').T[0]; k = smooth(-.185, -.125, v[:, 2] - e[2])[:, None]; v = v + (e - v) * (1 - SMALL) * k; v = v - np.outer((v - e) @ rt, rt) * (1 - SLIM) * k; F.solid(v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), .004)
def woman(h=.03, lo=(-.90, -.70, .555), hi=(.27, .16, 2.82)):
    F = Field(lo, hi, h); under(F); over(F); flap(F); feet(F); M, b, W = she(); J = lambda n: W(b.head_of(n)); G = F.like(); G.solid(*M[0], .004); [fingers(G, b, W, t) for t in 'RL']; [G.add(ell(J('hand' + t) * .5 + J('middle1' + t) * .5 - unit(b.G['hand' + t] @ A(-1 if t == 'R' else 1, 0, 0)) * .012, .026), .02) for t in 'RL']; x, y, z = XYZ(F); G.d = np.maximum(np.maximum(G.d, f4(1.45) - z), np.maximum(z - f4(2.37), np.minimum(np.minimum(f4(.165) - np.abs(x + f4(.258)), y + f4(.32)), np.minimum(f4(2.33) - z, np.maximum(np.hypot(x + f4(.252), y - f4(BY + .012)) - f4(.075), f4(2.2) - z))))).astype(f4); F.merge(G, .003)
    bodice(F); beads(F); arms(F, J); scarf(F); head(F, M, b, W)
    F.d = np.maximum(F.d, f4(SOLE - .004) - F.ax[2][None, None, :]).astype(f4); carpet(F); F.d = np.maximum(F.d, -(pillar(F) - f4(.002))).astype(f4)
    return done(F)
def woman_head(h=.011): return woman(h, (-.44, -.40, 2.38), (-.06, .10, 2.82))
def woman_hand_r(h=.010): return woman(h, (-.40, -.56, 1.70), (.08, -.24, 2.08))
def woman_hand_l(h=.010): return woman(h, (-.12, -.36, 1.42), (.26, .12, 1.92))
def woman_top(h=.013): return woman(h, (-.70, -.54, 1.62), (.27, .14, 2.45))

# ---- the garland: from the block on the column over the cornice, down across the front and up on photo right
ROPE = [(-.135, .170, 2.980), (-.140, .050, 3.015), (-.115, -.045, 2.940), (-.062, -.065, 2.790), (.020, -.040, 2.680), (.105, -.005, 2.605), (.190, .015, 2.535), (.268, .045, 2.485), (.325, .100, 2.545), (.366, .170, 2.690), (.378, .235, 2.840), (.335, .280, 2.955), (.225, .290, 2.985)]
def garland(h=.02, lo=(-.27, -.18, 2.38), hi=(.48, .40, 3.16)):
    """Thick rope of roses, broad leaves and laurel; blunt lumps, nothing thin."""
    sys.path.append(str(P_ / 'writers')); from rosa import bloom
    F = Field(lo, hi, h); p = spline(np.array(ROPE), 12); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda t: A(*[np.interp(t, l, p[:, k]) for k in range(3)]); L = l[-1]; g = np.random.default_rng(11); F.add(tube(ROPE, [.034] + [.046] * 11 + [.034]), .01); mid = A(CX, CY, 0)
    def side(t, a):      # the direction at angle a round the rope, 0 = away from the column
        c, d = at(t), unit(at(min(t + .02, L)) - at(max(t - .02, 0))); o = (c - mid) * (1, 1, 0) + A(0, 0, .02 if t < .2 * L or t > .85 * L else -.02); o = unit(o - d * (o @ d)); return c, d, o * np.cos(a) + np.cross(d, o) * np.sin(a)
    for i in range(52):      # leaves, pointing down the rope and outwards, all round
        t = L * (i + .5) / 52; a = i * 2.4; a = (a + pi) % (2 * pi) - pi
        if abs(a) > 2.3: continue
        c, d, o = side(t, a); d = d * (1 if t < .55 * L else -1); q = c + o * .040; m = q + d * .034 + o * .020; e = q + d * .068 + o * g.uniform(.020, .052); F.add(tube([q, m, e], [.024, .036, .013], [.015, .015, .012], o, 4), .004); F.add(tube([q + o * .014, m + o * .015, e + o * .008], .0045, None, None, 3), .003, sub=True)
    for i in range(20): t = L * (i + .6) / 20; c, d, o = side(t, (-.75, .55, .05)[i % 3] + g.uniform(-.2, .2)); bloom(F, c + o * .038, g.uniform(.050, .062), o, 50 + i)
    F.d = np.maximum(F.d, -(pillar(F) - f4(.002))).astype(f4); return done(F)
if __name__ == '__main__':
    M, b, W = she(); [print('hand', t, np.mean([W(b.to(n + '2' + t, b.bones[n + '2' + t][1])) for n in ('index', 'middle', 'ring', 'little')], 0).round(3)) for t in 'RL']; [print(n, np.round(W(b.head_of(n)), 3)) for n in ('upperR', 'foreR', 'handR', 'upperL', 'foreL', 'handL', 'neck', 'head', 'footR', 'footL')]; print('chin', W(b.to('head', b.land()['chin'])), 'eye', W(b.to('head', b.eye)), 'z', M[0][0].min(0), M[0][0].max(0))
