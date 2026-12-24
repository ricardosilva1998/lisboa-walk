# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Colours of Sá da Bandeira's bronzes: nearly black where rain does not wash, bright pale green where it does (photo 45)."""
import numpy as np
def paint(P, name, s):
    if name == 'plate': c, r, m, h = P.bronze(s.p, s.n, s.ao, s.small, s.sky, .3, .2); return c * P.C(.62, .57, .51), r, m, h
    p, n = s.p, s.n; c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, .10, .25 if name == 'general' else .10); N = P.noise; st, fine = N(p, .11, 3, 82, 11.), N(p, .035, 3, 83, 16.); wall = P.ss(.85, .4, np.abs(n[:, 2]))
    c = P.lerp(c, P.C(.022, .030, .028), .85 * P.ss(-.35, 1.2, .8 * st + .5 * fine + .5 * N(p, .4, 3, 84) - .5 * n[:, 2]) * np.maximum(wall, .3)); c = P.lerp(c, P.C(.20, .42, .36), .42 * P.ss(.6, 1.7, N(p, .22, 4, 85, 3.) + 1.0 * n[:, 2] - .4 * st) * P.ss(.5, .95, s.small))
    y = c @ P.C(.2, .7, .1); c = c * ((y / .16) ** .45)[:, None]
    if name == 'mother':      # the small child: cloth pale and even, skin and hair darker, so that the tunic reads as cloth from every side
        t = np.clip((p[:, 2] - 1.80) / .50, 0, 1); d = np.hypot(p[:, 0] + .109, p[:, 1] + 1.765); arm = (p[:, 2] > 2.08) & (p[:, 0] < -.29); cloth = P.ss(.245, .225, d + .06 * t) * np.maximum(P.ss(2.318, 2.306, p[:, 2]), P.ss(2.350, 2.338, p[:, 2]) * (d > .078)) * ~arm
        k = P.C(-.427, -1.829, 1.95), P.C(-.263, -1.596, 2.0); lap = np.minimum(*[np.linalg.norm(np.cross(p - P.C(-.11, -1.76, 1.93), (q - P.C(-.11, -1.76, 1.93)) / np.linalg.norm(q - P.C(-.11, -1.76, 1.93))), axis=1) for q in k]); cloth = np.maximum(cloth, P.ss(.15, .13, lap) * (p[:, 0] < -.11) * (p[:, 0] > -.62) * (p[:, 2] > 1.86) * (p[:, 2] < 2.09) * (d < .50)).astype('f4')
        a = np.arctan2(p[:, 0] + .109, p[:, 1] + 1.765); body = cloth * P.ss(.05, .09, d) * P.ss(2.285, 2.265, p[:, 2]) * P.ss(1.86, 1.90, p[:, 2]) * P.ss(.7, .4, np.abs(n[:, 2])); pleat = P.ss(.62, .97, np.cos(17 * a + 1.3 * N(p * P.C(1, 1, .3), .14, 3, 87))) * body      # painted pleats all round, a dark line under neck band and cord
        rim = lambda z0, w: np.exp(-((p[:, 2] - z0 - .012 * np.sin(2 * a)) / w) ** 2) * cloth * (d < .24) * P.ss(.05, .08, d); line = np.maximum(rim(2.278, .007), np.maximum(rim(2.052, .006), rim(1.992, .006)) * (np.abs(n[:, 2]) < .7))
        head = P.ss(.20, .17, np.linalg.norm(p - P.C(-.14, -1.725, 2.45), axis=1)) * (p[:, 2] > 2.312) * (p[:, 1] < -1.60 + .0 * t); a, b = np.percentile(s.small[cloth > .5], (10, 60)); c = P.lerp(c, P.C(.105, .215, .185) * (1 + .10 * N(p, .06, 3, 86))[:, None], .75 * cloth); c = c * (1 - .60 * cloth * P.ss(b, a, s.small))[:, None] * (1 - .30 * head)[:, None] * (1 - .62 * np.maximum(pleat, line))[:, None]; c = c.astype('f4'); h = (h - .0045 * np.maximum(pleat, line)).astype('f4')
    return c * P.C(.70, .64, .57), r, m, h      # darkened and warmed for the walk's blue sky light, as the king's
