# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What you walk on: the net of floor.py and the steps of the pillory. One material per kind of ground; near.js reads the kind from its name."""
from common import *
import json
from plaza import PX, PY, octo
def floor(m, d):
    V = d['v']; NAME = dict(rail='rail', road='asphalt', sett='sett', kerb='kerb', kerbside='kerb', grey='calb', slab='slab', white='calw')
    for n, T in d['f'].items():      # each kind has its own corners: pictures do not run across a border
        idx = sorted({i for t in T for i in t}); new = {i: k for k, i in enumerate(idx)}; m.add([tuple(V[i]) for i in idx], [[new[i] for i in t] for t in T], NAME[n], tint=grey(1.) if n != 'kerbside' else grey(.8))
def steps(m, z):
    """Five steps, every second side drawn in (790)."""
    def star(w):
        """Square of half width w, every corner cut by a curve drawn in: 8.4 m across at the foot, 1.5 m cuts (790, laser)."""
        c = w * .36; o = []
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            p, q = (w, w - c), (w - c, w); p, q = (p, q) if sx * sy > 0 else (q, p); n = 1 if FAR else 6
            for k in range(n + 1): t = k / n; e = .22 * c * math.sin(math.pi * t) ** .7 * (n > 1); o.append((PX + sx * (p[0] + (q[0] - p[0]) * t - e), PY + sy * (p[1] + (q[1] - p[1]) * t - e)))
        return o
    n = 5; h = 1.0 / n; g = z
    for i in range(n):
        P = star(4.2 - .52 * i); z0, z1 = g + i * h - (.3 if i == 0 else .02), g + (i + 1) * h; k = len(P); prof = L([(0, z0), (0, z1 - .10), (.05, z1 - .07), (.05, z1 - .015), (.035, z1)], [(0, z0), (0, z1)])
        rows = [[(PX + (x - PX) * (1 + q / 4), PY + (y - PY) * (1 + q / 4), zz) for x, y in P] for q, zz in prof]; m.add([v for r in rows for v in r], [[k * a + b, k * a + (b + 1) % k, k * a + k + (b + 1) % k, k * a + k + b] for a in range(len(rows) - 1) for b in range(k)], 'steps', tint=grey(.92))
        inner = star(4.2 - .52 * (i + 1) - .02) if i < n - 1 else [(PX, PY)] * k; m.add([rows[-1][b] for b in range(k)] + [(*inner[b], z1) for b in range(k)], [[b, (b + 1) % k, k + (b + 1) % k, k + b] for b in range(k)] if i < n - 1 else [[b, (b + 1) % k, k] for b in range(k)], 'steps', tint=grey(1.02 if i < 0 else .97))
def build(m): d = json.loads((HERE / 'data/floor.json').read_text()); floor(m, d); steps(m, d['spots']['pillory'])
