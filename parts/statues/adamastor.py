# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Adamastor, Miradouro de Santa Catarina: a giant's head growing out of a limestone rock, a small bronze man on its ledge, a plain plate. State: NOTES-adamastor.md.
Work frame ("plate frame"): metres, the plate faces -Y, +X to the viewer's right, z 0 = foot in front, the plate's middle at x 0, y 0. place() turns it into the frame the walk uses.

PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy, openvdb; no Blender, no queue)
    PY parts/statues/adamastor.py clay                  -> cache/clay_adamastor.npz: v, q stone; bv, bq bronze; pv, pq plate (work frame)
    python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/adamastor.py -- all
                                                        -> cache/adamastor_{stone,bronze,plate}.npz (v, f, uv), tex/adamastor_*{,_n,_orm}.webp, cache/adamastor_far.npz (v, f, col, n), test_adamastor/part.blend and pictures in cache/adamastor_look/. All in the walk's frame: metres, x east, y north, origin = middle of the foot, city place (-826.0, -227.2, 36.4)
    PY parts/statues/adamastor.py far                   -> only cache/adamastor_far.npz, from the clay
    PY parts/statues/adamastor.py look <out.png> <view> ... [thin] [paint]   clay through the photos' cameras (03 13 12 05 00 37) or walk, head, left, right; thin = the thinned mesh, paint = with the stone's colours
THE BRONZE MAN IS ALWAYS CLOTHED: a wrapped cloth from the waist to above the knee is part of his body field (our rule; the real one has none). Never draw him without it."""
import sys, pathlib, math, copy; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import cap      # memory guard
import numpy as np
from sdf import Field, ell, tube, smooth, unit, V
F4 = np.float32; HERE = pathlib.Path(__file__).resolve().parent

# cameras solved together from 20 points and the plate's corners in five photos (3 px); 12 solved with nose and top of the head too: all six outlines then agree best; 05 from the bridge towers (focal length, direction) and the back's height: x, y, z, yaw (0 = +Y, clockwise), pitch, roll in degrees, focal length px, picture size
CAMS = {'03': (1.53, -10.68, -.63, -6.4, 14.0, 1.1, 63 / 36 * 1920, 1280, 1920), '00': (-7.98, -11.43, .54, 33.2, 13.0, .3, 107 / 36 * 1933, 1280, 1933), '13': (-.29, -8.42, .74, 3.9, 21.2, -2.0, 109 / 36 * 1280, 1280, 853),
        '37': (6.62, -7.33, .68, -45.6, 21.8, .5, 33 / 36 * 750, 500, 750), '12': (12.15, 2.69, .39, -112.7, 13.3, 0, 562, 500, 324), '05': (-.05, 10.03, 3.06, 188.1, 1.5, 0, 985, 1280, 842)}
FRONT12 = (10.46, .38, .27, -104.4, 15.9, -.2, 486, 500, 324)      # an earlier camera for 12, kept only for the cut of the accepted front (mass)
PLATE_AZ = 226.      # where the plate looks, degrees clockwise from north, +-5: museum corner in 03 gives 222, Estrela's dome in 12 gives 224 to 233 (camera with or without the head's points), the laser note 229; the middle is taken
CENTRE = V(.30, 1.0, 0)      # middle of the foot in the work frame
PLATE = (.824, .567, .278, 1.845)      # width, height, lean back (rad), height of its middle

def cam(k):
    x, y, z, w, t, r, f, W, H = CAMS[k]; w, t, r = np.radians((w, t, r)); fw = V(np.sin(w) * np.cos(t), np.cos(w) * np.cos(t), np.sin(t)); rt = V(np.cos(w), -np.sin(w), 0); up = np.cross(rt, fw)
    return V(x, y, z), np.cos(r) * rt + np.sin(r) * up, -np.sin(r) * rt + np.cos(r) * up, fw, f, W / 2, H / 2, f
def place(p):
    """Work frame -> metres round the middle of the foot, x east, y north."""
    a = math.radians(PLATE_AZ - 180); q = np.atleast_2d(p) - CENTRE; return np.stack([q[:, 0] * math.cos(a) + q[:, 1] * math.sin(a), -q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2]], 1)

# ---- outlines of the stone in photo pixels; loose at the foot, where shrubs hide it ---------------------------------------------------------------
_c37 = lambda P: [(170 + x / 3, 320 + y / 3) for x, y in P]; _c12 = lambda P: [(310 + (x - 995) / 4.21, 25 + y / 4.21) for x, y in P]
OUT = {'03': [(-60, 1560), (30, 1490), (90, 1440), (160, 1370), (185, 1290), (232, 1205), (238, 1100), (245, 1000), (270, 950), (312, 918), (330, 830), (350, 740), (358, 695), (345, 655), (375, 640), (402, 590), (425, 570), (455, 585), (470, 570), (500, 510), (540, 450), (580, 405), (625, 390), (685, 398), (700, 372), (735, 355), (735, 330), (745, 310), (733, 280), (760, 262), (800, 270), (835, 268), (843, 235), (880, 220),
              (888, 190), (905, 183), (935, 195), (985, 225), (1010, 275), (1016, 330), (1005, 385), (985, 435), (958, 445), (950, 490), (932, 540), (928, 600), (942, 640), (957, 690), (945, 740), (920, 785), (890, 795), (903, 830), (900, 880), (884, 940), (892, 1000), (940, 1040), (965, 1130), (972, 1230), (1010, 1290), (1022, 1340), (1012, 1400), (1035, 1450), (1070, 1500), (1110, 1580), (1300, 2600), (-300, 2600)],
       '37': _c37([(-60, 1240), (20, 1135), (100, 1060), (150, 1000), (170, 920), (205, 850), (215, 780), (218, 710), (250, 665), (275, 640), (290, 570), (305, 500), (298, 465), (330, 445), (400, 425), (450, 385), (478, 380), (500, 320), (495, 270), (510, 235), (550, 205), (605, 185), (620, 160), (605, 110), (640, 92), (676, 90), (672, 45), (700, 33), (722, 45), (790, 43), (822, 75), (832, 120), (818, 190), (808, 250), (850, 290), (887, 350), (903, 400),
              (897, 440), (868, 470), (872, 520), (842, 600), (833, 670), (882, 720), (918, 790), (935, 870), (990, 950), (1100, 1040), (1500, 2600), (-400, 2600)]),
       '12': _c12([(1000, 1320), (1045, 1235), (1055, 1180), (1110, 1100), (1120, 1030), (1145, 930), (1160, 820), (1195, 730), (1205, 650), (1198, 560), (1235, 540), (1270, 515), (1300, 478), (1328, 440), (1332, 380), (1322, 330), (1340, 270), (1330, 220), (1350, 165), (1340, 125), (1342, 100), (1400, 72), (1450, 63), (1497, 80), (1522, 130), (1537, 190), (1562, 235), (1640, 275), (1700, 330), (1757, 350), (1768, 380),
              (1742, 430), (1722, 480), (1692, 540), (1652, 620), (1647, 680), (1692, 730), (1727, 790), (1742, 870), (1800, 960), (1900, 1100), (2300, 2400), (600, 2400)]),
       '05': [(215, 800), (240, 750), (262, 680), (295, 600), (330, 550), (345, 490), (335, 440), (325, 400), (332, 365), (310, 335), (298, 305), (305, 270), (325, 245), (318, 225), (303, 200), (300, 170), (305, 145), (325, 128), (350, 125), (380, 135), (405, 155), (425, 153), (444, 165), (438, 182), (455, 185), (500, 197), (540, 225), (580, 270), (615, 310), (637, 355), (633, 420), (631, 480), (641, 550), (666, 620), (702, 720), (730, 800), (900, 1900), (0, 1900)],
       '13': [(60, 900), (95, 853), (110, 800), (115, 765), (150, 740), (170, 700), (230, 620), (340, 490), (390, 430), (430, 390), (490, 372), (560, 379), (605, 376), (625, 358), (652, 348), (648, 330), (668, 290), (678, 265), (653, 245), (653, 225), (700, 210), (735, 213), (800, 223), (806, 185), (868, 163), (868, 135), (900, 123), (940, 138), (968, 158), (1012, 183), (1037, 215), (1052, 260), (1047, 330), (1042, 390), (1012, 440), (982, 450), (977, 500), (947, 560), (962, 620), (947, 690), (977, 730), (988, 790), (990, 860), (1300, 3000), (-300, 3000)],
       '00': [(-40, 1400), (0, 1250), (15, 1160), (40, 1050), (80, 960), (150, 900), (250, 800), (340, 740), (400, 710), (470, 701), (530, 713), (568, 690), (555, 680), (590, 655), (622, 640), (618, 610), (614, 580), (655, 568), (680, 583), (733, 573), (735, 550), (790, 546), (828, 528), (865, 532), (882, 558), (937, 598), (960, 640), (952, 672), (938, 692), (932, 750), (910, 785), (904, 880), (852, 905), (842, 960), (848, 1030), (838, 1085), (795, 1115), (755, 1170), (805, 1200), (942, 1258), (988, 1350), (1012, 1480), (1062, 1600), (1152, 1740), (1185, 1840), (1240, 1960), (1500, 4000), (-900, 4000)]}
def trim(f, soft, behind=None):
    """Cut to all outlines; behind: a softer edge for the two that see side and back."""
    from women import outline
    for k in OUT: outline(f, cam(k), OUT[k], behind if behind and k in ('12', '05') else soft, step=2 if k in ('12', '37') else 5, pad=400)

# ---- noise --------------------------------------------------------------------------------------------------------------------------------------
def _h(i, s): return np.modf(np.abs(np.sin(i @ np.array([12.9898, 78.233, 37.719]) + s * 17.17) * 43758.5453))[0]
def facets(p, size, seed):
    """Broken stone: space in crooked cells, each with a tilted plane of its own; about -1 to 1, jumps at the cells' edges."""
    q = p / size + 40; i = np.floor(q); best = np.full(len(q), 9.); at = np.zeros_like(q); cell = np.zeros_like(q)
    for c in np.ndindex(3, 3, 3):
        j = i + np.array(c) - 1; o = j + .15 + .7 * np.stack([_h(j, seed + k) for k in range(3)], 1); d = ((q - o) ** 2).sum(1); m = d < best; best[m] = d[m]; at[m] = o[m]; cell[m] = j[m]
    g = np.stack([_h(cell, seed + 5 + k) for k in range(3)], 1) - .5; return 1.2 * (_h(cell, seed + 9) - .5) + 1.5 * ((q - at) * g).sum(1)
