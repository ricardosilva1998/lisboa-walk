# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Temperance (`mon_temperance`), the seated stone woman at the north-east corner of the Dom Pedro IV monument (parts/monument/WOMEN.md): clay by the method of her sisters (women.py, fortitude.py):
a plain clothed mass cut to the outlines of two photos, long folds traced in photo pixels, what is bare or hard in finer fields, everything one closed skin. Photos: 281 (front), 247 (her right side), 268 (face).
Frame: she faces -Y, +X is her left, z 0 = top of the seat block. Metres at her real size. Build: women.py -- all mon_temperance. Look (no Blender): python3.13 parts/statues/temperance.py quick out.npz | clay"""
import sys
import numpy as np
import women
from women import slab, blur, outline, finer, keep_big, HERE
from sdf import Field, ell, tube, unit, smooth, V

EYE = V(-.030, -.478, 2.217)      # between her eyes
def eyes():
    """Cameras in her frame, solved together on the block's corners, the pier's top and nose, chin and toe (within 1 to 3 cm where she sits)."""
    c = women.cam271([-0.2367, -7.4543, -0.8358, 0.0238, 0.2832, -0.0494, 8.8236]); d = women.cam271([-4.9837, -5.8159, -0.6373, 0.7696, 0.2284, -0.0158, 8.8238]); return {'281': c, '247': (*d[:6], 1440., d[7])}
OUT281 = [(820, 100), (1150, 100), (1160, 715), (1280, 755), (1380, 830), (1430, 930), (1490, 1040), (1600, 1220), (1670, 1370), (1620, 1500), (1655, 1620), (1645, 1800), (1690, 2000), (1650, 2160), (1660, 9000),
          (440, 9000), (425, 2150), (450, 1900), (490, 1700), (430, 1650), (420, 1550), (455, 1400), (510, 1260), (530, 1150), (530, 1000), (560, 850), (640, 765), (820, 700)]
OUT247 = [(480, 100), (850, 100), (800, 640), (830, 780), (945, 880), (985, 1000), (995, 1180), (1200, 1270), (1300, 1280), (1450, 1290), (1470, 1390), (1570, 1400), (1705, 1480), (1755, 1800), (1775, 2000), (1880, 2130), (1900, 9000),
          (330, 9000), (320, 2320), (260, 2000), (245, 1760), (300, 1640), (270, 1560), (255, 1300), (275, 1000), (320, 800), (470, 695)]

def mass(h=.010):
    """Her plain clothed form: tunic with short wide sleeves, mantle over the back, lap and legs."""
    f = Field((-.80, -2.0, -.03), (.80, .05, 2.05), h); t = lambda P, w, th=None, n=None, k=.06: f.add(tube(P, w, th, n), k); e = lambda c, r, k=.08, R=None: f.add(ell(c, r, R), k)
    f.add(slab(V(-.46, -.95, -.03), V(.46, .03, .84), .03), .03); f.add(slab(V(-.36, -.24, .75), V(.36, .03, 1.78), .08), .10)      # seat, cloth between her and the pier
    e((0, -.38, 1.56), (.29, .235, .36)); e((0, -.46, 1.20), (.33, .32, .30), .16); e((0, -.60, 1.02), (.36, .36, .16), .12)      # chest, belly, hips
    for g in (1, -1): e((g * .125, -.555, 1.555), (.120, .105, .115), .09); e((g * .265, -.33, 1.74), (.12, .15, .12), .10); t([(g * .31, -.33, 1.72), (g * .39, -.40, 1.56), (g * .40, -.50, 1.42)], [.13, .15, .145], [.12, .145, .15], V(1, 0, .3), .05)      # calm clothed chest, shoulders, sleeves to the elbow
    t([(0, -.28, 1.80), (0, -.35, 1.95)], [.13, .10], k=.09)
    t([(-.30, -.20, 1.80), (-.46, -.20, 1.45), (-.52, -.28, 1.12), (-.50, -.50, .95)], [.14, .17, .18, .17], [.07, .08, .10, .12], V(-.6, .8, 0), .06)      # the mantle down her back and round her right hip (247)
    t([(.34, -.22, 1.76), (.50, -.24, 1.45), (.535, -.28, 1.12), (.52, -.30, .86)], [.14, .20, .22, .17], [.07, .085, .085, .07], V(1, .2, 0), .06)      # her left sleeve: a wide pouch hanging behind the arm to below the hip (206)
    f.add(tube([(.435, -.585, 1.365), (.46, -.67, 1.305)], [.098, .104]), .012, sub=True); e((.45, -.56, .97), (.07, .10, .08), .05)      # it ends open above the bare forearm; on the thigh under the wrist the mantle is gathered in a knot
    for g in (1, -1): t([(g * .21, -.50, .93), (g * .29, -.95, .935), (g * .33, -1.31, .845)], [.20, .185, .165], k=.08); t([(g * .33, -1.32, .83), (g * .30, -1.44, .48), (g * .20, -1.55, .18)], [.165, .155, .15], k=.07)      # thighs, knees wide apart, shins: all under cloth
    t([(0, -.62, .95), (0, -1.02, .92), (0, -1.33, .80)], [.34, .36, .36], [.13, .12, .10], V(0, -.25, 1), .10)      # the lap between
    t([(0, -1.35, .82), (0, -1.46, .50), (0, -1.62, .15)], [.37, .42, .43], [.10, .09, .09], V(0, -1, .25), .10); e((0, -1.30, .30), (.48, .36, .30), .08)      # and the cloth across the shins
    for g in (1, -1): e((g * .30, -1.14, .62), (.185, .30, .34), .08)      # no gap between shin and seat
    e((-.50, -.66, .90), (.13, .20, .12), .06); t([(-.44, -.92, .86), (-.47, -1.02, .52), (-.45, -1.12, .22)], [.17, .20, .22], [.07, .07, .07], V(-1, 0, 0), .07); t([(.44, -.95, .86), (.47, -1.03, .52), (.46, -1.12, .16)], [.19, .22, .24], [.07, .07, .07], V(1, 0, 0), .07)      # the hip's bundle; the mantle on both sides of the shins
    f.d = blur(np.clip(f.d, -.08, .08), max(1, round(.022 / h / 1.7))); c = eyes(); outline(f, c['281'], OUT281, .035); g = f.like(); g.d = f.d.copy(); outline(g, c['247'], OUT247, .035); w = smooth(.16, -.04, f.ax[0])[:, None, None]; f.d = (f.d * (1 - w) + g.d * w).astype('f4'); del g
    f.d = blur(np.clip(f.d, -.08, .08), 1); e((0, -.42, 1.72), (.18, .15, .10), .06); X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; hem(f, X, Y, Z, c['247']); f.d = np.maximum(f.d, np.maximum(-Z, Y - np.float32(.012))).astype(np.float32); return f

HEM247 = [(-2000, -2000), (4000, -2000), (4000, 2120), (1800, 2125), (1600, 2145), (1300, 2145), (1000, 2125), (760, 2045), (650, 1890), (640, 1700), (-2000, 1700)]      # the mantle's lower edge on her right side (247): above it loose
def hem(f, X, Y, Z, cam, top=.36, n=30, deep=.030):
    """The tunic under the mantle as solid stone: all that lies under the mantle in front of the seat is filled down to the block, 2 cm behind the mantle's edge, and carved into small pleats that touch each other
    and spread a little where they lie on the block. No free-standing pleat, no hollow. On her right side the mantle's edge rises towards the seat as in 247."""
    k = int(round((top - f.lo[2]) / f.h)) + 1; u = np.minimum.accumulate(f.d[:, :, k - 1::-1], axis=2)[:, :, ::-1]; z = Z[:, :, :k]; a = np.arctan2(X, np.float32(-.95) - Y)      # u: the nearest mantle above each point
    e = smooth(.12, .30, X[:, :, :1]) * smooth(-1.62, -1.45, Y[:, :, :1])      # her left: grooves this deep were black gaps between white pegs in daylight, so there the skirt runs flush to the block with shallow folds
    u = u + np.float32(.022) * (1 - 1.2 * e) - np.float32(.030) * (1 - .7 * e) * smooth(.10, 0, z) + np.float32(deep) * (1 - .82 * e) * (1 - np.abs(np.sin(a * n + 1.1 * np.sin(a * 7 + 1) + .5 * np.sin(z * 9 + a * 5)))) + (Y > -.90)
    g = f.like(); g.d = f.d.copy(); outline(g, cam, HEM247, .012); w = (smooth(-.20, -.34, X) * smooth(-.93, -1.0, Y)).astype('f4'); f.d = (f.d * (1 - w) + g.d * w).astype('f4'); del g; f.d[:, :, :k] = np.minimum(f.d[:, :, :k], u).astype('f4')

