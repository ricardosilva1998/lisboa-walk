# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walks the forecourt without a browser: flood fill of a person 0.3 m wide over walls.json, from the south-west corner. Fails if a goal cannot be reached, a building can be entered, a step is too high or the seam with the CCB is off.
uv run -q --with numpy --with scipy --with pillow python parts/jeronimos/dry.py --ground"""
import collections, json, math
import numpy as np
from ground import *
def check():
    d = json.loads((HERE / 'walls.json').read_text()); q, R = .2, .3; S0 = -57.; nu, nv = int((E0 - W0) / q), int((N0 - S0) / q); U, V = np.meshgrid(W0 + (np.arange(nu) + .5) * q, S0 + (np.arange(nv) + .5) * q); shut = np.zeros(U.shape, bool)
    for ax, ay, bx, by, *_ in d['walls']:
        a, b = np.array(local(ax, ay)), np.array(local(bx, by)); e = b - a; i = [slice(*(int((k - o) / q) + s for k, s in ((lo - R, -1), (hi + R, 2)))) for lo, hi, o in ((min(a[1], b[1]), max(a[1], b[1]), S0), (min(a[0], b[0]), max(a[0], b[0]), W0))]
        i = tuple(slice(max(0, s.start), max(0, s.stop)) for s in i); x, y = U[i] - a[0], V[i] - a[1]; t = np.clip((x * e[0] + y * e[1]) / (e @ e), 0, 1); shut[i] |= np.hypot(x - t * e[0], y - t * e[1]) < R
    for x, y, r in d['posts']: a = local(x, y); shut |= np.hypot(U - a[0], V - a[1]) < R + r
    cell = lambda u, v: (int((v - S0) / q), int((u - W0) / q)); start = cell(-102, -56.6); seen = np.zeros(U.shape, bool); seen[start] = True; todo = collections.deque([start])
    while todo:
        i, j = todo.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < nv and 0 <= b < nu and not shut[a, b] and not seen[a, b]: seen[a, b] = True; todo.append((a, b))
    for name, g in dict(south_portal=(140.4, -8.1), west_portal=(102.4, 5.9), lobby_corner=(94.2, 12.8), museum_door=(-.3, -3.6), east_edge=(203.5, -30), north_east=(188, 60), west_edge=(-102.5, 30), lawn=(50, -4), behind_hedge=(-60, -8), road=(0, -36), island=(60, -50), south_edge=(100, -56.2)).items(): assert seen[cell(*g)], f'cannot walk to {name}'
    for name, g in dict(nave=(130, 0), wing=(40, 5), tower=(110, -5), cloister=(130, 50), choir=(190, 5), arm=(166, -15)).items(): assert not seen[cell(*g)], f'one can walk into {name}'
    s = [abs(z_at(u, SY(u) + 1e-3)[0] - seam(u)) for u in range(-102, 140, 4)]; assert max(s) < .02, max(s)
    k = [isle(*q) - low(*q) for p in isles() for a, b in zip(p, p[1:] + p[:1]) for q in split(a, b) if q[1] > SY(q[0]) + .01 and q[0] > W0 + .01]; assert .07 < min(k) and max(k) < .22, ('island kerb', min(k), max(k))
    big = max(abs(z_at(u, v)[0] - z_at(u, v + .1)[0]) for u in range(-100, 205, 5) for v in np.arange(SY(u) + .2, 10, .1)); assert big < .2, f'step of {big:.2f} m'
    print('walk check passed: every way open; seam within', round(max(s), 3), 'm, highest kerb', round(big, 2), 'm')