def rough(f, w, small=1.):
    """Displace the skin of field f: w(p) = how rough, 0 smooth to 1 broken."""
    from arch_out import cloud
    I = np.nonzero(np.abs(f.d.ravel()) < .20)[0]; n = f.n; G = f.ax
    for s in range(0, len(I), 300000):
        k = I[s:s + 300000]; a, b, c = np.unravel_index(k, n); p = np.stack([G[0][a], G[1][b], G[2][c]], 1).astype(float); W = w(p); bend = p + .06 * np.stack([cloud(p, .30, e) for e in (1, 2, 3)], 1)
        d = .10 * facets(bend * (1, 1, .8), .48, 1) + .065 * facets(bend, .20, 2) * np.clip(.7 + .9 * cloud(p, .5, 7), .1, 1.5) + small * .032 * facets(p, .10, 3) * np.clip(.5 + cloud(p, .4, 8), 0, 1.4)
        hole = np.clip(cloud(p, .075, 11) - .36, 0, 1) * np.clip(.45 + cloud(p, .45, 12), 0, 1) * .30
        f.d.ravel()[k] += (W * d + np.clip(W * 1.3, .15, 1) * hole).astype(F4)
    return f

MAN = V(-.47, .47, 3.235); MAN_FEET = (-.235, -.075), (.20, .075)      # the bronze man's place, his ankles (forward, left)
# ---- rock ---------------------------------------------------------------------------------------------------------------------------------------
front = lambda z: .045 + math.tan(PLATE[2]) * (z - PLATE[3])      # the dressed front's plane: y at height z
def pix(C, rt, up, fw, f, cx, cy, P): q = P - C; z = q @ fw; return np.stack([cx + f * (q @ rt) / z, cy - f * (q @ up) / z], 1)
def seen(k, x, y, val, axis=1):
    C, rt, up, fw, f, cx, cy, _ = cam(k); d = fw + rt * (x - cx) / f - up * (y - cy) / f; return C + d * (val - C[axis]) / d[axis]
def mass(h=.04):
    """Block, shoulders and back as one plain form, cut to the six outlines."""
    from women import blur
    f = Field((-2.6, -1.9, -1.6), (3.0, 4.0, 5.7), h); X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; t = lambda P, w, k=.12, **a: f.add(tube(P, w), k, **a); e = lambda c, r, k=.15, R=None, **a: f.add(ell(c, r, R), k, **a)
    flare = .62 * smooth(1.0, -.3, Z) ** 1.5 + .25 * np.clip(-Z, 0, 2); fy = F4(front(0)) + F4(math.tan(PLATE[2])) * Z
    d = np.maximum.reduce(np.broadcast_arrays((fy - flare - Y) * F4(.96), (Y - 2.35 - .10 * (2 - Z) - .3 * flare) * F4(.99), (X - 1.05 - .20 * (3.2 - Z) - .5 * flare) * F4(.97), (-X - .82 - .16 * (3.2 - Z) - .6 * flare) * F4(.97), Z - 3.18 - .55 * smooth(.8, 1.5, Y))); f.d = d.astype(F4)
    e((-.15, 2.20, 3.75), (.95, .78, .95), .25); e((.30, 2.25, 3.9), (.95, .66, .80), .25); e((1.12, 2.05, 3.55), (.55, .60, .75), .15); t([(.9, 1.9, 3.9), (1.1, 1.75, 4.5)], [.50, .42], .25); t([(.55, 2.25, 4.0), (.85, 2.08, 4.45), (1.0, 1.98, 4.9)], [.55, .44, .34], .25); e((.93, 2.42, 4.12), (.47, .52, .43), .06)      # back, shoulders, the arm at the right, neck in one line with the back, the round bulge below the head (05)
    S = lambda x, y, d: seen('13', x, y, d)
    t([S(470, 800, .75), S(520, 700, .95), S(560, 600, 1.15), S(548, 480, 1.40)], [.24, .17, .13, .09], .06); t([S(690, 800, .72), S(650, 700, .92), S(612, 600, 1.12), S(600, 540, 1.30)], [.20, .15, .12, .08], .06); t([(.75, .95, 3.0), (.85, 1.35, 3.35), (.98, 1.70, 3.8)], [.42, .34, .34], .10); e(seen('12', 411, 125, .72, 0), (.13, .14, .16), .06)      # the crag between shoulder and beard, and what the beard runs into
    for P, w in (([(.55, .62, 2.98), (.72, .44, 2.70), (.80, .26, 2.35)], [.20, .27, .24]), ([(.78, .20, 2.12), (.96, .12, 1.72), (1.02, .02, 1.32)], [.24, .30, .26]), ([(1.02, -.02, 1.10), (1.18, -.10, .75), (1.25, -.25, .35)], [.24, .30, .32])): t(P, w, .07)      # the broken corner at the right of the front, in steps (03, 37)
    for P, w in (([(1.18, .82, 3.0), (1.26, .72, 2.4), (1.42, .62, 1.75)], [.16, .20, .14]), ([(1.50, .42, 1.5), (1.66, .25, 1.0), (1.80, .1, .5)], [.12, .17, .14])): t(P, w, .10, sub=True)      # and the hollow behind it
    t([(-.80, .62, 3.06), (-.45, .60, 3.10), (.10, .70, 3.08)], [.17, .18, .20], .06); e((-.52, .74, 3.34), (.14, .16, .26), .05); e((-.02, .86, 3.22), (.22, .18, .20), .05)      # what the bronze man stands on, the crag behind his knees
    f.d = blur(np.clip(f.d, -.3, .3), 1); g, b = copy.copy(f), copy.copy(f); g.d, b.d = f.d.copy(), f.d.copy(); trim(f, .05); trim(b, .05, .25); CAMS['12'], new = FRONT12, CAMS['12']; trim(g, .05); CAMS['12'] = new
    back = (smooth(1.35, 1.75, Y) * smooth(3.0, 3.3, Z)).astype(F4); f.d = f.d + (g.d - f.d) * (smooth(1.35, .9, Y) * smooth(4.0, 3.6, Z)).astype(F4); f.d = f.d + (blur(np.clip(b.d, -.3, .3), 2) - f.d) * back; return f

