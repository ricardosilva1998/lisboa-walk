# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mesh helpers for the monument, numpy only (used by build.py inside Blender and by the photo fit outside it).
A body is a plan swept up a profile. The plan is a convex polygon given by wall directions and distances from its centre
(circle = many equal walls, square = 4, octagon = 8, corner pier = 4 in a turned frame). The profile is a list of
(offset, z): the plan grown by `offset` metres at height z. Bodies overlap freely; each one is closed."""
import numpy as np

def plan_round(r, n=64): return np.arange(n) * 2 * np.pi / n, np.full(n, float(r))
def plan_square(a, turn=0.): return np.radians(turn) + np.arange(4) * np.pi / 2, np.full(4, float(a))
def plan_oct(a, b, grow_diag=True):
    """Octagon: walls facing N, E, S, W at distance a, the four diagonal walls at b. grow_diag=False: profile offsets leave the diagonal walls where they are."""
    return np.arange(8) * np.pi / 4, np.array([a, b] * 4, float), np.array([1., 1. if grow_diag else 0.] * 4)
def plan_box(front, back, half, turn):
    """Rectangle in a frame turned by `turn` degrees (0 = towards +X): front and back distances along it, half width across."""
    return np.radians(turn) + np.arange(4) * np.pi / 2, np.array([front, half, -back, half], float)

def ring(plan, offset, centre=(0., 0.)):
    """Corner points of the plan grown by offset (walls move out square to themselves)."""
    th, h = plan[0], plan[1]; h = h + offset * (plan[2] if len(plan) > 2 else 1.); n = len(th); out = np.empty((n, 2))
    for i in range(n):
        j = (i + 1) % n
        A = np.array([[np.cos(th[i]), np.sin(th[i])], [np.cos(th[j]), np.sin(th[j])]])
        out[i] = np.linalg.solve(A, [h[i], h[j]])
    return out + np.asarray(centre)

def sweep(plan, profile, centre=(0., 0.)):
    """Closed mesh: verts (N,3), faces (list of index tuples). Profile runs bottom to top."""
    n = len(plan[0]); v = []; f = []
    for o, z in profile:
        r = ring(plan, o, centre); e = np.roll(r, -1, 0) - r; g = np.roll(e, -1, 0); assert (e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0] > -1e-9).all(), f'plan crosses itself at offset {o:.3f}, height {z:.3f}'
        v += [(x, y, z) for x, y in r]
    for k in range(len(profile) - 1):
        a, b = k * n, (k + 1) * n
        f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    f.append(tuple(range(n - 1, -1, -1))); top = (len(profile) - 1) * n; f.append(tuple(range(top, top + n)))
    return np.array(v, float), f

def quarter(o0, z0, o1, z1, first='o', n=8):
    """Quarter-ellipse from (o0, z0) to (o1, z1). first='o': leaves sideways and arrives vertical; first='z': leaves vertical, arrives sideways."""
    t = np.linspace(0, np.pi / 2, n + 1)[1:]; s, c = np.sin(t), 1 - np.cos(t)
    a, b = (s, c) if first == 'o' else (c, s)
    return [(o0 + (o1 - o0) * p, z0 + (z1 - z0) * q) for p, q in zip(a, b)]

def torus(o, z0, z1, out, n=8):
    """Half-round bead between z0 and z1 standing `out` proud of offset o."""
    t = np.linspace(0, np.pi, n + 1); return [(o + out * np.sin(a), z0 + (z1 - z0) * (1 - np.cos(a)) / 2) for a in t]

def ellipsoid(c, r, n=12, m=8):
    """Stand-in blob: centre c, radii r (3)."""
    v = [(c[0], c[1], c[2] - r[2])]; f = []
    for j in range(1, m):
        ph = -np.pi / 2 + np.pi * j / m
        v += [(c[0] + r[0] * np.cos(ph) * np.cos(t), c[1] + r[1] * np.cos(ph) * np.sin(t), c[2] + r[2] * np.sin(ph)) for t in np.arange(n) * 2 * np.pi / n]
    v.append((c[0], c[1], c[2] + r[2])); top = len(v) - 1
    f += [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(m - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n; f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    a = 1 + (m - 2) * n; f += [(a + i, a + (i + 1) % n, top) for i in range(n)]
    return np.array(v, float), f

def prism(outline, y0, y1):
    """Flat upright slab: outline = [(x, z), ...] going round once, pushed from y0 to y1."""
    n = len(outline); v = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    v = np.array(v, float); a = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    if (a > 0) == (y1 > y0): f = [q[::-1] for q in f]      # keep the faces looking outwards whichever way the outline runs
    return v, f

def turn(v, deg, about=(0., 0.)):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); o = np.array(v, float); x, y = o[:, 0] - about[0], o[:, 1] - about[1]
    o[:, 0], o[:, 1] = about[0] + c * x - s * y, about[1] + s * x + c * y; return o

def outward(v, f, open_=None):
    """Faces turned to look outwards: by the volume of a closed body, or for an open strip so that most of its area faces the direction open_ (x, y)."""
    v = np.asarray(v, float); s = 0.
    for q in f:
        c = np.sum([np.cross(v[a], v[b]) for a, b in zip(q, q[1:] + q[:1])], 0); s += c @ v[q[0]] if open_ is None else c[:2] @ np.asarray(open_)
    return [q[::-1] for q in f] if s < 0 else f

def join(parts):
    """[(verts, faces), ...] -> one (verts, faces)."""
    V = []; Fc = []; n = 0
    for v, f in parts: V.append(v); Fc += [tuple(i + n for i in q) for q in f]; n += len(v)
    return np.vstack(V), Fc

def tri_count(faces): return sum(len(q) - 2 for q in faces)


def notch(profile, zs, depth=.008, half=.004):
    """Cut a small V groove (a horizontal joint) into the profile at each height in zs; it must fall on a stretch between two profile points."""
    out = []
    for (o0, z0), (o1, z1) in zip(profile[:-1], profile[1:]):
        out.append((o0, z0)); lo, hi = min(z0, z1), max(z0, z1)
        for z in sorted([z for z in zs if lo + half < z < hi - half], reverse=z1 < z0):
            t = (z - z0) / (z1 - z0); o = o0 + t * (o1 - o0); s = half if z1 > z0 else -half
            out += [(o, z - s), (o - depth, z), (o, z + s)]
    out.append(profile[-1]); return out

def wall_blocks(dist, turn_deg, profile, courses, joints, half_len, gap=.005, thick=.07, jog=None):
    """Facing blocks of one straight wall: the wall faces direction turn_deg at `dist` from the axis; profile = [(offset, z)] bottom to top.
    courses = [z0, z1, ...] course boundaries; joints(i) = positions along the wall of the upright joints of course i. Returns closed prisms, one per block.
    jog(i) = (out, up): how far each block of course i sits off its place, a few millimetres, so that the joints are not dead level (259)."""
    t = np.radians(turn_deg); out_d = np.array([np.cos(t), np.sin(t)]); along = np.array([-out_d[1], out_d[0]]); parts = []
    P = np.array(profile, float)
    for i in range(len(courses) - 1):
        za, zb = courses[i] + gap / 2, courses[i + 1] - gap / 2; m = (P[:, 1] > za) & (P[:, 1] < zb)
        oa, ob = np.interp(za, P[:, 1], P[:, 0]), np.interp(zb, P[:, 1], P[:, 0])
        front = [(oa, za)] + [tuple(p) for p in P[m]] + [(ob, zb)]; back = [(min(o for o, _ in front) - thick, zb), (min(o for o, _ in front) - thick, za)]
        poly = front + back; n = len(poly); js = [-half_len] + sorted(j for j in joints(i) if -half_len + .15 < j < half_len - .15) + [half_len]
        for u0, u1 in zip(js[:-1], js[1:]):
            v = []; dy, dz = jog(i) if jog else (0, 0)
            for u in (u0 + gap / 2, u1 - gap / 2):
                v += [tuple((dist + o + dy) * out_d + u * along) + (z + dz,) for o, z in poly]
            f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
            parts.append((np.array(v, float), [q[::-1] for q in f]))
    return join(parts)

def sweep_rings(rings, zs, close=True):
    """Closed mesh from explicit rings: rings[i] = (n, 2) plan points at height zs[i] (same count and order in every ring, counter-clockwise from above)."""
    n = len(rings[0]); v = []; f = []
    for r, z in zip(rings, zs): v += [(x, y, z) for x, y in r]
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n; f += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    if close: f.append(tuple(range(n - 1, -1, -1))); top = (len(rings) - 1) * n; f.append(tuple(range(top, top + n)))
    return np.array(v, float), f

def tube(points, radius, n=8, closed=False):
    """Round rod along a polyline of 3D points (closed=True joins the ends into a ring)."""
    P = np.array(points, float); m = len(P); v = []; f = []
    for i in range(m):
        a = P[(i - 1) % m] if (closed or i > 0) else P[i]; b = P[(i + 1) % m] if (closed or i < m - 1) else P[i]; t = b - a; t /= np.linalg.norm(t)
        ref = np.array([0, 0, 1.]) if abs(t[2]) < .9 else np.array([1., 0, 0]); x = np.cross(t, ref); x /= np.linalg.norm(x); y = np.cross(t, x)
        r = radius[i] if np.ndim(radius) else radius
        v += [tuple(P[i] + r * (np.cos(q) * x + np.sin(q) * y)) for q in np.arange(n) * 2 * np.pi / n]
    for i in range(m if closed else m - 1):
        a, b = i * n, ((i + 1) % m) * n; f += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
    if not closed: f += [tuple(range(n - 1, -1, -1)), tuple(range((m - 1) * n, m * n))]
    return np.array(v, float), f

def place(v, origin, x_axis, y_axis=(0, 0, 1.)):
    """Local (x, y, z) -> world: x along x_axis, y along y_axis, z along their cross product (out of the surface)."""
    x = np.array(x_axis, float); y = np.array(y_axis, float); z = np.cross(x, y); v = np.asarray(v, float)
    return np.asarray(origin, float) + v[:, :1] * x + v[:, 1:2] * y + v[:, 2:3] * z

def grid_plane(h, w, ht, origin, x_axis, y_axis=(0, 0, 1.), mask_below=None):
    """Relief patch on a flat face: h[j, i] heights (m) over a w x ht rectangle centred on origin; x to the right, y up, heights along x cross y."""
    ny, nx = h.shape; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-ht / 2, ht / 2, ny))
    v = place(np.column_stack([X.ravel(), Y.ravel(), h.ravel()]), origin, x_axis, y_axis); return v, _quads(nx, ny, h, mask_below)

def grid_cyl(h, r, z0, z1, a0, a1, mask_below=None):
    """Relief patch on an upright cylinder of radius r (r may be an array per row): h[j, i] over angles a0..a1 (degrees, counter-clockwise from +X) and heights z0..z1. Row 0 is the bottom."""
    ny, nx = h.shape; A, Z = np.meshgrid(np.radians(np.linspace(a0, a1, nx)), np.linspace(z0, z1, ny)); R = (np.asarray(r, float).reshape(-1, 1) if np.ndim(r) else r) + h
    v = np.column_stack([(R * np.cos(A)).ravel(), (R * np.sin(A)).ravel(), Z.ravel()]); f = _quads(nx, ny, h, mask_below)
    return v, f

def _quads(nx, ny, h, mask_below):
    idx = np.arange(nx * ny).reshape(ny, nx); a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    q = np.stack([a, b, c, d], -1).reshape(-1, 4)
    if mask_below is not None:       # drop cells that lie flat on the background, so only the relief itself costs faces
        keep = (np.maximum(np.maximum(h[:-1, :-1], h[:-1, 1:]), np.maximum(h[1:, 1:], h[1:, :-1])) > mask_below).ravel(); q = q[keep]
    return [tuple(int(i) for i in r) for r in q]

def compact(v, f):
    """Drop vertices no face uses."""
    used = np.unique(np.concatenate([np.array(q) for q in f])); m = np.full(len(v), -1); m[used] = np.arange(len(used))
    return v[used], [tuple(int(m[i]) for i in q) for q in f]
