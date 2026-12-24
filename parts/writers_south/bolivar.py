# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Simón Bolívar, bronze, on a dark smooth plinth with a rounded natural ground: bolivar(h) -> Field, h = cell in metres. Frame of model.py: he looks to -y, x = right in the photo = his left. Read by eye from photos 298, 269, 199; the face is invented, back and right side too (no photo).
Alone, for looking in cells of .010 to .014: head(h), hand_r(h), hand_l(h)."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'arch_men', 'eca', 'writers') if str(P_ / k) not in sys.path]
from castilho import *      # posed bodies, march, cloth, mantle, limb, headframe, locks, fingers, tools, done ...
D = DEG; BASE, TOP = 2.0, 2.365      # top of the stone, his soles
LO, HI = (-.60, -.52, 1.98), (.56, .47, 5.02)
deg = lambda pts: [(a * D, z) for a, z in pts]
fold = lambda pts, H, w: (deg(pts), H, w)
rad = lambda prof: [(*q[:6], q[6] * D, q[7] * D) for q in prof]
S, BIG, HIP = 1.40, 1.20, A(-.02, .02, 3.635)
SPOT = (A(-.245, -.36, 3.93), A(.415, -.10, 3.62))      # middles of his right and left hand
FINE = [((.040, -.155, 4.650), .130, 1700), ((.0, .02, 4.72), .245, 1600), ((.05, -.16, 4.20), .25, 1500), ((-.245, -.36, 3.93), .12, 700), ((.430, -.09, 3.55), .130, 820), ((.395, -.088, 3.30), .135, 360), ((.374, -.101, 3.02), .175, 260), ((.336, -.113, 2.72), .160, 130)]      # for the thinning: middle, radius, triangles
SWORD = [(.402, -.052, 3.61), (.401, -.074, 3.455), (.398, -.086, 3.30), (.385, -.098, 3.06), (.356, -.109, 2.80), (.316, -.117, 2.55), (.270, -.12, 2.335)]      # pommel, guard, then the scabbard down to its point in the ground

def him():
    a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)), ((0, -1, 0), (0, 0, 1)), ((0, -1, 0), (.0, .02, 1)), ((.15, -1, 0), (.0, -.05, 1)), ((.24, -1, .07), (.0, .06, 1)))]
    def edit(b): b.long.update(foreR=1.0, fore2R=1.0)
    do = lambda hip: person('male', S, hip, *a, {-1: dict(wrist=(-.345, -.325, 3.945), pole=(-.9, .5, -.8), hand=unit((1, -.14, -.12)), palm=(.10, 1, .05), curl=[(.14, .34, .4), (.17, .38, .4), (.20, .42, .4), (.24, .46, .4)], spread=.11, thumb=(.7, .5), girdle=.1),
        1: dict(wrist=(.408, -.065, 3.735), pole=(.5, 1, -.1), hand=unit((.05, -.22, -1)), palm=(-.35, 1, -.2), curl=[(.05, .28, .2), (.10, .32, .22), (.14, .36, .24), (.18, .40, .26)], spread=.13, thumb=(.6, .3), girdle=.1)}, {}, dict(nose=.95, big=1.05, bridge=.10, jaww=.95, cheekw=.98, chin=.004, bone=.004, hollow=.004, socket=.002, brow=.002), (('hand', 1.12), ('thumb', 1.15), ('index', 1.15), ('middle', 1.15), ('ring', 1.15), ('little', 1.15)), BIG, edit)
    return do(HIP)

def ground(F):
    """Smooth plinth, on it the rounded natural ground."""
    F.add(solid((0, .02, 2.10), (.41, .38, .101), edge=.008), .001); F.add(solid((0, .02, 2.235), (.392, .362, .122), edge=.072), .004)
    [F.add(ell(c, r), .05) for c, r in (((-.22, -.16, 2.32), (.15, .16, .045)), ((.25, .18, 2.32), (.12, .16, .045)), ((.10, -.05, 2.325), (.24, .25, .042)))]

