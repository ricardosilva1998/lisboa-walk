# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fortitude (`mon_fortitude`), the seated stone woman at the south-west corner of the Dom Pedro IV monument (parts/monument/WOMEN.md): clay only, by the method of Justice's last round
(NOTES-women.md, "Folds in space"): cameras first, a plain cloth mass cut to the outlines of two photos, folds traced in photo pixels and cut last on the mesh; what is bare or hard
(head with the lion hood, crossed arms and hands, paws, club, bare shin and boot) is made finer in its own field; everything ends as ONE closed skin. State: NOTES-fortitude.md.
Frame: she faces -Y, +X is her left, z 0 = top of the seat block, the pier's face at y 0. Metres at her real size.

B = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy and openvdb; no Blender, no queue; about 1 GB)
    B parts/statues/fortitude.py clay            -> cache/clay_mon_fortitude.npz (v, q): one closed skin, checked for open edges
    B parts/statues/fortitude.py quick out.npz [mm] [part]  -> the parts side by side in one file, not joined (for looking); part: cloth, head, arms, or side = cloth, both side cloths and gear (4 s)"""
import math, sys, json
import numpy as np
import women      # puts this folder on the path, memory guard
from women import slab, blur, outline, finer, normals, unit3, cast, aimed, camera, bilinear, _u, keep_big, HERE
from sdf import Field, ell, tube, frame, unit, smooth, spline, V

ORIGIN = ((-2.312, -2.312, 1.975), -45.)      # her frame in the monument's (WOMEN.md)
EYE275 = [0.6043, -7.0956, -1.872, -0.0872, 0.4567, 0.0007, 9.1843]      # camera of 275 (1920 x 2560) in her frame: solved on the block's front corner and edge, the pier's two front edges and top corners, camera height held near -1.87 (free, it runs away: the points lie almost in one plane). 1 to 9 px
def eyes():
    """Cameras in her own frame: 275 (front, from below, a little from her left) as solved above; 204 (her left side, 60 degrees off the front) from the monument's file: it lays block top, pier edges and pier top within about 5 px."""
    cams = json.loads((HERE.parent / 'monument/measure/cams.json').read_text()); o, t = ORIGIN; a = math.radians(t); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    own = lambda c: ((c[0] - np.array(o)) @ R, c[1] @ R, c[2] @ R, c[3] @ R) + tuple(c[4:]); return {'275': women.cam271(EYE275), '204': own(camera(cams['204'], 1920, 1444))}

# Landmarks, both photos (rays miss by 2 to 6 cm): nose 0,-.53,2.06; chin 0,-.44,1.99; hood top z 2.43; left elbow .40,-.44,1.50; right elbow about -.40,-.72,1.52; left knee (bare) .33,-1.70,.73;
# boot top .23,-1.75,.27; toe .10,-2.0,.04; right knee (covered, high) -.31,-1.0,1.08; paw on her left upper arm .25,-.49,1.68; club (204, at her LEFT) .52,-.36, top 1.34; paw hanging by it .5,-.64,.37
# outlines in photo pixels, loose round the head (its own part) and behind (pier). 275 looks up from below: its lower edge must lie far down (9000), or the sight plane through it cuts seat and hem away as a ramp
OUT275 = [(700, 250), (1200, 250), (1200, 760), (1290, 815), (1400, 880), (1490, 950), (1550, 1030), (1575, 1130), (1580, 1250), (1605, 1380), (1650, 1500), (1705, 1580), (1705, 1660), (1660, 1760), (1690, 1850), (1705, 2000), (1700, 2150), (1660, 2300), (1660, 9000),
          (240, 9000), (240, 2340), (272, 2200), (226, 2020), (222, 1850), (250, 1700), (300, 1580), (300, 1480), (322, 1380), (370, 1300), (470, 1262), (500, 1180), (525, 1090), (545, 1000), (545, 900), (560, 830), (610, 785), (700, 760)]
OUT204 = [(345, 670), (480, 670), (525, 800), (525, 1200), (0, 1200), (0, 1128), (95, 1124), (119, 1097), (133, 1060), (128, 1030), (114, 1005), (116, 985), (130, 972), (160, 966), (200, 958), (215, 945), (240, 934), (270, 936), (300, 944), (330, 938),
          (333, 905), (338, 890), (310, 886), (293, 876), (288, 862), (300, 846), (330, 838), (352, 834), (362, 822), (376, 812), (388, 800), (345, 790)]

