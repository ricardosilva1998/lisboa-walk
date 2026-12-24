# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the Pombal figures, painted with numpy by the tools of the King José; no photo and no scan in them: python3 tools/slot.py <python with numpy, pillow> parts/pombal/paint.py [name ...] -> tex/"""
import importlib.util, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('king_paint', HERE.parent / 'king_jose/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX, P.CACHE = HERE / 'tex', HERE / 'cache'
def figure_at(name, s):
    """Bronze of 1934 (photos 692, 854): dark brown-green, blue-green on shoulders, heads and wherever rain lies; hardly any bare brown."""
    p, n = s.p, s.n; low = P.ss(3.2, .8, p[:, 2]); c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, .52 + .22 * low - .34 * P.ss(.25, .75, n[:, 2]), np.full(len(p), -.6, 'f4'))
    return c, np.clip(r - .20, .32, .8), np.clip(m + .30, 0, .7), h      # waxed: the photos show clear lights on it
def stone_at(name, s):
    """Pale limestone of 1934 (photos 856, 859): cleaner than the King José, grey-black only where rain never washes."""
    p, n = s.p, s.n; up, wall, N = n[:, 2], P.ss(.75, .3, np.abs(n[:, 2])), P.noise; c, r, h = P.lioz(p, n, s.ao, np.clip(1 - 2.4 * (1 - s.small), 0, 1), s.sky, .80, .06)
    c = c * P.C(1.03, 1.06, 1.17)      # as pale and cool as the avenue's pedestal under it
    q = p / P.C(1.45, 1.45, .92) + P.C(.31, .17, .4); row = np.floor(q[:, 2]); q[:, 0] += .37 * row; k = np.floor(q); f = np.abs(q - k - .5).max(1); rnd = lambda a: np.modf(np.abs(np.sin(k @ np.array([12.99, 78.23, 37.72]) + a) * 43758.5))[0].astype('f4')      # the groups are built of blocks: each a little warmer or greyer
    t = rnd(1.); c = c * (1 + .11 * (rnd(2.) - .5))[:, None] * P.lerp(np.broadcast_to(P.C(1.05, 1., .90), p.shape), P.C(.96, .98, 1.), t); c = P.lerp(c, P.C(.20, .18, .15), .38 * P.ss(.4925, .4985, f) * P.ss(-.6, .8, N(p, .5, 2, 61)))
    run = P.ss(.9, 2.0, N(p, .07, 3, 62, 14.) + .5 * N(p, .5, 2, 63)) * wall; c = P.lerp(c, P.C(.23, .21, .18), .42 * run)      # thin rain streaks
    black = P.ss(.25, .8, up) * P.ss(.35, 1.5, N(p, .08, 4, 64) + .6 * N(p, .02, 2, 65)); fold = P.ss(.86, .45, s.small + .04 * N(p, .05, 2, 66)); c = P.lerp(c, P.C(.150, .125, .092), np.clip(.36 * black + .46 * fold, 0, .7))      # black crust on tops (hats, manes, backs: 856) and in the folds
    return c, r, np.zeros(len(p), 'f4'), h
save_ = P.save; P.save = lambda name, a, q=88, half=False: save_(name, a, q - 14, half)      # 8 MB for the whole monument
P.shade = lambda s: (P.edges(s) * (1 - .42 * (1 - s.ao)) * (1 - .22 * (1 - s.small))) ** (1 if s.name in BRONZE else 1.55)      # pale stone needs its hollows darker: the walk has no light bounced between surfaces
BRONZE = ('marques', 'minerva'); P.figure_at = lambda name, s: (figure_at if name in BRONZE else stone_at)(name, s)
if __name__ == '__main__':
    for k in sys.argv[1:] or ['marques']: P.figure(k)