# ---- legs: line, half widths, folds
LEGS = dict(R=([(-.105, .015, 3.66), (-.092, .005, 3.42), (-.100, -.015, 3.13), (-.110, .025, 2.80), (-.110, .030, 2.56), (-.110, .035, 2.42)], [(.118, .130), (.098, .115), (.080, .090), (.090, .098), (.070, .076), (.074, .084)], A(-.12, -1, 0), (-.110, .035)),
            L=([(.120, .0, 3.66), (.140, -.055, 3.42), (.136, -.115, 3.13), (.130, -.075, 2.80), (.119, -.065, 2.56), (.119, -.060, 2.42)], [(.128, .130), (.106, .118), (.086, .092), (.093, .100), (.074, .078), (.076, .086)], A(.26, -1, 0), (.119, -.060)))
LFOLD = dict(R=((.18, 1.4, .30, .1, .016, .05), (.30, 1.6, .40, .3, .014, .05), (.10, -.6, .26, .5, .012, .06), (.40, -1.5, .52, -.2, .012, .05), (.82, -1.4, .87, .3, .016, .035), (.87, 1.4, .92, -.4, .016, .035)),
             L=((.12, -1.4, .24, .2, .018, .05), (.24, -1.6, .34, -.1, .017, .05), (.33, -1.6, .42, -.3, .014, .045), (.14, 1.3, .30, .4, .012, .06), (.82, 1.4, .87, -.3, .016, .035), (.87, -1.4, .92, .4, .016, .035)))
def legs(F):
    T, E = tools(F)
    for t, (line, R, way, (x, y)) in LEGS.items():
        f = unit(way); e = np.cross(Z, f); limb(F, line, R, LFOLD[t], f, .03, 0); B = A(x, y, TOP); P = lambda a, z, s=0.: B + f * a + e * s + Z * z
        T([P(-.045, .075), P(.08, .078), P(.165, .058), P(.225, .042)], [.070, .076, .074, .052], [.080, .082, .058, .038], Z, .025); T([P(-.085, .012), P(.07, .012), P(.165, .012), P(.248, .012)], [.064, .068, .080, .050], .017, Z, .003); T([P(-.080, .03), P(-.03, .03)], .066, .034, Z, .004)
        # upper edge of the boot: high outside in front, low behind; the leather stands a little off the breeches
        d = 1 if t == 'L' else -1; a = np.linspace(-pi, pi, 41); z = 2.955 + .075 * np.cos(a - d * .75) + .020 * np.cos(2 * (a - d * .75)); g = lambda v: np.interp(z, [p[2] for p in line[::-1]], v[::-1]); w = np.outer(np.cos(a), f) + np.outer(np.sin(a), e); T(np.column_stack([g([p[0] for p in line]), g([p[1] for p in line]), z]) + np.outer(np.cos(a) * g([r[1] for r in R]), f) + np.outer(np.sin(a) * g([r[0] for r in R]), e), .014, .012, w, .010, 1)
# ---- trunk
TRUNK = [(4.47, -.01, .02, .11, .10, .11), (4.41, .0, .02, .19, .135, .14), (4.33, .0, .01, .270, .165, .165), (4.18, .0, .0, .245, .195, .175), (4.02, .015, .0, .215, .185, .165), (3.90, .025, .0, .182, .160, .145), (3.83, .025, .0, .190, .158, .15), (3.74, .015, .0, .222, .160, .165), (3.62, .01, .01, .236, .150, .17), (3.55, .01, .01, .21, .12, .15)]
def trunk(F):
    T, E = tools(F); at = mantle(F, TRUNK, None, [fold(((60, 4.10), (40, 3.98), (30, 3.93)), .010, .03), fold(((-60, 4.10), (-40, 3.98), (-30, 3.93)), .010, .03)], .6, .04); on = lambda q, o=0.: np.array([at(front_angle(TRUNK, x, z), z, o) for x, z in q])
    # tails of the coat behind and at his left hip
    mantle(F, rad([(3.90, .025, .0, .192, .17, .158, -95, 62), (3.74, .02, .01, .245, .18, .185, -100, 82), (3.50, .02, .02, .262, .18, .20, -112, 98), (3.10, .02, .03, .262, .18, .21, -125, 112)]), deg([(-180, 3.08), (-90, 3.14), (90, 3.14), (180, 3.08)]), [fold(((120, 3.86), (124, 3.5), (126, 3.0)), .03, .05), fold(((178, 3.86), (180, 3.5), (182, 3.0)), .03, -.04), fold(((150, 3.8), (152, 3.4), (153, 3.0)), .02, .05)], .030, .006)
    return on, at