def _fan(rows, lean=-.25):
    """Long folds on her left side, each (start, end, sag, height, half width): born at nothing at the hip or the outer edge of the lap, falling and slanting forward, sagging once, running out to nothing again: rows for FOLD, view 'east' (y, z seen from her left).
    All steep, none level: level folds ended one under the other on her outline and read from the front as a face in profile (brow, nose, lips). None ends ON the hem: an end there stood as a knob over a dark pocket, and with the pleats below read as a skull with teeth when lit from behind."""
    out = []
    for S_, E, sag, hi, wide in rows:
        S_ = np.array(S_); d = np.array(E) - S_; m = np.array([-d[1], d[0]]); m = m if m @ (.6, -.8) > 0 else -m
        out.append(('east', [tuple(S_ + d * t + m * sag * np.sin(np.pi * t ** .8)) for t in (0, .25, .5, .75, 1.)], [.004, .6 * hi, hi, .8 * hi, 0], [.5 * wide, .8 * wide, wide, wide, .7 * wide], lean))
    return out

FOLD = [(v, P, h, w, l) for v, P, h, w, l in (      # traced in the photos' own pixels
    ('281', [(600, 1310), (700, 1275), (850, 1300), (1000, 1312), (1150, 1290), (1260, 1245), (1400, 1245)], [.010, .024, .028, .030, .028, .024, .010], [.024, .028, .03, .03, .03, .028, .024], .5),      # the mantle's upper edge over the lap
    ('281', [(650, 1340), (820, 1415), (1000, 1440), (1190, 1360), (1330, 1285)], [.004, .018, .024, .020, .004], .034, .5),
    ('281', [(690, 1480), (770, 1640), (900, 1760), (1050, 1835), (1220, 1838), (1350, 1870)], [.004, .022, .030, .030, .022, .006], [.034, .04, .042, .04, .036, .03], -.6),      # long swags from her right knee down to her left foot
    ('281', [(610, 1430), (640, 1600), (740, 1760), (880, 1862), (1060, 1905), (1220, 1880), (1390, 1915), (1470, 1840)], [.006, .026, .036, .038, .036, .032, .026, .006], [.034, .038, .042, .044, .042, .036, .034, .03], -.6),
    ('281', [(560, 1500), (600, 1720), (720, 1880), (880, 1960), (1040, 1960), (1190, 1925), (1320, 1955), (1440, 1960)], [.006, .026, .034, .036, .034, .030, .026, .006], [.034, .038, .042, .042, .04, .036, .034, .03], -.6),
    ('281', [(505, 1700), (570, 1900), (700, 2020), (890, 2055), (1030, 2015), (1160, 1968), (1290, 2015), (1410, 2075), (1520, 2050)], [.010, .028, .036, .036, .034, .032, .034, .032, .010], [.03, .034, .036, .036, .034, .032, .034, .034, .03], -.6),      # the hem's roll over the foot
    ('281', [(1440, 1330), (1470, 1500), (1450, 1680), (1470, 1830)], [.006, .022, .022, .006], .034, .5), ('281', [(1500, 1330), (1545, 1470), (1530, 1620), (1570, 1760)], [.008, .028, .030, .010], .032, .5),
    # falls at her left: gone, the last one stood on the hem like a stick. Two more lines of 281 beyond x 1590 grazed her left side and lay there level and as a loop (y -1.57 to -1.11 at z .26, .40, .56): one cut short, one gone
    ('247', [(1190, 1330), (1255, 1500), (1370, 1700), (1500, 1860), (1640, 1980)], [.008, .052, .060, .050, .008], [.038, .046, .050, .050, .040], .6),      # her right side: from the lap forward and down
    ('247', [(1110, 1305), (920, 1360), (740, 1470), (600, 1590)], [.006, .036, .042, .016], [.03, .038, .040, .03], .6), ('247', [(1160, 1370), (1010, 1480), (820, 1560), (640, 1600)], [.006, .036, .040, .014], [.03, .038, .038, .028], .6),
    ('247', [(800, 1310), (640, 1400), (540, 1520), (500, 1610)], [.006, .032, .036, .014], [.028, .034, .034, .026], .6), ('247', [(640, 1300), (500, 1400), (430, 1510), (440, 1590)], [.006, .030, .032, .014], [.026, .032, .032, .024], .6),
    ('247', [(960, 1570), (930, 1680), (1000, 1790), (1130, 1900)], [.006, .034, .036, .008], .036, -.5),
    ('247', [(760, 1670), (800, 1820), (950, 1980), (1200, 2070), (1500, 2100), (1780, 2085)], [.004, .046, .062, .060, .048, .010], [.022, .040, .050, .050, .044, .034], -.6),      # three long folds from the hip down to the foot
    ('247', [(880, 1650), (1000, 1810), (1200, 1950), (1450, 2040), (1750, 2055)], [.004, .050, .064, .054, .010], [.022, .042, .052, .046, .034], -.6), ('247', [(1010, 1610), (1150, 1730), (1350, 1880), (1600, 1995), (1770, 2030)], [.004, .042, .056, .046, .008], [.022, .040, .048, .044, .032], -.6),
    ('247', [(370, 790), (315, 1000), (300, 1220), (330, 1440)], [.006, .024, .028, .012], [.028, .034, .036, .032], .5), ('247', [(430, 800), (390, 1000), (380, 1220), (450, 1350), (560, 1360)], [.006, .024, .028, .028, .010], [.026, .032, .034, .034, .03], .5),
    ('247', [(490, 860), (460, 1040), (460, 1200), (520, 1290), (620, 1300)], [.006, .022, .026, .026, .010], [.024, .028, .03, .03, .026], .5), ('247', [(545, 910), (535, 1060), (560, 1200), (640, 1250)], [.006, .020, .022, .008], [.022, .026, .028, .026], .5),      # the mantle down her back
    ('247', [(400, 765), (470, 830), (560, 920), (650, 995)], [.008, .014, .014, .008], .014, 0), *[('247', [(400 + 62 * i, 768 + 57 * i), (375 + 62 * i + 40, 850 + 57 * i), (400 + 60 * i + 45, 950 + 50 * i)], [.008, .012, .003], .013, .4) for i in range(4)],      # her right sleeve, buttoned along the arm
    *[('281', P, [.004, .014, .015, .004], .017, s) for P, s in (([(800, 775), (870, 880), (850, 1000), (900, 1100)], .5), ([(865, 790), (925, 900), (900, 1020), (960, 1120)], .5), ([(935, 805), (980, 920), (960, 1050), (1010, 1130)], -.5),
        ([(1010, 805), (1030, 920), (1010, 1040), (1040, 1140)], .5), ([(1090, 795), (1080, 910), (1060, 1040), (1080, 1150)], -.5), ([(1160, 780), (1170, 900), (1120, 1040), (1130, 1150)], -.5), ([(1230, 800), (1235, 920), (1180, 1050), (1180, 1140)], -.5))],      # the tunic falls in soft pleats from the neck
    ('281', [(740, 735), (850, 768), (970, 785), (1090, 768), (1200, 735)], [.008, .016, .018, .016, .008], .016, .4),      # its round neckline
    *_fan((((-.57, .93), (-.88, .22), .03, .040, .034), ((-.64, .98), (-1.10, .20), .05, .052, .050), ((-.78, 1.01), (-1.30, .22), .06, .046, .040), ((-.96, 1.02), (-1.38, .42), .05, .050, .055), ((-1.14, 1.01), (-1.37, .66), .03, .036, .036))),      # her left side (206): five long folds of uneven width from the hip and the lap's outer edge, three down to just above the hem, two fading out on the shin before her front edge
    *[('east', P, [.006, .034, .040, .034, .006], [.03, .04, .044, .04, .03], -.6) for P in ([(-.07, 1.24), (-.13, 1.02), (-.28, .90), (-.42, 1.00), (-.50, 1.20)], [(-.10, 1.44), (-.17, 1.22), (-.29, 1.10), (-.40, 1.20), (-.47, 1.38)], [(-.14, 1.62), (-.21, 1.42), (-.30, 1.32), (-.38, 1.40), (-.44, 1.54)])],      # the sleeve's pouch hangs in three loops
    ('east', [(-.22, 1.80), (-.31, 1.63), (-.41, 1.50)], [.006, .028, .008], .030, .5), ('east', [(-.31, 1.79), (-.42, 1.64), (-.53, 1.50)], [.006, .030, .008], .030, .5),      # and lies in two folds over the upper arm
    *[('281', [(1330 + 25 * i, 790 + 45 * i), (1300 + 30 * i, 900 + 40 * i), (1330 + 30 * i, 1010 + 30 * i)], [.004, .018, .006], .018, .5) for i in range(3)])]      # her left sleeve

