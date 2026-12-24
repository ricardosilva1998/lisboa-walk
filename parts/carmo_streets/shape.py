# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small modelling kit of this part: surfaces as grids of points, collected by material. Frame of a front: x to the right seen from the street, y into the house, z up."""
import math
import numpy as np
A = lambda *q: np.array(q, float)
class Kit:
    def __init__(k): k.data = {}
    def tris(k, mat, t, colour=(1, 1, 1)):
        t = np.asarray(t, float).reshape(-1, 3, 3); k.data.setdefault(mat, []).append((t, np.broadcast_to(np.asarray(colour, float), t.shape)))
    def grid(k, mat, G, inside=None, out=None, colour=(1, 1, 1), only=(1, 1, 1)):
        """G: rows x columns x 3. inside: a point behind the surface; out: a direction it looks to. One of them turns the whole sheet the right way."""
        G = np.asarray(G, float); a, b, c, d = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; t = np.concatenate([np.stack([a, b, c], -2).reshape(-1, 3, 3), np.stack([a, c, d], -2).reshape(-1, 3, 3)])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-10; t, n = t[ok], n[ok]; to = np.asarray(out, float) if inside is None else (t.mean(1) - np.asarray(inside, float)) * only      # only: (1, 1, 0) looks sideways from an upright axis
        if (n * to).sum() < 0: t = t[:, ::-1]
        k.tris(mat, t, colour)
    def box(k, mat, x0, x1, y0, y1, z0, z1, colour=(1, 1, 1), skip=''):      # skip: sides nobody sees, of l r f b d u
        p = A((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        for s, q in dict(f=(0, 1, 5, 4), r=(1, 2, 6, 5), b=(2, 3, 7, 6), l=(3, 0, 4, 7), u=(4, 5, 6, 7), d=(3, 2, 1, 0)).items():
            if s not in skip: k.tris(mat, p[[q[0], q[1], q[2], q[0], q[2], q[3]]], colour)
    def mould(k, mat, plan, prof, colour=(1, 1, 1), lids=''):
        """A moulding round an open plan line (points x, y, wall on the right hand going along): prof is a list of (how far out, z)."""
        plan = np.asarray(plan, float); u = np.diff(plan, axis=0); u /= np.linalg.norm(u, axis=1)[:, None]; n = np.c_[u[:, 1], -u[:, 0]]; m = np.r_[n[:1], (n[:-1] + n[1:]) / (1 + (n[:-1] * n[1:]).sum(1))[:, None], n[-1:]]
        turn = np.r_[0, u[:-1, 0] * u[1:, 1] - u[:-1, 1] * u[1:, 0], 0]; G = np.array([np.c_[plan + m * d, np.full(len(plan), z)] for d, z in prof])
        for Q, (d, _) in zip(G, prof):      # a moulding wider than a step of the plan swallows it: without this its faces turn inside out and leave black holes
            for i in range(len(u)):
                if (Q[i + 1, :2] - Q[i, :2]) @ u[i] < 0: c = (i, i + 1) if turn[i] * d < turn[i + 1] * d else (i + 1, i); Q[c[0]] = Q[c[1]]
        k.grid(mat, G, inside=(plan[:, 0].mean(), plan[:, 1].max(), np.mean([z for _, z in prof])), colour=colour)
        for s in lids:
            e = G[-1 if s == 'u' else 0]; k.fill(mat, e[:, :2], [], lambda p, z=e[0, 2]: np.c_[p, np.full(len(p), z)], (0, 0, 1 if s == 'u' else -1), colour)
    def fill(k, mat, outline, holes, place, out, colour=(1, 1, 1)):      # flat shape with holes; place: 2-d points -> 3-d
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        loops = [list(map(tuple, o)) for o in (outline, *holes)]; p = np.array([q for o in loops for q in o], float); t = np.array(tessellate_polygon([[Vector((*q, 0)) for q in o] for o in loops])); t = place(p)[t]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); bad = (n * np.asarray(out, float)).sum(1) < 0; t[bad] = t[bad][:, ::-1]; k.tris(mat, t, colour)
    def plate(k, mat, outline, y0, y1, holes=(), colour=(1, 1, 1), back=False):      # board cut out of x, z shapes, front at y0
        k.fill(mat, outline, holes, lambda p: np.c_[p[:, 0], np.full(len(p), y0), p[:, 1]], (0, -1, 0), colour)
        if back: k.fill(mat, outline, holes, lambda p: np.c_[p[:, 0], np.full(len(p), y1), p[:, 1]], (0, 1, 0), colour)
        for i, o in enumerate((outline, *holes)):
            o = np.asarray(o, float); o = o[::-1] if (np.roll(o[:, 0], -1) * o[:, 1] - o[:, 0] * np.roll(o[:, 1], -1)).sum() > 0 else o      # anticlockwise in x, z
            for a, b in zip(o, np.roll(o, -1, 0)):
                n = A(b[1] - a[1], 0, a[0] - b[0]) * (1 if i == 0 else -1); q = A((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])); t = q[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3); m = np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0]); k.tris(mat, t if m @ n > 0 else t[:, ::-1], colour)
    def sweep(k, mat, path, prof, colour=(1, 1, 1), ref=(0, -1, 0), scale=None, closed=False):
        """prof (sideways, towards ref) carried along a 3-d path; closed: the profile is a ring."""
        P = np.asarray(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; R = np.broadcast_to(np.asarray(ref, float), P.shape); S = np.cross(T, R); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-12; prof = np.asarray(prof, float); prof = np.r_[prof, prof[:1]] if closed else prof
        s = np.ones(len(P)) if scale is None else np.asarray(scale, float); G = P[:, None] + (S[:, None] * prof[None, :, :1] + R[:, None] * prof[None, :, 1:]) * s[:, None, None]
        c = P + R * (prof[:, 1].min() + (0 if not closed else np.ptp(prof[:, 1]) / 2) - (0 if closed else .02)) * s[:, None]; a, b, d, e = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; t = np.concatenate([np.stack([a, b, d], -2).reshape(-1, 3, 3), np.stack([a, d, e], -2).reshape(-1, 3, 3)]); m = np.repeat(((c[:-1] + c[1:]) / 2)[:, None], G.shape[1] - 1, 1).reshape(-1, 3); m = np.r_[m, m]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-11; t, n, m = t[ok], n[ok], m[ok]
        if (n * (t.mean(1) - m)).sum() < 0: t = t[:, ::-1]
        k.tris(mat, t, colour)
    def tube(k, mat, path, r, n=6, colour=(1, 1, 1), ref=(0, -1, 0), scale=None): k.sweep(mat, path, [(r * math.cos(a), r * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n], colour, ref, scale, True)
    def lathe(k, mat, c, prof, n=20, colour=(1, 1, 1), axis='z', arc=(0, 2 * math.pi)):      # prof: (radius, height)
        a = np.linspace(*arc, n + 1); G = np.array([[(r * math.cos(t), r * math.sin(t), h) for t in a] for r, h in prof]); mid = A(0, 0, np.mean([h for _, h in prof]))
        if axis == 'y': G = np.stack([G[..., 0], -G[..., 2], G[..., 1]], -1); mid = A(0, -mid[2], 0)
        k.grid(mat, G + np.asarray(c, float), inside=mid + np.asarray(c, float), colour=colour, only=(1, 0, 1) if axis == 'y' else (1, 1, 0))
    def ball(k, mat, c, r, n=8, colour=(1, 1, 1), sq=(1, 1, 1)): a = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 1); b = np.linspace(0, 2 * math.pi, n + 1); k.grid(mat, np.array([[(math.cos(p) * math.cos(q) * r * sq[0], math.cos(p) * math.sin(q) * r * sq[1], math.sin(p) * r * sq[2]) for q in b] for p in a]) + np.asarray(c, float), inside=c, colour=colour)
    def put(k, other, f):      # another kit's shapes, moved by f(points)
        for m, L in other.data.items():
            for t, c in L:
                q = f(t.reshape(-1, 3)).reshape(-1, 3, 3); same = np.linalg.det(np.stack([f(A((1, 0, 0)))[0] - f(A((0, 0, 0)))[0], f(A((0, 1, 0)))[0] - f(A((0, 0, 0)))[0], f(A((0, 0, 1)))[0] - f(A((0, 0, 0)))[0]])) > 0; k.data.setdefault(m, []).append((q if same else q[:, ::-1], c if same else c[:, ::-1]))
    def relief(k, mat, X, Z, Y, dark=.42, cull=False, soft=1.):
        """Carving as one closed sheet: Y (rows x columns) stands out towards the street. Hollows get dirt by themselves; cull: what does not stand out of the wall falls away; soft: how much the edges are worn round, 1 = fully."""
        q = np.pad(Y, 1, 'edge'); s = sum(w * v * q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i, w in ((-1, .25), (0, .5), (1, .25)) for j, v in ((-1, .25), (0, .5), (1, .25))); s = Y + soft * (s - Y); Y = s if cull else np.r_[Y[:1], np.c_[Y[1:-1, :1], s[1:-1, 1:-1], Y[1:-1, -1:]], Y[-1:]]      # worn edges: no saw teeth where a rib crosses the grid at an angle; the rim stays, the flanks begin there
        P = np.stack([X, -Y, Z], -1); b = Y.copy()
        for _ in range(3): q = np.pad(b, 1, 'edge'); b = sum(q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
        c = 1 - dark * np.clip((b - Y) / .016, 0, 1)[..., None] * np.array((.92, 1., 1.08)); f = lambda G: np.concatenate([np.stack([G[:-1, :-1], G[:-1, 1:], G[1:, 1:]], -2).reshape(-1, 3, 3), np.stack([G[:-1, :-1], G[1:, 1:], G[1:, :-1]], -2).reshape(-1, 3, 3)]); t, c = f(P), f(c)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ok = (np.linalg.norm(n, axis=1) > 1e-9) & ((t[..., 1].min(1) < -1e-4) | (not cull)); t, c, n = t[ok], c[ok], n[ok]; w = n[:, 1] > 0; t[w], c[w] = t[w][:, ::-1], c[w][:, ::-1]; k.data.setdefault(mat, []).append((t, c))
def move(dx=0, dy=0, dz=0, s=1., mirror=False, turn=0.):      # turn: round the upright axis, radians
    c, q = math.cos(turn), math.sin(turn); return lambda p: (lambda v: np.c_[v[:, 0] * c - v[:, 1] * q + dx, v[:, 0] * q + v[:, 1] * c + dy, v[:, 2] + dz])(np.atleast_2d(p) * (np.array((-s if mirror else s, s, s))))
def spiral(r0, r1, turns, n, start=0., c=(0, 0)):      # x, z points from the outside in
    t = np.linspace(0, 1, n); r = r0 * (r1 / r0) ** t; a = start + turns * 2 * math.pi * t; return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]
def smooth(pts, n):      # Catmull-Rom through points
    p = np.asarray(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(out + [p[-2]])
# where each picture lies in tex/goods.webp and tex/grime.webp (goods.py paints them; Blender has no PIL)
N = 1024
CELL = dict(**{f'glove{i}': (i % 5 * 204, i // 5 * 260, 204, 260) for i in range(10)}, heart=(0, 520, 380, 340), lace=(384, 520, 200, 340), wreath=(590, 520, 190, 340), frame=(784, 520, 236, 280), drum=(0, 864, 1024, 160))      # x, y, width, height in pixels
def cell(name): x, y, w, h = CELL[name]; return x / N, 1 - (y + h) / N, (x + w) / N, 1 - y / N      # u0, v0, u1, v1
GRIME = dict(soot=(0, 0, .5, 1), drips=(.5, 0, .75, 1), crack=(.75, 0, 1, 1))      # u0, v0, u1, v1; the top edge touches the ledge