def uniform(F, on, at):
    """Belt with its buckle, embroidered bands, buttons, neck cord, the great open collar."""
    T, E = tools(F); a = np.linspace(-pi, pi, 61); w = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); T(at(a, 3.872 + 0 * a, .004), .046, .017, w, .003, 1); [T(at(a, 3.872 + q + 0 * a, .018), .0095, k=.003, m=1) for q in (.042, -.042)]
    c = on([(.040, 3.872)], .022)[0]; F.add(solid(c, (.046, .014, .038), edge=.006), .002); E(c - Y * .012, (.022, .012, .022), .002)
    E(on([(0, 4.335)], .006)[0], (.026, .014, .024), .002)
    for d in (1, -1):      # laurel along the round front edge: big leaves in pairs, thick enough to survive the thinning
        q = spline(np.array([(d * .045, 4.330), (d * .095, 4.312), (d * .128, 4.245), (d * .125, 4.14), (d * .098 + .01, 4.02), (d * .080 + .02, 3.935)]), 12); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at_ = lambda t: np.array([np.interp(t, l, q[:, k]) for k in (0, 1)]); T(on(q[::4], .0), .009, .010, -Y, .004, 1)
        for t in np.arange(.045, l[-1], .046):
            v = unit(at_(t - .01) - at_(t)); n = A(-v[1], v[0]); [T(on([at_(t), at_(t) + v * .020 + n * e * .017, at_(t) + v * .042 + n * e * .026, at_(t) + v * .054 + n * e * .028], .004), [.007, .0135, .010, .003], .012, -Y, .002, 3) for e in (1, -1)]
        [E(p, (.0165, .010, .0165), .001) for p in on([(d * x + .008, z) for x, z in ((.178, 4.25), (.180, 4.16), (.172, 4.07), (.158, 3.985))], -.002)]
def collar(F):
    """Slim neck, low thin collar open in a wide V, clear of neck, jaw and hair, its two tips turned outwards; twisted cord at its foot."""
    T, E = tools(F); b = np.linspace(0, 2 * pi, 31); cord = march(F, np.stack([.172 * np.sin(b) - .005, .010 - .160 * np.cos(b), 4.60 + 0 * b], 1), -Z, .008); n = 27
    def ring(a0, r, z, y, out=0.): a = np.linspace(a0, 360 - a0, n) * D; r = r + out * np.interp(np.arange(n), [0, 1, 3, n - 4, n - 2, n - 1], [1, .7, 0, 0, .7, 1]); return np.stack([r * np.sin(a) - .005, y - r * np.cos(a), np.interp(np.abs(a - pi), [0, 1.2, 2.0, 2.5], z) + 0 * a], 1)
    foot = march(F, ring(15, .143, [4.6] * 4, .010), -Z, -.012); T([(0, .012, 4.34), (.0, .008, 4.43), (.008, .004, 4.505)], [.100, .093, .088], k=.02)
    cloth(F, [foot, ring(24, .142, [4.445, 4.44, 4.43, 4.425], .010), ring(31, .142, [4.465, 4.463, 4.468, 4.475], .008), ring(36, .143, [4.478, 4.476, 4.485, 4.515], .006, .022)], .0115, lines=[], n=3, hem=0, edge=0, k=.004); rope(F, cord, .021, .15)
