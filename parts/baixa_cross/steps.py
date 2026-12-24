# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Gaps and steps over 4 cm along walking lines over floor.glb of both places: uv run -q --with numpy --with trimesh python parts/baixa_cross/steps.py"""
import numpy as np, trimesh
LINES = {'cross_assuncao': [('Crucifixo to Áurea', (-68.5, -258), (-45, -258.3)), ('Áurea E-W', (-48, -258.3), (-28, -258.5)), ('to Augusta', (-28, -258.5), (10.6, -258.8)), ('Áurea N-S', (-38.5, -253.6), (-38.5, -262.5)), ('Sapateiros N-S', (-2.4, -254.2), (-2.4, -263.1))],
         'cross_assuncao_east': [('Prata to Fanqueiros', (128.8, -261), (159.7, -261.3)), ('Douradores N-S', (143.2, -256.6), (143.2, -265.4))],
         'cross_justa': [('Áurea E-W', (-45, -178), (-17.6, -178)), ('Sapateiros E-W', (-17.6, -178), (12, -178)), ('Áurea N-S', (-37, -180), (-37, -197)), ('Sapateiros N-S', (-1, -183), (-1, -195))],
         'cross_vitoria': [('Crucifixo to Áurea', (-72.5, -338.6), (-46, -338.6)), ('Áurea E-W', (-52, -338.6), (-28, -338.6)), ('to Augusta', (-28, -338.6), (9, -338.6)), ('Áurea N-S', (-40, -310), (-40, -358)), ('Sapateiros N-S', (-4, -323), (-4, -358))]}
for p, lines in LINES.items():
    T = trimesh.load(f'parts/{p}/floor.glb', force='mesh').triangles; P = T[:, :, [0, 2]] * [1, -1]; Z = T[:, :, 1]; a, b, c = P[:, 0], P[:, 1], P[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = np.abs(d) > 1e-9; a, b, c, d, Z = a[ok], b[ok], c[ok], d[ok], Z[ok]
    def h(q):
        u = ((b[:, 1] - c[:, 1]) * (q[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (q[1] - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (q[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (q[1] - c[:, 1])) / d
        k = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6); return (u[k] * Z[k, 0] + v[k] * Z[k, 1] + (1 - u[k] - v[k]) * Z[k, 2]).max() if k.any() else np.nan
    for n, s, e in lines:
        s, e = np.array(s, float), np.array(e, float); L = np.linalg.norm(e - s); t = np.arange(0, L, .05); z = np.array([h(s + (e - s) * x / L) for x in t]); i = np.where(np.abs(np.diff(z)) > .04)[0]
        print(p, n, 'gaps', int(np.isnan(z).sum()), 'first/last gap', [round(float(x), 1) for x in t[np.isnan(z)][[0, -1]]] if np.isnan(z).any() else '-', 'steps', [(round(float(t[j]), 1), round(float(z[j + 1] - z[j]), 3)) for j in i], 'z', round(float(np.nanmin(z)), 2), round(float(np.nanmax(z)), 2))
