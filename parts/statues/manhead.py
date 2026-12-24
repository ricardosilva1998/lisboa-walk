# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A grown man's head for bronzes and stone figures, invented, nobody's portrait: the good face of `women.greek_face` with skull, whole ears, heavier brow, nose, jaw and neck; beard as wished.
field(h, beard): beard '' none, 'moustache', 'short' (rounded full beard with moustache), 'long' (falls to the breast). Units of greek_face: origin between the eyes, x to his left, y back, z up; chin -.24, crown .215, neck to -.42.
Scale .52 for a man of 1.75 m. Keep it a piece of its own on this fine grid (a body's 4 mm grid melts the eyes): `join`. room: more grid round it for a hat."""
import numpy as np, women
from sdf import Field, ell, tube, V
F = np.float32
def field(h=.0034, beard='', hair=True, room=0.):
    f = Field((-.20 - room, -.17 - room, -.50 if beard == 'long' else -.43), (.20 + room, .33 + room, .26 + room), h); women.greek_face(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; rid = lambda a: F(1) - np.abs(np.sin(a))
    t = lambda P, w, k=.012, sub=False, th=None, n=8, up=None, disp=None: f.add(tube([V(*p) for p in P], np.asarray(w, float), None if th is None else np.asarray(th, float), up, n=n, info=disp is not None), k, sub, disp); e = lambda c, r, k=.02, sub=False, disp=None: f.add(ell(V(*c), V(*r)), k, sub, disp)
    e((0, .108, .058), (.127, .168, .158), .03); e((0, .045, .105), (.098, .092, .088), .05)      # skull, forehead
    t([(0, .10, -.08), (0, .105, -.22), (0, .115, -.33), (0, .13, -.52)], [.092, .096, .104, .125], .04)      # neck
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]
        t(S((.090, .070, -.120), (.080, .025, -.172), (.045, -.022, -.212)), [.030, .032, .028], .04)      # jaw, clear but inside the cheeks
        t(S((.014, -.050, .030), (.046, -.049, .040), (.084, -.026, .034), (.104, .004, .012)), [.009, .012, .010, .005], .012); t(S((.024, -.050, .034), (.052, -.051, .044), (.088, -.026, .036)), [.004, .006, .003], .005, disp=lambda X, Y, Z, U: -.002 * rid(U[0] * 140))      # brow and eyebrow
        t(S((.030, -.060, -.082), (.050, -.050, -.108), (.058, -.040, -.138)), [.002, .0045, .002], .014, True); t(S((.030, -.046, -.024), (.056, -.044, -.030), (.082, -.026, -.022)), [.002, .003, .002], .008, True)      # fold beside the mouth, under the eye
        f.add(ell(V(s * .134, .098, -.030), V(.012, .034, .052), np.stack([V(1, -s * .45, 0) / 1.0966, V(s * .45, 1, 0) / 1.0966, V(0, 0, 1)], 1)), .006); e((s * .149, .088, -.024), (.013, .018, .032), .005, True); e((s * .134, .078, -.040), (.006, .008, .010), .004); e((s * .126, .080, -.072), (.010, .014, .014), .006)      # ear with its hollow and lobe
        t(S((.045, .055, -.235), (.030, .040, -.310), (.012, .030, -.385)), [.010, .014, .010], .03)      # neck muscle
    e((0, -.080, -.062), (.0185, .017, .0155), .012); t([(0, -.056, .022), (0, -.070, -.018), (0, -.082, -.048)], [.010, .012, .014], .012); e((0, .024, -.300), (.018, .020, .026), .03)      # stronger nose, throat
    if hair: f.add(ell(V(0, .128, .030), V(.129, .152, .150)), .006, disp=lambda X, Y, Z, U: np.where((Y > .062 - .25 * np.clip(Z - .06, -.1, .1)) & (Z > -.105 + .25 * np.clip(.16 - Y, 0, 1)), -.0075 * rid(X * 78 + 34 * Z + 2.2 * np.sin(Y * 38)), F(.03)))      # short combed hair, clear of the ears
    lock = lambda P, w, g=0., fl=.7, k=.006: t(P, w, k, th=np.array(w) * fl, n=10, up=V(0, -1, .1), disp=lambda X, Y, Z, U: -.0032 * rid(U[1] * 2.5 + U[0] * 30 + g))
    if beard:
        for s in (-1, 1): lock([(s * .003, -.076, -.094), (s * .026, -.074, -.102), (s * .052, -.056, -.116), (s * .064, -.042, -.132)], [.011, .015, .011, .004], s)
    if beard in ('short', 'long'):
        L = 1.9 if beard == 'long' else 1.
        for s in (-1, 1):
            for i, (x, y, z) in enumerate(((.106, .050, -.075), (.098, .020, -.115), (.082, -.010, -.145), (.058, -.034, -.160), (.030, -.050, -.168), (.008, -.056, -.170))): l = (.055, .070, .080, .088, .095, .100)[i] * L; lock([(s * x, y, z + .02), (s * (x * .96), y - .016, z - l * .45), (s * x * (.80 - .1 * (L > 1)), y - .010 - .012 * (L > 1), z - l)], [.020, .027, .008], i * 1.7 + s, .85, .010)
        e((0, .010, -.205), (.066, .055, .045), .02)
    return f
def join(body, head, m, mh):
    """Body and head, each (v, f, n, col) and closed, thinned apart (the face needs the finer mesh) and laid into one: the neck simply stands in the collar. Returns v, f, n, col."""
    import arch_out as O; P = []
    for (v, t, n, c), k in ((body, m), (head, mh)): lv, lf, i = O.reduce(v, t, k); P.append((lv, lf, n[i], c[i]))
    return np.concatenate([P[0][0], P[1][0]]), np.concatenate([P[0][1], P[1][1] + len(P[0][0])]), np.concatenate([P[0][2], P[1][2]]), np.concatenate([P[0][3], P[1][3]])
if __name__ == '__main__':
    import sys, arch_out as O, pathlib; D = pathlib.Path(__file__).resolve().parent / 'cache/manhead_look'; D.mkdir(exist_ok=True)
    for i, b in enumerate(('moustache', 'short', 'long')):
        v, q = field(beard=b).mesh(); tr = O.tris(q); v, tr = O.main_pieces(v, tr, .002)[:2]; print(b, 'closed', O.closed(tr), v.min(0).round(2), v.max(0).round(2))
        for j, c in enumerate((V(-.2, -3, .1), V(-2, -2.2, .1), V(-3, .3, .1))): O.picture(D / f'{i}{j}.png', v, tr, c, V(0, .08, -.10), .75, 420, 1.)
