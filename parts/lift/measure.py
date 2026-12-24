# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sizes of the lift from seven photos solved together: every camera and the tower's own measures are unknowns, scale comes from the map outline (skirt 15.0 x 8.5 m) and the laser heights of top deck, eaves, terrace and street.
uv run -q --with numpy --with scipy python parts/lift/measure.py     prints the measures and writes cameras.json (tower frame: u = away from Carmo, v = north, z = project height)"""
import json, math, pathlib
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).resolve().parent
# measure: start value, how far it may be off (none = free)
M = dict(su=(7.5, .06), sv=(4.2, .06), eu=(7.6, .1), ev=(4.35, .1), hu=(3.9, 1), hv=(2.6, 1), uw=(6, 1), ue=(5.5, 1), uv=(3.6, 1), mw=(6, 1), mv=(3.7, 1),
         zt=(41.0, 1), zd=(40.27, .03), zb=(39.3, 1), z2t=(37, 2), z2d=(36, 2), z2b=(35, 2), ze=(34.05, .08), zh=(32, 1), zs=(30.8, 1), zu=(30.5, 1),
         f0=(3.6, 1), f1b=(9.5, 3), f1t=(10.5, 3), f2b=(14, 3), f2t=(15, 3), f3b=(18.5, 3), f3t=(19.5, 3), f4b=(22.5, 3), f4t=(23.3, 3), f5b=(26, 3), f5t=(27, 3))
R = dict(up=('uw', 'ue', 'uv'), mid=('mw', 'mw', 'mv'), skirt=('su', 'su', 'sv'), eave=('eu', 'eu', 'ev'), shaft=('hu', 'hu', 'hv'))
def P(s): return [(r.split()[0], r.split()[1], r.split()[2], float(r.split()[3]), float(r.split()[4])) for r in s.strip().split('\n')]
# picture size, scale of the read numbers, first guess (u, v, z, heading as seen from the tower frame, f/width), points: ring, corner, height, x, y
PH = {
 110: ((1280, 3610), 1, (60, 0, 1, 90, 2.0), '\n'.join(f'shaft {c} {z} {x} {y}' for z, y, a, b in (('f0', 2842, 395, 830), ('f1b', 2482, 402, 825), ('f1t', 2410, 413, 820), ('f2b', 2087, 419, 812), ('f2t', 2020, 427, 810), ('f3b', 1735, 437, 803), ('f3t', 1677, 441, 803), ('f4b', 1422, 445, 798), ('f4t', 1370, 450, 798), ('f5b', 1140, 457, 795), ('f5t', 1093, 465, 793)) for c, x in (('SE', a), ('NE', b)))
      + '\nskirt SE zs 275 633\nskirt NE zs 992 633\nskirt SE zh 283 557\nskirt NE zh 990 557\neave SE ze 272 450\neave NE ze 997 450\nup SE zd 380 310\nup NE zd 895 310\nup SE zb 380 338\nup NE zb 895 338'),
 112: ((1920, 2880), 1.2245, (40, 0, 1, 90, 2.5), 'eave SE ze 140 735\neave NE ze 1447 737\nskirt SE zh 163 980\nskirt NE zh 1421 980\nskirt SE zs 157 1140\nskirt NE zs 1430 1135\nshaft SE f5t 480 1985\nshaft NE f5t 1097 1985\nshaft SE f5b 470 2092\nshaft NE f5b 1108 2092\nup SE zd 325 245\nup NE zd 1270 245\nup SE zb 320 310\nup NE zb 1272 310'),
 232: ((1920, 2560), 1.1573, (-30, 12, 28, -70, .75), 'up NW zt 738 160\nup NW zd 733 262\nup NW zb 735 318\nup SW zt 1293 250\nup SW zd 1292 340\nup SW zb 1291 402\nmid NW z2t 722 553\nmid NW z2d 715 652\neave NW ze 683 738\nskirt NW zh 688 922\nskirt NW zs 686 1038\nshaft NW f5t 776 1503\nshaft SW f5t 1117 1513\nshaft NW f5b 775 1582\nshaft SW f5b 1117 1588\nshaft SW f4t 1115 1937'),
 85: ((1920, 2560), 1.1573, (-24, 24, 20, -45, .8), 'up NW zt 863 293\nup NW zd 862 393\nup NW zb 861 452\nup SW zt 1268 482\nup SW zd 1270 573\nup SW zb 1271 630\nup NE zb 288 758\nup NE zd 287 712\nmid NW z2t 865 672\nmid NW z2d 865 776\neave NW ze 925 843\nskirt NW zh 932 1035\nskirt NW zs 933 1155\neave NE ze 132 1163\nskirt NE zh 140 1296\nskirt NE zs 135 1395\nshaft NW f5t 882 1677\nshaft SW f5t 1134 1693\nshaft NW f5b 882 1757\nshaft SW f5b 1137 1780'),
 96: ((1920, 2816), 1.2121, (-28, 12, 28, -70, .8), 'up NW zt 911 258\nup NW zd 911 380\nup NW zb 910 443\nup SW zt 1576 325\nup SW zd 1578 437\nup SW zb 1577 503\nmid NW z2t 910 713\nmid NW z2d 908 835\neave NW ze 860 948\nskirt NW zh 873 1153\nskirt NW zs 873 1297\neave NE ze 588 1245\nskirt NE zh 600 1365\nskirt NE zs 598 1503\nshaft NW f5t 1010 1833\nshaft SW f5t 1412 1838\nshaft NW f5b 1010 1925\nshaft SW f5b 1415 1928'),
 322: ((1920, 1373), 1, (-22, 22, 20, -45, 1.2), 'up NW zt 728 92\nup NW zd 722 194\nup NW zb 716 243\nup SW zt 1196 300\nup SW zd 1194 395\nup SW zb 1192 448\nup NE zb 233 572\nup NE zd 237 535\nmid NW z2t 702 476\nmid NW z2d 691 580\neave NW ze 709 637\nskirt NW zh 700 838\nskirt NW zs 690 970\neave NE ze 50 975\nskirt NE zh 45 1105\nskirt NE zs 35 1210'),
 231: ((1920, 1440), 1, (-28, 30, 26, -45, .85), 'up NW zt 648 27\nup NW zd 646 88\nup NW zb 645 126\nup SW zt 801 162\nup SW zd 799 213\nup SW zb 797 246\nup NE zb 176 183\nmid NW z2t 637 258\nmid NW z2d 636 318\neave NW ze 692 378\nskirt NW zh 687 478\nskirt NW zs 684 547\neave NE ze 52 425\nskirt NE zh 52 510\nskirt NE zs 48 574'),
}
FIX = {110: [(8, -4.4, 1.55, 84, 3037), (8, -1.45, 1.55, 390, 3056), (13.6, -1.45, -1.12, 262, 3451)]}      # edge of the terrace, top and foot of the stairs: place from the map, height from the laser scan
K = list(M); N = list(PH); pts = {n: P(PH[n][3]) for n in N}
def corner(m, ring, c):
    w, e, v = R[ring]; return (-m[w] if c[1] == 'W' else m[e]), (m[v] if c[0] == 'N' else -m[v])
def cam(c, X):
    x, y, z, yaw, pit, roll, f, cx, cy, asp = c; fw = np.array([math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit)]); rt = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(rt, fw)
    r2 = rt*math.cos(roll) + up*math.sin(roll); u2 = -rt*math.sin(roll) + up*math.cos(roll); d = X - np.array([x, y, z]); D = d @ fw
    return cx + f*(d @ r2)/D, cy + f*asp*(d @ u2)/D, D            # in picture widths, from the middle, up positive
def points(m, n): return np.array([(*corner(m, r, c), m[z]) for r, c, z, *_ in pts[n]])
def res(q, full=False):
    m = dict(zip(K, q)); out = [(q[i] - M[k][0])/M[k][1]*.5 for i, k in enumerate(K)]; px = {}
    for i, n in enumerate(N):
        c = q[len(K) + 10*i:len(K) + 10*i + 10]; (w, h), s = PH[n][:2]; X, Y, D = cam(c, points(m, n)); rd = np.array([(a*s, b*s) for *_, a, b in pts[n]])
        ex, ey = (.5 + X)*w - rd[:, 0], h/2 - Y*w - rd[:, 1]; k = 1920/max(w, 1280); px[n] = (ex, ey)
        for e in (ex, ey): out += list(4*np.arcsinh(e*k/4)/1.5)       # one bad point must not pull the rest
        if n in FIX and not full: F = np.array(FIX[n], float); X, Y, D = cam(c, F[:, :3]); out += list(((.5 + X)*w - F[:, 3])*.1) + list((h/2 - Y*w - F[:, 4])*.4)
        t = n in (110, 112); out += [c[7]/(.15 if t else .02), c[8]/(.5 if t else .02), (c[2] - 1.0)/.6 if t else 0, c[5]/.05, (c[9] - 1)/(.1 if n == 110 else .002),      # 110 and 112: straightened and cropped, taken from the street, camera perhaps held high
                *(np.minimum(D - 3, 0)*10)]
    return px if full else np.array(out)
def start(n):
    (w, h), s, (u, v, z, yaw, f), _ = PH[n]; d = np.array([-u, -v, 33 - z]); return [u, v, z, math.atan2(d[0], d[1]), math.atan2(d[2], math.hypot(d[0], d[1])), 0, f*(1.5 if w > h else 1), 0, 0, 1]
q = np.array([M[k][0] for k in K] + sum((start(n) for n in N), []))
for i, n in enumerate(N):                                      # each camera alone first
    a = len(K) + 10*i
    def one(c, i=i, a=a): p = q.copy(); p[a:a + 10] = c; r = res(p); return r
    q[a:a + 10] = least_squares(one, q[a:a + 10], x_scale=[5, 5, 2, .1, .1, .02, .2, .02, .02, .05], max_nfev=60).x
s = least_squares(res, q, x_scale=[.2]*len(K) + [5, 5, 2, .1, .1, .02, .2, .02, .02, .05]*len(N), max_nfev=300); m = dict(zip(K, s.x))
print(' '.join(f'{k} {v:.2f}' for k, v in m.items()))
for i, n in enumerate(N):
    ex, ey = res(s.x, True)[n]; c = s.x[len(K) + 10*i:len(K) + 10*i + 10]; e = np.hypot(ex, ey); j = np.argsort(-e)[:3]
    print(n, 'rms %.1f px' % math.sqrt((e**2).mean()), 'camera', np.round(c, 3).tolist(), 'worst', [(*pts[n][k][:3], round(float(ex[k])), round(float(ey[k]))) for k in j])
(HERE/'cameras.json').write_text(json.dumps({'measures': {k: round(float(v), 3) for k, v in m.items()}, 'cameras': {n: {'size': PH[n][0], 'cam': [round(float(v), 5) for v in s.x[len(K) + 10*i:len(K) + 10*i + 10]]} for i, n in enumerate(N)}}, indent=0))
