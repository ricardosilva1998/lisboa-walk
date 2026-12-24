# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the four men, painted with numpy by the tools of the King José; no photo in them: <python with numpy, pillow> parts/arch_men/paint.py [ww w e ee] -> tex/"""
import importlib.util, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('king_paint', HERE.parent / 'king_jose/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX, P.CACHE = HERE / 'tex', HERE / 'cache'; P.TEX.mkdir(exist_ok=True)
def stone_at(name, s):
    """White lioz as the arch's own sheet (mean e5ded0): one block a man, thin rain streaks, grey crust on tops and in deep folds (photos 407, 418)."""
    p, n = s.p, s.n; up, wall, N = n[:, 2], P.ss(.75, .3, np.abs(n[:, 2])), P.noise; k = 7 * 'ww w e ee'.split().index(name); c, r, h = P.lioz(p + k, n, s.ao, np.clip(1 - 2.4 * (1 - s.small), 0, 1), s.sky, .55, .10); c = c * P.C(1.12, 1.16, 1.27)
    run = P.ss(1., 2.1, N(p + k, .06, 3, 62, 14.) + .5 * N(p + k, .5, 2, 63)) * wall; c = P.lerp(c, P.C(.30, .275, .235), .34 * run)
    black = P.ss(.3, .85, up) * P.ss(.4, 1.6, N(p + k, .09, 4, 64) + .6 * N(p + k, .02, 2, 65)); fold = P.ss(.84, .42, s.small + .04 * N(p + k, .05, 2, 66)); return P.lerp(c, P.C(.19, .17, .14), np.clip(.40 * black + .45 * fold, 0, .7)), r, np.zeros(len(p), 'f4'), h
save_ = P.save; P.save = lambda name, a, q=88, half=False: save_(name, a, q - 12, half)
P.shade = lambda s: (P.edges(s) * (1 - .42 * (1 - s.ao)) * (1 - .22 * (1 - s.small))) ** 1.6      # pale stone needs its hollows darker: the walk has no light bounced between surfaces
P.figure_at = stone_at
if __name__ == '__main__':
    for k in sys.argv[1:] or ['ww', 'w', 'e', 'ee']: P.figure(k)
