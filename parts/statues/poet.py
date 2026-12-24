# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The seated bronze poet "Chiado" (António Ribeiro) of Largo do Chiado: a laughing man in a loose habit and a cap on a carved stool, right arm stretched out. Place: parts/chiado/NOTES-monuments.md. State: NOTES-poet.md.
Made like the women of the Dom Pedro IV monument (women.py, prudence.py): a plain clothed mass cut to the outlines of two photos, long folds traced in photo pixels, then head, hands, shoes and stool as finer pieces.
Every number below is in PHOTO METRES (the cameras were solved with the stone top 1.43 m wide); SIZE brings the finished clay to its real height. Final frame: origin = centre of the stone's top, z up, he faces -Y, +X is his left.

PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy, openvdb; no Blender, no queue)
    PY parts/statues/poet.py clay                        -> cache/clay_poet.npz (v, q: the whole figure), cache/low_poet.npz (the thinned mesh the game gets), cache/poet_far.npz (light version, colour per point)
    PY parts/statues/poet.py quick out.npz [mm] [part]   -> pieces side by side, for looking: cloth, head, hands, shoes, stool (photo metres)
In one queue job, bake, paint, test scene and four pictures (cache/poet_look/):
    python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/poet.py -- all        (`-- repaint`: paint, scene and pictures again from the masks)"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender -P does not put the script's folder on the path
import cap      # memory guard outside the queue
import math
import numpy as np
import women
from women import slab, blur, outline, finer, keep_big, aimed, HERE
from sdf import Field, ell, tube, frame, unit, smooth, V

TRIS, HEAD_TRIS, FAR, PX = 11600, 3000, 1200, 1024      # triangles in all, of them the head, light version, texture px
SIZE = {'poet': (.0035, TRIS, PX)}
SCALE = 1.66 / 1.92      # head top 1.66 m above the stone (laser: 33.9 against 32.24); in the photos' own measure it is 1.92 while the stone is 1.43 m wide: NOTES-poet.md
TOP = .115      # top of the bronze plinth
F = np.float32

# Cameras in his frame (centre, yaw, pitch, roll, log focal length), solved together on stone, plinth and fourteen points of the figure (within 1 to 3 cm at most points).
EYES = {'231': ((-.7126, -3.2448, .0097, .2615, .2984, .0154, 7.7081), 1280, 1570), '232': ((-.5402, -2.9474, .0255, .1914, .0378, -.0100, 7.5429), 1920, 2872),
        '273': ((10.6034, -7.2003, -.1498, -.9782, .0956, -.0079, 9.5649), 1920, 2353), '258': ((16.694, -9.8398, -.0272, -1.0344, .0549, .0093, 8.9161), 1280, 2705)}
def eyes(): return {k: (lambda c: (*c[:5], W / 2, H / 2, c[7]))(women.cam271(p)) for k, (p, W, H) in EYES.items()}
def seen(view, px, py, val, axis=1): C, rt, up, fw, f, cx, cy, fy = eyes()[view]; d = fw + rt * (px - cx) / f - up * (py - cy) / fy; return C + d * (val - C[axis]) / d[axis]      # the point on a photo pixel's sight line where coordinate `axis` is val
# Lines were read off two enlarged crops; back to photo pixels
A = lambda P: [(x / 1.35, 200 + y / 1.35) for x, y in P]      # 231
B = lambda P: [(x / .9197, 100 + y / .9197) for x, y in P]      # 273

OUT231 = A([(700, 200), (1000, 200), (1115, 380), (1112, 440), (1170, 520), (1216, 575), (1228, 680), (1234, 780), (1248, 905), (1283, 1000), (1312, 1100), (1338, 1230), (1350, 1350), (1368, 1500), (1372, 9000), (375, 9000), (372, 1400), (384, 1200),
            (381, 1108), (404, 1060), (418, 960), (440, 920), (510, 880), (560, 820), (590, 730), (630, 600), (633, 568), (540, 589), (450, 572), (395, 502), (350, 422), (334, 390), (336, 300), (380, 215), (450, 250), (480, 340), (560, 365), (660, 325), (750, 308), (830, 325)])
OUT273 = B([(1130, 200), (1250, 370), (1292, 465), (1345, 540), (1392, 640), (1412, 760), (1427, 870), (1441, 1000), (1452, 1100), (1467, 1200), (1503, 1285), (1470, 1325), (1380, 1378), (1268, 1414), (1262, 1500), (1272, 1700), (1295, 1800), (1360, 1885), (1440, 1960), (1440, 9000),
            (735, 9000), (738, 1830), (700, 1755), (615, 1587), (448, 1468), (488, 1380), (520, 1290), (620, 1212), (768, 1120), (800, 1060), (832, 960), (812, 830), (792, 712), (690, 782), (560, 832), (370, 854), (285, 827), (235, 858), (190, 800), (185, 650), (250, 632), (420, 603), (600, 543), (640, 498), (700, 430), (800, 375), (860, 200)])
HEM = np.array([(-.60, .60), (-.41, .585), (-.36, .60), (-.31, .59), (-.262, .495), (-.240, .53), (-.205, .485), (-.16, .42), (-.05, .355), (.053, .300), (.20, .285), (.30, .24), (.34, .10)])      # the habit's front hem between the knees: x, height

