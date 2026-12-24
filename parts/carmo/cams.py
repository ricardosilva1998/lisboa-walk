# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos, solved together with the points seen in them. Church frame: u from the front eastwards along the axis, v to the north, z as in the whole project.
uv run -q --with numpy --with scipy python parts/carmo/cams.py    prints the errors and writes cams.json
Anchors: laser scan (roofs, walls, arches) and the map outline, each with its own trust in metres; pixels count 4 px."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ANGLE, ORIGIN = math.radians(7.85), (-168.05, -153.0)
def world(u, v): return ORIGIN[0] + u * math.cos(ANGLE) - v * math.sin(ANGLE), ORIGIN[1] + u * math.sin(ANGLE) + v * math.cos(ANGLE)
def local(x, y): x, y = x - ORIGIN[0], y - ORIGIN[1]; return x * math.cos(ANGLE) + y * math.sin(ANGLE), -x * math.sin(ANGLE) + y * math.cos(ANGLE)

# point: u, v, z and how far each may be off
P = {
    'B1 cap': (72.5, -8.5, 46.8, 1.6, 1.6, .5), 'B2 cap': (76.1, -7.5, 46.8, 0.7, 0.7, .5), 'B3 cap': (78.1, -4.1, 46.8, 0.7, 0.7, .5), 'B4 cap': (78.1, -0.3, 46.8, 0.7, 0.7, .5),
    'B1 sill': (72.4, -9.0, 31, 2, 2, 9), 'B2 sill': (76.3, -7.9, 31, 0.6, 0.6, 9), 'B3 sill': (78.55, -4.3, 31, 0.6, 0.6, 9),
    'B2 mid': (76.3, -7.9, 40, 0.6, 0.6, 9), 'B3 mid': (78.55, -4.3, 40, 0.6, 0.6, 9), 'B2 low': (76.3, -7.9, 27, 0.6, 0.6, 9), 'B3 low': (78.55, -4.3, 27, 0.6, 0.6, 9),
    'C cap': (71.5, -12, 43, 2, 2, .6), 'C sill': (71.5, -12, 31, 2, 2, 9), 'D cap': (69.5, -19, 39.6, 2, 2, .6), 'D sill': (69.5, -19, 31, 2, 2, 9),
    'A1': (53.5, -20.9, 48.5, .6, .4, 1.5), 'A2': (53.6, -14.2, 51.5, .5, .4, .7), 'A3': (53.6, -7.6, 51.7, .5, .4, .7), 'A5': (53.8, 8.8, 51.2, .5, .4, .7),
    'S arch': (58.4, -11, 47.5, .4, .7, 2), 'N arch': (48.6, -2.6, 51.8, .4, .5, .7), 'oculus': (58.4, -2.6, 50.5, .4, .6, .8),
    '2N cap': (20.8, 2.2, 39, .4, .4, 9), '2N base': (20.8, 2.2, 29.7, .4, .4, 1.5),
    '2S cap': (20.8, -7.7, 39, .4, .4, 9), '2S base': (20.8, -7.7, 29.7, .4, .4, 1.5),
    '3N cap': (30.0, 2.2, 39, .4, .4, 9), '3N base': (30.0, 2.2, 29.7, .4, .4, 1.5),
    '3S cap': (30.0, -7.7, 39, .4, .4, 9), '3S base': (30.0, -7.7, 29.7, .4, .4, 1.5),
    '4N cap': (39.2, 2.2, 39, .4, .4, 9), '4N base': (39.2, 2.2, 29.7, .4, .4, 1.5),
    '4S cap': (39.2, -7.7, 39, .4, .4, 9), '4S base': (39.2, -7.7, 29.7, .4, .4, 1.5),
    '5N cap': (48.5, 2.2, 39, .4, .4, 9), '5N base': (48.5, 2.2, 29.7, .4, .4, 1.5),
    '5S cap': (48.5, -7.7, 39, .4, .4, 9), '5S base': (48.5, -7.7, 29.7, .4, .4, 1.5),
    '1S cap': (11.6, -7.7, 39, .4, .4, 9), '2S foot': (20.8, -7.7, 27.85, .9, .9, .15), '3S foot': (30, -7.7, 27.85, .9, .9, .15), '2N foot': (20.8, 2.2, 27.85, .9, .9, .15),
    'T west top': (48.3, -21, 46.4, .4, .3, .6), 'T east top': (58.6, -21, 46.2, .8, .3, .8), 'T west foot': (47.8, -21.2, 27.8, .5, .3, .4), 'side gable': (53.5, -21.2, 38, 1, .3, 9), 'fly top': (58.6, -33, 32, .4, .5, 1), 'fly foot': (58.6, -33, 27.1, .4, .5, .5),
    'S corner foot': (.6, -15.1, 30, .3, .3, .4), 'S corner top': (.8, -15, 42, .4, .4, 4), 'cornice N': (-.5, 2.9, 42, .3, .4, 5), 'cornice S': (-.5, -8.7, 42, .3, .4, 5), 'block N foot': (-.6, 2.9, 30.2, .3, .3, .3), 'block S foot': (-.6, -8.7, 30.1, .3, .3, .3),
    'gable S': (.8, -11.8, 46, .3, .6, 4), 'gable N': (.8, 6, 46, .3, .6, 4), 'portal top': (-.6, -2.9, 38, .3, .4, 5), 'portal cap N': (-.5, 1, 34, .5, 1, 4), 'portal cap S': (-.5, -6.8, 34, .5, 1, 4),
    'tower': (61.8, 16.1, 57.3, .5, .5, 1)}
