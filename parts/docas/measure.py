# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of the warehouse row and the cameras of six photos, solved together. Plan from the map and the 2 m laser grid (NOTES.md): row frame u = along the row to the east, v = across it, positive away from the water, z = project height.
uv run -q --with numpy --with scipy python parts/docas/measure.py      prints the measures and the errors, writes cameras.json"""
import json, math, pathlib
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).resolve().parent
# measure: start value, how far it may be off (from the laser: ridge and valley of the roofs; from the map: front and back line)
M = dict(zr=(2.6, .2), ze=(0, .25), zs=(1.1, .5), gr=(2.9, .3), ge=(.7, .5), bh=(2.4, .4), bl=(1.2, .5), vf=(-.3, .3), vg=(-2, 1.5), vr=(14.8, .4), vd=(-14.7, .5), zd=(-6.65, .1), zf=(-6.3, .05))     # vd, zd outer edge of the terrace deck (laser: quay beside it -6.7); zf foot of the back wall (laser)
BAY = lambda k: .4 + 10.52*k                                     # borders of the bays; every bay may be off by some 0.4 m (unknowns below)
KIND = dict(A=('zr', 'vf'), V=('ze', 'vf'), S=('zs', 'vf'), G=('gr', 'vg'), g=('ge', 'vg'), a=('zr', 'vr'), w=('ze', 'vr'), h=('bh', 'vr'), l=('bl', 'vr'))       # A ridge, V valley, S small ridge of the white house, G and g glass gables, small letters: back side, h and l the upturned roof
# photo: size, first guess (u, v, z, looking at u, v, z, f/width), points: kind and bay (0.5 = middle of the first), x, y; u of the glass gables in metres
PH = {
 28: ((1920, 1275), (60, -330, -7.5, 120, 0, -3, 4), 'A8.5 244 506 A9.5 506 513 A10.5 752 519 V8 110 574 V9 376 575 V10 633 580 S11.25 948 550 V11.5 1003 588 A12 1124 522 V12.5 1241 586 S12.75 1302 554 A13.5 1490 522 V14 1616 586 A14.5 1736 522 V15 1861 590'),
 11: ((1920, 1427), (230, -75, -5.5, 190, 0, 0, 1.2), 'G243.2 1720 570 g238 1572 670 G232.8 1427 600 A20.5 1107 635 V20 1021 722 A19.5 937 658 V19 868 727 A18.5 798 671 V18 735 738 A17.5 682 683 V17 627 745 A16.5 584 692 A15.5 497 704 A14.5 420 713'),
 37: ((1920, 1280), (90, -60, -7, 150, 0, -2, .9), 'S11.25 83 486 V11.5 143 524 A12 250 479 V12.5 350 540 S12.75 392 516 A13.5 520 504 A17.5 933 547 V18 968 584 A18.5 1000 554 V19 1028 589 A19.5 1058 563 V20 1082 592 A20.5 1108 566 V21 1134 597'),
 5: ((1920, 1080), (22, -50, -4.8, 90, -10, -4, .9), 'A4.5 410 208 V5 533 305 A5.5 634 248 V6 722 325 A6.5 794 274 V7 861 340 A7.5 917 291 V8 969 352 A8.5 1013 308 V9 1056 362 A9.5 1091 320 V10 1126 367 A10.5 1153 332 S11.25 1197 357 A12 1231 345 S12.75 1262 366 A13.5 1293 352 A14.5 1328 357 A15.5 1357 363'),
 21: ((1920, 1280), (262, -28, -5, 200, -15, -2, .9), 'A20.5 1254 435 A19.5 1165 470 A18.5 1097 490 G232.8 1447 363 g238 1543 432 G243.2 1663 290 g227.5 1368 478'),
 30: ((1920, 1280), (-20, 50, -5, 40, 10, -2, .8), 'a.5 1508 519 w1 1355 655 a1.5 1213 560 w2 1106 672 a2.5 1001 592 l3.5 818 688 h4 727 628 a4.5 685 640 a5.5 594 655 a6.5 517 669 w0 1692 627 a8.5 393 691')}
# points on level lines, their u is free: outer upper edge of the deck, foot of the back wall. They fix the height of the eye (lesson from the lift: never guess it)
LINE = {28: ('vd', 'zd', [(1200, 738), (1600, 741), (1800, 742)]), 11: ('vd', 'zd', [(300, 862), (600, 880), (1100, 905), (1500, 922)]), 37: ('vd', 'zd', [(100, 643), (600, 645), (900, 647), (1150, 644)]),
 5: ('vd', 'zd', [(450, 524), (700, 508), (850, 498), (1000, 490), (1200, 478), (1400, 463)]), 21: ('vd', 'zd', [(950, 702), (1060, 716), (1155, 735)]), 30: ('vr', 'zf', [(1650, 906)])}
P = {n: [(t[0], float(t[1:]), float(x), float(y)) for t, x, y in zip(*[iter(d[2].split())]*3)] for n, d in PH.items()}
K, N = list(M), list(PH); B = sorted({k for p in P.values() for c, k, *_ in p if c not in 'Gg'}); nk, nb = len(K), len(B)
def place(q, c, k): m = dict(zip(K, q)); z, v = KIND[c]; return (k if c in 'Gg' else BAY(k) + q[nk + B.index(k)]), m[v], m[z]
def cam(c, X):
    x, y, z, yaw, pit, roll, f = c; fw = np.array([math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit)]); rt = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(rt, fw)
    r2 = rt*math.cos(roll) + up*math.sin(roll); u2 = -rt*math.sin(roll) + up*math.cos(roll); d = X - np.array([x, y, z]); D = d @ fw; return f*(d @ r2)/D, f*(d @ u2)/D, D
def errors(q, n):
    (w, h), i = PH[n][0], nk + nb + 7*N.index(n); X, Y, D = cam(q[i:i + 7], np.array([place(q, c, k) for c, k, *_ in P[n]])); r = np.array([p[2:] for p in P[n]]); return (.5 + X)*w - r[:, 0], h/2 - Y*w - r[:, 1], D, q[i + 5]
def level(q, n):
    m = dict(zip(K, q)); v, z, p = LINE[n]; (w, h), c = PH[n][0], q[nk + nb + 7*N.index(n):][:7]; o = c[:3]; out = []
    for x, y in p:                                               # cut the sight line with the upright plane v = const and look how far the height is off, in pixels
        yaw, pit, roll, f = c[3:]; a, b = (x/w - .5)/f, (h/2 - y)/w/f; fw = np.array([math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit)]); rt = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(rt, fw)
        d = fw + (a*math.cos(roll) - b*math.sin(roll))*rt + (a*math.sin(roll) + b*math.cos(roll))*up; t = (m[v] - o[1])/d[1]; out.append(((o + d*t)[2] - m[z])/max(t, 1)*f*w if t > 0 else 99.)
    return np.array(out)
def river(c):                                                    # 28: from a boat, over the east tip of the west mole (map; its top edge lies 3 m inside the water line)
    X, Y, _ = cam(c, np.array([(83.4, -137, -7.)])); return (c[2] + 7.5)/1.5, ((.5 + X[0])*1920 - 1010)/15, (1275/2 - Y[0]*1920 - 742)/8, max(c[1] + 160, 0)
def res(q):
    out = [(v - M[k][0])/M[k][1] for k, v in zip(K, q)] + list(q[nk:nk + nb]/.4)
    for n in N: ex, ey, D, roll = errors(q, n); out += [*(4*np.arcsinh(np.r_[ex, ey]/4)/1.5), roll/.03, *(river(q[nk + nb:][:7]) if n == 28 else []), *(4*np.arcsinh(level(q, n)/4)/1.5), *np.minimum(D - 3, 0)*10]
    return np.array(out)
def start(n): u, v, z, a, b, c, f = PH[n][1]; return [u, v, z, math.atan2(a - u, b - v), math.atan2(c - z, math.hypot(a - u, b - v)), 0, f]
def solve():
    q = np.array([M[k][0] for k in K] + [0]*nb + sum((start(n) for n in N), []), float); xs = [10, 10, 1, .2, .1, .02, .3]
    for i in range(len(N)):                                      # each camera alone first
        a = nk + nb + 7*i
        def one(c): p = q.copy(); p[a:a + 7] = c; return res(p)
        q[a:a + 7] = least_squares(one, q[a:a + 7], x_scale=xs, max_nfev=300).x
    return least_squares(res, q, x_scale=[.2]*(nk + nb) + xs*len(N), max_nfev=400).x
if __name__ == '__main__':
    q = solve(); m = {k: round(float(v), 2) for k, v in zip(K, q)}; print(m); print('bays off by', {k: round(float(v), 2) for k, v in zip(B, q[nk:nk + nb])}); C = {}
    for i, n in enumerate(N):
        ex, ey, *_ = errors(q, n); e = np.hypot(ex, ey); c = q[nk + nb + 7*i:][:7]; C[n] = {'size': PH[n][0], 'cam': [round(float(v), 5) for v in c]}
        print(n, 'rms %.1f px' % math.sqrt((e**2).mean()), 'camera', c.round(2).tolist(), 'worst', [(P[n][j][0] + str(P[n][j][1]), round(ex[j]), round(ey[j])) for j in np.argsort(-e)[:3]], 'lines', level(q, n).round(1).tolist())
    (HERE/'cameras.json').write_text(json.dumps({'measures': m, 'cameras': C}, indent=0))