def mass(h=.011):
    """His plain clothed form: habit with sleeves, over both thighs, down to the plinth at his left; the front hem hangs free between the knees. No head, hands, shoes, stool."""
    f = Field((-.70, -.80, -.02), (.82, .58, 1.80), h); t = lambda P, w, th=None, n=None, k=.07: f.add(tube(P, w, th, n), k); e = lambda c, r, k=.09, R=None: f.add(ell(c, r, R), k)
    e((.11, .24, .88), (.29, .23, .19)); t([(.12, .24, .85), (.19, .17, 1.10), (.25, .09, 1.36)], [.28, .28, .26], [.21, .205, .175], V(0, -1, .35)); e((.33, .10, 1.47), (.24, .14, .11), .10); e((.07, .02, 1.08), (.19, .11, .22), .10)      # hips, leaning trunk, bent upper back
    t([(-.09, -.10, 1.49), (.05, -.04, 1.52), (.28, .05, 1.52), (.45, .08, 1.45), (.54, .10, 1.34)], [.125, .13, .13, .13, .125], k=.10); t([(.28, .04, 1.48), (.36, -.03, 1.60)], [.14, .115], k=.08)      # shoulders, the hood round the neck
    t([(-.06, -.09, 1.505), (-.13, -.19, 1.475), (-.21, -.28, 1.415), (-.31, -.37, 1.340), (-.40, -.45, 1.318), (-.47, -.515, 1.325)], [.135, .134, .130, .126, .112, .098], k=.05)      # right arm in its wide sleeve
    t([(.53, .10, 1.36), (.595, .07, 1.15), (.590, .01, .98)], [.125, .115, .110], k=.05); t([(.59, .0, .965), (.48, -.13, .955), (.375, -.21, .965)], [.105, .092, .070], k=.05)      # left arm down to the thigh
    t([(.24, .22, .77), (.38, -.04, .785), (.465, -.17, .765)], [.15, .15, .14], k=.09); t([(-.02, .22, .76), (-.18, -.02, .745), (-.275, -.155, .725)], [.15, .145, .135], k=.09)      # thighs
    t([(.47, -.18, .74), (.50, -.19, .50), (.515, -.165, .27), (.52, -.14, .05)], [.13, .185, .250, .290], [.13, .135, .140, .145], V(1, 0, 0), .06)      # the habit over his left leg, spreading to the plinth
    t([(-.29, -.12, .76), (-.315, -.215, .70), (-.31, -.245, .60), (-.29, -.245, .48)], [.12, .125, .125, .12], [.07, .075, .055, .045], V(-.2, -1, .2), .06); t([(-.25, -.05, .74), (.08, .02, .72), (.42, -.05, .74)], .15, .095, V(0, 0, 1), .10)      # the flap over his right knee, the lap
    t([(.06, -.10, .71), (.09, -.205, .54), (.12, -.265, .36), (.12, -.29, .22)], [.32, .33, .32, .32], [.08, .065, .055, .05], V(0, -1, .2), .08)      # the cloth sagging between the knees
    f.add(slab(V(-.33, .0, -.02), V(.50, .16, .75), .03), .05); t([(-.30, .06, .72), (-.325, .06, .42), (-.33, .06, .0)], .085, .045, V(1, 0, 0), .05)      # its back part, hanging behind the legs
    e((.12, .26, .77), (.40, .20, .09), .08)      # and spread on the seat
    f.d = blur(np.clip(f.d, -.08, .08), 2); C = eyes()
    for k, o in (('231', OUT231), ('273', OUT273)): outline(f, C[k], o, .035)
    f.d = blur(f.d, 1) + F(.012); return f

# Folds: (view, points, height, half width, lean) as women.drapery takes them; heights end near 0. 'step': an edge of cloth lying over what is beyond it.
_w = lambda n, h: list(h * np.sin(np.pi * np.linspace(.07, .93, n)) ** .6)
BOLD = 1.5      # what is thinned to 12,000 triangles keeps only folds with a steep side and a deep valley
def _r(view, P, h=.030, w=.034, l=.5): return (view, P, _w(7, h * BOLD), [w * .75, w, w * 1.05, w * 1.05, w * .9], l)
FOLD = [_r('231', A(P), *o) for P, *o in (
    ([(655, 590), (640, 690), (605, 790), (535, 880)], .026), ([(700, 420), (735, 540), (785, 640), (840, 690)], .032, .034), ([(690, 480), (700, 600), (735, 760), (780, 890)], .026), ([(745, 330), (790, 440), (825, 560), (846, 680)], .040, .030, -.5),      # right side of the trunk; the right lapel
    ([(850, 700), (950, 742), (1035, 715), (1100, 630), (1140, 560)], .038, .032), ([(855, 765), (940, 790), (1030, 762), (1085, 690)], .032, .030), ([(860, 800), (875, 850), (930, 885)], .024, .026),      # the cloth drawn across the chest from the left shoulder
    ([(440, 950), (530, 908), (640, 905), (760, 945), (880, 965)], .034, .020, .6), ([(560, 930), (680, 975), (790, 1005), (890, 990)], .030, .022), ([(620, 935), (700, 1005), (800, 1045), (940, 1025), (1050, 985)], .036, .026), ([(670, 1020), (770, 1115), (880, 1150), (980, 1085), (1070, 960)], .044, .036), ([(680, 1120), (790, 1215), (890, 1205), (1000, 1110), (1080, 990)], .036, .038),      # loops over the lap
    ([(1085, 930), (1062, 1120), (1030, 1280), (990, 1430)], .046, .034, -.5), ([(1150, 910), (1135, 1100), (1118, 1300), (1108, 1475)], .030, .034), ([(1215, 910), (1262, 1080), (1290, 1250), (1300, 1390)], .024, .034),      # down from the left knee
    ([(500, 935), (462, 1020), (440, 1110)], .014, .026), ([(560, 925), (548, 1040), (520, 1170)], .026, .030, -.5), ([(640, 990), (662, 1130), (610, 1235)], .036, .030, -.5), ([(700, 1240), (820, 1330), (960, 1400)], .022, .034),      # the flap over the right knee, the hem
    ([(655, 335), (680, 440), (645, 555)], .030, .026), ([(600, 355), (572, 450), (600, 550)], .028, .026), ([(515, 375), (480, 470), (520, 565)], .030, .026), ([(445, 390), (420, 460), (440, 540)], .028, .024),      # right sleeve
    ([(1185, 610), (1130, 700), (1090, 780)], .030, .028), ([(1212, 650), (1190, 740), (1130, 785)], .026, .026))]
