# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared tools for all vehicles, runs inside Blender: mesh collector, primitives with rounded edges, panels cut from a body
surface (surf.py), wheels, materials, objects per level of detail, glb export and the test stage."""
import json, math, pathlib, struct
import numpy as np, bpy
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from surf import *
from palette import PAL, CLEAN, REGION, cell
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'

def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def rot(axis, deg): return np.array(Matrix.Rotation(math.radians(deg), 3, axis))

SWAP = {}                                # set per level by the vehicle: material name -> the name to use instead, None leaves the faces out
COARSE = [False]                         # set for the levels after the first: boxes without rounded edges, tubes with at most 4 sides
class Mesh:
    """Collects pieces: vertices with one normal and one uv each (split them where a hard edge is wanted), faces, material names"""
    def __init__(s): s.v, s.n, s.uv, s.f, s.m, s.count = [], [], [], [], [], 0
    def add(s, v, f, mat, n=None, uv=None, R=None, at=None, flip=False):
        v = np.asarray(v, float).reshape(-1, 3); f = [tuple(int(i) for i in q) for q in f]
        if n is None: v, f, n, uv = facet(v, f, uv=uv)
        n = np.asarray(n, float).reshape(-1, 3)
        if R is not None: v = v @ np.asarray(R).T; n = n @ np.asarray(R).T
        if at is not None: v = v + np.asarray(at, float)
        if flip: n = -n
        c = np.array([np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) if len(q) == 3 else np.cross(v[q[2]] - v[q[0]], v[q[-1]] - v[q[1]]) for q in f]); m = np.array([n[list(q)].sum(0) for q in f]); f = [q[::-1] if s_ < 0 else q for q, s_ in zip(f, (c * m).sum(1))]      # faces always look the way their normals do
        s.v.append(v); s.n.append(n); s.uv.append(np.zeros((len(v), 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2)); s.f += [tuple(i + s.count for i in q) for q in f]; s.m += [mat] * len(f); s.count += len(v)
        return s
    def put(s, p, mat, **k): return s.add(p[0], p[1], mat, p[2], **k)      # a primitive as it comes
    def join(s, o, M=None, mirror=False):
        """Append another collector, moved by a 4x4 matrix, or mirrored to the other side (x -> -x)"""
        if not o.v: return s
        v, n = np.concatenate(o.v), np.concatenate(o.n); f = o.f
        if M is not None: M = np.asarray(M, float); v = v @ M[:3, :3].T + M[:3, 3]; n = unit(n @ M[:3, :3].T)
        if mirror: v = v * (-1, 1, 1); n = n * (-1, 1, 1); f = [q[::-1] for q in f]
        s.v.append(v); s.n.append(n); s.uv.append(np.concatenate(o.uv)); s.f += [tuple(i + s.count for i in q) for q in f]; s.m += o.m; s.count += len(v); return s
    def both(s, o): return s.join(o).join(o, mirror=True)
    def tris(s): return sum(len(q) - 2 for q in s.f)
    def count_by(s):
        c = {}
        for q, m in zip(s.f, s.m): c[m] = c.get(m, 0) + len(q) - 2
        return dict(sorted(c.items(), key=lambda t: -t[1]))
    def obj(s, name, col, loc=(0, 0, 0), parent=None, share=None, ground=0.):
        """Weld equal vertices and make a Blender object with these normals; share: object whose mesh is used again. Colours of the palette go into the material 'parts';
        ground: height of this object's origin over the road, for the road dust on low parts (None: no dust, parts that turn). A name with + at its end: the same material, but drawn from both sides, for thin open sheets"""
        if share: o = bpy.data.objects.new(name, share.data); o.location = loc; o.parent = parent; col.objects.link(o); return o
        v, n, uv = np.concatenate(s.v), unit(np.concatenate(s.n)), np.concatenate(s.uv); both = lambda m: SWAP.get(m, m) if m[-1] != '+' else (lambda r: r and r + '+')(SWAP.get(m[:-1], m[:-1])); use = [(q, both(m)) for q, m in zip(s.f, s.m)]; fs = [q for q, m in use if m]; ms = [m for q, m in use if m]; at = {}
        for q, m in zip(fs, ms): at.setdefault(m, set()).update(q)
        for m, i in at.items():
            i = np.fromiter(i, int); m = m.rstrip('+')
            if m in REGION: u0, v0, w, h = REGION[m]; uv[i] = uv[i] * ((1, h) if m == 'tyre' else (w, h)) + (u0, v0)
            elif m in PAL:
                u0, lo, hi = cell(m); d = 0 if ground is None or m in CLEAN else np.clip((.66 - v[i, 2] - ground) / .50, 0, 1) ** 1.5 * (.55 + .45 * np.maximum(n[i, 2], 0)); uv[i] = np.stack([np.full(len(i), u0), np.full(len(i), lo) + (hi - lo) * d], -1)
        ms = ['parts' + '+' * m.endswith('+') if m.rstrip('+') in REGION or m.rstrip('+') in PAL else m for m in ms]; names = list(dict.fromkeys(ms)); mi = {m: i for i, m in enumerate(names)}
        key = np.unique(np.round(np.hstack([v * 2e4, n * 200, uv * 8000])).astype(np.int64), axis=0, return_index=True, return_inverse=True); v, n, uv = v[key[1]], n[key[1]], uv[key[1]]; inv = key[2].ravel()
        F, mm = [], []
        for q, m in zip(fs, ms):
            q = list(dict.fromkeys(int(inv[i]) for i in q))
            if len(q) > 2: F.append(q); mm.append(mi[m])
        me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], F); [me.materials.append(MATS.get(m) or two_sided(m)) for m in names]; me.polygons.foreach_set('material_index', mm); me.polygons.foreach_set('use_smooth', [True] * len(F))
        li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[li].astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(n.tolist())
        assert len(me.polygons) == len(F); o = bpy.data.objects.new(name, me); o.location = loc; col.objects.link(o)
        if parent: o.parent = parent
        return o

def facet(v, f, angle=38, uv=None):
    """Split vertices so that edges sharper than angle stay sharp, smooth normals elsewhere. Points in one place become one (the pole of a turned part), unless they carry uv"""
    if uv is None: k = np.unique(np.round(v, 6), axis=0, return_index=True, return_inverse=True); v, r = v[k[1]], k[2].ravel(); f = [q for q in (tuple(dict.fromkeys(int(r[i]) for i in q)) for q in f) if len(q) > 2]
    fn = []
    for q in f: p = v[list(q)]; fn.append(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(q) - 1)))
    fn = np.array(fn); fu = unit(fn); at = [[] for _ in v]
    for i, q in enumerate(f): [at[j].append(i) for j in q]
    c = math.cos(math.radians(angle)); V, N, U, F, seen = [], [], [], [], {}
    for i, q in enumerate(f):
        g = []
        for j in q:
            n = unit(sum(fn[k] for k in at[j] if fu[k] @ fu[i] > c)); k = (j, *np.round(n, 2))
            if k not in seen: seen[k] = len(V); V.append(v[j]); N.append(n); U.append(uv[j] if uv is not None else (0, 0))
            g.append(seen[k])
        F.append(tuple(g))
    return np.array(V), F, np.array(N), np.array(U)

