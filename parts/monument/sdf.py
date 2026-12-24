# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small signed-distance sculpting kit on a numpy voxel grid (copied from parts/statues/sdf.py on 2026-12-22, own copy). Negative is inside. Z up."""
import numpy as np
F = np.float32
V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)

def frame(front, up):
    """Rotation whose columns are the figure's left, back and up."""
    y = -unit(front); x = unit(np.cross(y, up)); return np.stack([x, y, np.cross(x, y)], 1)

def spline(p, n):
    """Catmull-Rom through the rows of p, n samples per span."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(out + [p[-1:]])

class Field:
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.asarray(lo, float), h; s.n = np.ceil((np.asarray(hi) - s.lo) / h).astype(int) + 1
        s.ax = [(s.lo[i] + h * np.arange(s.n[i])).astype(F) for i in range(3)]; s.d = np.full(s.n, 1, F)
    def box(s, lo, hi, m):
        a = np.clip(np.floor((np.asarray(lo) - m - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((np.asarray(hi) + m - s.lo) / s.h).astype(int) + 1, 0, s.n)
        sl = tuple(slice(i, j) for i, j in zip(a, b)); return sl, [g[k].reshape([-1 if i == j else 1 for j in range(3)]) for i, (g, k) in enumerate(zip(s.ax, sl))]
    def add(s, prim, k=.01, sub=False, disp=None, off=0, m=.05):
        """Blend prim in with a smooth union (or cut it out), k metres wide. disp(X, Y, Z, info) is added to its distance."""
        lo, hi, fn = prim; sl, X = s.box(lo, hi, max(m, k * 1.3) + abs(off))
        if 0 in s.d[sl].shape: return s
        d = fn(*X); d, info = d if isinstance(d, tuple) else (d, None)
        d = d - F(off)
        if disp: d = d + disp(*X, info).astype(F)
        a = s.d[sl]; d = d.astype(F)
        if sub: a, d = -a, d
        h = np.maximum(k - np.abs(a - d), 0) / k; r = np.minimum(a, d) - h * h * k / 4
        s.d[sl] = -r if sub else r; return s
    def merge(s, o, k=.01):
        """Union with another field on the same grid."""
        h = np.maximum(k - np.abs(s.d - o.d), 0) / k; s.d = np.minimum(s.d, o.d) - h * h * k / 4; return s
    def solid(s, v, f, k=.01, band=.05):
        """Blend in a closed mesh (vertices, triangles); distances are exact up to band metres from its surface."""
        import openvdb
        g = openvdb.FloatGrid.createLevelSetFromPolygons((np.asarray(v, float) - s.lo) / s.h, triangles=np.asarray(f, np.uint32), halfWidth=max(band, k * 1.5) / s.h)
        d = np.empty(s.n, F); g.copyToArray(d); d *= F(s.h); h = np.maximum(k - np.abs(s.d - d), 0) / k; s.d = np.minimum(s.d, d) - h * h * k / 4; return s
    def like(s): f = object.__new__(Field); f.__dict__.update(s.__dict__); f.d = np.full(s.n, 1, F); return f
    def at(s, p):
        g = np.clip((np.asarray(p, float) - s.lo) / s.h, 0, s.n - 1.001); i = g.astype(int); f = g - i; r = 0
        for c in np.ndindex(2, 2, 2):
            j = i + c; r = r + s.d[j[:, 0], j[:, 1], j[:, 2]] * np.prod(np.where(c, f, 1 - f), 1)
        return r
    def grad(s, p):
        e = s.h * 1.5; g = np.stack([s.at(p + e * v) - s.at(p - e * v) for v in np.eye(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    def hug(s, p, off=0., toward=None, it=30):
        """Move points onto the surface (off metres outside it); far points first walk to `toward`."""
        p = np.array(p, float)
        for _ in range(it):
            d = s.at(p); far = d > .045; g = s.grad(p); st = g * (np.clip(d - off, -.03, .03) * .8)[:, None]
            if toward is not None:
                w = np.asarray(toward) - p; st = np.where(far[:, None], -.02 * w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-9), st)
            p = p - st
        return p
    def mesh(s):
        import openvdb
        b = .04; g = openvdb.FloatGrid(background=b); g.copyFromArray(np.clip(s.d, -b, b)); p, q = g.convertToQuads(0.); return p * s.h + s.lo, q      # counter-clockwise seen from outside (checked by signed volume)

def _ell(a, b, c, w, t):
    k0 = np.sqrt((a / w)**2 + (b / t)**2 + (c / t)**2); k1 = np.sqrt((a / w**2)**2 + (b / t**2)**2 + (c / t**2)**2); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def ell(c, r, R=None):
    """Ellipsoid, radii r along the columns of R."""
    R = np.eye(3) if R is None else np.asarray(R); r = np.broadcast_to(r, 3).astype(float); c = np.asarray(c, float); e = np.sqrt(((R * r)**2).sum(1))
    def fn(X, Y, Z):
        q = [(X - F(c[0])) * F(R[0, i]) + (Y - F(c[1])) * F(R[1, i]) + (Z - F(c[2])) * F(R[2, i]) for i in range(3)]
        k0 = np.sqrt(sum((q[i] / F(r[i]))**2 for i in range(3))); k1 = np.sqrt(sum((q[i] / F(r[i]**2))**2 for i in range(3))); return k0 * (k0 - 1) / np.maximum(k1, F(1e-6))
    return c - e, c + e, fn

def tube(p, w, t=None, nrm=None, n=6, info=False):
    """Tube through points p; w is the half width, t the half thickness along nrm (a vector or one per point). With info, distances come with (length, angle, radius)."""
    p = np.asarray(p, float); m = len(p); w = np.broadcast_to(np.asarray(w, float), m); t = w if t is None else np.broadcast_to(np.asarray(t, float), m)
    if nrm is None: nrm = V(.13, -.9, .41)
    nrm = np.broadcast_to(np.asarray(nrm, float), (m, 3)); S = spline(np.column_stack([p, w, t, nrm]), n) if m > 2 else np.column_stack([p, w, t, nrm])
    P, W, T, N = S[:, :3], np.maximum(S[:, 3], 1e-3), np.maximum(S[:, 4], 1e-3), S[:, 5:]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); R = np.maximum(W, T)[:, None]
    def fn(X, Y, Z):
        sh = np.broadcast_shapes(X.shape, Y.shape, Z.shape); D = np.full(sh, 1, F); U = [np.zeros(sh, F) for _ in range(3)] if info else None; ax = [X.ravel(), Y.ravel(), Z.ravel()]
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; r = max(R[i, 0], R[i + 1, 0]) + .055; lo, hi = np.minimum(a, b) - r, np.maximum(a, b) + r
            sl = tuple(slice(np.searchsorted(g, l), np.searchsorted(g, u)) for g, l, u in zip(ax, lo, hi))
            if any(q.stop <= q.start for q in sl): continue
            x, y, z = ax[0][sl[0]][:, None, None] - F(a[0]), ax[1][sl[1]][None, :, None] - F(a[1]), ax[2][sl[2]][None, None, :] - F(a[2])
            e = b - a; l2 = e @ e + 1e-12; tt = e / np.sqrt(l2); f = np.clip((x * F(e[0]) + y * F(e[1]) + z * F(e[2])) / F(l2), 0, 1)
            nn = (N[i] + N[i + 1]) / 2; nn = unit(nn - tt * (nn @ tt)); ss = np.cross(tt, nn)
            x, y, z = x - f * F(e[0]), y - f * F(e[1]), z - f * F(e[2]); dot = lambda v: x * F(v[0]) + y * F(v[1]) + z * F(v[2])
            A, B, C = dot(ss), dot(nn), dot(tt); d = _ell(A, B, C, W[i] + f * F(W[i + 1] - W[i]), T[i] + f * F(T[i + 1] - T[i])); c = D[sl]; k = d < c; c[k] = d[k]
            if info:
                U[0][sl][k] = (L[i] + f * F(L[i + 1] - L[i]))[k]; U[1][sl][k] = np.arctan2(A, B)[k]; U[2][sl][k] = np.broadcast_to(W[i] + f * F(W[i + 1] - W[i]), d.shape)[k]
        return (D, U) if info else D
    return (P - R).min(0), (P + R).max(0), fn

def smooth(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