FOLD += [_r('273', B(P), *o) for P, *o in (
    ([(1290, 650), (1298, 780), (1285, 900), (1185, 975)], .034, .030), ([(1345, 665), (1372, 800), (1370, 1000), (1315, 1080)], .036, .032), ([(1392, 720), (1420, 900), (1428, 1080), (1400, 1190)], .030, .032), ([(1240, 710), (1200, 850), (1150, 955)], .030, .030),      # left upper arm
    ([(1130, 950), (1230, 1005), (1290, 1085)], .040, .026, .6), ([(965, 1055), (1080, 1085), (1200, 1140), (1265, 1145)], .036, .024), ([(1010, 1020), (1120, 1000), (1200, 1060)], .024, .026),      # elbow and lower sleeve
    ([(1015, 1190), (1085, 1350), (1110, 1550), (1150, 1690)], .046, .034), ([(935, 1200), (912, 1400), (865, 1600), (800, 1760)], .040, .034), ([(965, 1230), (962, 1430), (985, 1620)], .028, .030), ([(1222, 1170), (1222, 1350), (1200, 1550), (1235, 1750), (1360, 1910)], .056, .038, -.5),
    ([(1130, 1200), (1165, 1380), (1160, 1560)], .032, .032), ([(1110, 1500), (1170, 1700), (1210, 1810), (1300, 1925)], .044, .036), ([(1000, 1620), (1055, 1800), (1110, 1920)], .036, .034), ([(820, 1765), (880, 1860), (985, 1925)], .034, .026),      # the long folds over the left leg
    ([(1290, 1180), (1292, 1300), (1275, 1395)], .036, .026), ([(1345, 1090), (1402, 1160), (1415, 1270)], .032, .030), ([(1360, 1365), (1440, 1325), (1492, 1268)], .024, .022), ([(1440, 1010), (1420, 1120), (1455, 1230)], .026, .026),      # on the seat
    ([(275, 645), (290, 740), (295, 825)], .028, .022), ([(330, 632), (352, 740), (345, 845)], .030, .024), ([(395, 622), (432, 720), (445, 830)], .032, .026), ([(440, 612), (485, 700), (560, 785), (680, 795)], .036, .028), ([(500, 590), (535, 690), (620, 748), (705, 738)], .034, .028), ([(600, 550), (640, 640), (720, 690)], .028, .026),      # right sleeve from its inner side
    ([(1140, 500), (1090, 600), (1015, 760), (955, 860)], .052, .030, .5), ([(1220, 410), (1215, 560), (1160, 690), (1080, 810), (990, 900)], .034, .030))]      # the broad left lapel and the hood's roll
WEST = women.OVER; WEST['west'], WEST['hind'] = aimed((-9., -.2, 1.), (0, -.1, 1.), 4000, 1200, 1300), aimed((1.5, 9., 1.6), (.2, .2, 1.1), 4000, 1200, 1300)      # his right side and his back, no photo: lines are points of his frame
FOLD += [_r('hind', P, *o) for P, *o in (([(.12, .2, 1.52), (.04, .2, 1.25), (-.06, .2, 1.0), (-.18, .2, .82)], .026, .040), ([(.20, .2, 1.50), (.15, .2, 1.22), (.08, .2, 1.0), (-.02, .2, .82)], .030, .044, -.5), ([(.32, .2, 1.50), (.30, .2, 1.25), (.24, .2, 1.02), (.16, .2, .82)], .030, .046), ([(.42, .2, 1.47), (.44, .2, 1.22), (.40, .2, 1.0), (.30, .2, .83)], .032, .042, -.5),
    ([(.49, .2, 1.36), (.50, .2, 1.15), (.47, .2, .98), (.42, .2, .84)], .028, .038), ([(.0, .2, 1.46), (-.06, .2, 1.28), (-.10, .2, 1.10)], .026, .036), ([(.12, .2, 1.52), (.24, .2, 1.45), (.38, .2, 1.44), (.47, .2, 1.48)], .024, .034, .6))]      # down the bent back, never two alike; the hood's lower roll
FOLD += [_r('west', P, *o) for P, *o in (([(.12, 1.06), (.14, .94), (.10, .82)], .024, .036), ([(.10, .86), (-.04, .80), (-.17, .70)], .030, .034), ([(.16, .78), (.02, .71), (-.12, .62)], .026, .032),
    ([(-.03, 1.57), (-.11, 1.44), (-.09, 1.33)], .026, .028), ([(-.13, 1.50), (-.19, 1.38), (-.16, 1.24)], .030, .030), ([(-.22, 1.43), (-.26, 1.33), (-.22, 1.19)], .032, .028), ([(-.31, 1.41), (-.33, 1.31), (-.29, 1.19)], .030, .026), ([(-.40, 1.41), (-.415, 1.31), (-.39, 1.22)], .026, .022))]      # thigh and outside of the sleeve
FOLD = [(k, [(-.3, *a) for a in P] if k == 'west' else P, *o) for k, P, *o in FOLD]
FOLD += [('273', B([(1105, 810), (1130, 710), (1190, 635), (1262, 604), (1322, 626), (1390, 662)]), (.018, .032), 'step', 0), ('231', A([(1105, 645), (1165, 600), (1213, 574)]), (.014, .026), 'step', 0)]      # the shoulder cape's edge

def cloth(h=.011, fine=True):
    f = mass(h); v, q = f.mesh(); v, q = finer(v, q) if fine else (v, q); women.eyes, women.low204 = eyes, lambda p: p; return women.drapery(f, v, q, FOLD), q

