# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos, solved together with the points seen in them. Frame: scan.py (u along the river front, v towards the city, z as in the whole project).
uv run -q --with numpy --with scipy python parts/maat/cams.py    prints errors and points, writes cams.json. Same method as parts/carmo/cams.py."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
S, G = 14.3, -6.3                 # south wall of the tall hall, ground
P = {}                            # point: u, v, z and how far each may be off (metres)
def pt(n, u, v, z, su=.4, sv=.4, sz=9): P[n] = (u, v, z, su, sv, sz)
for i, u in enumerate((-46, -42, -35, -30, -25, -20, -14), 1): pt(f'Hs{i}', u, S, -1, 3, .05); pt(f'Ha{i}', u, S, 14, 3, .05)
for n, z, s in (('foot', G, .1), ('plinth', -2.5, 9), ('low', 16, 9), ('high', 18, 9)): pt('H ' + n, -49.6, S, z, .4, .05, s)
pt('H cornice', -50, 13.9, 21.5, .5, .2)
for i, v in enumerate((18, 23, 28, 33), 1): pt(f'Hw{i}', -49.6, v, 14, .05, 3)
pt('tower SW', -11.5, 13.9, 27.4, 1.5, .4, .4); pt('tower SE', -5, 13.9, 27.4, 1, .4, .4)
for i, u in enumerate((-44, -34, -24, -14), 1): pt(f'chim{i}', u, 28, 34, 5, 4)
# low hall: south front, three times three windows
pt('L SE top', 31.5, -15.5, 11.5, .5, .4, 1.5); pt('L SW top', -1.8, -15.5, 11.5, .5, .4, 1.5); pt('L SE band', 31.3, -15.3, 7, .5, .3); pt('L SE ledge', 31.3, -15.6, 0, .6, .6)
for i, u in enumerate((11, 14, 17, 23, 25.5, 28), 4): pt(f'La{i}', u, -15.2, 6, 3, .1)
# turbine hall: south gable
for i, u in enumerate((40.5, 44, 47.5), 1): pt(f'Ta{i}', u, -9.8, 6, 2, .1); pt(f'Ts{i}', u, -9.8, -2, 2, .1)
pt('T turret W', 37, -10.2, 9, .7, .3); pt('T turret E', 51.3, -10.2, 9, .7, .3); pt('T block', 44, -10.2, 12, .5, .3)
pt('E SW top', 57.2, -12.2, 6.6, .5, .4, .4); pt('E SE top', 69.8, -12.2, 6.6, .5, .4, .4); pt('E pier top', 63.3, -12.3, 6.9, .5, .3, 1)
# turbine hall: north gable and what stands beside it
for i, u in enumerate((47.5, 44, 40.5), 1): pt(f'Na{i}', u, 36.3, 6, 2, .1); pt(f'Ns{i}', u, 36.3, -2, 2, .1)
pt('N turret E', 51.3, 36.6, 9, .7, .3); pt('N turret W', 37, 36.6, 9, .7, .3); pt('N block', 44, 36.6, 12, .5, .3); pt('L NE eave', 31.5, 38.8, 8, 1, .6); pt('N plinth E', 52, 36.4, -2.5, .6, .4); pt('N foot E', 52, 36.4, G, .6, .4, .15)
pt('tower NE', -5, 24, 27.4, 1.2, 1.5, .4)
SEEN = {
 '214': (1920, 1280, {'H foot': (8, 1222), 'H plinth': (52, 1082), 'H low': (176, 493), 'H high': (198, 404), 'H cornice': (212, 298), 'tower SW': (1378, 5), 'tower SE': (1636, -2),
   **{f'Hs{i}': p for i, p in enumerate(((203, 1017), (363, 1020), (614, 1023), (803, 1025), (1000, 1025), (1213, 1022), (1424, 1018)), 1)}, **{f'Ha{i}': p for i, p in enumerate(((296, 537), (436, 527), (663, 505), (830, 490), (1009, 478), (1194, 462), (1384, 450)), 1)}}),
 '201': (1920, 1280, {'H foot': (580, 1205), 'H plinth': (597, 1012), 'H low': (660, 241), 'H high': (676, 130), 'H cornice': (690, 3),
   **{f'Hs{i}': p for i, p in enumerate(((683, 948), (767, 972), (858, 998), (908, 1010), (949, 1020), (985, 1030)), 1)}, **{f'Ha{i}': p for i, p in enumerate(((713, 385), (785, 463), (868, 550), (917, 600), (956, 640), (990, 676)), 1)},
   'Hw1': (515, 333), 'Hw2': (350, 357), 'Hw3': (206, 382), 'Hw4': (63, 405)}),
 '012': (1920, 1021, {'H cornice': (556, 550), 'tower SW': (822, 535), 'tower SE': (893, 533), 'chim1': (601, 464), 'chim2': (690, 476), 'chim3': (757, 485), 'chim4': (822, 493),
   **{f'Ha{i}': p for i, p in enumerate(((605, 623), (643, 625), (697, 630), (734, 633), (767, 637), (802, 640), (835, 643)), 1)}, 'L SW top': (1070, 640), 'L SE top': (1260, 656), 'Ta1': (1306, 703), 'Ta2': (1323, 691), 'Ta3': (1341, 704), 'T turret W': (1271, 668), 'T turret E': (1358, 680), 'T block': (1322, 658), 'E SW top': (1367, 710), 'E SE top': (1452, 712)}),
 '218': (1920, 1280, {'L SE top': (1290, 483), 'L SE band': (1302, 590), 'L SE ledge': (1318, 872), **{f'La{i}': p for i, p in enumerate(((729, 457), (825, 487), (912, 515), (1064, 563), (1131, 585), (1193, 604)), 4)},
   'Ta1': (1415, 718), 'Ta2': (1461, 690), 'Ta3': (1517, 747), 'Ts1': (1436, 940), 'Ts2': (1489, 945), 'Ts3': (1538, 952), 'T turret W': (1336, 584), 'T turret E': (1540, 660), 'T block': (1441, 565), 'E SW top': (1582, 780), 'E pier top': (1717, 782), 'E SE top': (1767, 803)}),
 '156': (1920, 1440, {'Na1': (868, 663), 'Na2': (960, 618), 'Na3': (1043, 673), 'Ns1': (870, 897), 'Ns2': (962, 890), 'Ns3': (1046, 884), 'N turret E': (776, 530), 'N turret W': (1113, 570), 'N block': (958, 477), 'N plinth E': (735, 945), 'N foot E': (668, 1100), 'tower NE': (1525, 370), 'chim4': (1602, 283), 'chim3': (1683, 313), 'chim2': (1756, 340), 'chim1': (1835, 368)}),
}
START = {'214': (-27, -25, -4.6, 90, 25, 0, 1464), '201': (-75, -20, -4.6, 45, 18, 0, 1464), '012': (-160, -220, -7, 55, 3, 0, 2066), '218': (0, -40, -4.6, 45, 15, 0, 1464), '156': (72, 78, 1, -125, 2, 0, 1300)}
NEAR = {k: ((*START[k][:2], z), (60, 60, s)) for k, z, s in (('214', -4.6, .3), ('201', -4.6, .3), ('218', -4.8, .3), ('012', -7.5, 1.5), ('156', 1, 2))}
LENS = {'214': 1464, '201': 1464, '218': 1464, '012': 2066}                  # focal length in pixels, from lens.py
LEVEL = [[f'Hs{i}' for i in range(1, 8)], [f'Ha{i}' for i in range(1, 8)], ['Hw1', 'Hw2', 'Hw3', 'Hw4', 'Ha1'], [f'La{i}' for i in range(4, 10)], ['Ta1', 'Ta3', 'Na1', 'Na3'], ['Ts1', 'Ts2', 'Ts3', 'Ns1', 'Ns2', 'Ns3'], ['chim1', 'chim2', 'chim3', 'chim4'], ['T turret W', 'T turret E', 'N turret E', 'N turret W'], ['T block', 'N block'], ['Ta2', 'Na2']]     # same height within 4 cm
def axes(c):
    h, p, r = np.radians(c[3:6]); f = np.array([math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p)]); s = np.array([math.sin(h), -math.cos(h), 0]); d = np.cross(f, s)
    return s * math.cos(r) + d * math.sin(r), -s * math.sin(r) + d * math.cos(r), f                    # right, down, forward
