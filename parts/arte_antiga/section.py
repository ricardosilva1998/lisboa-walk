# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser roof heights in a building's own axes (LESSONS: print this before modelling).   run.sh ../arte_antiga/section.py <place> x0 y0 x1 y1 depth step   origin and direction of the front line; depth to its left (negative = right)"""
import sys; from area import *
p = sys.argv[1]; (W, T, R), g, s = load(p); x0, y0, x1, y1, D, st = map(float, sys.argv[2:8]); L = np.hypot(x1 - x0, y1 - y0); u = np.array([x1 - x0, y1 - y0]) / L; n = np.array([-u[1], u[0]]) * np.sign(D)
S = np.arange(st / 2, L, st); T_ = np.arange(st / 2, abs(D), st); o = np.linspace(-st / 3, st / 3, 3)
def med(h, a, b): q = [np.array([x0, y0]) + u * (a + i) + n * (b + j) for i in o for j in o]; return float(np.nanmedian(sample(p, h, *np.array(q).T)))
print('t\\s ' + ' '.join(f'{a:4.0f}' for a in S)); [print(f'{b:4.0f}', ' '.join(f'{med(s, a, b):4.0f}' for a in S)) for b in T_]
