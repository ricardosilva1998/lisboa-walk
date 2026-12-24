# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monument to Rosa Araújo: woman(h) = the city of Lisbon in marble, stone(h) = step, plinth and block, bust(h) = bronze; each a Field, h = cell in metres. Frame: model.py; read by eye from photo 210, the only one, with the camera moved .05 to the right (cache/rosa_look.py).
In the original her upper body is bare; here she wears a long, loose, opaque robe closed at the neck with a mantle over it. Sides, back and both faces are invented. Alone, for looking in cells of .010 to .014: head(h), hand(h), waist(h)."""
import importlib.util, pathlib, sys, types
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca', 'arch_men') if str(P_ / k) not in sys.path]
from group import *      # posed bodies, march, cloth, column, garb, headframe, locks, visage, done ...
from marques import mantle
pi, D, Y = np.pi, np.pi / 180, A(0, 1, 0)
STEP, PLINTH, OUTER, SLAB, CAP = .30, .56, 3.00, 3.13, 3.23      # upper faces: step, plinth she stands on, wide block behind, slab with the inscription, course under the bust
FACE_Y = -.38      # front face of the slab
deg = lambda pts: [(a * D, z) for a, z in pts]
fold = lambda pts, H, w: (deg(pts), H, w)

# ---- stone: (half width at foot, at top, front, back, bottom, top)
BLOCKS = [(.75, .75, -.75, .75, -.30, STEP), (.47, .47, -.735, -.30, .20, PLINTH), (.535, .50, -.28, .40, .20, OUTER), (.445, .425, FACE_Y, .32, .20, SLAB), (.385, .385, FACE_Y + .035, .285, 3.0, CAP)]
def block(F, b, grow=0.):
    """Distance to one block with faintly worn edges."""
    w0, w1, y0, y1, z0, z1 = b; X_, Y_, Z_ = F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, :]; t = np.clip((Z_ - f4(z0)) / f4(z1 - z0), 0, 1); e = f4(.008)
    q = [np.abs(X_) - (f4(w0) + f4(w1 - w0) * t) + e, np.maximum(f4(y0) - Y_, Y_ - f4(y1)) + e, np.maximum(f4(z0) - Z_, Z_ - f4(z1)) + e]; return np.sqrt(sum(np.maximum(i, 0) ** 2 for i in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - e - f4(grow)
def stone(h=.03):
    F = Field((-.80, -.80, -.34), (.80, .80, 3.25), h); F.d[:] = .3
    for b in BLOCKS: F.d = np.minimum(F.d, block(F, b)).astype(f4)
    return done(F)

# ---- the woman
S = 1.17; WR, WL = A(-.425, -.475, 2.97), A(.19, -.880, 1.525)      # her wrists
def she():
    a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)), ((0, -1, 0), (.09, 0, 1)), ((.0, -1, .05), (.17, .04, 1)), ((-.35, -1, .15), (.05, -.06, 1)), ((-.86, -.40, .30), (.36, .02, .92)))]
    do = lambda wr, wl: person('female', S, (.0, -.545, PLINTH + .845 * S), *a, {-1: dict(wrist=wr, pole=(-1, -.5, .0), hand=unit((-.12, .03, 1)), palm=(.25, 1, 0), curl=[(.0, .14, .10), (.02, .18, .12), (.05, .22, .15), (.08, .30, .2)], thumb=(.5, .4), girdle=.08),
        1: dict(wrist=wl, pole=(1, -.05, -.25), hand=unit((-1, -.06, .06)), palm=(-.06, 1, .20), curl=[(.02, .25, .15), (.10, .32, .2), (.16, .38, .2), (.20, .45, .25)], spread=.07, thumb=(.4, .3), girdle=.0)},
        {-1: (A(-.12, -.50, PLINTH + .09), A(-.05, -1, .05), A(-.2, -1, -.1)), 1: (A(.13, -.52, PLINTH + .09), A(.1, -1, .1), A(.25, -1, -.1))}, {**SOFT, 'big': .95}, (('hand', 1.22), ('foreR', 1.30), ('fore2R', 1.30), ('upper', 1.2), ('foreL', 1.15), ('fore2L', 1.15), ('neck', 1.12)), 1.12, stretch)
    r, l = WR, WL
    for _ in range(4): b, W = do(r, l)[1:]; r, l = r + WR - W(b.head_of('handR')), l + WL - W(b.head_of('handL'))      # lengthened limbs miss their target at first
    return do(r, l)
def stretch(b):
    b.soften(.9); b.long.update(upperR=1.38, upper2R=1.38, foreR=1.75, fore2R=1.75, handR=1.1, upperL=1.42, upper2L=1.42, foreL=1.18, fore2L=1.18, neck=1.4)
ROBE = [(2.135, .085, -.520, .085, .082, .09), (2.105, .085, -.525, .115, .10, .10), (2.05, .080, -.535, .185, .130, .14), (1.97, .060, -.545, .235, .170, .16), (1.85, .040, -.545, .255, .185, .17), (1.70, .02, -.545, .262, .182, .17), (1.58, .01, -.545, .255, .175, .17), (1.50, .0, -.545, .240, .165, .17)]
SKIRT = [(1.62, .01, -.545, .235, .175, .17), (1.50, .0, -.545, .265, .190, .17), (1.30, -.01, -.545, .300, .200, .17), (1.00, -.02, -.545, .325, .190, .17), (.75, -.01, -.545, .350, .185, .17), (.55, .0, -.545, .385, .185, .17)]
def robe(F):
    """Closed at the neck; loose over the chest, drawn together under the left hand; from there the folds of the skirt fan out."""
    mantle(F, ROBE, deg([(-180, 1.52), (180, 1.52)]), [fold(((-18, 2.12), (-16, 1.85), (2, 1.5)), .050, .050), fold(((-48, 2.10), (-40, 1.8), (-14, 1.5)), .055, .065), fold(((-80, 2.02), (-66, 1.75), (-34, 1.5)), .045, .070), fold(((12, 2.12), (13, 1.85), (14, 1.5)), .040, -.045), fold(((-108, 1.95), (-100, 1.75), (-70, 1.5)), .040, .070)], .6, .02)
    mantle(F, SKIRT, deg([(-180, PLINTH - .01), (180, PLINTH - .01)]), [fold(((10, 1.55), (-12, 1.25), (-20, .9), (-19, .4)), .070, .060), fold(((4, 1.55), (-34, 1.28), (-52, .9), (-54, .4)), .070, .085), fold(((16, 1.55), (13, 1.2), (11, .9), (14, .4)), .045, .045), fold(((22, 1.55), (30, 1.2), (33, .9), (32, .4)), .075, .075), fold(((-20, 1.42), (-66, 1.25), (-84, .9), (-86, .4)), .050, .080), fold(((30, 1.5), (52, 1.2), (60, .9), (62, .4)), .055, .080), fold(((0, .95), (-3, .7), (-2, .4)), .030, .045)], .6, .02)
def sleeves(F, J):
    F.add(tube([J('upperR') + (J('foreR') - J('upperR')) * .35, J('upperR') - Z * .02, (-.145, -.545, 1.95), (-.160, -.545, 1.78)], [.085, .115, .085, .05], [.09, .115, .115, .08], Y, 6), .07)      # one cloth from the arm down to the ribs
    s, e, w = J('upperR'), J('foreR'), J('handR'); garb(F, [s - Z * .20 + A(.06, 0, 0), s + (e - s) * .3, s + (e - s) * .65, e], [(.10, .10), (.100, .105), (.092, .095), (.100, .105)], ((.1, -.6, .6, .5, .030, .05), (.3, .8, .9, 1.6, .03, .05), (.2, 2.4, .8, 3.0, .03, .05)), -Y, .02, False, k=.03)
    s, e, w = J('upperL'), J('foreL'), J('handL'); garb(F, [s, (s + e) / 2, e, e + (w - e) * .62], [(.12, .12), (.115, .12), (.10, .11), (.095, .11)], ((.3, .4, .7, 1.4, .03, .05),), -Y, .02, k=.03)
CAPE = [(2.13, .10, -.52, .10, .09, .10, 22, 200), (2.07, .12, -.53, .20, .14, .13, 12, 200), (1.96, .13, -.545, .285, .19, .16, 2, 200), (1.80, .13, -.545, .33, .215, .17, -12, 200), (1.60, .145, -.545, .355, .215, .17, -30, 200), (1.40, .165, -.545, .34, .22, .17, -30, 200)]
def shawl(F):
    G = F.like(); mantle(G, [(*q[:6], q[6] * D, min(q[7], 179.9) * D) for q in CAPE], deg([(-180, 1.5), (-40, 1.50), (30, 1.48), (50, 1.45), (80, 1.38), (120, 1.4), (180, 1.4)]), [fold(((26, 2.10), (14, 1.90), (-8, 1.4)), .050, .055), fold(((40, 2.08), (38, 1.85), (24, 1.4)), .050, .060), fold(((52, 2.17), (70, 1.95), (82, 1.4)), .045, .060), fold(((78, 2.17), (98, 1.95), (112, 1.4)), .045, .065)], .6, .01); F.merge(G, .012)
    T = lambda *a, k=.03, **kw: F.add(tube(*a), k, **kw); T([(-.385, -.40, 1.56), (-.375, -.53, 1.41), (-.30, -.70, 1.34), (-.175, -.745, 1.385), (.0, -.715, 1.44), (.10, -.68, 1.46)], [.10, .11, .11, .09, .065, .045], [.030, .035, .040, .040, .035, .035], (.4, -1, 0)); T([(.35, -.68, 1.56), (.375, -.655, 1.30), (.385, -.64, 1.0), (.39, -.62, .80)], [.10, .125, .10, .075], [.09, .085, .07, .06], Y); T([(.41, -.50, 1.56), (.425, -.50, 1.2), (.425, -.50, .80)], [.12, .12, .11], [.075, .075, .06], X)      # what the thin cloth lies on, so that nothing gapes
    # the long end: a wide turned-over band from behind her right hip across the lap up to her left hand
    band = [((-.30, -.40, 1.72), (-.38, -.42, 1.66), (-.43, -.41, 1.54), (-.40, -.39, 1.42)), ((-.31, -.52, 1.58), (-.40, -.55, 1.53), (-.45, -.55, 1.40), (-.41, -.52, 1.27)), ((-.26, -.68, 1.475), (-.335, -.74, 1.44), (-.365, -.75, 1.32), (-.32, -.69, 1.19)), ((-.15, -.715, 1.50), (-.195, -.765, 1.47), (-.215, -.775, 1.365), (-.19, -.735, 1.26)), ((-.02, -.71, 1.525), (-.04, -.745, 1.50), (-.045, -.755, 1.42), (-.03, -.73, 1.35)), ((.12, -.70, 1.52), (.12, -.73, 1.50), (.12, -.74, 1.44), (.12, -.72, 1.39))]
    cloth(F, band, .017, lines=[(.12, .16, .034, .045, -.4), (.42, .44, .038, .050, -.4), (.78, .74, .036, .052, -.4)], n=10, k=.012, crush=.010, creases=10, seed=4)
    # gathered under the hand, a short end of cloth
    cloth(F, [((-.10, -.77, 1.46), (-.05, -.79, 1.47), (.0, -.79, 1.47), (.05, -.77, 1.46)), ((-.13, -.77, 1.38), (-.07, -.80, 1.38), (.0, -.80, 1.38), (.05, -.76, 1.39)), ((-.12, -.75, 1.30), (-.05, -.79, 1.24), (.02, -.78, 1.27), (.07, -.74, 1.32))], .015, lines=[(.3, .22, .030, .05, -.1), (.68, .72, .030, .05, -.1)], n=8, k=.01)
    # over the left forearm: a deep loop outside, then long folds beside the skirt almost to her feet
    fall = [((.20, -.62, 1.52), (.31, -.60, 1.53), (.42, -.55, 1.55), (.47, -.40, 1.57)), ((.22, -.82, 1.575), (.33, -.80, 1.60), (.46, -.71, 1.63), (.52, -.46, 1.64)), ((.24, -.84, 1.42), (.35, -.83, 1.42), (.50, -.73, 1.43), (.54, -.45, 1.44)), ((.25, -.77, 1.15), (.36, -.77, 1.13), (.48, -.68, 1.13), (.51, -.42, 1.15)), ((.27, -.75, .92), (.37, -.745, .86), (.47, -.65, .82), (.49, -.41, .80)), ((.29, -.74, .82), (.38, -.735, .73), (.47, -.63, .66), (.485, -.41, .62))]
    cloth(F, fall, .018, lines=[(.10, .07, .045, .045, .0), (.34, .27, .062, .055, .0), (.62, .53, .066, .060, .0), (.88, .82, .055, .055, .0)], n=9, k=.012, crush=.006, creases=8, seed=2)
def headbase(b, W):
    o = W(b.to('head', b.eye)); M = np.stack([W(b.to('head', b.eye + e)) - o for e in np.eye(3)], 1); return o, M, np.linalg.norm(M[:, 0])
def crown(F, b, W):
    """A ring of wall with small round towers, flared at the top, tilted with the head."""
    o, M, s = headbase(b, W); Mi = np.linalg.inv(M); c = o + M @ A(0, .085, .10); n = 8
    def fn(X_, Y_, Z_):
        q = [X_ - f4(o[0]), Y_ - f4(o[1]), Z_ - f4(o[2])]; x, y, z = (sum(i * f4(j) for i, j in zip(q, m)) for m in Mi); y = y - f4(.088); z = z + f4(.24) * y + f4(.012); t = np.clip((z - f4(.040)) / f4(.10), 0, 1); rx, ry = .088 + .014 * t, .106 + .014 * t
        r = np.sqrt((x / rx) ** 2 + (y / ry) ** 2); a = np.arctan2(x, -y); d = np.maximum((r - 1) * .09, np.maximum(.035 - z, z - .116)); d = np.maximum(d, -np.maximum((r - .74) * .09, .098 - z))      # wall, a shallow hollow on top
        for z0, w in ((.046, .0090), (.066, .0060)): d = np.minimum(d, np.hypot((r - 1) * .095, z - z0) - w)      # twisted band
        for i in range(n):
            g = 2 * pi * (i + .5) / n; l = 1 + .16 * (t - .3); w = np.hypot(x - .094 * np.sin(g) * l, y + .112 * np.cos(g) * l); d = np.minimum(d, np.maximum(w - (.0215 + .0060 * smooth(.118, .125, z)), np.maximum(.066 - z, z - .141)) * .9)
        return d * f4(s * .9)
    F.add((c - .26, c + .26, fn), .004)
def hair(F, b, W):
    """Waves from the forehead back over the ears to a heavy knot of curls in the neck."""
    o, M, s = headbase(b, W); H = lambda q: o + np.asarray(q, float) @ M.T; R = b.rot_of('head'); F.add(ell(H((0, .090, .030)), A(.077, .093, .083) * s, R), .012 * s)
    for d in (1, -1):
        for z0, x1, z1, w in ((.050, .083, .034, .0165), (.034, .089, .012, .0165), (.016, .090, -.010, .0155), (.000, .086, -.030, .0140)):
            q = np.array([(d * .050, .020 - .2 * z0, z0 + .016), (d * .070, .036, z0 + .006), (d * x1, .064, z1 + .012), (d * x1, .094, z1 - .004), (d * (x1 - .012), .126, z1 - .018), (d * .040, .158, z1 * .5 - .038)]); q[:, 2] += .005 * np.sin(np.arange(6) * 2.1 + z0 * 60); F.add(tube([H(p) for p in q], w * s * A(.55, .9, 1, 1, .95, .6), .012 * s, R @ A(d, 0, .1), 5), .003)
    k = A(0, .176, -.052); F.add(ell(H(k), A(.046, .040, .042) * s, R), .012); g = np.random.default_rng(3)
    for i in range(26):
        z = 1 - 2 * (i + .5) / 26; a = i * 2.4; u = A(np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z)
        if u[1] > -.55: F.add(ell(H(k + u * A(.044, .038, .040)), g.uniform(.0150, .0200) * s), .002)
    for d in (1, -1):      # loose curls below the ear
        for p, r in (((d * .062, .092, -.052), .019), ((d * .058, .112, -.074), .020), ((d * .046, .130, -.094), .018), ((d * .040, .150, -.078), .020)): F.add(ell(H(p), r * s), .003)
ROSES = [((.165, -.865, 1.735), .070, (-.4, -1, .2)), ((.30, -.900, 1.615), .085, (.0, -1, .0)), ((.335, -.850, 1.765), .070, (.1, -1, .5)), ((.245, -.820, 1.845), .058, (-.2, -.9, .7)), ((.425, -.760, 1.875), .068, (.3, -.8, .6)), ((.465, -.780, 1.715), .072, (.7, -.9, .1)), ((.085, -.850, 1.700), .040, (-.8, -.7, .1)), ((.515, -.640, 1.82), .060, (1, -.3, .4))]
TOPR = [((-.265, -.425, 3.165), .068, (.5, -1, .3)), ((-.250, -.415, 3.040), .052, (.4, -1, -.1)), ((-.300, -.375, 3.255), .062, (.1, -.7, 1)), ((-.520, -.425, 3.115), .058, (-1, -.5, .3)), ((-.410, -.385, 3.260), .062, (-.1, -.6, 1)), ((-.500, -.370, 3.205), .054, (-.8, -.2, .8)), ((-.345, -.420, 3.215), .048, (.1, -1, .7))]
LEAVES = [((.21, -.83, 1.63), (.12, -.90, 1.575)), ((.22, -.84, 1.80), (.19, -.90, 1.90)), ((.37, -.83, 1.68), (.42, -.90, 1.63)), ((.36, -.80, 1.84), (.36, -.86, 1.94)), ((.40, -.82, 1.62), (.49, -.83, 1.555)), ((.24, -.86, 1.70), (.22, -.93, 1.66)), ((.49, -.72, 1.76), (.57, -.72, 1.70)), ((.48, -.70, 1.88), (.54, -.68, 1.96)), ((.39, -.83, 1.80), (.42, -.89, 1.77)), ((-.27, -.42, 3.12), (-.32, -.47, 3.06)), ((-.24, -.42, 3.03), (-.26, -.44, 2.94))]
def bloom(F, c, r, n, seed):
    """A carved rose: a shallow dome cut by a spiral, every turn a petal whose lip overhangs the next; five blunt outer petals and two pointed leaves."""
    g = np.random.default_rng(seed); n = unit(n); a = unit(np.cross(n, (.3, .2, .9))); b = np.cross(n, a); c = A(*c); R = np.stack([a, b, n], 1); f0 = g.uniform(0, 6.28); turns = 1.7 if r > .05 else 1.2
    def disp(X_, Y_, Z_, _):
        q = [X_ - f4(c[0]), Y_ - f4(c[1]), Z_ - f4(c[2])]; u, v, w = (sum(i * f4(j) for i, j in zip(q, m)) for m in (a, b, n)); p = np.arctan2(v, u) + f0; e = np.hypot(u, v) / r; t = e * turns - p / (2 * pi); t = t - np.floor(t); up = smooth(-.25 * r, .15 * r, w)
        return -up * .34 * r * (t * smooth(1.0, .74, t) - .30) - (1 - up) * .10 * r * np.cos(5 * p) + .22 * r * np.exp(-(e / .16) ** 2) * up
    F.add(ell(c, A(1, 1, .72) * r, R), .004, disp=disp)
    for t in f0 + A(.6, 2.9) + g.uniform(-.5, .5, 2): o = a * np.cos(t) + b * np.sin(t); p = [c + o * r * .8 - n * r * .30, c + o * r * 1.35 - n * r * .10, c + o * r * 1.95 - n * r * .28]; F.add(tube(p, r * A(.30, .46, .10), .012, n + o * .2, 4), .004); F.add(tube([q + n * .013 for q in p], .005, None, None, 3), .004, sub=True)
def roses(F):
    F.add(ell((.32, -.74, 1.70), (.18, .10, .13)), .03); F.add(ell((-.28, -.41, 3.15), (.06, .030, .09)), .03); F.add(ell((-.37, -.40, 3.17), (.12, .035, .06)), .03)
    for i, (c, r, n) in enumerate(ROSES + TOPR): bloom(F, c, r, n, 20 + i)
    for a, b in LEAVES: a, b = A(*a), A(*b); n = unit(A(0, -1, .5)); m = (a + b) / 2 + n * .012; F.add(tube([a, m, b], [.022, .036, .009], .013, n, 4), .005); F.add(tube([a + n * .014, m + n * .014], .005, None, None, 3), .004, sub=True)
def woman(h=.03, lo=(-.62, -1.00, .52), hi=(.62, -.10, 3.42)):
    F = Field(lo, hi, h); M, b, W = she(); J = lambda n: W(b.head_of(n)); [F.solid(v, f, .006) for v, f in M]; [fingers(F, b, W, t) for t in 'RL']; visage(F, b, W); hair(F, b, W)
    robe(F); sleeves(F, J); shawl(F); roses(F); crown(F, b, W)
    c = A(.085, -.520, 0); q = np.linspace(0, 2 * pi, 21); g = c + np.stack([np.sin(q) * .12, -np.cos(q) * .12, 2.142 - .012 * np.cos(q)], 1); F.add(tube(march(F, g, c + Z * 2.142 - g, .002), .016, .013, None, 3), .010)      # rolled edge round the neck
    B = np.minimum.reduce([block(F, q) for q in BLOCKS[2:]]); F.d = np.maximum(F.d, -(B + f4(.012))).astype(f4); F.d = np.maximum(F.d, f4(PLINTH - .012) - F.ax[2][None, None, :]); return done(F)
def head(h=.012): return woman(h, (-.25, -.90, 2.0), (.50, -.25, 2.76))
def hand(h=.012): return woman(h, (-.60, -.60, 2.7), (-.12, -.10, 3.40))
def waist(h=.014): return woman(h, (-.55, -1.0, 1.1), (.62, -.35, 2.1))

# ---- the bust: a stout man, his head right on broad shoulders; shirt, waistcoat and lapels are the relief of Eduardo Coelho's bust
def coelho():
    """parts/coelho/bust.py, which wants a model.py of its own."""
    m = types.ModuleType('model'); m.BLOCK, m.MEDAL, m.PAPERS = 0., (0, 0), (0, 0); old = sys.modules.get('model'); path = sys.path[:]; sys.modules['model'] = m
    try: q = importlib.util.spec_from_file_location('coelho_bust', P_ / 'coelho/bust.py'); C = importlib.util.module_from_spec(q); q.loader.exec_module(C)
    finally:
        sys.path[:] = path; sys.modules.pop('model')
        if old: sys.modules['model'] = old
    return C
TORSO = A((3.18, .362, -.275, .170), (3.35, .372, -.280, .200), (3.50, .374, -.270, .225), (3.60, .368, -.246, .236), (3.68, .360, -.212, .234), (3.735, .338, -.182, .224), (3.775, .288, -.162, .210), (3.810, .215, -.146, .196), (3.86, .165, -.124, .184), (3.96, .148, -.105, .172))      # z, half width, front, back
def torso(F0):
    """Coat with lapels, cut straight on the stone."""
    C = coelho(); C.COLLAR = [(9, 9), (9.1, 9), (9, 9.1)]; F = Field((-.46, -.37, 3.18), (.46, .31, 3.95), max(F0.h * .5, .0045)); X_, Y_, Z_ = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)); p = spline(TORSO, 8); g = lambda j: np.interp(Z_, p[:, 0], p[:, j]).astype(f4); rx, y0, y1 = g(1), g(2), g(3); c, ry = (y0 + y1) / 2, (y1 - y0) / 2; m = 2.6
    x, y = X_ / rx, (Y_ - c - f4(.055) * (X_ / f4(.37)) ** 2 * smooth(3.45, 3.68, Z_)) / ry; d = ((np.abs(x) ** m + np.abs(y) ** m) ** f4(1 / m) - 1) * np.minimum(rx, ry); n = np.sqrt(sum(i * i for i in np.gradient(d, F.h))); F.d = np.maximum(np.minimum(d / np.maximum(n, .3), .3), Z_ - f4(3.92)).astype(f4)      # shoulders lie a little back; true distance also where they are flat
    F.d -= (C.dress(X_ / f4(.76), f4(4.40) + (Z_ - f4(3.68)) * f4(1.18)) * smooth(.37, .27, np.abs(X_)) * smooth(-.05, .30, -y)).astype(f4); F.d += (.008 * np.exp(-(X_ / .007) ** 2) * smooth(.3, .8, y) * smooth(3.80, 3.76, Z_)).astype(f4)      # seam of the back
    v, t = C.tri(F); F0.solid(v, t, .004)
SB, EYE = 1.95, A(0, -.165, 4.085)
def him():
    a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)),) * 3 + (((0, -1, 0), (0, -.10, 1)), ((.0, -1, -.17), (0, -.17, 1)))]; f = dict(nose=.85, big=1.06, bridge=.02, jaww=1.16, cheekw=1.08, socket=.002, brow=.003, chin=.001, cheek=.004, low=.003)
    do = lambda hip: person('male', SB, hip, *a, {}, {}, f, (('neck', 1.55),), 1.); M, b, W = do(A(0, 0, 0)); M, b, W = do(EYE - W(b.to('head', b.eye))); long = lambda q: EYE + (np.asarray(q) - EYE) * A(1, 1, 1.10); return [(long(v), f) for v, f in M], b, lambda q: long(W(q))      # a long face
def face(F, b, W):
    """A stout man of about 60: broad jaw, full cheeks, eyes with heavy lids, thick moustache that hides the upper lip, a fold under the chin; short hair combed back from a receding brow."""
    o, M, s = headbase(b, W); R = b.rot_of('head'); H = lambda q: o + np.asarray(q, float) @ M.T; E = lambda c, r, k=.012, **kw: F.add(ell(H(c), A(*r) * s, R), k * s, **kw); T = lambda q, w, k=.006, **kw: F.add(tube([H(p) for p in q], np.asarray(w) * s, None, None, 5), k * s, **kw); u = np.linspace(-1, 1, 9); e_ = np.array([.3, .7, 1, 1, 1, 1, 1, .7, .3])
    fy = np.linspace(-.075, .07, 150); sk = lambda x, z, o=0.: (x, fy[np.argmax(F.at(np.array([H((x, y, z)) for y in fy])) < 0)] - o, z)
    E((0, .078, .036), (.080, .098, .088), .03); E((0, .040, -.112), (.066, .058, .034), .025); E((0, -.013, -.105), (.030, .024, .017), .015); [E((d * .068, .088, .048), (.020, .052, .034), .03) for d in (1, -1)]      # skull, double chin, chin, full hair at the sides
    for d in (1, -1):
        E((d * .047, .020, -.062), (.033, .044, .042), .03); E((d * .040, .006, -.026), (.020, .018, .014), .02); E((d * .0325, -.0205, .0010), (.0240, .0150, .0175), .008, sub=True)
        arc = lambda y, z0, z1: [(d * .0325 + .0205 * x, y + .0125 * x * x, z0 + z1 * (1 - x * x) - d * .0015 * x) for x in u]; E((d * .0325, -.0010, -.0005), (.0225, .0185, .0180), .002); T(arc(-.0225, .0022, .0090), .0056 * e_, .002); T(arc(-.0175, -.0072, -.0080), .0042 * e_, .002); E((d * .0325, -.0200, -.0010), (.0066, .0056, .0070), .001, sub=True)      # ball, lids, pupil
        T([(d * .009, -.0150, .0195), (d * .024, -.0185, .0255), (d * .043, -.0095, .0235), (d * .058, .007, .0110)], [.0055, .0082, .0072, .0034], .007); E((d * .0125, -.0255, -.0445), (.0082, .0108, .0074), .005); T([sk(d * .0200, -.040), sk(d * .0310, -.053), sk(d * .0400, -.070)], [.0022, .0044, .0024], .012, sub=True); T([sk(d * .020, -.0185), sk(d * .034, -.0225), sk(d * .047, -.0165)], [.0014, .0026, .0014], .008, sub=True)      # brow, wing of the nose, furrow, bag under the eye
    T([(0, -.013, .012), (0, -.025, -.010), (0, -.0375, -.032), (0, -.0380, -.040)], [.0062, .0070, .0098, .0100], .010); E((0, -.0290, -.0850), (.0200, .0100, .0068), .003); E((0, -.0400, -.0960), (.022, .0125, .0045), .004, sub=True)
    for d in (1, -1):      # moustache, combed to both sides
        T([(d * .003, -.0310, -.0570), (d * .017, -.0345, -.0620), (d * .033, -.0250, -.0690), (d * .047, -.0090, -.0745), (d * .057, .0040, -.0735)], [.0090, .0135, .0135, .0095, .0035], .004); T([(d * .002, -.0310, -.0640), (d * .015, -.0330, -.0705), (d * .030, -.0230, -.0775), (d * .040, -.0110, -.0815)], [.0070, .0085, .0075, .0025], .003)
        for z, w in ((.0065, .0024), (-.0030, .0032)): T([(d * .006, -.0425, -.0590 + z), (d * .018, -.0475, -.0645 + z), (d * .034, -.0375, -.0715 + z), (d * .048, -.0185, -.0755 + z * .6)], [w * .7, w, w, w * .6], .003, sub=True)
    D_, i, (x, y, z), s = headframe(F, b, W); line = np.interp(z, [-.055, -.030, .010, .023, .041, .058, .070, .084, .100], [.120, .110, .108, .062, .056, .046, .032, .014, .004]) - .010 * smooth(.020, .0, np.abs(x)) * (z > .06)
    on = np.maximum(smooth(-.002, .012, y - line) * smooth(-.080, -.055, z), smooth(.036, .050, y) * smooth(.068, .056, y) * smooth(-.030, -.016, z) * smooth(.036, .024, z)); a = np.arctan2(x, z - .015); n = locks(a + .12 * np.sin(24 * y + 2 * a), 19, -2.6, 2.6, 9, 2.4, .20) * (.75 + .25 * np.sin(46 * y + 3 * np.sin(4 * a))); D_[i] -= (on * (.0075 + .0085 * n) * s).astype(f4)
def collar(F):
    """Low standing shirt collar, close under the jaw, a small knotted cravat, the collar of the coat lying on the shoulders."""
    q = np.linspace(0, 2 * pi, 25); c = A(0, .045, 0); T = lambda *a, k=.008, **kw: F.add(tube(*a), k, **kw)
    ring = lambda z: march(F, c + np.stack([np.sin(q) * .34, -np.cos(q) * .34, z - .02 * np.cos(q) - .10 * np.maximum(np.cos(q), 0) ** 2], 1), np.stack([-np.sin(q), np.cos(q), 0 * q], 1), .006); g = ring(3.855); T(g, .022, .013, g - g.mean(0), 2)
    a = np.minimum(q, 2 * pi - q); o = np.stack([np.sin(q), -np.cos(q), 0 * q], 1); at = lambda v: np.interp(a, [.6, 1., pi / 2, pi], v)[:, None]; P = g + o * at([.030, .034, .036, .010]) - Z * at([.115, .070, .045, .052]); T(P[3:-3], .044, .013, (o * .8 + Z * .6)[3:-3], 2, k=.006)
    f = march(F, [(0, -.45, 3.680)], Y, .004)[0]; T([f + A(0, .01, -.01), f + A(-.008, .004, -.060), f + A(-.004, .010, -.125)], [.022, .036, .026], [.016, .016, .012], -Y); [T([f, f + A(d * .042, .002, .008), f + A(d * .084, .020, .000)], [.016, .028, .016], .015, A(d * .3, -1, .1)) for d in (1, -1)]; F.add(ell(f - Y * .006, (.022, .018, .023)), .004)
def bust(h=.03):
    G = Field((-.46, -.37, CAP - .10), (.46, .34, 4.46), h); torso(G); Q = G.like(); M, b, W = him(); Q.solid(*M[0], .004); x, y, z = G.ax[0][:, None, None], G.ax[1][None, :, None], G.ax[2][None, None, :]
    face(Q, b, W); Q.d = np.maximum(Q.d, np.maximum(f4(3.55) - z, np.hypot(x, y - f4(.045)) - f4(.172) - f4(2.) * np.maximum(z - f4(3.70) - f4(.35) * (y - f4(.045)), 0))); G.merge(Q, .012); collar(G); G.d = np.maximum(G.d, f4(CAP - .006) - z).astype(f4); return done(G)      # stands 6 mm in the stone
if __name__ == '__main__':
    M, b, W = she(); [print(n, np.round(W(b.head_of(n)), 2)) for n in ('upperR', 'foreR', 'handR', 'upperL', 'foreL', 'handL', 'neck', 'head')]; print('chin', W(b.to('head', b.land()['chin'])), 'eye', W(b.to('head', b.eye)))
