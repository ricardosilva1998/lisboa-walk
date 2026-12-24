# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Edges of the three sails in metres: traced pixels of photo 33 (length, height) paired with 19 and 14 (half width).   uv run -q --with numpy --with scipy python parts/padrao/measure/curves.py -> curves.json"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); from fit import SIZE, axes, project
C = {int(k): np.array(v) for k, v in json.loads((HERE / 'cams.json').read_text()).items()}
def ray(n, px):
    c = C[n]; W, H = SIZE[n]; f = np.exp(c[6]) * W; rt, up, fw = axes(*c[3:6]); return c[:3], fw + rt * (px[0] - W / 2 - c[7] * W) / f - up * (px[1] - H / 2 - c[8] * W) / f
def on(n, px, axis, val): o, d = ray(n, px); k = 'uvz'.index(axis); return o + d * (val - o[k]) / d[k]
T33 = dict(
 s1=[(262,972),(384,974),(500,982),(560,1000),(608,1020),(660,1050),(712,1088),(752,1120),(796,1168),(832,1244),(852,1312),(868,1392),(878,1484),(878,1580),(876,1732)],
 s2=[(512,890),(592,894),(656,900),(712,912),(760,930),(808,952),(860,990),(912,1040),(948,1088),(984,1152),(1012,1212),(1032,1276),(1044,1340),(1050,1420),(1048,1548)],
 s3=[(676,810),(752,814),(816,826),(880,844),(936,866),(984,888),(1024,904),(1072,944),(1116,998),(1152,1056),(1180,1116),(1198,1188),(1208,1268),(1211,1340),(1210,1500)],
 cav=[(262,1094),(312,1100),(348,1120),(380,1148),(408,1184),(424,1236),(430,1292),(426,1356),(414,1412),(396,1476),(372,1532),(352,1580),(320,1640),(284,1712),(240,1804),(184,1924),(114,2080)])
T14 = dict(s1=[(665,856),(686,897),(697,961),(701,1040),(699,1140),(694,1254),(690,1326)], s2=[(729,767),(751,794),(765,840),(772,904),(777,961),(778,1040),(777,1140),(772,1247)], s3=[(797,676),(833,708),(844,783),(856,876),(860,947),(861,1054),(861,1168)])
H19 = [(1060,162),(1200,170.5),(1400,175.5),(1554,183),(1700,196),(1858,212),(2000,230),(2100,246),(2342,287)]
def solve(px33, other):
    """The u at which the ray of photo 33 falls onto the traced line of the other photo."""
    us = np.linspace(-.8, -8, 721); P = np.array([on(33, px33, 'u', u) for u in us]); k = other(P); i = np.where(np.sign(k[1:]) != np.sign(k[:-1]))[0]; return P[i[0]] if len(i) else None
def main():
    out = {}
    for s in ('s1', 's2', 's3'):
        t = np.array(T14[s], float); r = []
        for p in T33[s]:
            def off(P): q = project(C[14], P, SIZE[14]); return np.where((q[:, 1] > t[0, 1]) & (q[:, 1] < t[-1, 1] + 5), q[:, 0] - np.interp(q[:, 1], t[:, 1], t[:, 0]), np.nan)
            P = solve(p, off); r.append(None if P is None else P.round(2).tolist())
        out[s] = r
    h = np.array(H19); mid = 713.5
    def off19(P): q = project(C[19], P, SIZE[19]); return q[:, 0] - mid - np.interp(q[:, 1], h[:, 0], h[:, 1])
    out['cav'] = [None if (P := solve(p, off19)) is None else P.round(2).tolist() for p in T33['cav']]
    for k, v in out.items(): print(k, v)
    (HERE / 'curves.json').write_text(json.dumps(out))
    print('door sill', on(19, (713, 2363), 'v', 9.54).round(2), 'lintel', on(19, (713, 2256), 'v', 9.54).round(2), 'blade tip low/high', on(19, (713, 2235), 'v', 9.7)[2].round(2), on(19, (713, 693), 'v', 9.7)[2].round(2), 'blade half', on(19, (741, 1700), 'v', 9.7)[0].round(2), 'guard z', on(19, (713, 1100), 'v', 9.8)[2].round(2), on(19, (713, 1152), 'v', 9.8)[2].round(2))
    print('front blocks u', [on(19, (x, 2342), 'v', 18.35)[0].round(2) for x in (581, 652, 772, 849)], 'joints z', [on(19, (400, y), 'v', 18.35)[2].round(2) for y in (2342, 2355, 2402, 2447, 2481)])
    print('joint lines tower z', [on(33, (300, y), 'u', -1.15)[2].round(2) for y in (257, 290, 323, 356, 390, 423, 456, 490, 523, 556, 589, 621, 654)])
if __name__ == '__main__': main()
