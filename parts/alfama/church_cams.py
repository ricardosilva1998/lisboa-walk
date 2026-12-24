# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the church photos, solved together with the points seen in them. Two frames (u along the church from the front inwards to the east, v to its north, z as everywhere):
A = Santo António (photos 1757, 1534, 1744, 1758, 1723, 1764), B = Santa Luzia (9, 1081, 212, 257, 1132).
uv run -q --with numpy --with scipy python parts/alfama/church_cams.py [A|B]     solves, prints the errors, writes church_cams.json
Straightened photos (1744) have a free picture centre."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo')]; from cams import axes      # noqa: E402
FRAME = {'A': ((317.74, -555.49), -27.5), 'B': ((670.27, -457.96), 28.5)}       # origin and turn; the laser puts the ridge of A 0.06 degrees off this axis
def world(f, u, v): (x, y), a = FRAME[f]; a = math.radians(a); return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
def local(f, x, y): (a0, b0), a = FRAME[f]; a = math.radians(a); x, y = x - a0, y - b0; return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
CV, AX = 4.8, 4.95                                                        # middle of the dome (u 23.7), axis of nave and front
def c8(k, r=5.45, z=28.6): a = math.radians(22.5 + 45 * k); r /= math.cos(math.radians(22.5)); return 23.7 + r * math.cos(a), CV + r * math.sin(a), z
# point: u, v, z and how far each may be off
P = {'A': {
    'eave SW/S': (*c8(-3), .15, .15, .15), 'eave S/SE': (*c8(-2), .15, .15, .15), 'eave SE/E': (*c8(-1), .15, .15, .15), 'eave E/NE': (*c8(0), .15, .15, .15), 'finial': (23.7, CV, 35, .1, .1, 2),
    'cross': (-1, AX, 32, .6, .1, 3), 'vase S': (-1, -.6, 28, .8, .6, 3), 'vase N': (-1, 10.5, 28, .8, .6, 3), 'front cornice S': (-2.2, -1.7, 22.6, .5, .4, 1), 'front cornice N': (-2.2, 11.6, 22.6, .5, .4, 1),
    'nave parapet W': (-1.5, -.9, 24, .8, .4, 1), 'T cornice W': (17.2, -4.2, 22.5, .5, .5, 1), 'T parapet W': (17.8, -3.4, 24, .5, .5, 1), 'pier cornice': (30, -4, 22.5, 2, .8, 1), 'pier parapet': (30, -3.2, 24, 2, .8, 1), 'inner cornice': (30.5, -3, 22.5, 2, .8, 1),
    'P4 cornice': (36.5, -2.8, 22.5, 2, 1, 1), 'P4 parapet': (36, -2, 24, 2, 1, 1), 'P5 cornice': (41.5, 1, 22.5, 2, 2, 1), 'P5 parapet': (41, 1.5, 24, 2, 2, 1), 'P6 cornice': (42.8, 5, 22.5, 1.5, 2, 1),
    'P4 right': (37, -2, 20, 2, 1.5, 1), 'P5 left': (40.5, 0, 20, 2, 2, 1), 'P5 right': (41.5, 1.8, 20, 2, 2, 1), 'P5 foot': (40.5, 0, 13.6, 2, 2, .3),
    'door TL': (25.5, -3, 16, 2, .8, 2), 'door TR': (27.3, -3, 16, 2, .8, 2), 'door BL': (25.5, -3, 12.1, 2, .8, .25), 'w4 TL': (25.7, -3, 20, 2, .8, 2), 'w4 BR': (27, -3, 18, 2, .8, 2), 'w3 TL': (20.5, -3, 20, 2, .8, 2), 'w3 BR': (22, -3, 18, 2, .8, 2),
    'w2 TL': (10, -.8, 20, 4, .5, 2), 'w2 BR': (11, -.8, 18, 4, .5, 2), 'w1 TL': (4, -.8, 20, 4, .5, 2), 'w1 BR': (5, -.8, 18, 4, .5, 2), 'w5 TL': (32.5, -2.7, 20, 2, .8, 2), 'w5 BR': (34.5, -2.7, 18, 2, .8, 2), 'slit TL': (35.8, -2.5, 19, 2, 1, 2), 'pier foot': (29.8, -3.6, 12.45, 2, .8, .2),
    'eave NE/N': (*c8(1), .15, .15, .15), 'ridge E': (36, AX, 26, 2, .1, .3), 'P6 parapet': (42, 6, 24, 2, 2, 2), 'apex': (-1.8, AX, 28, .5, .1, 2), 'door L': (-1, AX + 1.2, 11.1, .7, .5, .2), 'door R': (-1, AX - 1.2, 11.1, .7, .5, .2), 'arch L': (-1, AX + 1.2, 14.5, .7, .5, 2), 'arch R': (-1, AX - 1.2, 14.5, .7, .5, 2),
    'sill S': (-1.2, -.3, 15.5, .5, .8, 2), 'sill N': (-1.2, 10.2, 15.5, .5, .8, 2)}, 'B': {
    'S tip': (-0.8, -1, 55, 0.3, 0.3, 0.5), 'S tip in': (1.2, -1, 55, 0.6, 0.3, 0.5), 'N tip': (-0.8, 8.9, 55, 0.3, 0.3, 0.5), 'cross': (0, 4, 62.5, 0.6, 0.2, 2), 'vase top': (0, 4, 60.5, 0.6, 0.2, 2), 'pyramid': (12.6, 4.35, 61, 0.1, 0.1, 0.15), 'inner eave': (7.7, -1, 55, 0.3, 0.3, 0.4), 'T tip SW': (7.7, -4.9, 55, 0.3, 0.3, 0.4), 'T apex S': (12.7, -4.9, 57.6, 0.15, 0.3, 0.2), 'T tip SE': (17.7, -4.9, 55, 0.3, 0.3, 0.4), 'w1 TL': (2.5, -0.6, 52, 1.5, 0.2, 2), 'w1 BR': (3.6, -0.6, 49.5, 1.5, 0.2, 2), 'b1 TL': (2.3, -0.6, 54.5, 1.5, 0.2, 2), 'b1 BR': (3.8, -0.6, 52.3, 1.5, 0.2, 2), 'w2 TL': (6.3, -0.6, 52, 1.5, 0.2, 2), 'w2 BR': (7.3, -0.6, 49.5, 1.5, 0.2, 2), 'tw TL': (8, -1.3, 52, 0.2, 1, 2), 'tw BR': (8, -2.5, 49.5, 0.2, 1, 2), 'tb TL': (8, -1.2, 54.5, 0.2, 1, 2), 'tb BR': (8, -2.7, 52.5, 0.2, 1, 2), 'door BL': (-0.6, 5, 44.75, 0.3, 0.8, 0.12), 'door BR': (-0.6, 3, 44.75, 0.3, 0.8, 0.12), 'p1 TL': (1, -0.6, 47, 0.5, 0.2, 1), 'p1 TR': (7.9, -0.6, 47, 0.2, 0.2, 1), 'p1 BR': (7.9, -0.6, 45.3, 0.2, 0.2, 0.4), 'corner foot': (-0.7, -0.8, 44.7, 0.3, 0.3, 0.15)}}