def mass(h=.010):
    """Her plain clothed form: tunic, lion skin over the left shoulder, mantle over the lap and legs. No head, arms, club, cloak, bare shin, and not the thick cloth of her two sides (flank): those are parts()."""
    f = Field((-.80, -2.0, -.03), (.80, .05, 2.05), h); t = lambda P, w, th=None, n=None, k=.06: f.add(tube(P, w, th, n), k); e = lambda c, r, k=.08, R=None: f.add(ell(c, r, R), k)
    f.add(slab(V(-.36, -1.0, -.03), V(.44, .03, .84), .03), .03); f.add(slab(V(-.36, -.30, .75), V(.36, .03, 1.80), .08), .10)      # seat cube, the skin between her and the pier
    e((0, -.36, 1.58), (.29, .225, .34)); e((0, -.44, 1.22), (.33, .34, .30), .16); e((0, -.50, 1.50), (.24, .16, .16), .10)      # chest, belly, one calm tunic front (no anatomy)
    for g in (1, -1): e((g * .245, -.33, 1.745), (.12, .15, .12), .10)      # shoulders, covered
    t([(0, -.28, 1.80), (0, -.33, 1.92)], [.13, .10], k=.09)      # neck stub
    t([(.20, -.34, 1.82), (.36, -.36, 1.60), (.43, -.33, 1.36)], [.15, .17, .17], .05, V(1, 0, .5), .05); e((.30, -.30, 1.70), (.14, .17, .13), .08)      # the hide over the left shoulder (the cloak behind the club: gear)
    e((0, -.56, 1.30), (.30, .20, .17), .10); e((0, -.52, 1.36), (.32, .17, .13), .08); t([(-.21, -.745, 1.175), (-.11, -.82, 1.155), (0, -.85, 1.145), (.11, -.83, 1.155), (.21, -.755, 1.175)], [.07, .11, .12, .11, .07], k=.06)      # the waist full under the forearms: no gap there (pleats and the rolled mantle edge: arms(), at 3 mm); a soft form under the middle of that edge, or a black slit shows under it from below (not to her sides: there it swells the belly)
    t([(-.16, -.45, .95), (-.20, -.80, 1.0), (-.22, -1.04, 1.03)], [.17, .165, .15], k=.08); e((-.22, -1.05, 1.03), (.15, .155, .15), .05)      # right thigh and knee, high, under the mantle
    t([(-.22, -1.07, 1.0), (-.24, -1.13, .55), (-.24, -1.14, .13)], [.135, .125, .10], k=.05); e((-.22, -1.28, .07), (.10, .18, .08), .04)      # right shin and foot as forms under the cloth
    t([(.20, -.45, .98), (.27, -1.25, .90), (.325, -1.60, .775), (.33, -1.70, .745)], [.19, .155, .135, .14], k=.08)      # left thigh and knee: under cloth to just below the knee, the bare shin (gear) comes out under its hem
    t([(-.05, -.55, 1.0), (-.02, -1.0, .95), (0, -1.2, .86)], [.30, .30, .26], [.12, .10, .08], V(0, -.3, 1), .10)      # the mantle sagging between the thighs
    t([(0, -1.30, .92), (-.02, -1.42, .5), (-.02, -1.50, 0)], [.34, .37, .41], [.05, .05, .05], V(-.6, -1, .2), .08); t([(.06, -1.19, .85), (.05, -1.30, .45), (.05, -1.38, 0)], [.30, .33, .36], [.14, .14, .14], V(-.6, -1, .2), .08)      # and falling between the legs to the plinth, slanting: far forward at the left shin (275: it hangs from the band there), back at her right; a body behind it (hidden: no cave)
    B_ = np.array([(-.44, -1.22, .34), (-.36, -1.37, .20), (-.24, -1.47, .13), (-.10, -1.51, .14), (.04, -1.54, .38), (.11, -1.50, .62), (.15, -1.33, .92), (.25, -1.27, 1.045), (.38, -1.25, .99), (.455, -1.22, .84), (.47, -1.18, .66)])
    for g in (-.10, -.035, .03, .095): t(B_ + V(0, g, -.1 * g), [.012, .022, .028, .032] + [.034] * 7, k=.006)      # the thick rolled band over the left thigh behind the knee (275, 204)
    f.add(slab(V(-.30, -1.14, -.03), V(.34, -.95, .34), .03), .03); e((.27, -1.22, .33), (.15, .32, .47), .08); e((.37, -.86, .98), (.12, .24, .13), .05); e((.30, -.62, 1.12), (.16, .20, .14), .08)      # stone under her in front of the seat (without it one saw through her there, near the block), a body under the cloth at her left, the bunch at the left hip (204); the cloth of both sides itself: flank()
    f.d = blur(np.clip(f.d, -.08, .08), max(1, round(.022 / h / 1.7))); c = eyes(); outline(f, c['275'], OUT275, .035); g = f.like(); g.d = f.d.copy(); outline(g, c['204'], OUT204, .035); w = smooth(-.16, .04, f.ax[0])[:, None, None]; f.d = (f.d * (1 - w) + g.d * w).astype('f4'); del g      # 204 shapes her left half only: on the far side its cut is a flat ramp that no photo shows
    f.d = blur(np.clip(f.d, -.08, .08), 1)      # the cuts leave edges: round them
    e((0, -.40, 1.74), (.17, .15, .10), .06)      # the tunic closes high on the chest
    X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]
    f.d = np.maximum(f.d, np.maximum(-Z, Y - np.float32(.012))).astype(np.float32); return f

# Folds, traced in photo pixels and laid on the mass in space: (view, points, height, half width, lean). Metres; height below 0 = a groove; lean: which side is steep (+ right-hand going along the points).
# Read on 275 and 204 as crops; _a, _b: crop columns and rows back to photo pixels. The mantle hangs in long swags: each ridge runs in one line from the roll over the left thigh down between the legs and up again to the right knee.
_a = lambda P: [(200 + 2.444 * x, 200 + 2.444 * y) for x, y in P]
_b = lambda P: [((x - 654) * .6174, 620 + .6165 * y) for x, y in P]
FOLD = [('275', _a(P), h, w, l) for P, h, w, l in (
    # (the mantle's upper edge had a ridge of its own here: from below it read as a second dark line across the lap)
    ([(455, 425), (405, 445), (375, 500), (358, 570), (335, 650), (300, 735), (245, 800), (180, 835), (110, 820), (65, 750), (45, 650)], [.022, .034, .036, .038, .042, .044, .042, .036, .030, .022, .006], [.016, .018, .020, .022, .024, .028, .030, .030, .036, .040, .034], -.4),      # narrow where they hang lowest: three fat ones ran together into one roll at her right foot; broad again up the right shin
    ([(440, 418), (385, 440), (355, 500), (340, 575), (315, 655), (275, 735), (225, 790), (170, 805), (115, 770), (80, 690), (62, 580)], [.018, .028, .030, .032, .036, .040, .040, .034, .028, .020, .006], [.014, .016, .018, .020, .022, .026, .028, .028, .034, .036, .032], -.4),
    ([(420, 415), (365, 440), (338, 505), (322, 580), (295, 655), (250, 730), (200, 780), (150, 760), (110, 690), (85, 600), (75, 510)], [.016, .026, .028, .030, .032, .034, .032, .028, .024, .018, .006], [.014, .016, .018, .020, .022, .024, .026, .026, .032, .034, .030], -.4),
    ([(345, 500), (300, 600), (235, 680), (170, 680), (110, 590), (88, 510)], [.006, .020, .026, .024, .016, .004], [.03, .036, .042, .042, .038, .034], -.5),
    ([(340, 490), (270, 545), (190, 560), (120, 510)], [.004, .016, .018, .004], [.03, .036, .038, .034], -.5),      # shallow swags in the lap
    ([(250, 830), (180, 866), (100, 855), (55, 790), (32, 690)], [.010, .026, .028, .022, .006], [.02, .024, .026, .024, .02], -.4),
    ([(475, 640), (440, 730), (408, 800), (425, 855)], [.006, .022, .024, .012], [.02, .026, .03, .03], -.5), ([(460, 720), (455, 790), (470, 855)], .016, .022, .5))]      # between the legs, at her left of the boot (the falls at both sides: flank())

