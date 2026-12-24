# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Prudence (`mon_prudence`), the seated stone woman at the north-west corner of the Dom Pedro IV monument (parts/monument/WOMEN.md): clay only, laid out like fortitude.py and built with the ridges of women.py.
A calm clothed mass cut to the outlines of three photos, long folds traced in photo pixels, then head, arms, mirror and feet as finer pieces; all ends as ONE closed skin. State: NOTES-prudence.md.
Frame: she faces -Y, +X is her left, z 0 = top of the seat block, the pier's face at y 0. Metres at her real size.

B = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy and openvdb; no Blender, no queue)
    B parts/statues/prudence.py clay                       -> cache/clay_mon_prudence.npz (v, q): one closed skin, checked for open edges
    B parts/statues/prudence.py quick out.npz [mm] [part]  -> the parts side by side, not joined, or one of them (cloth, falls, head, arms, mirror, feet), for looking"""
import sys
import numpy as np
import women      # puts this folder on the path, memory guard
from women import slab, blur, outline, finer, disc, keep_big, HERE
from sdf import Field, ell, tube, frame, unit, smooth, V

# Cameras in her frame (centre, yaw, pitch, roll, log focal length): solved together on the block's corners, the pier's edges and twelve points of the figure seen in two or three of the photos (they agree within about 3 cm).
# 283 from the front and below, 227 from her right front, 192 from her left side.
EYES = {'283': ((-.511, -11.9, -3.5618, .0524, .407, -.042, 9.6833), 1920, 2560), '227': ((-3.6956, -4.329, -.7934, .8672, .3864, -.0248, 7.7462), 1920, 1280), '192': ((9.902, .3111, -.7991, -1.703, .2228, .0127, 8.2884), 1920, 1280)}
def eyes(): return {k: women.cam271(p)[:5] + (W / 2, H / 2, women.cam271(p)[7]) for k, (p, W, H) in EYES.items()}
def seen(view, px, py, val, axis=1):
    """The point on the sight line of a photo pixel where coordinate `axis` is val."""
    C, rt, up, fw, f, cx, cy, fy = eyes()[view]; d = fw + rt * (px - cx) / f - up * (py - cy) / fy; return C + d * (val - C[axis]) / d[axis]

# outlines in photo pixels, loose round head, feet and pier; the lower edges lie far down (cameras look up: NOTES-fortitude, traps)
OUT283 = [(600, 500), (1000, 500), (1130, 690), (1190, 715), (1240, 765), (1270, 830), (1300, 930), (1330, 1000), (1340, 1060), (1355, 1120), (1390, 1250), (1425, 1400), (1458, 1550), (1468, 1640), (1500, 1900), (1560, 2290), (1560, 9000),
          (200, 9000), (200, 2300), (260, 1900), (300, 1700), (275, 1660), (270, 1560), (290, 1450), (318, 1390), (318, 1130), (345, 960), (380, 820), (420, 755), (480, 712), (560, 680)]
OUT227 = [(560, 470), (600, 436), (660, 420), (700, 380), (760, 430), (800, 455), (822, 480), (827, 510), (826, 545), (850, 570), (866, 600), (895, 620), (966, 599), (994, 602), (1026, 628), (1056, 678), (1082, 742), (1130, 812), (1165, 855), (1185, 880), (1225, 892), (1252, 920), (1262, 960), (1255, 9000), (200, 9000), (200, 860), (500, 850), (505, 600), (537, 520)]
OUT192 = [(1180, 380), (1160, 450), (1115, 480), (1092, 502), (1085, 530), (1070, 565), (1055, 600), (1049, 640), (1040, 680), (1036, 746), (950, 750), (900, 744), (850, 738), (815, 750), (792, 785), (775, 828), (750, 890), (715, 940), (695, 965), (680, 985), (648, 1002), (650, 1060), (655, 1130), (640, 1190), (640, 9000), (1500, 9000), (1500, 380)]

# the mantle's lower edge in each photo (above it: loose), used only on the side that photo sees
HEM283 = [(-2000, -2000), (4000, -2000), (4000, 1700), (1480, 1735), (1400, 1740), (1260, 1775), (1120, 1808), (980, 1872), (800, 1918), (640, 1940), (500, 1892), (435, 1800), (395, 1690), (300, 1690), (-2000, 1690)]
HEM227 = [(-2000, -2000), (4000, -2000), (4000, 930), (1190, 942), (1100, 950), (950, 946), (850, 906), (780, 850), (720, 812), (680, 815), (620, 850), (560, 862), (518, 850), (500, 780), (-2000, 780)]
HEM192 = [(-2000, -2000), (4000, -2000), (4000, 1050), (1342, 1045), (1305, 985), (1288, 957), (1240, 962), (1170, 953), (1112, 975), (1094, 990), (1076, 1032), (1000, 1068), (905, 1085), (850, 1066), (760, 1070), (700, 1040), (650, 1005), (-2000, 1005)]

def mass(h=.010):
    """Her plain clothed form: seat and tunic below, and over them the mantle from the shoulders to its hem: bent right arm, lap, crossed legs. No head, hands, feet, mirror, hanging end."""
    f = Field((-.70, -2.0, -.03), (.70, .05, 2.05), h); t = lambda P, w, th=None, n=None, k=.06: f.add(tube(P, w, th, n), k); e = lambda c, r, k=.08, R=None: f.add(ell(c, r, R), k); c = eyes(); X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; soft = lambda n=1: blur(np.clip(f.d, -.08, .08), n)
    f.add(slab(V(-.41, -1.0, -.03), V(.385, .03, .84), .02), .03); f.add(slab(V(-.365, -1.38, -.03), V(.33, -.85, .66), .10), .05); f.add(slab(V(-.335, -1.50, -.03), V(-.02, -1.2, .46), .09), .05)      # seat, tunic round the shins
    t([(-.12, -1.48, .42), (-.12, -1.55, .20), (-.12, -1.57, -.03)], [.23, .22, .22], [.12, .13, .14], V(0, -1, .1), .06); t([(.18, -1.42, .45), (.17, -1.47, .20), (.14, -1.50, -.03)], [.17, .17, .20], [.10, .10, .12], V(.2, -1, 0), .06)
    e((.20, -1.48, .42), (.14, .13, .15), .06); e((-.18, -1.36, .50), (.13, .12, .13), .06)
    a = np.arctan2(X + np.float32(.04), np.float32(-.90) - Y); w = smooth(-.98, -1.06, Y) * (1 - .75 * smooth(-1.42, -1.50, Y) * smooth(.18, .09, np.abs(X + np.float32(.13))))
    f.d = soft(2) + (np.float32(.045) * np.abs(np.sin(a * 21 + 1.1 * np.sin(a * 7 + 1) + .8 * np.sin(Z * 7 + a * 5))) ** .8 * w).astype('f4'); under = f.d; f.d = np.full_like(under, 1)
    f.add(slab(V(-.34, -.28, .75), V(.36, .03, 1.78), .08), .10); e((0, -.30, 1.55), (.31, .22, .40)); e((0, -.44, 1.18), (.32, .32, .25), .14)      # back, chest and belly, one calm form
    for g in (1, -1): e((g * .245, -.25, 1.765), (.125, .15, .125), .10)      # shoulders, covered
    t([(0, -.24, 1.80), (.01, -.29, 1.93)], [.15, .11], k=.10)      # neck stub
    t([(-.28, -.28, 1.76), (-.21, -.50, 1.66), (-.05, -.665, 1.605)], [.155, .150, .118], k=.07)      # right upper arm under the mantle, the elbow in front of her chest
    t([(-.10, -.54, 1.53), (-.17, -.41, 1.38), (-.22, -.33, 1.20)], [.13, .12, .13], k=.10)      # the mantle falls back from the elbow to her side
    t([(-.02, -.55, 1.50), (-.03, -.55, 1.38), (-.03, -.55, 1.26)], [.13, .14, .14], [.07, .06, .05], V(0, -1, .1), .10)      # cloth hanging from the bent arm, so that the arm is no bag
    t([(-.03, -.665, 1.61), (.03, -.655, 1.72), (.085, -.60, 1.815)], [.112, .098, .080], k=.05); t([(-.20, -.36, 1.85), (-.06, -.50, 1.84), (.06, -.57, 1.81)], [.10, .095, .080], k=.06)      # her right forearm going up, the mantle drawn from the shoulder to the wrist
    t([(-.30, -.20, 1.70), (-.33, -.20, 1.35), (-.35, -.22, 1.0)], [.15, .15, .16], [.09, .08, .08], V(1, 0, 0), .06)      # the mantle falling from the right shoulder behind the mirror
    t([(.27, -.27, 1.76), (.335, -.36, 1.50), (.335, -.50, 1.30)], [.14, .145, .15], k=.06); t([(.335, -.50, 1.30), (.14, -.65, 1.29), (0, -.69, 1.335)], [.135, .115, .085], k=.05)      # left arm under the mantle, forearm across the belly
    t([(.30, -.14, 1.70), (.36, -.13, 1.20), (.43, -.12, .50)], [.13, .15, .17], [.08, .07, .05], V(1, 0, 0), .05); e((.36, -.45, 1.02), (.11, .30, .36), .10)      # and down behind her left side
    t([(-.14, -.45, 1.04), (-.105, -.85, 1.12), (-.085, -1.27, 1.135)], [.18, .160, .125], k=.08); t([(.17, -.45, .98), (.17, -1.05, .95)], [.18, .15], k=.08)      # right thigh on top, left thigh under it
    t([(-.085, -1.265, 1.13), (.10, -1.48, .83), (.27, -1.63, .57), (.335, -1.72, .47)], [.118, .115, .095, .075], k=.06)      # right shin slanting to her left
    t([(-.13, -1.14, 1.0), (-.08, -1.37, .78), (-.01, -1.51, .52), (-.01, -1.55, .30)], [.17, .29, .39, .39], [.10, .12, .10, .08], V(.25, -1, .25), .08)      # the mantle as a cone from the knee down to its hem
    t([(-.28, -.62, .98), (-.375, -.98, .67), (-.375, -1.36, .47)], [.16, .30, .20], [.06, .08, .085], V(-1, -.35, .1), .08); t([(-.34, -.18, .97), (-.355, -.45, .96), (-.36, -.70, .93)], [.20, .19, .14], [.07, .07, .06], V(-1, 0, .1), .05)      # its side towards the knot at her right, the bunch over the right hip
    t([(.29, -.50, 1.05), (.33, -.90, .95), (.33, -1.30, .76)], [.13, .125, .11], k=.08)      # the lap closed to the edge of the left thigh
    t([(-.20, -.70, .98), (-.19, -1.15, .93)], [.15, .14], k=.08); e((-.33, -1.15, .64), (.10, .32, .26), .08)
    t([(.30, -1.15, .78), (.36, -1.48, .58)], [.13, .12])
    t([(.41, -.25, .74), (.41, -.70, .66), (.385, -1.15, .58), (.33, -1.52, .52)], [.26, .42, .36, .16], [.055, .055, .06, .07], V(1, -.1, 0), .08)      # over the left thigh, down the side of the seat
    f.d = soft(max(1, round(.022 / h / 1.7)))
    for k, o, w in (('283', HEM283, smooth(-1.0, -1.2, Y) * smooth(.32, .18, X) * np.maximum(smooth(-.33, -.25, X), smooth(-1.44, -1.54, Y))), ('227', HEM227, smooth(-.12, -.26, X) * smooth(-1.64, -1.52, Y)), ('192', HEM192, smooth(.12, .26, X))): g = f.like(); g.d = f.d.copy(); outline(g, c[k], o, .012); f.d = (f.d * (1 - w) + g.d * w).astype('f4'); del g
    f.d = np.minimum(soft(1), under); del under      # the hem keeps its edge over the tunic
    for k, o in (('283', OUT283), ('227', OUT227), ('192', OUT192)): outline(f, c[k], o, .035)
    f.d = soft(1); f.d = np.maximum(f.d, np.maximum(-Z, Y - np.float32(.012))).astype(np.float32); return f

# Folds: (view, points in photo pixels, height, half width, lean): metres, one per fold or one per point (women.drapery). Heights start and end near 0, so every ridge runs out.
_w = lambda n, h: list(h * np.sin(np.pi * np.linspace(.06, .94, n)) ** .6)
def _r(view, P, h=.028, w=.032, l=.5): return (view, P, _w(7, h), [w * .75, w, w * 1.05, w * 1.05, w], l)
FOLD = [_r('283', *a) for a in (
    # the mantle's two long bands from the knot to the crossed ankle, and the calm folds above them
    ([(405, 1665), (480, 1715), (620, 1738), (850, 1722), (1050, 1672), (1220, 1610), (1350, 1580)], .036, .036, .6), ([(470, 1850), (600, 1838), (800, 1800), (1000, 1765), (1160, 1712), (1300, 1672), (1410, 1680)], .042, .040, .6),
    ([(500, 1885), (640, 1925), (800, 1900), (980, 1850), (1120, 1790), (1260, 1740)], .026, .028, .5), ([(420, 1640), (600, 1610), (800, 1570), (1000, 1545), (1200, 1490)], .020, .042, .4), ([(400, 1625), (540, 1545), (700, 1440), (830, 1330)], .016, .045, .4),
    ([(900, 1010), (1030, 1180), (1140, 1350), (1230, 1490), (1300, 1590)], .024, .034, .5), ([(985, 1060), (1120, 1210), (1240, 1350), (1330, 1490), (1385, 1610)], .032, .030, .5), ([(1070, 1080), (1210, 1230), (1330, 1390), (1420, 1560), (1440, 1630)], .032, .030, .5), ([(1080, 1260), (1190, 1330), (1270, 1450), (1330, 1580)], .022, .024, .5),
    # left sleeve and shoulder
    ([(1020, 985), (1110, 935), (1200, 965), (1275, 1060), (1310, 1190), (1290, 1300)], .032, .030, .5), ([(960, 1010), (1060, 1020), (1140, 1090), (1220, 1210), (1290, 1330)], .026, .028, .5), ([(1110, 885), (1200, 890), (1280, 945), (1325, 1040), (1345, 1160)], .024, .026, .5), ([(1160, 780), (1100, 870), (1010, 950)], .024, .026, -.5),
    # the mantle drawn tight from her right shoulder to the wrist and round the bent arm
    ([(575, 690), (680, 662), (800, 655), (880, 668), (930, 700)], .022, .020, .5), ([(560, 725), (690, 690), (820, 690), (900, 720), (935, 755)], .030, .022, .5), ([(530, 755), (680, 728), (800, 738), (885, 780), (915, 820)], .030, .024, .5),
    ([(480, 790), (640, 768), (770, 790), (860, 840), (890, 890)], .026, .026, .5), ([(500, 850), (660, 835), (780, 870), (850, 930)], .014, .034, .4), ([(935, 690), (962, 735), (950, 790)], .018, .016, .4),
    ([(440, 800), (420, 930), (400, 1060), (375, 1140)], .020, .028, .4), ([(500, 860), (490, 980), (470, 1090)], .022, .026, .5), ([(560, 930), (530, 1010), (520, 1100)], .018, .022, .5),
    ([(905, 770), (850, 815), (740, 850), (620, 850), (520, 815)], .026, .022, .5), ([(520, 800), (490, 890), (470, 990)], .024, .022, .5),      # under the bent arm
    # the tunic below: pleats at her right, swags round the left foot
    ([(480, 1900), (440, 2050), (410, 2180), (385, 2310)], .026, .022, .5), ([(535, 1930), (490, 2070), (455, 2200), (435, 2310)], .028, .022, .5), ([(590, 1950), (545, 2070), (510, 2190), (490, 2310)], .028, .022, .5), ([(690, 1950), (610, 2050), (565, 2160), (545, 2300)], .028, .024, .5),
    ([(700, 1960), (820, 1950), (950, 1935), (1080, 1850)], .026, .026, .5), ([(660, 2020), (800, 2010), (930, 2040), (1040, 1990), (1110, 1870)], .030, .028, .5), ([(610, 2110), (720, 2060), (840, 2085), (950, 2140), (1060, 2090), (1150, 1960), (1180, 1840)], .036, .030, .5),
    ([(860, 2130), (930, 2230), (1020, 2265), (1110, 2180), (1190, 2050), (1235, 1900)], .036, .030, .5), ([(1290, 1760), (1270, 1880), (1210, 2060), (1140, 2200), (1090, 2300)], .030, .028, .5), ([(1290, 1980), (1240, 2120), (1190, 2290)], .026, .026, .5))]
FOLD += [_r('227', *a) for a in (
    ([(715, 785), (790, 735), (870, 690), (940, 645)], .026, .030, .5), ([(735, 795), (830, 752), (920, 705), (990, 650)], .018, .034, .5), ([(702, 772), (735, 715), (790, 678), (850, 655)], .024, .028, .5), ([(690, 770), (680, 720), (710, 680), (760, 662)], .028, .026, -.5), ([(655, 770), (650, 715), (680, 675)], .024, .022, -.5), ([(625, 770), (610, 730), (635, 690)], .022, .020, -.5),
    ([(530, 700), (560, 740), (605, 745), (640, 705)], .026, .024, .5), ([(525, 740), (565, 795), (625, 785), (680, 740)], .028, .026, .5), ([(513, 760), (530, 825), (580, 840), (660, 810)], .026, .026, .5), ([(780, 800), (900, 832), (1040, 845), (1150, 850)], .016, .040, .4),
    ([(810, 895), (800, 1000), (785, 1100)], .026, .020, .5), ([(845, 915), (835, 1010), (825, 1100)], .028, .020, .5), ([(885, 935), (875, 1020), (865, 1105)], .026, .020, .5))]
FOLD += [_r('192', *a) for a in (
    ([(1060, 660), (1090, 745), (1150, 825), (1195, 835), (1235, 770)], .032, .032, .5), ([(1050, 715), (1090, 805), (1150, 885), (1205, 890), (1255, 800), (1275, 700)], .036, .034, .5), ([(1080, 780), (1120, 870), (1175, 935), (1240, 905), (1275, 830)], .028, .030, .5),
    ([(1262, 440), (1280, 560), (1282, 700), (1275, 830), (1262, 940)], .030, .032, .5), ([(1286, 440), (1298, 600), (1298, 780), (1292, 930)], .030, .028, .5), ([(1200, 560), (1170, 640), (1180, 720)], .012, .040, .4),
    ([(945, 790), (935, 900), (912, 1000), (905, 1075)], .030, .030, .5), ([(935, 785), (880, 890), (810, 975), (750, 1040)], .030, .032, .5), ([(925, 780), (840, 860), (760, 935), (690, 985)], .030, .032, .5), ([(955, 790), (962, 890), (985, 955), (1030, 925), (1065, 860)], .032, .028, .5),
    ([(1000, 760), (985, 820), (985, 870)], .022, .022, .5), ([(1040, 770), (1035, 830), (1050, 940), (1060, 1030)], .026, .030, .5), ([(1085, 860), (1130, 920), (1105, 975)], .022, .026, .5), ([(680, 1000), (760, 1060), (850, 1058), (910, 1072), (1000, 1055), (1070, 1025), (1095, 985)], .022, .022, -.4),
    ([(665, 1030), (690, 1110), (745, 1165), (795, 1120), (815, 1080)], .032, .024, .5), ([(690, 1035), (735, 1105), (790, 1085)], .026, .022, .5), ([(845, 1085), (825, 1140), (815, 1185)], .028, .020, .5), ([(880, 1085), (880, 1135), (885, 1185)], .028, .020, .5), ([(915, 1090), (920, 1140), (925, 1185)], .024, .018, .5))]

def cloth(h=.010, fine=True):
    f = mass(h); v, q = f.mesh(); v, q = finer(v, q) if fine else (v, q); women.eyes, women.low204 = eyes, lambda p: p; return women.drapery(f, v, q, FOLD), q      # Justice's ridges, with her cameras

def falls(h=.005):
    """The mantle's end knotted at her right thigh: three broad leaves falling beside the seat, each with a soft groove or two (283, 227)."""
    f = Field((-.66, -1.26, .06), (-.24, -.36, 1.0), h); K = V(-.375, -.77, .865)
    for P, w, n, g in (((V(-.425, -.68, .68), V(-.445, -.60, .44), V(-.450, -.57, .33)), (.05, .105, .135, .125), (-1, .1, 0), 0), ((V(-.450, -.80, .64), V(-.485, -.78, .38), V(-.490, -.76, .27)), (.05, .110, .145, .135), (-1, -.4, 0), 2), ((V(-.445, -.91, .62), V(-.474, -.97, .34), V(-.468, -1.00, .18)), (.05, .115, .150, .125), (-.75, -.65, 0), 4)):
        f.add(tube([K, *P], w, [.034, .026, .020, .014], V(*n), n=12, info=True), .008, disp=lambda X, Y, Z, U, g=g: (.011 * np.sin(Y * 44 + g + 6 * Z) + .006 * np.sin(Y * 81 + 2 * g - 5 * Z)) * smooth(.02, .2, U[0]))
    f.add(ell(K + V(.01, 0, .01), (.040, .085, .050)), .06); return f.mesh()