# photo: width, height, then the points in it (pixels)
SEEN = {'A': {
    '1757': (1280, 853, {'eave SW/S': (436.5, 298), 'eave S/SE': (517, 269), 'eave SE/E': (661, 267), 'eave E/NE': (770, 291), 'finial': (609, 167), 'cross': (289.3, 400.7), 'vase S': (187.3, 455), 'nave parapet W': (175, 531.7), 'T cornice W': (310, 513), 'T parapet W': (326.7, 475),
        'pier cornice': (630, 455), 'pier parapet': (630, 413), 'inner cornice': (658, 461), 'P4 cornice': (793, 436), 'P4 parapet': (793, 390.7), 'P5 cornice': (981.7, 436), 'P5 parapet': (978, 390), 'P6 cornice': (1095, 456), 'P4 right': (830, 535), 'P5 left': (943, 535), 'P5 right': (1003, 538),
        'door TL': (563, 662.7), 'door TR': (600, 661.7), 'door BL': (563, 783), 'w4 TL': (567.7, 530.7), 'w4 BR': (593, 614), 'w3 TL': (411, 550.7), 'w3 BR': (440, 620.7), 'w2 TL': (252.7, 584), 'w2 BR': (274, 639), 'w1 TL': (194, 592), 'w1 BR': (206.7, 644), 'w5 TL': (682.7, 524), 'w5 BR': (717, 609),
        'slit TL': (759, 560.7), 'pier foot': (628, 774), 'front cornice S': (161.7, 555), 'ridge E': (926, 320)}),
    '1534': (1280, 853, {'eave SW/S': (449, 180), 'eave S/SE': (546, 140), 'eave SE/E': (695, 144), 'eave E/NE': (787, 190), 'finial': (619.5, 78), 'cross': (281.5, 319), 'vase S': (183.5, 358.8), 'nave parapet W': (165, 424.7), 'T cornice W': (305, 395), 'T parapet W': (322, 356),
        'pier cornice': (698, 313.5), 'pier parapet': (698, 265.6), 'inner cornice': (727, 322), 'P4 cornice': (922, 281.5), 'P4 parapet': (915, 231.7), 'P5 cornice': (1128, 295), 'P5 parapet': (1111.7, 245), 'P6 cornice': (1195, 346.7), 'P4 right': (959, 401.7), 'P5 left': (1081.7, 407), 'P5 right': (1135, 415),
        'door TL': (598.7, 555.6), 'door TR': (652.5, 553.4), 'door BL': (597.8, 697.8), 'w4 TL': (609.4, 403), 'w4 BR': (644, 498.7), 'w3 TL': (413.5, 433), 'w3 BR': (446, 509), 'w2 TL': (238.5, 477), 'w2 BR': (257.6, 532), 'w1 TL': (182, 486), 'w1 BR': (193.8, 536), 'w5 TL': (754, 394.7), 'w5 BR': (804, 491.6),
        'slit TL': (864, 434), 'P5 foot': (1093, 661), 'front cornice S': (156, 453), 'ridge E': (1000, 193)}),
    '1744': (1920, 2560, {'cross': (955, 142), 'vase S': (1600, 440), 'vase N': (315, 445), 'front cornice S': (1776, 955), 'front cornice N': (138, 953), 'apex': (955, 333), 'door L': (791.6, 2456), 'door R': (1086, 2456), 'arch L': (797, 1924), 'arch R': (1086, 1924), 'sill S': (1560, 1700), 'sill N': (340, 1700)}),
    '1758': (1280, 960, {'cross': (711, 54.4), 'vase S': (934, 128), 'vase N': (499.5, 143), 'front cornice S': (1016, 279.5), 'front cornice N': (429.4, 292), 'apex': (711.7, 106), 'door L': (658, 866.7), 'door R': (793, 866.7), 'arch L': (662, 631.7), 'arch R': (782, 631.7), 'sill S': (972, 540), 'sill N': (480.5, 540)}),
    '1723': (1280, 759, {'vase N': (448, 159), 'front cornice S': (909, 258), 'front cornice N': (384, 324), 'arch L': (589.5, 628), 'arch R': (689.5, 620), 'sill S': (860.5, 521), 'sill N': (436, 556)}),
    '1764': (1280, 1920, {'finial': (527, 122), 'eave S/SE': (217, 413), 'eave SE/E': (475, 405), 'eave E/NE': (745, 410), 'eave NE/N': (850, 414), 'ridge E': (809, 651), 'P4 cornice': (303, 1045), 'P5 cornice': (699, 1122), 'P6 cornice': (1153, 1066), 'P4 parapet': (318, 930), 'P5 parapet': (725, 972), 'P6 parapet': (1130, 940),
        'P4 right': (412, 1241), 'P5 left': (645, 1299), 'P5 right': (795, 1303), 'pier cornice': (170.8, 940), 'pier parapet': (193.8, 832), 'P5 foot': (642, 1697)})}, 'B': {
    '9': (1280, 960, {'S tip': (518.7, 314.7), 'S tip in': (580.0, 341.3), 'N tip': (162.0, 406.7), 'vase top': (354.0, 120.0), 'pyramid': (696.0, 260.0), 'inner eave': (762.0, 440.7), 'T tip SW': (952.0, 424.7), 'T apex S': (1002.0, 338.7), 'T tip SE': (1064.7, 492.0), 'w1 TL': (586.7, 553.3), 'w1 BR': (624.7, 695.3), 'b1 TL': (578.7, 371.3), 'b1 BR': (633.3, 518.0), 'w2 TL': (722.0, 591.3), 'w2 BR': (750.0, 709.3), 'tw TL': (788.7, 596.7), 'tw BR': (843.3, 708.0), 'tb TL': (781.3, 451.3), 'tb BR': (853.3, 551.3), 'p1 TL': (553.3, 795.3), 'p1 TR': (758.0, 794.7), 'corner foot': (518.0, 925.3)}),
    '1081': (1280, 862, {'S tip': (492.3, 222.3), 'S tip in': (536.4, 241.8), 'N tip': (201.4, 287.3), 'cross': (370.9, 25.5), 'vase top': (362.7, 80.5), 'pyramid': (599.1, 193.6), 'inner eave': (660.0, 321.8), 'T tip SW': (800.0, 316.4), 'T apex S': (828.6, 257.7), 'w1 TL': (534.1, 402.7), 'w1 BR': (559.5, 514.1), 'b1 TL': (530.9, 265.5), 'b1 BR': (567.7, 377.7), 'w2 TL': (631.4, 435.9), 'w2 BR': (649.1, 529.1), 'tw TL': (681.4, 442.7), 'tw BR': (722.7, 527.7), 'tb TL': (674.1, 333.6), 'tb BR': (728.2, 410.0), 'door BL': (300.5, 684.5), 'door BR': (350.5, 685.5), 'p1 TR': (656.4, 598.6), 'p1 BR': (656.4, 656.4)}),
    '212': (1280, 960, {'S tip': (453.7, 315.3), 'S tip in': (503.7, 328.9), 'N tip': (265.8, 382.6), 'cross': (391.1, 144.2), 'vase top': (384.2, 196.3), 'pyramid': (667.4, 280.5), 'inner eave': (677.4, 398.9), 'T tip SW': (806.8, 386.8), 'T apex S': (862.1, 325.8), 'T tip SE': (927.9, 436.8), 'w1 TL': (508.4, 475.8), 'w1 BR': (541.1, 576.3), 'b1 TL': (508.9, 355.3), 'b1 BR': (554.2, 452.1), 'w2 TL': (638.4, 503.7), 'w2 BR': (662.6, 591.6), 'tw TL': (693.7, 508.9), 'tw BR': (725.8, 590.5), 'tb TL': (690.5, 406.8), 'tb BR': (733.2, 475.8), 'p1 TL': (465.8, 651.1), 'p1 TR': (668.9, 656.3)}),
    '257': (1280, 960, {'S tip': (178.1, 253.1), 'S tip in': (243.8, 256.9), 'cross': (303.1, 172.5), 'vase top': (296.2, 211.2), 'T apex S': (684.4, 148.8), 'T tip SE': (839.4, 265.6), 'w1 TL': (257.5, 389.4), 'w1 BR': (302.5, 481.2), 'b1 TL': (264.4, 282.5), 'b1 BR': (324.4, 364.4), 'w2 TL': (450.0, 405.0), 'p1 TR': (490.6, 556.2)}),
    '1132': (1280, 1920, {'S tip': (759.1, 769.1), 'S tip in': (838.2, 834.5), 'N tip': (151.8, 982.7), 'cross': (477.3, 504.5), 'vase top': (466.4, 589.1), 'inner eave': (1036.4, 1035.5), 'w1 TL': (850.9, 1168.2), 'w1 BR': (910.0, 1413.6), 'b1 TL': (824.5, 886.4), 'b1 BR': (901.8, 1121.8), 'w2 TL': (1013.6, 1254.5), 'w2 BR': (1056.4, 1450.0), 'tw TL': (1106.4, 1267.3), 'tw BR': (1218.2, 1437.3), 'tb TL': (1066.4, 1050.9), 'tb BR': (1200.0, 1187.3), 'door BL': (336.4, 1820.9), 'door BR': (455.5, 1830.9), 'p1 TL': (834.5, 1607.3), 'p1 TR': (1084.5, 1599.1), 'corner foot': (780.0, 1766.4)})}}