def rock(h=.02):
    m = mass(); f = Field(m.lo + .1, (2.55, 3.4, 5.6), h); X, Y, Z = [a.astype(float) for a in f.ax]
    for i in range(0, f.n[0], 8):      # the coarse form, read finer, in slices
        g = np.stack(np.meshgrid(X[i:i + 8], Y, Z, indexing='ij'), -1).reshape(-1, 3); f.d[i:i + 8] = m.at(g).reshape(-1, f.n[1], f.n[2])
    t = lambda P, w, k=.03, **a: f.add(tube(P, w), k, **a); e = lambda c, r, k=.03, R=None, **a: f.add(ell(c, r, R), k, **a); S = seen
    for y, z, r in ((1.70, 3.00, (.12, .30, .09)), (.90, 1.50, (.10, .16, .10)), (.92, .92, (.10, .15, .11)), (1.5, 2.12, (.08, .5, .08)), (1.1, 2.75, (.08, .16, .12))):      # ledges and chips on the right side (12), sitting on its skin
        x = np.arange(2.4, .3, -.02); i = np.nonzero(f.at(np.stack([x, x * 0 + y, x * 0 + z], 1)) < 0)[0]; e((x[i[0]], y, z), r, .03)
    for z, d in ((2.24, .022), (1.21, .020)): f.d = np.maximum(f.d, (F4(d) - np.sqrt((f.ax[2] - F4(z)) ** 2 + np.minimum(f.d + F4(.012), 0) ** 2))[...]).astype(F4) if d else f.d      # joints between the courses
    for x in (-.18, .36): f.d = np.where((np.abs(f.ax[2] - (2.72 if x > 0 else .92)) < (.46 if x > 0 else .28)) & (f.ax[1] < 1)[None, :, None], np.maximum(f.d, F4(.014) - np.sqrt((f.ax[0][:, None, None] - F4(x)) ** 2 + np.minimum(f.d + F4(.008), 0) ** 2)), f.d).astype(F4)      # upright joints on the front
    def w(p):
        x, y, z = p.T; flat = smooth(.12, .02, np.abs(y - (front(0) + math.tan(PLATE[2]) * z))); a = 1. - .82 * flat * smooth(.50, .38, x) * smooth(-.82, -.70, x) * smooth(2.2, 2.3, z) * smooth(3.15, 3.05, z)      # the smooth panel over the plate
        a = a * (1 - .97 * smooth(.02, -.03, np.maximum(np.abs(x) - .41, np.abs(z - PLATE[3]) - .28)) * flat) * (1 - .45 * flat * smooth(.6, .4, x))
        back = smooth(1.05, 1.45, y + .35 * (z - 3.2) - .35 * smooth(.2, -.2, x)) * smooth(2.75, 3.25, z); a = a * (1 - .86 * back); a = a * (1 - .45 * smooth(1.9, 2.3, y)) * (1 - .6 * smooth(.50, .30, np.hypot(x - MAN[0], y - MAN[1])) * smooth(3.0, 3.1, z)); return a * (.08 + .92 * smooth(-.35, -.10, z - .34 * (y + .6)))      # smooth below the ground, which climbs 1.1 m to the back
    rough(f, w)
    for b, l in MAN_FEET: e(MAN + V(.045, 0, 0) + V(b * .788 + l * .616, -b * .616 + l * .788 + .02, -.072), (.13, .10, .07), .05)      # flat steps under his feet
    from women import blur; f.d = np.clip(f.d, -.12, .12); f.d = (.6 * f.d + .4 * blur(f.d, 1)).astype(F4); return f.mesh()

# ---- head: drawn over photo 13 (pixels of its double-size crop: 560 + x / 2, 100 + y / 2) on planes in front of the eyes ---------------------------
YAW, PITCH, ROLL = 6, 4, 17; EYES = V(1.15, 1.45, 4.955)
def axes():
    from arch_river import turn
    return turn(YAW, PITCH, ROLL)
