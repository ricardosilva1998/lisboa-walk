# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the memorial, painted with numpy by the tools of the King José and the Pombal figures; no photo and no scan in them: python3 parts/monument/one.py zsh parts/pombal/bp.sh ../memorial/paint.py [top giants body steps] -> tex/"""
import importlib.util, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE))
_s = importlib.util.spec_from_file_location('pombal_paint', HERE.parent / 'pombal/paint.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); P = Q.P; P.TEX, P.CACHE = HERE / 'tex', HERE / 'cache'; (HERE / 'tex').mkdir(exist_ok=True)
def metal(name, p):
    sys.modules.pop('body', None); sys.path[:] = [str(HERE)] + [x for x in sys.path if x != str(HERE)]      # parts/statues has a body.py too
    if name == 'body': import body; return body.BRONZE(p)
    if name == 'top': import patria; return patria.WREATH(p)
    return np.zeros(len(p), bool)
def figure_at(name, s):
    """White-cream lioz of 1931, much cleaner than the older statues (photos 263, 275); warm stains on faces turned away from the rain; dark green bronze."""
    p, n = s.p, s.n; c, r, h = P.lioz(p, n, s.ao, np.clip(1 - 1.8 * (1 - s.small), 0, 1), s.sky, .42, .08); c = c * P.C(1.03, 1.03, 1.05)
    warm = P.ss(.2, 1.6, P.noise(p, .5, 3, 81) + .5 * P.noise(p, .1, 3, 82)) * P.ss(.4, -.2, n[:, 2]); c = P.lerp(c, P.C(.60, .47, .34), .22 * warm); m = np.zeros(len(p), 'f4')
    if name == 'body':      # pecked faces: fine tool marks on the flat stone (275)
        h = h + .0011 * P.noise(p, .022, 2, 83)
    k = metal(name, p)
    if k.any(): cb, rb, mb, hb = P.bronze(p[k], n[k], s.ao[k], s.small[k], s.sky[k], np.full(int(k.sum()), .62, 'f4')); c[k], r[k], m[k], h[k] = cb * (P.C(1.25, .78, .45) if name == 'top' else P.C(.62, .72, .62)), rb - .1, mb, hb      # the wreath is brown (275, 263), the palms are green-black
    return c, r, m, h
def steps(n=1024, m=2.4):
    """Slabs of the steps, 2.4 m a tile: 1.2 x .8 m blocks in a running bond, each its own tone, thin dark joints, pecked faces, rain runs."""
    y, x = np.mgrid[:n, :n].astype('f4') * m / n; row = np.floor(y / .8); u = x + .6 * (row % 2); col = np.floor(u / 1.2) % 2; tone = np.modf(np.abs(np.sin(row * 12.9 + col * 78.2) * 43758.5))[0]; e = np.minimum(np.minimum(u % 1.2, 1.2 - u % 1.2), np.minimum(y % .8, .8 - y % .8)); mid, sm, gr = P.cloud(n, 1.2, 5, 91), P.cloud(n, 1., 26, 92), P.cloud(n, .5, 90, 93)
    c = np.ones((n, n, 3), 'f4') * P.C(.640, .590, .500) * (1 + .09 * (tone - .5) + .035 * mid + .03 * sm + .04 * gr)[..., None]; c = P.lerp(c, P.C(.36, .33, .28), .45 * P.ss(.7, 2.4, P.cloud(n, 1.4, 3, 94) + .4 * sm)); j = P.ss(.007, .003, e + .001 * sm); c = P.lerp(c, P.C(.17, .15, .12), .7 * j); h = .0007 * gr + .0004 * sm - .003 * j
    P.save('steps_c', P.srgb(c), 90); P.save('steps_n', P.bumps(h, m / n), 80); P.save('steps_r', np.stack([0 * h + 1, np.clip(.84 + .04 * sm, 0, 1), 0 * h], 2), 80, True)
Q.BRONZE = (); P.figure_at = figure_at
if __name__ == '__main__':
    for k in sys.argv[1:] or ['top', 'giants', 'body', 'steps']: steps() if k == 'steps' else P.figure(k)