# ---------------------------------------------------------------- head: the shared face made into a broad, laughing man of middle age (nobody's likeness); short hair in thick locks under a soft cap that hangs over at the back
EYE, HS, WIDE = V(.340, -.266, 1.655), .845, 1.04; RH = frame(V(-.21, -.97, -.17), V(.36, -.1, .93))      # between his eyes; photo metres per unit of women.greek_face; the way he looks (12 degrees to his right, down) and leans his head (21 degrees to his left)
def face(f):
    t = lambda P, w, k=.012, sub=False, th=None, n=None: f.add(tube(P, np.asarray(w, float), th, n, n=8), k, sub=sub); e = lambda c, r, k=.02, sub=False: f.add(ell(c, r), k, sub=sub)
    e((0, .105, .055), (.134, .165, .172), .03); e((0, -.046, -.127), (.052, .021, .036), .025)      # skull and high forehead; the shared lips are filled in
    e((0, -.040, -.212), (.042, .036, .034), .03); t([(0, -.045, .030), (0, -.073, -.010), (0, -.090, -.048)], [.015, .0180, .0195], .012); e((0, -.095, -.062), (.024, .022, .020), .012)      # long chin, strong nose with a hump
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]
        e((s * .025, -.070, -.070), (.0130, .017, .013), .008); e((s * .078, .020, -.155), (.032, .060, .040), .05)      # nostril's wing, jaw
        e((s * .074, -.024, -.058), (.034, .026, .023), .022); t(S((.024, -.066, -.064), (.052, -.054, -.086), (.074, -.036, -.118), (.074, -.030, -.150)), [.006, .0085, .0070, .003], .016, True)      # cheek pushed up by the laugh, the deep fold beside nose and mouth
        t(S((.012, -.050, .026), (.042, -.055, .046), (.080, -.036, .042), (.104, -.006, .016)), [.010, .0130, .012, .007], .014)      # brow, lifted
        t(S((.024, -.040, .0110), (.055, -.0475, .0165), (.090, -.024, .006)), [.005, .0085, .0050], .005); t(S((.028, -.040, -.0150), (.056, -.0455, -.0175), (.088, -.024, -.011)), [.004, .0062, .004], .005); t(S((.028, -.044, -.030), (.056, -.047, -.038), (.088, -.028, -.030)), .0042, .009, True)      # heavy upper lid, the lower one pushed up by the laugh, the bag under the eye
        e((s * .055, -.0445, .0045), (.0075, .0065, .0075), .003, True)      # the bored pupil: small and shallow, half under the lid (deep wide holes stared like a doll's)
        for a in (-.018, .003, .024): t(S((.100, -.010, a * .4), (.120, .014, a * 1.4)), [.0045, .0030], .006, True)      # crow's feet
        e((s * .128, .085, -.055), (.016, .030, .046), .008); e((s * .143, .078, -.050), (.010, .016, .026), .006, True)      # ear
        t(S((.035, .040, -.215), (.050, .070, -.32), (.040, .075, -.44)), [.014, .016, .014], .02)      # neck cords
    M = [(-.064, -.038, -.102), (-.042, -.056, -.121), (0, -.067, -.132), (.042, -.056, -.121), (.064, -.038, -.102)]; up = lambda dy, dz: [(x, y + dy, z + dz) for x, y, z in M]
    t(up(.002, .012), [.003, .0050, .0062, .0050, .003], .012); t(up(.001, -.017), [.004, .0080, .0100, .0080, .004], .012); t(up(-.006, -.001), [.0035, .0100, .0125, .0100, .0035], .004, True); t([(-.034, -.046, -.120), (0, -.054, -.126), (.034, -.046, -.120)], [.005, .0065, .005], .003)      # a laughing mouth, a little open, corners up; the row of teeth as one form
    for z, x in ((.078, .058), (.098, .064), (.118, .056)): t([(-x, -.024, z - .006), (-.022, -.044, z + .004), (.022, -.044, z + .002), (x, -.024, z - .004)], .0040, .009, True)      # forehead
def hair_cap(f):
    lock = lambda P, w, g=0.: f.add(tube(P, np.array(w), np.array(w) * .55, np.asarray(P) - V(0, .11, .02), n=12, info=True), .014, disp=lambda X, Y, Z, U: .0055 * np.sin(U[1] * 3 + U[0] * 22 + g))
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; c = ell((0, .110, .115), (.146, .182, .152))[2](X, Y, Z); b = ell((0, .245, .080), (.138, .118, .098))[2](X, Y, Z)
    c = women._u(c, b, .07) + F(.0050) * np.sin(X * 26 + 14 * Y) * np.sin(Y * 23 + 8 * Z + 1) + F(.0040) * np.sin(Y * 40 - 26 * Z + 9 * X)      # soft cloth, a few pulls
    edge = (np.interp(Y, [-.10, -.04, .06, .17, .24, .31], [.158, .152, .126, .085, .030, .0]).astype(F) - Z + F(.10) * np.maximum(np.abs(X) - F(.05), 0)) * F(.72); f.d = women._u(f.d, -women._u(-c, -edge, .022), .010).astype('f4')      # the cap sits close: its lower edge runs from the hairline down over the ears, the bag hangs over the nape
    for s in (-1, 1):
        for i, (P, w) in enumerate((([(.006, -.030, .165), (.028, -.050, .142), (.050, -.050, .122)], [.018, .021, .010]), ([(.045, -.022, .160), (.078, -.034, .134), (.094, -.026, .106)], [.020, .025, .011]), ([(.085, .000, .150), (.112, -.004, .108), (.124, -.006, .066)], [.022, .029, .012]), ([(.110, .035, .125), (.140, .030, .070), (.150, .016, .020)], [.024, .033, .014]),
            ([(.120, .080, .095), (.150, .075, .030), (.158, .054, -.025)], [.026, .035, .015]), ([(.122, .130, .060), (.150, .135, -.015), (.152, .116, -.075)], [.028, .037, .017]), ([(.100, .185, .030), (.120, .192, -.045), (.112, .172, -.100)], [.030, .038, .020]), ([(.035, .215, .02), (.045, .222, -.055), (.038, .200, -.110)], [.034, .040, .022]))):
            lock([(s * x + .010 * math.sin(2.7 * i + s) * k, y, z + (.010 * math.sin(4 * i + 2 * s)) * k) for k, (x, y, z) in enumerate(P)], w, i + s)