# ---------- primitives: each returns (vertices, faces, normals) for Mesh.add(*x[:2], mat, x[2])
def quads(a, b, wrap=0, off=0): return [(off + i * b + j, off + ((i + 1) % a) * b + j, off + ((i + 1) % a) * b + (j + 1) % b, off + i * b + (j + 1) % b) for i in range(a - (0 if wrap & 1 else 1)) for j in range(b - (0 if wrap & 2 else 1))]
def rbox(size, r=.004, at=(0, 0, 0)):
    """Box with rounded edges, 44 triangles (r = 0: plain, 12): vertices carry the normals of the flat sides, so the chamfer shades as a round edge"""
    h = np.array(size, float) / 2; r = np.minimum(r, h * .98); V, N, F, ix = [], [], [], {}
    if COARSE[0] or not np.any(r): c = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h + at; return facet(c, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])[:3]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array((sx, sy, sz))
                for a in range(3): ix[sx, sy, sz, a] = len(V); p = h - r; p[a] = h[a]; V.append(p * s); N.append(np.eye(3)[a] * s[a])
    def face(q):
        p = np.array([V[i] for i in q]); c = np.cross(p[1] - p[0], p[2] - p[0]); F.append(tuple(q) if c @ p.mean(0) > 0 else tuple(q[::-1]))
    B = (-1, 1)
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        def k(sa, sb, sc, ax): t = [0, 0, 0]; t[a], t[b], t[c] = sa, sb, sc; return ix[(*t, ax)]
        for s in B: face([k(s, -1, -1, a), k(s, 1, -1, a), k(s, 1, 1, a), k(s, -1, 1, a)])
        for sb in B:
            for sc in B: face([k(-1, sb, sc, b), k(1, sb, sc, b), k(1, sb, sc, c), k(-1, sb, sc, c)])
    for sx in B:
        for sy in B:
            for sz in B: face([ix[sx, sy, sz, 0], ix[sx, sy, sz, 1], ix[sx, sy, sz, 2]])
    return np.array(V) + np.asarray(at, float), F, np.array(N)
def frames(path, closed=False, up=None):
    p = np.asarray(path, float); t = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else unit(np.gradient(p, axis=0))
    if up is not None: a = unit(np.cross(np.broadcast_to(up, t.shape), t)); return t, a, np.cross(t, a)
    a = np.zeros_like(p); s = np.cross(t[0], [0, 0, 1.]); a[0] = unit(s if np.linalg.norm(s) > .1 else np.cross(t[0], [0, 1., 0]))
    for i in range(1, len(p)): a[i] = unit(a[i - 1] - t[i] * (a[i - 1] @ t[i]))
    return t, a, np.cross(t, a)
def tube(path, r, k=8, closed=False, caps=True):
    k = min(k, 4) if COARSE[0] else k; p = np.asarray(path, float); n = len(p); t, a, b = frames(p, closed); w = np.arange(k) * 2 * np.pi / k; N = np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None]
    V = p[:, None] + N * np.broadcast_to(r, n)[:, None, None]; V, N = V.reshape(-1, 3), N.reshape(-1, 3); F = quads(n, k, 3 if closed else 2); F = [q[::-1] for q in F]
    if caps and not closed:
        for e, s in ((0, -1), (n - 1, 1)): c = len(V); V = np.vstack([V, V[e * k:e * k + k]]); N = np.vstack([N, np.repeat(t[e][None] * s, k, 0)]); q = tuple(range(c, c + k)); F.append(q[::-1] if s < 0 else q)
    return V, F, N
def sweep(path, section, up=(0, 0, 1), closed=False, caps=True, scale=None):
    """Closed 2D section (sideways, up) carried along a path. Edges sharper than 38 degrees stay sharp"""
    p = np.asarray(path, float); s = np.asarray(section, float); t, a, b = frames(p, closed, up); sc = np.ones(len(p)) if scale is None else np.asarray(scale, float)
    if area(s) < 0: s = s[::-1]
    V = p[:, None] + (a[:, None] * s[None, :, :1] + b[:, None] * s[None, :, 1:]) * sc[:, None, None]; F = [q[::-1] for q in quads(len(p), len(s), 3 if closed else 2)]
    if caps and not closed: k = len(s); F += [tuple(range(k))[::-1], tuple(range((len(p) - 1) * k, len(p) * k))]
    return V.reshape(-1, 3), F, None
def lathe(profile, k=24, axis=0, a0=0, a1=2 * np.pi):
    """profile [(radius, along)] turned about an axis (0 = X). Outside is on the left of the profile's direction for axis X"""
    p = np.asarray(profile, float); full = a1 - a0 > 6.28; w = np.linspace(a0, a1, k, endpoint=not full); c, s = np.cos(w), np.sin(w); e = np.zeros((len(p), k, 3)); u, v = [(1, 2), (2, 0), (0, 1)][axis]
    e[..., axis] = p[:, 1:2]; e[..., u] = p[:, :1] * c; e[..., v] = p[:, :1] * s; return e.reshape(-1, 3), quads(len(p), k, 2 if full else 0), None
def prism(poly, z0, z1, bev=0., inset=None):
    """2D polygon raised from z0 to z1, rounded upper edge, open below"""
    p = np.asarray(poly, float)
    if area(p) < 0: p = p[::-1]
    n = len(p); e = unit(np.roll(p, -1, 0) - p); no = np.stack([e[:, 1], -e[:, 0]], -1); m = unit(no + np.roll(no, 1, 0)); m = m / np.maximum((m * no).sum(1, keepdims=True), .4); b = bev or 0
    lo, mi, up = p, p, p - m * b; V = np.vstack([np.c_[lo, np.full(n, z0)], np.c_[mi, np.full(n, z1 - b)], np.c_[up, np.full(n, z1)]]); N = np.vstack([np.c_[unit(m), np.zeros(n)]] * 2 + [np.tile([0, 0, 1.], (n, 1))])
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n) if b]
    tri = delaunay_2d_cdt([Vector(q) for q in up], [], [list(range(n))], 1, 1e-7); assert len(tri[0]) == n, 'polygon crosses itself'; F += [tuple(2 * n + tri[3][i][0] for i in q) for q in tri[2]]
    return V, F, N
