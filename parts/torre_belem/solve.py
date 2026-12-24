# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sizes of the tower and the cameras of the photos, solved together (bundle fit).   uv run -q --with numpy --with scipy python parts/torre_belem/solve.py
Points are picked by eye in the 1920 px photos (photos.py get). Own frame of place.py. Writes cams.json."""
import json, math, pathlib, re, sys
import numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).resolve().parent
# name: first value, how sure (metres). Outline: OpenStreetMap; floors: laser.
SIZE = dict(ct=(6.3, .6), zt=(24, 3), g=(8.1, .5), gn=(8.1, .5), zg=(12, 3), lt=(6.8, .5), lv=(6.8, .5), zl=(2, 3), be=(12.3, .5), bn=(-3.2, .7), bs=(-27.6, .7), su=(4.9, .7), sv=(-33.8, .7), zb=(3, 3),
            balu=(7.9, .5), balp=(0, 1), zbal=(8, 3), stu=(-6, .7), stv=(-2, 2), zst=(24, 3), lo=(7.1, .3), lov=(-7.9, .4), zlo=(6, 3), fl=(-2.25, .05), zbnw=(3, 3), zkw=(8, 3), zkn=(8, 3), hu=(3.9, .8), hv=(-22.6, .8))
P = dict(TNE='ct ct zt', TNW='-ct ct zt', TSE='ct -ct zt', TSW='-ct -ct zt', GNE='g gn zg', GNW='-g gn zg', GSE='g -gn zg', GSW='-g -gn zg', LNE='lt lv zl', LNW='-lt lv zl',
         BNE='be bn zb', BNW='-be bn zbnw', BSE='be bs zb', BSW='-be bs zb', SSE='su sv zb', SSW='-su sv zb', KE='balu balp zbal', KW='-balu balp zkw', KN='balp balu zkn', ST='stu stv zst', LOW='-lo lov zlo', LOE='lo lov zlo', HW='-hu hv fl', HE='hu hv fl')
OBS = {   # photo: ((width, height), start of the camera u v z, look u v z, focal length in px, free middle), points
 104: ((1920, 1596), (45, 12, -5), (2, -8, 2), 2400, 1, dict(TSE=(1224, 95), TNE=(1672, 20), TNW=(1751, 218), LNE=(1735, 818), BNE=(1158, 842), BSE=(203, 897), SSE=(248, 955), GSE=(1110, 523), GNE=(1758, 458), KE=(1420, 668))),
 172: ((1920, 1440), (-45, 25, -6), (0, -8, 4), 1500, 0, dict(TNW=(841, 167), TNE=(685, 287), TSW=(1078, 271), ST=(1013, 245), LNW=(816, 716), BNW=(1197, 778), BSW=(1606, 828), SSW=(1520, 860), GNW=(817, 462), GNE=(601, 576), GSW=(1158, 560), KW=(980, 640), KN=(710, 640))),
 29: ((1920, 2626), (10, 45, -6), (0, 0, 6), 3000, 1, dict(TNE=(802, 198), TNW=(1504, 291), TSE=(674, 550), GNE=(686, 947), GNW=(1694, 1023), GSE=(546, 1209), LNE=(719, 1517), LNW=(1625, 1560), BNE=(268, 1662), KN=(1189, 1259), BSE=(177, 1815))),
 101: ((1920, 2560), (-50, 10, -4), (-6, -10, 0), 2000, 0, dict(TNW=(324, 286), TSW=(744, 303), ST=(631, 300), GNW=(226, 694), GSW=(836, 706), LNW=(265, 1016), BNW=(721, 1028), BSW=(1714, 992), SSW=(1771, 1047), KW=(531, 874))),
 25: ((1920, 1141), (45, 20, -5), (4, -10, 2), 1700, 1, dict(TSE=(1096, 183), TNE=(1378, 97), TNW=(1446, 222), GSE=(1035, 455), GNE=(1447, 382), GNW=(1533, 490), LNE=(1447, 612), BNE=(1067, 648), BSE=(521, 706), SSE=(555, 740), KE=(1235, 527))),
 27: ((1920, 2560), (40, 20, -5), (4, -4, 2), 2300, 1, dict(TSE=(1038, 399), TNE=(1482, 216), TNW=(1685, 420), GSE=(923, 876), GNE=(1533, 723), GNW=(1817, 897), LNE=(1515, 1128), BNE=(906, 1192), BSE=(178, 1288), SSE=(282, 1339), KE=(1206, 993), KN=(1670, 1001))),
 32: ((1920, 1446), (50, 5, -5), (4, -10, 2), 1500, 0, dict(TSE=(1140, 155), TNE=(1448, 76), GSE=(1082, 435), GNE=(1505, 376), BNE=(1133, 632), BSE=(559, 675), KE=(1281, 515))),
 109: ((1920, 1280), (30, 45, -5), (4, 0, 3), 2000, 1, dict(TNE=(1138, 2), TSE=(981, 140), TNW=(1405, 68), GNE=(1118, 350), GSE=(916, 437), GNW=(1493, 400), LNW=(1465, 635), BNE=(830, 660), BSE=(626, 726), KN=(1304, 495), KE=(1018, 522))),
 151: ((1920, 1978), (0, -31, -.3), (0, -7, 5), 1500, 1, dict(TSW=(681, 224), TSE=(1252, 219), GSW=(520, 777), GSE=(1379, 772), LOW=(536, 1070), LOE=(1356, 1068), HW=(404, 1776), HE=(1423, 1774))),
}
KEYS, IDS = list(SIZE), list(OBS)
def coord(s, size): return -size[s[1:]] if s[0] == '-' else size[s]
def point(name, size): return np.array([coord(s, size) for s in P[name].split()])
def project(cam, p, wh):
    """cam: u v z, yaw, pitch, roll, log f, offset x, y, bend. Returns pixels."""
    q = np.asarray(p, float) - cam[:3]; cy, sy, ct, st, cr, sr = *(f(cam[3]) for f in (math.cos, math.sin)), *(f(cam[4]) for f in (math.cos, math.sin)), *(f(cam[5]) for f in (math.cos, math.sin))
    fw, right, up = np.array([cy*ct, sy*ct, st]), np.array([sy, -cy, 0]), np.array([-cy*st, -sy*st, ct])
    x, y, d = q@right, q@up, q@fw; x, y = x*cr + y*sr, y*cr - x*sr; a, b = x/d, y/d; k = 1 + cam[9]*(a*a + b*b); f = np.exp(cam[6])
    return np.stack([wh[0]/2 + cam[7] + f*a*k, wh[1]/2 + cam[8] - f*b*k], -1)
def start(o):
    (wh, pos, look, f, *_), d = o, np.subtract(o[2], o[1]); return [*pos, math.atan2(d[1], d[0]), math.atan2(d[2], math.hypot(d[0], d[1])), 0, math.log(f), 0, 0, 0]
def split(x): return dict(zip(KEYS, x)), {i: x[len(KEYS) + 10*k:len(KEYS) + 10*k + 10] for k, i in enumerate(IDS)}
def miss(x, full=False):
    size, cams = split(x); r = [(size[k] - SIZE[k][0])/SIZE[k][1] for k in KEYS]; table = {}
    for i in IDS:
        wh, *_, free, pts = OBS[i]; c = cams[i]
        for n, px in pts.items():
            e = project(c, point(n, size), wh) - px; table[i, n] = e; m = np.hypot(*e)/3; r += list(e/3*(math.sqrt(2*(math.sqrt(1 + m*m) - 1))/m if m > 1e-6 else 1))   # soft for bad picks only
        r += [c[5]/.02, c[7]/(200 if free else 5), c[8]/(400 if free else 5), c[9]/.03, (c[6] - math.log(OBS[i][3]))/.5, (c[2] + 5)/3 if i != 151 else 0]
    return table if full else np.array(r)
def solve():
    x = np.concatenate([[SIZE[k][0] for k in KEYS], *(start(OBS[i]) for i in IDS)])
    for _ in range(3): x = least_squares(miss, x, x_scale='jac', max_nfev=400).x
    return x
if __name__ == '__main__':
    x = solve(); size, cams = split(x); t = miss(x, True)
    print({k: round(float(v), 2) for k, v in size.items()})
    for i in IDS: print(i, 'at', cams[i][:3].round(1), 'f', round(math.exp(cams[i][6])), 'mid', cams[i][7:9].round(), 'bend', cams[i][9].round(3), 'rms', round(float(np.sqrt(np.mean([t[i, n]@t[i, n] for n in OBS[i][-1]]))), 1), {n: t[i, n].round().astype(int).tolist() for n in OBS[i][-1] if np.hypot(*t[i, n]) > 6})
    (HERE/'cams.json').write_text(json.dumps(dict(size={k: round(float(v), 3) for k, v in size.items()}, cams={i: dict(wh=OBS[i][0], cam=[round(float(v), 5) for v in cams[i]]) for i in IDS}), indent=0))
