# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos of the Sé, solved together with the points seen in them. Church frame of place.py (u east, v north), z as everywhere.
uv run -q --with numpy --with scipy python parts/alfama/se_cams.py            solves, prints the errors, writes se_cams.json
Straightened photos (974, 1010) have a free picture centre (lesson: never trust the middle of a straightened photo)."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'carmo')); from cams import axes      # noqa: E402
F, W = -.40, .98                                                      # u of the buttress fronts and of the tower walls
# point: u, v, z and how far each may be off; laser: gaps of the battlements 49.12, foot of the caps 49.6, tips 49.87, platform 48.1
P = {
    'NO_L_t': (F, 14.94, 49.6, .05, .1, .08), 'NO_R_t': (F, 13.2, 49.6, .05, .1, .08), 'NI_L_t': (F, 7.96, 49.6, .05, .1, .08), 'NI_R_t': (F, 6.47, 49.6, .05, .1, .08),
    'SI_L_t': (F, -2.05, 49.6, .05, .2, .08), 'SI_R_t': (F, -3.64, 49.6, .05, .1, .08), 'SO_L_t': (F, -8.86, 49.6, .05, .1, .08), 'SO_R_t': (F, -10.61, 49.6, .05, .1, .08),
    'NO_L_p': (F, 14.94, 17.7, .05, .1, 2), 'NI_L_p': (F, 7.96, 17.7, .05, .1, 2), 'SI_L_p': (F, -2.14, 17.7, .05, .1, 2), 'SI_R_p': (F, -3.64, 17.7, .05, .1, 2), 'SO_L_p': (F, -8.86, 17.7, .05, .1, 2), 'SO_R_p': (F, -10.61, 17.7, .05, .1, 2),
    'NI_L_f': (F, 7.96, 15.12, .1, .12, .06), 'SI_L_f': (F, -2.14, 15.12, .1, .12, .06),
    'N par L': (W, 13.2, 49.12, .05, .1, .08), 'N par R': (W, 7.96, 49.12, .05, .1, .08), 'S par L': (W, -3.64, 49.12, .05, .1, .08), 'S par R': (W, -8.86, 49.12, .05, .1, .08),
    'rose': (2.4, 2.17, 30, 2, .15, 4), 'arch L': (W, 6.1, 31, .05, .3, 4), 'arch R': (W, -1.8, 31, .05, .3, 4), 'arch T': (W, 2.2, 35, .05, .3, 4), 'frame L': (2.3, 5.5, 30.8, 2, .5, 4), 'frame R': (2.3, -1.1, 30.8, 2, .5, 4), 'ledge L': (.8, 6.4, 27, .1, .3, 3), 'clock': (W, -6.2, 35, .1, .5, 4), 'N sill L': (.8, 13, 38, .15, 1, 4), 'N sill R': (.8, 8, 38, .15, 1, 4), 'S sill L': (.8, -3.7, 38, .15, 1, 4), 'S sill R': (.8, -8.7, 38, .15, 1, 4),
    'N twin L': (W, 11, 28, .1, 2, 4), 'N twin R': (W, 9.5, 28, .1, 2, 4), 'S twin L': (W, -5, 28, .1, 2, 4), 'S twin R': (W, -7, 28, .1, 2, 4), 'str NO': (F - .15, 15.1, 36, .1, .2, 4), 'str NI': (F - .15, 8.1, 36, .1, .2, 4),
    'NN_E_t': (2.72, 16.44, 49.6, .1, .1, .1), 'NN_W_t': (.97, 16.44, 49.6, .1, .1, .1), 'NE_E_t': (9.84, 16.44, 49.6, .1, .1, .1), 'NE_W_t': (6.97, 16.44, 49.6, .1, .1, .1), 'str NE': (9.9, 16.55, 36.5, .1, .1, .3), 'str NNE': (2.75, 16.55, 36.5, .1, .1, .3), 'str NNW': (.9, 16.55, 36.5, .1, .1, .3),
    'K W': (8.47, 21.17, 28, .1, .1, 3), 'K E': (18.13, 21.3, 28, .1, .1, 3), 'K S': (8.47, 16.44, 28, .1, .1, 3), 'K rose': (8.47, 18.8, 25, .1, 1, 4), 'E par L': (9.85, 14.5, 49.12, .3, .4, .1), 'E NE_t': (9.85, 16.44, 49.6, .1, .1, .1), 'E par R': (9.85, 6.46, 49.4, .1, .1, .2),
    'N back': (9.85, 6.46, 42, .1, .1, 4), 'S back': (8.35, -.52, 42, .1, .1, 4)}