# photo: width, height, then the points in it (pixels)
SEEN = {
    '104': (1920, 1280, {'B1 cap': (1110, 178), 'B2 cap': (1254, 148), 'B3 cap': (1406, 152), 'B4 cap': (1502, 187), 'B1 sill': (1098, 780), 'B2 sill': (1272, 780), 'B3 sill': (1442, 777), 'B2 mid': (1264, 402), 'B3 mid': (1430, 403),
                        'B2 low': (1274, 912), 'B3 low': (1446, 908), 'C cap': (948, 293), 'C sill': (958, 781), 'D cap': (686, 415), 'D sill': (676, 792), 'A1': (352, 150), 'A2': (572, 128), 'A3': (745, 173), 'oculus': (948, 160), 'tower': (1354, 100)}),
    '102': (1920, 1440, {'B1 cap': (1130, 347), 'B2 cap': (1293, 335), 'B3 cap': (1482, 337), 'B4 cap': (1633, 350), 'B1 sill': (1135, 1003), 'B2 sill': (1282, 1032), 'B3 sill': (1478, 1030), 'B2 mid': (1284, 627), 'B3 mid': (1492, 628),
                        'B2 low': (1278, 1170), 'B3 low': (1475, 1168), 'C cap': (972, 486), 'C sill': (957, 1010), 'D cap': (667, 648), 'D sill': (655, 1026), 'A1': (353, 242), 'A2': (605, 176), 'A3': (817, 196), 'S arch': (795, 260), 'N arch': (884, 220),
                        'oculus': (1052, 185), 'A5': (1250, 238), 'tower': (1595, 43)}),
    '110': (1920, 1280, {'B1 cap': (1212, 280), 'B2 cap': (1352, 270), 'B3 cap': (1492, 273), 'B4 cap': (1592, 284), 'B1 sill': (1207, 780), 'B2 sill': (1332, 806), 'B3 sill': (1480, 805), 'B2 mid': (1342, 505), 'B3 mid': (1506, 505),
                        'B2 low': (1330, 909), 'B3 low': (1470, 912), 'C cap': (1096, 388), 'C sill': (1070, 783), 'D cap': (865, 509), 'D sill': (853, 800), 'A1': (597, 190), 'A2': (782, 147), 'A3': (930, 170), 'S arch': (930, 217), 'N arch': (978, 193),
                        'oculus': (1104, 164), 'A5': (1228, 211), 'tower': (1499, 60)}),
    '269': (1920, 1280, {'2N cap': (600, 325), '3N cap': (745, 552), '4N cap': (820, 660), '5N cap': (866, 720), '2S cap': (1410, 318), '3S cap': (1277, 552), '4S cap': (1213, 657), '5S cap': (1169, 717), '2N base': (555, 1030), '3N base': (735, 995), '4N base': (818, 978),
                        '2S base': (1455, 1040), '3S base': (1290, 998), '4S base': (1218, 978), 'N arch': (1018, 325), 'oculus': (1020, 437), '2N foot': (548, 1240), '2S foot': (1457, 1245), '3S foot': (1293, 1137)}),
    '367': (1920, 1440, {'2N cap': (512, 215), '3N cap': (680, 452), '4N cap': (759, 555), '5N cap': (803, 613), '2S cap': (1375, 215), '3S cap': (1221, 452), '4S cap': (1151, 555), '5S cap': (1110, 613), '2N base': (510, 960), '3N base': (680, 905), '4N base': (758, 882),
                        '2S base': (1380, 955), '3S base': (1225, 905), '4S base': (1152, 882), 'N arch': (958, 170), 'oculus': (960, 303), '2S foot': (1380, 1160), '3S foot': (1222, 1033)}),
    '357': (1920, 1440, {'2S cap': (935, 430), '3S cap': (395, 572), '1S cap': (1840, 200), '2S base': (898, 1150), '3S base': (280, 1140), '2S foot': (890, 1395), '3S foot': (262, 1315)}),
    '478': (1920, 1280, {'T west top': (168, 155), 'T east top': (735, 280), 'T west foot': (118, 1195), 'A1': (480, 58), 'side gable': (482, 648), 'fly top': (1130, 850), 'fly foot': (1075, 1258)}),
    '470': (1920, 2880, {'T west top': (443, 451), 'T east top': (1619, 456), 'T west foot': (251, 2486), 'A1': (1041, 184), 'side gable': (1056, 1206)}),
    '210': (1280, 854, {'S corner foot': (1208, 768), 'S corner top': (1085, 200), 'cornice N': (385, 185), 'cornice S': (865, 188), 'block N foot': (318, 798), 'block S foot': (935, 796), 'gable S': (945, 60), 'gable N': (295, 48), 'portal top': (628, 345), 'portal cap N': (435, 598), 'portal cap S': (818, 598)}),
}
START = {'104': (103, -40, 36, 145, 0, 0, 1500), '102': (103, -40, 40, 145, -5, 0, 1500), '110': (103, -40, 40, 145, -5, 0, 1300),
    '269': (9, -2.6, 30.5, 0, 10, 0, 1150), '367': (4, -2.6, 32, 0, 6, 0, 1400), '357': (15, 1, 29.5, -65, 12, 0, 1400), '478': (38, -45, 31, 62, 12, 0, 1800), '470': (52, -42, 29, 85, 20, 0, 1900), '210': (-16, -3.5, 32, 0, 14, 0, 750)}   # u, v, z, heading from +u to +v, pitch, roll, focal length in pixels
