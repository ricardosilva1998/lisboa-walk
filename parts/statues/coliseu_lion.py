# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lion bracket under the ledge of the Coliseu front, Rua das Portas de Santo Antão: lion's head on a scroll, a ring of cloth knotted at both ears and hanging down in folds (photo sao-domingos-294, seen in part only; street.py `lion()` has the places).
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/coliseu_lion.py [look]    (0.5 GB, may run outside the queue)    -> cache/coliseu_lion{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; 1.22 high, the zone's own slab lies on top. Origin = middle of the lower tip on the wall, back at x 0, front towards +x, +y to the viewer's right, z up."""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np, bank_heads
from albuquerque import tool, finish, rid, stone
from sdf import Field, V
import arch_out as O
F = np.float32
def make(vox=.0060):
    f = Field((-.44, -.50, -.02), (.44, .02, 1.23), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; g = bank_heads.lion(False)[0]; g.d = np.maximum(g.d, g.ax[1][None, :, None]).astype(F); v, q = g.mesh(); v, tr = O.main_pieces(v, O.tris(q), .002)[:2]; cl = lambda n, a, q=0.: lambda X, Y, Z, U: -F(a) * rid(U[1] * n + U[0] * 5 + q) - F(a * .35) * rid(U[1] * n * 2.4 + U[0] * 13 + q)
    prof = np.interp(Z[0, 0], [0, .12, .35, .62, .95, 1.12, 1.23], [.05, .085, .10, .10, .09, .16, .33]).astype(F)[None, None]; w = np.interp(Z[0, 0], [0, .10, .40, 1.23], [.07, .15, .20, .27]).astype(F)[None, None]; f.d = np.minimum(f.d, np.maximum(np.maximum(np.abs(X) - w, -Y - prof), np.maximum(-Z, Z - F(1.22))) * F(.9)).astype(F)      # bracket behind
    f.solid(v * .82 + V(0, -.07, .800), tr, .012, .05)
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]
        e((s * .325, -.13, 1.03), (.070, .070, .065), .01, disp=lambda X, Y, Z, U: -F(.014) * rid(X * 50 + Z * 40))      # knots
        t(S((.32, -.10, 1.02), (.375, -.11, .84), (.365, -.12, .62), (.27, -.16, .46), (.12, -.22, .385), (0, -.24, .375)), [.045, .050, .055, .070, .080, .080], [.035, .045, .050, .060, .065, .065], .015, 12, fold=cl(2.5, .019))      # ring of cloth under the head
        t(S((.33, -.10, 1.0), (.395, -.07, .80), (.385, -.06, .52), (.35, -.05, .36)), [.035, .040, .052, .040], [.030, .030, .028, .015], .012, 12, fold=cl(3, .017, 1.))      # ends from the knots
        t(S((.05, -.20, .37), (.09, -.18, .24), (.075, -.13, .09)), [.050, .062, .035], [.040, .040, .020], .015, 12, fold=cl(3, .017, s))
    t([(0, -.23, .37), (0, -.21, .20), (0, -.13, .02)], [.060, .070, .030], [.050, .046, .020], .015, 12, fold=cl(3, .020, .5))      # tail of cloth in long folds
    e((0, -.275, .385), (.062, .050, .058), .01, disp=lambda X, Y, Z, U: -F(.012) * rid(X * 60))
    f.d = np.maximum(np.maximum(f.d, Y), np.maximum(-Z, Z - F(1.22))).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
if __name__ == '__main__':
    finish('coliseu_lion', [(*make(), 2800, 260)], 'look' in sys.argv, 1., stone, ((V(0, -6, -.6), V(0, 0, .61), 1.45), (V(-3.6, -4, -2.6), V(0, 0, .61), 1.45), (V(4, -3, -.4), V(0, 0, .61), 1.45)))
