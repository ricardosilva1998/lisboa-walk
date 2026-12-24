# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes in plain code for this place: triangles in a building's own frame (u along its front, v into the house, z up), with light painted into the corners. No Blender.
Frames: FRONT of the Casa do Alentejo and of the Coliseu, both seen from the street, left to right (plan.py)."""
import math, pathlib, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE)); sys.path.append(str(ROOT / 'parts/alfama_core'))
def lin(h, k=1.): c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * k
class Frame:
    def __init__(s, a, b): s.a = np.array(a, float); s.L = math.dist(a, b); s.d = np.subtract(b, a) / s.L; s.n = np.array([-s.d[1], s.d[0]])
    def world(s, T): T = np.asarray(T, float); return np.concatenate([s.a + T[..., :1] * s.d + T[..., 1:2] * s.n, T[..., 2:]], -1)
    def local(s, p): q = np.subtract(p, s.a); return np.stack([q @ s.d, q @ s.n], -1)
class Soup:
    """Triangles by material: .t[material] = list of (T (n,3,3), colour (n,3), or (n,3,3) = one per corner)."""
    def __init__(s): s.t = {}
    def add(s, mat, T, rgb): T = np.asarray(T, float).reshape(-1, 3, 3); c = np.asarray(rgb, float); s.t.setdefault(mat, []).append((T, np.broadcast_to(c, (len(T), 3, 3) if c.ndim == 3 else (len(T), 3)).copy()))      # shortcut: colours per corner only in a material of their own and with no edge longer than write's step (refine cannot cut them)
    def take(s, o, f=lambda T: T):
        """All of another soup, moved by f; a mirrored one is turned right side out."""
        e = f(np.eye(3)[None] * 1.) - f(np.zeros((1, 3, 3))); flip = np.linalg.det(e[0]) < 0
        for m, l in o.t.items():
            for T, c in l: T = f(T); s.t.setdefault(m, []).append((T[:, ::-1] if flip else T, c))
    def faces(s, mat, polys, rgb, to):
        """Flat faces, each a list of corners; to = direction they look (vector), or 'out' = away from their common middle."""
        mid = np.mean([np.mean(p, 0) for p in polys], 0); out = []
        for p in polys:
            p = np.asarray(p, float); n = np.cross(p[1] - p[0], p[2] - p[0])
            if np.linalg.norm(n) < 1e-9 and len(p) > 3: n = np.cross(p[2] - p[0], p[3] - p[0])
            w = p.mean(0) - mid if isinstance(to, str) else np.asarray(to, float)
            if n @ w < 0: p = p[::-1]
            out += [(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)]
        s.add(mat, out, rgb)
    def box(s, mat, u0, u1, v0, v1, z0, z1, rgb, skip=''):
        c = lambda *q: [(x, y, z) for x, y, z in q]; F = dict(u=c((u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)), U=c((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)), v=c((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)), V=c((u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)), z=c((u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0)), Z=c((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1))); W = dict(u=(-1, 0, 0), U=(1, 0, 0), v=(0, -1, 0), V=(0, 1, 0), z=(0, 0, -1), Z=(0, 0, 1))
        for k in F:
            if k not in skip: s.faces(mat, [F[k]], rgb, W[k])
    def plate(s, mat, poly, put, rgb, to):
        """A shapely polygon (holes allowed) laid into space by put(x, y) -> (u, v, z)."""
        for g in getattr(poly, 'geoms', [poly]):
            if g.geom_type == 'Polygon' and g.area > 1e-6: s.faces(mat, [[put(*q[:2]) for q in t.exterior.coords[:3]] for t in shapely.constrained_delaunay_triangles(g).geoms], rgb, to)
    def lathe(s, mat, prof, at, rgb, n=12, flat=False):
        """prof [(radius, z)...] from bottom to top, turned round at (u, v, z)."""
        a = np.linspace(0, math.tau, n + 1) + (math.pi / n if flat else 0); P = np.array([[(at[0] + r * math.cos(w), at[1] + r * math.sin(w), at[2] + z) for w in a] for r, z in prof])
        for i in range(len(prof) - 1): A, B = P[i], P[i + 1]; s.add(mat, np.concatenate([np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)]), rgb)
    def bar(s, mat, a, b, r, rgb, up=(0, 0, 1)):
        """Square bar of half width r from a to b."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); x = np.cross(d, up); x = x / np.linalg.norm(x) if np.linalg.norm(x) > .05 else np.array([1., 0, 0]); y = np.cross(d, x); q = [x * i * r + y * j * r for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): j = (i + 1) % 4; s.faces(mat, [[a + q[i], a + q[j], b + q[j], b + q[i]]], rgb, q[i] + q[j])
    def count(s): return sum(len(T) for l in s.t.values() for T, _ in l)
def refine(T, C, step):
    """Cuts every edge longer than step in the middle, the same on both sides of it: no gaps."""
    done = []
    while len(T):
        l = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); k = l.argmax(1); big = l.max(1) > step; done.append((T[~big], C[~big])); T, C, k = T[big], C[big], k[big]
        if not len(T): break
        assert C.ndim == 2, 'colours per corner cannot be cut'; r = np.arange(len(T)); a, b, c = T[r, k], T[r, (k + 1) % 3], T[r, (k + 2) % 3]; m = (a + b) / 2; T = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); C = np.concatenate([C, C])
    return np.concatenate([d[0] for d in done]), np.concatenate([d[1] for d in done])
def normals(T, smooth):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.repeat(n[:, None], 3, 1)
    if smooth: _, i = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True); a = np.zeros((i.max() + 1, 3)); np.add.at(a, i.ravel(), n.reshape(-1, 3)); a = a[i.ravel()].reshape(-1, 3, 3); n = np.where((a * n).sum(2, keepdims=True) > .6 * np.linalg.norm(a, axis=2, keepdims=True) * np.linalg.norm(n, axis=2, keepdims=True), a, n)
    return n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-12)
def write(path, soups, light=None, step=.8, look={}, smooth=()):
    """soups: name -> (soup, frame). One mesh a soup and material. light(P, N) -> colour factor per corner, in the soup's own frame; or name -> such a function. look: material -> (roughness, extra glTF entries)."""
    from glb import Glb
    g = Glb(); n = 0
    for name, (s, F) in soups.items():
        shade = light.get(name) if isinstance(light, dict) else light
        for mat, l in s.t.items():
            T, C = np.concatenate([a for a, _ in l]), np.concatenate([c for _, c in l]); rough, extra = look.get(mat, (.85, {}))
            if shade and 'emissiveFactor' not in extra: T, C = refine(T, C, step); N = normals(T, mat in smooth); col = (C if C.ndim == 3 else C[:, None]) * shade(T.reshape(-1, 3), N.reshape(-1, 3)).reshape(-1, 3, 3)
            else: col = np.repeat(C[:, None], 3, 1)
            n += g.mesh(f'{name}__{mat}', F.world(T), col, mat, rough, smooth=mat in smooth); m = g.J['materials'][g.mat[mat]]; m.update({k: v for k, v in extra.items() if k != 'alpha'})
            if 'alpha' in extra: m['pbrMetallicRoughness']['baseColorFactor'] = [1., 1., 1., extra['alpha']]
    g.save(path); return n, len(g.J['meshes']), path.stat().st_size