def rrect(w, h, r, k=4): return fillet([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, k)
def circle(r, k, a0=0): w = a0 + np.arange(k) * 2 * np.pi / k; return np.stack([r * np.cos(w), r * np.sin(w)], -1)

# ---------- panels
class Body:
    """Cuts panels out of a surface F. q: detail (1 = LOD0). Everything is built for x > 0 and mirrored by the caller"""
    def __init__(s, F, tol=.0008, deg=2.4, longest=.30, gap=.004, bev=.0015, depth=.012, turn=None): s.F, s.tol, s.deg, s.longest, s.gap, s.bev, s.depth, s.turn = F, tol, deg, longest, gap, bev, depth, turn; s.J = []; s.log = []; s.flow = []; s.round = {}      # round: id of an edge that must look round from nearby -> (share of tol, turn)
    def add_flow(s, view, u0, u1, z0, z1, deg, du, F=None, across=False, flat=.93):
        """Rows of points seen in a view, along u (across: the axes swapped). Every row keeps its place in the turning of the section, so rows follow shoulders and creases and highlights stay clean with few triangles.
        F: simpler surface to read the section from (no handles, no cabin); flat: stop where it faces this much up"""
        F = F or s.F; o = -1 if across else 1; z = np.arange(z0, z1, .003); us = np.arange(u0, u1 + du / 2, du); A, Z = [], []
        for u in us:
            q = np.c_[np.full(len(z), u), z][:, ::o]; p, hit = cast(F, q[:, :1] * view.r + q[:, 1:] * view.u, view.d); n = normal(F, p); ok = hit & (n @ view.d > .15) & (n[:, 2] < flat); k = np.nonzero(ok)[0]
            if len(k) < 9: continue
            k = np.arange(k[0], k[-1] + 1); c = np.degrees(np.arccos(np.clip((n[k[1:]] * n[k[:-1]]).sum(1), -1, 1))); A.append(np.r_[0, np.cumsum(c / deg + .003 / .2)]); Z.append((u, z[k]))
        m = max(2, int(np.median([a[-1] for a in A]))); q = np.array([(u, r) for a, (u, zz) in zip(A, Z) for r in np.interp((np.arange(m) + .5) / m * a[-1], a, zz)])[:, ::o]
        p, hit = cast(F, q[:, :1] * view.r + q[:, 1:] * view.u, view.d); s.flow.append((view.d, s.snap(p[hit & (np.abs(s.F(p)) < .02)])))
    def snap(s, p, off=0.):
        p = np.array(p, float)
        for _ in range(8): g = np.stack([s.F(p + e) - s.F(p - e) for e in np.eye(3) * .002], -1) / .004; p = p - g * ((s.F(p) - off) / np.maximum((g * g).sum(-1), .05))[..., None]
        return p
    def edge(s, view, pts, r=0, n=20, poly=False):
        """Dense 3D line on the body from control points in a view, or from rough 3D points (view None)"""
        p = np.array(pts, float); shut = poly and np.allclose(p[0], p[-1])
        if poly: p = fillet(p[:-1], r) if shut else fillet(p, [0] + [r] * (len(p) - 2) + [0]); p = resample(np.vstack([p, p[:1]]) if shut else p, .005)
        else: p = spline(p if view else s.snap(p), n)
        p = view.lift(s.F, p) if view else s.snap(p); p[np.abs(p[:, 0]) < 1e-3, 0] = 0; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / max(np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), 1e-9); q = p.copy()
        for k, w in ((0, 1 - l), (-1, l)):          # ends are pulled to the nearest known corner, so neighbours share it exactly
            j = next((j for j in s.J if np.linalg.norm(j - p[k]) < .028), None)
            if j is None: s.J.append(p[k].copy())
            else: q += (j - p[k]) * w[:, None] ** 2
        r = s.snap(q); r[0], r[-1] = q[0], q[-1]; r[np.abs(p[:, 0]) < 1e-6, 0] = 0; return r
    def cut(s, L, *at):
        """Cut a closed line at the points nearest to at; pieces in the direction of the line, from each point to the next. The points become corners for neighbours"""
        L = L[:-1] if np.allclose(L[0], L[-1]) else L; k = [int(np.linalg.norm(L - a, axis=1).argmin()) for a in at]; s.J += [L[i].copy() for i in k]; return [np.take(L, np.arange(a, b + 1 if b > a else b + len(L) + 1), axis=0, mode='wrap') for a, b in zip(k, k[1:] + k[:1])]
    def loop(s, *edges):
        """Chain edges by their nearest ends into one closed line; ends that nearly meet are joined in their middle"""
        E = [np.array(e) for e in edges]; near = [s.round.get(id(e)) for e in edges]; out = [E[0]]
        if len(E) > 1 and min(np.linalg.norm(E[0][0] - E[1][k]) for k in (0, -1)) < min(np.linalg.norm(E[0][-1] - E[1][k]) for k in (0, -1)): out[0] = E[0][::-1]
        for e in E[1:]: out.append(e if np.linalg.norm(out[-1][-1] - e[0]) <= np.linalg.norm(out[-1][-1] - e[-1]) else e[::-1])
        for i in range(len(out)):
            a, b = out[i], out[(i + 1) % len(out)]; d = np.linalg.norm(a[-1] - b[0]); assert d < .03, f'loop open by {d:.3f} between edge {i} and {(i + 1) % len(out)}: {a[-1].round(3)} {b[0].round(3)}'
            if len(out) > 1: m = (a[-1] + b[0]) / 2; m[0] *= abs(m[0]) > 1e-3; a[-1] = b[0] = m
        def clean(e, near):
            if tuple(e[0]) > tuple(e[-1]): return clean(e[::-1], near)[::-1]      # always thinned from the same end, so neighbours keep the same points
            d = np.minimum(np.linalg.norm(e - e[0], axis=1), np.linalg.norm(e - e[-1], axis=1)); d[[0, -1]] = 1; e = e[d > .012]; t = s.tol * (near[0] if near else .9 if s.tol < .01 else 1.3); g = unit(np.gradient(e, axis=0)); return thin(np.c_[e, normal(s.F, e) * t / np.radians(s.deg), g * t / np.radians(max(s.deg * 2, 3))], t, s.longest * .8, turn=near[1] if near else s.turn)[:, :3]
        return np.concatenate([clean(e, k)[:-1] for e, k in zip(out, near)])
    def ring(s, L, d, off=0.):
        """Loop moved inwards by d (a number or one per point) along the surface. Points on the centre line stay on it"""
        n = normal(s.F, L); seam = np.abs(L[:, 0]) < 1e-6; nx = np.roll(L, -1, 0); t = unit(nx - L); w = ~(seam & np.roll(seam, -1)); i1 = unit(np.cross(n, t)) * w[:, None]; i0 = np.roll(i1, 1, 0); w0 = np.roll(w, 1); m = unit(i1 + i0 + 1e-12)
        c = np.where(w, (m * i1).sum(1), (m * i0).sum(1)); m = m / np.maximum(c, .35)[:, None]; m[~(w | w0)] = 0; p = L + m * np.broadcast_to(d, len(L))[:, None]; p[seam, 0] = 0
        return s.snap(p, off) if off is not None else p
    def orient(s, L, view): return L if area(view.to2(L)) > 0 else L[::-1]
    def flip(s, UV, P, N, tri, rim, view, off, known, rounds=12):
        """Turn the shared edge of two triangles where the other diagonal follows the surface better: edges then run along shoulders and creases, and the shading between corners stays true"""
        tri = np.array(tri); cr = lambda a, b, c: (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        def cost(a, b, c, d):       # edge a-b with the triangles a b c and b a d
            key = [(min(i, j), max(i, j), min(k, l), max(k, l)) for i, j, k, l in zip(a, b, c, d)]; new = [i for i, k in enumerate(key) if k not in known]
            if new:
                i = np.array(new); a, b, c, d = a[i], b[i], c[i], d[i]; e = 0
                for ix, w in ((np.stack([a, b], 1), 2.), (np.stack([a, b, c], 1), 1.), (np.stack([a, b, d], 1), 1.)): q = view.lift(s.F, UV[ix].mean(1), off); m = N[ix].mean(1); e = e + w * (np.linalg.norm(unit(m) - normal(s.F, q), axis=1) + 12 * np.abs(((q - P[ix].mean(1)) * unit(m)).sum(1)))
                for k, x in zip(new, e): known[key[k]] = x
            return np.array([known[k] for k in key])
        for _ in range(rounds):
            side = {}
            for t, q in enumerate(tri.tolist()):
                for k in range(3): side[q[k], q[(k + 1) % 3]] = (t, q[(k + 2) % 3])
            E = np.array([(a, b, c, side[b, a][1], t, side[b, a][0]) for (a, b), (t, c) in side.items() if a < b and (b, a) in side and (a, b) not in rim])
            if not len(E): break
            a, b, c, d = E[:, :4].T; ok = np.minimum(cr(UV[a], UV[d], UV[c]), cr(UV[b], UV[c], UV[d])) > 1e-6; E = E[ok]
            if not len(E): break
            a, b, c, d = E[:, :4].T; gain = cost(a, b, c, d) - cost(c, d, a, b); used = set(); n = 0
            for i in np.argsort(-gain):
                if gain[i] < 2e-3: break
                a, b, c, d, t, u = E[i].tolist()
                if t in used or u in used: continue
                used |= {t, u}; tri[t] = (a, d, c); tri[u] = (b, c, d); n += 1
            if not n: break
        return tri
    def fill(s, L, view, holes=(), off=0., tol=None, deg=None):
        """Triangles between closed 3D lines, refined until flat triangles are within tol and normals within deg of the surface"""
        tol, deg = tol or s.tol, deg or s.deg; rings = [np.asarray(L)] + [np.asarray(h) for h in holes]; B = np.concatenate(rings); uv = view.to2(B); E, k = [], 0
        for r in rings: E += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]; k += len(r)
        rim = {(min(e), max(e)) for e in E}; polys = [view.to2(r) for r in rings]; P = B; UV = uv; lo, hi = uv.min(0), uv.max(0); g = s.longest; X = np.stack(np.meshgrid(np.arange(lo[0] + g / 2, hi[0], g), np.arange(lo[1] + g / 2, hi[1], g)), -1).reshape(-1, 2)
        isin = lambda q: inside(polys[0], q) & ~np.any([inside(h, q) for h in polys[1:]] or [np.zeros(len(q), bool)], axis=0); seg = np.concatenate([resample(np.vstack([p, p[:1]]), .02) for p in polys])
        def far(X, d): return X[np.linalg.norm(X[:, None] - seg[None], axis=2).min(1) > d] if len(X) else X
        X = far(X[isin(X)] if len(X) else X, g * .35); f = view.to2(np.concatenate([p for d, p in s.flow if d @ view.d > .7 and off == 0] or [np.zeros((0, 3))])); f = f[(f > lo).all(1) & (f < hi).all(1)]; f = f[isin(f)] if len(f) else f
        if len(f): f = far(f, .007); X = X[np.linalg.norm(X[:, None] - f[None], axis=2).min(1) > .1] if len(X) and len(f) else X; f = f[(normal(s.F, view.lift(s.F, f)) @ view.d) > .15]
        new = np.vstack([X, f]); c = math.cos(math.radians(deg))
        known = {}
        for it in range(9):
            if len(new): P = np.vstack([P, view.lift(s.F, new, off)]); UV = np.vstack([UV, new])
            r = delaunay_2d_cdt([Vector(q) for q in UV], E, [], 0, 1e-7); tri = np.array([[r[3][i][0] for i in q] for q in r[2]]); assert len(r[0]) == len(UV), f'{len(r[0])} != {len(UV)}: lines of a panel cross or touch'
            tri = tri[isin(UV[tri].mean(1))]; w = UV[tri]; w = (w[:, 1, 0] - w[:, 0, 0]) * (w[:, 2, 1] - w[:, 0, 1]) - (w[:, 1, 1] - w[:, 0, 1]) * (w[:, 2, 0] - w[:, 0, 0]); tri[w < 0] = tri[w < 0][:, ::-1]; N = normal(s.F, P)
            tri = s.flip(UV, P, N, tri, rim, view, off, known)
            if it == 8: break
            mid = UV[tri].mean(1); T = P[tri]; ctr = view.lift(s.F, mid, off); fn = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); e1 = np.abs(((ctr - T[:, 0]) * fn).sum(1)); nn = normal(s.F, ctr); e2 = (nn * unit(N[tri].mean(1))).sum(1)
            size = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); bad = ((e1 > tol) | (e2 < c)) & (size > .022); bad |= size > s.longest * 1.7
            if not bad.any(): break
            t = tri[bad]; a = UV[t]; k = np.linalg.norm(a - np.roll(a, -1, 1), axis=2).argmax(1); i = np.arange(len(t)); p, q = t[i, k], t[i, (k + 1) % 3]
            m = np.where(np.array([(min(e), max(e)) in rim for e in zip(p, q)])[:, None], a.mean(1), (UV[p] + UV[q]) / 2); keep = m[np.unique(np.round(m / .006), axis=0, return_index=True)[1]]
            new = far(keep, .004)
            if not len(new): break
        return P, tri
    def panel(s, M, mat, view, L, holes=(), uvmap=None, off=0., turn=True, wall='gap', tol=None, deg=None, depth=None, gap=None, bare=None):
        """One sheet: skin, edges turned inwards round the outline and every hole, the inner side of the gap in the dark material wall (every second point where that moves it by less than 1.2 mm). bare: points of edges that a seal or lamp covers, they get neither"""
        g = (s.gap if gap is None else gap) / 2; b = s.bev if turn else 0; D = s.depth if depth is None else depth; R = [s.orient(np.asarray(L), view)] + [s.orient(np.asarray(h), view)[::-1] for h in holes]; I = [s.ring(l, g + b, off) for l in R]
        P, tri = s.fill(I[0], view, I[1:], off, tol, deg); s.log.append((mat, len(tri), sum(map(len, I)))); n = normal(s.F, P); um = uvmap or (lambda p, n: np.zeros((len(p), 2))); M.add(P, tri, mat, n, um(P, n))
        if turn:
            for l, i in zip(R, I):
                nn = normal(s.F, i); seam = np.abs(i[:, 0]) < 1e-6; out = l - i; out -= nn * (out * nn).sum(1, keepdims=True); out = unit(out); out[seam, 0] = 0; k = len(i); hid = np.zeros(k, bool) if bare is None else np.linalg.norm(l[:, None] - bare[None], axis=2).min(1) < .004; c = i + out * b - nn * b; d = c - nn * D
                V = np.vstack([i, c, d]); N = np.vstack([nn, unit(out + nn * .2), out]); drop = (np.arange(k) % 2 == 1) & (np.linalg.norm(np.cross(c - np.roll(c, 1, 0), unit(np.roll(c, -1, 0) - np.roll(c, 1, 0))), axis=1) < .0018) & (hid == np.roll(hid, 1)) & (hid == np.roll(hid, -1)) if not b else hid & False
                kp = np.flatnonzero(~drop); cut = [(j, h) for j, h in zip(kp, np.roll(kp, -1)) if not (seam[j] and seam[h]) and not (hid[j] and hid[h])]; uv_ = um(V, np.vstack([nn] * 3))
                for r, m in () if not cut else ((0, mat), (1, wall)) if b else ((1, wall),): M.add(V, [(r * k + j, (r + 1) * k + j, (r + 1) * k + h, r * k + h) for j, h in cut], m, N, uv_)
        return I
    def band(s, M, mat, L, view, d0, d1, off=0., uvmap=None):
        """Flat strip between two offsets of a loop: window seals, printed glass borders"""
        L = s.orient(np.asarray(L), view); a, b = s.ring(L, d0, off), s.ring(L, d1, off); k = len(a); seam = np.abs(L[:, 0]) < 1e-6; V = np.vstack([a, b]); n = normal(s.F, V); M.add(V, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k) if not (seam[j] and seam[(j + 1) % k])], mat, n, None if uvmap is None else uvmap(V, n)); return b

    def seal(s, M, mat, L, view, sec):
        """Raised profile round a closed line: sec [(inwards, height over the skin)], from outside to inside"""
        L = s.orient(np.asarray(L), view); R = [s.ring(L, d, h) for d, h in sec]; k = len(L); seam = np.abs(L[:, 0]) < 1e-6; M.add(np.vstack(R), [(r * k + j, r * k + (j + 1) % k, (r + 1) * k + (j + 1) % k, (r + 1) * k + j) for r in range(len(sec) - 1) for j in range(k) if not (seam[j] and seam[(j + 1) % k])], mat)

