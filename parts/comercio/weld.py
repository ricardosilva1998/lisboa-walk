# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Closes slits where one floor face has a corner in the middle of its neighbour's edge at another height: the corner moves onto that edge (at most `most` metres). v: corners, F: lists of corner numbers. Returns how many moved."""
import numpy as np
def weld(v, F, most=.06):
    E = np.array(sorted({(min(a, b), max(a, b)) for q in F for a, b in zip(q, [*q[1:], q[0]])})); a, b = v[E[:, 0]], v[E[:, 1]]; d = (b - a)[:, :2]; L = (d * d).sum(1); k = L > 1e-4; a, b, d, L = a[k], b[k], d[k], L[k]; lo, hi = np.minimum(a, b)[:, :2] - .01, np.maximum(a, b)[:, :2] + .01; n = 0
    for i in range(len(v)):
        p = v[i]; s = np.flatnonzero((lo[:, 0] < p[0]) & (p[0] < hi[:, 0]) & (lo[:, 1] < p[1]) & (p[1] < hi[:, 1])); t = ((p[:2] - a[s, :2]) * d[s]).sum(1) / L[s]; q = a[s] + t[:, None] * (b - a)[s]; h = q[:, 2] - p[2]
        g = (t > .001) & (t < .999) & (np.hypot(*(q[:, :2] - p[:2]).T) < .003) & (abs(h) < most) & (abs(h) > .002)
        if g.any(): v[i, 2] += h[g][abs(h[g]).argmax()]; n += 1
    return n
if __name__ == '__main__':
    v = np.array([[0, 0, 0], [2, 0, 0], [1, 1, 0], [0, 0, 0], [1, 0, .03], [0, -1, 0], [1, 0, .03], [2, 0, 0], [2, -1, 0.]]); assert weld(v, [[0, 1, 2], [3, 5, 4], [6, 8, 7]]) == 2 and abs(v[4, 2]) < 1e-9 and abs(v[6, 2]) < 1e-9
    print('ok')