def cloth(h=.010, fine=True):
    f = mass(h); v, q = f.mesh(); v, q = finer(v, q) if fine else (v, q); women.eyes, women.low204 = eyes, lambda p: p; return women.drapery(f, v, q, FOLD), q

HAIR = dict(line=[(-.014, -.018, .146), (.014, -.018, .147), (.050, -.012, .140), (.092, .012, .110), (.124, .050, .060), (.142, .092, .008), (.146, .140, -.052), (.115, .200, -.085), (.06, .240, -.09)], r=[.034, .038, .046, .054, .060, .062, .060, .056, .05], locks=7, wave=.100, swing=.36, deep=.62)
def crown(f):
    """Hair drawn back over the crown in waves, a low knot at the nape; two twisted locks behind each ear, falling forward over the shoulders.
    The round of the hair must stay behind y 0: it once reached 4 cm in front of the eyes and buried the lids."""
    f.add(ell((0, .152, .052), (.158, .142, .156)), .012, disp=lambda X, Y, Z, _: .006 * np.cos(X * 95 + 2.2 * np.sin(Y * 42)) * smooth(-.02, .06, Y)); f.add(ell((0, .285, -.045), (.075, .055, .070)), .02, disp=lambda X, Y, Z, _: .006 * np.cos(Z * 110 + X * 60))