# ---------- pieces every vehicle uses
def pillow(size, p=3.2, k=4, at=(0, 0, 0), warp=None):
    """Soft block (cushion, mirror shell): a cube pulled towards a rounded box; k faces per side; warp bends the points. Normals are those of the exact shape, so few faces look smooth"""
    t = np.linspace(-1, 1, k + 1); g = np.sin(t * np.pi / 2) if p >= 4 else np.tan(t * np.pi / 4) * .999; V, F = [], []; h = np.array(size) / 2
    for a in range(3):
        for s in (-1, 1):
            u, v = np.meshgrid(g, g, indexing='ij'); q = np.zeros((k + 1, k + 1, 3)); q[..., a] = s; q[..., (a + 1) % 3] = u * s; q[..., (a + 2) % 3] = v; o = len(V) * (k + 1) ** 2; V.append(q.reshape(-1, 3)); F += [(o + i * (k + 1) + j, o + (i + 1) * (k + 1) + j, o + (i + 1) * (k + 1) + j + 1, o + i * (k + 1) + j + 1) for i in range(k) for j in range(k)]
    V = np.concatenate(V); V = V / (np.abs(V) ** p).sum(1, keepdims=True) ** (1 / p); K, inv = np.unique(np.round(V, 6), axis=0, return_inverse=True); inv = inv.ravel(); F = [tuple(int(inv[i]) for i in q) for q in F]; N = unit(np.sign(K) * np.abs(K) ** (p - 1) / h); K = K * h * (3 ** (1 / p) if k == 1 else 1)      # k = 1: a plain box of full size
    if warp: a = unit(np.cross(N, np.eye(3)[np.abs(N).argmin(1)])); b = np.cross(N, a); e = 1e-4; W = warp(K); N = unit(np.cross(warp(K + a * e) - warp(K - a * e), warp(K + b * e) - warp(K - b * e))); K = W
    return K + np.asarray(at, float), F, N
