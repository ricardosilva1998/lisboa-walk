# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bronze of the four southern statues: Bolívar and the garland nearly black, the woman dark with pale rain marks (photo 274), O'Higgins brown with grey-green on the embroidery (203), Chopin polished black (251)."""
import json, pathlib
import numpy as np
# thin lids and mouths do not survive the light mesh: the dirt that sits in them, as lines on the finished heads (cache/*_lines.py); seen along the direction into the face, so depth does not matter
LINES = json.loads((pathlib.Path(__file__).parent / 'lines.json').read_text())
def features(P, name, p, n, c):
    J = LINES.get(name)
    if not J: return c
    d = np.array(J['into']); flat = lambda q: q - np.outer(q @ d, d); q0 = np.concatenate([l['p'] for l in J['lines']]); near = (np.linalg.norm(p - q0.mean(0), axis=1) < .16 * J.get('size', 1)) & (n @ d < .1); q = flat(p[near]); k = {t: np.zeros(len(q), 'f4') for t in ('pale', 'dark')}
    for l in J['lines']:
        L = flat(np.array(l['p'])); r = np.full(len(q), 9.)
        for u, v in zip(L[:-1], L[1:]): e = v - u; t = np.clip((q - u) @ e / max(e @ e, 1e-12), 0, 1); r = np.minimum(r, np.linalg.norm(q - u - t[:, None] * e, axis=1))
        k[l['tone']] = np.maximum(k[l['tone']], l['a'] * P.ss(l['w'] * 1.7, l['w'] * .6, r))
    m = c[near]; m = P.lerp(m, np.minimum(m.mean(0) * 2.1, .5), k['pale'].astype('f4')); m = P.lerp(m, m.mean(0) * .16, k['dark'].astype('f4')); c = c.copy(); c[near] = m; return c
BASE = dict(woman=(.135, .140, .112), garland=(.060, .065, .052), chagas=(.125, .122, .092), bolivar=(.080, .072, .053), ohiggins=(.128, .076, .050), chopin=(.034, .035, .036))
PALE = dict(woman=((.330, .310, .250), .75), garland=((.085, .085, .072), .25), chagas=((.270, .275, .215), .50), bolivar=((.170, .172, .130), .50), ohiggins=((.200, .190, .150), .42), chopin=((.080, .082, .084), .30))      # what the rain leaves: colour, strength
def paint(P, name, s):
    p, n = s.p, s.n; N = P.noise; up = n[:, 2]; c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, .15, .15); st, fine, big, gr = N(p, .11, 3, 51, 8.), N(p, .03, 3, 52, 12.), N(p, .30, 3, 53), N(p, .012, 2, 54)
    c = P.lerp(c, P.C(*BASE[name]) * (1 + .13 * N(p, .07, 3, 55) + .08 * gr)[:, None], np.float32(.90)); col, k = PALE[name]
    rain = P.ss(.15, 1.5, 1.1 * up + .55 * st + .35 * fine + .35 * big + .9 * (s.sky - .45)) * P.ss(.45, .95, s.small); c = P.lerp(c, P.C(*col) * (1 + .10 * gr)[:, None], k * rain)
    if name == 'ohiggins': c = P.lerp(c, P.C(.150, .175, .145), .40 * P.ss(.92, .72, s.small) * P.ss(.2, .6, s.sky + .3))      # grey-green in the embroidery and the curls
    if name == 'woman': c = P.lerp(c, P.C(.245, .200, .150), .30 * P.ss(.7, 1.7, N(p, .22, 3, 56, 2.)) * (p[:, 2] < 1.9))      # reddish worn patches of the skirt
    if name == 'woman': c = P.lerp(c, P.C(.350, .325, .265), .55 * P.ss(-.6, .9, big + .5 * st) * P.ss(.6, .95, s.small) * P.ss(1.75, 1.55, p[:, 2]) * P.ss(.95, 1.05, p[:, 2]))      # the pale skirt
    c = c * (1 - (.60 if name != 'chopin' else .45) * P.ss(.86, .35, s.small))[:, None]
    c = features(P, name, p, n, c)
    if name == 'chopin': return c, np.clip(.30 + .10 * rain + .05 * gr, .22, .6), np.full(len(p), .25, 'f4'), h * .3
    return c, np.clip(r - .16 + .12 * rain, .32, .9), m * .6, h
