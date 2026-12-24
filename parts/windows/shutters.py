# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""White double doors with panelled leaves, shut, in a dark green frame (photo 25: fountain bay of the Palácio de Belém). For models built with Front of parts/terreiro_do_trigo/kit.py; no material and no draw of its own.
    from shutters import shutters      # parts/windows on sys.path
    shutters(f, y0, y1, z0, z1, deep=.12)      # f: Front, the opening, deep: how far the wall's pane lies back
python3 parts/windows/shutters.py checks it"""
WHITE, GREEN = (.62, .63, .61), (.012, .045, .034)
def shutters(f, y0, y1, z0, z1, deep=.12, mat='plain', rows=4):
    o = -deep + .005; e = .05
    for a, b, c, d in ((y0, y0 + e, z0, z1), (y1 - e, y1, z0, z1), (y0 + e, y1 - e, z1 - e, z1)): f.box(mat, a, b, c, d, o, o + .07, GREEN)
    mid = (y0 + y1)/2
    for a, b in ((y0 + e, mid - .004), (mid + .004, y1 - e)):
        f.box(mat, a, b, z0 + .01, z1 - e, o, o + .035, WHITE); h = (z1 - e - z0 - .01 - .09)/rows
        for i in range(rows): f.box(mat, a + .08, b - .08, z0 + .10 + i*h, z0 + .01 + (i + 1)*h, o + .035, o + .05, tuple(v*.94 for v in WHITE))
    f.box(mat, mid - .025, mid + .025, z0 + .01, z1 - e, o + .035, o + .055, WHITE)      # the strip that covers the joint
if __name__ == '__main__':
    import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'belem_palace')); from shape import Front, Model
    m = Model(); shutters(Front(m, (0, 0), (6, 0)), 2, 3.32, -2.48, -.3); T = [t for t, *_ in m.p['plain']]; import numpy as np; T = np.concatenate(T); lo, hi = T.min((0, 1)), T.max((0, 1))
    assert np.allclose(lo[[0, 2]], (2, -2.48)) and np.allclose(hi[[0, 2]], (3.32, -.3)) and .03 < lo[1] < .06 and hi[1] < .12, (lo, hi); print('shutters: ok,', len(T), 'triangles')
