# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Coordinates along the streets (metres along, metres across), so that setts lie across the street, bends included."""
import numpy as np
from outline import WAYS
def _soft(p, n=6):
    p = np.array(p, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.arange(0, s[-1], 1.); P = np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]
    for _ in range(n): P[1:-1] = (P[:-2] + 2*P[1:-1] + P[2:])/4
    return P
WAY = {k: _soft(p) for k, (p, _) in WAYS.items()}
def along(T):
    """T (n, 3, 2): every triangle is measured from one street only, the nearest to its middle."""
    out = np.zeros_like(T); best = np.full(len(T), 1e9); c = T.mean(1)
    for j, P in enumerate(WAY.values()):
        a, d = P[:-1], np.diff(P, axis=0); L = np.hypot(*d.T); e = d/L[:, None]; S = np.r_[0, np.cumsum(L)][:-1]
        def at(q, near=None):
            r = q[:, None] - a[None]; t = np.clip((r*e).sum(-1), 0, L); g = r - t[..., None]*e; D = np.hypot(g[..., 0], g[..., 1])
            if near is not None: D = D + 1e3*(np.abs(np.arange(len(a))[None] - near[:, None]) > 12)
            i = D.argmin(1); k = np.arange(len(q)); r = r[k, i]; f = (r*e[i]).sum(1); f = np.where((i > 0) & (i < len(a) - 1), t[k, i], f); return S[i] + f, e[i, 0]*r[:, 1] - e[i, 1]*r[:, 0], D[k, i], i
        _, _, D, i = at(c); m = D < best
        if m.any():
            for v in range(3): s, x, _, _ = at(T[m, v], i[m]); out[m, v] = np.c_[s + 37.3*j, x]
            best[m] = D[m]
    return out
