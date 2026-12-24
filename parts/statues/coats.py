# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two bronze men in coats of the 19th century; faces invented, no portraits.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/coats.py [look] [names]    (0.7 GB, may run outside the queue)    -> cache/coat_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
bust: moustache, waistcoat and lapels, 0.95 m with its foot, for Praça do Príncipe Real (photos 5, 49). speaker: standing in a frock coat, one hand out, the other on a cloth over a block, 2.6 m with his plate, for São Bento (238).
Metres; origin = middle under the foot, front towards +x, +y to the viewer's right, z up. The pedestals belong to the zones."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, head, rid, bronze
from sdf import Field, V, smooth
import arch_out as O
F = np.float32
def dark(v, n, a): return np.clip(bronze(v, n, a) * V(.95, .86, .74), 4, 255)      # brown bronze, little green
def chest(t, e, b, Y0):
    """Shirt collar, cravat, waistcoat and two lapels on a breast whose front lies at y = Y0; b = height of the neck pit."""
    for s in (-1, 1): t([(s * .012, Y0 + .034, b + .015), (s * .045, Y0 + .040, b + .040), (s * .070, Y0 + .085, b + .052), (s * .050, Y0 + .150, b + .055)], [.024] * 4, [.009] * 4, .004)      # collar
    e((0, Y0 + .012, b + .004), (.026, .022, .020), .006)
    for s in (-1, 1): t([(s * .008, Y0 + .012, b), (s * .030, Y0 + .004, b - .035), (s * .022, Y0 - .002, b - .095)], [.012, .024, .016], [.009, .012, .008], .005)      # cravat
