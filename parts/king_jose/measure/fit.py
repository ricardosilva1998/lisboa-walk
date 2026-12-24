# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Solves the cameras of six Commons photos (Kent Wang, 5 August 2026, CC BY 4.0) and the ring of 16 pillars together.
uv run -q --with numpy --with scipy python parts/king_jose/measure/fit.py  -> cams.json, plan.json, prints the errors in pixels.
Frame: monument centre 0, 0; x east, y north of the project; z as in the project (sea level + 10.3 m below)."""
import json, pathlib
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).parent
SIZE = {19: (1920, 2560), 20: (1920, 2560), 21: (1920, 2400), 22: (1920, 1920), 70: (1920, 1920), 71: (1920, 2560)}
# pillar names: corner (SW SE NE NW) + o/i (outer, inner ring) + side whose steps it stands beside
TIPS = {21: {'SWoW': (89, 1658), 'SWiW': (337, 1684), 'SWoS': (369, 1634), 'SWiS': (501, 1660), 'SEiS': (1385, 1661), 'SEoS': (1519, 1636), 'SEiE': (1548, 1688), 'SEoE': (1797, 1660), 'NWoW': (250, 1737), 'NEoE': (1638, 1737)},
 19: {'SEoS': (200, 1762), 'SEoE': (420, 1719), 'SEiS': (475, 1774), 'SEiE': (612, 1762), 'NEiE': (1352, 1752), 'NEiN': (1476, 1774), 'NEoE': (1558, 1716), 'NEoN': (1760, 1759)},
 70: {'NEoE': (306.7, 1351), 'NEiE': (500, 1367), 'NEoN': (524, 1328), 'NEiN': (628, 1351), 'NWiN': (1335, 1349), 'NWoN': (1437, 1324), 'NWiW': (1467, 1355), 'NWoW': (1663, 1342.5), 'SEoE': (447.5, 1408), 'SWoW': (1547.5, 1405)},
 71: {'NWoN': (176, 1762), 'NWoW': (398, 1743), 'NWiN': (472, 1772), 'NWiW': (602, 1756), 'SWiW': (1357, 1758), 'SWiS': (1492, 1780), 'SWoW': (1534, 1752), 'SWoS': (1766, 1774)},
 20: {'SEoS': (724, 1738), 'SEiS': (858, 1755), 'SEiE': (1096, 1758), 'SEoE': (1149, 1722), 'SWoS': (74, 1802), 'SWiS': (326, 1807), 'NEoE': (1831, 1783), 'NEiE': (1572, 1783)},
 22: {'SWoW': (639.6, 1315), 'SWiW': (729, 1338.7), 'SWiS': (930, 1339.6), 'SWoS': (1013, 1321.7), 'SEiS': (1471.7, 1383), 'SEoS': (1671.7, 1375.5), 'NWoW': (172.6, 1373.6), 'NWiW': (393, 1377)}}
# corners of the four blocks: top edge and foot
WALL = {21: {'SWS': [(384, 2113), (386, 2293)], 'SES': [(1499, 2113), None], 'SEE': [(1868, 2113), (1868, 2282)]},
 19: {'SEE': [(425, 2234), (425, 2426)], 'NEE': [(1565, 2234), (1565, 2426)], 'SES': [(130, 2232), (130, 2404)], 'NEN': [(1831, 2232), (1831, 2401)]},
 70: {'NEN': [(540, 1707.5), (540, 1851)], 'NEE': [(251.7, 1711), (255, 1842)], 'NWN': [(1425, 1705), (1427, 1848)], 'NWW': [(1725, 1703), (1728, 1840)]},
 71: {'SWW': [(1520, 2246), (1520, 2435)], 'SWS': [(1822, 2246), (1822, 2414)]},
 20: {'SES': [(652, 2216), (652, 2390)], 'SEE': [(1217, 2213), (1217, 2395)]},
 22: {'SWW': [(574.5, 1741), (576, 1897)], 'SWS': [(1069, 1743), (1068, 1914.5)]}}
AX = {'E': 0, 'N': 90, 'W': 180, 'S': 270}; CO = {'NE': 45, 'NW': 135, 'SW': 225, 'SE': 315}
POS = {19: (29, -1), 20: (33, -25), 21: (-1, -33), 22: (-26, -30), 70: (1, 36), 71: (-39, 0)}

def spot(co, side, r, a):
    """Point at radius r, a degrees away from the axis of `side`, on the side of corner `co`."""
    s = np.sign((CO[co] - AX[side] + 180) % 360 - 180); t = np.radians(AX[side] + s * a); return np.array([r * np.cos(t), r * np.sin(t)])

def project(c, P, size):
    """c = x, y, z, yaw, pitch, roll, log f / width, shift x, shift y (parts of the width). P (n, 3) -> pixels."""
    P = np.atleast_2d(P); W, H = size; y, p, r = c[3:6]; f = np.exp(c[6]) * W
    fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw); rt, up = rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r)
    d = P - c[:3]; z = d @ fw; return np.column_stack([W / 2 + c[7] * W + f * (d @ rt) / z, H / 2 + c[8] * W - f * (d @ up) / z])

NAMES = 'ron aon roe aoe rin ain rie aie rwn awn rwe awe zt zi z1 z0'.split()      # radius and angle of outer pillar, inner pillar, wall corner beside the north and south (n) or east and west (e) steps; heights of the tips, wall top and wall foot
ids = sorted(TIPS); K = 9; M = len(NAMES)
def unpack(q): return q[:M], {n: q[M + K * i:M + K * (i + 1)] for i, n in enumerate(ids)}
def errors(q, full=False):
    pl, cams = unpack(q); g = dict(zip(NAMES, pl)); zt, zi, z1, z0 = g['zt'], g['zi'], g['z1'], g['z0']; e = []; rep = {}
    for n in ids:
        P = [np.r_[spot(k[:2], k[3], *(g[a + k[2] + ('n' if k[3] in 'NS' else 'e')] for a in 'ra')), zt if k[2] == 'o' else zi] for k in TIPS[n]]; T = list(TIPS[n].values())
        for k, (a, b) in WALL[n].items():
            s = spot(k[:2], k[2], *(g[a + 'w' + ('n' if k[2] in 'NS' else 'e')] for a in 'ra')); P.append(np.r_[s, z1]); T.append(a)
            if b: P.append(np.r_[s, z0]); T.append(b)
        d = project(cams[n], np.array(P), SIZE[n]) - np.array(T); rep[n] = np.hypot(*d.T); e.append(d.ravel() / 2)
        c = cams[n]; e.append(np.r_[c[5] / .01, c[4] / .02, c[7] / .04, (c[6] - np.log(1.2)) / 1, (c[:2] - POS[n]) / 6, (c[2] + 4.7) / .3])
    e.append(np.array([(g['rwn'] - 7.27) / .1, (g['rwe'] - 7.77) / .1, (g['awn'] - 33.4) / 1.5, (g['awe'] - 28.2) / 1.5, (z0 + 6.04) / .08, (z1 + 4.75) / .06])); return rep if full else np.concatenate(e)

if __name__ == '__main__':
    q = [7, 36, 7.4, 31, 5, 36, 5.6, 31, 7.27, 33.4, 7.77, 28.2, -2, -2, -4.75, -6.04]
    for n in ids: x, y = POS[n]; q += [x, y, -4.7, np.arctan2(-y, -x), 0, 0, np.log(1.2), 0, .3]
    r = least_squares(errors, q, loss='soft_l1', x_scale='jac', max_nfev=400); plan, cams = unpack(r.x)
    print({k: round(float(v), 3) for k, v in zip(NAMES, plan)})
    for n in ids: print(n, 'eye', np.round(cams[n][:3], 2), 'f', round(float(np.exp(cams[n][6])), 3), 'shift', np.round(cams[n][7:], 3), 'pitch roll', np.round(np.degrees(cams[n][4:6]), 2), 'px', np.round(errors(r.x, True)[n], 1))
    (HERE / 'cams.json').write_text(json.dumps({str(n): [round(float(v), 6) for v in cams[n]] for n in ids}))
    (HERE / 'plan.json').write_text(json.dumps(dict(zip(NAMES, [round(float(v), 4) for v in plan]))))