def ribbon(path, side, w, t=.002):
    """Flat webbing along a path: side is the direction across it"""
    p = np.asarray(path, float); s = unit(side) * w / 2; n = unit(np.cross(unit(np.gradient(p, axis=0)), s)); k = len(p); a = np.vstack([p - s, p + s]); q = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]; o = np.vstack([n, n]); return np.vstack([a, a - o * t]), q + [tuple(2 * k + j for j in f[::-1]) for f in q], np.vstack([o, -o])
def strap(path, w, up, t=.002, scale=None): h = w / 2; return sweep(path, [(-h, 0), (-h, t), (h, t), (h, 0)], up, scale=scale)
def pocket(M, L, d, depth, wall, back=None, shrink=.0, view=None, uv=None):
    """Recess behind an opening: walls along direction d from loop L (counter-clockwise seen from outside), then a floor"""
    L = np.asarray(L, float); d = unit(d); seam = np.abs(L[:, 0]) < 1e-6; c = L.mean(0); c[0] *= not seam.any(); e = L + d * depth - (L - c) * shrink; e[seam, 0] = 0; k = len(L); n = [j for j in range(k) if not (seam[j] and seam[(j + 1) % k])]
    M.add(np.vstack([L, e]), [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in n], wall)
    if back: v = view or View(-d); r = delaunay_2d_cdt([Vector(q) for q in v.to2(e)], [], [list(range(k))], 1, 1e-7); M.add(e, [tuple(r[3][i][0] for i in q) for q in r[2]], back, np.tile(-d, (k, 1)), None if uv is None else uv(e, None))
    return e
def plate(M, c, out, w=.52, h=.11, uv=(0, 0, 1, 1), up=(0, 0, 1), rim='trim'):
    """Number plate in a holder: c centre, out the way it faces"""
    o = unit(out); r = unit(np.cross(up, o)); u = np.cross(o, r); R = np.stack([r, u, o], -1); M.put(rbox((w + .016, h + .016, .011), .0015, (0, 0, -.0025)), rim, R=R, at=c)
    p = np.array([(-w / 2, -h / 2, .0045), (w / 2, -h / 2, .0045), (w / 2, h / 2, .0045), (-w / 2, h / 2, .0045)]); M.add(p, [(0, 1, 2, 3)], 'plate', np.tile([0, 0, 1.], (4, 1)), [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])], R=R, at=c)