def head(h=.012):
    from women import blur
    R = axes(); fw = -R[:, 1]; C13, rt, up, f13, foc, cx, cy, _ = cam('13')
    def S(x, y, o=0.):
        """The point of a crop pixel, o metres in front of the plane of the eyes."""
        d = f13 + rt * (560 + x / 2 - cx) / foc - up * (100 + y / 2 - cy) / foc; return C13 + d * ((EYES + fw * o - C13) @ fw) / (d @ fw)
    L = lambda u, b, v: EYES + R @ V(u, b, v)
    f = Field((.05, .72, 3.30), (1.95, 2.75, 5.65), h); t = lambda P, w, k=.02, sub=False, th=None, n=6: f.add(tube([S(*p) for p in P], np.array(w, float), None if th is None else np.array(th, float), fw, n=n), k, sub); e = lambda c, r, k=.03, sub=False: f.add(ell(c, r, R), k, sub)
    def lay(P, w, k=.01, sub=False, lift=.35):
        """A strand through the pixels P lying on what is there, lift x its half width above it."""
        from sdf import spline
        P = spline(np.array(P, float), 4); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w); os = np.arange(.45, -.75, -.01); out = []
        for x, y in P: q = np.array([S(x, y, o) for o in os]); i = np.nonzero(f.at(q) < 0)[0]; out.append(os[i[0]] if len(i) else np.nan)
        o = np.array(out); g = np.isfinite(o); o = np.interp(np.arange(len(o)), np.nonzero(g)[0], o[g]); o = np.convolve(np.pad(o, 2, mode='edge'), np.ones(5) / 5, 'valid'); f.add(tube([S(x, y, a + b * lift) for (x, y), a, b in zip(P, o, w)], w, n=2), k, sub)
    # skull with its smooth cap behind, face, beard as plain masses, cut to the outlines
    e(L(.06, .34, .06), (.46, .44, .50)); e(L(.0, .16, -.02), (.38, .22, .44), .08); e(L(-.32, .35, -.12), (.30, .34, .34), .1); f.add(tube([L(0, .32, -.35), V(1.0, 1.82, 4.0)], [.42, .48]), .1)
    f.add(tube([S(590, 640, -.24), S(560, 760, -.13), S(535, 900, -.09), S(550, 1080, -.03), S(600, 1250, .03), S(630, 1340, .03)], [.22, .27, .29, .26, .18, .10]), .08); f.add(tube([S(330, 760, -.30), S(330, 950, -.30), S(430, 1130, -.24)], [.22, .24, .20]), .1)
    f.add(tube([S(330, 420, -.30), S(230, 620, -.30), S(230, 800, -.34)], [.24, .22, .20]), .08); f.add(tube([S(420, 330, -.20), S(560, 220, -.14), S(690, 190, -.14)], [.15, .17, .17]), .06)
    f.d = np.clip(f.d, -.3, .3); trim(f, .03)
    X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; f.d = f.d + (blur(f.d, 8) - f.d) * smooth(.30, .50, (X - EYES[0]) * R[0, 1] + (Y - EYES[1]) * R[1, 1] + (Z - EYES[2]) * R[2, 1]).astype(F4)      # the cuts leave edges on the back of the skull
    # forehead, brow, eyes
    e(S(750, 275, -.05), (.27, .14, .155), .04); e(S(620, 275, -.06), (.15, .14, .10), .05); t([(545, 300, -.01), (590, 278, .05), (650, 300, .11), (712, 342, .135)], [.034, .050, .056, .046], .045); t([(752, 362, .13), (810, 338, .105), (870, 350, .05), (912, 390, -.05)], [.046, .052, .046, .034], .045)
    for (x, y), r in (((588, 372), 1.), ((812, 432), 1.)):
        e(S(x, y + 2, .035), (.108, .100, .078), .02, True); e(S(x, y, -.035), (.074, .070, .070), .006)
    t([(560, 296, .055), (640, 318, .105), (705, 352, .130)], [.010, .016, .012], .012); t([(765, 376, .125), (815, 356, .100), (880, 368, .040)], [.012, .015, .010], .012)      # the brow's hard lower edge
    t([(520, 366, .010), (555, 334, .050), (600, 328, .062), (645, 350, .055), (672, 384, .035)], [.010, .016, .018, .017, .010], .006); t([(535, 396, .010), (590, 414, .034), (655, 400, .032)], [.009, .013, .010], .012)
    t([(750, 412, .040), (785, 390, .058), (825, 390, .050), (872, 418, .005)], [.010, .017, .017, .012], .006); t([(762, 456, .030), (812, 484, .030), (866, 465, .002)], [.009, .013, .009], .012)
    for x, y in ((583, 368), (803, 428)): f.add(ell(S(x, y, .040), (.034, .045, .034), R), .004, True); f.add(ell(S(x + 5, y - 8, .025), (.012, .02, .012)), .003)      # iris bored, a point left standing
    t([(716, 352, .13), (724, 318, .06), (722, 292, .02)], [.012, .012, .006], .012, True); t([(746, 380, .10), (752, 340, .08), (748, 312, .03)], [.014, .014, .006], .012, True); t([(640, 250, .02), (720, 235, .03), (820, 262, .0)], [.007, .009, .007], .02, True)
    # nose, cheeks
    t([(742, 338, .06), (736, 362, .13), (724, 382, .175), (704, 400, .200)], [.052, .062, .072, .072], .035); e(S(742, 372, .135), (.052, .05, .040), .03); t([(690, 408, .195), (722, 420, .19)], [.050, .046], .03); e(S(652, 428, .115), (.062, .066, .050), .015); e(S(738, 452, .110), (.062, .066, .050), .015)
    for x, y in ((654, 440), (712, 464)): f.add(ell(S(x, y, .150), (.027, .055, .025), R), .008, True)
    e(S(868, 520, -.10), (.15, .13, .16), .06); t([(800, 480, .02), (860, 495, .0), (915, 470, -.08)], [.03, .04, .03], .05); t([(760, 500, .05), (800, 545, .035), (838, 600, .01)], [.010, .012, .008], .025, True)
    t([(640, 440, .08), (560, 410, .04), (500, 420, .0), (450, 470, -.03)], [.03, .045, .05, .04], .04)
    # mouth: a crying arch, dark inside
    t([(455, 600, .06), (530, 562, .07), (610, 543, .08), (680, 580, .07), (712, 615, .05)], [.020, .050, .062, .055, .024], .012, True); t([(520, 592, -.03), (600, 572, -.06), (695, 604, -.04)], [.055, .085, .065], .012, True)
    t([(530, 540, .10), (580, 522, .120), (630, 526, .125), (690, 560, .115), (722, 602, .09)], [.014, .022, .024, .022, .014], .010); t([(545, 612, .05), (605, 634, .09), (660, 650, .09), (705, 645, .06)], [.022, .040, .040, .022], .012); t([(535, 592, .02), (600, 570, .02), (680, 588, .02), (716, 618, .0)], [.016, .042, .046, .022], .008, True, [.10, .17, .17, .10])
    # moustache and its curls
    t([(672, 494, .125), (600, 478, .14), (535, 492, .145), (470, 527, .14), (425, 565, .12), (405, 615, .10), (432, 640, .11)], [.034, .048, .050, .048, .042, .036, .022], .012); t([(470, 470, .08), (420, 510, .07), (380, 565, .05), (350, 600, .03)], [.03, .04, .04, .02], .012)
    t([(700, 505, .125), (748, 532, .13), (778, 575, .125), (815, 630, .10), (838, 685, .075), (815, 728, .075), (768, 728, .09)], [.030, .046, .046, .042, .038, .036, .022], .012); f.add(ell(S(797, 688, .10), (.018, .04, .018), R), .006, True)
    # chin locks
    t([(500, 600, .13), (482, 640, .15), (505, 690, .165), (560, 715, .15), (602, 690, .13)], [.026, .040, .050, .048, .030], .012); f.add(ell(S(545, 660, .17), (.020, .05, .030), R), .008, True)
    t([(505, 655, .14), (430, 668, .13), (360, 712, .10), (300, 765, .05), (255, 806, .0)], [.040, .056, .056, .048, .030], .012); t([(330, 815, .06), (420, 760, .10), (520, 772, .12), (600, 800, .10)], [.020, .038, .040, .022], .02, True)
    t([(640, 670, .10), (655, 740, .10), (640, 820, .10), (680, 880, .09)], [.040, .040, .036, .030], .015); t([(700, 690, .08), (690, 740, .09), (655, 800, .11)], [.030, .032, .02], .012); e(S(735, 790, .03), (.050, .08, .085), .02, True)
    t([(790, 740, .03), (770, 830, .02), (740, 920, .03), (735, 1000, .02)], [.035, .040, .040, .035], .02)
    # beard: locks that run together in the tip, carved into the plain mass, and a few thick waves on it
    sl, (X, Y, Z) = f.box(S(500, 1320) - .9, S(500, 800) + (.9, .9, .35), 0); I = np.nonzero(np.abs(f.d[sl]) < .16); p = np.stack([np.broadcast_to(a, f.d[sl].shape)[I] for a in (X, Y, Z)], 1); q = pix(C13, rt, up, f13, foc, cx, cy, p); x, y = (q[:, 0] - 560) * 2, (q[:, 1] - 100) * 2
    r = np.hypot(x - 650, y - 1500); th = np.arctan2(x - 650, 1500 - y) + .10 * np.sin(r / 62 + 1.5 * np.sin(x / 90)) + .05 * np.sin(r / 31 + x / 70); c = np.abs(np.sin(th * 9.5 + .5)); w = smooth(790, 880, y) * smooth(1400, 1300, y) * smooth(150, 280, x) * smooth(860, 780, x); g = f.d[sl]; g[I] += (w * (.060 * (1 - c ** .6) - .022) * np.clip(r / 330, .5, 1.2) + w * .018 * np.sin(r / 40 + 6 * th)).astype(F4); f.d[sl] = g
    for P, w in (([(320, 830), (400, 895), (415, 985), (500, 1065), (515, 1170), (600, 1275)], [.02, .050, .058, .055, .045, .015]), ([(450, 805), (520, 880), (505, 975), (590, 1050), (585, 1160), (635, 1270)], [.02, .052, .060, .058, .046, .015]), ([(585, 830), (640, 905), (620, 985), (700, 1060), (680, 1160), (650, 1270)], [.02, .048, .056, .056, .046, .015]),
                 ([(300, 930), (335, 1020), (410, 1080), (430, 1170), (520, 1250), (590, 1300)], [.02, .046, .052, .048, .040, .015]), ([(700, 880), (745, 950), (730, 1030), (765, 1100), (725, 1190), (670, 1270)], [.02, .044, .052, .050, .042, .015]), ([(655, 1090), (630, 1160), (600, 1210)], [.02, .036, .012]), ([(395, 1010), (330, 1100), (350, 1160)], [.02, .034, .012])): lay(P, w)
    for P, w in (([(400, 850), (460, 930), (465, 1010), (540, 1090), (555, 1190)], .020), ([(550, 850), (575, 930), (560, 1010), (640, 1080), (630, 1180)], .020), ([(660, 890), (680, 960), (670, 1010), (735, 1080), (700, 1170)], .019), ([(345, 940), (375, 1040), (455, 1100), (475, 1190)], .018)): lay(P, [w * .4, w, w, w * .4], .012, True, .1)
    # hair: lumps over the forehead, locks blown to the viewer's left, big loops beside the cheek
    for P, w in (([(500, 215, .02), (498, 170, .05), (540, 140, .08), (585, 160, .10), (600, 205, .10)], [.035, .050, .056, .052, .030]), ([(600, 170, .06), (640, 130, .08), (640, 90, .06), (680, 65, .06), (712, 100, .09), (690, 140, .10)], [.04, .050, .050, .052, .046, .026]), ([(700, 140, .08), (735, 112, .07), (775, 110, .08), (795, 145, .09)], [.04, .044, .040, .028]),
                 ([(770, 160, .05), (830, 165, .06), (880, 180, .06), (925, 215, .03), (945, 262, .01)], [.04, .050, .052, .050, .032]), ([(520, 220, -.02), (560, 190, .0), (620, 170, .0)], [.05, .06, .06]), ([(600, 215, .03), (700, 175, .05), (800, 185, .04), (880, 225, .0)], [.04, .05, .05, .04]), ([(915, 235, -.10), (925, 330, -.15), (930, 450, -.20), (915, 570, -.20), (890, 650, -.18)], [.05, .06, .06, .056, .04]),
                 ([(500, 285, -.02), (430, 275, -.02), (350, 262, -.05), (300, 235, -.07), (320, 215, -.07)], [.045, .055, .055, .050, .03]), ([(400, 270, -.08), (300, 270, -.10), (225, 265, -.12), (205, 285, -.12)], [.05, .056, .056, .035]), ([(480, 340, -.02), (400, 330, -.05), (330, 340, -.08), (285, 345, -.10)], [.04, .05, .048, .03]),
                 ([(440, 400, .0), (390, 395, -.02), (350, 430, -.02), (330, 480, -.04)], [.035, .046, .044, .028]), ([(340, 380, -.09), (260, 372, -.12), (222, 420, -.12), (255, 470, -.10), (320, 480, -.07)], [.04, .048, .048, .046, .028]), ([(410, 470, .0), (330, 490, -.03), (240, 500, -.10), (190, 485, -.14)], [.04, .048, .046, .028]),
                 ([(250, 780, -.12), (150, 740, -.14), (120, 640, -.15), (120, 560, -.15), (185, 525, -.14), (255, 530, -.11), (262, 620, -.10), (255, 700, -.09), (190, 730, -.07)], [.04, .070, .070, .060, .060, .066, .070, .070, .050]), ([(300, 520, -.05), (340, 580, -.04), (325, 660, -.06), (290, 720, -.08)], [.04, .05, .045, .03]), ([(20, 690, -.18), (45, 740, -.14), (30, 850, -.12)], [.07, .08, .05])): t(P, np.array(w) * 1.08, .013)
    for x, y, o in ((290, 432, -.04), (195, 610, -.05), (545, 175, .15), (660, 135, .15), (835, 205, .10)): f.add(ell(S(x, y, o), (.030, .06, .036), R), .012, True)
    f.add(ell(S(185, 625, -.06), (.03, .09, .10), R), .015, True)
    def w(p):      # hair and beard broken, the face calmer
        l = (p - EYES) @ R; return (.32 - .24 * smooth(.25, .40, l[:, 1])) - .22 * smooth(1.15, .85, np.hypot(l[:, 0] / .40, (l[:, 2] + .02) / .33)) * smooth(.3, .1, l[:, 1])
    rough(f, w, 1.6); f.d = np.clip(f.d, -.08, .08); f.d = (.5 * f.d + .5 * blur(f.d, 1)).astype(F4); return f.mesh()