# ---------------------------------------------------------------- head: the shared face, a little broader and longer; carved bands of crimped hair drawn back to a low knot; a strap behind either ear (282, 278, 192). No diadem.
EYE = V(.020, -.480, 2.210); TURN, NOD = 5, -9; FACE = V(.93, 1.05, 1.0)
def hair(f):
    """Bands running from the brow back to the nape, deep grooves between them, fine crimps across; the front ends hang as lobes over the brow and the ears. Same coordinates as women.greek_face."""
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; a = np.arctan2(X, Z + np.float32(.045)); u = a / np.float32(.34) + np.float32(.22) * np.sin(Y * 16) * np.sign(X); j = np.floor(u); t = np.abs(2 * (u - j) - 1)      # one band every 17 degrees round the head's long axis, a parting in the middle
    _, _, cap = ell((0, .122, .030), (.178, .208, .214)); d = cap(X, Y, Z) + np.float32(.020) * t ** 4 - np.float32(.0026) * np.sin(Y * 210 + 2.2 * np.cos(np.pi * (u - j)) + 2 * j) * (1 - t ** 4)
    line = np.float32(-.022) + np.float32(.62) * np.maximum(np.abs(X) - np.float32(.060), 0) + np.float32(.012) * t ** 2 - np.float32(.5) * np.maximum(Z - np.float32(.10), 0); brow = np.float32(.098) - np.float32(6.) * np.maximum(np.abs(X) - np.float32(.03), 0) ** 1.6 + np.float32(.010) * t ** 2      # hairline: over the brow in front, back over the temples to the ear
    d = -women._u(-d, -np.maximum((line - Y) * np.float32(.9), np.maximum(np.float32(-.075) - Z, np.where(Y < .02, (brow - Z) * np.float32(.8), -1))), .045); f.d = women._u(f.d, d, .006).astype('f4')
    f.add(ell((0, .310, -.045), (.125, .115, .100)), .025, disp=lambda X, Y, Z, _: .005 * np.cos(9 * np.arctan2(X, Z + np.float32(.06))))      # the low knot, against the pier
    f.add(tube([(0, .19, -.10), (0, .20, -.30), (0, .20, -.44)], [.115, .14, .20], [.06, .06, .06], V(0, 1, 0)), .03)      # nape and mantle behind the neck
    for s in (-1, 1): f.add(tube([(s * .138, .125, -.075), (s * .146, .120, -.18), (s * .168, .090, -.28), (s * .205, .030, -.34)], [.020, .027, .031, .032], [.010] * 4, V(s, -.6, .1), n=10), .006)      # the strap falling from behind the ear