FREE = {'1744', '9'}
START = {'1757': (52, -28, 15.7, 128, 6, 0, 1300, 0, 0, 0), '1534': (48, -30, 15.5, 125, 8, 0, 1000, 0, 0, 0), '1744': (-16.6, 4.3, 10.4, 0, 0, 0, 1900, 0, -300, 0), '1758': (-16, 5, 10.4, 0, 15, 0, 950, 0, 0, 0), '1723': (-16, -4, 10.4, 25, 25, 0, 1200, 0, 0, 0), '1764': (62, -3, 46, 170, -28, 0, 1700, 0, 0, 0),
    '9': (-13, -14, 46.2, 45, 12, 0, 1000, 0, 0, 0), '1081': (-14, -12, 46.2, 40, 12, 0, 900, 0, 0, 0), '212': (-10, -15, 46.2, 50, 10, 0, 1000, 0, 0, 0), '257': (5, -19, 46.2, 80, 8, 0, 800, 0, 0, 0), '1132': (-14, -8, 46.2, 32, 12, 0, 1500, 0, 0, 0)}   # u, v, z, heading, pitch, roll, focal px, centre dx, dy, lens bend
EYE = {'1757': (15.5, 1.), '1534': (15.3, .6), '1744': (10.5, .4), '1758': (10.5, .4), '1723': (10.5, .4), '1764': (46, 4), '9': (46.4, .5), '1081': (46.3, .3), '212': (46.4, .3), '257': (46.4, .4), '1132': (46.2, .3)}
NEAR = {'1744': (-16.6, 4.3, 3), '1758': (-16, 5, 6), '1723': (-16, -4, 6)}
def project(c, w, h, p):
    s, d, f = axes(c); e = np.asarray(p, float) - c[:3]; z = e @ f; x, y = (e @ s) / z, (e @ d) / z; k = 1 + c[9] * (x * x + y * y)
    return np.stack([w / 2 + c[7] + c[6] * x * k, h / 2 + c[8] + c[6] * y * k], -1)