def left_arm(F):
    """Close sleeve, broad cuff, epaulette with its thick fringe."""
    T, E = tools(F); s, e, w = A(.285, .010, 4.28), A(.372, .050, 4.00), A(.408, -.055, 3.755); E(s, (.105, .11, .11), .04); limb(F, [s, (s + e) / 2 + A(.008, .0, 0), e, (e + w) / 2, w], [.096, .094, .088, .080, .070], ((.30, 1.2, .46, -.4, .016, .05), (.44, -1.3, .56, .5, .018, .05), (.52, 1.3, .66, -.2, .014, .05), (.05, -.9, .25, .3, .012, .06)), A(0, -1, 0), .03)
    u = unit(w - e); F.add(cone(w - u * .165, w + u * .008, .084, .080, 1, None, .010), .003); [T(w + u * o + np.outer(np.cos(b_ := np.linspace(0, 2 * pi, 25)), unit(np.cross(u, Y))) * r + np.outer(np.sin(b_), unit(np.cross(u, np.cross(u, Y)))) * r, .010, k=.003, m=1) for o, r in ((-.150, .083), (-.004, .080))]
    c = A(.292, .010, 4.235); X0 = unit(A(1, 0, .75))      # a dome of cords over the shoulder
    def cords(X_, Y_, Z_, _): p = np.arctan2(Y_ - f4(c[1]), (X_ - f4(c[0])) * f4(.8) + f4(.03)); return f4(.0085) * (1 - np.abs(np.sin(p * 15))) * smooth(.02, .06, np.hypot(X_ - f4(c[0] - .06), Y_ - f4(c[1])))
    G, sl = window(F, c - .24, c + .24); G.add(ell(c, (.143, .148, .160)), 1e-4, disp=cords); x, z = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in ((0, G.ax[0]), (2, G.ax[2]))); G.d = np.maximum(G.d, (f4(4.255) - z) - (x - f4(c[0])) * f4(.05)); F.d[sl] = np.minimum(F.d[sl], G.d)
    T([(.13, .01, 4.392), (.21, .01, 4.398), (.29, .01, 4.392)], [.045, .055, .050], .016, Z, .01)
# ---- the cloak: one sheet behind him, one down his right side over the forearm, a short cape on the shoulder
BACK = [(4.42, -.03, .03, .13, .11, .13, -120, 172), (4.34, -.08, .03, .27, .14, .185, -115, 160), (4.20, -.10, .03, .345, .17, .215, -110, 146), (4.00, -.10, .03, .375, .20, .225, -105, 134), (3.60, -.09, .03, .355, .22, .235, -100, 124), (3.20, -.08, .03, .315, .22, .235, -95, 120), (2.75, -.07, .03, .285, .22, .23, -95, 122)]
SIDE = [(4.02, -.10, .02, .375, .285, .20, -58, 400), (3.80, -.10, .02, .365, .270, .21, -50, 400), (3.50, -.10, .02, .335, .235, .22, -42, 400), (3.20, -.09, .02, .300, .205, .22, -37, 400), (2.70, -.08, .02, .265, .185, .21, -34, 400)]
CAPE = [(4.445, -.02, .02, .125, .105, .115, -38, 172), (4.40, -.05, .02, .235, .135, .14, -26, 168), (4.30, -.09, .02, .335, .185, .165, -14, 160), (4.16, -.105, .015, .385, .23, .180, -22, 146), (4.00, -.105, .01, .405, .25, .180, -40, 136)]
def sheet(F, prof, hem, folds, deep, legs_, k=.006):
    """Cloak as a full body with folds: hollow only under its hem (below `deep`) and where the legs stand (legs_ = behind this y, right of this x), so no hole can tear open."""
    G = F.like(); mantle(G, rad(prof), deg(hem), folds, .9, .004); X_, Y_, Z_ = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)); free = np.maximum(f4(deep) - Z_, np.minimum(np.minimum(f4(legs_[0]) - Y_, X_ - f4(legs_[1])), f4(3.56) - Z_) if legs_ else f4(-9)); G.d = np.maximum(G.d, np.minimum(-G.d - f4(.042), free)); F.merge(G, k)
