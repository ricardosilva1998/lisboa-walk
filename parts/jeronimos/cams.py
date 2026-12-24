# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos, solved together with the points seen in them. Like parts/carmo/cams.py, but the image centre may be shifted too (photos that were cropped or whose verticals were straightened).
Our frame: u eastwards along the front of the long wing, v to the north (wall face of the wing = 0), z as in the whole project.
uv run -q --with numpy --with scipy python parts/jeronimos/cams.py    prints the errors and writes cams.json
Then, from Python: on('013', x, y, 'v', -7.7), cross(('013', x, y), ('359', x, y))."""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools'); import guard
import json, math, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ANGLE, ORIGIN = math.radians(-.28), (-6156.4, 87.3)
def world(u, v): return ORIGIN[0] + u * math.cos(ANGLE) - v * math.sin(ANGLE), ORIGIN[1] + u * math.sin(ANGLE) + v * math.cos(ANGLE)
def local(x, y): x, y = x - ORIGIN[0], y - ORIGIN[1]; return x * math.cos(ANGLE) + y * math.sin(ANGLE), -x * math.sin(ANGLE) + y * math.cos(ANGLE)

# point: u, v, z and how far each may be off (metres). Laser: walls 0.5, repeated bays 1
P = {f'{s}{k}': (-.6 + d * (17.1 + 6.72 * k), -.7, 12.7, 1, .4, 1) for s, d in (('W', -1), ('E', 1)) for k in range(11)}
P.update({f'{s}{k} foot': (-.6 + d * (17.1 + 6.72 * k), -1.2, -5.8, 1, .4, .3) for s, d, k in (('W', -1, 3), ('E', 1, 10))})
P.update({'PoL': (-10.5, -4, 21.9, 1.5, 1, 1.5), 'PiL': (-5.6, -4, 21.9, 1.5, 1, 1.5), 'PiR': (4.8, -4, 21.9, 1.5, 1, 1.5), 'PoR': (9.7, -4, 21.9, 1.5, 1, 1.5), 'door': (-.4, -4, -5.8, 1, .6, .2),
    'TWf': (-93.8, -.2, 29.5, .5, .5, 2), 'TWb': (-93.8, 12, 29.5, .5, .5, 2), 'TEf': (92, -.2, 29.5, .5, .5, 2), 'TEb': (92, 11.7, 29.5, .5, .5, 2), 'TWf foot': (-93.8, -2.5, -5.8, .7, .7, .3), 'TEf foot': (92, -2.5, -5.8, .7, .7, .3),
    'SW foot': (104.4, -8.8, -5.9, .7, .5, .15), 'SE foot': (113.7, -8.8, -5.9, .7, .5, .15), 'SW top': (104.4, -8.8, 17, .7, .5, 2), 'SE top': (113.7, -8.8, 17, .7, .5, 2),
    'SW low': (104.4, -8.8, 2.3, .7, .5, 1), 'SE low': (113.7, -8.8, 2.3, .7, .5, 1), 'SW mid': (104.4, -8.8, 10, .7, .5, 2), 'SE mid': (113.7, -8.8, 10, .7, .5, 2), 'ball': (109.5, -3.5, 39, 1, 1, 2),
    'B1f': (124, -9.5, 20, 1.5, 1, 2), 'B1b': (124, -8, 21, 1.5, 1, 2), 'B2f': (135, -9.5, 20, 1.5, 1, 2), 'B2b': (135, -8, 21, 1.5, 1, 2), 'B3': (145, -8.5, 21, 1.5, 1.2, 2),
    'cross': (140, -9.5, 23.6, 1.5, 1.2, 2), 'L top': (129.5, -7, 11.9, 1.5, .8, 2), 'L sw': (128.4, -7, 1.3, 1.5, .8, 2), 'L se': (130.5, -7, 1.3, 1.5, .8, 2), 'R top': (150.5, -7, 11.9, 1.5, .8, 2), 'R sw': (149.4, -7, 1.3, 1.5, .8, 2), 'R se': (151.6, -7, 1.3, 1.5, .8, 2),
    'block top': (157, -13, 18, 1.5, 2, 1.5), 'block foot': (157, -13, -5.9, 1.5, 2, .2), 'arm sw top': (159, -20.8, 12.4, .7, .5, 1), 'arm sw foot': (159, -20.8, -5.9, .7, .5, .2), 'arm se top': (174, -20.8, 12.4, .7, .5, 1), 'arm se foot': (174, -20.8, -5.9, .7, .5, .2), 'oculus': (166.5, -20.8, 8.8, 1, .5, 2),
    'choir se top': (198.5, -1.8, 15.5, .7, .7, 2), 'choir se foot': (198.5, -1.8, -5.2, .7, .7, .4), 'choir ne top': (198.5, 15.4, 15.5, .7, .7, 2), 'block se top': (175.5, -13, 18, 1.5, 2, 1.5), 'block se foot': (175.5, -13, -5.7, 1.5, 2, .3)})
# photo: width, height, then the points in it (pixels)
SEEN = {
    '936': (1920, 1484, {**{f'W{10 - i}': (60 + x / 3, 670) for i, x in enumerate((245, 380, 511, 642, 773, 905, 1033, 1162, 1291, 1421, 1549))}, **{f'E{i}': (600 + x / 3, 669.3) for i, x in enumerate((555, 678, 800, 922, 1045, 1165, 1285, 1402, 1520, 1640, 1757))},
        'TWf': (92.7, 560.7), 'TWb': (107, 559.3), 'TEf': (1235, 569.3), 'SW foot': (1319.3, 786), 'SE foot': (1384.3, 786.7), 'SW top': (1319.3, 650), 'SE top': (1384.3, 650), 'PoL': (622.5, 625), 'PiL': (651.7, 625), 'PiR': (713.7, 625),
        'L top': (1466.3, 682.3), 'R top': (1586.3, 682.3), 'arm sw top': (1670, 688.3), 'arm se top': (1751, 688.3)}),
    '952': (1920, 960, {**{f'W{10 - i}': (x, 454) for i, x in enumerate((274.5, 386, 494.5, 602, 709, 816.5, 920, 1026, 1130, 1235.5, 1339))}, 'E0': (1844.2, 452.8), 'W3 foot': (1026, 733.4), 'PoL': (1450, 350), 'PiL': (1520.8, 350), 'PiR': (1670.5, 347), 'PoR': (1747.8, 347), 'door': (1592.2, 731.9), 'TWf foot': (155, 748)}),
    '682': (1920, 1344, {'PoL': (531, 78), 'PiL': (743, 75), 'PiR': (1198, 82), 'PoR': (1408, 90), 'W0': (238, 448), 'E0': (1688, 455), 'door': (972, 1250)}),
    '683': (1920, 1348, {'SW foot': (1393, 1257), 'SE foot': (1707, 1253), 'SW top': (1385, 662), 'SE top': (1698, 590), 'SW mid': (1395, 828), 'SE mid': (1700, 806), 'SW low': (1393, 1025), 'SE low': (1705, 1017), 'ball': (1575, 98), 'TEf': (1226, 483), 'TEb': (1329, 590),
        **{f'E{10 - i}': p for i, p in enumerate(((1081, 870), (978, 893), (887, 914), (806, 931), (739, 947), (675, 962), (620, 977), (570, 989), (525, 1002)))}}),
    '013': (1920, 1090, {'ball': (814, 94), 'SW top': (747.5, 418.5), 'SE top': (952, 475), 'SW foot': (747.5, 892.5), 'SE foot': (955, 891.5), 'SW low': (747.5, 721), 'SE low': (954, 736), 'SW mid': (745, 572.5), 'SE mid': (953.5, 605), 'B1f': (1088.5, 440), 'B1b': (1078.5, 422.5),
        'B2f': (1228.5, 482), 'B2b': (1221.5, 460), 'cross': (1274.5, 435), 'L top': (1146.5, 615), 'L sw': (1134.5, 777.5), 'L se': (1160, 777.5), 'R top': (1371.5, 644), 'R sw': (1361.5, 782.5), 'R se': (1381, 782.5), 'block top': (1457.5, 540), 'block foot': (1458, 865),
        'arm sw top': (1642.5, 609), 'arm sw foot': (1642.5, 882.5), 'arm se top': (1757.5, 635), 'arm se foot': (1749, 882.5), 'oculus': (1698.5, 681), 'E10': (250, 485), 'E9': (49.6, 457), 'TEf': (453, 179), 'TEf foot': (447, 894)}),
    '359': (1920, 1440, {'ball': (603, 125), 'cross': (1053, 227), 'B1f': (744, 362), 'B1b': (758, 340), 'B3': (1153, 265), 'TEf': (427, 335), 'L top': (853, 541), 'L sw': (825, 762), 'L se': (864, 762), 'R top': (1288, 490), 'R sw': (1258, 747), 'R se': (1316, 748),
        'arm sw top': (1427, 333), 'arm sw foot': (1424, 957), 'oculus': (1712, 440), 'block top': (1338, 268), 'block foot': (1335, 940)}),
    '598': (1920, 1280, {'L top': (938, 743), 'L sw': (915, 1145), 'L se': (980, 1138), 'R top': (1765, 483), 'R sw': (1822, 985), 'cross': (1221, 187), 'SE top': (513, 700), 'ball': (573, 262)}),
    '597': (1920, 1280, {'L top': (597, 622), 'L sw': (548, 1107), 'L se': (610, 1092), 'R top': (1525, 198), 'R sw': (1590, 862), 'R se': (1750, 805), 'ball': (347, 160)}),
    '171': (1920, 711, {'ball': (547, 70), 'oculus': (742, 328), 'arm sw top': (676, 285), 'arm sw foot': (676, 555), 'arm se top': (808, 255), 'arm se foot': (812, 540), 'block se top': (1010, 140), 'block se foot': (1010, 530), 'choir se top': (1408, 190), 'choir se foot': (1418, 512), 'choir ne top': (1605, 200)}),
    '172': (1920, 909, {'TWf': (840, 62), 'TWb': (657, 102), 'W10': (900, 404), 'W9': (956, 428), 'W8': (1003, 447), 'W7': (1044, 464), 'ball': (1465, 478), 'TWf foot': (825, 735)}),
    '635': (1920, 2764, {'TWf': (960, 250), 'TWb': (437, 690), 'W10': (1163, 1650), 'W9': (1282, 1820), 'W8': (1358, 1935), 'W7': (1415, 2022), 'W6': (1458, 2088), 'W5': (1493, 2140), 'ball': (1725, 2265), 'TWf foot': (932, 2702)}),
}
# u, v, z, heading from +u to +v, pitch, roll, focal length in pixels
START = {'936': (-16.6, -428, 42.3, 78, -5, 0, 2800), '952': (-16.6, -428, 42.3, 90, -5, 0, 6000), '682': (0, -60, -4, 90, 8, 0, 2200), '683': (130, -45, -4, 140, 10, 0, 1300), '013': (85, -75, -4, 50, 10, 0, 1000), '359': (172, -50, -4, 125, 8, 0, 1200), '598': (150, -30, -4, 105, 20, 0, 1200), '597': (150, -28, -4, 115, 20, 0, 1200),
    '171': (215, -65, -4, 135, 5, 0, 1300), '172': (-125, -45, -4, 45, 8, 0, 1300), '635': (-106, -16, -4, 45, 25, 0, 1700)}
NEAR = {'936': ((-16.6, -428, 42.3), (3, 3, 1)), '952': ((-16.6, -428, 42.3), (3, 3, 1)), **{k: ((START[k][0], START[k][1], -4.3), (40, 40, .5)) for k in ('682', '683', '013', '359', '598', '597', '171', '172', '635')}}
SHIFT = {'013': .3, '936': .3, '952': .3, '682': .3, '683': .1, '635': .4}   # how far the image centre may be off, in picture widths; the others .02
def axes(c):
    h, p, r = np.radians(c[3:6]); f = np.array([math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p)]); s = np.array([math.sin(h), -math.cos(h), 0]); d = np.cross(f, s)
    return s * math.cos(r) + d * math.sin(r), -s * math.sin(r) + d * math.cos(r), f                    # right, down, forward
def project(c, q):
    s, d, f = axes(c); e = np.asarray(q, float) - c[:3]; z = e @ f
    return np.stack([c[7] + c[6] * (e @ s) / z, c[8] + c[6] * (e @ d) / z], -1)
def ray(photo, x, y):
    k = np.array(json.loads((HERE / 'cams.json').read_text())[photo]['cam']); s, d, f = axes(k); return k[:3], s * (x - k[7]) / k[6] + d * (y - k[8]) / k[6] + f
def on(photo, x, y, axis, value):
    """Where the ray through a pixel meets the plane u, v or z = value."""
    k, r = ray(photo, x, y); i = 'uvz'.index(axis); return k + r * (value - k[i]) / r[i]
def cross(*seen):
    """Nearest point to the rays through (photo, x, y)... and how far it stays from each."""
    R = [ray(*q) for q in seen]; M = [np.eye(3) - np.outer(r, r) / (r @ r) for _, r in R]; q = np.linalg.solve(sum(M), sum(m @ k for m, (k, _) in zip(M, R))); return q, [float(np.linalg.norm(m @ (q - k))) for m, (k, _) in zip(M, R)]
def solve():
    from scipy.optimize import least_squares
    n, k = list(P), list(SEEN); A = np.array([P[q] for q in n]); m = np.array([(SEEN[q][0] / 2, SEEN[q][1] / 2) for q in k]); x0 = np.concatenate([np.ravel([(*START[q], *m[i]) for i, q in enumerate(k)]), A[:, :3].ravel()])
    ix = [[n.index(a) for a in SEEN[q][2]] for q in k]; px = [np.array(list(SEEN[q][2].values()), float) for q in k]
    def split(x): return x[:9 * len(k)].reshape(-1, 9), x[9 * len(k):].reshape(-1, 3)
    def off(x): c, q = split(x); return [project(a, q[i]) - y for a, i, y in zip(c, ix, px)]
    def cost(x):
        c, q = split(x); r = np.concatenate([(o / 4).ravel() for o in off(x)] + [((q - A[:, :3]) / A[:, 3:]).ravel()] + [(a[:3] - NEAR[j][0]) / NEAR[j][1] for j, a in zip(k, c)] + [(a[7:] - m[i]) / SEEN[j][0] / SHIFT.get(j, .02) for i, (j, a) in enumerate(zip(k, c))])
        return np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r * r) - 1))
    s = least_squares(cost, x0, x_scale='jac', max_nfev=600); c, q = split(s.x)
    for a, b, o in zip(k, c, off(s.x)): print(a, 'camera', *np.round(b, 2), '| error px median', round(float(np.median(np.hypot(*o.T))), 1), {j: tuple(int(t) for t in e) for j, e in zip(SEEN[a][2], o) if np.hypot(*e) > 8})
    for a, b in zip(n, q): print(f'{a:12}', *(f'{t:8.2f}' for t in b), '  moved', *(f'{t:6.2f}' for t in b - P[a][:3]))
    return {a: dict(w=SEEN[a][0], h=SEEN[a][1], cam=[round(float(t), 4) for t in b]) for a, b in zip(k, c)}
PORTAL = {'w': 1920, 'h': 1805, 'cam': [140.4, -39.7, -4.3, 90, 0, 0, 1834, 962, 1684]}       # photo 1542, straight on with upright lines corrected: placed by hand, not solved
if __name__ == '__main__': (HERE / 'cams.json').write_text(json.dumps({**solve(), '1542': PORTAL}, indent=1))
