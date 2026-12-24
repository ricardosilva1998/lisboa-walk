# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Gaps and steps over 4 cm along walking lines over floor.glb of both places: uv run -q --with numpy --with trimesh python parts/conceicao/steps.py"""
import numpy as np, trimesh
LINES = {"juliao_middle": [("street", (51.2, -544), (122.8, -544.5)), ("north pavement", (51.2, -540.1), (122.8, -540.1)), ("Prata", (101, -540.2), (101, -574.8))],
         "rua_comercio_west": [("street", (-94, -586), (4, -587)), ("north pavement", (-94, -580.7), (4, -581.8)), ("Áurea mouth", (-45, -580.2), (-45, -606))],
         "rua_comercio_east": [("street", (52, -587.5), (156.8, -588.5)), ("north pavement", (52, -582.3), (156.8, -583.6)), ("Prata mouth", (100, -576), (100, -607))],
         "conceicao_west": [("São Julião", (-104, -541.5), (5, -543)), ("Áurea whole", (-43.5, -466), (-44.5, -578)), ("street", (-90, -500), (6, -500)), ("north pavement", (-90, -496), (6, -497.2)), ("Áurea N-S", (-43, -478), (-43, -521)), ("Sapateiros N-S", (-7, -481), (-7, -503))],
         "nicolau_west": [("street", (-72.5, -419), (7.5, -420)), ("Áurea N-S", (-42, -397), (-42, -447)), ("Sapateiros N-S", (-6, -404), (-6, -439))],
         "nicolau_east": [("street", (125.7, -421.5), (160.8, -421.5)), ("Douradores N-S", (140.7, -402), (140.7, -447))],
         "conceicao_east": [("São Julião", (123.4, -544.5), (156.8, -545)), ("street", (124.1, -502), (156.7, -502.6)), ("south pavement", (124.1, -506), (155, -506.4)), ("Douradores N-S", (139.5, -481), (139.5, -505))]}
for p, lines in LINES.items():
    T = trimesh.load(f'parts/{p}/floor.glb', force='mesh').triangles; T = T[T[:, :, 1].max(1) < 0];      # not the wires
    P = T[:, :, [0, 2]] * [1, -1]; Z = T[:, :, 1]; a, b, c = P[:, 0], P[:, 1], P[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = np.abs(d) > 1e-9; a, b, c, d, Z = a[ok], b[ok], c[ok], d[ok], Z[ok]
    def h(q):
        u = ((b[:, 1] - c[:, 1]) * (q[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (q[1] - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (q[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (q[1] - c[:, 1])) / d
        k = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6); return (u[k] * Z[k, 0] + v[k] * Z[k, 1] + (1 - u[k] - v[k]) * Z[k, 2]).max() if k.any() else np.nan
    for n, s, e in lines:
        s, e = np.array(s, float), np.array(e, float); L = np.linalg.norm(e - s); t = np.arange(0, L, .05); z = np.array([h(s + (e - s) * x / L) for x in t]); i = np.where(np.abs(np.diff(z)) > .04)[0]
        print(p, n, 'gaps', int(np.isnan(z).sum()), 'first/last gap', [round(float(x), 1) for x in t[np.isnan(z)][[0, -1]]] if np.isnan(z).any() else '-', 'steps', [(round(float(t[j]), 1), round(float(z[j + 1] - z[j]), 3)) for j in i], 'z', round(float(np.nanmin(z)), 2), round(float(np.nanmax(z)), 2))