def cloak(F):
    T, E = tools(F)
    sheet(F, BACK, [(-180, 2.80), (-130, 2.76), (-90, 2.86), (120, 2.98), (150, 2.84), (180, 2.80)], [fold(((-170, 4.36), (-172, 3.6), (-174, 2.6)), .045, .075), fold(((168, 4.30), (160, 3.6), (156, 2.6)), .040, -.065), fold(((-140, 4.30), (-145, 3.5), (-148, 2.6)), .045, .085), fold(((146, 4.1), (138, 3.5), (136, 2.6)), .030, .055), fold(((-112, 4.2), (-118, 3.5), (-120, 2.6)), .040, .075)], 2.93, (.105, -.23))
    T([(-.20, .06, 3.60), (-.215, .06, 3.30), (-.215, .065, 3.00)], .045, k=.03); G = F.like(); sheet(G, SIDE, [(-180, 4.1), (-146, 4.1), (-140, 2.80), (-112, 2.86), (-88, 3.02), (-74, 3.00), (-62, 2.86), (-48, 2.76), (-34, 2.84)], [fold(((-98, 3.98), (-95, 3.5), (-92, 2.7)), .040, .065), fold(((-74, 4.0), (-77, 3.6), (-80, 2.9)), .040, -.05), fold(((-52, 3.85), (-48, 3.4), (-46, 2.6)), .045, .055), fold(((-120, 3.9), (-120, 3.3), (-118, 2.6)), .035, .055)], 2.96, (.105, -.215))
    G.add(tube([(-.330, -.300, 3.86), (-.318, -.285, 3.66), (-.300, -.255, 3.38), (-.285, -.235, 3.10), (-.275, -.23, 2.80)], [.020, .034, .036, .034, .030], [.05, .095, .100, .095, .09], (-.5, -1, 0), 6), .02, sub=True); F.merge(G, .006)      # the deep shadow between its two bunches
    T([(-.39, .04, 4.04), (-.425, -.08, 3.975), (-.405, -.20, 3.965), (-.362, -.290, 3.950)], [.075, .078, .070, .058], [.072, .072, .068, .058], Z, .03)      # over elbow and forearm; from there its folds fall
    for q in (((-.335, -.300, 3.985), (-.385, -.285, 3.925), (-.378, -.205, 3.80), (-.372, -.180, 3.62)), ((-.350, -.225, 4.015), (-.422, -.225, 3.970), (-.432, -.130, 3.75), (-.415, -.105, 3.40)), ((-.385, -.10, 4.035), (-.462, -.105, 3.985), (-.468, -.050, 3.85), (-.450, -.02, 3.62))): T(q, [.010, .020, .022, .008], k=.06)
    sheet(F, CAPE, [(-180, 3.98), (-130, 4.00), (-95, 4.045), (-70, 4.055), (-52, 4.10), (-38, 4.075), (-14, 4.09), (100, 4.09), (140, 4.05), (180, 3.98)], [fold(((-30, 4.42), (-25, 4.28), (-28, 4.0)), .022, .040), fold(((-56, 4.42), (-54, 4.26), (-60, 3.95)), .024, .055), fold(((-86, 4.40), (-90, 4.24), (-92, 3.9)), .018, .07)], 4.11, None)
    a = np.r_[-40, -58, -80, -105, -140, -180, -210] * D; r = lambda R, z: np.stack([-.008 + R * np.sin(a), .018 - R * np.cos(a), z + 0 * a], 1); lay = lambda R, o: march(F, r(R, 4.56), -Z, 0.) + np.outer(o, Z)
    cloth(F, [r(.152, 4.440), r(.172, 4.468), lay(np.r_[.185, .210, .222, .215, .205, .205, .200], np.r_[.024, .030, .036, .032, .028, .026, .024]), lay(np.r_[.205, .255, .285, .265, .245, .245, .235], np.r_[.008, .020, .046, .022, .012, .010, .010])], .013, lines=[], n=6, hem=.002, edge=.3, k=.010, flip=-1)      # its turned-over collar, one corner standing off