def head(h=.0028):
    f = Field((-.27, -.15, -.40), (.27, .345, .30), h); women.greek_face(f); hair(f); f.d = np.maximum(f.d, np.float32(-.385) - f.ax[2]).astype('f4'); v, q = f.mesh(); return women.held(v * FACE, TURN, NOD) + EYE, q

# ---------------------------------------------------------------- arms, mirror, feet
def finger(f, P, r): f.add(tube(P, np.array(r), n=8), .006)
def arms(h=.004):
    """Right forearm up to the left shoulder in a drawn sleeve, the hand closing on the mantle there (283, 282, 278); left hand coming out of its sleeve over the lap to the mirror's edge (227, 228)."""
    f = Field((-.46, -.86, 1.12), (.42, -.18, 2.10), h); S = lambda x, y, d: seen('283', x, y, d); E, W, H = V(-.02, -.665, 1.60), S(925, 705, -.60), S(1000, 685, -.49)
    f.add(tube([E * .3 + W * .7, W, H, S(1050, 690, -.425)], [.054, .052, .088, .092], [.050, .044, .040, .034], V(-.2, -.75, .6), n=14), .012)      # wrist and back of the hand
    for P, r in (([(1045, 640, -.42), (1098, 648, -.355), (1130, 705, -.325)], (.028, .026, .020)), ([(1062, 668, -.425), (1112, 680, -.375), (1108, 725, -.335)], (.029, .027, .021)), ([(1062, 700, -.435), (1100, 715, -.395), (1090, 755, -.355)], (.028, .026, .020)), ([(1048, 730, -.445), (1076, 745, -.415), (1062, 778, -.380)], (.026, .023, .018))): finger(f, [S(*p) for p in P], r)
    f.add(tube([S(1050, 745, -.34), S(1110, 765, -.33), S(1155, 795, -.33)], [.044, .046, .030], n=8), .012); f.add(ell(S(1150, 800, -.345), (.024,) * 3), .006)      # the gathered cloth she holds, its knob
    f.add(ell(V(-.237, -.645, 1.745), (.021,) * 3), .008)      # the strap's end, a tassel on her right shoulder
    c, ax, r, a, b = MIRROR; D = lambda x, y, o: c + a * x + b * y + ax * o; K = [D(.275, .085, .050), D(.30, .055, .045)]; W = V(-.055, -.705, 1.385)
    f.add(tube([V(.05, -.70, 1.34), W, W * .4 + (K[0] + K[1]) * .3, (K[0] + K[1]) / 2], [.056, .050, .066, .062], [.052, .042, .040, .034], V(-.2, -.6, .8), n=12), .012)
    for P, q in (([K[0], D(.215, .060, .062), D(.158, -.035, .056), D(.118, -.125, .040)], (.036, .031, .028, .022)), ([K[1], D(.255, .030, .058), D(.232, -.045, .052), D(.196, -.135, .036)], (.036, .030, .027, .021)), ([K[1], D(.285, .010, .045), D(.275, -.050, .035), D(.250, -.120, .020)], (.032, .028, .025, .020))): finger(f, P, q)
    return f.mesh()