def locks(h=.003):
    out = []
    for g in (-1, 1):
        f = Field(*((V(-.44, -.62, 1.60), V(-.10, -.10, 2.22)) if g < 0 else (V(.04, -.62, 1.60), V(.40, -.10, 2.22))), h); o = V(-.03, 0, 0)
        for j, (dx, dy, dz) in enumerate(((0, 0, 0), (.046 * g, .020, .015))):
            P = np.array([(.155 * g, -.235, 2.17), (.170 * g, -.255, 2.03), (.215 * g, -.330, 1.90), (.255 * g, -.445, 1.80), (.262 * g, -.520, 1.69)]) + o + V(dx, dy, dz) * np.array([.3, .5, 1, 1, 1])[:, None]
            f.add(tube(P, [.024, .029, .030, .028, .021], n=14, info=True), .003, disp=lambda X, Y, Z, U: -.0065 * np.abs(np.cos(U[1] + 62 * U[0])))      # twisted
        out.append(f.mesh())
    return out
def arms(h=.004):
    """Right forearm bare, lying across the lap, its hand closed over the left one; the left forearm comes out of its sleeve under it, a short bridle in the hand (281). Points from both photos."""
    f = Field((-.56, -1.24, .96), (.62, -.40, 1.56), h); E, W, K, T = V(-.395, -.600, 1.315), V(.165, -.965, 1.150), V(.300, -1.055, 1.215), V(.335, -1.090, 1.110); n = unit(np.cross(W - E, V(0, 0, 1)))
    f.add(tube([V(-.375, -.50, 1.45), E, E * .75 + W * .25 + V(0, 0, .004), E * .4 + W * .6, W], [.088, .086, .080, .062, .046], [.084, .080, .072, .054, .038], n, n=20), .02); f.add(ell(W + V(-.01, .0, .038), (.018,) * 3), .012)
    f.add(tube([W, W * .5 + K * .5 + V(0, 0, .010), K], [.044, .056, .058], [.036, .036, .032], V(-.4, .2, 1), n=8), .012)      # back of the hand
    for i in range(4):      # four fingers bent over
        s = V(-.050 + .034 * i, .030 - .024 * i, .012 - .004 * i); A = K + s; f.add(tube([A - V(.02, -.01, -.004), A + V(.030, -.022, -.004), A + V(.050, -.040, -.050), A + V(.034, -.040, -.098)], [.0215, .0215, .0190, .0150], n=6), .005)
    f.add(ell(K + V(-.005, -.022, -.045), (.058, .050, .050)), .02)      # the palm closed round what it holds
    f.add(tube([W + V(.03, -.03, .0), W + V(.085, -.075, -.010), W + V(.140, -.095, -.035)], [.026, .023, .017], n=6), .008)      # thumb
    f.add(tube([(.45, -.60, 1.34), (.44, -.82, 1.26), (.385, -.985, 1.165)], [.080, .066, .048], [.074, .058, .040], V(0, 0, 1), n=10), .02); f.add(ell((.350, -1.055, 1.125), (.062, .062, .046)), .02)      # left forearm and fist below
    r = lambda P, w=.0125: f.add(tube(P, w, n=10, info=True), .003, disp=lambda X, Y, Z, U: -.003 * np.abs(np.cos(U[1] + 90 * U[0])))
    r([(.37, -1.09, 1.17), (.43, -1.12, 1.20), (.475, -1.08, 1.13), (.50, -1.04, 1.02)]); f.add(tube([(.40, -1.13, 1.14), (.46, -1.13, 1.10), (.505, -1.09, 1.01)], .010, n=8), .003)      # bridle
    return f.mesh()

