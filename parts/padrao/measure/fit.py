# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Solves four photo cameras and the monument's main corners together.   uv run -q --with numpy --with scipy python parts/padrao/measure/fit.py
Own frame: u to the right seen from the river towards the square (east), v north along the axis, z of the project. East and west halves are taken as mirror images.
Scale: laser top 41.5 and pavement -6.4. Pixels are in the SIZE given here (photos scaled to that width). Writes cams.json, points.json."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).parent
SIZE = {33: (1608, 2296), 19: (1449, 2576), 1: (1801, 2044), 14: (1568, 2349)}
START = {33: (-70, -12, -4.7), 19: (0, 85, -4.7), 1: (45, -22, -4.7), 14: (-45, -160, -5)}      # first guess of the camera places
# point name -> (sign of u, pixel) per photo; the name ends in what it is
OBS = {
 33: {'towN': (-1, 263, 257), 'towS': (-1, 1027, 258), 'towSfoot': (-1, 1023, 908), 'shUtn': (-1, 613, 571), 'shUts': (-1, 819, 571), 'shUbs': (-1, 819, 791), 'shLtn': (-1, 447, 655), 'shLbn': (-1, 450, 872), 'shLbs': (-1, 652, 872),
      's3n': (-1, 676, 810), 's2n': (-1, 512, 891), 's1n': (-1, 259, 972), 's1lip': (-1, 262, 1094), 's1foot': (-1, 115, 2082), 'bowT': (-1, 1535, 1671), 'ridgeT': (0, 1554, 1725), 'bowB': (-1, 1175, 2210), 'plSt': (-1, 635, 2083), 'plSb': (-1, 635, 2207)},
 19: {'towN': (1, 659, 209), 'towN-': (-1, 771, 209), 's1n': (1, 552, 1060), 's1n-': (-1, 876, 1060), 's1lip': (1, 542, 1200), 's1lip-': (-1, 883, 1200), 's1foot': (1, 423, 2341), 's1foot-': (-1, 997, 2343),
      'plNt': (1, 233, 2342), 'plNt-': (-1, 1192, 2344), 'plNb': (1, 233, 2478), 'plNb-': (-1, 1192, 2485)},
 1: {'towS': (1, 667, 198), 'towN': (1, 1322, 260), 's1n': (1, 1340, 812), 's1lip': (1, 1340, 913), 's2n': (1, 1117, 744), 's3n': (1, 972, 671), 'shUts': (1, 848, 465), 'shUtn': (1, 1027, 480), 'shUbs': (1, 848, 662), 'shLtn': (1, 1168, 567), 'shLbn': (1, 1166, 748), 'shLbs': (1, 990, 735),
     'bowT': (1, 165, 1391), 'ridgeT': (0, 152, 1437), 'bowB': (1, 510, 1893), 'plSt': (1, 1035, 1768), 'plSb': (1, 1035, 1888), 'plNt': (1, 1720, 1775), 'plNb': (1, 1720, 1883), 's1foot': (1, 1490, 1770)},
 14: {'towS': (-1, 836, 192), 'towS-': (1, 910, 198), 'towN': (-1, 674, 359), 'towSfoot': (-1, 836, 708), 's1n': (-1, 602, 880), 's1lip': (-1, 598, 968), 'bowT': (-1, 960, 1306), 'bowT-': (1, 1085, 1311), 'ridgeT': (0, 1022, 1370), 'bowB': (-1, 690, 1823), 'ridgeB': (0, 938, 1850), 'bowB-': (1, 1118, 1822),
      'plSt': (-1, 518, 1713), 'plSb': (-1, 505, 1812), 'plNt': (-1, 365, 1724), 'plNb': (-1, 365, 1806), 'shUts': (-1, 787, 487)}}
P0 = dict(towN=(2.3, 9.5, 41.5), towS=(2.3, -9.8, 41.5), towSfoot=(2.3, -9.8, 24), shUtn=(3, 0, 33), shUts=(3, -5, 33), shUbs=(3, -5, 28), shLtn=(3, 5, 31), shLbn=(3, 5, 26), shLbs=(3, 0, 26), s3n=(4.5, -1, 27), s2n=(5, 3, 25), s1n=(6, 9.6, 23), s1lip=(6, 9.6, 20),
 s1foot=(10.5, 13, -4), bowT=(2, -24, 7), ridgeT=(0, -25, 6), bowB=(6, -15, -6.4), ridgeB=(0, -19, -6.4), plSt=(10, 0, -4), plSb=(10, 0, -6.4), plNt=(17, 19, -4), plNb=(17, 19, -6.4))
