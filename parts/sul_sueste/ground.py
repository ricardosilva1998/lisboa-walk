# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: setts round the station, pale slabs on the forecourt, roads, domed lawns with their low wall, the raised deck with its ramp, the terminal's footing. Outline and heights: plan.py."""
from base import *
import mathutils.geometry as mg
from mathutils import Vector
Z = np.load(HERE / 'cache/ground.npz'); X, Y, H, RING, EDGE = (Z[k] for k in ('X', 'Y', 'z', 'ring', 'edge')); AREAS = json.loads((HERE / 'cache/areas.json').read_text())
def inside(ring, p):
    r = np.asarray(ring); q = np.roll(r, -1, 0); x, y = np.asarray(p, float).T; c = np.zeros(len(x), bool)
    for (ax, ay), (bx, by) in zip(r, q): c ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay + 1e-12) + ax)
    return c
def away(ring, p):
    """Distance from points to a closed line."""
    r = np.asarray(ring, float); q = np.roll(r, -1, 0); d = q - r; p = np.asarray(p, float)[:, None]; t = np.clip(((p - r) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); return np.hypot(*np.moveaxis(p - r - t[..., None] * d, 2, 0)).min(1)
LAWNS = [r for k, r in AREAS if k == 'grass']; DECK = [tuple(p) for p in D['raised_deck']['ring']]
def z(p, domes=True):
    """Height of the ground: the scan, evened out, led to the neighbours' heights over the last 6 m; lawns are domed."""
    p = np.asarray(p, float).reshape(-1, 2); i = np.clip((p[:, 0] - X[0]) / 2, 0, len(X) - 1.001); j = np.clip((p[:, 1] - Y[0]) / 2, 0, len(Y) - 1.001); a, b = i.astype(int), j.astype(int); f, g = i - a, j - b
    h = H[b, a] * (1 - f) * (1 - g) + H[b, a + 1] * f * (1 - g) + H[b + 1, a] * (1 - f) * g + H[b + 1, a + 1] * f * g
    near = np.clip(1 - away([at(-22, -3), at(W + 45, -3), at(W + 45, DEEP + 3), at(-22, DEEP + 3)], p) / 5, 0, 1); near[inside([at(-22, -3), at(W + 45, -3), at(W + 45, DEEP + 3), at(-22, DEEP + 3)], p)] = 1; h += near * (G0 - h)      # level at every door
    d = np.hypot(p[:, None, 0] - EDGE[:, 0], p[:, None, 1] - EDGE[:, 1]); k = d.argsort(1)[:, :3]; e = np.take_along_axis(d, k, 1) + 1e-6; ze = (EDGE[k, 2] / e).sum(1) / (1 / e).sum(1); w = np.clip(1 - e[:, 0] / 6, 0, 1); w = np.where(e[:, 0] < .02, 1, w * w * (3 - 2 * w)); h += w * (ze - h)
    if domes:
        for r in LAWNS: q = inside(r, p); t = np.where(q, np.clip(away(r, p) / 9, 0, 1), 0); big = 1.15 if len(r) and abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) > 1200 else .35; h += big * t * t * (3 - 2 * t) + .06 * q
    return h
def stair_hole(A, B_, C, D_, e=.10):
    """Hole inside three parapets: A to B_ left side going in, D_ to C right side; its edges lie under the parapets."""
    A, B_, C, D_ = (np.array(p, float) for p in (A, B_, C, D_)); u, w = (B_ - A) / np.hypot(*(B_ - A)), (D_ - A) / np.hypot(*(D_ - A)); return [tuple(p) for p in (A + e * (w + u), B_ + e * (w - u), C - e * (w + u), D_ + e * (u - w))]