# ---- the bronze man: 1 m, clothed ----------------------------------------------------------------------------------------------------------------
def man(h=.0065):
    """A grown man in a wide step to the viewer's right, forearms before the chest, looking up at the giant; cloth wound round him from the waist to above the knees."""
    f = Field(MAN + (-.50, -.42, -.06), MAN + (.52, .42, .98), h); a = math.radians(38); fr, le = V(math.cos(a), -math.sin(a), 0), V(math.sin(a), math.cos(a), 0)      # where he faces; his left
    P = lambda b, l, z: MAN + fr * b + le * l + V(0, 0, z); t = lambda Q, w, k=.02, th=None, nr=None, **q: f.add(tube([P(*p) for p in Q], np.array(w, float), None if th is None else np.array(th, float), nr, n=8), k, **q); Rm = np.stack([fr, le, V(0, 0, 1)], 1); e = lambda c, r, k=.02, **q: f.add(ell(P(*c), r, Rm), k, **q)
    hip, chest = (-.015, .0, .475), (.03, 0, .69)
    for (kx, kl, kz), (ax, al), g in (((-.115, -.07, .265), (-.235, -.075), 1), ((.150, .065, .270), (.200, .075), -1)):      # right leg behind, left leg in front: knee, ankle
        t([(hip[0], g * -.05, .46), ((hip[0] + kx) / 2 + .01, g * -.062, .37), (kx, kl, kz)], [.064, .058, .040]); t([(kx, kl, kz), (kx * .72 + ax * .28 - .012, kl, .19), (kx * .3 + ax * .7, (kl + al) / 2, .10), (ax, al, .05)], [.038, .040, .028, .022]); e((kx + .012, kl, kz), (.030, .030, .036))
        t([(ax - .022, al, .022), (ax + .02, al, .034), (ax + .07, al, .020), (ax + .115, al, .012)], [.022, .026, .028, .020], .012, [.022, .026, .018, .011], V(0, 0, 1))
    e((-.005, 0, .50), (.066, .088, .070)); t([(-.005, 0, .50), (.005, 0, .58), (.02, 0, .67), (.02, 0, .755)], [.078, .076, .104, .098], .03, [.060, .056, .070, .058], fr); e((.055, .042, .705), (.034, .044, .034)); e((.055, -.042, .705), (.034, .044, .034))      # trunk
    t([(.012, 0, .77), (.030, 0, .825)], [.042, .036])
    for g in (1, -1):
        sh = (.015, g * .118, .745); el = (.055, g * .165, .605); e(sh, (.044, .046, .046)); t([sh, ((sh[0] + el[0]) / 2, g * .150, .68), el], [.036, .036, .028]); wr = (.150, g * .02, .655 + g * .022); t([el, ((el[0] + wr[0]) / 2 + .02, g * .10, .628 + g * .010), wr], [.029, .031, .021]); e((.155, g * -.012, .665 + g * .024), (.026, .038, .024)); e((.165, g * -.04, .672 + g * .024), (.018, .026, .018))
    # head thrown back and turned to his left, to the giant
    u = unit(EYES - P(.03, 0, .88)); s = unit(np.cross(V(0, 0, 1), u)); w = np.cross(u, s); H = P(.040, .004, .885); Rh = np.stack([u, s, w], 1); E = lambda b, l, z, r, k=.008, **q: f.add(ell(H + Rh @ V(b, l, z), r, Rh), k, **q)
    E(-.008, 0, .014, (.060, .048, .054)); E(.024, 0, -.028, (.034, .036, .038), .02); E(.058, 0, -.006, (.013, .008, .018)); E(.046, 0, -.050, (.016, .018, .012)); E(.048, 0, .014, (.010, .030, .008)); E(.052, 0, -.034, (.008, .015, .006))
    for g in (1, -1): E(.056, g * .016, .001, (.010, .009, .006), .004, sub=True); E(0, g * .049, -.006, (.013, .006, .017), .004)
    E(-.014, 0, .024, (.062, .053, .053), .004)      # short hair, a cap of its own edge
    # the cloth: one closed cone from the waist over both thighs, wound over to one side
    lo, hi = P(-.40, -.40, .26), P(.40, .40, .60); c0, c1 = P(-.012, 0, .575), P(.018, -.002, .285)
    def wrap(X, Y, Z):
        q = np.clip((F4(c0[2]) - Z) / F4(c0[2] - c1[2]), 0, 1.2); x, y = X - (F4(c0[0]) + q * F4(c1[0] - c0[0])), Y - (F4(c0[1]) + q * F4(c1[1] - c0[1])); b, l = x * F4(fr[0]) + y * F4(fr[1]), x * F4(le[0]) + y * F4(le[1]); th = np.arctan2(l, b)
        A, B = .080 + .125 * q ** .75, .098 + .030 * q; r = np.sqrt((b / A) ** 2 + (l / B) ** 2); d = (r - 1) * np.minimum(A, B) * .85 - (.0095 * np.sin(9 * th + 2.6 * q + 1.2 * np.sin(2 * th)) * smooth(.05, .7, q) + .003 * np.sin(17 * th - 3 * q)); hem = F4(c1[2]) + .014 * np.sin(2 * th + .6) + .006 * np.sin(9 * th); return np.maximum(d, np.maximum(hem - Z, Z - F4(c0[2])) * .9).astype(F4)
    f.add((np.minimum(lo, hi), np.maximum(lo, hi), wrap), .006)
    t([(.085, .0, .570), (.05, .080, .572), (-.02, .100, .574), (-.085, .05, .575), (-.09, -.05, .575), (-.03, -.100, .573), (.05, -.080, .571), (.085, 0, .570)], [.013] * 8, .006); t([(.088, .025, .568), (.112, .036, .50), (.142, .040, .42), (.155, .040, .345)], [.014, .024, .030, .026], .006, [.010, .012, .013, .010], fr)      # rolled edge at the waist, the free end hanging in front
    t([(-.05, .098, .555), (.03, .096, .49), (.12, .05, .43)], [.006, .010, .006], .008); t([(.06, -.085, .55), (.09, -.06, .47), (.14, -.05, .37)], [.006, .010, .007], .008)
    return f.mesh()

