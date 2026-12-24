# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Only for the test pictures of street.py: ground from place.py and grey blocks for the opposite houses (shade). Not part of the walk."""
import numpy as np, place as P, base as B
from mesh import Mesh
def make(K):
    m = Mesh(); x = np.arange(-75, 60, 2.); y = np.arange(190, 420, 2.); X, Y = np.meshgrid(x, y); Z = P.z('low', X, Y); n = len(x); m.add([(a, b, c) for a, b, c in zip(X.ravel(), Y.ravel(), Z.ravel())], [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(y) - 1) for i in range(n - 1)], 'matte', True, (.40, .37, .32)); K.put('floor', m, lightmap=False); h = Mesh()
    def row(a, b, z, t=(.5, .46, .4), d=11): F = B.Front(a, b); v = [F.at(o, y, q) for q in (-.9, z) for o, y in ((0, 0), (0, F.L), (-d, F.L), (-d, 0))]; h.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 'matte', tint=t)
    for a, b, z in (((-12.3, 286.3), (-17.5, 301.), 18.), ((-17.5, 301.), (-25.2, 322.6), 21.5), ((-9., 260.3), (-6.4, 270.7), 13), ((-6.4, 270.7), (-12.3, 286.3), 18), ((0., 237.6), (-5.6, 250.6), 9.), ((3.8, 230.4), (0, 237.6), 5.), ((12.2, 203.), (3.8, 230.4), 19.), ((-41., 370.), (-45.3, 383.5), 18), ((4.6, 286.), (6.3, 271.), 18.), ((-49, 394.7), (-50.9, 402.5), 16)): row(a, b, z) if a[1] > 286.2 or a != (4.6, 286.) else row((4.6, 286.), (6.3, 271.), z)
    K.put('houses', h, lightmap=False)
