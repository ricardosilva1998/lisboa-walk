# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Colours of Eça de Queirós: the whole monument, rock too, wears one grey-green skin with pale streaks (photos 1438, 1474)."""
import numpy as np
HAND = [('Sobre a nudez forte da verdade', 1.50, -.02, .52, .125), ('o manto diaphano da phantasia', 1.42, -.05, .375, .125)]; PRINT = [('EÇA DE QUEIROZ', .60, .50, .235, .070), ('1845', .11, -.27, .90, .042), ('1900', .11, -.10, .90, .042)]
def written(P, u, v, lines):
    """The two lines in thin handwriting: the same tool with another font."""
    old = P.ImageFont.truetype; P.ImageFont.truetype = lambda path, size: old('/System/Library/Fonts/Supplemental/SnellRoundhand.ttc', size)
    try: return P.letters(u, v, lines, 500)
    finally: P.ImageFont.truetype = old
# the two heads at rest, from `frames` of group.py: point between the eyes, and what one metre left, back and up in the head is here; hair line: height above the eyes, how far back
HEADS = dict(truth=((-.4395, -.0863, 3.2497), ((.6136, -.8235, -.9515), (1.2491, .5266, .3498), (.1521, -1.0023, .9655)), (-.060, -.030, .014, .021, .032, .050, .068, .082, .095), (.112, .108, .098, .050, .045, .034, .020, .010, .004), (.098, .120, .150, .180), (-.010, -.034, -.056, -.068)),
    writer=((-.373, .0497, 3.534), ((1.3077, .6074, -.3194), (-.6862, 1.1568, -.6097), (-.0006, .6883, 1.3066)), (-.080, -.040, .002, .013, .036, .050, .066, .084, .100), (.120, .110, .108, .061, .053, .047, .038, .022, .014), (.098, .120, .150, .180), (-.060, -.075, -.085, -.090)))
def head(P, name, s, c):
    """Faces with a calm even skin, hair darker, hollows darkest: both heads are always seen in shade."""
    o, M, z0, y0, y1, z1 = HEADS[name]; x, y, z = np.linalg.inv(np.array(M)) @ (s.p - np.array(o)).T; near = P.ss(.150, .125, np.sqrt(x ** 2 + (y - .07) ** 2 + z ** 2)) * P.ss(-.105, -.085, z - .35 * np.maximum(y - .02, 0) * (name == 'writer')); k = near > 0
    if not k.any(): return c
    hair = P.ss(-.002, .004, y - np.interp(z, z0, y0)) * np.maximum(P.ss(.0, .010, z - np.interp(y, y1, z1)), z > .020) * near; a, b = np.percentile(s.small[k], (12, 70)); deep = P.ss(b, a, s.small) * near; lip = near * (name == 'writer') * P.ss(.004, -.004, np.abs(z + .068 - .0 * y) - .012) * P.ss(.056, .046, np.abs(x)) * (y < .012); f = np.float32
    c = P.lerp(c, P.C(.122, .166, .148) * (1 + .06 * P.noise(s.p, .05, 3, 91))[:, None], (.80 * near).astype(f)); return (c * (1 - .42 * hair)[:, None] * (1 - .35 * lip)[:, None] * (1 - (.24 + .44 * hair) * deep)[:, None]).astype(c.dtype)
def paint(P, name, s):
    p, n = s.p, s.n; c, r, m, h = P.bronze(p, n, s.ao, s.small, s.sky, 0., 0.); N = P.noise; up = n[:, 2]; f = np.float32
    c = P.lerp(c, P.C(.110, .140, .125) * (1 + .12 * N(p, .10, 3, 71))[:, None], f(.45)); st, fine = N(p, .10, 3, 72, 12.), N(p, .035, 3, 78, 16.); wall = P.ss(.8, .4, np.abs(up))
    c = P.lerp(c, P.C(.035, .044, .040), .55 * P.ss(.3, 1.6, .7 * st + .5 * fine) * wall); c = P.lerp(c, P.C(.24, .30, .265), .60 * P.ss(.45, 1.6, N(p, .09, 3, 79, 9.) + .9 * up) * P.ss(.5, .9, s.small))      # greyer than the king: black runs and pale lines where rain comes down
    if name in ('rock', 'slab'):
        c = P.lerp(c, P.C(.125, .140, .115) * (1 + .16 * N(p, .18, 4, 73) + .12 * N(p, .02, 2, 74))[:, None], f(.55)); m = m * .3; r = np.clip(r + .15, 0, .95); h = h + .0025 * N(p, .05, 3, 75) + .0012 * N(p, .015, 2, 76); low = P.ss(.40, .10, p[:, 2]); c = P.lerp(c, P.C(.055, .062, .042), .5 * low * P.ss(-.8, .8, N(p, .12, 3, 77)))
    if name == 'rock':
        k = (n[:, 1] < -.45) & (p[:, 2] < 1.0) & (p[:, 1] < -.5); a = np.zeros(len(p), 'f4')
        if k.any(): u, v = p[k][:, 0], p[k][:, 2]; a[k] = np.maximum(written(P, u, v, HAND), P.letters(u, v, PRINT, 500))
        c = P.lerp(c, P.C(.014, .016, .013), .85 * a); h = h - .004 * a
    if name == 'slab': c = P.C(.200, .205, .185) * (1 + .05 * N(p, .5, 3, 80) + .07 * N(p, .09, 3, 81) + .07 * N(p, .02, 2, 82))[:, None] * (1 - .15 * P.ss(.6, 1.7, N(p, .25, 4, 83)))[:, None]; h = .0008 * N(p, .03, 2, 84); m = m * 0; r = r * 0 + .9      # plain weathered concrete
    if name in HEADS: c = head(P, name, s, c)
    return c * (P.C(1.22, 1.14, 1.04) if name in ('writer', 'truth') else P.C(1.22, 1.12, 1.0)), r, m, h      # the walk's sky light is blue: warmed as the king's bronze, but not darkened: the sun stands behind him, his front is always in shade