FOLD += [('east', P, [.006, .022, .020, .006], .028, .5) for P in ([(-.50, 1.40), (-.54, 1.30), (-.60, 1.21), (-.68, 1.13)], [(-.60, 1.40), (-.65, 1.30), (-.72, 1.21), (-.80, 1.13)], [(-.70, 1.36), (-.75, 1.28), (-.81, 1.21), (-.88, 1.15)])]      # the tunic on her left hip, between forearm and mantle (side view y, z; no photo pixels): three folds slanting forward, or the hip is a bare round form

def cloth(h=.010, fine=True, f=None):
    f = f or mass(h); v, q = f.mesh(); v, q = finer(v, q) if fine else (v, q); women.eyes, women.low204 = eyes, lambda p: p; return women.drapery(f, v, q, FOLD), q      # Justice's ridges, with her cameras

# ---------------------------------------------------------------- her two sides: thick cloth carved as a relief seen from that side, solid behind (204 her left, 205 her right)
def _poly(Y, Z, P):
    """Distance of the places (Y, Z) to the closed line P, below 0 inside."""
    P = np.asarray(P, float); d = np.full(Y.shape, 1e9); ins = np.zeros(Y.shape, bool)
    for (ay, az), (by, bz) in zip(P, np.roll(P, -1, 0)):
        e = (by - ay, bz - az); u = np.clip(((Y - ay) * e[0] + (Z - az) * e[1]) / (e[0] ** 2 + e[1] ** 2), 0, 1); d = np.minimum(d, np.hypot(Y - ay - u * e[0], Z - az - u * e[1]))
        if az != bz: ins ^= ((az > Z) != (bz > Z)) & (Y < e[0] * (Z - az) / e[1] + ay)
    return np.where(ins, -d, d)
def _fold(t, lean=1.6): t = t - np.floor(t); return np.sin(np.pi * t ** lean)      # one fold per unit of t: a round crest that rises slowly and falls steeply behind (the shadow side)
def _hard(a, b, k): return -_u(-a, -b, k)      # what is inside both, the edge rounded

# outlines in the side view (y, z). Her left, read on 204 through its camera on the plane x .48 (z about 5 cm low there): the mantle over hip and thigh to just above the knee, hanging to a zigzag hem that steps down from the knee side to the plinth behind; above the seat it reaches back to the club
MANTLE_L = [(-1.60, .78), (-1.62, .92), (-1.50, 1.08), (-1.10, 1.16), (-.86, 1.16), (-.74, 1.06), (-.72, .84), (-.79, .62), (-.86, .42), (-.97, .20), (-1.12, .03), (-1.14, -.06), (-1.52, -.06), (-1.53, .40), (-1.55, .62)]      # read on 204 on the plane x .50: over the whole thigh from the back of the knee cap to the hip, its lower back edge a slanting swag
def swags(Y, Z, h):
    """Height of the folds of her left mantle at the places (y, z) of the side view, metres: wide U-shaped folds hung over the thigh, one inside the other, their lowest points moving forward to the plinth (204). On the thigh's top the same lines run across it."""
    c = np.interp(Z, [0, .35, .75, 1.05], [-1.27, -1.12, -1.06, -1.00]); t = np.hypot((Y - c) / np.where(Y < c, .50, .33), np.maximum(1.42 - Z, 0) / 1.42) * 7.4 + .25 * np.sin(5 * Y + 2.6 * Z); gy, gz = np.gradient(t, h)
    return SWAG * _fold(t, 1.5) * smooth(.034, .095, 1 / (np.hypot(gy, gz) + 1e-9)) * (.82 + .18 * np.sin(np.floor(t) * 2.4 + 1.3))
