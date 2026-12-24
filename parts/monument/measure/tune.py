# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fit chosen model sizes to the hand-picked outline points of several photos (cameras fixed). tune.py MB.pier_front MB.pier_half ... [--photos 237,219]"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np
from scipy.optimize import least_squares
import ov, model
names = [a for a in sys.argv[1:] if '.' in a and not a.startswith('--')]
photos = ([a.split('=')[1] for a in sys.argv if a.startswith('--photos=')] or ['237,219'])[0].split(',')
PK = json.load(open('picks.json'))
def setp(x):
    for n, val in zip(names, x): d, k = n.split('.'); getattr(model, d)[k] = float(val)
def res(x):
    setp(x); v, f, e = ov.mesh('architecture'); out = []
    for n in photos:
        o = np.array([[r, l if l is not None else np.nan, rr if rr is not None else np.nan] for r, l, rr in PK[n]], float)
        c = ov.cam(np.array(ov.CAMS[n], float), ov.size(n)); L, R = ov.extents(ov.proj(c, v), e, o[:, 0])
        out += [np.nan_to_num(L - o[:, 1]), np.nan_to_num(R - o[:, 2])]
    return np.concatenate(out)
x0 = np.array([getattr(model, n.split('.')[0])[n.split('.')[1]] for n in names])
print('before', np.round(res(x0), 1))
sol = least_squares(res, x0, diff_step=2e-3, x_scale=.1)
print('after ', np.round(res(sol.x), 1))
for n, a, b in zip(names, x0, sol.x): print('  %s: %.3f -> %.3f' % (n, a, b))
