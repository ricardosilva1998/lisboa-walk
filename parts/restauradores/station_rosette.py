# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The carved leaf flower of the station front (photo 446), shared by the string band, the cornice and the side arches.
rosette(mesh, centre, size, turn, variant): centre = (o, y, z) on the stone, size = width in metres, turn = quarter turns (fractions are allowed, for arches), variant = 0, 1, 2. About 250 triangles, relief .16 x size."""
import math
import numpy as np
from kit import FAR
# a quarter of the edge: a petal of three round lobes over the corner, a notch on the axis and one beside each lobe: angle, length, height
QUARTER = ((0, .400, .030), (12, .500, .100), (25, .540, .100), (32, .465, .050), (39, .615, .135), (51, .615, .135), (58, .465, .050), (65, .540, .100), (78, .500, .100))
RIBS = 7
def shape(variant):
    """Points in a flower 1 wide: (height, right, up), faces, tints."""
    R = np.random.default_rng(1890 + variant); v, f, t = [], [], []; boss = (.100, .112, .105)[variant]; n = 36; b = 12; u = lambda s: R.uniform(1 - s, 1 + s); at = lambda h, q, a: v.append((h, q * math.cos(a), q * math.sin(a)))
    edge = [(math.radians(q * 90 + a + R.uniform(-1.5, 1.5)), l * u(.04) * (1.12 if variant == 1 and a == 0 else 1), h * u(.12)) for q in range(4) for a, l, h in QUARTER]
    for i in range(b): a = edge[i * 3][0]; at(.045, boss * .95, a); t.append((.80,) * 3)                                    # hollow round the boss
    for r in range(3):                                                                                           # swelling of the lobe, its rolled tip, down to the wall
        for a, l, h in edge: q = (boss + (l - boss) * .66, l, l * .96)[r]; at((h * 1.05 - .005, h + .015, -.03)[r], q, a); t.append(((1., 1.06, .72)[r],) * 3)
    for i in range(b): k = b + i * 3; f += [[i, k + j, k + j + 1] for j in range(3)][:1] + [[i, k + 1, k + 2, (i + 1) % b], [(i + 1) % b, k + 2, b + (i * 3 + 3) % n]]
    f += [[b + r * n + i, b + (r + 1) * n + i, b + (r + 1) * n + (i + 1) % n, b + r * n + (i + 1) % n] for r in range(2) for i in range(n)]
    k = len(v)
    for i in range(2 * RIBS): at(.03, boss * (1.0 if i % 2 else .84), i * math.pi / RIBS); t.append((1. if i % 2 else .7,) * 3)      # ribbed boss
    for i in range(2 * RIBS): at(.135 if i % 2 else .115, boss * .62, i * math.pi / RIBS); t.append((1.08 if i % 2 else .82,) * 3)
    v.append((.155, 0, 0)); t.append((1.05,) * 3); m = 2 * RIBS; f += [[k + i, k + (i + 1) % m, k + m + (i + 1) % m, k + m + i] for i in range(0, m)]; f += [[k + m + i, k + m + (i + 1) % m, k + 2 * m] for i in range(m)]
    for q in range(4):                                                                                            # one drilled hole a petal, now left, now right, of unequal size
        a, w = math.radians(q * 90 + (32 if (q + variant) % 2 else 58) + R.uniform(-3, 3)), .021 * R.uniform(.8, 1.3); q = .345 + R.uniform(-.03, .02)
        k = len(v)
        for i in range(5): c = i * math.tau / 5; d, e = w * 1.7 * math.cos(c), w * .8 * math.sin(c); v.append((None, (q + d) * math.cos(a) - e * math.sin(a), (q + d) * math.sin(a) + e * math.cos(a))); t.append((.15, .105, .072))
        f.append([k + i for i in range(5)])
    P = np.array([(np.nan if h is None else h, y, z) for h, y, z in v]); T = np.array([(q[0], q[j], q[j + 1]) for q in f[:3 * b + 2 * n] for j in range(1, len(q) - 1)])      # lay the holes on the leaves
    for i in np.flatnonzero(np.isnan(P[:, 0])):
        A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; d = (B[:, 1] - A[:, 1]) * (C[:, 2] - A[:, 2]) - (C[:, 1] - A[:, 1]) * (B[:, 2] - A[:, 2]); d = np.where(abs(d) < 1e-9, 1e-9, d); y, z = P[i, 1:] - 0
        s = ((y - A[:, 1]) * (C[:, 2] - A[:, 2]) - (C[:, 1] - A[:, 1]) * (z - A[:, 2])) / d; u = ((B[:, 1] - A[:, 1]) * (z - A[:, 2]) - (y - A[:, 1]) * (B[:, 2] - A[:, 2])) / d
        ok = (s >= -.02) & (u >= -.02) & (s + u <= 1.02); P[i, 0] = np.max((A[:, 0] + s * (B[:, 0] - A[:, 0]) + u * (C[:, 0] - A[:, 0]))[ok], initial=.03) + .012
    return P, f, t
SHAPES = {}
def rosette(mesh, centre, size, turn, variant):
    o, y, z = centre; c, s = math.cos(turn * math.pi / 2), math.sin(turn * math.pi / 2)
    if FAR: w = size / 2; return mesh.add([(o + .02, y + (a * c - b * s) * w, z + (a * s + b * c) * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[0, 1, 2, 3]], 'dressed', tint=(.86, .84, .81))
    variant %= 3
    if variant not in SHAPES: SHAPES[variant] = shape(variant)
    P, f, t = SHAPES[variant]; return mesh.add([(o + h * size, y + (a * c - b * s) * size, z + (a * s + b * c) * size) for h, a, b in P], f, 'dressed', True, t)