SWAG = .070
MANTLE_R = [(-.30, 1.06), (-.60, 1.09), (-.85, 1.12), (-1.05, 1.14), (-1.165, 1.08), (-1.205, .95), (-1.215, .60), (-1.225, .25), (-1.28, -.04), (-.30, -.04)]      # her right: from hip and knee to the plinth; its front edge lies on the shin's flank (further forward it would hang in the air as a board)
def flank(f, g, h=.005):
    """One side of her (g 1: her left, -1: her right) as one thick cloth over the plain mass f, made as a height over the side view (y, z). It follows the mass down to the widest place and hangs plumb from there
    (so no thigh or seat shows through); its folds are few, 10 to 17 cm apart at the hem, up to 6.5 cm deep, each with one steep side, and they FALL: none runs level. Behind it is stone, 5 cm into the mass. Answers a mesh."""
    F_ = Field((.05, -1.70, -.06) if g > 0 else (-.50, -1.34, -.06), (.60, -.36, 1.38) if g > 0 else (-.05, -.26, 1.18), h); Y, Z = np.meshgrid(F_.ax[1].astype(float), F_.ax[2].astype(float), indexing='ij')
    d = f.d if g > 0 else f.d[::-1]; ax = f.ax[0] if g > 0 else -f.ax[0][::-1]; ins = d < 0; i = np.clip(d.shape[0] - 1 - ins[::-1].argmax(0), 0, d.shape[0] - 2)[None]; a, b = np.take_along_axis(d, i, 0)[0], np.take_along_axis(d, i + 1, 0)[0]
    E = bilinear(np.where(ins.any(0), ax[i[0]] + f.h * a / np.minimum(a - b, -1e-6), 0.), (Z - f.lo[2]) / f.h, (Y - f.lo[1]) / f.h)      # how far the mass reaches to this side at each place of the side view (0: no mass there)
    def few(t, least=.035): gy, gz = np.gradient(t, h); return smooth(least, least * 2.2, 1 / (np.hypot(gy, gz) + 1e-9)) * (.80 + .20 * np.sin(np.floor(t) * 2.4 + 1.3))      # folds that crowd together run out; no two folds alike
    born = lambda y0, z0, L: (1 - np.exp(-(np.maximum(z0 - Z, 0) + .04) / L))      # folds born at one place (y0, z0): t = (how far along her from y0) / born: they leave it sideways under the thigh and soon fall upright
    if g > 0:
        m = _poly(Y, Z, MANTLE_L); top = np.interp(Y, [-1.62, -1.50, -1.30, -1.10, -.83, -.70], [.86, .93, 1.00, 1.05, 1.08, 1.06]); cap = .49
        w = smooth(0, .07, top - Z) * smooth(.012, -.004, m); up = (.030 + swags(Y, Z, h)) * w
    else:
        m = _poly(Y, Z, MANTLE_R); top = np.interp(Y, [-1.05, -.85, -.60, -.30], [1.14, 1.12, 1.09, 1.06]); cap = .40
        t = (Y + 1.08) / born(-1.08, 1.03, .30) / .17 + .15 * np.sin(3 * Z + 1)      # from the knee: down and back, soon upright; forward to the foot
        w = smooth(0, .15, top - Z) * smooth(-.30, -.40, Y) * smooth(-.012, .004, -m); up = (.032 + .062 * _fold(t, 1.25) * few(t)) * w * (.4 + .6 * smooth(0, .08, Y - np.interp(Z, [-.04, .25, .60, .95, 1.08], [-1.28, -1.225, -1.215, -1.205, -1.165])))      # thin at its front edge, which lies on the shin
    k = int(np.searchsorted(F_.ax[2], .012)); E[:, :k] = E[:, k:k + 1]; E = np.clip(E, 0, cap)      # below the block's top the mass is cut away: the cloth stands on the block, it does not stop above it
    P = np.maximum.accumulate(np.where(Z <= top, E, 0)[:, ::-1], 1)[:, ::-1]; lo = E.copy()      # P: plumb from the widest place; lo: the least within 2.5 cm (an evened height reaches past the mass's own edge and stood there as a blade)
    for k in range(1, 6): lo = np.minimum(lo, np.minimum(np.roll(E, k, 0), np.roll(E, -k, 0)))
    for k in range(1, 6): lo = np.minimum(lo, np.minimum(np.roll(lo, k, 1), np.roll(lo, -k, 1)))
    for A in (E, P):      # evened over about 2 cm
        for _ in range(24): A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
        for _ in range(6): A[:, 1:-1] = (A[:, :-2] + 2 * A[:, 1:-1] + A[:, 2:]) / 4
    gy, gz = np.gradient(P, h); side = smooth(2.5, 1.2, np.hypot(gy, gz)); w, up = w * side, up * side      # the hanging cloth ends where the side turns away into a top or a front: a height over the side view stands there as crumbs
    none = (lo < .02) | (w < .03) | ((lo < E - .08) & (P < E + .03) & (w < .9))      # no cloth where the side view shows no mass, where it has run out, and along the mass's own upper edges (there `lo` is far inside and the cloth came out between her thighs as crumbs)
    E = np.minimum(E, lo) - .020; S = np.where(none, -1., E + w * np.maximum(P - .020 - E, 0) + up)      # where the cloth runs out it sinks 2 cm into the mass itself (also under an overhang)
    M = g * F_.ax[0].astype(float)[:, None, None]; back = np.maximum(np.maximum(lo - .05, S - .20), .07)      # stone behind it 5 cm into the mass, at most 20 cm thick (a flat back at x .30 or .10 stood in the air as a plate or a box where the body is narrower), never out of this field
    F_.d = _hard(_hard(M - S[None], np.broadcast_to(m[None], F_.d.shape), .012), back[None] - M, .01).astype('f4'); return F_.mesh()