NEAR = {'104': ((106, -37, 32.4), (6, 4, .7)), '102': ((105, -38, 41.6), (6, 5, .5)), '110': ((105, -38, 41.6), (6, 5, .5)), '470': ((52, -36, 28.8), (9, 9, .4)), '478': ((38, -46, 30.5), (8, 6, 1)), '357': ((15, 1, 29.5), (5, 3, .2)), '210': ((-15, -3, 31.9), (6, 4, .3))}   # on the lift: its iron bridge level and its top deck
def axes(c):
    h, p, r = np.radians(c[3:6]); f = np.array([math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p)]); s = np.array([math.sin(h), -math.cos(h), 0]); d = np.cross(f, s)
    return s * math.cos(r) + d * math.sin(r), -s * math.sin(r) + d * math.cos(r), f                    # right, down, forward
def project(c, w, h, q):
    s, d, f = axes(c); e = np.asarray(q, float) - c[:3]; z = e @ f
    return np.stack([w / 2 + c[6] * (e @ s) / z, h / 2 + c[6] * (e @ d) / z], -1)
def on(photo, x, y, axis, value):
    """Where the ray through a pixel meets the plane u, v or z = value; axis may also be a direction in plan (degrees from +u), value then its distance from the frame's origin."""
    c = json.loads((HERE / 'cams.json').read_text())[photo]; k = np.array(c['cam']); s, d, f = axes(k); r = s * (x - c['w'] / 2) / k[6] + d * (y - c['h'] / 2) / k[6] + f
    n = np.eye(3)['uvz'.index(axis)] if isinstance(axis, str) else np.array([math.cos(math.radians(axis)), math.sin(math.radians(axis)), 0])
    return k[:3] + r * (value - n @ k[:3]) / (n @ r)
def cross(*seen):
    """Nearest point to the rays through (photo, x, y)... and how far it stays from each."""
    C = json.loads((HERE / 'cams.json').read_text()); K, D = [], []
    for photo, x, y in seen: c = C[photo]; k = np.array(c['cam']); s, d, f = axes(k); r = s * (x - c['w'] / 2) / k[6] + d * (y - c['h'] / 2) / k[6] + f; K.append(k[:3]); D.append(r / np.linalg.norm(r))
    M = [np.eye(3) - np.outer(d, d) for d in D]; q = np.linalg.solve(sum(M), sum(m @ k for m, k in zip(M, K))); return q, [float(np.linalg.norm(m @ (q - k))) for m, k in zip(M, K)]
