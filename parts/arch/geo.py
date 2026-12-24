# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes for the arch, plain numpy. Frame of the arch: u east, v north, z up. Frame of a front (as in ../buildings): o out of the wall, y to the right, z up; put() turns a front into its place."""
import math, pathlib, random, sys, types
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'buildings'))
try: import bpy
except ImportError: sys.modules['bpy'] = types.ModuleType('bpy')
from mesh import Mesh, inset, box, prism, strip, run, tube, lathe, ball

def put(m, part, at, face='S'):
    """at = (u, v, z) of the front's origin; face: the side the front looks to."""
    c, s = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[face]     # direction of o; y runs to the right of somebody looking at the front
    return paste(m, part, lambda p: np.c_[at[0] + c * p[:, 0] - s * p[:, 1], at[1] + s * p[:, 0] + c * p[:, 1], at[2] + p[:, 2]])
def paste(m, part, fn, flip=False):
    if not part.f: return m
    k = Mesh(); k.join(part); k.v = [tuple(p) for p in fn(np.array(part.v, float))]
    if flip: k.f = [f[::-1] for f in k.f]; k.uv = {i: u[::-1] for i, u in k.uv.items()}
    m.join(k); return m
def mirrored(part): return paste(Mesh(), part, lambda p: p * (-1, 1, 1), True)
def offset(path, d, closed):
    p = np.asarray(path, float)
    if closed: return inset(p, -d)
    a = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); return inset(a, -d)[1:-1]
def sweep(m, path, prof, mat='stone', closed=True, tint=(1, 1, 1), skip=()):
    """Moulding profile [(d outwards, z)...] from bottom to top led along a path that keeps the solid on its left. skip: edges left out."""
    R = [offset(path, d, closed) for d, _ in prof]; n = len(path)
    for i in range(n if closed else n - 1):
        if i in skip: continue
        j = (i + 1) % n; strip(m, [(*r[j], z) for r, (_, z) in zip(R, prof)], [(*r[i], z) for r, (_, z) in zip(R, prof)], mat, False, tint)
    return m
def cube(m, u0, u1, v0, v1, z0, z1, mat='stone', tint=(1, 1, 1), bottom=True):
    v = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0), (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
    return m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]] + ([[3, 2, 1, 0]] if bottom else []), mat, tint=tint)
def arc_pts(c, zs, r, n, a0=0., a1=math.pi):
    """From left (seen from the front) over the top to the right; stilted pieces are up to the caller."""
    t = np.linspace(a1, a0, n + 1); return np.c_[c + r * np.cos(t), zs + r * np.sin(t)]
def quarter(d0, z0, d1, z1, first='d', n=4):
    """Quarter round between two corners of a profile; first: which coordinate moves first."""
    t = np.linspace(0, math.pi / 2, n + 1); a, b = (np.sin(t), 1 - np.cos(t)) if first == 'd' else (1 - np.cos(t), np.sin(t)); return [(d0 + (d1 - d0) * x, z0 + (z1 - z0) * y) for x, y in zip(a, b)]
def ogee(d0, z0, d1, z1, n=3): dm, zm = (d0 + d1) / 2, (z0 + z1) / 2; return quarter(d0, z0, dm, zm, 'z', n)[:-1] + quarter(dm, zm, d1, z1, 'd', n)
def ovolo(d0, z0, d1, z1, n=3): return quarter(d0, z0, d1, z1, 'd', n)
def ring(m, pts, prof, mat='stone', tint=(1, 1, 1), smooth=True):
    """Archivolt: profile [(r offset, o)...] from inside to outside led along an arch line; pts(r) gives the line for that offset."""
    L = [[(o, y, z) for y, z in pts(r)] for r, o in prof]
    for a, b in zip(L, L[1:]): strip(m, a, b, mat, smooth, tint)
    return m
def arched_wall(m, y0, y1, z0, z1, c, a, zs, mat='wall', n=12, o=0., deep=0., tint=(1, 1, 1), inner=None):
    """Wall with an arched opening of half width a and spring zs down to z0; deep: depth of the reveal."""
    P = arc_pts(c, zs, a, n)
    if c - a > y0: m.add([(o, y0, z0), (o, c - a, z0), (o, c - a, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint)
    if y1 > c + a: m.add([(o, c + a, z0), (o, y1, z0), (o, y1, z1), (o, c + a, z1)], [[0, 1, 2, 3]], mat, tint=tint)
    m.add([(o, y, z) for y, z in P] + [(o, y, z1) for y, _ in P], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], mat, tint=tint)
    if deep: Q = [(c - a, z0), *P, (c + a, z0)]; strip(m, [(o - deep, y, z) for y, z in Q], [(o, y, z) for y, z in Q], inner or mat, False, tint)
    return m
def tris(m): return sum(len(f) - 2 for f in m.f)
