# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of photo alfama-castle-1179 (Aurelia Teslaru, CC BY-SA 4.0, Portas do Sol, 2 February 2020), solved from laser points; answers heights: h(px, py, u, v). uv run -q --with numpy --with scipy python parts/sao_vicente/cam.py"""
import math, numpy as np
from scipy.optimize import least_squares
A = math.radians(-11.5); O = (1006., -205.6)
W = lambda u, v: (O[0] + u * math.cos(A) - v * math.sin(A), O[1] + u * math.sin(A) + v * math.cos(A))
C, SZ = lambda x, y: (480 + x / 5, 70 + y / 5), (1280, 853); D = lambda x, y: (750 + x / 3, 230 + y / 3)
PTS = [(C(1050, 1125), -46.8, -15.3, 'hc'), (C(1400, 1155), -37.2, -15.3, 'hc'), (C(60, 1255), -46.8, 16.2, 'hc'), (C(1063, 180), -42, -10.7, 'hb'), (C(367, 310), -42, 11.7, 'hb'), (D(505, 72), 2.2, .3, 92.), (D(778, 322), -46.2, -56.6, 74.0), (D(1015, 342), -33.6, -56.6, 74.0), (C(1355, 740), -37.4, -15.2, 'ht'), (C(770, 745), -46.7, -5.9, 'ht'), (C(85, 855), -46.7, 16.1, 'ht'), (C(650, 860), -37.4, 7.0, 'ht')]
def ray(p, q): x, y, z, yaw, pit, f = p[:6]; return None
def proj(p, X):
    d = np.array(X) - p[:3]; cy, sy, cp, sp = math.cos(p[3]), math.sin(p[3]), math.cos(p[4]), math.sin(p[4]); r = d[0] * cy - d[1] * sy; g = d[0] * sy + d[1] * cy; return SZ[0] / 2 + p[5] * r / (g * cp + d[2] * sp), SZ[1] / 2 - p[5] * (d[2] * cp - g * sp) / (g * cp + d[2] * sp)
def res(p):
    H = dict(hc=p[6], hb=p[7], ht=p[8]); return np.array([np.subtract(proj(p, (*W(u, v), H.get(h, h))), q) for q, u, v, h in PTS]).ravel()
P = min((least_squares(res, [x, y, 66, math.radians(40), .05, 2000, 80, 100, 93], loss='soft_l1', x_scale=[10, 10, 5, .1, .1, 500, 3, 3, 3]) for x in (650, 710, 760) for y in (-450, -380, -340)), key=lambda r: r.cost).x
def h(px, py, u, v):
    """height of pixel (px, py) when it lies above plan point (u, v)."""
    lo, hi = 40., 130.
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if proj(P, (*W(u, v), m))[1] > py else (lo, m)
    return round(lo, 2)
def on(px, py, face, c):
    """where the pixel lies on the wall face 'u' or 'v' = c: the other coordinate and the height."""
    r = least_squares(lambda q: np.subtract(proj(P, (*(W(c, q[0]) if face == 'u' else W(q[0], c)), q[1])), (px, py)), [-40 if face == 'v' else 0, 75]).x; return round(r[0], 2), round(r[1], 2)