def head(h=.0032):
    f = Field((-.24, -.15, -.46), (.24, .40, .33), h); women.greek_face(f); face(f); hair_cap(f); f.d = np.maximum(f.d, F(-.430) - f.ax[2]).astype('f4'); v, q = keep_big(*f.mesh()); return (v * V(WIDE, 1, 1)) @ RH.T * HS + EYE, q

# ---------------------------------------------------------------- hands, shoes, stool
def hands(h=.0045):
    f = Field((-.62, -.86, 1.16), (-.20, -.36, 1.54), h); t = lambda P, w, th=None, n=None, k=.010: f.add(tube(P, np.asarray(w, float), th, n, n=8), k)      # RIGHT: thumb up, forefinger to the viewer, the others bent towards him (points from 231 and 273 together)
    t([(-.40, -.44, 1.325), (-.455, -.535, 1.345), (-.460, -.60, 1.350)], [.046, .043, .056], [.042, .034, .032], V(-1, .3, 0), .02); t([(-.452, -.575, 1.350), (-.452, -.655, 1.345)], [.060, .064], [.030, .026], V(-1, .2, 0), .02)
    for P, w in (([(-.440, -.635, 1.388), (-.424, -.712, 1.366), (-.408, -.748, 1.334), (-.397, -.758, 1.304)], [.0225, .0215, .0195, .0155]), ([(-.455, -.660, 1.372), (-.424, -.712, 1.340), (-.365, -.705, 1.312), (-.300, -.672, 1.292)], [.0215, .0215, .0195, .0155]),
                 ([(-.466, -.650, 1.338), (-.424, -.690, 1.298), (-.375, -.680, 1.285), (-.322, -.655, 1.278)], [.0205, .0205, .0185, .0150]), ([(-.470, -.625, 1.308), (-.422, -.660, 1.262), (-.375, -.652, 1.250), (-.335, -.632, 1.252)], [.0185, .0185, .0165, .0135]), ([(-.435, -.560, 1.375), (-.400, -.595, 1.412), (-.340, -.638, 1.430), (-.286, -.672, 1.450)], [.028, .0270, .0245, .0185])): t(P, w)
    g = Field((.04, -.46, .64), (.50, -.10, 1.06), h); t = lambda P, w, th=None, n=None, k=.010: g.add(tube(P, np.asarray(w, float), th, n, n=8), k)      # LEFT: lying over the inside of the thigh, relaxed
    t([(.42, -.17, .965), (.345, -.225, .955), (.290, -.265, .905)], [.044, .044, .060], [.040, .034, .032], V(-.4, -.6, .7), .02); t([(.310, -.255, .925), (.245, -.287, .860)], [.062, .066], [.031, .027], V(-.4, -.6, .7), .02)
    for P, w in (([(.222, -.262, .868), (.165, -.292, .825), (.125, -.305, .775), (.108, -.305, .735)], [.0215, .0205, .0190, .0150]), ([(.232, -.292, .848), (.180, -.330, .795), (.150, -.338, .735), (.140, -.332, .685)], [.0220, .0215, .0195, .0155]),
                 ([(.252, -.312, .835), (.212, -.350, .780), (.188, -.352, .718), (.180, -.342, .672)], [.0215, .0205, .0185, .0150]), ([(.278, -.322, .835), (.250, -.358, .785), (.232, -.360, .730), (.226, -.348, .690)], [.0195, .0190, .0170, .0135]), ([(.300, -.215, .905), (.240, -.232, .860), (.190, -.245, .820)], [.026, .0235, .0170])): t(P, w)
    return [f.mesh(), g.mesh()]
def shoes(h=.006):
    f = Field((.30, -.80, .06), (.66, -.18, .44), h); s = lambda P, w, th, k=.03: f.add(tube(P, w, th, V(0, 0, 1), n=8), k); s([(.440, -.36, .170), (.462, -.49, .168), (.483, -.61, .150), (.498, -.700, .140)], [.058, .062, .064, .042], [.060, .056, .040, .026]); f.add(tube([(.45, -.26, .32), (.445, -.36, .22)], [.062, .058]), .04)      # left shoe, forward on the plinth
    f.add(tube([(.398, -.455, .205), (.450, -.470, .226), (.505, -.455, .200)], .009, n=8), .008)      # its edge at the ankle
    g = Field((-.50, -.36, .06), (-.14, .14, .74), h); g.add(tube([(-.285, -.12, .72), (-.305, -.06, .46), (-.300, -.01, .27), (-.295, .0, .17)], [.090, .080, .064, .068], n=8), .03); g.add(tube([(-.292, .03, .165), (-.312, -.10, .168), (-.335, -.21, .148), (-.350, -.285, .137)], [.056, .062, .060, .026], [.055, .055, .038, .020], V(0, 0, 1), n=8), .03)      # right boot, back under the seat
    for z in (.24, .275, .31): g.add(tube([(-.37, -.05, z), (-.31, -.105, z - .014), (-.24, -.05, z)], .008), .012)      # creases
    for x in (f, g): x.d = np.maximum(x.d, F(TOP - .012) - x.ax[2]).astype('f4')
    return [f.mesh(), g.mesh()]

BOARD = [(1390, 1560), (1690, 1560), (1692, 1640), (1664, 1662), (1668, 1688), (1696, 1696), (1692, 1722), (1676, 1735), (1690, 1800), (1702, 1950), (1722, 1975), (1712, 2004), (1738, 2030), (1754, 2060), (1748, 2100), (1768, 2130), (1776, 2260), (1690, 2260), (1682, 2175), (1668, 2146), (1642, 2138), (1632, 2104), (1600, 2088), (1562, 2104), (1550, 2140), (1520, 2160), (1510, 2260),
         (1420, 2260), (1428, 2130), (1446, 2092), (1462, 2050), (1468, 2012), (1452, 1980), (1442, 1760), (1428, 1722), (1440, 1700), (1426, 1660), (1392, 1630)]      # the carved side board in 273: notched edges, arched foot
