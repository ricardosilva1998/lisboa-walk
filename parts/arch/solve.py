# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos and the heights of the arch, solved together from hand-picked points.
uv run -q --with numpy --with scipy python parts/arch/solve.py      prints heights, errors and writes cams.json
Local frame: u east, v north, z up from the pavement; origin in the middle of the passage. +-u mirrored, so every point counts on both sides."""
import json, pathlib, numpy as np

OUT = pathlib.Path(__file__).parent / 'cams.json'
Z0 = dict(g=0, p=2.45, n=12.3, c=16.2, a=21.5, uc=28.8, pa=31.3, s=18.8)      # ground, podium top, column neck, capital top, main cornice, attic pedestal cap, upper cornice, parapet, arch spring
# plan of each point: (u, v) start and how far it may move (0 = the map is trusted)
P = {'pod_o': (8.55, -9.15, .12), 'pod_i': (5.1, -9.15, .12), 'cs_': (8.0, -8.1, .4), 'ci_': (6.1, -8.1, .4), 'c1_': (10.4, -6.3, .5), 'sod': (10.2, -7.0, .3),
     'corS_o': (9.6, -10.1, .6), 'corS_i': (4.4, -10.1, .6), 'corS_1': (12.0, -8.2, .7), 'corR_S': (3.3, -7.9, .6), 'corR_N': (3.3, 7.9, .6), 'corR_Sn': (3.3, -2.8, .6), 'corR_Ns': (3.3, 2.8, .6), 'corN_i': (4.2, 8.3, .6),
     'capS_o': (8.9, -9.5, .6), 'capS_i': (5.3, -9.5, .6), 'capN_o': (8.9, 8.0, .5), 'capN_i': (5.3, 8.0, .5),
     'ucS_o': (9.4, -9.0, .7), 'ucS_i': (4.8, -9.0, .7), 'ucS_e': (11.3, -5.5, 1.2), 'paS_o': (8.5, -8.0, .7), 'paS_i': (5.3, -8.0, .7), 'paS_e': (9.2, -7.6, .7),
     'ucN_o': (9.4, 8.3, .7), 'ucN_i': (4.8, 8.3, .7), 'ucN_e': (10.9, 8.0, .7), 'paN_o': (8.5, 7.4, .6), 'paN_i': (5.3, 7.4, .6), 'paN_e': (10.1, 7.2, .5),
     'opS': (4.38, -7.1, .05), 'opN': (4.35, 6.95, .05)}
S488 = [('pod_o', 'p', 1, 1217, 1331), ('pod_i', 'p', 1, 1084, 1332), ('pod_i', 'g', 1, 1084, 1409), ('sod', 'p', 1, 1273, 1331), ('cs_', 'n', -1, 649, 1001), ('ci_', 'n', -1, 704.6, 1001), ('c1_', 'n', -1, 567.9, 1014.6),
        ('corS_o', 'c', -1, 590, 865.4), ('corS_i', 'c', -1, 754.6, 862.7), ('corS_1', 'c', -1, 509.2, 885.8), ('corR_S', 'c', -1, 785.4, 879.2), ('corR_Ns', 'c', -1, 797.7, 948), ('corR_N', 'c', -1, 801.5, 972), ('corR_Sn', 'c', -1, 790, 915),
        ('capS_o', 'a', -1, 616, 760), ('capS_i', 'a', -1, 732.5, 760), ('capS_i', 'a', 1, 1082.5, 760), ('capS_o', 'a', 1, 1198.5, 761),
        ('ucS_i', 'uc', -1, 753.5, 436.5), ('ucS_i', 'uc', 1, 1056.5, 438.5), ('ucS_o', 'uc', -1, 604, 435), ('ucS_e', 'uc', -1, 525, 471), ('ucS_e', 'uc', 1, 1286.5, 476.5),
        ('paS_o', 'pa', -1, 631.5, 376.5), ('paS_i', 'pa', -1, 730, 377), ('paS_i', 'pa', 1, 1082.5, 381), ('paS_o', 'pa', 1, 1181.5, 381), ('paS_e', 'pa', -1, 606, 380), ('paS_e', 'pa', 1, 1205.5, 386)]
S418 = [('pod_o', 'p', -1, 259, 2362), ('pod_i', 'p', -1, 542, 2362), ('pod_i', 'g', -1, 547, 2544), ('pod_o', 'p', 1, 1583, 2368), ('pod_i', 'g', 1, 1321, 2551), ('sod', 'p', 1, 1758, 2373), ('sod', 'p', -1, 139, 2366),
        ('cs_', 'n', -1, 400, 1641), ('ci_', 'n', -1, 518.8, 1641), ('c1_', 'n', -1, 253, 1691), ('ci_', 'n', 1, 1356, 1638.7), ('cs_', 'n', 1, 1477.7, 1638.7), ('c1_', 'n', 1, 1644.3, 1678),
        ('corS_o', 'c', -1, 286, 1373.8), ('corS_i', 'c', -1, 618.8, 1372.5), ('corS_1', 'c', -1, 142.5, 1428.8), ('corR_S', 'c', -1, 690.6, 1410), ('corR_Ns', 'c', -1, 761, 1586), ('corR_N', 'c', -1, 775, 1633),
        ('ucS_o', 'uc', -1, 382.5, 610), ('ucS_i', 'uc', -1, 649.6, 605), ('ucS_i', 'uc', 1, 1230.6, 594), ('ucS_o', 'uc', 1, 1518, 589.5), ('ucS_e', 'uc', -1, 231, 695), ('ucS_e', 'uc', 1, 1675.7, 671),
        ('paS_o', 'pa', -1, 433, 517), ('paS_i', 'pa', -1, 607.5, 517), ('paS_i', 'pa', 1, 1277.6, 503), ('paS_o', 'pa', 1, 1455.6, 503), ('capS_o', 'a', -1, 357, 1181), ('capS_i', 'a', -1, 598, 1181), ('capS_i', 'a', 1, 1283.5, 1169), ('capS_o', 'a', 1, 1518, 1164.5)]
N1402 = [('corN_i', 'c', 1, 671, 1179), ('corR_N', 'c', 1, 723, 1181), ('corR_Sn', 'c', 1, 758, 1328), ('corR_S', 'c', 1, 770.6, 1381), ('corR_Ns', 'c', 1, 739.4, 1256), ('capN_o', 'a', 1, 392.5, 972.5), ('capN_i', 'a', 1, 634, 973.7), ('capN_i', 'a', -1, 1311, 982), ('capN_o', 'a', -1, 1551.6, 981.7),
         ('ucN_o', 'uc', 1, 364, 314), ('ucN_i', 'uc', 1, 667, 315.6), ('ucN_e', 'uc', 1, 272, 320.6), ('ucN_i', 'uc', -1, 1280, 320.5), ('ucN_o', 'uc', -1, 1577, 322.8), ('ucN_e', 'uc', -1, 1673, 329.5),
         ('paN_o', 'pa', 1, 427, 211), ('paN_i', 'pa', 1, 620.6, 210), ('paN_e', 'pa', 1, 333, 217.5), ('paN_i', 'pa', -1, 1324.5, 211.5), ('paN_o', 'pa', -1, 1516, 215), ('paN_e', 'pa', -1, 1612.7, 222.6), ('corR_N', 'c', -1, 1218.7, 1188.7)]
N1439 = [('corN_i', 'c', 1, 459, 1256), ('corR_N', 'c', 1, 534.5, 1273), ('corR_Sn', 'c', 1, 698, 1730), ('corR_S', 'c', 1, 741, 1859), ('corR_Ns', 'c', 1, 604.5, 1523), ('ucN_o', 'uc', 1, 267, 514), ('ucN_i', 'uc', 1, 589, 520), ('ucN_i', 'uc', -1, 1261, 492), ('ucN_e', 'uc', 1, 174, 547), ('ucN_e', 'uc', -1, 1699.6, 487),
         ('capN_o', 'a', 1, 149, 1080), ('capN_i', 'a', 1, 465, 1071), ('capN_i', 'a', -1, 1353, 1053), ('capN_o', 'a', -1, 1681, 1047)]
S407 = [('ucS_i', 'uc', -1, 598, 605), ('ucS_i', 'uc', 1, 1322, 605), ('ucS_o', 'uc', -1, 241, 605), ('ucS_o', 'uc', 1, 1680, 605), ('ucS_e', 'uc', -1, 64, 702), ('ucS_e', 'uc', 1, 1856, 700),
        ('paS_o', 'pa', -1, 319, 508), ('paS_i', 'pa', -1, 549, 508), ('paS_i', 'pa', 1, 1377, 508), ('paS_o', 'pa', 1, 1602, 508), ('paS_e', 'pa', -1, 258, 517), ('paS_e', 'pa', 1, 1663, 517)]
S480 = [('corS_o', 'c', -1, 765, 684), ('corS_i', 'c', -1, 883.5, 683.5), ('corR_S', 'c', -1, 901.5, 694), ('corR_S', 'c', 1, 1081.5, 694), ('corS_1', 'c', 1, 1265.5, 698), ('capS_o', 'a', -1, 782.5, 609.5), ('capS_i', 'a', -1, 865, 609.5), ('capS_i', 'a', 1, 1106.5, 613.5), ('capS_o', 'a', 1, 1194, 613),
        ('ci_', 'n', -1, 843, 786), ('cs_', 'n', -1, 801.5, 786), ('c1_', 'n', -1, 734, 790), ('ci_', 'n', 1, 1143, 775), ('cs_', 'n', 1, 1182, 775), ('c1_', 'n', 1, 1228, 788)]
#        picks, size, start (u, v, eye, heading 0 = north, pitch, roll, focal px, shift y)
PH = {'488': (S488, (1920, 1509), [0, -45, 1.7, 0, 0, 0, 1550, 300], 1), '418': (S418, (1920, 2772), [0, -32, 1.7, 0, .3, 0, 1900, 0], 0),
      '407': (S407, (1920, 1200), [0, -60, 1.7, 0, .4, 0, 4500, 0], 0),
      '480': (S480, (1920, 1280), [-7.8, -62, 1.66, .12, .295, -.036, 1357, 0], 0),
      '1402': (N1402, (1920, 2400), [0, 50, 1.7, np.pi, .2, 0, 2600, 0], 0), '1439': (N1439, (1920, 2880), [0, 30, 1.7, np.pi, .5, 0, 1900, 0], 0)}
def proj(c, X, wh):
    u, v, e, h, p, r, f, sy = c; d = np.atleast_2d(X) - (u, v, e); fw = np.array([np.sin(h) * np.cos(p), np.cos(h) * np.cos(p), np.sin(p)]); rt = np.array([np.cos(h), -np.sin(h), 0]); up = np.cross(rt, fw)
    a, b, w = d @ rt, d @ up, d @ fw; x, y = f * a / w, -f * b / w; return np.c_[wh[0] / 2 + x * np.cos(r) - y * np.sin(r), wh[1] / 2 + sy + x * np.sin(r) + y * np.cos(r)]
if __name__ == "__main__":
    from scipy.optimize import least_squares
    zk, pk, ck = list(Z0), list(P), list(PH); free = [k for k in zk if k not in ('g', 's')]
    x0 = np.r_[[Z0[k] for k in free], np.zeros(2 * len(pk)), np.concatenate([PH[k][2] for k in ck])]
    def un(x):
        z = dict(Z0); z.update(zip(free, x)); o = len(free); d = x[o:o + 2 * len(pk)].reshape(-1, 2); c = x[o + 2 * len(pk):].reshape(-1, 8); return z, {k: np.array(P[k][:2]) + e for k, e in zip(pk, d)}, dict(zip(ck, c)), d
    def res(x, full=False):
        z, p, c, d = un(x); r = []; show = {}
        for k in ck:
            pts, wh, st, sh = PH[k]; X = np.array([(p[n][0] * s, p[n][1], z[l]) for n, l, s, _, _ in pts]); e = proj(c[k], X, wh) - np.array([q[3:] for q in pts]); show[k] = e; r.append(e.ravel() / 2.5)
            r.append([(c[k][2] - 1.65) / .15, (c[k][5]) / .03, 0 if sh else c[k][7] / 5])
        r.append((d / np.array([[P[k][2] / 2] for k in pk])).ravel()); r.append([(z['pa'] - 31.3) / .25])      # parapet from the laser: 24.9 above a ground of -6.4
        return show if full else np.concatenate(r)
    s = least_squares(res, x0, loss='soft_l1', f_scale=2, max_nfev=600); z, p, c, d = un(s.x); show = res(s.x, True)
    print('heights', {k: round(float(v), 2) for k, v in z.items()})
    for k in pk: print(f'{k:8s} u {p[k][0]:6.2f} v {p[k][1]:6.2f}')
    for k in ck: print(k, 'rms px', round(float(np.sqrt((show[k] ** 2).mean())), 1), 'cam', c[k].round(3).tolist(), 'worst', [(q[0], q[1], *e.round(1)) for q, e in zip(PH[k][0], show[k]) if np.hypot(*e) > 8])
    c['480'] = np.array([-10.6081, -89.7605, 1.65, .1110, 0, -.0206, 1992.65, 396.43])      # its author made the verticals upright: solved on its own with a level camera (3.5 px); it shows the wings, 4.2 m a bay
    OUT.write_text(json.dumps({k: dict(size=PH[k][1], cam=c[k].tolist()) for k in ck}, indent=0))