def held(F):
    """Roll with the sheet that hangs from it, in his right hand; the sword under his left."""
    T, E = tools(F); a, b = A(-.330, -.285, 3.850), A(-.150, -.325, 4.105); F.add(cone(a, b, .032, .040, 1, None, .006), .001); E(b + unit(b - a) * .004, .022, .004, sub=True)
    q = [A(-.350, -.300, 3.815), A(-.140, -.318, 4.075), A(-.072, -.290, 3.885), A(-.226, -.300, 3.590)]; cloth(F, [[q[0], (q[0] + q[1]) / 2 - Y * .008, q[1]], [(q[0] + q[3]) / 2, sum(q) / 4 - Y * .006, (q[1] + q[2]) / 2], [q[3], (q[3] + q[2]) / 2, q[2]]], .012, lines=[], n=8, hem=0, edge=0, k=.003)
    p = np.array(SWORD); N = A(-.25, -1, 0); at = lambda z: np.array([np.interp(z, p[::-1, 2], p[::-1, i]) for i in range(3)]); wide = lambda z: np.interp(z, [2.34, 2.62, 3.0], [.0125, .0195, .0225])
    T(p[1:], wide(p[1:, 2]), [.012, .012, .012, .012, .012, .0115], N, .002); T(p[:2], .0145, .0135, N, .003); E(p[0], (.021, .020, .018), .004)      # flat scabbard, grip and pommel
    g = p[1]; T([g + A(d, 0, z) for d, z in ((-.060, .006), (-.030, .0), (0, -.002), (.030, .0), (.060, .006))], [.0125, .0105, .0125, .0105, .0125], .013, N, .003)      # the guard, right under his finger tips
    for z in (3.25, 2.90):      # flat mounts: the scabbard itself 4 mm larger, cut off square
        c = at(z); u = unit(at(z + .02) - at(z - .02)); lo, hi, fn = tube([c - u * .03, c + u * .03], wide(z) + .004, .016, N); F.add((lo, hi, lambda X, Y, Z_, fn=fn, c=c, u=u: np.maximum(fn(X, Y, Z_), np.abs((X - f4(c[0])) * f4(u[0]) + (Y - f4(c[1])) * f4(u[1]) + (Z_ - f4(c[2])) * f4(u[2])) - f4(.015))), .001)
    T([(.205, -.045, 3.85), (.284, -.060, 3.62), (.306, -.070, 3.38), (.326, -.080, 3.205), (.355, -.087, 3.175), tuple(at(3.25) - A(.012, 0, 0))], .0115, .010, A(-.3, -1, 0), .003)      # one loose strap from the belt to the upper mount
