# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fountain mask of the Palácio das Necessidades: angry man's face blowing water, ivy wreath, shell hood reaching over the forehead with a crest above, a fish head on each side, scrolls under the chin, ribbed cushions on a moulded foot; one kind, four places round the obelisk. Photos: necessidades-107 (front), 179 (side), 192.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/mask_necessidades.py [look]    -> cache/mask_necessidades{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle under the foot, front (the face) towards +x, z up; 2.9 m high. The water leaves the dark pipe in the mouth at about (0.90, 0, 1.14)."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, manhead
from albuquerque import tool, finish, rid, stone
from sdf import Field, V
F = np.float32
def face():
    f = manhead.field(.0042, room=.05); t, e = tool(f)
    for s in (-1, 1):
        e((s * .062, -.030, -.090), (.054, .050, .050), .034)      # blown-out cheeks
        t([(s * .010, -.068, .030), (s * .040, -.076, .047), (s * .074, -.056, .068), (s * .108, -.012, .058)], [.017, .022, .020, .010], k=.010)      # brows: low and thick at the nose, rising outwards
        t([(s * .009, -.074, .066), (s * .012, -.082, .030)], [.007, .005], k=.006, sub=True)      # frown between them
        e((s * .055, .004, 0), (.038, .038, .034), .003); e((s * .052, -.036, .001), (.0105, .010, .0110), .002, True); t([(s * .022, -.036, .010), (s * .054, -.050, .021), (s * .092, -.022, .010)], [.006, .009, .006], k=.005); t([(s * .024, -.034, -.010), (s * .054, -.043, -.023), (s * .090, -.020, -.008)], [.005, .007, .005], k=.005)
        t([(s * .034, -.085, -.052), (s * .040, -.076, -.078)], [.005, .004], k=.010, sub=True)
    e((0, -.050, -.192), (.052, .042, .036), .02); t([(.030 * math.cos(a), -.092, -.126 + .024 * math.sin(a)) for a in np.linspace(0, 6.283, 13)], [.014] * 13, k=.008); e((0, -.10, -.126), (.020, .050, .013), .004, True)
    g = np.random.default_rng(5); near = V(0, .108, .058)
    for i in range(95):      # ivy leaves: a thick wreath low on the forehead
        a, z = g.uniform(-2.5, 2.5), g.uniform(.085, .175); n = V(math.sin(a), -math.cos(a), g.uniform(.0, .7)); n /= np.linalg.norm(n); p = near + V(.150 * math.sin(a), -.172 * math.cos(a), 0) * (1.02 - .8 * max(0, z - .13)); p[2] = z; u = np.cross(n, V(0, 0, 1)); u /= np.linalg.norm(u); b = g.uniform(0, 6.283); d = u * math.cos(b) + np.cross(n, u) * math.sin(b); l = g.uniform(.026, .038)
        t([p - d * l + n * .004, p - d * l * .2 + n * .018, p + d * l * .4 + n * .020, p + d * l * 1.2 + n * .008], [.008, l * .85, l * .70, .004], [.005, .010, .010, .003], k=.002, n=6, up=n)
    for i in range(16): a = (i - 7.5) * .16; e((.078 * math.sin(a * 1.2), -.050 + .05 * abs(a), -.225 + .035 * abs(a) + .010 * (i % 2)), (.015, .016, .019), .004)      # short beard curls
    f.d = np.maximum(f.d, F(-.250) - f.ax[2][None, None]).astype(F); v, q = f.mesh(); v, tr = O.main_pieces(v, O.tris(q), .002)[:2]; return v * V(3.35, 2.75, 2.42) + V(0, -.52, 1.445), tr
def pipe():
    f = Field((-.12, -1.10, 1.0), (.12, -.60, 1.28), .006); t, e = tool(f); up = V(0, 0, 1); t([(0, -.66, 1.14), (0, -.87, 1.14)], [.040, .040], k=.002, up=up); t([(0, -.85, 1.14), (0, -.90, 1.14)], [.052, .052], k=.002, up=up); t([(0, -.80, 1.14), (0, -.95, 1.14)], [.026, .026], k=.002, sub=True, up=up); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .0)[:2]