def fall(g, K, top, A, L, out=.085, h=.005):
    """A gathered end hanging beside the seat as ONE folded cloth: folds spreading down from under the hip, each lying over the next, the hem a zigzag of corners at different heights (247).
    Carved as a relief on the seat's side, so behind every fold is stone. g: -1 her right, +1 her left. K (y, z): the point above her hip the folds aim at; top: where they come out;
    A: the folds' borders, degrees from straight down, + towards her front; L: each fold's length from K at its two borders."""
    f = Field((min(g * .42, g * .62), K[0] - .55, -.02), (max(g * .42, g * .62), min(K[0] + .55, 0.), top), h); X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; A, L = np.array(A, 'f4'), np.array(L, 'f4')
    r = np.hypot(Y - K[0], Z - K[1]); a = np.degrees(np.arctan2(K[0] - Y, K[1] - Z)) + 2.2 * np.sin(r * 5 + 1); i = np.clip(np.searchsorted(A, a) - 1, 0, len(A) - 2); u = np.clip((a - A[i]) / (A[i + 1] - A[i]), 0, 1)
    o = .018 + out * (.15 + .85 * np.abs(np.sin(np.pi * u ** .7)) ** .7) * (.35 + .65 * smooth(0, .40, top - Z)) * (1 + .15 * np.sin(2.1 * i)); f.d = np.maximum(np.maximum(g * X - (.455 + o), r - (L[i, 0] + (L[i, 1] - L[i, 0]) * u)), np.maximum(A[0] - a, a - A[-1]) * r * (np.pi / 180)).astype('f4')
    for k in (0, 1, 2) * 2: f.d = (np.roll(f.d, 1, k) + 2 * f.d + np.roll(f.d, -1, k)) / 4
    return f.mesh()
