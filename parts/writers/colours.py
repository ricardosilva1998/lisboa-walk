# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Colours of the writers and Rosa Araújo: pale marble, more or less black with rain and lichen where the photos show it (255 and 259 dark above, 401 grey cape, 404 almost clean); bronze bust."""
import numpy as np
SOOT = dict(garrett=(1.15, 2.15), martins=(1.15, 2.05), herculano=(.75, 2.35), castilho=(.25, 2.6), rosa_woman=(1.05, 1.75), rosa_stone=(.75, 3.0))      # how dark, from which height on
WORDS = [('A', .05, .05, 2.96, .07), ('ROSA ARAUJO', .66, .05, 2.79, .11), ('1936', .20, -.11, 2.64, .09)]      # text, width, middle, foot, height
# Herculano's thin lids and mouth do not survive the light mesh: the dirt that sits in them (photo 401), as points of his own frame: line, half width, strength
LINES = [([(-.1286, -.1266, 3.0229), (-.1187, -.1408, 3.0329), (-.1076, -.1465, 3.0363), (-.0955, -.1436, 3.0331), (-.0823, -.1322, 3.0233)], .0036, .62), ([(-.0089, -.1411, 3.0240), (-.0222, -.1525, 3.0337), (-.0343, -.1554, 3.0369), (-.0453, -.1497, 3.0335), (-.0552, -.1355, 3.0236)], .0036, .62),
         ([(-.1286, -.1266, 3.0229), (-.1072, -.1452, 3.0097), (-.0823, -.1322, 3.0233)], .0026, .42), ([(-.0089, -.1411, 3.0240), (-.0339, -.1540, 3.0103), (-.0552, -.1355, 3.0236)], .0026, .42),
         ([(-.0989, -.1447, 2.9173), (-.0858, -.1598, 2.9168), (-.0717, -.1660, 2.9167), (-.0565, -.1633, 2.9170), (-.0402, -.1518, 2.9179)], .0034, .62), ([(-.1080, -.1510, 3.0235), (-.1078, -.1510, 3.0235)], .0085, .30), ([(-.0347, -.1599, 3.0240), (-.0345, -.1599, 3.0240)], .0085, .30)]
def lines(P, p):
    k = np.zeros(len(p), 'f4')
    for L, w, a in LINES:
        L = np.array(L); d = np.full(len(p), 9.)
        for u, v in zip(L[:-1], L[1:]): e = v - u; t = np.clip((p - u) @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(p - u - t[:, None] * e, axis=1))
        k = np.maximum(k, a * P.ss(w * 2., w * .6, d))
    return k
def paint(P, name, s):
    p, n = s.p, s.n; N = P.noise; up = n[:, 2]; wall = P.ss(.75, .35, np.abs(up))
    if name == 'rosa_bust': c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, .15, .15); return P.lerp(c, P.C(.042, .045, .040), np.float32(.85)), np.clip(r - .05, .3, .95), m, h
    c, r, h = P.lioz(p, n, s.ao, s.small, s.sky, .5, .12); m = np.zeros(len(p), 'f4'); k, z0 = SOOT[name]; st, sm = N(p, .22, 3, 41, 5.), N(p, .035, 3, 42)
    run, fine = N(p, .055, 3, 44, 9.), N(p, .010, 2, 45)
    rain = P.ss(-.5, .8, up + .25 * st + .30 * run); high = P.ss(z0 - .60, z0 + .35, p[:, 2] + .16 * st + .12 * run); black = np.clip(k * (.62 * rain * (.30 + .70 * high) + .55 * high * P.ss(-1.2, 1.4, .5 * st + run)) * (1 + .22 * fine + .12 * sm), 0, .82) * P.ss(.10, .55, s.sky + .25)
    if name in ('garrett', 'martins'): black = np.maximum(black, .70 * P.ss(2.80, 2.92, p[:, 2]) * P.ss(-1.6, .6, .6 * run + .4 * sm + .8 * up))      # their heads are the darkest part (photos 255, 259)
    if name[:4] == 'rosa': deep = P.ss(.95, .45, s.small); breast = (P.ss(.25, .10, np.hypot(p[:, 0], p[:, 2] - 2.0)) * (n[:, 1] < -.5) if name == 'rosa_woman' else 0); black = np.clip(black + .35 * deep * high, 0, .85) * (1 - .6 * breast)
    c = P.lerp(c, P.C(.125, .125, .105) if name[:4] != 'rosa' else P.C(.150, .160, .110), black)      # a grey-black film, thick where the rain hits, running down in thin streaks
    c = P.lerp(c, P.C(.30, .29, .26), .28 * P.ss(.8, 1.9, N(p, .07, 3, 43, 9.)) * wall)      # soot and lichen on everything the rain hits, thin runs below
    if name == 'herculano': c = P.lerp(c, P.C(.13, .125, .105), lines(P, p))
    if name == 'rosa_stone':
        q = (n[:, 1] < -.6) & (p[:, 2] > 2.58) & (p[:, 2] < 3.08)
        if q.any(): a = np.zeros(len(p), 'f4'); a[q] = P.letters(p[q][:, 0], p[q][:, 2], WORDS, 900); c = P.lerp(c, P.C(.20, .18, .15), .6 * a); h = h - .003 * a
    return c * (1 - .30 * P.ss(.85, .30, s.small))[:, None], r, m, h