def plate():
    """Plain slab standing 4 cm out of the rock."""
    w, h, l, z = PLATE; b = V(0, math.sin(l), math.cos(l)); n = V(0, -math.cos(l), math.sin(l)); P = [V(0, 0, z) + V(1, 0, 0) * w / 2 * i + b * h / 2 * j + n * k for k in (-.06, 0.) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return np.array(P), np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

def stone(skin=.012):
    """Rock and head as one closed skin."""
    import openvdb; from women import keep_big
    P = [rock(), head()]; lo = V(-2.5, -1.8, -1.5 - skin / 2); n = np.ceil((V(2.55, 3.4, 5.65) - lo) / skin).astype(int); G = [openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.) for v, q in P]; out = openvdb.FloatGrid(background=3.)
    for k in range(0, n[2], 64):
        D = np.full((n[0], n[1], min(64, n[2] - k)), 3, F4); d = np.empty_like(D)
        for g in G: g.copyToArray(d, ijk=(0, 0, k)); D = np.minimum(D, d) - np.clip(1.5 - np.abs(D - d), 0, None) ** 2 / 6
        np.maximum(D, (-(k + np.arange(D.shape[2]) - .5))[None, None].astype(F4), out=D); out.copyFromArray(np.clip(D, -3, 3), ijk=(0, 0, k))
    v, q = out.convertToQuads(0.); return keep_big(v * skin + lo, q)

# ---- pictures -----------------------------------------------------------------------------------------------------------------------------------
SUN = {'03': (-.10, -.55, .83), '13': (-.62, -.62, .47), '12': (-.75, -.55, .35), '05': (-.2, .4, .5), '00': (-.35, -.80, .48), '37': (-.60, -.65, .47)}
BOX = {'13h': (560, 100, 1080, 800), '03h': (640, 170, 1060, 810), '00h': (420, 510, 980, 1230), '37s': (170, 320, 500, 740), '12s': (310, 25, 500, 324), '05s': (200, 80, 760, 780), '03s': (0, 150, 1200, 1650)}      # crops of the photos' pictures
def view(k, W=900, H=1200):
    from women import aimed
    if k in CAMS: return cam(k), (0, 0, *CAMS[k][7:])
    if k in BOX: return cam(k[:2]), BOX[k]
    e, a, f = dict(walk=((1.0, -6.4, .3), (.35, .8, 2.75), 1050), head=((-.2, -5.2, .5), (1.05, 1.3, 4.6), 3300), left=((-6.5, -4.0, .4), (.2, 1, 2.7), 1300), right=((7, -3.4, .5), (.5, 1, 2.7), 1300), man=((.6, -4.6, 1.6), (-.45, .45, 3.7), 3900))[k]; return aimed(e, a, f, W, H), (0, 0, W, H)
def draw(M, k, high=1000, col=None):
    """uint8 RGB of the joined pieces M (v, triangles or quads) through view k, with sun and shadow; a photo's camera shows the photo's crop."""
    import arch_out as o
    (C, rt, up, fw, f, cx, cy, _), (x0, y0, x1, y1) = view(k); s = high / (y1 - y0); H, W = 2 * cy, 2 * cx; v, q = M
    im = o.picture(None, v, q, C, C + fw * 8, H * 8 / f, round(H * s), W / H, col=col, sun=SUN.get(k[:2], (-.45, -.6, .66))); return im[round(y0 * s):round(y0 * s) + high, round(x0 * s):round(x1 * s)]
MID = EYES + V(0, .15, -.25)
def big(p, g=5., back=False):
    """The head g times as large, the rest pushed outwards by the same step, so that thinning and texture leave the head more; back: undone."""
    d = np.asarray(p, float) - MID; r = np.linalg.norm(d, axis=1, keepdims=True); a = .8 * (g - 1); s = np.where(r < .8 * g, r / g, r - a) if back else np.where(r < .8, g * r, r + a); return MID + d / np.maximum(r, 1e-9) * s
NEAR, FAR = (29000, 5400), (3300, 650)      # triangles of stone and bronze
def thin(P, count):
    """The clay pieces with at most count triangles; the stone thinned with its head enlarged."""
    import arch_out as o; (v, q), (bv, bq), pl = P; f = o.tris(q); _, g, i = o.reduce(big(v), f, count[0]); bw, bg, j = o.reduce(bv, o.tris(bq), count[1]); return [(v[i], g), (bv[j], bg), (pl[0], o.tris(pl[1]))]