def bust(vox=.0040):
    f = Field((-.36, -.26, -.01), (.36, .24, .66), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; N = .47
    fold = lambda X, Y, Z, U: -F(.010) * rid(np.abs(X) * 22 - Z * 16 + .6) * np.clip(np.abs(X) * 7 - .7, 0, 1) - F(.010) * np.exp(-((np.abs(X) - F(.190)) / F(.007)) ** 2) * (Z > .19)      # pulls at the armpits, sleeve seam
    t([(0, .01, .08), (0, .005, .20), (0, .005, .32), (0, .015, .40), (0, .022, .455)], [.195, .226, .246, .205, .088], [.128, .140, .138, .110, .078], .02, 14, fold=fold)
    for s in (-1, 1): e((s * .205, .02, .310), (.072, .088, .105), .03); t([(s * .238, .02, .28), (s * .232, .02, .17)], [.052, .034], [.072, .055], .03)      # shoulders, cut arms
    e((0, -.125, .33), (.055, .040, .16), .012, True); e((0, -.092, .31), (.058, .030, .150), .006)      # opening with the waistcoat in it
    for z in (.20, .26, .32): e((0, -.124, z), (.008, .007, .008), .001)
    for s in (-1, 1):      # lapels: flat wings with a notch
        t([(s * .070, .050, N + .002), (s * .098, -.030, N - .020), (s * .100, -.092, N - .075), (s * .085, -.128, N - .135)], [.026, .034, .038, .030], [.011] * 4, .003); t([(s * .108, -.128, N - .135), (s * .078, -.146, N - .220), (s * .022, -.146, N - .330)], [.050, .044, .014], [.011, .011, .009], .003)
    chest(t, e, N - .02, -.105); t([(0, .025, N - .05), (0, .012, N + .04), (0, .004, N + .11)], [.062, .056, .054], [.060, .058, .058], .015)
    t([(0, .01, .22), (0, .008, .05)], [.150, .120], [.100, .085], .05, 8); box = np.maximum(np.maximum(np.abs(X) - F(.235), np.abs(Y - F(.005)) - F(.120)), np.maximum(-Z, Z - F(.095))); f.d = np.minimum(f.d, box).astype(F); f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
B = .07
def speaker(vox=.0052):
    f = Field((-.60, -.62, -.01), (.60, .36, 1.62), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; parts = []
    def cut(): parts.append(f.d.copy()); f.d[:] = 1
    leg = lambda q: lambda X, Y, Z, U: -F(.010) * rid(U[1] * 2 + U[0] * 9 + q) - F(.009) * rid(U[0] * 22 + 1.2 * np.sin(U[1])) * np.clip((U[0] - .65) * 4, .1, 1)
    for s, y, x in ((-1, -.075, -.100), (1, .015, .095)):
        t([(s * .075, .0, B + .90), (x * .95, y * .7, B + .68), (x, y * 1.2, B + .47), (x * 1.08, y * .8 + .02, B + .24), (x * 1.1, y * .8 + .03, B + .07)], [.108, .094, .078, .072, .074], [.112, .096, .082, .078, .084], .03, 12, fold=leg(s)); yy = y * .8 + .03; t([(x * 1.1, yy + .035, B + .035), (x * 1.2, yy - .07, B + .034), (x * 1.32, yy - .165, B + .022)], [.044, .046, .034], [.036, .034, .020], .008)
    cut()
    # frock coat: body and skirt to the knee, open in front
    seam = lambda X, Y, Z, U: -(F(.022) * rid(U[1] * 5 + .7 * np.sin(Z * 6)) + F(.006) * rid(U[1] * 11 + Z * 7)) * smooth(B + 1.0, B + .78, Z) - F(.010) * rid(np.abs(X) * 25 + Z * 20) * np.clip(np.abs(X) * 9 - .7, 0, 1) * smooth(B + .92, B + 1.05, Z) - F(.007) * np.exp(-((Z - F(B + .985)) / F(.006)) ** 2)
    t([(.0, .02, B + .50), (0, .015, B + .70), (0, .005, B + .90), (0, .0, B + 1.0), (0, -.005, B + 1.12), (0, .0, B + 1.24), (0, .010, B + 1.35), (0, .015, B + 1.42)], [.262, .238, .196, .172, .186, .198, .168, .075], [.196, .180, .150, .134, .140, .140, .110, .072], .02, 14, fold=seam); f.d = np.maximum(f.d, F(B + .47) + F(.012) * np.sin(X * 17) - Z).astype(F)
    f.d = np.maximum(f.d, np.where(Z < B + .97, np.minimum(F(.008) + F(.30) * np.clip(F(B + .97) - Z, 0, 1) - np.abs(X + F(.01)), F(-.045) - Y) * F(.9), -1)).astype(F)      # fronts fall apart below the waist
    f.d = np.maximum(f.d, np.where(Z < B + .60, -(f.d + F(.022)), -1)).astype(F)      # hollow hem
    for s in (-1, 1):
        for z in (.94, 1.00, 1.06): e((s * (.045 + .22 * (z - .98)), -.141 - .02 * (z > 1.0), B + z), (.010, .010, .010), .001)
        t([(s * .062, .050, B + 1.425), (s * .092, -.030, B + 1.400), (s * .094, -.088, B + 1.345), (s * .082, -.122, B + 1.29)], [.024, .030, .034, .028], [.010] * 4, .003); t([(s * .108, -.122, B + 1.29), (s * .080, -.148, B + 1.21), (s * .028, -.152, B + 1.10)], [.048, .044, .014], [.011, .011, .009], .003)
    e((0, -.095, B + 1.30), (.042, .040, .100), .006); chest(t, e, B + 1.385, -.105); t([(0, .025, B + 1.36), (0, .012, B + 1.46), (0, .004, B + 1.53)], [.060, .054, .052], [.058, .056, .056], .015); cut()
    slv = lambda X, Y, Z, U: -F(.013) * rid(U[0] * 18 + 1.4 * np.sin(U[1])) - F(.005) * rid(U[1] * 3 + U[0] * 7)
    def arm(s, E, H, d):
        E, H, d = V(*E), V(*H), V(*d); d = d / np.linalg.norm(d); t([(s * .160, .010, B + 1.315), tuple((V(s * .160, .010, B + 1.315) + E) / 2 + V(s * .014, 0, 0)), tuple(E), tuple((E + H) / 2), tuple(H)], [.074, .076, .068, .060, .052], [.076, .076, .068, .060, .052], .02, 14, fold=slv); t([tuple(H - d * .012), tuple(H + d * .022)], [.040, .040], k=.003)
        w = np.cross(d, V(0, 0, 1)); w /= np.linalg.norm(w); u = np.cross(w, d); c = H + d * .075; t([tuple(H + d * .03), tuple(c)], [.030, .040], [.020, .017], .008, up=u)
        for q in range(4): r = c + w * (.030 - .020 * q) + d * .010; t([tuple(r), tuple(r + d * (.036 - .004 * abs(q - 1.3)) - u * .006), tuple(r + d * (.062 - .006 * abs(q - 1.3)) - u * .022)], [.0105, .0100, .0078], k=.004)
        t([tuple(H + d * .040 + s * w * -.026), tuple(H + d * .070 + s * w * -.056 - u * .004), tuple(H + d * .098 + s * w * -.062 - u * .010)], [.013, .011, .008], k=.006)
    arm(1, (.285, -.04, B + 1.09), (.300, -.300, B + 1.045), (.25, -1, .10)); cut(); arm(-1, (-.262, .070, B + 1.08), (-.290, .000, B + .865), (-.10, -.55, -.62)); cut()
    # block at his right with a heavy cloth over it
    t([(-.315, .06, B + .80), (-.315, .06, B + .72), (-.32, .06, B + .40), (-.325, .06, B)], [.115, .135, .150, .175], [.130, .150, .165, .185], .02, 12, up=V(0, -1, 0), fold=lambda X, Y, Z, U: -(F(.030) * rid(U[1] * 4 + 1.0 * np.sin(Z * 5)) + F(.008) * rid(U[1] * 9 + Z * 7)) * np.clip((F(B + .80) - Z) * 5, 0, 1))
    t([(-.30, .04, B + .79), (-.31, -.085, B + .72), (-.32, -.120, B + .50), (-.33, -.150, B + .24)], [.105, .130, .135, .110], [.030, .036, .036, .022], .03, 14, up=V(0, -1, .2), fold=lambda X, Y, Z, U: -F(.018) * rid(X * 38 + 1.2 * np.sin(Z * 8)) - F(.005) * rid(X * 70 - Z * 9)); cut()      # one end of the cloth hangs down in front
    f.d = np.maximum(np.maximum(np.abs(X) - F(.43), np.abs(Y - F(.02)) - F(.30)), np.maximum(-Z, Z - F(B + .004))).astype(F); parts.append(f.d); d = parts[0]
    for p in parts[1:]: d = np.minimum(d, p)
    f.d = np.maximum(d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
MADE = ('bust', 'speaker')
def build(name, look):
    if name == 'bust': b, h, s, P, at = bust(), .95, 1.17, dark, V(0, -.030, .655); m = 7000
    else: b, h, s, P, at = speaker(), 2.6, 2.6 / 1.79, bronze, V(0, -.030, B + 1.575); m = 7000
    hd = head('moustache' if name == 'bust' else 'short', .58 if name == 'bust' else .53, False, 'combed', -.10 if name == 'bust' else .22, at)
    finish('coat_' + name, [(*b, m, 500 if name == 'bust' else 750), (*hd, 4000 if name == 'bust' else 3000, 200)], look, s, P, ((V(.8, -8, -.2), V(0, 0, h / 2), h * 1.12), (V(-7, -4, .6), V(0, 0, h / 2), h * 1.12), (V(3, 7, .6), V(0, 0, h / 2), h * 1.12), (V(-.5, -5, h * .75), V(0, 0, h * (.72 if name == 'bust' else .82)), h * (.6 if name == 'bust' else .45))))
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a in MADE] or MADE: build(n, 'look' in sys.argv)