def falls(): return [fall(-1, (-.50, 1.50), .86, (-17, -11, -3, 2, 9, 16), ((1.20, 1.30), (1.44, 1.36), (1.28, 1.18), (1.10, 1.02), (.96, .88))), fall(1, (-.34, 1.40), .80, (-14, -5, 4, 13), ((.86, .96), (1.02, .94), (.90, .82)), .07)]
def parts(h=.010):
    head = women.woman_head(gear=(crown,), hair=HAIR, at=EYE, turn=0, nod=0); return [cloth(h), head, *locks(), arms(), *falls(), women.foot()]
def clay_all(h=.010, skin=.0035):
    """Everything in one closed skin (as women.clay_all): each part a distance field on one grid, the nearest wins."""
    import openvdb
    lo = V(-.84, -2.07, -.0175); n = np.ceil((V(.80, .06, 2.52) - lo) / skin).astype(int); G = [openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.) for v, q in parts(h)]; out = openvdb.FloatGrid(background=3.)
    for k in range(0, n[2], 64):      # in slabs of height: memory
        D = np.full((n[0], n[1], min(64, n[2] - k)), 3, np.float32); d = np.empty_like(D)
        for g in G: g.copyToArray(d, ijk=(0, 0, k)); np.minimum(D, d, out=D)
        np.maximum(D, (-(lo[2] / skin + k + np.arange(D.shape[2])))[None, None].astype(np.float32), out=D); out.copyFromArray(D, ijk=(0, 0, k))
    del G, g, D, d; v, q = out.convertToQuads(0.); del out; return keep_big(v * skin + lo, q)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'quick': P = parts(); n = np.cumsum([0] + [len(v) for v, _ in P]); np.savez(a[1], v=np.vstack([v for v, _ in P]).astype('f4'), q=np.vstack([q + n[i] for i, (_, q) in enumerate(P)]).astype('i4'))
    elif a[0] == 'clay':
        v, q = clay_all(); e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); _, cnt = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)
        assert (cnt == 2).all(), ('open or forked edges', np.bincount(cnt)); assert v[:, 1].min() > -2.02 and abs(v[:, 0]).max() < .70 and v[:, 2].max() < 2.52, (v.min(0), v.max(0)); low = v[v[:, 2] < .05]; assert abs(low[:, 0]).max() < .605 and low[:, 1].min() > -1.98, (low.min(0), low.max(0))      # one closed skin, inside her space, what lies on the block inside its edges
        np.savez(HERE / 'cache/clay_mon_temperance.npz', v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads, closed', v.min(0).round(3), v.max(0).round(3))
