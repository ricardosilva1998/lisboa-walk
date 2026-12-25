# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved stone for the pavilion: rounded strokes (scrolls, leaves, garlands, shields) melt into one height field over the wall, so it catches light like relief, not like cut-out board.
A stroke is (points (n, 2) in metres across and up, radius or radii, bulge); carve() puts strokes on a wall.      Self-check: parts/parque/run.sh ornament.py"""
import numpy as np


def stroke(p, r, bulge=1.0):
    p = np.array(p, float)
    return p, np.broadcast_to(np.asarray(r, float), len(p)).copy() if np.ndim(r) == 0 or len(np.atleast_1d(r)) == len(p) else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r), bulge


def mirror(strokes):
    return [*strokes, *[(p * [-1, 1], r, b) for p, r, b in strokes]]


def moved(strokes, x=0.0, z=0.0, k=1.0):
    return [(p * k + [x, z], r * k, b) for p, r, b in strokes]


def volute(x, z, size, start, turns=1.6, hand=1, r=0.16):
    """A scroll: from the outside (angle start, distance size) winding inwards to its eye."""
    t = np.linspace(0, 1, int(14 * turns) + 2)
    a, d = start + hand * t * turns * 2 * np.pi, size * (1 - t) ** 0.8
    return [stroke(np.c_[x + d * np.cos(a), z + d * np.sin(a)], np.linspace(r * size * 1.5, r * size, len(t))), stroke([(x, z)] * 2, size * 0.26, 1.2)]


def leaf(x, z, angle, length, width=0.42):
    """An acanthus leaf: a rib and lobes to both sides, the tip bent outwards."""
    c, s = np.cos(angle), np.sin(angle)
    at = lambda u, v: (x + u * c - v * s, z + u * s + v * c)
    w = width * length
    out = [stroke([at(0, 0), at(length * 0.6, 0), at(length, 0)], [w * 0.30, w * 0.26, w * 0.16], 1.25)]
    for k, q in ((0.15, 0.8), (0.42, 1.0), (0.68, 0.75)):
        for o in (-1, 1):
            out.append(stroke([at(length * k, 0), at(length * (k + 0.20), o * w * 0.62 * q)], [w * 0.22, w * 0.13]))
    return out


def head(x, z, k):
    """A bearded mask with curls, as over the narrow fields (photo 43)."""
    out = [stroke([(0, -0.1), (0, 0.25)], 0.30, 1.3), stroke([(0, 0.02), (0, 0.14)], 0.07, 5.2), stroke([(-0.13, 0.2), (0.13, 0.2)], 0.05, 6)]
    for a in np.linspace(-0.5, np.pi + 0.5, 9):
        out.append(stroke([(0.40 * np.cos(a), 0.2 + 0.40 * np.sin(a))] * 2, 0.13, 1.2))
    for a in np.linspace(-2.7, -0.45, 6):
        out.append(stroke([(0.18 * np.cos(a), -0.1 + 0.1 * np.sin(a)), (0.45 * np.cos(a), -0.2 + 0.52 * np.sin(a))], [0.11, 0.05], 1.1))
    return moved(out, x, z, k)


def capital(w, h):
    """Leafy capital: three leaves, two scrolls under a plate; foot at 0, w wide at the top."""
    out = [stroke([(-w * 0.5, h * 0.93), (w * 0.5, h * 0.93)], h * 0.075), *volute(-w * 0.36, h * 0.68, w * 0.17, 1.2, 1.4, 1), *volute(w * 0.36, h * 0.68, w * 0.17, np.pi - 1.2, 1.4, -1)]
    for x, a, q in ((-w * 0.30, 1.75, 0.55), (0, np.pi / 2, 0.75), (w * 0.30, np.pi - 1.75, 0.55)):
        out += leaf(x, 0.03 * h, a, h * q, 0.5)
    return out


def garland(x0, x1, z, sag, r):
    t = np.linspace(0, 1, 9)
    return [stroke([(x0 + (x1 - x0) * k, z - sag * 4 * k * (1 - k))] * 2, r * (0.8 + 0.35 * (i % 2)), 1.1) for i, k in enumerate(t)]


def height(strokes, X, Z):
    """height over the wall, and for points outside every stroke the nearest point on an outline"""
    h, near, S = np.zeros(X.shape), np.full(X.shape, -np.inf), np.stack([X, Z], -1).astype(float)
    for p, r, bulge in strokes:
        for a, b, ra, rb in zip(p, p[1:], r, r[1:]):
            d = b - a
            t = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
            ax, az, rt = a[0] + t * d[0], a[1] + t * d[1], ra + (rb - ra) * t
            far = np.hypot(X - ax, Z - az)
            q = rt ** 2 - far ** 2
            better = rt - far > near
            k = rt / np.maximum(far, 1e-9)
            S[better] = np.stack([ax + (X - ax) * k, az + (Z - az) * k], -1)[better]
            near = np.maximum(near, rt - far)
            h = np.maximum(h, bulge * np.sqrt(np.clip(q, 0, None)))
    return h, S


def carve(M, strokes, c, e, o, col, depth=1.0, cell=0.06, back=0.16):
    """strokes at c (3D foot), across along e, standing out towards o; its rim runs back into the wall by `back`. M: Soup of the smooth material."""
    P = np.concatenate([np.r_[p - r[:, None], p + r[:, None]] for p, r, _ in strokes])
    (x0, z0), (x1, z1) = P.min(0) - cell, P.max(0) + cell
    X, Z = np.meshgrid(np.arange(x0, x1 + cell, cell), np.arange(z0, z1 + cell, cell), indexing="ij")
    h, S = height(strokes, X, Z)
    h, out = h * depth, h <= 0
    X, Z = np.where(out, S[..., 0], X), np.where(out, S[..., 1], Z)      # the outline is the true curve, not steps of the grid
    V = np.asarray(c, float) + X[..., None] * e + Z[..., None] * np.array([0, 0, 1.0]) + np.where(out, -back, h)[..., None] * o
    a, b, d, f = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    on = lambda *k: np.maximum.reduce(k) > 0      # triangles wholly outside lie hidden in the wall
    up, lo = on(h[:-1, :-1], h[1:, :-1], h[1:, 1:]), on(h[:-1, :-1], h[1:, 1:], h[:-1, 1:])
    T = np.concatenate([np.stack([a, b, d], 2)[up], np.stack([a, d, f], 2)[lo]])
    if np.cross(e, [0, 0, 1.0]) @ o < 0:
        T = T[:, ::-1]
    # hollows lie darker, as dust and shadow do there
    q = np.concatenate([np.stack([h[:-1, :-1], h[1:, :-1], h[1:, 1:]], 2)[up], np.stack([h[:-1, :-1], h[1:, 1:], h[:-1, 1:]], 2)[lo]])
    if np.cross(e, [0, 0, 1.0]) @ o < 0:
        q = q[:, ::-1]
    tone = 0.74 + 0.26 * np.clip(q / max(np.percentile(h[h > 0], 60), 1e-6), 0, 1)
    M.add(T, np.asarray(col) * tone[..., None])


if __name__ == "__main__":
    class Take:
        def add(s, T, C): s.T, s.C = T, C
    m = Take()
    carve(m, mirror(volute(1, 1, 0.5, 0) + leaf(0.3, 0, 1.2, 1)), (0, 0, 0), np.array([1.0, 0, 0]), np.array([0, -1.0, 0]), (1, 1, 1))
    n = np.cross(m.T[:, 1] - m.T[:, 0], m.T[:, 2] - m.T[:, 0])
    area = np.linalg.norm(n, axis=1)
    assert len(m.T) > 300 and np.isfinite(m.T).all() and area[n[:, 1] > 1e-9].sum() < 0.01 * area.sum(), "relief looks into the wall"      # slivers in inner corners are allowed
    assert abs(m.T[..., 0].min() + m.T[..., 0].max()) < 0.13, "not symmetric"
    print("ornament ok", len(m.T))
