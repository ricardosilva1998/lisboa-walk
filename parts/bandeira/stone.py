# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The stone of Sá da Bandeira: chamfered blocks from outlines and profiles. bodies() -> loose bodies [(verts, faces)] for the build, look(h) -> the same as a field for the viewer.
A block: (middle x, y, half x, half y, chamfer, [(outward, z), ...] from bottom to top)."""
import numpy as np
import model as M
CAP = lambda t: [(-.03, t - .10), (.035, t - .085), (.05, t - .06), (.05, t - .02), (.03, t)]
FOOT = lambda b: [(.08, b - .02), (.08, b + .11), (.05, b + .13), (.02, b + .19), (0, b + .21)]
def ledge(x, y0, y1, dz): return (0, (y0 + y1) / 2, x, (y1 - y0) / 2, 0, FOOT(M.STEPS[-1][1]) + CAP(M.LEDGE - dz))      # each wing a few millimetres lower: no two tops in one plane
BLOCKS = [ledge(.87, -1.70, 1.70, 0), ledge(1.22, -1.48, 1.48, .004), ledge(1.52, -1.30, 1.30, .008),
          (0, 0, .82, .92, .17, [(.12, M.LEDGE), (.12, 1.99), (.14, 2.01), (.14, 2.05), (.09, 2.09), (.05, 2.12), (.05, 2.16), (.02, 2.18), (0, 2.21), (0, 3.93), (.025, 3.95), (.025, 3.99), (0, 4.01), (0, 4.12), (.05, 4.16), (.07, 4.21), (.18, 4.24), (.20, 4.26), (.20, 4.35), (.17, 4.37), (.02, 4.39), (.02, M.TOP)])]
PLATE = (0, 0, .74, .78, .20, [(0, M.TOP), (0, M.PLATE - .01), (-.01, M.PLATE)])      # bronze
PANEL = (.53, 2.36, 3.80, .022)      # half width, bottom, top, depth of the sunk field on the front, back and sides

def ring(b, o):
    x, y, a, c, k, _ = b; a, c = a + o, c + o
    return np.array([(-a + k, -c), (a - k, -c), (a, -c + k), (a, c - k), (a - k, c), (-a + k, c), (-a, c - k), (-a, -c + k)] if k else [(-a, -c), (a, -c), (a, c), (-a, c)]) + (x, y)
def block(b):
    n = 8 if b[4] else 4; v = np.concatenate([np.column_stack([ring(b, o), np.full(n, z)]) for o, z in b[5]]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(b[5]) - 1) for j in range(n)]
    return v, f + [tuple(range(len(v) - n, len(v)))]
def box(lo, hi, e=.006):
    """A block of a step with a small worn edge."""
    b = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, 0, [(-e / 2, lo[2]), (-e / 2, hi[2] - e * 1.5), (-e * 2, hi[2])]); return block(b)
def steps():
    out = []; r = np.random.default_rng(45); low = -.30      # into the ground
    for i, (w, top) in enumerate(M.STEPS):
        d = M.STEPS[i + 1][0] - .05 if i < 2 else 1.4      # how far the slabs reach inwards under the next step
        for s in (-1, 1):
            for lo_, hi_, flip in ((-w, w, 0), (-d, d, 1)):      # front and back run through, the sides between them
                n = 3 if i else 4; c = np.r_[lo_, np.linspace(lo_, hi_, n + 1)[1:-1] + r.uniform(-.25, .25, n - 1), hi_]
                for a, b in zip(c[:-1], c[1:]): q = sorted((s * d, s * w)); out.append(box(*((((a, q[0], low), (b, q[1], top)) if not flip else ((q[0], a, low), (q[1], b, top))))))
        low = top - .02
    out.append(box((-1.45, -1.45, .5), (1.45, 1.45, M.STEPS[-1][1] - .004))); return out
def panels():
    """The sunk fields: a thin frame stands proud of the die instead of a cut into it."""
    w, a, b, t = PANEL; out = []
    for k in range(4):
        d = (.92, .82, .92, .82)[k]; e = (.65, .75, .65, .75)[k]; c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; w_ = w + (e - .65)
        for x0, x1, z0, z1 in ((-e, -w_, 2.215, 3.928), (w_, e, 2.215, 3.928), (-w_, w_, 2.215, a), (-w_, w_, b, 3.928)):
            i = .012; v = np.array([(x0, -d, z0), (x1, -d, z0), (x1, -d, z1), (x0, -d, z1), (x0 + i, -d - t, z0 + i), (x1 - i, -d - t, z0 + i), (x1 - i, -d - t, z1 - i), (x0 + i, -d - t, z1 - i)]); v = np.column_stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]]); out.append((v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    return out
def bodies(): return steps() + [block(b) for b in BLOCKS] + panels()

def look(h):
    from people import sdf
    F = sdf.Field((-3.1, -3.1, 0), (3.1, 3.1, 4.75), h); X, Y, Z = np.meshgrid(*[F.lo[i] + F.h * np.arange(F.n[i]) for i in range(3)], indexing='ij', sparse=True); d = np.full(tuple(F.n), 9, 'f4')
    for x, y, a, c, k, pr in BLOCKS + [PLATE] + [(0, 0, w, w, 0, [(0, 0), (0, t)]) for w, t in M.STEPS]:
        o, z = np.array(pr).T; r = np.interp(Z, z + np.arange(len(z)) * 1e-6, o); u, w = np.abs(X - x) - a, np.abs(Y - y) - c; p = np.maximum(np.maximum(u, w), (u + w + k) / 2 ** .5 if k else u); d = np.minimum(d, np.maximum(p - r, np.maximum(z[0] - Z, Z - z[-1])))
    F.d[...] = np.clip(d, -1, 1); return F
def plate(h):
    from people import sdf
    x, y, a, c, k, pr = PLATE; z0, z1 = pr[0][1] - .03, M.PLATE; return sdf.Field((-.85, -.9, 4.45), (.85, .9, 4.75), h).add((np.array((-a, -c, z0)), np.array((a, c, z1)), lambda X, Y, Z: np.maximum(np.maximum(np.maximum(np.abs(X) - a, np.abs(Y) - c), (np.abs(X) - a + np.abs(Y) - c + k) / 2 ** .5), np.maximum(Z - z1, z0 - Z))), .01)
def far():
    """A few big blocks for the far version: (corners, triangles, colours), no corner shared, so that the edges stay hard."""
    B = [block((0, 0, w, w, 0, [(0, a), (0, b)])) for (w, b), a in zip(M.STEPS, (0, *[t - .02 for _, t in M.STEPS]))] + [block((*b[:5], [(.07, M.STEPS[-1][1]), (0, 1.12), (.03, b[5][-1][1])])) for b in BLOCKS[:3]]
    B.append(block((*BLOCKS[3][:5], [(.13, M.LEDGE), (.13, 2.05), (0, 2.21), (0, 4.10), (.19, 4.25), (.19, 4.37), (.02, 4.38), (.02, M.TOP)]))); v, f, c = [], [], []
    for p, F in B:
        for q in F:
            for i in range(1, len(q) - 1): t = p[[q[0], q[i], q[i + 1]]]; n = np.cross(t[1] - t[0], t[2] - t[0]); n = n / (np.linalg.norm(n) + 1e-9); k = .72 if n[2] > .7 else .55 if n[2] < -.3 else 1.; f.append(np.arange(3) + 3 * len(f)); v.append(t); c.append(np.tile(np.array((.60, .55, .45)) * k, (3, 1)))
    return np.concatenate(v).astype('f4'), np.array(f, 'i4'), np.concatenate(c)
if __name__ == '__main__':      # every face looks outwards, sizes as in model.py
    B = bodies(); n = sum(len(q) - 2 for _, f in B for q in f); v = np.concatenate([v for v, _ in B]); print(len(B), 'blocks', n, 'triangles', v.min(0), v.max(0)); assert np.allclose(v[:, 2].max(), M.TOP) and n < 4000
    for v, f in B:      # no edge twice in the same direction, and the volume over the open foot is positive
        v = np.asarray(v) - (*np.asarray(v)[:, :2].mean(0), np.asarray(v)[:, 2].min()); E = [(q[i], q[i - 1]) for q in f for i in range(len(q))]; assert len(set(E)) == len(E)
        if len(f) > 5: assert sum(v[q[0]] @ np.cross(v[q[i]], v[q[i + 1]]) for q in f for i in range(1, len(q) - 1)) > 0