def bowl(M, c, out, r, depth, mat='reflector', bulb='lamp_head', k=16, bulb_r=None, rim=None):
    """Reflector bowl with a bulb or projector in the middle"""
    R = np.array(Vector(unit(out)).to_track_quat('X', 'Z').to_matrix()); t = (1, .7, .3) if k > 20 else (1, .3); v, f, n = lathe([(r * q, depth * (q * q - 1)) for q in t], k); M.add(v, [q[::-1] for q in f], mat, R=R, at=c)
    if rim: v, f, n = lathe([(r, .002), (r * 1.10, -.002)], k); M.add(v, f, rim, R=R, at=c)
    b = bulb_r or r * .36; v, f, n = lathe([(b, -depth * .92), (b, -depth * .45), (b * .7, -depth * .45 + b * .45), (0, -depth * .45 + b * .62)] if k > 20 else [(b, -depth * .92), (b * .7, -depth * .5), (0, -depth * .4)], k if k > 20 and b > .025 else max(6, k // 2 + 1)); M.add(v, [q[::-1] for q in f], bulb, R=R, at=c)

def tyre(M, lod, R, w, rim, both=False):
    """Tyre about local X, outer side to +X. uv: u twice round, v across from the outer to the inner bead. both: seen from both sides, then the inner half is the outer one turned round, so the lettering reads right there too"""
    k = [28, 18, 14][lod]; h = w / 2; s = R - rim; T = [(rim, h * .84), (rim + .10 * s, h * .98), (rim + .42 * s, h * 1.03), (rim + .74 * s, h * .96), (R - .05 * s, h * .78), (R, h * .50), (R, -h * .50), (R - .07 * s, -h * .81), (rim + .42 * s, -h * 1.03), (rim, -h * .80)]
    if both: T = [T[i] for i in ((0, 1, 2, 3, 4, 5), (0, 2, 5), (0, 4))[lod]] + [(R, 0)]
    elif lod: T = [T[i] for i in ((0, 2, 4, 5, 6, 8) if lod == 1 else (0, 4, 6, 9))]
    else: T = T[:1] + T[2:-1]      # nobody sees the inner side of a car's wheel
    T = np.array(T); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; d = np.gradient(T, axis=0); nn = unit(np.stack([-d[:, 1], d[:, 0]], -1)); a = np.linspace(0, 2 * np.pi, k + 1); c, sn = np.cos(a), np.sin(a)
    if both: nn[-1] = 1, 0
    V = np.stack([np.broadcast_to(T[:, 1:], (len(T), k + 1)), T[:, :1] * c, T[:, :1] * sn], -1); N = np.stack([np.broadcast_to(nn[:, 1:], (len(T), k + 1)), nn[:, :1] * c, nn[:, :1] * sn], -1); U = np.stack([np.broadcast_to(a / np.pi, (len(T), k + 1)), np.broadcast_to(1 - (l / l[-1] / (1 + both))[:, None], (len(T), k + 1))], -1)
    X = Mesh(); X.add(V.reshape(-1, 3), quads(len(T), k + 1), 'tyre', N.reshape(-1, 3), U.reshape(-1, 2)); M.join(X)
    if both: M.join(X, np.diag([-1., -1, 1, 1]))
def turned(M, p, k, m, out=False):
    """Turned part of a wheel with its place in the rim picture, 50 cm wide"""
    v, f, _ = lathe(p, k); v, f, n, _ = facet(v, [q[::-1] for q in f] if out else f); M.add(v, f, m, n, v[:, 1:] / .5 + .5)
def wheel(lod, R=.315, w=.195, rim=.203, spokes=10, twin=.5, disc=True, alloy='alloy', bar=.017):
    """Tyre, rim and brake disc about local X, outer side to +X"""
    M = Mesh(); k = [38, 18, 14][lod]; h = w / 2; flat = lambda v: v[:, 1:] / .5 + .5; tyre(M, lod, R, w, rim)
    if lod == 2: far_disc(M, h, rim, k); return M
    lip = [(rim + .009, h * .87), (rim - .003, h * .92), (rim - .012, h * .80)]; turned(M, lip if lod == 0 else lip[::2], k, alloy, True); turned(M, [(rim - .012, h * .80), (rim - .024, -h * .75)], k, 'barrel', True)
    q = 2 * np.pi / spokes
    for i in range(spokes):
        b = i * q + (q * (1 - twin) / 2 * (1 if i % 2 else -1) if twin else 0); r = np.linspace(.040, rim - .008, 3 if lod == 0 and spokes < 12 else 2); e = b + (i % 2 * 2 - 1) * .09 * (r - .040) / rim * (1 if twin else 0)
        x = h * (.60 + .26 * np.linspace(0, 1, len(r)) ** 1.6); P = np.stack([x, r * np.cos(e), r * np.sin(e)], -1); wd = np.linspace(bar, bar * .74, len(r)); sec = np.array([(-1, -.036), (-.93, -.004), (-.62, 0), (.62, 0), (.93, -.004), (1, -.036)]) if lod == 0 else np.array([(-1, -.030), (-.8, 0), (.8, 0), (1, -.030)])
        t = unit(np.gradient(P, axis=0)); sd = unit(np.cross([1., 0, 0], t)); V = (P[:, None] + sd[:, None] * (sec[None, :, :1] * wd[:, None, None]) + np.array([1., 0, 0]) * sec[None, :, 1:]).reshape(-1, 3); m = len(sec); F = quads(len(r), m); V, F, N, _ = facet(V, F); top = V[:, 0] > np.interp(np.hypot(V[:, 1], V[:, 2]), r, x) - .010
        M.add(V, [f for f in F if top[list(f)].all()], alloy, N, flat(V)); M.add(V, [f for f in F if not top[list(f)].all()], 'cap', N, flat(V))      # sides of the spokes darker than the machined face
    turned(M, [(.067, h * .22), (.062, h * .65), (.033, h * .69), (.030, h * .62)] if lod == 0 else [(.064, h * .22), (.060, h * .66), (0, h * .70)], 10, alloy, True)
    if lod == 0: turned(M, [(.030, h * .62), (.022, h * .645), (0, h * .65)], 10, 'cap', True)      # recessed cap, no emblem
    if disc: turned(M, [(.145, h * .16), (.066, h * .16)], 16 if lod == 0 else 10, 'disc', True)
    return M
def far_disc(M, h, rim, k=14):
    """The whole rim as one drawn disc, for the farthest level"""
    a = np.arange(k) * 2 * np.pi / k; v = np.vstack([[[h * .80, 0, 0]], np.c_[np.full(k, h * .85), rim * np.cos(a), rim * np.sin(a)]]); M.add(v, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], 'wheel_far', np.tile([1., 0, 0], (k + 1, 1)), v[:, 1:] / .5 * .211 / rim + .5)

def caliper(side, R, front):
    """Brake caliper behind the spokes, same origin as squash; side +1 left, -1 right"""
    k = 1 if front else .78; return rbox((.052, .075 * k, .150 * k), .012, (side * .004, .118 if front else -.112, R + .02))
def squash(w, h=.05, l=.20):
    """The part of a tyre that swells where it carries the car. Stands still while the wheel turns. Origin on the road under the wheel"""
    return pillow((w, l, h), 2.3, 2, at=(0, 0, h * .42))

# ---------- materials
MATS = {}
def image(f, cs='sRGB'): im = bpy.data.images.load(str(TEX / f), check_existing=True); im.colorspace_settings.name = cs; return im
def mat(name, col=(.5, .5, .5), rough=.5, metal=0., tex=None, nrm=None, orm=None, k=1., coat=0., coat_rough=.03, alpha=1., ior=1.5, two=False, emit=None, clip=False, flake=None):
    """Principled with plain values or image textures: tex colour, nrm normal (strength k), orm with roughness in G and metallic in B"""
    if name in MATS: return MATS[name]      # shared by the vehicles of one run, so names stay the same in every file
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough; I['Alpha'].default_value = alpha
    def img(f, cs): n = nt.nodes.new('ShaderNodeTexImage'); n.image = image(f, cs); return n
    if tex:
        t = img(tex, 'sRGB'); nt.links.new(t.outputs[0], I['Base Color'])
        if clip: nt.links.new(t.outputs[1], I['Alpha'])
    if orm: t = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img(orm, 'Non-Color').outputs[0], t.inputs[0]); nt.links.new(t.outputs[1], I['Roughness']); nt.links.new(t.outputs[2], I['Metallic'])
    if flake:                  # fine glitter: the same uv, repeated flake[1] times; goes into the glb as KHR_texture_transform
        u, g, t = nt.nodes.new('ShaderNodeUVMap'), nt.nodes.new('ShaderNodeMapping'), nt.nodes.new('ShaderNodeNormalMap'); g.inputs['Scale'].default_value = (*flake[1], 1); t.inputs[0].default_value = flake[2]; i = img(flake[0], 'Non-Color'); nt.links.new(u.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], i.inputs[0]); nt.links.new(i.outputs[0], t.inputs[1]); nt.links.new(t.outputs[0], I['Normal'])
    if nrm: t = nt.nodes.new('ShaderNodeNormalMap'); t.inputs[0].default_value = k; nt.links.new(img(nrm, 'Non-Color').outputs[0], t.inputs[1]); nt.links.new(t.outputs[0], I['Normal'])
    if emit: I['Emission Color'].default_value = (*emit, 1); I['Emission Strength'].default_value = 0
    m.use_backface_culling = not two; m.surface_render_method = 'BLENDED' if (alpha < 1 or clip) else 'DITHERED'; MATS[name] = m; return m