def load(photo): c = json.loads((HERE / 'church_cams.json').read_text())[photo]; return c, np.array(c['cam'])
def ray(photo, x, y):
    c, k = load(photo); s, d, f = axes(k); a, b = X, Y = (x - c['w'] / 2 - k[7]) / k[6], (y - c['h'] / 2 - k[8]) / k[6]
    for _ in range(9): q = 1 + k[9] * (a * a + b * b); a, b = X / q, Y / q
    return k[:3], s * a + d * b + f
def on(photo, x, y, axis, value):
    """Where the ray through a pixel meets the plane u, v or z = value; axis may be a wall ((u, v), (u, v)) instead, value then the distance in front of it."""
    o, r = ray(photo, x, y)
    if isinstance(axis, str): n, value = np.eye(3)['uvz'.index(axis)], value
    else: (a, b), (c, d) = axis; n = np.array([d - b, a - c, 0]) / math.hypot(c - a, d - b); value += n[:2] @ (a, b)
    return o + r * (value - n @ o) / (n @ r)
def cross(*seen):
    """Nearest point to the rays through (photo, x, y)... and how far it stays from each."""
    K, D = zip(*[ray(*s) for s in seen]); D = [d / np.linalg.norm(d) for d in D]; M = [np.eye(3) - np.outer(d, d) for d in D]; q = np.linalg.solve(sum(M), sum(m @ k for m, k in zip(M, K))); return q, [float(np.linalg.norm(m @ (q - k))) for m, k in zip(M, K)]
