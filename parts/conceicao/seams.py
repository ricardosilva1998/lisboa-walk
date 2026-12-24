# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of our floors against the neighbours' files and the simple city along each border (ours minus theirs, metres): uv run -q --with numpy --with shapely --with scipy --with pillow python parts/conceicao/seams.py
Fanqueiros' file differs by up to its built height: when it loads, its meet() bends the last 3 m to the simple city's ground, which ours is."""
import pathlib, sys; import numpy as np
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(W)); import cross as X
T, _ = X.simple.ground(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 2]) > .3 * np.linalg.norm(n, axis=1) + 1e-9]
F = R / 'parts/fanqueiros/seams.py'; sys.path.insert(0, str(F.parent)); src = F.read_text(); exec(compile(src[:src.index("ours = tris(")], str(F), 'exec'), G := {'__file__': str(F), '__name__': 'seams'})
tris = G['tris']
def top(T, q):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-9, np.nan, d)
    u = ((b[:, 1] - c[:, 1]) * (q[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (q[1] - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (q[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (q[1] - c[:, 1])) / d
    k = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6); z = u[k] * a[k, 2] + v[k] * b[k, 2] + (1 - u[k] - v[k]) * c[k, 2]; z = z[z < 0]; return z.max() if len(z) else np.nan
for ours, name, theirs, a, b, out in (
    ('conceicao_east', 'Conceição / Fanqueiros', 'fanqueiros', (156.9, -498.4), (156.9, -507.4), (.06, 0)), ('conceicao_east', 'São Julião / Fanqueiros', 'fanqueiros', (157, -540.8), (157, -549.6), (.06, 0)),
    ('nicolau_east', 'São Nicolau / Fanqueiros', 'fanqueiros', (161, -417.5), (161, -426.5), (.06, 0)), ('nicolau_west', 'São Nicolau / Crucifixo', 'crucifixo', (-73, -414.5), (-73, -424.3), (-.06, 0)),
    ('conceicao_west', 'Conceição / Crucifixo', 'crucifixo', (-85, -494.6), (-78.5, -494.6), (0, .06)), ('conceicao_west', 'Áurea / Comércio', 'rua_comercio_west', (-50, -580), (-39.5, -580), (0, -.06)),
    ('conceicao_west', 'São Julião / Largo', 'municipio', (-104.9, -537), (-104.9, -545), (-.06, 0)),
    ('rua_comercio_west', 'Comércio / Praça, west', 'comercio', (-92.5, -592.6), (-54, -592.6), (0, -.06)), ('rua_comercio_west', 'Comércio / Praça, Áurea', 'comercio', (-52, -607), (-39, -607), (0, -.06)),
    ('rua_comercio_west', 'Comércio / Largo', 'municipio', (-94.6, -581), (-94.6, -592), (-.06, 0)), ('rua_comercio_east', 'Comércio / Praça, Prata', 'comercio', (94, -608), (106, -608), (0, -.06)),
    ('rua_comercio_east', 'Comércio / Fanqueiros', 'fanqueiros', (157.1, -583.5), (157.1, -592.8), (.06, 0))):
    A = tris(f'parts/{ours}/floor.glb'); f = R / f'parts/{theirs}/floor.glb'; B = tris(str(f.relative_to(R))) if f.exists() else None; P = np.linspace(a, b, 25); o = np.array(out)
    z = np.array([top(A, p - o) for p in P])
    for who, Q in ((theirs, B), ('simple city', T)):
        if Q is None: print(f'{name:26} {who:12} no floor.glb'); continue
        d = z - np.array([top(Q, p + o) for p in P]); g = d[np.isfinite(d)]; print(f'{name:26} {who:12} ours empty {int(np.isnan(z).sum()):2} theirs empty {int(np.isnan(d).sum() - np.isnan(z).sum()):2}', f'mean {g.mean():+.3f} worst {g[np.abs(g).argmax()]:+.3f}' if len(g) else '-')