if __name__ == '__main__':
    print('camera', np.round(P[:3], 1), 'yaw', round(math.degrees(P[3]), 1), 'pitch', round(math.degrees(P[4]), 1), 'f', round(P[5]), 'cornice, ball, belfry', np.round(P[6:], 2)); print(np.round(res(P).reshape(-1, 2), 1).tolist())
    print('south tower south wall (v -15.2):'); [print(' ', n, on(*C(x, y), 'v', -15.2)) for n, x, y in (('cornice left', 1060, 1125), ('belfry plinth top', 1060, 1060), ('arch left foot', 1162, 1010), ('arch sill', 1162, 965), ('arch top', 1195, 785), ('arch right', 1232, 965), ('impost', 1255, 855), ('belfry cornice', 1355, 740), ('balustrade top', 1200, 655), ('pinnacle top', 1322, 570), ('pilaster', 1100, 900), ('pilaster', 1265, 900), ('pilaster', 1315, 900), ('gable top', 1220, 1210), ('gable foot l', 1148, 1265), ('gable foot r', 1285, 1265), ('niche top', 1210, 1320), ('niche l', 1183, 1400), ('niche r', 1238, 1400), ('frame l', 1165, 1300), ('frame r', 1262, 1300), ('entab low', 1060, 1165))]
    print('west front (u -46.7):'); [print(' ', n, on(*C(x, y), 'u', -46.7)) for n, x, y in (('cornice s', 1045, 1125), ('attic top', 720, 1090), ('balustrade top', 720, 1035), ('pinnacle', 650, 885), ('arch l', 893, 1000), ('arch r', 958, 1000), ('arch top', 928, 788), ('pil', 805, 900), ('pil', 860, 900), ('pil', 1005, 900), ('gable1', 905, 1210), ('g1 l', 843, 1270), ('g1 r', 968, 1270), ('gable2 top', 710, 1240), ('g2 l', 638, 1310), ('g2 r', 775, 1300), ('gable3', 553, 1262), ('g3 l', 485, 1330), ('g3 r', 622, 1315), ('gable4', 408, 1287), ('g4 l', 338, 1350), ('g4 r', 470, 1340), ('gable5', 205, 1310), ('win3 l', 525, 1400), ('win3 r', 600, 1400), ('win2 l', 685, 1400), ('win2 r', 755, 1400), ('niche1 top', 920, 1325))]
    print('south dome axis (-42, -10.6):', {n: h(*C(1063, y), -42, -10.6) for n, y in (('dome foot', 650), ('dome top', 480), ('lantern sill', 420), ('win top', 335), ('lantern cornice', 285), ('crown', 225), ('neck', 212), ('ball', 175), ('spike top', 95), ('cross top', 30))}); k = 5 * P[5] / np.hypot(*(np.array(W(-42, -10.6)) - P[:2])); print('widths: dome foot', 300 / k, 'dome top', 165 / k, 'lantern foot', 185 / k, 'lantern top', 150 / k, 'cornice', 172 / k, 'ball', 46 / k)
    print('nave south wall (v -8.9):'); [print(' ', n, on(*D(x, y), 'v', -8.9)) for n, x, y in (('balustrade top', 40, 165), ('cornice', 40, 200), ('entab low', 40, 240), ('pin1', 82, 78), ('pin2', 112, 78), ('pin3', 290, 98), ('pin4', 318, 102), ('win', 200, 335))]
    print('transept south (v -15):'); [print(' ', n, on(*D(x, y), 'v', -15.)) for n, x, y in (('pin', 620, 105), ('pin', 650, 112), ('pin', 745, 125), ('pin', 835, 137), ('corner', 620, 230))]
    print('convent south (v -56.4):'); [print(' ', n, on(*D(x, y), 'v', -56.4)) for n, x, y in (('eave', 780, 322), ('pin tip', 768, 210), ('pil r', 1040, 345), ('pin2 tip', 1018, 235), ('cornice low', 790, 350), ('W1 l', 815, 415), ('W1 r', 855, 415), ('W1 foot', 835, 525), ('W2 l', 940, 420), ('W2 r', 978, 420), ('belt', 900, 545), ('low win top', 945, 570), ('w a', 1062, 473), ('w a r', 1086, 473), ('w a foot', 1074, 545), ('w b', 1182, 480), ('w c', 1299, 490), ('w d', 1414, 500), ('w e', 1524, 508), ('belt2', 1074, 553), ('l a top', 1065, 610), ('l a foot', 1080, 660), ('l b', 1188, 618), ('l e', 1528, 640), ('sq', 1136, 512), ('sq', 1252, 520))]
    print('convent west (u -46):'); [print(' ', n, on(*D(x, y), 'u', -46.)) for n, x, y in (('eave', 770, 322), ('pin', 500, 125), ('pil l', 475, 350), ('pil r', 510, 350), ('W l', 538, 435), ('W r', 580, 435), ('W foot', 560, 540), ('W2 l', 690, 420), ('W2 r', 735, 420))]
