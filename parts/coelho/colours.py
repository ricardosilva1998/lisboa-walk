# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Colours of the Eduardo Coelho monument: dark bronze with little green (photos 751, 1221), white lioz with grey runs (1224, 1225). The newspaper's name on the front is left out: it still exists."""
import numpy as np
BACK = [('A', .055, 0, 2.605, .070), ('EDUARDO  COELHO', .67, 0, 2.485, .075)]; DATES = [('23 - IV - 1835', .30, 0, 2.405, .045), ('14 - V - 1889', .30, 0, 2.340, .045)]
STONE = ('base', 'foot', 'shaft', 'capital')
def paint(P, name, s):
    p, n = s.p, s.n; N = P.noise; up = n[:, 2]; wall = P.ss(.75, .35, np.abs(up))
    if name in STONE:
        c, r, h = P.lioz(p, n, s.ao, s.small, s.sky, .75 if name == 'capital' else .55, .10); m = np.zeros(len(p), 'f4')
        run = P.ss(.7, 1.9, N(p, .10, 3, 41, 12.) + .5 * N(p, .03, 3, 42, 18.)) * wall; c = P.lerp(c, P.C(.33, .33, .31), .40 * run)      # rain runs under every ledge
        if name == 'base': c = P.lerp(c, P.C(.30, .285, .25), .38 * P.ss(-.4, 1.2, N(p, .5, 4, 43) + .6 * N(p, .02, 3, 44)) * P.ss(.5, .9, up)); c = P.lerp(c, P.C(.20, .21, .15), .45 * P.ss(.10, -.25, p[:, 2] + .06 * N(p, .15, 3, 45)))      # worn, speckled top; green foot in the bed
        if name in ('base', 'foot', 'shaft'):      # shelly lioz: dark specks, joints of the blocks (photos 1225, 1226)
            spot = P.ss(1.5, 2.3, N(p, .022, 2, 46)) * P.ss(-1.2, 1., N(p, .35, 3, 47)) * (1.0 if name == 'base' else .5); c = P.lerp(c, P.C(.22, .205, .175), .55 * spot); h = h - .0012 * spot
        if name == 'base':
            x, y, z = p.T; flat = z < .47; top = flat & (up > .6); side = flat & (np.abs(n[:, 0]) > .6); front = flat & (np.abs(n[:, 1]) > .6); J = np.full(len(p), 9., 'f4')
            for v in (-1.25, .0, 1.25): J = np.where(top | front, np.minimum(J, np.abs(x - v)), J); J = np.where(top | side, np.minimum(J, np.abs(y - v)), J)
            J = np.where(~flat & (z < .82), np.minimum(np.where(np.abs(x) > .7, np.abs(np.abs(y) - .43), 9), np.where(np.abs(y) > .7, np.abs(np.abs(x) - .42), 9)), J); gap = P.ss(.007, .002, J); c = P.lerp(c, P.C(.16, .15, .125), .70 * gap); h = h - .003 * gap
            tool = np.where(front | side, np.sin(x * 420 * (np.abs(n[:, 1]) > .6) + y * 420 * (np.abs(n[:, 0]) > .6)), 0).astype('f4'); h = h + .0007 * tool; c = c * (1 + .035 * tool)[:, None]      # upright tooling on the front
            under = P.ss(.06, .0, np.abs(z - .47)) * (~flat | top) * P.ss(.45, .60, z + .12); c = P.lerp(c, P.C(.17, .175, .13), .45 * under * P.ss(-.8, .8, N(p, .09, 3, 48)))      # dirt under the edge of the cushion
        if name == 'shaft':
            k = (n[:, 1] > .6) & (p[:, 2] > 2.28) & (p[:, 2] < 2.74)
            if k.any(): a = np.zeros(len(p), 'f4'); b = a.copy(); u, v = -p[k][:, 0], p[k][:, 2]; a[k] = P.letters(u, v, BACK, 900); b[k] = P.letters(u, v, DATES, 900); c = P.lerp(P.lerp(c, P.C(.020, .020, .018), .92 * a), P.C(.30, .28, .24), .45 * b); h = h - .003 * np.maximum(a, b)
        return c, r, m, h
    c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, .15, .15); st, fine = N(p, .10, 3, 51, 9.), N(p, .03, 3, 52, 14.)
    dark = P.C(.082, .090, .076) if name != 'bust' else P.C(.088, .108, .096); c = P.lerp(c, dark * (1 + .12 * N(p, .07, 3, 53) + .08 * N(p, .015, 2, 54))[:, None], np.float32(.82 if name != 'bust' else .68))
    c = P.lerp(c, P.C(.190, .245, .205), .50 * P.ss(.5, 1.6, .9 * up + .5 * st + .3 * fine) * P.ss(.5, .95, s.small)); c = c * (1 - .55 * P.ss(.85, .35, s.small))[:, None]      # green only where rain lies; hollows dark; the rest light enough to read in the shade of the trees
    return c * P.C(1.10, 1.02, .92), np.clip(r - .13, .28, .95), m, h