EYE, MOUTH = .0170, -.0710      # half an eye's width, height of the mouth, life size
def lid(u, up): """Edge of the upper or lower lid over the middle of the eye, u = -1 at the nose, 1 outside."""; c = np.clip(1 - np.abs(u) ** 2.2, 0, 1); return .0088 * c ** .8 + .0008 * u if up else -.0062 * c ** .9 + .0008 * u
def face(F, b, W):
    """About 42, lean, clean-shaven: high forehead, firm straight brow over open eyes, long straight nose, closed mouth, clear jaw; hair in a few big waves swept up and back, sideburns to the ear lobe."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); T = lambda q, w, k, **kw: F.add(tube([H(*p) for p in q], np.asarray(w) * s, None, None, 5), k * s, **kw); E = lambda c, r, k, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw)
    fy = np.linspace(-.075, .07, 150); sk = lambda x, z, o=0.: (x, fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)] - o, z); zm = MOUTH; u = np.linspace(-1, 1, 9)
    E((0, -.066, zm), (.040, .040, .032), .010, sub=True); E((0, .0085, zm + .002), (.033, .0222, .034), .020); E((0, -.0045, -.1060), (.023, .0215, .0165), .012); E((0, .022, -.050), (.050, .046, .044), .02)
    T([(0, -.014, .012), (0, -.027, -.012), (0, -.0385, -.030), (0, -.0365, -.038)], [.0058, .0064, .0082, .0074], .010); [E((d * .0118, -.0240, -.0440), (.0068, .0100, .0068), .004) for d in (1, -1)]
    for d in (1, -1):
        E((d * .046, .010, -.026), (.015, .017, .011), .018); T([sk(d * .0205, -.046), sk(d * .0285, -.058), sk(d * .0330, -.074)], [.0026, .0038, .0024], .012, sub=True)
        E((d * .0340, .0060, -.0170), (.0220, .0150, .0130), .014); E((d * .0330, .0010, .0030), (.0240, .0180, .0160), .012); E((d * .0140, -.0185, .0040), (.0035, .0050, .0070), .005, sub=True)      # both lids in one, the hollow beside the nose
        T([(d * .009, -.0215, .0198), (d * .022, -.0235, .0250), (d * .038, -.0190, .0278), (d * .054, -.0040, .0230)], [.0048, .0058, .0056, .0038], .008)      # firm straight brow
        T([(d * (.0325 + EYE * 1.05 * q), -.0190 + .010 * q * q, .0190 + .0010 * q - .0045 * q * q) for q in u], .0020, .004, sub=True)      # fold over the upper lid
        T([(d * (.0325 + EYE * q), -.0180 + .0085 * q * q, lid(q, 1) + .0030) for q in u], .0034, .002); T([(d * (.0325 + EYE * q), -.0150 + .0085 * q * q, lid(q, 0) - .0026) for q in u], .0027, .002)
    D_, i, (x, y, z), s = headframe(F, b, W); q = (np.abs(x) - .0325) / EYE; cut = np.maximum(np.maximum(z - lid(q, 1), lid(q, 0) - z), np.maximum((np.abs(q) - 1) * EYE, y - .012)); D_[i] = np.maximum(D_[i], -cut * s).astype(f4)      # the opening, then the ball behind it
    for d in (1, -1): E((d * .0325, .0048, .0015), (.0235, .0175, .0180), .001); E((d * .0318, -.0135, .0020), (.0064, .0056, .0064), .001, sub=True); E((d * .0318, -.0080, .0026), (.0026, .0040, .0026), .001)
    m_ = np.linspace(-.028, .028, 15); ym = np.array([sk(x, zm)[1] for x in m_]); L = lambda X, z, o, w, k, m=.0, **kw: T([(X * v, np.interp(X * v, m_, ym) + o, z + m * abs(X * v)) for v in (-1, -.7, -.35, 0, .35, .7, 1)], np.array([.35, .8, 1, .94, 1, .8, .35]) * w, k, **kw)
    L(.0245, zm + .0058, .0026, .0040, .006, -.10); L(.0200, zm - .0070, .0018, .0056, .006, .14); [L(X, zm - .0004, o, .0019, .001, -.04, sub=True) for X, o in ((.0262, -.0040), (.0215, -.0012), (.0165, .0014))]; L(.015, zm - .0185, -.0020, .0036, .010, sub=True)
    E((0, .092, .034), (.074, .095, .082), .02); E((0, .118, -.045), (.060, .054, .080), .02); E((0, .100, -.105), (.050, .050, .060), .02); [E((d * .0655, .084, -.014), (.014, .028, .038), .016) for d in (1, -1)]
    D_, i, (x, y, z), s = headframe(F, b, W); ax = np.abs(x); a = np.arctan2(x, z + .015); t = np.abs(a)
    line = np.interp(z, [-.075, -.055, -.040, -.015, .008, .022, .036, .050, .066, .084, .100], [.066, .058, .055, .055, .052, .045, .048, .043, .030, .014, .000]) + .0035 * np.sin(9 * a + 1); low = np.interp(y, [.03, .05, .062, .075, .10, .13, .17], [-.050, -.052, -.056, -.074, -.092, -.100, -.100]); on = smooth(-.002, .007, y - line) * smooth(-.004, .010, z - low)
    q = a + np.sign(a) * (.10 * np.sin(38 * y + 2.2 * t) + 4.0 * np.maximum(.085 - y, 0) * smooth(1.1, 1.6, t)) + .10 * np.sin(42 * y + 3 * a); v = locks(q, 13, -2.6, 2.6, 5, 2.3, .11); v = .4 + (v - .4) * np.maximum(smooth(.018, .060, np.hypot(x, z + .015)), smooth(.12, .08, y))      # no star at the back of the head, where the strands meet
    v = .5 + (v - .5) * .65; rise = smooth(.0, .026, y - line); g = y - line; top = smooth(.035, .060, z) * smooth(1.25, .7, t); wave = locks(a + 7 * np.maximum(g, 0) * np.cos(28 * g) * .35, 5, -1.25, 1.25, 7, 2., .11); high = np.exp(-((g - .036 - .012 * np.sin(5 * a)) / .026) ** 2) * (.55 + .45 * np.exp(-((a - .12) / .3) ** 2))      # big waves over the forehead, the highest a little to his left
    D_[i] -= (on * (.0025 - .0015 * top + .0150 * v * (.30 + .70 * rise) * (1 - .45 * smooth(.02, -.03, z)) * (1 - .6 * top) + top * (.010 * wave * rise + .021 * high * wave)) * s).astype(f4)
def finer(F, h):
    """The same shape in smaller cells: only the lids and lips need them, so the body is worked out in the large ones."""
    G = Field(F.lo, F.lo + F.h * (F.n - 1), h); d = F.d
    for k in range(3): t = np.clip((G.ax[k] - f4(F.lo[k])) / f4(F.h), 0, F.n[k] - 1.001); i = t.astype(int); w = (t - i).astype(f4).reshape([-1 if m == k else 1 for m in range(3)]); d = np.take(d, i, k) * (1 - w) + np.take(d, i + 1, k) * w
    G.d = d; return G
def headpiece(F, M, b, W):
    """Worked out apart, in the cells of F."""
    e = W(b.to('head', b.eye)); G, sl = window(F, e + A(-.25, -.17, -.27), e + A(.25, .36, .28)); [G.solid(v, f, .003) for v, f in M]; face(G, b, W); G.d = np.maximum(G.d, f4(4.43) - G.ax[2][None, None, :])
    q = np.maximum(f4(.004) - np.abs(F.d[sl] - G.d), 0); F.d[sl] = np.minimum(F.d[sl], G.d) - q * q / f4(.016)
def bolivar(h=.03, lo=LO, hi=HI):
    F = Field(lo, hi, h); M, b, W = him(); ground(F); legs(F); on, at = trunk(F); collar(F); uniform(F, on, at); left_arm(F); cloak(F); held(F)
    G = F.like(); [G.solid(v, f, .003) for v, f in M]; X_, Y_, Z_ = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)); keep = f4(9)      # of the body only head and hands show
    for c, r in zip(SPOT, (.150, .165)): keep = np.minimum(keep, np.sqrt((X_ - f4(c[0])) ** 2 + (Y_ - f4(c[1])) ** 2 + (Z_ - f4(c[2])) ** 2) - f4(r))
    G.d = np.maximum(G.d, keep); F.merge(G, .003); [fingers(F, b, W, u) for u in 'RL']; del G
    if hi[2] > 4.6: F = finer(F, h * .65); headpiece(F, M, b, W)
    return done(F)
def head(h=.012): return bolivar(h, (-.32, -.36, 4.25), (.32, .32, 5.02))
def hand_r(h=.012): return bolivar(h, (-.56, -.50, 3.55), (.02, -.10, 4.20))
def hand_l(h=.012): return bolivar(h, (.22, -.32, 3.25), (.56, .14, 3.95))
if __name__ == '__main__':
    v = np.asarray(bolivar(.03).mesh()[0]); print(v.min(0).round(3), v.max(0).round(3)); assert abs(v[:, 2].min() - BASE) < .02 and 4.88 < v[:, 2].max() < 5.0 and np.abs(v[:, 0]).max() < .56 and np.abs(v[:, 1]).max() < .45      # stands on the stone, right height, in its place