def two_sided(m): c = MATS[m[:-1]].copy(); c.name = m[:-1] + '_both'; c.use_backface_culling = False; MATS[m] = c; return c      # 'parts+' from 'parts'

def base_materials():
    """All vehicles. Lamps that switch keep their own material (emission off): head, day, reverse, indicator, tail, brake (with the third brake light)"""
    mat('parts', tex='parts_c.webp', nrm='parts_n.webp', orm='parts_orm.webp', k=1.5); mat('plate', tex='plate_c.webp', rough=.35); mat('film', tex='film_c.webp', rough=.8, clip=True)
    mat('glass', (.020, .030, .028), .015, alpha=.5, ior=2.3, two=True); mat('lens', (.10, .10, .102), .015, alpha=.10, ior=8., coat=1, coat_rough=.01); mat('lens_red', (.24, .002, .004), .03, alpha=.42, ior=2.4, coat=1)
    for n, c, e in (('head', (.75, .78, .80), (1, .96, .9)), ('day', (.8, .8, .8), (1, .96, .9)), ('reverse', (.8, .8, .8), (1, .96, .9)), ('indicator', (.75, .26, .02), (1, .38, .02)), ('tail', (.42, .008, .008), (1, .02, .01)), ('brake', (.42, .008, .008), (1, .02, .01))): mat('lamp_' + n, c, .10, emit=e, coat=1)
def empty(name, col, at): o = bpy.data.objects.new(name, None); o.location = at; col.objects.link(o); return o

def loose(col, eps=.005):
    """Pieces of a vehicle that touch nothing (centre, size, material, gap): everything must hang together, cut into each other or lie within eps"""
    bpy.context.view_layer.update(); V, F, name, n = [], [], [], 0
    for o in col.objects:
        if o.type == 'MESH': v = [o.matrix_world @ p.co for p in o.data.vertices]; V += v; F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]; name += [o.name + ' ' + o.data.materials[p.material_index].name for p in o.data.polygons]; n += len(v)
    V = np.array(V); weld = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); up = list(range(weld.max() + 1))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for q in F:
        for i in q[1:]: up[root(weld[i])] = root(weld[q[0]])
    P = V.tolist(); tree = BVHTree.FromPolygons(P, F)
    for a, b in tree.overlap(tree): up[root(weld[F[a][0]])] = root(weld[F[b][0]])
    def groups(): g = {}; [g.setdefault(root(weld[q[0]]), []).append(i) for i, q in enumerate(F)]; return sorted(g.values(), key=len)
    again = True
    while again:      # small ones first: nearest other piece, until nothing more joins
        again = False
        for g in groups()[:-1]:
            r = root(weld[F[g[0]][0]]); own, rest = [F[i] for i in g], [q for q in F if root(weld[q[0]]) != r]
            if not rest: break
            for a, b in ((own, rest), (rest, own)):      # corners of either one near a face of the other
                t = BVHTree.FromPolygons(P, b); h = next(((i, x[2]) for i in {i for q in a for i in q} if (x := t.find_nearest(P[i], eps))[0] is not None), None)
                if h: up[root(weld[h[0]])] = root(weld[b[h[1]][0]]); again = True; break
    out = []
    for g in groups()[:-1]: r = root(weld[F[g[0]][0]]); i = sorted({i for j in g for i in F[j]}); t = BVHTree.FromPolygons(P, [q for q in F if root(weld[q[0]]) != r]); out.append((V[i].mean(0).round(3).tolist(), np.ptp(V[i], 0).round(3).tolist(), name[g[0]], round(min(t.find_nearest(P[k])[3] for k in i), 4)))
    return out

def facing(col, tol=.002, views=100, rays=2500):
    """Three.js draws only the front of a face, Blender both sides: rays from all round, also through the glass, may not meet the back of a one-sided face first.
    Returns [(share of all hits, object, colour or material, middle of the places)]; stops when the shares add up to more than tol (what stays are slits of a few millimetres)"""
    bpy.context.view_layer.update(); V, F, who, two = [], [], [], []
    for o in col.objects:
        if o.type != 'MESH': continue
        M, n, uv = o.matrix_world, len(V), o.data.uv_layers.active; V += [M @ p.co for p in o.data.vertices]; colours = list(PAL)
        for p in o.data.polygons:
            m = o.data.materials[p.material_index]
            if m.surface_render_method == 'BLENDED': continue      # glass and lenses: look through them
            u, v = uv.data[p.loop_start].uv; F.append(tuple(i + n for i in p.vertices)); two.append(not m.use_backface_culling); who.append((o.name, colours[int(u * 32)] if m.name.startswith('parts') and v > .9 and u * 32 < len(colours) else m.name))
    P = np.array(V); lo, hi = P.min(0), P.max(0); mid, half = (lo + hi) / 2, (hi - lo) / 2; tree = BVHTree.FromPolygons(V, F); r = np.random.default_rng(1); hits, bad = 0, {}
    for i in range(views):
        a = i * 2.39996; away, z = ((1.0, 1.6), (2.0, 1.7), (3.0, 1.0), (2.0, 2.8))[i % 4]; eye = Vector((mid[0] + (half[0] + away) * math.cos(a), mid[1] + (half[1] + away) * math.sin(a), z))
        for q in r.uniform(lo, hi, (rays, 3)).tolist():
            d = (Vector(q) - eye).normalized(); at, n, f, _ = tree.ray_cast(eye, d)
            if f is None: continue
            hits += 1
            if n @ d > .02 and not two[f]: bad.setdefault(who[f], []).append(at)
    print('FACING', col.name, sum(map(len, bad.values())), 'of', hits); out = sorted(((round(len(b) / hits, 6), *k, [round(float(x), 2) for x in np.median(np.abs(b) * np.sign([1, np.median(np.array(b)[:, 1]), 1]), 0)]) for k, b in bad.items()), reverse=True); assert sum(b[0] for b in out) <= tol, f'faces seen from behind: {out[:12]}'; return out