def project(c, w, h, q):
    s, d, f = axes(c); e = np.asarray(q, float) - c[:3]; z = np.maximum(e @ f, .1)
    return np.stack([w / 2 + c[6] * (e @ s) / z, h / 2 + c[6] * (e @ d) / z], -1)
def ray(photo, x, y):
    c = json.loads((HERE / 'cams.json').read_text())[photo]; k = np.array(c['cam']); s, d, f = axes(k); return k[:3], s * (x - c['w'] / 2) / k[6] + d * (y - c['h'] / 2) / k[6] + f
def on(photo, x, y, axis, value):
    """Where the ray through a pixel meets the plane u, v or z = value."""
    o, r = ray(photo, x, y); i = 'uvz'.index(axis); return o + r * (value - o[i]) / r[i]
def cross(*seen):
    """Nearest point to the rays through (photo, x, y)... and how far it stays from each."""
    R = [ray(*s) for s in seen]; M = [np.eye(3) - np.outer(d, d) / (d @ d) for _, d in R]; q = np.linalg.solve(sum(M), sum(m @ o for m, (o, _) in zip(M, R))); return q, [float(np.linalg.norm(m @ (q - o))) for m, (o, _) in zip(M, R)]
def solve(verbose=True):
    from scipy.optimize import least_squares
    n, k = list(P), list(SEEN); A = np.array([P[q] for q in n], float); x0 = np.concatenate([np.ravel([START[q] for q in k]), A[:, :3].ravel()]); idx = {q: [n.index(a) for a in SEEN[q][2]] for q in k}; lev = [[n.index(a) for a in g] for g in LEVEL]
    def split(x): return x[:7 * len(k)].reshape(-1, 7), x[7 * len(k):].reshape(-1, 3)
    def off(x): C, Q = split(x); return [project(c, *SEEN[q][:2], Q[idx[q]]) - np.array(list(SEEN[q][2].values())) for q, c in zip(k, C)]
    def cost(x):
        C, Q = split(x); r = np.concatenate([(o / 3).ravel() for o in off(x)] + [((Q - A[:, :3]) / A[:, 3:]).ravel()] + [(Q[g, 2] - Q[g, 2].mean()) / .04 for g in lev] + [(c[:3] - NEAR[q][0]) / NEAR[q][1] for q, c in zip(k, C)] + [C[:, 5] / 2] + [[(c[6] / LENS[q] - 1) / .01 for q, c in zip(k, C) if q in LENS]])
        return np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r * r) - 1))
    s = least_squares(cost, x0, x_scale='jac', max_nfev=600); C, Q = split(s.x)
    if verbose:
        for q, c, o in zip(k, C, off(s.x)): print(q, 'camera', np.round(c, 2), 'px median', round(float(np.median(np.hypot(*o.T))), 1), {a: tuple(int(t) for t in e) for a, e in zip(SEEN[q][2], o) if np.hypot(*e) > 8})
        for a, q in zip(n, Q): print(f'{a:11}', np.round(q, 2), 'moved', np.round(q - P[a][:3], 2))
    return {q: dict(w=SEEN[q][0], h=SEEN[q][1], cam=[round(float(t), 4) for t in c]) for q, c in zip(k, C)}
def keep(new): f = HERE / 'cams.json'; f.write_text(json.dumps((json.loads(f.read_text()) if f.exists() else {}) | new, indent=1))
if __name__ == '__main__': keep(solve())
