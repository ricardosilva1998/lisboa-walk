# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of photos 275 (from the south-east) and 263 (from the north-east) together with the sizes of the memorial's body. Frame: x to the front (avenue), y north, z up from the top of the lowest slab, metres.
Scale: the octagon of the map (corner radius 6.31, w663347632); the laser (laser.py) has the head at 9.9 and the block top at about 5.8 over the grass, it missed the thin spear. uv run --with numpy --with scipy python parts/memorial/measure/fit.py -> cams.json"""
import sys; sys.path.insert(0, 'tools'); import guard
import json, pathlib, numpy as np
from scipy.optimize import least_squares
SIZE = {'275': (1280, 2056), '263': (1920, 2880)}
NAMES = ['bx', 'by', 'bz0', 'bz1', 'gx', 'gy', 'gz0', 'gz1', 'px', 'py', 'pz0', 'pz1', 'sx', 'sy', 'sz']; S0 = [1.3, 1.6, 4, 4.6, 1., 3., .8, 1.3, 2.3, 1., .8, 1.4, -.1, .5, 9]
c, s = 6.31 * np.cos(np.pi / 8), 6.31 * np.sin(np.pi / 8)
def pts(v):
    q = dict(zip(NAMES, v)); B = lambda i, j, k: (i * q['bx'], j * q['by'], q['bz%d' % k]); G = lambda i, j, k: (i * q['gx'], j * q['gy'], q['gz%d' % k]); P = lambda j, k: (q['px'], j * q['py'], q['pz%d' % k]); tip = (q['sx'], q['sy'], q['sz'])
    return {'275': [(B(-1, -1, 1), 310, 1003), (B(-1, -1, 0), 310, 1086), (B(1, -1, 1), 590, 958), (B(1, -1, 0), 590, 1049), (B(1, 1, 1), 831, 985), (B(1, 1, 0), 831, 1072), (G(1, -1, 1), 278, 1608), (G(1, -1, 0), 278, 1684), (G(-1, -1, 1), 107, 1613), (G(-1, -1, 0), 107, 1667),
                (P(-1, 1), 730, 1597), (P(-1, 0), 730, 1680), (P(1, 1), 945, 1609), (P(1, 0), 945, 1665), ((c, -s, 0), 905, 1835), (tip, 679, 106)],
            '263': [(B(1, -1, 1), 855, 1620), (B(1, -1, 0), 855, 1697), (B(1, 1, 1), 962, 1584), (B(1, 1, 0), 961, 1665), (B(-1, 1, 1), 1329, 1607), (B(-1, 1, 0), 1329, 1682), (G(-1, 1, 1), 1424, 2193), (G(-1, 1, 0), 1424, 2252),
                (P(-1, 1), 700, 2187), (P(-1, 0), 700, 2237), (P(1, 1), 794, 2187), (P(1, 0), 794, 2240), ((c, -s, 0), 163, 2387), ((c, s, 0), 350, 2437), (tip, 1130, 781)]}
def project(cam, X, size):
    C, az, el, roll, f = np.array(cam[:3]), *cam[3:6], cam[6] * 1000; F = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); R = np.array([np.sin(az), -np.cos(az), 0]); U = np.cross(R, F); d = np.atleast_2d(X) - C; x, y, z = d @ R, d @ U, d @ F
    u, v = f * x / z, -f * y / z; return np.column_stack([size[0] / 2 + u * np.cos(roll) - v * np.sin(roll), size[1] / 2 + u * np.sin(roll) + v * np.cos(roll)])
def split(p): return p[:15], {'275': p[15:22], '263': p[22:29]}
def res(p):
    v, cams = split(p); r = []
    for n, P in pts(v).items(): w = SIZE[n][0] / 1280; r.append((project(cams[n], [q[0] for q in P], SIZE[n]) - [q[1:] for q in P]).ravel() / w)
    return np.concatenate(r + [[(p[17] - 1.2) * 3, (p[24] - 1.2) * 3, p[20] * 100, p[27] * 100]])      # eye near a standing person, little roll
if __name__ == '__main__':
    best = None
    for d in (12, 18, 26):
        for a in (-55, -40): 
            for b in (30, 50):
                C = lambda t, f: [d * np.cos(np.radians(t)), d * np.sin(np.radians(t)), 1.2, np.radians(t + 180), .15, 0, f]; r = least_squares(res, S0 + C(a, d * .2) + C(b, d * .25), loss='soft_l1', f_scale=4, x_scale='jac', max_nfev=400)
                if best is None or r.cost < best.cost: best = r
    v, cams = split(best.x); print('cost', best.cost); print({k: round(float(x), 2) for k, x in zip(NAMES, v)})
    for n, P in pts(v).items(): print(n, 'camera', np.round(cams[n], 3)); print(np.round(project(cams[n], [q[0] for q in P], SIZE[n]) - [q[1:] for q in P]).astype(int).tolist())
    json.dump(dict(cams={k: list(map(float, x)) for k, x in cams.items()}, sizes=dict(zip(NAMES, map(float, v)))), open(pathlib.Path(__file__).with_name('cams.json'), 'w'), indent=1)