N = list(P0)

def axes(y, p, r):
    fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw); return rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r), fw
def project(c, P, wh):
    rt, up, fw = axes(*c[3:6]); d = np.atleast_2d(P) - c[:3]; z = d @ fw; f = np.exp(c[6]) * wh[0]; return np.column_stack([wh[0] / 2 + c[7] * wh[0] + f * (d @ rt) / z, wh[1] / 2 + c[8] * wh[0] - f * (d @ up) / z])

def main():
    ks = list(OBS); cams = []
    for k in ks: c = np.array(START[k], float); t = np.array([0, 0 if k != 1 else -4, 14]) - c; cams.append([*c, np.arctan2(t[1], t[0]), .05, 0, np.log(np.linalg.norm(t) / 50 * SIZE[k][1] / SIZE[k][0]), 0, .1])
    x0 = np.r_[np.ravel(cams), np.ravel([P0[n] for n in N])]
    def parts(x): return x[:9 * len(ks)].reshape(-1, 9), dict(zip(N, x[9 * len(ks):].reshape(-1, 3)))
    def errs(x):
        C, P = parts(x); out = {}
        for c, k in zip(C, ks):
            for n, (s, a, b) in OBS[k].items(): out[k, n] = project(c, P[n.rstrip('-')] * [s, 1, 1], SIZE[k])[0] - [a, b]
        return out
    def res(x):
        C, P = parts(x); e = np.array(list(errs(x).values())) / 4; e = e / np.sqrt(1 + (np.linalg.norm(e, axis=1, keepdims=True) / 3) ** 2) ** .5
        g = [(P[n][2] - z) / .15 for n, z in (('towN', 41.5), ('towS', 41.5), ('plNb', -6.35), ('plSb', -6.4), ('bowB', -6.55))]
        same = [P['plNt'][2] - P['plSt'][2], P['shUtn'][2] - P['shUts'][2], P['towS'][1] - P['towSfoot'][1], P['towS'][0] - P['towN'][0], P['towS'][0] - P['towSfoot'][0], P['shLbn'][2] - P['shLbs'][2], P['shUtn'][0] - P['shUts'][0], P['shUts'][0] - P['shUbs'][0], P['shLtn'][0] - P['shLbn'][0], P['shLbn'][0] - P['shLbs'][0], P['plNt'][0] - P['plNb'][0], P['plNt'][1] - P['plNb'][1], P['plSt'][0] - P['plSb'][0], P['plSt'][1] - P['plSb'][1], P['plSt'][0] - P['plNt'][0]]
        return np.r_[e.ravel(), g, np.array(same) / .1, C[:, 5] / .01, C[:, 7] / .03, C[:, 4] / .1, (C[:, 2] + 4.7) / np.array([.4, .4, .4, 1.5]), (P['towN'][1] + P['towS'][1]) / .01]
    r = least_squares(res, x0, x_scale='jac', max_nfev=600); C, P = parts(r.x); E = errs(r.x)
    for k, c in zip(ks, C): e = np.array([v for (a, _), v in E.items() if a == k]); print(k, 'camera', c[:3].round(1), 'yaw pitch roll', np.degrees(c[3:6]).round(1), 'f/w', np.exp(c[6]).round(2), 'pp', c[7:].round(3), 'rms px', np.sqrt((e ** 2).sum(1).mean()).round(1))
    print('worst', [(k, n, v.round(0).tolist()) for (k, n), v in sorted(E.items(), key=lambda t: -np.hypot(*t[1]))[:12]])
    for n in N: print(f'{n:9s}', P[n].round(2))
    (HERE / 'cams.json').write_text(json.dumps({k: c.round(6).tolist() for k, c in zip(ks, C)})); (HERE / 'points.json').write_text(json.dumps({n: p.round(3).tolist() for n, p in P.items()}, indent=0))

if __name__ == '__main__': main()