def stool(h=.005):
    """Seat board over two carved side boards, joined by two rails whose pegs show outside. The far one is the mirror image (not seen in any photo)."""
    f = Field((-.44, -.06, .07), (.62, .56, .80), h); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; P = np.array([seen('273', *p, .47, 0)[1:] for p in BOARD]); y, z = Y[0], Z[0]; d = np.full(np.broadcast_shapes(y.shape, z.shape), 9.); ins = np.zeros(d.shape, bool)
    for (ay, az), (by, bz) in zip(P, np.roll(P, -1, 0)):
        e = (by - ay, bz - az); u = np.clip(((y - ay) * e[0] + (z - az) * e[1]) / (e[0] ** 2 + e[1] ** 2 + 1e-9), 0, 1); d = np.minimum(d, np.hypot(y - ay - u * e[0], z - az - u * e[1])); ins ^= ((az > z) != (bz > z)) & (y < e[0] * (z - az) / (e[1] if bz != az else 1) + ay)
    d = np.where(ins, -d, d)[None]
    for x in (.435, -.285): f.d = np.minimum(f.d, np.maximum(d, np.abs(X - F(x)) - F(.035))).astype('f4')
    for yy in (.19, .345): f.add(slab(V(-.345, yy - .022, .275), V(.500, yy + .022, .325), .006), .004)      # rails with their pegs
    f.add(slab(V(-.345, .03, .700), V(.525, .440, .755), .020), .006)      # seat
    for yy in (.09, .40): f.add(slab(V(-.29, yy - .015, .64), V(.44, yy + .015, .71), .008), .006)      # aprons under it
    f.d = np.maximum(f.d, F(TOP - .012) - Z).astype('f4'); return f.mesh()

def join(g, v, q):
    """The closed mesh v, q put into the field g, in slabs of height (Field.solid needs four copies of the whole grid)."""
    import openvdb
    b = openvdb.FloatGrid.createLevelSetFromPolygons((v - g.lo) / g.h, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=4.)
    for k in range(0, g.n[2], 48): d = np.empty((*g.n[:2], min(48, g.n[2] - k)), 'f4'); b.copyToArray(d, ijk=(0, 0, k)); d *= F(g.h); np.minimum(g.d[..., k:k + 48], d, out=g.d[..., k:k + 48])

def body(h=.005):
    """All but the head as one closed skin in photo metres: cloth with its hollows (sleeves, neck, under the hem), hands, shoes, stool, plinth."""
    v, q = cloth(); g = Field((-.70, -.80, -.02), (.82, .66, 1.80), h); join(g, v, q); del v, q; C = eyes(); outline(g, C['231'], OUT231, .02); outline(g, C['273'], OUT273, .02); X, Y, Z = g.box(g.lo, g.lo + h * (g.n - 1), 0)[1]; low = lambda z: np.s_[:, :, :int((z - g.lo[2]) / h)]; cut = lambda P, w, th=None, n=None, k=.012: g.add(tube(P, np.asarray(w, float), th, n, n=8), k, sub=True)
    zh = np.interp(g.ax[0], *HEM.T).astype(F)[:, None, None] + F(.010) * np.sin(X * 37); s = low(.66); u = np.maximum(np.maximum((Z[s] - zh) * F(.6), (Y - F(.045) - F(.026) * np.sin(X * 34 + 2.2 * np.sin(X * 9) + 3 * Z[s])) * F(.75)), X - F(.33)); g.d[s] = np.maximum(g.d[s], -u); u = np.maximum(np.maximum(F(.115) + F(.018) * np.sin(X * 31 + 2 * Z[s]) - Y, Z[s] - F(.66)), np.maximum(X - F(.34), F(-.45) - X)); g.d[s] = np.maximum(g.d[s], -u); del u      # everything below the front hem is open back to the hanging rear part
    cut([(-.27, -.13, .56), (-.12, -.13, .50), (.05, -.14, .42), (.24, -.15, .36)], [.095, .10, .10, .08], k=.02)      # and the cloth is thin: dark space rises behind it
    cut([(-.505, -.57, 1.33), (-.475, -.53, 1.325), (-.43, -.47, 1.32)], [.090, .074, .045]); cut([(.335, -.255, .950), (.375, -.215, .955), (.44, -.155, .96)], [.066, .054, .035])      # the sleeves' openings
    cut([(.31, -.13, 1.56), (.235, -.155, 1.40), (.165, -.135, 1.29), (.112, -.105, 1.20)], [.115, .095, .055, .012], [.10, .065, .045, .02], V(0, -1, .2), .015)      # the open neck
    r = g.like(); r.add(tube([(.41, .045, 1.60), (.24, .02, 1.60), (.150, -.075, 1.535), (.105, -.125, 1.450)], [.040, .060, .062, .022], .012, [V(0, 1, .2), V(-.5, .7, .4), V(-.75, -.4, .45), V(-.55, -.75, .3)], n=10), .004); r.add(tube([(.41, .045, 1.60), (.480, -.02, 1.555), (.430, -.105, 1.485), (.330, -.145, 1.390)], [.040, .055, .055, .022], .012, [V(0, 1, .2), V(.8, .1, .4), V(.6, -.7, .4), V(.4, -.85, .3)], n=10), .004); np.minimum(g.d, r.d, out=g.d); del r      # the shirt's turned collar, two broad points
    g.add(tube([(.21, -.02, 1.30), (.28, -.075, 1.50)], [.108, .088]), .02); g.add(ell((.19, -.035, 1.32), (.13, .070, .17)), .03)      # chest in the opening
    for v, q in hands() + shoes() + [stool()]: join(g, v, q)
    s = low(.15); Z = Z[s]; r = np.random.default_rng(2); w = [r.uniform(0, 6.3, 2) for _ in range(5)]; rough = sum(np.sin(X * F(6 + 5 * i) + a) * np.sin(Y * F(7 + 4 * i) + b) for i, (a, b) in enumerate(w)) * F(.0022)      # the plinth: a slab with a hand-modelled, uneven skin
    d = slab(V(-.655, -.627, -.02), V(.655, .627, TOP), .012)[2](X, Y, Z) - rough * np.sin(Z * 40 + 5 * X) - F(.004); g.d[s] = np.maximum(np.minimum(g.d[s], d), -Z); del d, rough; return keep_big(*g.mesh())