def _mirror(c=V(-.370, -.415, 1.385), n=V(-.592, -.668, .451), r=.190): n = unit(n); a = unit(np.cross(V(0, 0, 1), n)); return c, n, r, a, np.cross(n, a)      # fitted to its rim in 283 and 227: centre, the way it faces, radius, forward along it, up it
MIRROR = _mirror()
SNAKE = [(-.172, .049), (-.151, .014), (-.121, .005), (-.093, .045), (-.068, .100), (-.04, .108), (-.02, .071), (-.016, -.009), (.004, -.057), (.036, -.042), (.062, .016), (.079, .082), (.106, .117), (.14, .100), (.174, .05)]      # its middle line on the disc, read from 227
def mirror(h=.004):
    """The round mirror held at her right side, rimmed, a snake winding across it (227, 228, 283)."""
    c, ax, r, a, b = MIRROR; f = Field(c - .26, c + .26, h); f.add(disc(c, ax, r, .018, rim=.024, dish=.008), .004); f.add(tube([c + a * x + b * y + ax * .034 for x, y in SNAKE], [.017, .024, .020, .021] + [.024] * 7 + [.023, .022, .020, .018], n=8), .005); return f.mesh()

def bare(f, at, fwd, up, big, s=1.):
    """A bare foot on a flat sole: `at` under the heel, fwd to the toes, big = +1 when the big toe is on the +side (fwd x up)."""
    fwd = unit(V(*fwd)); up = unit(V(*up) - fwd * (V(*up) @ fwd)); sd = np.cross(fwd, up) * big; C = lambda a, b, c: V(*at) + (sd * a + fwd * b + up * c) * s; R = np.stack([sd, fwd, up], 1)
    f.add(tube([C(0, .02, .115), C(.005, .14, .115), C(.004, .26, .082), C(0, .345, .060)], np.array([.062, .068, .082, .084]) * s, np.array([.082, .080, .050, .030]) * s, up, n=12), .02); f.add(ell(C(0, .0, .075), V(.060, .065, .055) * s, R), .02)
    for i, (l, w) in enumerate(((.455, .030), (.452, .022), (.438, .021), (.418, .020), (.392, .019))): a = (.062, .022, -.014, -.046, -.074)[i]; f.add(tube([C(a * .92, .33, .062), C(a, l - .045, .064), C(a, l - .010, .048)], np.array([w, w * 1.02, w * .92]) * s, n=8), .006)      # toes
    o = np.asarray(at, float)
    def sole(X, Y, Z):
        q = [sum((g - np.float32(o[i])) * np.float32(k[i] / s) for i, g in enumerate((X, Y, Z))) for k in (sd, fwd, up)]; w = np.interp(q[1], [-.07, -.03, .10, .30, .40, .47, .485], [.03, .066, .066, .096, .092, .055, .01]); return (np.maximum(np.maximum(np.abs(q[0]) - w, np.abs(q[1] - .21) - .275), np.abs(q[2] - .008) - .020) * s * .8).astype(np.float32)
    m = V(*C(0, .2, .02)); f.add((m - .36, m + .36, sole), .003)
