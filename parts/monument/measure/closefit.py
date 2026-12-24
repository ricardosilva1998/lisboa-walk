# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of a close photo from hand-picked points of parts we trust. closefit.py 204 [--f px]  (points in PTS below; writes cams.json)
P: x, y, z, u, v   V: vertical edge x, y seen at column u on row v."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np
from scipy.optimize import least_squares
import ov
from ov import cam, proj
def pier(k, F, s, z):   # point on diagonal k (0 NE, 1 NW, 2 SW, 3 SE): F out along it, s to the right as seen from outside
    t = np.radians(45 + 90 * k); e = np.array([np.cos(t), np.sin(t)]); n = np.array([-e[1], e[0]]); p = F * e + s * n; return [p[0], p[1], z]
OC = 2.21; WC = 1.50      # octagon cornice edge and half width of a wide side at the cornice
PTS = {
 '204': dict(az=0, d=13, fc=2304, P=[
                            (-1.34, -1.83, 5.05, 683, 598), (1.34, -1.83, 5.05, 1193, 596), (-1.34, -1.83, 6.50, 683, 348), (1.34, -1.83, 6.50, 1193, 345)],
             V=[(-1.83, -1.34, 605, 500), (1.83, -1.34, 1284, 500), (-1.63, -2.25, 607, 950), (1.63, -2.25, 1247, 950), (-1.83, -1.34, 604, 420), (1.83, -1.34, 1285, 430), (-1.34, -1.83, 683, 450), (1.34, -1.83, 1193, 450)]),
 '203': dict(az=90, d=13, fc=2577, P=[
                             (1.83, -1.34, 5.05, 641, 468), (1.83, 1.34, 5.05, 1167, 468), (1.83, -1.34, 6.50, 641, 215), (1.83, 1.34, 6.50, 1167, 215)],
             V=[(1.34, -1.83, 551, 370), (1.34, 1.83, 1259, 370), (2.25, -1.63, 590, 850), (2.25, 1.63, 1225, 850), (1.34, -1.83, 550, 280), (1.34, 1.83, 1260, 280), (1.83, -1.34, 641, 340), (1.83, 1.34, 1167, 340)]),
 '259': dict(az=-45, d=11, f=1280, P=[pier(2, 5.18, -0.66, 1.52) + [840, 740], pier(2, 5.18, 0.66, 1.52) + [1165, 740], pier(2, 5.18, -0.66, 0.78) + [843, 945], pier(2, 5.18, 0.66, 0.78) + [1163, 945],
                                      pier(2, 5.28, -0.76, 1.79) + [815, 658], pier(2, 5.28, 0.76, 1.79) + [1190, 658], pier(2, 5.51, -0.99, 0) + [727, 1195], pier(2, 5.51, 0.99, 0) + [1290, 1195]],
             V=[(-1.83, 1.34, 590, 200), (1.34, -1.83, 1283, 200)]),
}
# C3: photos of the upper part, free focal length ('free'). R: ring (z, r) seen with its left and right edge at columns uL, uR
K = 1.27
PTS.update({
 '288': dict(az=-41, d=26, fc=9000, free=1, P=[(-K, K, 21.26, 599, 2684), (-K, -K, 21.26, 1108, 2347), (K, -K, 21.26, 1850, 2613)], R=[(22.4, .69, 979, 1456), (22.98, .865, 915, 1515)]),
 '236': dict(az=-16, d=10, fc=7700, free=1, P=[(-K, -K, 21.26, 527, 1142), (K, -K, 21.26, 1412, 1408), (-K, K, 21.26, 252, 1890)], R=[(19.80, .89, 465, 1163)]),
 '246': dict(az=65, d=14, fc=6000, free=1, P=[(2.17, -.478, 7.575, 303, 1938), (2.17, .478, 7.575, 919, 1871), (2.15, 1.16, 7.555, 1352, 1838), (2.15, 1.61, 7.29, 1635, 1950), (2.23, 1.62, 7.22, 1675, 1960)], R=[(9.655, 1.062, 473, 1544), (12.05, .99, 609, 1530)]),
})
def ring(c, z, r):
    a = np.linspace(0, 2 * np.pi, 361); u = proj(c, np.column_stack([r * np.cos(a), r * np.sin(a), np.full(361, z)]))[:, 0]; return u.min(), u.max()
def res(p, n, o):
    c = cam(p, ov.size(n)); out = []
    for *X, u, v in o['P']: out.append(proj(c, X)[0] - [u, v])
    for x, y, u, v in o.get('V', []):
        a, b = proj(c, [[x, y, 0], [x, y, 10]]); t = (v - a[1]) / (b[1] - a[1]); out.append([a[0] + t * (b[0] - a[0]) - u])
    for z, r, a, b in o.get('R', []): u = ring(c, z, r); out.append([u[0] - a, u[1] - b])
    out.append([(p[2] - 1.55) / .1 * 6])
    if not o.get('f') and not o.get('free'): out.append([p[7] / 80 * 3, p[8] / 80 * 3])      # cropped photo: hand-held camera height as a weak anchor (3 px per 0.2 m)
    return np.concatenate([np.ravel(x) for x in out])
if __name__ == '__main__':
    n = sys.argv[1]; o = PTS[n]; W = ov.size(n)['W']; best = None
    f0 = o.get('f'); idx = [0, 1, 2, 3, 4, 5] + ([6] if o.get('free') else [] if f0 else [7, 8])
    for f in ([f0] if f0 else [o['fc'] * q for q in ((.6, 1, 1.6) if o.get('free') else (1,))]):
        for d in (o['d'] * .7, o['d'], o['d'] * 1.4):
            for pitch in ((25, 35, 50, 62) if o.get('free') else (5, 15, 25)):
                p0 = np.array([np.radians(o['az']), d, 1.5, 0, np.radians(pitch), 0, np.log(f), 0, 0, 0])
                def fn(q): p = p0.copy(); p[idx] = q; return res(p, n, o)
                s = least_squares(fn, p0[idx], x_scale=np.array([.02, 1, .2, .01, .01, .01] + ([.05] if o.get('free') else [50, 50]))[:len(idx)])
                if best is None or s.cost < best[0]: p = p0.copy(); p[idx] = s.x; best = (s.cost, p, fn(s.x))
    c, p, r = best; print(n, 'rms %.1f px; az %.1f d %.2f h %.2f yaw %.1f pitch %.1f roll %.2f f %.0f ox %.0f oy %.0f' % (np.sqrt((r ** 2).mean()), np.degrees(p[0]), p[1], p[2], *np.degrees(p[3:6]), np.exp(p[6]), p[7], p[8]), 'residuals', np.round(r, 1))
    C = json.load(open('cams.json')); C[n] = list(p); json.dump(C, open('cams.json', 'w'), indent=0)