def closed(q, n): e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); return bool((np.unique(e[:, 0].astype(np.int64) * n + e[:, 1], return_counts=True)[1] % 2 == 0).all())
def big(w):
    """The face 1.5 times larger, for the thinning only: it keeps that many more triangles than cap and neck (arch_pair.head)."""
    q = (w / SCALE - EYE) @ RH / HS; k = smooth(.10, -.02, q[:, 1]) * smooth(.17, .08, np.abs(q[:, 0])) * smooth(.14, .07, q[:, 2]) * smooth(-.27, -.17, q[:, 2]); c = V(0, .10, -.05); return ((c + (q - c) * (1 + 1.5 * k[:, None])) @ RH.T * HS + EYE) * SCALE
def thin(v, f, n):
    """arch_out.reduce in steps, and in units of 5 mm: in one step on metres every error was under its threshold and it ate whole parts (the head was gone)."""
    import arch_out as O
    w, g, i = v * 200., f, np.arange(len(v))
    for m in [m for m in (60000, 20000, 8000, 3000, 1000, 500) if n * 1.5 < m < len(f)] + [n]: w, g, j = O.reduce(w, g, m); i = i[j]
    print('thinned', len(f), 'to', len(g), 'volume', round(O.volume(w / 200, g) / O.volume(v, f), 3), flush=True); return w / 200, g, i