q = lambda x, y, s: lambda d: {k: (x + a / s, y + b / s) for k, (a, b) in d.items()}
SEEN = {
    '974': (1920, 2235, {'NO_L_t': (105, 136), 'NO_R_t': (221, 137), 'NI_L_t': (569, 133), 'NI_R_t': (660, 133), 'SI_L_t': (1213, 173), 'SI_R_t': (1309, 171), 'SO_L_t': (1657, 188), 'SO_R_t': (1772, 190),
                        'NO_L_p': (78, 1928), 'NI_L_p': (557, 1928), 'SI_L_p': (1245, 1929), 'SI_R_p': (1345, 1929), 'SO_L_p': (1701, 1935), 'SO_R_p': (1831, 1935), 'NI_L_f': (556, 2110), 'SI_L_f': (1245, 2112),
                        'N par L': (257, 259), 'N par R': (569, 259), 'S par L': (1311, 281), 'S par R': (1634, 289), 'rose': (946, 1284), 'arch L': (702, 1220), 'arch R': (1201, 1220), 'arch T': (946, 1003), 'frame L': (746, 1284), 'frame R': (1148, 1284), 'ledge L': (668, 1462), 'clock': (1481, 914), 'N sill L': (263, 803), 'N sill R': (555, 803), 'S sill L': (1322, 789), 'S sill R': (1633, 789),
                        'N twin L': (368, 1371), 'N twin R': (465, 1371), 'S twin L': (1432, 1377), 'S twin R': (1538, 1377), 'str NO': (83, 862), 'str NI': (555, 857), 'N back': (737, 780), 'S back': (1095, 700)}),
    '983': (1920, 2560, q(380, 380, 1.15)({'NO_L_t': (107, 48), 'NI_L_t': (418, 48), 'NI_R_t': (482, 46), 'SI_R_t': (917, 53), 'SO_L_t': (1153, 55), 'SO_R_t': (1231, 57), 'N par R': (416, 104), 'S par L': (920, 105), 'S par R': (1143, 104),
                        'rose': (683, 852), 'clock': (1063, 567), 'N sill L': (188, 503), 'N sill R': (403, 500), 'S sill L': (948, 466), 'S sill R': (1165, 465), 'N twin L': (248, 942), 'N twin R': (322, 942), 'S twin L': (1042, 931), 'S twin R': (1118, 930),
                        'str NO': (66, 562), 'str NI': (400, 557), 'NI_L_f': (365, 1587)}) | {'NI_L_p': (709, 1618), 'SI_L_p': (1176, 1620), 'arch L': (813, 1099), 'arch R': (1136, 1093), 'arch T': (978, 943), 'frame L': (842, 1121), 'frame R': (1103, 1121), 'ledge L': (791, 1261)}),
    '1010': (1280, 1418, q(100, 100, 1.25)({'NO_L_t': (86, 46), 'NI_L_t': (408, 40), 'NI_R_t': (473, 39), 'SI_R_t': (935, 62), 'SO_L_t': (1180, 63), 'SO_R_t': (1260, 65), 'N par L': (196, 122), 'N par R': (404, 120), 'S par L': (937, 131), 'S par R': (1172, 130),
                        'rose': (677, 921), 'clock': (1053, 625), 'N sill L': (194, 550), 'N sill R': (393, 547), 'S sill L': (945, 518), 'S sill R': (1158, 516), 'N twin L': (265, 998), 'N twin R': (332, 998), 'S twin L': (1015, 992), 'S twin R': (1089, 992),
                        'str NO': (65, 602), 'str NI': (400, 590), 'N back': (553, 560)}) | {'NO_L_p': (147.7, 1248), 'NI_L_p': (415, 1248), 'SI_R_p': (848, 1248), 'SO_L_p': (1052, 1249), 'SO_R_p': (1128, 1249)}),
    '989': (1920, 1280, q(400, 60, 1)({'NI_L_t': (303, 508), 'rose': (568, 1055), 'clock': (800, 535), 'S sill L': (690, 523), 'S twin L': (847, 948), 'S twin R': (932, 896)}) | {'arch L': (750, 1173), 'rose': (967, 1116), 'frame L': (838, 1155)}),
    '1522': (1920, 1920, q(200, 200, 1.1)({'NN_E_t': (918, 110), 'NN_W_t': (1003, 84), 'NO_R_t': (1120, 112), 'NI_L_t': (1212, 247), 'NI_R_t': (1264, 272), 'NE_E_t': (670, 257), 'NE_W_t': (768, 219), 'str NE': (658, 756), 'str NNE': (930, 652), 'str NNW': (1017, 623), 'K W': (507, 1022), 'K E': (208, 1107), 'K S': (700, 1060), 'K rose': (603, 1228), 'SO_L_t': (1478, 550), 'SO_R_t': (1524, 568)})),
    '842': (1920, 2877, q(0, 200, .8)({'E par R': (622, 135), 'E NE_t': (1114, 132), 'E par L': (1064, 148), 'NO_L_t': (1172, 184), 'K E': (1163, 820)})),
}
EYE = {'1522': 17.3, '842': 25.2}; FREE = {'974', '1010'}                                               # picture centre free in height and sideways
START = {'974': (-50, 2, 15.4, 0, 2, 0, 3300, 0, 900, 1), '983': (-45, 8, 15.4, 0, 18, 0, 1900, 0, 0, 1), '1010': (-45, 5, 15.4, 0, 2, 0, 2000, 0, 500, 1), '989': (-16, -12, 15.4, 45, 45, 0, 1500, 0, 0, 1), '1522': (-12, 45, 17, -55, 25, 0, 1700, 0, 0, 1), '842': (110, 33, 25, 191, 10, 0, 6200, 0, 0, 1)}   # u, v, z, heading, pitch, roll, focal px, centre dx, dy, height stretch
def project(c, w, h, p):
    s, d, f = axes(c); e = np.asarray(p, float) - c[:3]; z = e @ f
    return np.stack([w / 2 + c[7] + c[6] * (e @ s) / z, h / 2 + c[8] + c[9] * c[6] * (e @ d) / z], -1)