# ---------- files
def pack(f):
    """Rewrite a glb smaller: normals as 16 bit, uv inside 0..1 as 16 bit (KHR_mesh_quantization, three.js and Blender read it). Positions stay floats: whole-number ones need a scaled node, and the pivots must stay clean.
    Also writes KHR_materials_ior: Blender leaves it out when nothing is transmissive, and without it glass and lenses hardly reflect"""
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); data = b[28 + n:]; views = [data[v.get('byteOffset', 0):][:v['byteLength']] for v in g['bufferViews']]
    for m in g['materials']:
        i = bpy.data.materials[m['name']].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value
        if abs(i - 1.5) > .01: m.setdefault('extensions', {})['KHR_materials_ior'] = dict(ior=round(i, 3))
    for kind, k in {(kind, i) for m in g['meshes'] for p in m['primitives'] for kind, i in p['attributes'].items()}:
        a = g['accessors'][k]; v = g['bufferViews'][a['bufferView']]
        if kind not in ('NORMAL', 'TEXCOORD_0') or a['componentType'] != 5126: continue
        assert not a.get('byteOffset') and 'byteStride' not in v; x = np.frombuffer(views[a['bufferView']], '<f4').reshape(a['count'], -1)
        if kind == 'NORMAL': x = np.c_[np.round(np.clip(x, -1, 1) * 32767), np.zeros(len(x))].astype('<i2'); v['byteStride'] = 8; a['componentType'] = 5122
        elif x.min() >= 0 and x.max() <= 1: x = np.round(x * 65535).astype('<u2'); v['byteStride'] = 4; a['componentType'] = 5123
        else: continue
        a['normalized'] = True; views[a['bufferView']] = x.tobytes(); a.pop('min', 0); a.pop('max', 0)
    out = b''
    for v, d in zip(g['bufferViews'], views): v['byteOffset'], v['byteLength'] = len(out), len(d); out += d + bytes(-len(d) % 4)
    g['buffers'][0]['byteLength'] = len(out); g['extensionsUsed'] = sorted({*g.get('extensionsUsed', []), 'KHR_materials_ior', 'KHR_mesh_quantization'}); g['extensionsRequired'] = sorted({*g.get('extensionsRequired', []), 'KHR_mesh_quantization'})
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(out), len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + out)
def ground():
    """Height of road and pavement at x, y, for the test stage: a ray straight down on their finished meshes"""
    from mathutils.bvhtree import BVHTree
    root = HERE.parent; trees = []
    for part in ('road', 'calcada'):
        f = root / part / 'part.blend'
        if not f.exists(): continue
        with bpy.data.libraries.load(str(f)) as (a, b): b.objects = a.objects
        bpy.context.view_layer.update()
        for ob in b.objects:
            if ob and ob.type == 'MESH': W = ob.matrix_basis if not ob.parent else ob.matrix_world; trees.append(BVHTree.FromPolygons([W @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons]))
        for ob in b.objects: ob and bpy.data.objects.remove(ob)
    def z(x, y): h = [t.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0] for t in trees]; return max([q.z for q in h if q], default=0.)
    return z
def stand(z, objs, x, y, h):
    """Matrix that puts a vehicle on the real, cambered road: a plane through the ground under its wheels, and what each wheel must still move by itself (the springs). z 0 of a vehicle has its tyres 7 mm in the ground; here they sink 5 mm at most"""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(h), 4, 'Z'); W = [o for o in objs if 'wheel_radius' in o]; at = np.array([(o.parent or o).location[:] for o in W]); g = []
    for p in at: g.append(np.percentile([z(*(M @ Vector((p[0] + a, p[1] + b, 0)))[:2]) for a in np.linspace(-.07, .07, 7) for b in np.linspace(-.05, .05, 7)], 95))
    k = np.linalg.lstsq(np.c_[at[:, :2], np.ones(len(at))], np.array(g) + .002, rcond=None)[0]; r = np.array(g) + .002 - np.c_[at[:, :2], np.ones(len(at))] @ k; n = Vector((-k[0], -k[1], 1)).normalized()
    for o, q, e, p in zip(W, g, r, at): print('STAND', o.name, 'ground', round(q, 4), 'tyre bottom minus ground', round(p[:2] @ k[:2] + k[2] + e - .007 - q, 4), 'spring', round(e, 4))
    return Matrix.Translation((x, y, k[2])) @ (M.to_3x3() @ Vector((0, 0, 1)).rotation_difference(n).to_matrix()).to_4x4(), {(o.parent or o): e for o, e in zip(W, r)}
def vehicles(o):
    """Build the asked vehicles, write out/<name>.glb with all levels, then the stage with one level of each"""
    import importlib; scene = bpy.context.scene; made = {}; (HERE / 'out').mkdir(exist_ok=True); (HERE / 'stage').mkdir(exist_ok=True)
    for name in o.only.split(','):
        mod = importlib.import_module(name); mod.materials(); made[name] = {}
        for lod in [o.lod] if o.draft else range(mod.LODS):
            c = bpy.data.collections.new(f'{name}_LOD{lod}'); scene.collection.children.link(c); COARSE[0] = lod > 0; SWAP.clear(); SWAP.update(mod.SWAP.get(lod, {})); mod.build(c, lod); made[name][lod] = c
            print('BUILT', c.name, sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in c.objects if ob.type == 'MESH'), 'triangles,', len({m.name for ob in c.objects if ob.type == 'MESH' for m in ob.data.materials}), 'materials,', sum(len(ob.data.materials) for ob in c.objects if ob.type == 'MESH'), 'draw calls')
        if not o.draft:
            for ob in bpy.data.objects: ob.select_set(ob.name.startswith(name + '_'))
            f = HERE / 'out' / f'{name}.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); pack(f); print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB')
    top = bpy.data.collections.new('vehicles'); scene.collection.children.link(top); z = ground()
    for i, spec in enumerate(o.stage or [f'{n}@{-28 - 3 * i},-45,0' for i, n in enumerate(made)]):
        name, at = spec.split('@'); x, y, h = map(float, at.split(',')); c = made[name][o.lod]; new = {ob: ob.copy() for ob in c.objects}; M, spring = stand(z, c.objects, x, y, h)
        for ob, n in new.items():
            top.objects.link(n); n.name = f'st{i}_{ob.name}'
            if ob.parent: n.parent = new[ob.parent]
            else: n.matrix_basis = M @ Matrix.Translation((0, 0, spring.get(ob, 0))) @ ob.matrix_basis
    for lods in made.values():
        for c in lods.values(): scene.collection.children.unlink(c); [bpy.data.objects.remove(ob) for ob in list(c.objects)]; bpy.data.collections.remove(c)
    f = HERE / 'stage' / 'part.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(f), compress=True, relative_remap=True); print('WROTE', f)