def make():
    import arch_out as O
    P = [(v * SCALE, q) for v, q in (body(), head())]; k = len(P[0][0]); assert all(closed(q, len(v)) for v, q in P), 'open edges'; v, q = np.vstack([p[0] for p in P]), np.vstack([P[0][1], P[1][1] + k])
    assert abs(v[:, 2].max() - 1.66) < .03 and v[:, 2].min() > -.001 and abs(v[:, 0]).max() < .66 and abs(v[:, 1]).max() < .72, (v.min(0), v.max(0)); np.savez(HERE / 'cache/clay_poet.npz', v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads, closed', v.min(0).round(3), v.max(0).round(3), flush=True)
    low = []
    for (v, q), n in zip(P, (TRIS - HEAD_TRIS, HEAD_TRIS)): f = O.tris(q); w, g, i = thin(big(v) if n == HEAD_TRIS else v, f, n); w = v[i] if n == HEAD_TRIS else w; assert abs(O.volume(w, g) / O.volume(v, f) - 1) < .06, 'thinning lost a part'; low.append(O.used(w, g))
    v = np.vstack([a for a, _ in low]); f = np.vstack([low[0][1], low[1][1] + len(low[0][0])]); assert O.closed(f) and len(f) <= 12000; np.savez(HERE / 'cache/low_poet.npz', v=v.astype('f4'), f=f); print('LOW', len(f), 'triangles')
    O.SUFFIX = ''; O.GREEN = np.array([52., 50., 42.]); a, b = (P[0][0], O.tris(P[0][1])), (P[1][0], O.tris(P[1][1])); out = []
    for (v, f), n in ((a, FAR - 260), (b, 260)): N = O.normals(v, f); s = O.shade(v, f, N, .02); w, g, i = thin(v, f, n); assert abs(O.volume(w, g) / O.volume(v, f) - 1) < .1 and len(g) <= n * 1.1, (len(g), 'light version'); s = O.spread(s, f, 6)[:, None]; g, w = g, w; w, g, i = O.used(w, g, i); out.append((w, g, (O.GREEN * 1.2 - O.GREEN * .8 * s)[i], N[i]))
    O.write('poet_far', np.vstack([o[0] for o in out]), np.vstack([out[0][1], out[1][1] + len(out[0][0])]), np.vstack([o[2] for o in out]), np.vstack([o[3] for o in out]))

# ---------------------------------------------------------------- bake (sculpt.py), paint, test scene, pictures: one job in Blender
LOOK = HERE / 'cache/poet_look'; STONE = (1.43, 1.32, 1.89); FACING = 84.      # the built pedestal's top (side to side, front to back) and height; which way he looks (degrees from east)
class poet:
    """The figure as sculpt.run asks for it: the finished clay."""
    extra, marks, fold = [], {}, np.zeros((1, 1), 'f4')
    def __init__(s, h): d = np.load(HERE / 'cache/clay_poet.npz'); s.mesh = d['v'], d['q']
    def parts(s, low=False): return [s.mesh]
    def face(s, w): import women; return (w / SCALE - EYE) @ RH / HS / women.SC      # life-size metres from between his eyes; sculpt.front: his face gets its own flat piece of the sheet
def bake():
    """sculpt.run with our own thinned mesh: its even thinning gives the head too few triangles."""
    import bpy, figures, sculpt
    figures.ELSEWHERE['poet'] = 'poet'; lay = sculpt.unwrap
    def unwrap(lo, face=None): d = np.load(HERE / 'cache/low_poet.npz'); m = bpy.data.meshes.new('low'); m.from_pydata(d['v'].tolist(), [], d['f'].tolist()); m.update(); m.shade_smooth(); lo.data = m; lay(lo, face)
    sculpt.unwrap = unwrap; sculpt.run('poet', *SIZE['poet'])
def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """Colour, roughness, metal from the baked masks (arguments as tex.patina): old street bronze, brown-black, grey-green where water runs and stands, worn lighter on what sticks out (231, 232, 273)."""
    import tex
    ss, lerp, C = tex.ss, tex.lerp, tex.C; g = lambda q: np.clip((q - .5) / .14, -2.5, 2.5); a, f, s1, m, s2, e, k = map(g, (n1, n2, st, n3, st2, e60, e130)); steep = ss(.95, .6, up); open_ = ss(.72, .97, mid) * ss(.55, .9, ao)
    green = np.clip(.55 * ss(.2, 1.3, m + .5 * a) + .60 * steep * ss(.3, 1.3, s1 + .5 * m) + .35 * ss(.75, .98, up) * ss(-.6, .8, a + .4 * f), 0, 1) * (.35 + .65 * ss(.25, .7, ao)); worn = open_ * ss(.9, .99, line) * ss(-.3, 1.2, .6 * f + .6 * m + .3 * e) * (1 - .5 * green)
    import women; P, at = women.texels(name, ao.shape[0]); q = poet.face(None, P); eye = np.zeros(ao.shape, 'f4'); eye[at] = (q[:, 1] < .05) * np.exp(-((np.abs(q[:, 0]) - .0297) / .024) ** 4 - (q[:, 2] / .017) ** 4); worn = worn * (1 - eye)      # his eyes: one dark bronze; rubbed bright round the drilled pupils they looked like a doll's
    col = C(.052, .043, .034) * (1 + .12 * a + .10 * f + .06 * e)[..., None]; col = lerp(col, C(.082, .052, .032), (.55 * ss(-.2, 1.2, -m + .3 * f) * ss(.9, .5, ao))[..., None])      # brown in shelter
    col = lerp(col, C(.105, .128, .108) * (1 + .10 * f + .08 * k)[..., None], (.85 * green)[..., None]); col = lerp(col, C(.200, .185, .150), (.50 * worn)[..., None]); deep = 1 - (1 - .7 * ss(.45, .12, mid)) * (1 - .6 * ss(.6, .2, line)); col = lerp(col, C(.014, .012, .010), (.8 * deep)[..., None]); col = lerp(col, C(.040, .036, .029), (.85 * eye)[..., None])
    return np.clip(col, 0, 1), np.clip(.46 + .26 * green - .08 * worn + .12 * deep + .04 * f, .3, .9), np.clip(.75 * (1 - .75 * green) * (1 - .6 * deep), 0, 1)
def paint():
    """Paint again from the masks of the last bake, without Blender: python3.13 parts/statues/poet.py paint. The pictures then need a job (`-- shots`)."""
    import women; m = np.load(HERE / 'cache/masks/poet.npz'); o, a, b, c, d = (m[k].astype('f4') / 255 for k in 'oabcd'); t = lambda x: np.moveaxis(x, -1, 0); c, d = t(c), t(d)
    women.patina = lambda *_: patina('poet', *t(o), *t(a), *t(b), c[0], c[1], c[2] * 2, d[0] * 2 - 1, d[1] * 2 - 1, m['fold']); women.repaint('poet')
def test():
    """test_poet/part.blend: the statue on a plain pedestal of the built size, at the origin, looking the way he does in the square."""
    import bpy, geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_poet'); bpy.context.scene.collection.children.link(coll); d = np.load(geo.CACHE / 'poet.npz'); a = math.radians(FACING + 90); me = geo.mesh('poet', [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180)
    me.materials.append(geo.material('poet', *(geo.load_tex('poet' + x, not x) for x in ('', '_n', '_orm')))); geo.obj('poet', me, coll, loc=(0, 0, STONE[2]), rot=a); w, l, t = STONE; c = np.array([(x * w / 2, y * l / 2, z) for z in (0, t) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'f4')
    geo.obj('test_stone', geo.mesh('test_stone', [dict(v=c, f=[(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], uv=np.zeros((6, 4, 2)))]), coll, geo.material('test_stone', color=(.52, .50, .46), rough=.9), (0, 0, 0), a); (HERE / 'test_poet').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_poet/part.blend'), relative_remap=True)
def shot(eye, at, *rest): a = math.radians(FACING + 90); r = lambda p: f'{p[0] * math.cos(a) - p[1] * math.sin(a):.3f},{p[0] * math.sin(a) + p[1] * math.cos(a):.3f},{p[2] + STONE[2]:.3f}'; return [f'--pos={r(eye)}', f'--look={r(at)}', *rest]      # his frame to the test scene
SHOTS = {'231': shot((-.62, -4.2, -.19), (.05, 0, .72), '--mm', '45', '--res', '960x1280'), '273': shot((5.6, -3.8, -.19), (0, 0, .80), '--mm', '85', '--res', '960x1280'), 'far': shot((-3., -9.5, -.19), (0, 0, .30), '--mm', '85', '--res', '960x1280'), 'back': shot((3.2, 5.5, -.19), (0, 0, .75), '--mm', '70', '--res', '960x1280')}
if __name__ == '__main__' and '--' in sys.argv:
    import runpy, sculpt, figures
    if sys.argv[-1] == 'all': bake()
    else: figures.ELSEWHERE['poet'] = 'poet'; sculpt.repaint('poet')
    test(); LOOK.mkdir(exist_ok=True)
    for key, args in SHOTS.items(): sys.argv = ['blender', '--', '--parts', 'statues/test_poet', '--out', str(LOOK / f'{key}.png'), *args]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()      # render.py holds the render lock until closed

if __name__ == '__main__' and '--' not in sys.argv:
    a = sys.argv[1:]
    if a[0] == 'quick':
        h = float(a[2]) / 1000 if len(a) > 2 else .011; D = dict(cloth=lambda: [cloth(h)], head=lambda: [head()], hands=hands, shoes=shoes, stool=lambda: [stool()], body=lambda: [body()]); P = sum((D[k]() for k in (a[3:] or ['cloth', 'head', 'hands', 'shoes', 'stool'])), [])
        n = np.cumsum([0] + [len(v) for v, _ in P]); np.savez(a[1], v=np.vstack([v for v, _ in P]).astype('f4'), q=np.vstack([q + n[i] for i, (_, q) in enumerate(P)]).astype('i4'))
    elif a[0] == 'clay': make()
    elif a[0] == 'paint': paint()