def solve(verbose=True):
    from scipy.optimize import least_squares
    n, k = list(P), list(SEEN); A = np.array([P[q] for q in n]); x0 = np.concatenate([np.ravel([START[q] for q in k]), A[:, :3].ravel()])
    def split(x): return x[:7 * len(k)].reshape(-1, 7), x[7 * len(k):].reshape(-1, 3)
    def off(x):
        C, Q = split(x); return [project(c, *SEEN[q][:2], Q[[n.index(a) for a in SEEN[q][2]]]) - np.array(list(SEEN[q][2].values())) for q, c in zip(k, C)]
    def cost(x): r = np.concatenate([(o / 4).ravel() for o in off(x)] + [((split(x)[1] - A[:, :3]) / A[:, 3:]).ravel()] + [(c[:3] - NEAR[q][0]) / NEAR[q][1] for q, c in zip(k, split(x)[0]) if q in NEAR]); return np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r * r) - 1)) * 1.0
    s = least_squares(cost, x0, x_scale='jac', max_nfev=400); C, Q = split(s.x)
    if verbose:
        for q, c, o in zip(k, C, off(s.x)): print(q, 'camera', np.round(c, 2), 'error px median', round(float(np.median(np.hypot(*o.T))), 1), {a: tuple(int(t) for t in e) for a, e in zip(SEEN[q][2], o) if np.hypot(*e) > 8})
        for a, q in zip(n, Q): print(f'{a:8}', np.round(q, 2), 'moved', np.round(q - P[a][:3], 2))
    return {q: dict(w=SEEN[q][0], h=SEEN[q][1], cam=[round(float(t), 4) for t in c]) for q, c in zip(k, C)}, dict(zip(n, Q))
# two photos taken in Rossio (reference/refs/298.jpg, 123.jpg): solved afterwards on the finished measures, they check the sight line over the roofs
FIX = {'B2': (76.1, -7.9, 46.5), 'B3': (78.3, -4.4, 46.5), 'B4': (78.3, -.4, 46.5), 'B5': (75.95, 2.9, 46.5), 'ocu': (58.6, -2.6, 52.), 'tower': (62.05, 15.65, 57.5), 'eave SE': (65.1, 13.8, 54.6), 'eave NW': (59., 17.5, 54.6), 'B6': (72.1, 4.1, 46.5), 'N cap': (71.3, 7.55, 43.2)}
ROSSIO = {'298': (1920, 1440, {'B2': (209, 351), 'B3': (220, 347), 'B4': (265, 342), 'B5': (321, 346), 'ocu': (388, 345), 'tower': (581, 234), 'eave SE': (539.5, 263), 'eave NW': (620.5, 282), 'N cap': (423, 408)}),
    '123': (1920, 1111, {'B3': (910, 440), 'B4': (940, 433), 'B5': (975, 431), 'B6': (1009, 435), 'ocu': (1049, 414), 'tower': (1169, 317), 'eave SE': (1135, 347), 'eave NW': (1204, 350), 'N cap': (1053.6, 466)})}
def rossio():
    from scipy.optimize import least_squares
    res = {}
    for n, (w, h, pts) in ROSSIO.items():
        X, Y = np.array([FIX[k] for k in pts]), np.array(list(pts.values())); best = None
        for x, y in ((0, -60), (0, -20), (20, -40), (10, 10), (-20, 30)):
            u, v = local(x, y); r = least_squares(lambda c: np.r_[((project(c, w, h, X) - Y) / 3).ravel(), c[2] - 2.2, c[5] / 2], [u, v, 2.5, math.degrees(math.atan2(-v, 68 - u)), 15, 0, 1.6 * w], x_scale=[10, 10, 1, 5, 5, 2, 300], loss='soft_l1', max_nfev=300); best = r if best is None or r.cost < best.cost else best
        c = best.x; e = project(c, w, h, X) - Y; print(n, 'camera', np.round(c, 2), 'world', np.round(world(*c[:2]), 1), 'error px median', round(float(np.median(np.hypot(*e.T))), 1), {k: tuple(int(t) for t in q) for k, q in zip(pts, e) if np.hypot(*q) > 8}); res[n] = dict(w=w, h=h, cam=[round(float(t), 4) for t in c])
    return res
if __name__ == '__main__':
    c, _ = solve(); (HERE / 'cams.json').write_text(json.dumps({**c, **rossio()}, indent=1))
