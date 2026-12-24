# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Solves the cameras of the west group's photos 859, 856 and 862 (reference/refs/avenida) from the edges of its two pedestal blocks and the walls of parts/avenida/marques.py.
uv run -q --with numpy --with scipy python parts/pombal/measure/fit_west.py  -> cams_west.json, prints the errors in pixels. Frame: axis of the column 0, 0; x east, y north; z = 0 at the pedestal top (true 49.95)."""
import json, pathlib, numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).parent; SIZE = {859: (1280, 736), 856: (1280, 1222), 862: (1280, 1707)}
L = -.12      # joint under the top slab of the blocks, a crisp line in all three
NW, SW, IN, END, FAR = (-5.89, 3.31, L), (-5.89, -3.31, L), ('a', -3.31, L), ('a', 'b', L), ('c', 'b', L)      # front block, inner corner, rear block; its ends a, b, c are solved too
NAMES, FIRST, TRUST = ('a', 'b', 'c'), (-4.26, -5.11, -1.90), (.15, .4, .4)
# (point, pixel, trust in pixels)
PT = {859: [(NW, (120, 601), 3), (SW, (905, 588), 3), (IN, (977, 597), 4), (END, (1234, 597), 3), ((-3.47, -2.43, 4.09), (966, 36), 60)],
      856: [(SW, (74, 1158), 3), (IN, (478, 1151), 3), (END, (683, 1096), 3), (FAR, (1193, 1096), 4), ((-5.89, -3.31, -.40), (76, None), 3)],
      862: [(SW, (497, 1316), 3), (END, (1029, 1506), 4), ((-5.89, -1.6, L), (None, 1303), 6), ((-5.89, -3.31, -.35), (496, None), 3), ((0, -5.2, 9.45), (795, 255), 15), ((.87, -5.97, 4.49), (805, 850), 30)]}
# the same place of a figure in two or three photos
TIE = [{859: (968, 372), 856: (277, 682), 862: (545, 918)}, {859: (1088, 236), 856: (404, 364), 862: (775, 718)}, {859: (847, 309), 856: (77, 584), 862: (330, 702)}, {859: (683, 559), 856: (0, 1122)}, {859: (949, 416), 856: (371, 763), 862: (445, 1070)}, {859: (1259, 242), 856: (780, 331), 862: (975, 882)}, {859: (1221, 296), 856: (741, 464)}, {859: (1053, 394), 856: (584, 699), 862: (588, 1090)},
       {859: (1205, 407), 856: (857, 699), 862: (795, 1200)}, {859: (1079, 562), 856: (636, 1060), 862: (612, 1425)}, {859: (1215, 537), 856: (927, 972)}, {859: (1177, 139), 856: (951, 111)}, {859: (1186, 188), 856: (983, 240)}, {859: (1085, 460), 856: (619, 846), 862: (665, 1215)}]
START = {859: ((-17, -6, 40), (-25, -10, 25)), 856: ((-13, -13, 50), (-20, -18, 50)), 862: ((-13, -1, -20), (-11, 1, -30))}
def axes(c): y, p, r = c[3:6]; fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw); return rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r), fw
def pix(c, n, P): rt, up, fw = axes(c); W, H = SIZE[n]; f = np.exp(c[6]) * W; d = np.array(P, float) - c[:3]; z = d @ fw; return np.column_stack([W / 2 + f * (d @ rt) / z, H / 2 - f * (d @ up) / z])
def err(v):
    w = dict(zip(NAMES, v[:3])); e = list((v[:3] - FIRST) / TRUST)
    for k, n in enumerate(PT):
        c = v[3 + 7 * k:10 + 7 * k]; P, q, t = zip(*PT[n]); g = pix(c, n, [[w.get(i, i) for i in p] for p in P]); e += [d for a, b, s in zip(g, q, t) for i in (0, 1) if b[i] is not None for d in [(a[i] - b[i]) / s]] + [(c[2] + 3.15) / .25, c[5] / .03, (c[6] - .6) / 1.]
    for t in TIE:      # distance of the rays from their nearest common point, 1 = 5 cm
        A, B = 0, 0; R = []
        for n, q in t.items():
            c = v[3 + 7 * list(PT).index(n):][:7]; rt, up, fw = axes(c); W, H = SIZE[n]; d = fw + (rt * (q[0] - W / 2) - up * (q[1] - H / 2)) / (np.exp(c[6]) * W); d = d / np.linalg.norm(d); M = np.eye(3) - np.outer(d, d); A = A + M; B = B + M @ c[:3]; R.append((M, c[:3]))
        X = np.linalg.solve(A, B); e += [x for M, o in R for x in M @ (X - o) / .05]
    return np.array(e)
best = None
for i in range(2):
    for j in range(2):
        for f in (.2, 1.):
            v = [*FIRST]; [v.extend([*START[n][(i, j, (i + j) % 2)[k]][:2], -3.1, np.radians(START[n][(i, j, (i + j) % 2)[k]][2]), .25, 0, f]) for k, n in enumerate(PT)]
            r = least_squares(err, v, x_scale=[.2, .3, .3] + [5, 5, .3, .2, .2, .05, .3] * 3, loss='soft_l1', max_nfev=2000); best = r if best is None or r.cost < best.cost else best
v = best.x; print('cost', best.cost.round(1), 'rear block x, south end, east end', v[:3].round(2)); w = dict(zip(NAMES, v[:3])); out = {}
for k, n in enumerate(PT):
    c = v[3 + 7 * k:10 + 7 * k]; out[n] = [round(float(t), 6) for t in (*c, 0, 0)]; print(n, 'eye', c[:3].round(2), 'yaw pitch roll', np.degrees(c[3:6]).round(1), 'f', np.exp(c[6]).round(2), (pix(c, n, [[w.get(i, i) for i in p] for p, _, _ in PT[n]]) - np.array([[np.nan if x is None else x for x in q] for _, q, _ in PT[n]])).round(0).tolist())
(HERE / 'cams_west.json').write_text(json.dumps(out))
