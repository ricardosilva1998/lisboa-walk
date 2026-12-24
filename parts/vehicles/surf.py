# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Smooth body surfaces for vehicles, plain numpy (no Blender).
A body is one function F(p) < 0 inside, built from smoothed 2D profiles and rounded unions / intersections, so its
surface and normals are smooth everywhere. Panels are cut from it: a loop of points on the surface, seen along a view
direction, is triangulated in 2D and lifted back onto F. Normals always come from F, so cuts leave no dents."""
import numpy as np

class Curve:
    """Function v(u) through control points (monotone cubic), then smoothed with a gaussian of width s: no wobble, no kinks"""
    def __init__(self, pts, s=.04, du=.001):
        p = np.array(sorted(pts), float); u, v = p[:, 0], p[:, 1]
        self.a = u[0] - 4 * s - .05; self.du = du; g = np.arange(self.a, u[-1] + 4 * s + .05, du)
        h = np.diff(u); d = np.diff(v) / h; m = np.zeros(len(u)); m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(u) - 1):
            if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        i = np.clip(np.searchsorted(u, g) - 1, 0, len(h) - 1); t = (g - u[i]) / h[i]; tc = np.clip(t, 0, 1)
        y = (1 + 2 * tc) * (1 - tc) ** 2 * v[i] + tc * (1 - tc) ** 2 * h[i] * m[i] + tc ** 2 * (3 - 2 * tc) * v[i + 1] + tc ** 2 * (tc - 1) * h[i] * m[i + 1]
        y += np.where(t < 0, (g - u[0]) * m[0], 0) + np.where(t > 1, (g - u[-1]) * m[-1], 0)      # straight on beyond the ends
        if s > 0:
            k = np.arange(-int(4 * s / du), int(4 * s / du) + 1) * du; w = np.exp(-.5 * (k / s) ** 2); w /= w.sum(); n = len(k) // 2
            y = np.convolve(np.pad(y, n, mode='reflect', reflect_type='odd'), w, 'valid')
        self.v = y; self.n = len(y)
    def __call__(self, u):
        t = (np.asarray(u, float) - self.a) / self.du; i = np.clip(t.astype(int), 0, self.n - 2); return self.v[i] + (t - i) * (self.v[i + 1] - self.v[i])   # beyond the table: straight on

def rmax(a, b, r, p=2.5):
    """Intersection with a rounded edge; p > 2 starts and ends the rounding without a jump in curvature"""
    return np.minimum(np.maximum(a, b), -r) + (np.maximum(a + r, 0) ** p + np.maximum(b + r, 0) ** p) ** (1 / p)
def rmin(a, b, r, p=2.5): return -rmax(-a, -b, r, p)
def bump(t): return np.exp(-.5 * t * t)
def soft(t, w): return w * np.logaddexp(0, t / w)          # ramp max(t, 0) with a corner of width w
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)

def normal(F, p, h=.0025):
    n = np.stack([F(p + e) - F(p - e) for e in np.eye(3) * h], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)

def cast(F, q, d, far=3.5, step=.05, off=0.):
    """First hit of rays that come from q + far * d and travel along -d. off < 0: surface that much below the skin"""
    q, d = np.asarray(q, float), np.asarray(d, float); t = np.full(len(q), far); G = lambda t: F(q + t[:, None] * d) - off
    hit = np.zeros(len(q), bool); v = G(t); lo = t.copy()
    for _ in range(int(2 * far / step)):
        act = ~hit
        if not act.any(): break
        idx = np.nonzero(act)[0]; s = np.clip(np.abs(v[idx]) * .6, .002, step * 4); tn = t[idx] - s; vn = F(q[idx] + tn[:, None] * d) - off
        h = vn < 0; lo[idx] = t[idx]; t[idx] = tn; v[idx] = vn; hit[idx[h]] = True
        if (tn < -far).all(): break
    a, b = t.copy(), lo.copy()                             # a inside, b outside
    for _ in range(22): m = (a + b) / 2; i = G(m) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
    return q + ((a + b) / 2)[:, None] * d, hit

class View:
    """Looks along -d. to2(p): plane coordinates; lift(uv): the point of F seen there"""
    def __init__(self, d, up=(0, 0, 1), c=(0, 0, 0)):
        self.d = np.array(d, float) / np.linalg.norm(d); r = np.cross(up, self.d); self.r = r / np.linalg.norm(r); self.u = np.cross(self.d, self.r); self.c = np.array(c, float)
    def to2(self, p): p = np.asarray(p, float) - self.c; return np.stack([p @ self.r, p @ self.u], -1)
    def lift(self, F, uv, off=0.):
        uv = np.asarray(uv, float); q = self.c + uv[:, :1] * self.r + uv[:, 1:2] * self.u; p, hit = cast(F, q, self.d, off=off)
        for k in np.nonzero(~hit)[0]:           # just past the rim of a coarse mesh: the nearest point of the ray, up to 3 cm away
            r = q[k] + np.linspace(3.5, -3.5, 1401)[:, None] * self.d; v = F(r) - off; m = v.argmin()
            if v[m] > .03: raise ValueError(f'ray misses the body by {v[m]:.3f}, from {q[k].round(3)} along {self.d.round(2)}')
            p[k] = r[m] - normal(F, r[m:m + 1])[0] * v[m]
        return p
SIDE = View((1, 0, 0)); TOP = View((0, 0, 1), up=(0, 1, 0)); FRONT = View((0, -1, 0)); REAR = View((0, 1, 0))   # SIDE uv = (y, z), TOP uv = (x, y), FRONT uv = (x, z), REAR uv = (-x, z)

def spline(pts, n=24, closed=False):
    """Centripetal Catmull-Rom through points of any dimension, n steps per span"""
    p = np.array(pts, float)
    if len(p) == 2 and not closed: return p[0] + np.linspace(0, 1, n + 1)[:, None] * (p[1] - p[0])
    q = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        t1 = np.linalg.norm(b - a) ** .5 + 1e-9; t2 = t1 + np.linalg.norm(c - b) ** .5 + 1e-9; t3 = t2 + np.linalg.norm(d - c) ** .5 + 1e-9; t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A1 = a + (b - a) * t / t1; A2 = b + (c - b) * (t - t1) / (t2 - t1); A3 = c + (d - c) * (t - t2) / (t3 - t2); B1 = A1 + (A2 - A1) * t / t2; B2 = A2 + (A3 - A2) * (t - t1) / (t3 - t1); out.append(B1 + (B2 - B1) * (t - t1) / (t2 - t1))
    if not closed: out.append(p[-1:])
    return np.concatenate(out)

def fillet(poly, r, n=6, min_angle=25):
    """Round the corners of a closed 2D (or 3D) polyline with radius r (a number, or one per point)"""
    p = np.asarray(poly, float); out = []; R = np.broadcast_to(r, len(p))
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w); u, w = u / lu, w / lw; ang = np.arccos(np.clip(u @ w, -1, 1))
        if np.degrees(np.pi - ang) < min_angle or R[i] <= 0: out.append(b[None]); continue
        t = min(R[i] / np.tan(ang / 2), .49 * lu, .49 * lw); s = np.linspace(0, 1, n)[:, None]; A, B = b + u * t, b + w * t; k = np.sin(ang / 2)
        w0 = (1 - s) ** 2 + 2 * s * (1 - s) * k + s ** 2; out.append(((1 - s) ** 2 * A + 2 * s * (1 - s) * k * b + s ** 2 * B) / w0)
    return np.concatenate(out)

def thin(p, tol, longest, closed=False, turn=None):
    """Keep the points of a dense polyline that the shape needs: chord error < tol, chords < longest, direction changes by at most turn degrees per chord (so round outlines look round)"""
    p = np.asarray(p, float); keep = [0]; i = 0; q = np.vstack([p, p[:1]]) if closed else p; d = np.gradient(q[:, :3], axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12); c0 = -2 if turn is None else np.cos(np.radians(turn))
    while i < len(q) - 1:
        j = i + 1; lo, hi = i + 1, len(q) - 1
        def ok(j):
            c = q[j] - q[i]; L = np.linalg.norm(c)
            if L > longest: return j == i + 1
            if j == i + 1 or L < 1e-9: return True
            if d[i] @ d[j] < c0: return False
            s = q[i + 1:j] - q[i]; t = np.clip(s @ c / L ** 2, 0, 1); return np.linalg.norm(s - t[:, None] * c, axis=1).max() < tol
        while j < len(q) - 1 and ok(j + 1): j += 1
        keep.append(j); i = j
    return q[keep[:-1]] if closed else q[keep]

def resample(p, ds):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(2, int(np.ceil(s[-1] / ds)) + 1)); return np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], -1)

def inside(poly, q):
    """Even-odd test of points q in polygon"""
    x, y = q[:, 0], q[:, 1]; r = np.zeros(len(q), bool); a = poly; b = np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def area(p): x, y = p[:, 0], p[:, 1]; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