def feet(h=.004):
    a = Field((-.40, -2.0, -.02), (.12, -1.40, .36), h); bare(a, (-.125, -1.46, .028), (-.10, -1, 0), (0, 0, 1), -1, .92); a.add(tube([(-.13, -1.50, .12), (-.12, -1.48, .32)], [.080, .095]), .03)
    b = Field((.06, -2.03, .10), (.60, -1.38, .66), h); bare(b, (.265, -1.51, .235), (.36, -1, .0), (-.42, -.1, .9), 1, .98); b.add(tube([(.275, -1.56, .36), (.285, -1.60, .47)], [.078, .070]), .03); return a.mesh(), b.mesh()

def parts(h=.010): return [cloth(h), falls(), head(), arms(), mirror(), *feet()]

def clay_all(h=.010, skin=.0035):
    """Everything in one closed skin (as fortitude.clay_all): each part a distance field on one grid, the nearest wins."""
    import openvdb
    lo = V(-.70, -2.07, -.0175); n = np.ceil((V(.70, .06, 2.56) - lo) / skin).astype(int); G = [openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.) for v, q in parts(h)]; out = openvdb.FloatGrid(background=3.)
    for k in range(0, n[2], 64):      # in slabs of height: memory
        D = np.full((n[0], n[1], min(64, n[2] - k)), 3, np.float32); d = np.empty_like(D)
        for g in G: g.copyToArray(d, ijk=(0, 0, k)); np.minimum(D, d, out=D)
        np.maximum(D, (-(lo[2] / skin + k + np.arange(D.shape[2])))[None, None].astype(np.float32), out=D); np.maximum(D, ((lo[1] + skin * np.arange(D.shape[1]) - .012) / skin)[None, :, None].astype(np.float32), out=D); out.copyFromArray(np.clip(D, -3, 3), ijk=(0, 0, k))      # flat on the block, 1 cm into the pier
    del G, g, D, d; v, q = out.convertToQuads(0.); del out; return keep_big(v * skin + lo, q)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'quick':
        P = parts(float(a[2]) / 1000 if len(a) > 2 else .010) if len(a) < 4 else [dict(cloth=lambda: cloth(float(a[2]) / 1000), falls=falls, head=head, arms=arms, mirror=mirror)[a[3]]()] if a[3] != 'feet' else feet()
        n = np.cumsum([0] + [len(v) for v, _ in P]); np.savez(a[1], v=np.vstack([v for v, _ in P]).astype('f4'), q=np.vstack([q + n[i] for i, (_, q) in enumerate(P)]).astype('i4'))
    elif a[0] == 'clay':
        v, q = clay_all(); e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); _, cnt = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)
        assert (cnt == 2).all(), ('open or forked edges', np.bincount(cnt)); assert v[:, 1].min() > -2.0 and abs(v[:, 0]).max() < .605 and v[:, 2].max() < 2.56, (v.min(0), v.max(0))      # one closed skin, inside her space
        np.savez(HERE / 'cache/clay_mon_prudence.npz', v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads, closed', v.min(0).round(3), v.max(0).round(3))
