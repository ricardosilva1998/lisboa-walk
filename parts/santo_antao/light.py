# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Daylight inside the Casa do Alentejo as a multiple of the outdoor sky light, painted into the corners: the walk knows no shade and no lamps under a roof (parts/cais_ferry/fframe.py does the same for its hall).
Light comes from the glass roof (seen through the arches in the walk behind them), from the bright courtyard itself, the coloured window over the street door and the lamps. An eye indoors opens: GAIN."""
import math
import numpy as np
from house import CU, CV, H, OUT, Z0, HALL, STAIR, GLASS_Z, ARCH_TOP
GAIN = 20.; WARM = np.array([1., .62, .30]); DAY = np.array([1., .90, .77]); OPEN = 2.7      # as in near.js
def quad(o, a, b, k):
    """k x k small patches of the four-cornered face o, o + a, o + b."""
    q = (np.arange(k) + .5) / k; i, j = np.meshgrid(q, q); return o + i.reshape(-1, 1) * a + j.reshape(-1, 1) * b, np.linalg.norm(np.cross(a, b)) / k ** 2
def shine(P, N, S, n, area, see=None):
    """Share of the half sky over each corner that these patches fill."""
    E = np.zeros(len(P))
    for q in S:
        d = q - P; r = np.linalg.norm(d, axis=1) + 1e-9; w = np.clip((d * N).sum(1) / r, 0, 1) * np.clip(-(d @ n) / r, 0, 1) * area / (math.pi * np.maximum(r * r, area)); E += w * see(P, q) if see else w
    return E
def court(P, N):
    """Colour factor (n, 3) at P with normals N, all in the frame of the house."""
    s, t, z = P[:, 0] - CU, P[:, 1] - CV, P[:, 2]; m = np.maximum(abs(s), abs(t)); walk = m > H + .02; low = z < ARCH_TOP + .1; stair = (P[:, 1] < CV - OUT + .02)
    S, a = quad(np.array([CU - H, CV - H, GLASS_Z]), np.array([2 * H, 0, 0]), np.array([0, 2 * H, 0]), 9)
    def see(P, q):      # from the walk only what the arches leave free
        d = q - P; k = np.ones(len(P))
        for i, c in ((0, CU), (1, CV)):
            for g in (-1, 1): e = (P[:, i] - c) * g; out = e > H + .02; f = (e - H) / np.maximum(e - (q[i] - c) * g, 1e-6); k = np.where(out, k * (P[:, 2] + f * d[:, 2] < ARCH_TOP) * .8, k)
        return k
    up = z > 4.9 + Z0; E = shine(P, N, S, np.array([0, 0, -1.]), a, see) * .7 * ~(stair & (P[:, 1] < CV - OUT - 1))
    B = np.zeros(len(P))      # the sunlit upper walls and the floor give light back
    for n, o, u, v in (((0, 1, 0), (-H, -H), (1, 0), 0), ((0, -1, 0), (-H, H), (1, 0), 0), ((1, 0, 0), (-H, -H), (0, 1), 0), ((-1, 0, 0), (H, -H), (0, 1), 0)):
        n = np.array(n, float); o3 = np.array([CU + o[0], CV + o[1], Z0]); al = np.array([u[0], u[1], 0.]) * 2 * H
        Q, q = quad(o3 + [0, 0, 4.8], al, np.array([0, 0, 8.]), 4); B += np.where(walk, 0, shine(P, N, Q, n, q)) * .10
        Q, q = quad(o3 + [0, 0, .1], al, np.array([0, 0, 3.6]), 5); B += shine(P, N, Q, -n, q) * np.where(walk, .085, 0)      # an arcade seen from the walk behind it: a bright field
    E = E + B + np.where(walk & ~stair, .018, .022 * ~stair); col = E[:, None] * DAY
    u0, u1 = HALL; Q, q = quad(np.array([u0 + .9, 1.6, 5.0]), np.array([u1 - u0 - 1.8, 0, 0]), np.array([0, 0, 1.5]), 3); w = np.where(stair, shine(P, N, Q, np.array([0, 1., 0]), q), 0) * .55; col += w[:, None] * DAY
    Q, q = quad(np.array([(u0 + u1) / 2 - 1.4, STAIR[1] + .2, Z0]), np.array([2.8, 0, 0]), np.array([0, 0, 3.2]), 3); w = np.where(stair, shine(P, N, Q, np.array([0, -1., 0]), q), 0) * .10; col += w[:, None] * DAY + np.where(stair, .030, 0)[:, None] * (DAY + WARM) / 2
    for L, power in LAMPS:
        d = np.array(L) - P; r2 = (d * d).sum(1) + .06; k = power * np.clip((d * N).sum(1) / np.sqrt(r2), 0, 1) / r2; same = stair if L[1] < CV - OUT else ~stair; col += (k * same)[:, None] * WARM
    sky = .32 + .68 * (N[:, 2] + 1) / 2; x = GAIN * col / sky[:, None]; less = np.where(stair, 1 / OPEN, np.interp(z, [8.4, 11.], [1., 1 / OPEN])); return (1 - np.exp(-x)) * less[:, None]
U = (HALL[0] + HALL[1]) / 2
LAMPS = [((HALL[0] + .35, 6.4, 5.2), .10), ((HALL[1] - .35, 6.4, 5.2), .10), ((U, 4.2, 5.4), .10)] + [((CU + x * 1.55, CV + y * (H - .3), Z0 + 3.6), .040) for x in (-1, 1) for y in (-1, 1)] + [((CU + x * (H - .3), CV + y * 1.55, Z0 + 3.6), .040) for x in (-1, 1) for y in (-1, 1)]
def vault(P, N):
    """Passage: light falls off from both ends. The yard behind it has open sky."""
    x, y, _ = P.T; k = np.where((abs(y) < 1.85) & (x < 11.5), .30 + .70 * np.exp(-np.maximum(np.minimum(x, 11.2 - x), 0) / 2.6), 1.); return np.repeat(k[:, None], 3, 1)
def foyer(P, N):
    """Daylight through the three doors, and warm lamps."""
    k = .30 + .45 * np.exp(-np.maximum(P[:, 1] - .6, 0) / 2.5); return k[:, None] * np.array([1., .88, .72])