def block():
    f = Field((-1.34, -1.10, -.02), (1.34, 1.02, 3.02), .0125); t, e = tool(f); M = lambda s, *P: [(s * x, y, z) for x, y, z in P]
    rib = lambda n, a=.024: lambda X, Y, Z, U: -F(a) * rid(U[1] * n + U[0] * 2)
    hollow = lambda X, Y, Z, U: F(.052) * np.exp(-(np.cos(U[1]) / F(.60)) ** 2) - F(.018) * rid(U[1] * 3 + U[0] * 5) - F(.018) * rid(U[0] * 9)      # leaf: rolled rims, sunk middle, wavy edge
    def leaf(P, w, th=.40, up=V(0, -1, .15), k=.02): t(P, w, np.array(w) * th, k, 14, up=up, fold=hollow)
    t([(0, .0, 0), (0, .0, .08), (0, .0, .12), (0, .0, .22), (0, .0, .30)], [1.30, 1.30, 1.18, 1.22, 1.16], [.95, .95, .85, .88, .84], .012, 20); f.d = np.maximum(f.d, f.ax[2][None, None] - F(.30)).astype(F)
    e((0, .22, 1.20), (.60, .64, .98), .05); e((0, .12, .62), (.92, .70, .42), .06); e((0, .0, 1.10), (.46, .42, .62), .05); e((0, .25, 1.95), (.44, .52, .55), .05)      # one solid mass from face to back
    a = np.linspace(-1.15, 4.29, 41); t([(1.06 * math.cos(b), .70 * math.sin(b) + .02, .42) for b in a], [.17] * 41, [.14] * 41, .015, 80, up=V(0, 0, 1), fold=lambda X, Y, Z, U: -F(.030) * rid(np.arctan2(Y * F(1.5), X) * 17 + (Z - F(.42)) * 5))      # ribbed cushion
    for s in (-1, 1):
        side = V(s, 0, .25)
        # fish: big head looking outwards, thick open lips, body rising to the back, tail fins behind the shell
        e((s * .60, .16, 1.20), (.36, .38, .31), .04, disp=lambda X, Y, Z, U: -F(.020) * rid(Y * 11 + Z * 7) * (Z > 1.12)); lip = lambda z, r, o: M(s, (.62, .50, z - .05), (.88, .38, z + .01), (1.0 + o, .16, z + .03), (.88, -.08, z + .01), (.62, -.20, z - .05)); e((s * .98, .16, .985), (.36, .27, .085), .02, True)
        t(lip(1.125, 0, .04), [.07, .085, .095, .085, .07], [.06, .075, .085, .075, .06], .02, 12); t(lip(.86, 0, .0), [.07, .085, .095, .085, .07], [.05, .06, .07, .06, .05], .02, 12)
        for y in (-.20, .50): e((s * .70, y, 1.34), (.085, .085, .085), .008); t([(s * (.72 + .085 * math.cos(b)), y + (-.05 if y < 0 else .05), 1.34 + .095 * math.sin(b)) for b in np.linspace(0, 6.283, 11)], [.024] * 11, k=.008)
        t(M(s, (.52, .28, 1.35), (.46, .46, 1.68), (.38, .54, 1.98), (.42, .60, 2.22)), [.32, .27, .21, .12], [.28, .24, .18, .10], .04, 14, fold=lambda X, Y, Z, U: -F(.018) * rid(U[0] * 14) * rid(U[1] * 5 + (np.floor(U[0] * 14 / math.pi) % 2) * 1.57))
        for P, w in ((((.40, .56, 2.05), (.56, .74, 2.22), (.76, .84, 2.18), (.86, .88, 2.02)), (.08, .17, .16, .05)), (((.38, .56, 2.10), (.50, .70, 2.42), (.64, .74, 2.60), (.76, .70, 2.58)), (.08, .16, .15, .05)), (((.42, .54, 1.86), (.66, .74, 1.92), (.88, .82, 1.82), (.94, .84, 1.68)), (.08, .16, .14, .05))): t(M(s, *P), w, np.array(w) * .38, .02, 12, up=V(-s * .5, -.6, .6), fold=rib(4))
        # leaves close on the block beside the face
        leaf(M(s, (.36, -.36, 1.88), (.52, -.42, 1.72), (.50, -.52, 1.50), (.64, -.42, 1.36), (.76, -.30, 1.48)), (.08, .14, .15, .13, .05)); leaf(M(s, (.36, -.44, 1.36), (.50, -.48, 1.22), (.46, -.56, 1.04), (.60, -.46, .92)), (.07, .13, .13, .05))
        for y0, z0, x0 in ((-.12, 1.74, .56), (.04, 1.98, .54), (.16, 2.20, .48)): leaf(M(s, (x0 - .16, y0, z0 - .16), (x0 + .02, y0 - .06, z0 + .04), (x0 + .18, y0 - .10, z0 + .16), (x0 + .30, y0 - .16, z0 + .10)), (.12, .18, .15, .05), .36, V(0, -1, .5))
        # scrolls below the chin, curling outwards
        leaf(M(s, (.05, -.62, .88), (.20, -.82, .80), (.31, -.90, .56), (.29, -.95, .32), (.40, -.98, .13), (.55, -.94, .11), (.54, -.92, .23)), (.10, .19, .22, .18, .12, .08, .04)); leaf(M(s, (.22, -.54, .94), (.50, -.70, .88), (.66, -.76, .66), (.66, -.80, .48), (.79, -.80, .34), (.93, -.74, .38), (.90, -.72, .52)), (.11, .20, .24, .19, .13, .08, .04))
        t(M(s, (.07, -.80, .86), (.20, -.90, .87), (.33, -.86, .83)), [.045, .068, .040], k=.012, n=10); t(M(s, (.36, -.72, .95), (.52, -.80, .95), (.66, -.74, .89)), [.045, .068, .040], k=.012, n=10)      # rolled upper rims
        t(M(s, (.09, -.80, .60), (.10, -.95, .36), (.10, -1.0, .20)), [.045, .060, .072], k=.012, n=8); e((s * .10, -1.02, .185), (.046, .06, .040), .006, True)      # stone pipe between the leaves
        leaf(M(s, (.40, -.40, .86), (.66, -.46, .74), (.92, -.42, .62), (1.12, -.34, .66), (1.16, -.30, .84), (1.04, -.30, .88)), (.12, .19, .20, .14, .09, .05), .36, V(0, -.5, .9)); leaf(M(s, (.50, .16, .74), (.82, .14, .64), (1.06, .12, .62), (1.16, .12, .74), (1.08, .12, .84)), (.18, .27, .22, .12, .05), .30, V(0, 0, 1))
        leaf(M(s, (.14, .60, 1.95), (.26, .80, 1.60), (.34, .86, 1.15), (.40, .86, .75), (.52, .86, .60)), (.12, .22, .25, .20, .07), .30, V(0, 1, 0)); leaf(M(s, (.10, .30, 2.20), (.16, .36, 2.55), (.24, .26, 2.80), (.28, .10, 2.82)), (.12, .17, .13, .05), .36, V(0, -.7, .5))
        t(M(s, (.36, .10, 2.02), (.30, -.10, 2.24), (.25, -.30, 2.46)), [.085, .085, .06], k=.02, n=20, fold=lambda X, Y, Z, U: -F(.014) * rid(U[0] * 26))      # ringed horn beside the crest
    # shell hood over the forehead
    A = np.linspace(-1.45, 1.45, 11); rim = lambda b, o=0.: (.54 * math.sin(b), -.30 - (.60 + o) * math.cos(b), 2.05 + .10 * math.cos(b) + .030 * math.cos(b * 6.5))
    for b in A: x, y, z = rim(b); t([(x * .25, .10, 2.02), (x * .62, y * .40, 2.16), (x * .92, y * .82, z + .045), (x, y, z)], [.07, .11, .12, .10], [.07, .055, .045, .035], .018, 10, up=V(0, 0, 1), fold=rib(2, .012))
    t([rim(b) for b in np.linspace(-1.55, 1.55, 33)], [.050] * 33, [.045] * 33, .012, 33)
    # crest above it, leaning forward
    for b in np.linspace(-1, 1, 5): t([(b * .10, .12, 2.16), (b * .20, .02, 2.42), (b * .25, -.18, 2.68), (b * .27, -.42, 2.83 - .05 * abs(b)), (b * .27, -.52, 2.76 - .05 * abs(b))], [.07, .085, .085, .075, .035], [.06, .055, .050, .045, .025], .012, 10, up=V(0, -.6, .7), fold=rib(2, .012))
    t([(-.27, -.20, 2.24), (-.24, -.44, 2.36), (-.13, -.58, 2.46), (0, -.62, 2.52), (.13, -.58, 2.46), (.24, -.44, 2.36), (.27, -.20, 2.24)], [.11, .12, .12, .12, .12, .12, .11], [.045] * 7, .015, 14, up=V(0, -.75, .6), fold=lambda X, Y, Z, U: -F(.022) * rid(U[0] * 11)); e((0, -.46, 2.34), (.17, .20, .09), .02, True)
    f.d = np.maximum(f.d, -f.ax[2][None, None]).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def paint(v, n, a): c = stone(v, n, a); return np.where(((np.abs(v[:, 0]) < .060) & (np.abs(v[:, 2] - 1.14) < .060) & (v[:, 1] < -.815))[:, None], V(58, 62, 56), c)
if __name__ == '__main__': finish('mask_necessidades', [(*block(), 8900, 680), (*face(), 4000, 200), (*pipe(), 100, 20)], 'look' in sys.argv, 1., paint, ((V(.3, -9, 1.6), V(0, 0, 1.45), 3.2), (V(9, -.5, 1.6), V(0, 0, 1.45), 3.2), (V(-6, -6.5, 1.8), V(0, 0, 1.45), 3.2), (V(1, -8, 1.5), V(0, 0, 1.45), 1.5)))