# ---------------------------------------------------------------- head: the lion's scalp as a hood. Coordinates of women.greek_face: from between her eyes, x her left, y BACK, z up
EYE = V(0, -.445, 2.19)
def hood(f):
    """A `gear` function for the shared face (same coordinates). 275, 204: a soft hide drawn over the head like a hood, its brow edge a low arch, a row of teeth under it, her own short curls at the temples,
    and on each side one broad smooth lappet standing front to back, from behind the ear to the collar."""
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; rz = lambda x, y: .112 - 2.1 * x * x - .10 * (y + .07)
    rimz = np.float32(.112) - np.float32(2.1) * X * X - np.float32(.10) * (Y + np.float32(.07)); wave = np.float32(.004) * np.sin(X * 31 + Y * 17) * np.sin(Y * 23 + 1)
    _, _, out = ell((0, .100, .040), (.186, .198, .152)); f.d = _u(f.d, np.maximum(out(X, Y, Z) + wave, (rimz - Z) * np.float32(.9)), .006).astype('f4')
    a = np.radians(np.linspace(-82, 82, 41)); R = np.stack([.180 * np.sin(a), .100 - .192 * np.cos(a), 0 * a], 1); R[:, 2] = rz(R[:, 0], R[:, 1]) + .004
    f.add(tube(R, .0105, n=3), .010)      # the hide's thick soft edge
    T = R[9:-9]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]
    for l in np.arange(.010, L[-1], .0215):      # teeth: one row hanging under the edge
        c = V(*[np.interp(l, L, T[:, k]) for k in range(3)]); o = unit(V(c[0], c[1] - .10, 0)); f.add(ell(c - o * .010 + V(0, 0, -.017), (.0100, .0085, .0145), frame(-o, V(0, 0, 1))), .002)
    for s in (-1, 1):
        f.add(ell((s * .060, -.02, .149), (.032, .026, .014)), .012); f.add(ell((s * .058, -.034, .158), (.017, .012, .008)), .006, sub=True)      # the lion's closed eyes, low on the cap
        r = np.random.default_rng(5)
        for i in range(11):      # short curls at the temple: small round locks with a hollow
            t = i / 10; c = V(s * (.128 + .016 * (i % 2)), .018 + .030 * (i % 3) - .010, .050 - .135 * t) + r.uniform(-.004, .004, 3); o = unit(V(s, -.75, .1)); w = .0255 - .006 * t
            f.add(ell(c, (w * 1.15, w * .8, w * .85), frame(o, V(0, .5 * (-1) ** i, 1))), .008); f.add(ell(c + o * w * .80, (w * .40, w * .5, w * .25), frame(o, V(0, .5 * (-1) ** i, 1))), .005, sub=True)
        P = [(s * .168, .110, .060), (s * .170, .100, -.05), (s * .160, .080, -.17), (s * .168, .060, -.27), (s * .200, .030, -.36)]
        f.add(tube(P, [.062, .068, .066, .070, .085], [.013, .012, .012, .013, .014], V(1, -.18 * s, 0), n=10, info=True), .012, disp=lambda X_, Y_, Z_, U: .003 * np.sin(U[0] * 26 + 2 * U[1]))      # the lappet
        f.add(tube([V(*p) + V(s * .004, -w_ * .97, 0) for p, w_ in zip(P, (.062, .068, .066, .070, .085))], .0135, n=8), .006)      # its front edge, rolled
    f.add(tube([(0, .205, .06), (0, .235, -.10), (0, .235, -.25), (0, .22, -.42)], [.165, .175, .195, .235], [.060, .045, .040, .040], V(0, 1, 0), n=8), .03, disp=lambda X_, Y_, Z_, U: .005 * np.cos(X_ * 60 + 4 * Z_) * smooth(.02, -.12, Z_))      # down the back

def head(h=.003):
    """Head, neck and hood as a mesh. The face is women.greek_face, the shared one: when women.woman_head is the reusable function, call woman_head(gear=(hood,), hair=None, at=EYE, turn=0, nod=0) here instead."""
    f = Field((-.27, -.15, -.375), (.27, .345, .30), h); women.greek_face(f); hood(f); f.d = np.maximum(f.d, np.float32(-.36) - f.ax[2]).astype('f4'); v, q = f.mesh(); return v + EYE, q      # the face's -y is her front too

# ---------------------------------------------------------------- arms, hands, paws
def paw(f, c, d, up, s=1.):
    """A lion's paw lying flat: c middle of the pad, d where the toes point, up out of what it lies on. Broad pad, four thick toes each with a claw, a tuft of fur at the wrist."""
    c, d, up = V(*c), unit(V(*d)), unit(V(*up)); sd = np.cross(d, up); R = frame(d, up); f.add(ell(c, V(.072, .070, .040) * s, R), .012)
    for i in range(4):
        o = (i - 1.5) * .037 * s; l = (.078 - .012 * abs(i - 1.5)) * s; p = c + sd * o + d * l - up * .008 * s; f.add(ell(p, V(.021, .036, .026) * s, R), .006); f.add(tube([p + d * .026 * s + up * .004 * s, p + d * .046 * s - up * .014 * s], [.0075 * s, .004 * s]), .003)
    for i in range(5): o = (i - 2) * .030 * s; p = c + sd * o - d * .062 * s + up * .012 * s; f.add(tube([p + d * .03 * s, p, p - d * .035 * s + sd * .012 * s * (-1) ** i], [.014 * s, .019 * s, .010 * s]), .004)      # fur tuft

def at275(px, py, y):
    """The point at depth y on the sight line of 275 through a photo pixel: joints are read on the photo, their depth from 204 (arms reach y -.86) and 229."""
    C, rt, up, fw, f, cx, cy, fy = eyes()['275'][:8]; d = fw + rt * (px - cx) / f - up * (py - cy) / fy; return C + d * (y - C[1]) / d[1]

def press(st, g=None, deep=.007, wide=.006):
    """Union of fields on one grid in which every form keeps its own edge: where two meet, a groove is cut (the dark line where an arm presses on the other arm or on cloth).
    st holds the nearest and the second nearest form so far; one field is given at a time and emptied (memory: an ellipsoid over the whole 3 mm grid needs .5 GB for a moment). Without g: the finished distances."""
    if g is None: a, b = st['a'], st['b']; b -= a; b /= np.float32(wide); b *= b; np.negative(b, out=b); np.exp(b, out=b); b *= np.float32(deep); a += b; return a
    if 'a' not in st: st['a'] = g.d; st['b'] = np.full_like(g.d, 1)
    else: a, b = st['a'], st['b']; t = np.maximum(a, g.d); np.minimum(b, t, out=b); np.minimum(a, g.d, out=a)
    g.d = None

