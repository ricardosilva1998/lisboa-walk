# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bays, columns and heights of the museum's fronts, from the city's outline, the laser scan and four photos whose cameras are solved together -> data/measures.json
uv run -q --with numpy --with scipy python parts/museu_militar/measure.py      (cache/scan.npz: surface on a .5 m grid)
Fronts: south t from the west corner to the station corner, east t from the station corner northwards; o metres out; z true height. Pixels are read by eye in the 1280 px photos (+- 2 px)."""
import json, pathlib
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).resolve().parent
F = dict(S=((1193.73, -534.25), (1269.53, -484.99)), E=((1269.53, -484.99), (1231.04, -422.35)))
def world(f, t, o, z): a, b = map(np.array, F[f]); d = (b - a) / np.hypot(*(b - a)); return np.array([a[0] + d[0] * t + d[1] * o, a[1] + d[1] * t - d[0] * o, z])
c64, c63, c234 = (lambda x, y: (x / 2, y / 2 + 540)), (lambda x, y: (x / 2 + 250, y / 2 + 700)), (lambda x, y: (x / 2, y / 2 + 60))
OBS = []      # photo, front, t, o, z, pixel; t, o, z: number, or name of an unknown
def ob(p, f, t, o, z, xy, c=lambda x, y: (x, y)): OBS.append((p, f, t, o, z, c(*xy)))
for k, xy in {4: (68, 204), 5: (231, 210), 6: (417, 218), 7: (566, 225), 17: (1758, 260), 18: (1882, 263), 19: (1955, 265), 20: (2040, 266), 21: (2110, 268), 22: (2171, 269)}.items(): ob('64', 'S', f's{k}', 0, 'up', xy, c64)
for k, xy in {1: (1026, 267), 2: (1111, 278), 3: (1180, 285), 4: (1255, 292), 5: (1314, 300), 6: (1378, 307)}.items(): ob('63', 'S', f's{k}', 0, 'up', xy, c63)
for k, x in enumerate((695, 846, 983, 1112, 1240, 1363, 1475, 1579, 1685)): ob('64', 'S', f'c{k}', 'oc', 'cap', (x, (178, 186, 191, 196, 201, 206, 210, 213, 217)[k]), c64)
for k, x, y in ((0, 1550, 292), (3, 1678, 309), (4, 1717, 315), (8, 1845, 333)): ob('63', 'S', f'c{k}', 'oc', 'cap', (x, y), c63)
for k, x, y in ((0, 135, 140), (1, 522, 290), (2, 768, 380), (3, 945, 447), (4, 1082, 493), (5, 1190, 533), (6, 1272, 563), (7, 1338, 588), (8, 1396, 608)): ob('234', 'S', f'c{k}', 'oc', 'cap', (x, y), c234)
for k, x, y in ((1, 540, 1230), (2, 783, 1160), (3, 960, 1108), (8, 1402, 982)): ob('234', 'S', f'c{k}', 'oc', -6.5, (x, y), c234)
ob('64', 'S', 90.4, 0, 'par', (2210, 183), c64); ob('63', 'S', 0, 0, 'par', (960, 150), c63); ob('63', 'S', 0, 0, -6.6, (958, 522), c63); ob('64', 'S', 90.4, 0, 'cor', (2210, 213), c64); ob('63', 'S', 0, 0, 'cor', (965, 190), c63)
ob('64', 'S', 'c1', 'oc', -6.55, (843, 510), c64); ob('64', 'S', 'c2', 'oc', -6.55, (980, 503), c64)
for k, x in ((5, 226), (6, 409)): ob('64', 'S', f's{k}', 0, 'mid', (x, (257, 262)[k - 5]), c64); ob('64', 'S', f's{k}', 0, 'slab', (x, (367, 370)[k - 5]), c64); ob('64', 'S', f's{k}', 0, 'low', (x - 5, (409, 411)[k - 5]), c64); ob('64', 'S', f's{k}', 0, 'foot', (x - 5, (476, 476)[k - 5]), c64)
for k, x in ((1, 1025), (2, 1110)): ob('63', 'S', f's{k}', 0, 'mid', (x, (308, 316)[k - 1]), c63); ob('63', 'S', f's{k}', 0, 'low', (x, (438, 440)[k - 1]), c63); ob('63', 'S', f's{k}', 0, 'foot', (x, (495, 493)[k - 1]), c63)
for k, x in ((1, 913), (2, 1095), (3, 1271), (-1, 307), (-2, 130)): n = f'e{k}'; [ob('394', 'E', n, 0, z, (x, y)) for z, y in (('up', 597), ('mid', 660), ('low', 869))]; ob('394', 'E', n, 0, 'slabo', (x, 804))
for x, t in ((305, 21.4), (912, 32.4)): ob('394', 'E', t, 1.9, 'pcor', (x, 350))
for x, y in ((30, 418), (1230, 414)): OBS.append(('394', 'E', ('free', x), 0, 'par', (None, y)))
for x, y in ((30, 480), (1230, 474)): OBS.append(('394', 'E', ('free', x), 0, 'cor', (None, y)))
START = dict(up=.6, mid=-.7, slab=-3.5, slabo=-3.5, low=-4.6, foot=-6., par=4., cor=2.8, cap=2.2, oc=3.2, pcor=5.4, **{f's{k}': 3.3 + 3.75 * (k - 1) for k in range(1, 8)}, **{f's{k}': 87.5 - 3.6 * (22 - k) for k in range(17, 23)}, **{f'c{k}': 28.5 + 4.7 * k for k in range(9)}, **{f'e{k}': 26.9 + (5.8 + 3.5 * (abs(k) - 1)) * (1 if k > 0 else -1) for k in (-2, -1, 1, 2, 3)})
CAM = {'64': ((1255, -580, -4.8), (1238, -504, 0), 1000), '63': ((1150, -600, -4.8), (1215, -520, 2), 1000), '234': ((1212, -533, -3.8), (1262, -490, 0), 700), '394': ((1282, -448, -4.7), (1256.5, -463, -1), 1100)}
SIZE = {'64': (1280, 960), '63': (1280, 1066), '234': (1280, 960), '394': (1280, 960)}
names = sorted({n for q in OBS for n in q[2:5] if isinstance(n, str)}); cams = list(CAM); x0 = [START[n] for n in names]
for c in cams: p, q, f = CAM[c]; d = np.subtract(q, p); x0 += [*p, np.arctan2(d[1], d[0]), np.arctan2(d[2], np.hypot(*d[:2])), 0, f / 1000]
SPAN = np.array([1.] * len(names) + [10, 10, 1, .1, .1, .02, .3] * len(cams))
def shoot(v, c, X):
    p = v[len(names) + 7 * cams.index(c):][:7]; a, b, r, f = p[3:]; fw = np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)]); rt = np.array([np.sin(a), -np.cos(a), 0]); up = np.cross(rt, fw); rt, up = np.cos(r) * rt + np.sin(r) * up, np.cos(r) * up - np.sin(r) * rt
    d = X - p[:3]; w, h = SIZE[c]; k = f * 1000 / (d @ fw); return np.array([w / 2 + k * (d @ rt), h / 2 - k * (d @ up)])
def res(v, full=False):
    g = dict(zip(names, v)); val = lambda n: g[n] if isinstance(n, str) else n; out = []
    for c, f, t, o, z, (px, py) in OBS:
        if isinstance(t, tuple):      # a level line met at picture column px: two points of it, height compared there
            a, b = (shoot(v, c, world(f, q, 0, val(z))) for q in (12., 42.)); e = [0, a[1] + (b[1] - a[1]) * (t[1] - a[0]) / (b[0] - a[0]) - py]
        else: e = shoot(v, c, world(f, val(t), val(o), val(z))) - (px, py)
        out.append(e)
    if full: return g, np.array(out)
    pri = [(g['par'] - 4.) / .1, (g['oc'] - 3.2) / .4, (g['slab'] - g['slabo']) / .1] + [(g[f'c{k}'] - (g['c0'] + g['c8']) * .5 - (k - 4) * (g['c8'] - g['c0']) / 8) / .15 for k in range(9)] + [(v[len(names) + 7 * i + 2] - CAM[c][0][2]) / .5 for i, c in enumerate(cams)] + [v[len(names) + 7 * i + 5] / .02 for i in range(len(cams))]
    return np.r_[np.ravel(out) / 2, pri]
if __name__ == '__main__':
    d = np.load(HERE / 'cache/scan.npz'); s, X0, Y0, st = d['s'], float(d['x0']), float(d['y0']), float(d['st'])
    def surf(f, t, o): p = world(f, t, o, 0); return s[int((p[1] - Y0) / st + .5), int((p[0] - X0) / st + .5)]
    roofed = [t for t in np.arange(20, 75, .5) if np.median([surf('S', t, o) for o in np.arange(1, 3.4, .5)]) > 3]; print('laser: porch roof t', roofed[0], roofed[-1])
    print('laser: porch depth', [round(max(o for o in np.arange(0, 5, .25) if surf('S', t, o) > 3), 2) for t in (38, 41, 44, 47, 52, 56, 60)])
    r = least_squares(res, x0, x_scale=SPAN, loss='soft_l1', max_nfev=3000); g, e = res(r.x, True)
    for n in names: print(n, round(g[n], 2), end='  ')
    print()
    for i, c in enumerate(cams): p = r.x[len(names) + 7 * i:][:7]; q = np.array([b for a, b in zip(OBS, e) if a[0] == c]); print(c, 'camera', p.round(3).tolist(), 'mean', np.abs(q).mean().round(1), 'worst', np.abs(q).max().round(1), 'px')
    (HERE / 'data/measures.json').write_text(json.dumps(dict(values={k: round(float(v), 2) for k, v in g.items()}, cameras={c: [round(float(q), 5) for q in r.x[len(names) + 7 * i:][:7]] for i, c in enumerate(cams)}), indent=1))