# ---- colours ------------------------------------------------------------------------------------------------------------------------------------
lin = lambda *c: ((np.array(c) / 255 + .055) / 1.055) ** 2.4
def lime(p, nz, hollow):
    """Linear colour of the weathered limestone at points p (work frame); nz = how far it faces up, -1 to 1; hollow 0 open to 1 deep. Also the pores, 0 to 1."""
    from women import noise
    p = np.asarray(p, 'f4'); N = lambda f, k: noise(p, (f,) * 3 if np.isscalar(f) else f, k); a, b, c, d = N(.9, 1), N(3.5, 2), N(13, 3), N(48, 4); mix = lambda x, y, t: x + (y - x) * np.clip(t, 0, 1)[:, None]; x, y, z = p.T
    h = np.hypot(*(p - EYES)[:, :2].T); fresh = smooth(1.1, .7, h) * smooth(3.5, 3.8, z); col = mix(lin(172, 168, 158), lin(190, 178, 153), .30 + .45 * fresh + .25 * a + .30 * smooth(.2, -.5, nz)) * (1 + .11 * b + .11 * c + .09 * d)[:, None]
    col = mix(col, lin(176, 154, 122) * (1 + .08 * c + .06 * d)[:, None], .85 * smooth(.70, .62, z + .02 * c))      # the lower course is another, browner stone
    old = smooth(1.2, 2.0, y) * (1 - .8 * fresh); top = smooth(.35, .85, nz)
    grey = smooth(.05, .75, .70 * top + .60 * old + .26 * b + .28 * c + .18 * d + .02); col = mix(col, lin(108, 106, 95), .78 * grey)      # lichen: tops, back
    col = mix(col, lin(62, 61, 54), .75 * smooth(.35, .95, .50 * top + .48 * old + .35 * c + .38 * d + .15 * a)); col = mix(col, lin(132, 118, 66), .50 * smooth(.45, .9, .60 * top + .42 * b + .30 * c) * smooth(3.6, 4.0, z))      # its dark specks; yellow on hair and shoulder
    run = noise(p, (9, 9, .7), 5) + .5 * noise(p, (28, 28, 1.6), 6); col = mix(col, lin(104, 98, 86), .62 * smooth(.25, 1.0, run + .25 * b) * smooth(.7, .3, np.abs(nz)) * (1 - .7 * fresh))      # rain
    pore = smooth(.62, .95, noise(p, (38, 38, 38), 7)) * smooth(-.35, .5, b + .4 * a) * (1 - .6 * fresh) * smooth(.95, .6, np.abs(nz)); col = mix(col, lin(70, 62, 50), .75 * pore); return mix(col, lin(58, 51, 41), .88 * np.clip(hollow, 0, 1) ** .9).clip(.01, .9), pore
def gold(hollow, grain): return lin(166, 136, 88) * (1 + .06 * grain)[:, None] * (1 - .72 * np.clip(hollow, 0, 1))[:, None]      # the rubbed golden bronze, brown in the folds
srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, None) ** (1 / 2.4) - .055)
def painted(P):
    """sRGB 0 to 255 per point of stone, bronze and plate, without a bake; and the smooth normals."""
    import arch_out as o; M = join([(v, o.tris(q)) for v, q in P]); n = o.normals(*M); s = o.shade(*M, n, .03); k = np.cumsum([0] + [len(v) for v, _ in P]); c = np.empty_like(M[0], float)
    c[:k[1]] = lime(M[0][:k[1]], n[:k[1], 2], s[:k[1]])[0]; c[k[1]:k[2]] = gold(s[k[1]:k[2]], np.zeros(k[2] - k[1])); c[k[2]:] = lin(214, 211, 204); return srgb(c) * 255, n, k
def far():
    """The light version: one closed-piece mesh with colours at its points."""
    import arch_out as o; P = [(v.astype(float), o.tris(q)) for v, q in load()]; c, n, k = painted(P); out = []
    for i, ((v, f), m) in enumerate(zip(P, (*FAR, 12))):
        if i < 2: _, g, near = o.reduce(big(v, 2.5) if i == 0 else v, f, m); C, N = (np.stack([o.spread(x, f, 6) for x in a[k[i]:k[i + 1]].T], 1)[near] for a in (c, n)); v = v[near]
        else: g, C, N = f, c[k[i]:], n[k[i]:]
        v, g, C, N = o.used(v, g, C, N); assert o.closed(g) and o.volume(v, g) > 0, i; out.append((v, g, C, N))
    v, f = join([(a, b) for a, b, *_ in out]); C, N = (np.vstack([x[i] for x in out]) for i in (2, 3)); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
    np.savez_compressed(HERE / 'cache/adamastor_far.npz', v=place(v).astype('f4'), f=f.astype('i4'), col=np.clip(np.rint(C), 0, 255).astype('u1'), n=np.rint((place(N + CENTRE)) * 127).astype('i1')); print('FAR', len(f), 'triangles'); return v, f, C, N

# ---- the build in Blender: sculpt.run bakes figures of about 1 m with cells of 2 to 3.5 mm, so the stone goes in at a quarter of its size -------------
SIZE = dict(adamastor_stone=(.0, 29000, 2048), adamastor_bronze=(.0, 5400, 1024)); PITS = {}; HEAD, LIFT = 1.7, V(0, 0, 2.4)
def to_bake(name, p): return (big(p, HEAD) + LIFT) / 4 if name == 'adamastor_stone' else p - MAN + V(0, 0, .06)
def from_bake(name, p): return big(np.asarray(p, float) * 4 - LIFT, HEAD, True) if name == 'adamastor_stone' else p + MAN - V(0, 0, .06)
def _figure(name, m): import types; m = (to_bake(name, m[0].astype(float)), m[1]); return types.SimpleNamespace(parts=lambda low=False: [m], extra=[], marks={}, fold=(0., 0., 0.))
def adamastor_stone(h): return _figure('adamastor_stone', load()[0])
def adamastor_bronze(h): return _figure('adamastor_bronze', load()[1])
def patina(name, ao, mid, line, e60, e130, up, *_):
    import women; P, at = women.texels(name, ao.shape[0]); ss = lambda a, b, q: smooth(a, b, q[at]); hollow = np.clip(.40 * ss(.60, .15, ao) + .75 * ss(.70, .25, mid) + .35 * ss(.75, .30, line), 0, 1); c = np.full((*ao.shape, 3), .4, 'f4'); r = np.full(ao.shape, .9, 'f4'); m = np.zeros_like(r); g = np.clip((e130[at] - .5) / .14, -2, 2)
    if name == 'adamastor_stone': c[at], pore = lime(from_bake(name, P), up[at] * 2 - 1, hollow); r[at] = np.clip(.88 + .02 * g, .8, .95); PITS[name] = np.zeros_like(r); PITS[name][at] = pore
    else: c[at] = gold(hollow, g); r[at] = np.clip(.36 + .05 * g + .25 * hollow, .3, .75); m[at] = .9 * (1 - .6 * hollow)
    return c, r, m
def unplace(q): a = math.radians(PLATE_AZ - 180); q = np.asarray(q, float); return np.stack([q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2]], 1) + CENTRE
def paint():
    """Paint again from the masks of the last bake, without Blender: python3.13 parts/statues/adamastor.py paint. The far version too."""
    global from_bake
    import women; keep, from_bake = from_bake, lambda name, p: unplace(p)      # cache/adamastor_stone.npz lies in its final place already
    for n in SIZE: women.patina = lambda name, ao, mid, line, e60, e130, up, *_: patina(name, ao, mid, line, e60, e130, up); women.repaint(n)
    from_bake = keep; far()