def limb(f, a, b, t, off, r, k=.03): f.add(ell(a + (b - a) * t + V(*off), r, frame(b - a, V(0, 0, 1))), k)      # a muscle on the line a to b: radii across, along, up

SR, SL = V(-.26, -.34, 1.77), V(.26, -.34, 1.77)      # shoulders
def arms(h=.003):
    """Upper body at 3 mm, four forms that press on each other (press): right arm, left arm, tunic front with the rolled mantle edge, the skin's forelegs and paws.
    275, 229, 204: arms crossed high, elbows well forward. Right upper arm forward and down to the elbow at her right; right forearm on top, slanting to her left, wrist and hand narrowing into the crook of the left elbow (hand hidden);
    left upper arm down to the elbow at her left, left forearm under the right one, its hand hidden under the right elbow. One paw lies on the left upper arm (four toes, claws), the other hangs at her right."""
    lo, hi = (-.50, -.92, 1.12), (.56, -.20, 1.94); st = {}; up = V(0, 0, 1); q = 1.4      # q: all arm radii (the tubes come out thinner than their numbers; measured on 275)
    ER, TR = at275(650, 1012, -.78), at275(1345, 1022, -.62); WR = ER + (TR - ER) * .66      # right elbow, finger tips in the crook, wrist
    EL, TL = at275(1430, 1120, -.60), at275(790, 1160, -.74); WL = EL + (TL - EL) * .62      # left; its hand ends under the right elbow, out of sight from every side
    for S, E, W, T, g in ((SR, ER, WR, TR, -1), (SL, EL, WL, TL, 1)):
        f = Field(lo, hi, h)
        f.add(tube([S, S * .5 + E * .5 + V(g * .012, 0, .012), E], V(.088, .084, .066) * q, n=24), .03); limb(f, S, E, .10, (g * .02, -.01, .015), V(.088, .115, .092) * q, .04)      # upper arm, deltoid
        limb(f, S, E, .55, (0, -.012, .030 * q), V(.060, .115, .056) * q); limb(f, S, E, .52, (g * .012, .012, -.032 * q), V(.058, .125, .054) * q)      # biceps on top, triceps below
        ax = unit(E - S); f.add(ell(E + ax * .050 + V(g * .008, 0, -.030), (.042, .040, .040)), .022); f.add(ell(E + V(g * .078, .0, .004), (.026,) * 3), .02); f.add(ell(E + V(-g * .07, -.01, -.01), (.028,) * 3), .02)      # elbow: the point of the bone, a knob either side
        n = unit(np.cross(T - E, up)); F_ = lambda t: E + (T - E) * t
        f.add(tube([E, F_(.15) + V(0, 0, .006), F_(.40), W, F_(.84), T], np.array((.068, .080, .066, .047, .050, .030)) * q, np.array((.064, .074, .058, .036, .028, .018)) * q, n, n=24), .02)      # forearm widest just under the elbow, narrow flat wrist (1.7 to 1), back of the hand, finger tips
        limb(f, E, T, .15, (0, 0, .026 * q), V(.044, .085, .046) * q, .03); limb(f, E, T, .17, (0, 0, -.026 * q), V(.046, .10, .046) * q, .03); f.add(ell(W + n * .034 + V(0, 0, .032), (.018,) * 3), .012); press(st, f)      # the two muscle bellies under the elbow, the wrist bone
    P = Field(lo, hi, h); P.add(tube([(.15, -.27, 1.87), (.19, -.37, 1.835), (.225, -.435, 1.775)], [.044, .048, .052], [.020, .022, .026], V(-.3, -.8, .6)), .008); paw(P, (.238, -.468, 1.715), (.25, -.30, -.9), (-.45, -.85, .30), .85)      # left foreleg over the shoulder, paw on the upper arm
    P.add(tube([(-.19, -.27, 1.87), (-.30, -.29, 1.82), (-.355, -.30, 1.70), (-.365, -.30, 1.62)], [.044, .048, .050, .052], [.020, .022, .024, .026], V(-.9, -.3, .3)), .008); paw(P, (-.37, -.30, 1.55), (0, -.05, -1), (-1, -.25, 0), .85); press(st, P); C = Field(lo, hi, h)      # right foreleg and paw, hanging beside the arm
    # tunic: the mass's own chest and waist forms again at 3 mm, 7 mm out, with fine uneven pleats that run slanting inward to the waist; it sinks back into the mass at its borders
    for c, r, k in (((0, -.36, 1.58), (.29, .225, .34), .08), ((0, -.44, 1.22), (.33, .34, .30), .16), ((0, -.50, 1.50), (.24, .16, .16), .10), ((0, -.56, 1.30), (.30, .20, .17), .10), ((0, -.52, 1.36), (.32, .17, .13), .08), ((.245, -.33, 1.745), (.12, .15, .12), .10), ((-.245, -.33, 1.745), (.12, .15, .12), .10), ((0, -.40, 1.74), (.17, .15, .10), .06)): C.add(ell(c, r), k)
    X, Y, Z = C.box(C.lo, C.lo + h * (C.n - 1), 0)[1]; f4 = np.float32
    for i in range(0, C.n[0], 24):      # in slices: memory
        x = X[i:i + 24]; u = f4(.5) * x + f4(.4) * np.sqrt(x * x + f4(.0006)) - f4(.6) * Z + f4(.012) * np.sin(Z * f4(11) + x * f4(7)); ph = u * f4(2 * np.pi / .020) + f4(2.6) * np.sin(u * f4(55) + Z * f4(9)) + f4(1.1) * np.sin(u * f4(131) + x * f4(23))
        here = (smooth(1.15, 1.22, Z) * smooth(1.84, 1.76, Z) * smooth(.38, .24, np.abs(x)) * smooth(-.27, -.33, Y)).astype('f4'); C.d[i:i + 24] += f4(.015) - f4(.022) * here + here * f4(.0045) * (f4(2) * (f4(.5) + f4(.5) * np.cos(ph)) ** f4(1.5) - f4(.7)) * (f4(1) + f4(.5) * np.sin(u * f4(37) + x * f4(5)))
    C.add(tube([(-.19, -.47, 1.81), (-.10, -.540, 1.755), (0, -.562, 1.725), (.10, -.540, 1.755), (.19, -.47, 1.81)], .016, n=8), .006)      # neckline, high
    C.add(tube([(-.22, -.48, 1.20), (-.19, -.69, 1.195), (0, -.805, 1.175), (.21, -.725, 1.20), (.33, -.51, 1.24)], [.016, .038, .046, .042, .034], [.014, .030, .036, .034, .028], V(0, -.5, 1), n=10, info=True), .008, disp=lambda X_, Y_, Z_, U: .006 * np.abs(np.cos(U[0] * 28 + U[1] * 1.5 + 1.2 * np.sin(U[0] * 9))) ** .7)      # the mantle's rolled edge at the waist, twisted
    import openvdb
    press(st, C); d = press(st); np.clip(d, -.012, .012, out=d); g = openvdb.FloatGrid(background=.012); g.copyFromArray(d); v, q_ = g.convertToQuads(0.); return v * h + V(*lo), q_      # Field.mesh with a narrow band: memory