def load(photo): c = json.loads((HERE / 'se_cams.json').read_text())[photo]; return c, np.array(c['cam'])
def on(photo, x, y, axis, value):
    """Where the ray through a pixel meets the plane u, v or z = value."""
    c, k = load(photo); s, d, f = axes(k); r = s * (x - c['w'] / 2 - k[7]) / k[6] + d * (y - c['h'] / 2 - k[8]) / k[6] / k[9] + f; i = 'uvz'.index(axis); return k[:3] + r * (value - k[i]) / r[i]
def solve():
    from scipy.optimize import least_squares
    n, k = list(P), list(SEEN); A = np.array([P[a] for a in n]); x0 = np.r_[np.ravel([START[a] for a in k]), A[:, :3].ravel()]; split = lambda x: (x[:10 * len(k)].reshape(-1, 10), x[10 * len(k):].reshape(-1, 3))
    off = lambda x: [project(c, *SEEN[a][:2], split(x)[1][[n.index(b) for b in SEEN[a][2]]]) - np.array(list(SEEN[a][2].values())) for a, c in zip(k, split(x)[0])]
    def cost(x):
        C, Q = split(x); r = np.concatenate([(o / 3).ravel() for o in off(x)] + [((Q - A[:, :3]) / A[:, 3:]).ravel()]); g = np.concatenate([[(c[2] - EYE.get(a, 15.4)) / (.25 if a not in EYE else .5), c[5] / .5, c[7] / (150 if a in FREE else .5), (c[8] - START[a][8]) / (900 if a in FREE else .5), (c[9] - 1) / (.05 if a in FREE else .001)] for a, c in zip(k, C)])
        return np.r_[np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r * r) - 1)), g]
    s = least_squares(cost, x0, x_scale='jac', max_nfev=600); C, Q = split(s.x)
    for a, c, o in zip(k, C, off(s.x)): print(a, 'camera', np.round(c, 2), 'error px median', round(float(np.median(np.hypot(*o.T))), 1), {b: tuple(int(t) for t in e) for b, e in zip(SEEN[a][2], o) if np.hypot(*e) > 7})
    for a, p in zip(n, Q): print(f'{a:8}', np.round(p, 2), 'moved', np.round(p - P[a][:3], 2))
    return {a: dict(w=SEEN[a][0], h=SEEN[a][1], cam=[round(float(t), 4) for t in c]) for a, c in zip(k, C)}
if __name__ == '__main__': (HERE / 'se_cams.json').write_text(json.dumps(solve(), indent=1))