def solve(fr):
    from scipy.optimize import least_squares
    pts, seen = P[fr], SEEN[fr]; n, k = list(pts), list(seen); A = np.array([pts[a] for a in n]); x0 = np.r_[np.ravel([START[a] for a in k]), A[:, :3].ravel()]; split = lambda x: (x[:10 * len(k)].reshape(-1, 10), x[10 * len(k):].reshape(-1, 3))
    off = lambda x: [project(c, *seen[a][:2], split(x)[1][[n.index(b) for b in seen[a][2]]]) - np.array(list(seen[a][2].values())) for a, c in zip(k, split(x)[0])]
    def cost(x):
        C, Q = split(x); r = np.concatenate([(o / 2 * 1280 / seen[a][0]).ravel() for a, o in zip(k, off(x))] + [((Q - A[:, :3]) / A[:, 3:]).ravel()]); g = np.concatenate([[(c[2] - EYE[a][0]) / EYE[a][1], c[5] / 1.5, c[7] / (150 if a in FREE else .5), (c[8] - START[a][8]) / (400 if a in FREE else .5), c[9] / (.02 if a in FREE else .06), *([(c[0] - NEAR[a][0]) / NEAR[a][2], (c[1] - NEAR[a][1]) / NEAR[a][2]] if a in NEAR else [0, 0])] for a, c in zip(k, C)])
        return np.r_[np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r * r) - 1)), g]
    s = least_squares(cost, x0, x_scale='jac', max_nfev=900); C, Q = split(s.x)
    for a, c, o in zip(k, C, off(s.x)): print(a, 'camera', np.round(c, 3), 'error px median', round(float(np.median(np.hypot(*o.T))), 1), {b: tuple(int(t) for t in e) for b, e in zip(seen[a][2], o) if np.hypot(*e) > 5})
    for a, p in zip(n, Q): print(f'{a:16}', np.round(p, 2), 'moved', np.round(p - pts[a][:3], 2))
    return {a: dict(frame=fr, w=seen[a][0], h=seen[a][1], cam=[round(float(t), 5) for t in c]) for a, c in zip(k, C)}
if __name__ == '__main__':
    f = HERE / 'church_cams.json'; d = json.loads(f.read_text()) if f.exists() else {}
    for fr in sys.argv[1:] or list(P): d |= solve(fr)
    f.write_text(json.dumps(d, indent=1))