CLOAK = [(-.30, 1.82), (-.19, 1.75), (-.12, 1.55), (-.07, 1.25), (-.07, 1.02), (-.145, .87), (-.275, .79), (-.34, .84), (-.36, .95), (-.37, 1.30), (-.36, 1.62)]      # its edge seen from her left (204, on the plane x .47); the front edge behind the club
def gear(h=.004):
    """Club at her left (204; the notes said right: the photos do not), behind it the hide as a cloak, the hind paw hanging beside it on the seat, the bare left knee and shin, the laced boot (closed foot on a thick sole, laces crossed up the shin and tied in a bow under the rolled top: 275). Answers meshes."""
    out = []; c = Field((.34, -.52, -.02), (.62, -.20, 1.50), .005); 
    c.add(tube([(.488, -.335, .095), (.488, -.34, .30), (.486, -.345, .60), (.482, -.36, .95), (.476, -.375, 1.25), (.472, -.38, 1.40)], [.092, .105, .098, .074, .050, .040], n=10), .005); c.add(ell((.471, -.38, 1.415), (.043, .043, .030)), .008)
    for kz, ka, kr in ((.28, .6, .034), (.52, -1.0, .030), (.80, .9, .028), (1.06, -.4, .022)): c.add(ell((.488 + (.075 - .03 * kz) * math.cos(ka) * .55, -.345 - .03 * kz + (.085 - .04 * kz) * math.sin(ka), kz), (kr, kr, kr * 1.5)), .012)      # knots: a smooth one reads as a bat
    out.append(c.mesh())      # the club (204): thin under her elbow with a knob, widening downward, its thick round end on the block; half sunk in the seat's side
    c = Field((.28, -.50, .70), (.52, .02, 1.86), .005); Y, Z = np.meshgrid(c.ax[1].astype(float), c.ax[2].astype(float), indexing='ij'); m = _poly(Y, Z, CLOAK); X = c.ax[0].astype(float)[:, None, None]
    S = np.interp(Z, [.78, 1.0, 1.5, 1.8], [.452, .468, .462, .41]) + .020 * np.exp(-((m + .03) / .02) ** 2) - .012 * smooth(-.04, -.13, m) - .045 * smooth(-.035, .0, m); c.d = _hard(_hard(X - S[None], np.broadcast_to(m[None], c.d.shape), .012), .30 - X, .01).astype('f4'); out.append(c.mesh())      # the hide as a cloak: a rolled edge, a shallow dish inside it
    p = Field((.40, -.82, .18), (.60, -.46, .90), h); p.add(tube([(.440, -.655, .86), (.446, -.648, .66), (.452, -.642, .47)], [.085, .078, .082], [.016, .018, .022], V(1, 0, 0)), .008); p.add(ell((.462, -.64, .43), (.034, .098, .062)), .01)      # a broad flat strap of hide, the pad wider than high (a round one on a thin stem reads as something else)
    for i in range(4): p.add(ell((.472, -.64 + (i - 1.5) * .050, .325 + .012 * abs(i - 1.5)), (.034, .026, .048)), .004)
    out.append(p.mesh())      # the hind paw hanging on the seat's side: a pad and four toes (204)
    s = Field((-.06, -2.03, -.02), (.52, -1.50, .90), h); K, A = V(.33, -1.685, .735), V(.215, -1.765, .145)      # knee, ankle
    s.add(ell(K, (.095, .105, .105)), .02); s.add(tube([K + V(0, .10, .035), K, K * .55 + A * .45 + V(.010, .020, 0), A], [.105, .100, .098, .062], [.120, .102, .092, .066], V(1, 0, 0), n=10), .03); s.add(ell(K + V(0, -.08, .0), (.055, .045, .065)), .03)      # knee cap, calf
    bt = lambda z: A + (K - A) * ((z - A[2]) / (K[2] - A[2]))      # the shin's middle line at height z
    s.add(tube([bt(.295), bt(.22), A, V(.215, -1.755, .075)], [.090, .084, .072, .074], n=8), .012); s.add(tube([bt(.300) + V(.093 * np.sin(a), .088 * np.cos(a), .010 * np.cos(2 * a)) for a in np.linspace(0, 2 * np.pi, 25)], .013, n=2), .004)      # boot leg, its rolled top
    fr = unit(V(-.75, -.66, 0)); sd = V(-fr[1], fr[0], 0); C = lambda a_, b_, z_: V(.222, -1.728, 0) + sd * a_ + fr * b_ + V(0, 0, z_)
    s.add(tube([C(0, -.03, .11), C(0, .10, .085), C(0, .21, .058), C(0, .285, .040)], [.074, .080, .086, .074], [.085, .062, .042, .028], V(0, 0, 1), n=8), .02); s.add(ell(C(0, -.035, .055), (.066, .07, .06)), .02)      # foot, heel
    def sole(X, Y, Z): x, y = X - np.float32(.222), Y + np.float32(1.728); a_, b_ = x * sd[0] + y * sd[1], x * fr[0] + y * fr[1]; w = .096 * np.sqrt(np.clip(1 - np.clip((b_ - .17) / .16, 0, 1) ** 2, 1e-4, 1)) * (1 - .25 * smooth(.05, -.10, b_)); return np.maximum(np.maximum(np.abs(a_) - w, np.maximum(b_ - .33, -b_ - .11)), np.maximum(Z - .026, -Z - .02)).astype(np.float32)
    s.add((V(-.1, -2.05, -.02), V(.5, -1.5, .05), sole), .003)
    lace = lambda P, r=.0085: s.add(tube(P, r, n=6), .003); fz = lambda z, a: bt(z) + V(.090 * np.sin(a) * (.80 + .8 * (z - .1)), -.086 * np.cos(a) * (.82 + .8 * (z - .1)), 0)      # a point on the boot leg: height, angle from the front
    for j, z in enumerate((.165, .225)):      # crossed laces up the front, round the back between
        for g in (1, -1): lace([fz(z + .06 * t_, g * (.75 - 1.5 * t_)) + V(0, -.004, 0) for t_ in np.linspace(0, 1, 6)])
    for g in (1, -1): lace([fz(.287, 0) + V(0, -.012, 0), fz(.312, g * .45) + V(g * .015, -.022, .006), fz(.290, g * .7) + V(g * .022, -.02, -.012), fz(.283, g * .15) + V(0, -.014, 0)], .0095); lace([fz(.283, 0) + V(0, -.014, 0), fz(.20, g * .22) + V(0, -.022, 0)], .008)      # the bow at the top and its ends
    out.append(s.mesh()); return out      # straps over instep and toes