_w = [tuple(p) for p in D['metro']['stair_west']['walls']]; HOLES = [stair_hole(_w[0], _w[1], _w[3], _w[4]), stair_hole((276.0, -863.5), (263.0, -863.5), (263.0, -857.0), (276.0, -857.0))]
def surface(m):
    """One triangulated sheet with all borders in it, sorted into kinds by the middle of each triangle."""
    step = 4.; P = [tuple(p) for p in EDGE[:, :2]]; E = [(i, (i + 1) % len(P)) for i in range(len(P))]
    for k, r in [*AREAS, *(('hole', r) for r in HOLES)]:
        r = [(p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k) for p, q in zip(r, r[1:] + r[:1]) for k in [max(1, math.ceil(math.dist(p, q) / 2))] for i in range(k)]; n = len(P)      # short edges: a long one beside a seam would bridge its dips
        P += r; E += [(n + i, n + (i + 1) % len(r)) for i in range(len(r))]
    g = np.array([(x, y) for x in np.arange(X[0], X[-1], step) for y in np.arange(Y[0], Y[-1], step)]); g = g[inside(RING, g) & (away(RING, g) > step * .4)]; P += [tuple(p) for p in g]
    V, _, F, *_ = mg.delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-3); V = np.array([v[:] for v in V]); F = np.array([f[:] for f in F]); c = V[F].mean(1); keep = inside(RING, c) & ~np.logical_or.reduce([inside(r, c) for r in HOLES]); F, c = F[keep], c[keep]
    kind = np.full(len(F), 'paving', object)
    for k, name in (('slabs', 'forecourt'), ('road', 'sett'), ('grass', 'grass')):
        hit = np.zeros(len(c), int)
        for a, r in AREAS: hit += (a == k) * inside(r, c)
        kind[hit % 2 == 1 if k != 'grass' else hit > 0] = name
    h = z(V)
    for k, tint in (('paving', (1.02, 1.0, .97)), ('forecourt', (1, 1, 1)), ('sett', (1.9, 1.85, 1.75)), ('grass', (1, 1, 1))):
        f = F[kind == k]; ix, inv = np.unique(f, return_inverse=True); w = math.radians(2.3); v = V[ix]
        if len(f): m.add(np.c_[v, h[ix] - (0 if k == 'grass' else 0)].tolist(), [t[::1] if turn(*v[t]) > 0 else t[::-1] for t in inv.reshape(-1, 3).tolist()], k, tint=tint)
turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def deck(m):
    """Raised deck at the east end of the quay, ending on y -920; ramps of 3 m on its west side and at the river."""
    (x0, y0), (x1, y1) = (212.0, -919.6), (224.3, -907.4); top = -6.78; f = lambda a, b: float(z([(a, b)])[0]); mat, t = 'concrete', (.80, .78, .74)
    m.add([(x0 + 3, y0 + 3, top), (x1, y0 + 3, top), (x1, y1, top), (x0 + 3, y1, top)], [[0, 1, 2, 3]], mat, tint=t); e = .012
    m.add([(x0, y0, f(x0, y0) + e), (x0 + 3, y0 + 3, top), (x0 + 3, y1, top), (x0, y1, f(x0, y1) + e), (x1, y0, f(x1, y0) + e), (x1, y0 + 3, top)], [[0, 1, 2, 3], [0, 4, 5, 1]], mat, tint=tuple(c * .97 for c in t)); m.add([(x0, y1, G0 - .2), (x0 + 3, y1, G0 - .2), (x1, y1, G0 - .2), (x1, y1, top), (x0 + 3, y1, top), (x0, y1, f(x0, y1) + e)], [[1, 0, 5, 4], [2, 1, 4, 3]], 'stone', tint=PINK); m.add([(x1, y0, -7.6), (x1, y0 + 3, -7.6), (x1, y1, -7.6), (x1, y1, top), (x1, y0 + 3, top), (x1, y0, f(x1, y0) + e)], [[0, 1, 4, 5], [1, 2, 3, 4]], 'stone', tint=PINK)
def hall_floor(m):
    """Inside the hall: walkable, level with the doors."""
    p = [at(u, v) for u, v in ((0, -.3), (W, -.3), (W, DEEP + .3), (0, DEEP + .3))]; plate(m, p, ZF, 'stone', (.86, .78, .70))
def lawn_wall(m):
    r = [tuple(p) for p in D['lawns']['low_wall']]
    for a, b in zip(r, r[1:]):
        a, b = np.array(a), np.array(b); l = float(np.hypot(*(b - a))); n = 1 if FAR else max(1, round(l / 1.6)); d = (b - a) / l
        for i in range(n):
            p, q = a + d * (l * i / n + .003), a + d * (l * (i + 1) / n - .003); zz = float(z([(p + q) / 2], False)[0]); s = Mesh(); box(s, -.22, .22, 0, float(np.hypot(*(q - p))), zz - .2 - G0, zz + .5 - G0, 'stone', L(.012, 0), True, tint=tuple(c * (1 + .05 * math.sin(i * 4.1)) for c in PINK)); face(m, s, p, q)
def pieces(b):
    kw = dict(lightmap=False, far='ground'); feet = [b.piece('ground_floor', surface, cell=0 if FAR else 5., **kw), b.piece('ground_deck', deck, cell=0, weather=False, **kw), b.piece('ground_hall', hall_floor, cell=0, weather=False, **kw)]; b.piece('lawn_wall', lawn_wall, lightmap=False)
    if FAR:
        for o in bpy.data.objects: o.select_set(o in feet)
        f = HERE / 'floor.glb'; bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_yup=True, export_normals=False, export_tangents=False, export_vertex_color='NONE'); f.exists() and print('GLB', f.name, round(f.stat().st_size / 1e6, 2), 'MB')