def plate_tex(w=768, h=528):
    """White slab with engraved lines nobody can read: strokes of random length, a broader heading."""
    import geo; r = np.random.default_rng(4); ink = np.zeros((h, w), 'f4')
    for y, x0, x1, t in [(70, 140, 520, 34), (122, 160, 430, 16)] + [(y, 250 + 25 * (i % 3), 690 - 60 * (i % 2), 11) for i, y in enumerate((210, 245, 280, 315, 370, 405))] + [(462, 440, 680, 12)]:
        x = x0
        while x < x1:
            if r.random() > .14: k = max(2, t // 6); ink[y:y + t, x:x + k] = 1; j = y + int(r.integers(0, t - k)); ink[j:j + k, x:x + int(t * .55)] = 1
            x += int(t * r.uniform(.62, .95))
    f = geo.fbm(h, w, 2., 3); f = (f - f.mean()) / f.std(); c = lin(216, 213, 206) * (1 + .025 * f[..., None]) * (1 - .34 * ink[..., None]); geo.save_tex('adamastor_plate', c, True, 84); geo.save_tex('adamastor_plate_n', geo.nmap(-.002 * ink, PLATE[0] / w, PLATE[1] / h), False, 84); geo.save_tex('adamastor_plate_orm', np.stack([np.ones((h, w)), .62 + .04 * f, np.zeros((h, w))], -1), False, 80)
    v, q = plate(); uv = np.zeros((len(q), 4, 2)); uv[:] = .02; uv[1] = [(0, 0), (1, 0), (1, 1), (0, 1)]; i = [0, 1, 2, 0, 2, 3]; return v, q[:, i].reshape(-1, 3), uv[:, i].reshape(-1, 3, 2)
def bake():
    import geo, sculpt, figures, tex
    for name, s in SIZE.items():
        figures.ELSEWHERE[name] = 'adamastor'; sculpt.run(name, *s); f = geo.CACHE / f'{name}.npz'; d = dict(np.load(f)); d['v'] = place(from_bake(name, d['v'])).astype('f4'); np.savez_compressed(f, **{k: d[k] for k in ('v', 'f', 'uv')})
        me = sys.modules['adamastor'].PITS.get(name)
        if me is not None: geo.save_tex(name + '_n', tex.pitted(np.load(geo.CACHE / 'masks' / f'{name}.npz')['n'], me, .0035, .004), False, 80)
    v, f, uv = plate_tex(); np.savez_compressed(geo.CACHE / 'adamastor_plate.npz', v=place(v).astype('f4'), f=f.astype('i4'), uv=uv.astype('f4')); far()
    n = sum(len(np.load(geo.CACHE / f'adamastor_{k}.npz')['f']) for k in ('stone', 'bronze', 'plate')); mb = sum(x.stat().st_size for x in geo.TEX.glob('adamastor_*.webp')) / 1e6; print('ADAMASTOR', n, 'triangles, textures', round(mb, 2), 'MB', flush=True); assert n <= 35000 and mb < 2, 'over the limit'
TEST = V(0, -25, 1.6)      # the test scene stands in the open middle of Rossio and above its floor: at the origin one camera stood under the floor (black picture); 12's own height, .39, lies under the grass slope of this scene, so p12 stands higher
def test():
    """test_adamastor/part.blend: the figure on a bank that climbs 1.1 m to its back, its foot at the origin."""
    import bpy, geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_adamastor'); bpy.context.scene.collection.children.link(coll)
    for k in ('stone', 'bronze', 'plate'): n = f'adamastor_{k}'; d = np.load(geo.CACHE / f'{n}.npz'); me = geo.mesh(n, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=30 if k == 'plate' else 180); me.materials.append(geo.material(n, *(geo.load_tex(n + x, not x) for x in ('', '_n', '_orm')))); geo.obj(n, me, coll, loc=tuple(TEST))
    b = np.array([(-12, -12, -1.4), (12, -12, -1.4), (12, -1.6, 0), (-12, -1.6, 0), (12, 1.6, 1.1), (-12, 1.6, 1.1), (12, 12, 1.6), (-12, 12, 1.6)]); geo.obj('test_bank', geo.mesh('test_bank', [dict(v=place(b + CENTRE), f=[(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], uv=np.zeros((3, 4, 2)))]), coll, geo.material('test_bank', color=(.12, .13, .07), rough=1.), tuple(TEST))
    (HERE / 'test_adamastor').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_adamastor' / 'part.blend'), relative_remap=True)
def shots():
    """Five pictures: from 6 m at eye height, the head as in 13, the front as in 03, the side as in 12, from behind."""
    out = {}
    for k, eye, at, mm in (('eye6', (1.0, -6.4, .3), (.35, .8, 2.75), 30), ('p13', CAMS['13'][:3], (.75, 1.2, 4.35), 100), ('p03', CAMS['03'][:3], (.4, .8, 2.6), 60), ('p12', (12.15, 2.69, 3.0), (.5, 1.0, 2.8), 48), ('back', (-3.5, 8.6, 1.6), (.4, 1.0, 2.9), 40)):
        e, a = place([eye, at]); g = lambda q: ','.join(f'{x:.3f}' for x in q); out[k] = [f'--pos={g(e + TEST)}', f'--look={g(a + TEST)}', '--mm', str(mm), '--res', '1000x1250']
    return out

def join(P): n = np.cumsum([0] + [len(v) for v, _ in P]); return np.vstack([v for v, _ in P]), np.vstack([np.asarray(q) + i for (_, q), i in zip(P, n)])
def load(): z = np.load(HERE / 'cache/clay_adamastor.npz'); return [(z['v'], z['q']), (z['bv'], z['bq']), (z['pv'], z['pq'])]

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'look':
        import women; P = load(); P = thin(P, NEAR) if 'thin' in a else [(v, __import__('arch_out').tris(q)) for v, q in P]; im = [draw(join(P), k, 900, painted(P)[0] if 'paint' in a else None) for k in a[2:] if k not in ('thin', 'paint')]; im = np.hstack(im); women.png(a[1], np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]))
    elif a[0] == 'part': np.savez(a[2], **dict(zip('vq', dict(rock=rock, head=head, man=man, mass=lambda: mass().mesh())[a[1]]())))
    elif a[0] == 'clay':
        s, b, p = stone(), man(), plate()
        for v, q in (s, b): e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); assert (np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)[1] % 2 == 0).all(), 'open edges'
        np.savez(HERE / 'cache/clay_adamastor.npz', v=s[0].astype('f4'), q=s[1].astype('i4'), bv=b[0].astype('f4'), bq=b[1].astype('i4'), pv=p[0].astype('f4'), pq=p[1].astype('i4')); print('CLAY', len(s[1]), len(b[1]), 'quads', s[0].min(0).round(2), s[0].max(0).round(2))
    elif a[0] == 'far': far()
    elif a[0] == 'paint': paint()
    elif a[0] in ('all', 'shots'):      # one job in Blender's queue; the clay must be there. `shots`: only the test scene and its pictures again
        import adamastor as me, runpy
        if a[0] == 'all': me.bake()
        me.test(); (HERE / 'cache/adamastor_look').mkdir(parents=True, exist_ok=True)
        for k, args in me.shots().items(): sys.argv = ['blender', '--', '--parts', 'statues/test_adamastor', '--out', str(HERE / f'cache/adamastor_look/{k}.png'), *args]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()      # render.py holds the render lock until closed
    elif a[0] == 'check':
        p = np.random.default_rng(0).uniform(-2, 5, (9999, 3)); assert np.abs(from_bake('adamastor_stone', to_bake('adamastor_stone', p)) - p).max() < 1e-6; q = place(V(0, -9, 0) + CENTRE)[0]; assert abs(math.degrees(math.atan2(q[0], q[1])) % 360 - PLATE_AZ) < 1e-6, q
        assert np.abs(big(big(p), back=True) - p).max() < 1e-6; u, f = plate(); w = u[f[:, :3]]; assert (np.einsum('ij,ij->i', np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), w.mean(1) - u.mean(0)) > 0).all(); print('ok')