def sides(f): return [flank(f, 1), flank(f, -1)]
def over(f):
    """The mass with the left mantle's folds also on the top and front of the thigh (the same lines as on her side): thick cloth from every place, no smooth thigh."""
    g = f.like(); g.d = f.d.copy(); Y, Z = np.meshgrid(f.ax[1].astype(float), f.ax[2].astype(float), indexing='ij'); up = (.030 + swags(Y, Z, f.h)) * smooth(.0, -.05, _poly(Y, Z, MANTLE_L)) * smooth(.62, .74, Z); g.d -= np.where(f.d < .079, np.minimum(up, .07)[None] * smooth(.10, .20, f.ax[0].astype(float))[:, None, None], 0).astype('f4'); return g      # the field is cut off at 8 cm: beyond that nothing is known, a lowered cut-off stood there as a box
def parts(h=.010): f = mass(h); return [cloth(h, f=over(f)), *sides(f), head(), arms(), *gear()]

def clay_all(h=.010, skin=.0035):
    """Everything in one closed skin (as women.clay_all): each part a distance field on one grid, the nearest wins."""
    import openvdb
    lo = V(-.84, -2.07, -.0175); n = np.ceil((V(.80, .06, 2.50) - lo) / skin).astype(int); G = [openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.) for v, q in parts(h)]; out = openvdb.FloatGrid(background=3.)
    for k in range(0, n[2], 64):      # in slabs of height: memory
        D = np.full((n[0], n[1], min(64, n[2] - k)), 3, np.float32); d = np.empty_like(D)
        for g in G: g.copyToArray(d, ijk=(0, 0, k)); np.minimum(D, d, out=D)
        np.maximum(D, (-(lo[2] / skin + k + np.arange(D.shape[2])))[None, None].astype(np.float32), out=D); out.copyFromArray(D, ijk=(0, 0, k))
    del G, g, D, d; v, q = out.convertToQuads(0.); del out; return keep_big(v * skin + lo, q)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'quick':
        P = parts(float(a[2]) / 1000 if len(a) > 2 else .010) if len(a) < 4 else [dict(cloth=cloth, head=head, arms=arms)[a[3]]()] if a[3] != 'side' else (lambda f: [cloth(f=over(f)), *sides(f), *gear()])(mass()); n = np.cumsum([0] + [len(v) for v, _ in P]); np.savez(a[1], v=np.vstack([v for v, _ in P]).astype('f4'), q=np.vstack([q + n[i] for i, (_, q) in enumerate(P)]).astype('i4'))
    elif a[0] == 'clay':
        v, q = clay_all(); e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); _, cnt = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)
        assert (cnt == 2).all(), ('open or forked edges', np.bincount(cnt)); assert v[:, 1].min() > -2.0 and abs(v[:, 0]).max() < .61 and v[:, 1].min() > -1.98 and v[:, 2].max() < 2.5, (v.min(0), v.max(0))      # one closed skin, inside her space
        np.savez(HERE / 'cache/clay_mon_fortitude.npz', v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads, closed', v.min(0).round(3), v.max(0).round(3))
