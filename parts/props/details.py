# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the streets still missed: scooters, bicycles, crates and sacks, awnings, cables, air conditioners, washing, flower pots, bells, letter boxes, name plates, covers.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import details
    me = details.scooter('maxi', level='near')      # a bpy mesh; same arguments give the same mesh; level 'near' | 'mid' | 'far' (far=True means level='far')

GROUND pieces: origin on the ground, front towards +Y. WALL pieces: the wall is the plane y = 0, they stand out towards +Y, x runs along the wall, z up;
placed in the kit frame of parts/buildings (o = +X) turn them by -90 degrees. Metres, linear colours. mid and far use one opaque material, plus a cut-out one for leaves, spokes and lattice.
Picture sheet: details_tex.py. Counts, photos and origins: NOTES.md, "Street details"."""
import contextlib, functools, json, math, pathlib, random, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
import cafe
from cafe import Geo, bend, shared, unwrapped
from street_props import _hung
J = json.loads((cafe.TEX / 'details.json').read_text()); CELL, GLYPH = J['cells'], J['glyphs']
cafe.SPEC.update({'detail': dict(col='props_detail', nrm='props_detail_n', rough=.62), 'detail_cut': dict(col='props_detail', rough=.7, cut=True), 'gloss': dict(rough=.20), 'screen_glass': dict(rough=.08, glass=True)})
BLACK, DARK, STEEL, TERRA, IRON = (.018, .018, .019), (.045, .045, .047), (.40, .40, .39), (.40, .15, .07), (.10, .098, .092)
T = Matrix.Translation; Rot = lambda deg, ax: Matrix.Rotation(math.radians(deg), 4, ax)

class Bag(Geo):
    """cafe.Geo; material 'plain' is the sheet's blank corner, so painted things share one material with everything else"""
    def add(s, v, n, uv, col, faces, mat):
        if mat == 'plain': u0, v0, u1, v1 = CELL['plain']; w = 1 - np.abs(np.asarray(uv, float).reshape(-1, 2) * 1.7 % 2 - 1); uv = w * (u1 - u0, v1 - v0) + (u0, v0); mat = 'detail'
        super().add(v, n, uv, col, faces, mat)
    def put(s, o, M):
        """Another Bag, moved by the matrix"""
        R = np.array(M.to_3x3()); s.v += [v @ R.T + np.array(M.translation) for v in o.v]; s.n += [n @ R.T for n in o.n]; s.uv += o.uv; s.c += o.c; s.f += [[i + s.k for i in f] for f in o.f]; s.m += o.m; s.k += o.k
    def quad(s, p, col, cell=None, mat='detail', both=False):
        """Corners: low left, low right, top right, top left as the viewer sees them; cell: name or (u0, v0, u1, v1)"""
        p = np.asarray(p, float); n = np.cross(p[1] - p[0], p[3] - p[0]); n = n / (np.linalg.norm(n) + 1e-12); u0, v0, u1, v1 = CELL[cell or 'plain'] if not isinstance(cell, (list, tuple)) else cell; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        s.add(p, [n] * 4, uv, col, [[0, 1, 2, 3]], mat)
        if both: s.add(p, [-n] * 4, uv, col, [[3, 2, 1, 0]], mat)
    def loft(s, rows, col, mat='plain', n=12, p=.72, ax='y', x=0., k=1):
        """Closed body from sections (t, low, high, half width) along y (low, high = z) or along z (low, high = y); p below 1 squares the section, k smooths between rows"""
        P = np.asarray(rows, float)
        if k > 1:      # Catmull-Rom
            Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = (np.arange(k) / k)[:, None]; P = np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]]); P[:, 3] = np.maximum(P[:, 3], .004)
        a = (np.arange(n + 1) + .5) * math.tau / n; pw = lambda q: np.sign(q) * np.abs(q) ** p; V = np.empty((len(P), n + 1, 3)); i, j = (1, 2) if ax == 'y' else (2, 1); mid = (P[:, 1] + P[:, 2]) / 2
        V[..., 0] = x + P[:, 3:4] * pw(np.cos(a)); V[..., i] = P[:, :1]; V[..., j] = mid[:, None] + ((P[:, 2] - P[:, 1]) / 2)[:, None] * pw(np.sin(a)); du = np.roll(V[:, :-1], -1, 1) - np.roll(V[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1); N = np.cross(du, np.gradient(V, axis=0)); C = V[:, :-1].mean(1, keepdims=True)
        N *= np.where((N * (V - C)).sum(-1, keepdims=True).sum(1, keepdims=True) < 0, -1, 1); w = n + 1; uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, w)[None], P[:, :1] * 1.3), -1)
        s.add(V, N, uv, col, [[r * w + q, r * w + q + 1, (r + 1) * w + q + 1, (r + 1) * w + q] for r in range(len(P) - 1) for q in range(n)], mat)
        for r, sg in ((0, np.sign(P[0, 0] - P[1, 0])), (-1, np.sign(P[-1, 0] - P[-2, 0]))): e = np.zeros(3); e[i] = sg; s.add(V[r, :-1], [e] * n, uv[r, :-1], col, [list(range(n))], mat)
    def arc(s, y, z, R, a0, a1, w, col, mat, n):
        """Mudguard round a wheel, open below, seen from both sides"""
        a = np.radians(np.linspace(a0, a1, n + 1)); prof = ((-1, -.035), (-.8, 0), (.8, 0), (1, -.035)); V = [(q * w, y + (R + d) * math.cos(t), z + (R + d) * math.sin(t)) for t in a for q, d in prof]; N = np.array([(q * .5, math.cos(t), math.sin(t)) for t in a for q, _ in prof]); F = [[i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4] for i in range(n) for j in range(3)]
        s.add(V, N, np.array(V)[:, :2], col, F, mat); s.add(np.array(V) - N * .003, -N, np.array(V)[:, :2], np.array(col) * .3, F, 'plain')

def me_size(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return np.ptp(v.reshape(-1, 3), axis=0)
def finish(g, name, level, wear, seed, wall=False, settle=True):
    name = f'{name}_{level}'
    if wall: me = _hung(g, name, wear, seed)
    else: low = min(v[:, 2].min() for v in g.v); g.v = [v - [0, 0, low] for v in g.v] if settle and abs(low) > 1e-6 else g.v; me = g.mesh(name, wear, seed)
    if 'detail_cut' in g.m: cafe.material('detail_cut').use_backface_culling = False
    if 'screen_glass' in g.m: b = cafe.material('screen_glass').node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .45; b.inputs['IOR'].default_value = 2.3
    return unwrapped(me) if level == 'near' and max(me_size(me)) > 1 else me

def piece(f):
    f = shared(f)
    @functools.wraps(f)
    def g(*a, far=False, **k):
        if far: k['level'] = 'far'
        assert k.get('level', 'near') in ('near', 'mid', 'far'), k['level']; return f(*a, **k)
    return g

# ---------------------------------------------------------------- pieces of other parts, called there and never copied
@functools.lru_cache(None)
def _kit():
    """parts/buildings elements and parts/east east_parts, imported aside: a street's own modules called `mesh` or `kit` stay what they are"""
    names = ('mesh', 'elements', 'fronts', 'drape', 'east_houses', 'east_parts'); old = {n: sys.modules.pop(n) for n in names if n in sys.modules}; path = sys.path[:]; P = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(P / 'buildings'), str(P / 'east')]
    try: import mesh, elements, east_parts; return mesh, elements, east_parts
    finally: sys.path[:] = path; [sys.modules.pop(n, None) for n in names]; sys.modules.update(old)
def _from_kit(g, m, paint):
    """A kit mesh (o, y, z) into a Bag; paint: kit material -> (material, colour)"""
    V = np.array(m.v)[:, [1, 0, 2]] * (-1, 1, 1); C = np.array(m.t); soft = np.zeros_like(V); fn = []
    for f in m.f:
        p = V[f]; q = np.roll(p, -1, 0); n = np.cross(p, q).sum(0); fn.append(n / (np.linalg.norm(n) + 1e-12)); soft[f] += n
    for f, mat, s, n in zip(m.f, m.m, m.s, fn): mt, c = paint[mat]; p = V[f]; ax = [i for i in range(3) if i != int(np.argmax(np.abs(n)))]; g.add(p, soft[f] if s else [n] * len(f), p[:, ax] * 2, C[f] * c, [list(range(len(f)))], mt)

# ---------------------------------------------------------------- scooters and motorbikes
def wheel(g, y, z, R, w, level, turn=0., spokes=5, x=0.):
    b = Bag(); n = dict(near=20, mid=12, far=10)[level]; h = w / 2
    if level == 'far': b.lathe([(0, -h), (R, -h), (R, h), (0, h)], (0, 0, 0), 'plain', BLACK, n)
    else:
        b.lathe([(R * .66, -h * .8), (R * .90, -h), (R, -h * .45), (R, h * .45), (R * .90, h), (R * .66, h * .8)] if level == 'near' else [(R * .66, -h), (R, -h * .8), (R, h * .8), (R * .66, h)], (0, 0, 0), 'plain', BLACK, n)
        b.lathe([(0, -h * .35), (R * .66, -h * .35), (R * .68, -h * .8)], (0, 0, 0), 'plain', DARK, n); b.lathe([(R * .68, h * .8), (R * .66, h * .35), (0, h * .35)], (0, 0, 0), 'plain', DARK, n)
        if level == 'near':
            b.lathe([(0, -h * 1.05), (.035, -h * 1.05), (.035, h * 1.05), (0, h * 1.05)], (0, 0, 0), 'plain', STEEL, 8); b.lathe([(R * .28, h * .62), (R * .42, h * .62), (R * .42, h * .66), (R * .28, h * .66)], (0, 0, 0), 'alu', (.6, .6, .6), 14)      # brake disc
            for i in range(spokes): b.box((R * .62, .030, h * .9), Rot(i * 360 / spokes, 'Z') @ T((R * .35, 0, 0)), 'plain', (.16, .16, .165), 0)
    g.put(b, T((x, y, z)) @ Rot(turn, 'Z') @ Rot(90, 'Y'))

def steered(deg, top, foot):
    """Turn about the steering head's own line, from `foot` up to `top` (y, z)"""
    p = Vector((0, *top)); return T(p) @ Matrix.Rotation(math.radians(deg), 4, (p - Vector((0, *foot))).normalized()) @ T(-p)
# half a nose section, (x / half width, place from back -1 to front 1): a ridge down the middle, flat creased panels
NOSE = ((0, 1), (.45, .78), (.86, .42), (1, -.1), (.78, -.8), (0, -1))
def nose(g, rows, col, mat):
    """rows (z, back y, front y, half width)"""
    ring = list(NOSE) + [(-u, v) for u, v in NOSE[-2:0:-1]]; V = [[(w * u, (a + b) / 2 + (b - a) / 2 * v, z) for u, v in ring] for z, a, b, w in rows]; n = len(ring)
    A = np.array(V); crease = int(np.argmax([r[2] for r in rows])); total = {}      # soft shading; hard only along the ridge and at the foremost row, below the lamps
    faces = [([(r, (i + 1) % n), (r, i), (r + 1, i), (r + 1, (i + 1) % n)], (i < n // 2, r < crease)) for r in range(len(rows) - 1) for i in range(n)]
    for f, part in faces:
        a, b, c, d = (A[k] for k in f); m = np.cross(c - a, d - b)      # length = twice the area, so wide faces weigh more
        for k in f: total[k, part] = total.get((k, part), 0) + m
    for f, part in faces: N = [total[k, part] / (np.linalg.norm(total[k, part]) + 1e-12) for k in f]; g.add([A[k] for k in f], N, [(0, 0)] * 4, col, [[0, 1, 2, 3]], mat)
    for r, sg in ((V[0], -1), (V[-1], 1)): g.add(r, [(0, 0, sg)] * n, [(0, 0)] * n, col, [list(range(n))[::sg]], mat)
def on_nose(g, rows, X, low, high, out, col, mat):
    """A flush panel on the nose: columns at X with bottom and top heights, `out` metres proud"""
    z_, a, b, w = np.array(rows).T; u, v = zip(*NOSE[:4])
    def at(x, z): ya, yb = np.interp(z, z_, a), np.interp(z, z_, b); return (x, (ya + yb) / 2 + (yb - ya) / 2 * np.interp(abs(x) / np.interp(z, z_, w), u, v) + out, z)
    for i in range(len(X) - 1): g.quad([at(X[i + 1], low[i + 1]), at(X[i], low[i]), at(X[i], high[i]), at(X[i + 1], high[i + 1])], col, mat=mat)

# Each body: lofts (role, axis, squareness, rows), tubes (role, radius, points; x is mirrored when not 0), all read off photo 1025
BIKES = {
 'maxi': dict(R=.27, w=.125, front=.70, rear=-.66, bar=(.30, 1.04, .36), lamp=(.545, .80), screen=(.44, 1.02, .42), tail=(-.94, .72), plate=(-.98, .52),
    lofts=[('paint', 'y', .75, [(-.95, .68, .75, .05), (-.80, .54, .80, .13), (-.55, .44, .80, .18), (-.25, .38, .76, .185), (-.05, .30, .66, .17), (.06, .27, .44, .15)]), ('paint', 'nose', 0, [(.30, .40, .47, .11), (.46, .37, .53, .18), (.60, .35, .60, .22), (.72, .32, .65, .235), (.80, .30, .60, .23), (.93, .27, .49, .19), (1.04, .25, .36, .09)]),
           ('black', 'y', .5, [(-.02, .20, .40, .17), (.22, .20, .38, .185), (.44, .24, .46, .15)]), ('seat', 'y', .65, [(-.84, .80, .89, .08), (-.62, .80, .93, .13), (-.40, .79, .92, .14), (-.32, .74, .82, .155), (-.06, .72, .79, .13), (.06, .66, .73, .06)])]),
 'classic': dict(R=.225, w=.10, front=.62, rear=-.56, bar=(.33, .98, .32), lamp=(.42, 1.00), screen=None, tail=(-.80, .62), plate=(-.83, .46),
    lofts=[('paint', 'y', .85, [(-.80, .50, .64, .07), (-.70, .34, .72, .15), (-.50, .28, .75, .20), (-.28, .28, .74, .19), (-.14, .30, .70, .13)]), ('paint', 'z', .8, [(.24, .36, .42, .13), (.45, .36, .42, .19), (.70, .35, .41, .19), (.86, .33, .40, .12), (1.00, .30, .42, .07)]),
           ('paint', 'y', .45, [(-.20, .22, .27, .16), (.10, .21, .26, .18), (.38, .22, .28, .15)]), ('seat', 'y', .75, [(-.72, .74, .80, .10), (-.45, .73, .83, .14), (-.24, .73, .81, .13), (-.10, .72, .78, .08)]), ('paint', 'y', .9, [(.24, .95, 1.03, .10), (.32, .94, 1.05, .12), (.42, .95, 1.05, .08)])]),
 'moto': dict(R=.31, w=.16, front=.72, rear=-.70, bar=(.40, 1.05, .38), tail=(-.87, .84), plate=(-.95, .58),
    lofts=[('paint', 'y', .82, [(-.13, .75, .83, .070), (-.03, .74, .915, .100), (.10, .74, .985, .145), (.22, .76, 1.015, .160), (.33, .80, .99, .130), (.38, .85, .94, .07)]), ('seat', 'y', .6, [(-.80, .835, .87, .05), (-.70, .82, .90, .095), (-.48, .79, .895, .120), (-.39, .77, .84, .130), (-.22, .75, .815, .130), (-.07, .75, .835, .085)]),
           ('paint', 'y', .7, [(-.87, .815, .85, .035), (-.74, .765, .84, .075), (-.50, .71, .81, .105), (-.20, .69, .77, .095)]), ('metal', 'y', .5, [(-.27, .34, .50, .09), (-.22, .27, .54, .130), (.06, .24, .52, .140), (.20, .27, .46, .115), (.24, .32, .40, .07)])])}

def slab(g, pts, t, col, mat='plain', sides=(-1, 1)):
    """Flat plate, outline (y, z, outer x), t metres thick inwards, on both sides of the bike or one"""
    for s in sides:
        A = np.array([(s * x, y, z) for y, z, x in pts]); B_ = A - (s * t, 0, 0); m = len(A); c = A.mean(0); u = np.cross(A[1] - A[0], A[2] - A[1]); u /= np.linalg.norm(u) * np.sign(u[0]) * s
        g.add(A, [u] * m, A[:, 1:] * 2, col, [list(range(m))], mat); g.add(B_, [-u] * m, A[:, 1:] * 2, col, [list(range(m))], mat)
        for i in range(m): j = (i + 1) % m; e = np.cross(A[j] - A[i], (1, 0, 0)); e *= np.sign(e @ ((A[i] + A[j]) / 2 - c)) / np.linalg.norm(e); g.add([A[i], A[j], B_[j], B_[i]], [e] * 4, [(0, 0)] * 4, col, [[0, 1, 2, 3]], mat)
def handlebar(f, by, bz, bx, level):
    """Bar, grips, levers and mirrors"""
    near, far = level == 'near', level == 'far'; q = dict(near=7, mid=4, far=3)[level]
    bar = [(-bx, by - .10, bz + .01), (-bx * .55, by - .03, bz + .03), (0, by + .02, bz), (bx * .55, by - .03, bz + .03), (bx, by - .10, bz + .01)]; f.tube(bend(bar, 16) if near else bar if not far else bar[::2], .013 if not far else .02, q, 'plain', DARK, caps=not far)
    if not far:
        for s in (-1, 1):
            f.tube([(s * bx * .70, by - .055, bz + .025), (s * (bx + .01), by - .102, bz + .01)], .019, q, 'plain', BLACK); a, b = (s * bx * .62, by - .035, bz + .03), (s * bx * .92, by + .02, bz + .22)
            f.tube([a, b], .006, 3, 'plain', BLACK, caps=False); m = Bag(); m.loft([(-.012, -.045, .045, .062), (.004, -.05, .05, .068), (.022, -.03, .03, .04)], BLACK, 'plain', 10 if near else 6, .8); m.quad([(.056, -.0135, -.038), (-.056, -.0135, -.038), (-.056, -.0135, .038), (.056, -.0135, .038)], (.55, .60, .66), mat='alu' if near else 'detail'); f.put(m, T((b[0], b[1], b[2] + .03)) @ Rot(-s * 8, 'Z'))
            if near: f.tube([(s * bx * .66, by + .0, bz + .015), (s * bx * .97, by - .055, bz + .0)], .006, 4, 'plain', STEEL)
def moto_wheel(g, y, z, R, w, level, discs=()):
    """Round tyre, open cast rim, five spokes; discs: (x, radius)"""
    if level == 'far': return wheel(g, y, z, R, w, level)
    b = Bag(); near = level == 'near'; n = 28 if near else 10; h = w / 2
    b.lathe([(R * .70, -h * .6), (R * .82, -h), (R * .93, -h * .85), (R, -h * .3), (R, h * .3), (R * .93, h * .85), (R * .82, h), (R * .70, h * .6)] if near else [(R * .70, -h), (R, -h * .7), (R, h * .7), (R * .70, h)], (0, 0, 0), 'plain', BLACK, n)
    b.lathe([(R * .74, h * .8), (R * .63, h * .5), (R * .63, -h * .5), (R * .74, -h * .8)] if near else [(R * .68, h), (R * .68, -h)], (0, 0, 0), 'plain', (.09, .09, .095), n)
    if near: b.lathe([(0, -h * .8), (.036, -h * .8), (.036, h * .8), (0, h * .8)], (0, 0, 0), 'plain', (.09, .09, .095), 8)
    for i in range(5): b.box((R * .64, .034, h * .55), Rot(i * 72 + 18, 'Z') @ T((R * .34, 0, 0)), 'plain', (.09, .09, .095), 0)
    for x, r in discs if near else (): b.lathe([(r * .70, x - .003), (r, x - .003), (r, x - .003), (r, x + .003), (r, x + .003), (r * .70, x + .003), (r * .70, x + .003), (r * .70, x - .003)], (0, 0, 0), 'alu', (.27, .27, .27), 24)      # doubled points: flat faces, hard edges
    g.put(b, T((0, y, z)) @ Rot(90, 'Y'))

def moto(colour, steer, lean, level):
    """Naked motorbike, chain on the left, exhaust on the right; upright, scooter() leans it"""
    B = BIKES['moto']; g, f = Bag(), Bag(); near, far = level == 'near', level == 'far'; n = dict(near=12, mid=8, far=6)[level]; q = dict(near=6, mid=4, far=3)[level]; R, yf, yr = B['R'], B['front'], B['rear']; by, bz, bx = B['bar']; by -= yf
    gloss, alu = ('gloss', 'alu') if near else ('plain', 'plain'); case, frame = (.13, .13, .135), (.035, .035, .037); role = dict(paint=(gloss, colour), seat=('plain', (.020, .019, .018)), metal=('plain', case))
    for r, ax, p, rows in B['lofts'][:2] + B['lofts'][3:] if far else B['lofts']: g.loft([rows[0], rows[len(rows) // 2], rows[-2]] if far else rows, role[r][1], role[r][0], n, p, ax, k=2 if near else 1)
    moto_wheel(f, 0, R, R, .115, level, ((-.062, .15), (.062, .15))); moto_wheel(g, yr, R, R, B['w'], level, ((.082, .11),))
    tilt = T((0, .11, .61)) @ Rot(-18, 'X'); far or g.box((.23, .19, .24), tilt, 'plain', (.075, .075, .078), .012 if near else 0)      # cylinders lean forward
    leg = lambda z: -(z - R) * .408      # fork legs run parallel to the steering head
    handlebar(f, by, bz, bx, level); lamp = [(-.17, .82, .92, .05), (-.12, .79, .95, .08), (-.07, .782, .958, .088)]; far or f.loft(lamp, BLACK, gloss, n, 1.); f.loft([(-.17 if far else -.07, .789, .951, .081), (-.052, .81, .93, .06)], (.36, .38, .39), gloss, n, 1.)
    if far: f.tube([(0, leg(1.05), 1.05), (0, 0, R)], .035, 3, 'plain', DARK); g.box((.15, .55, .10), T((0, -.44, .36)) @ Rot(8, 'X'), 'plain', frame, 0); g.box((.17, .66, .36), T((0, -.12, .62)), 'plain', frame, 0)
    else:
        for s in (-1, 1):
            f.tube([(s * .098, 0, R), (s * .098, leg(.60), .60)], .019, q, alu, (.55, .55, .54)); f.tube([(s * .098, leg(.54), .54), (s * .098, leg(1.01), 1.01)], .027, q, 'plain', (.05, .05, .052))
            if near: f.tube([(s * .035, by + .01, .98), (s * .035, by + .015, bz + .01)], .014, 4, 'plain', DARK, caps=False); f.tube([(s * .10, -.19, .84), (s * .185, -.17, .84)], .007, 3, 'plain', BLACK, caps=False); f.box((.05, .035, .030), T((s * .20, -.168, .84)), 'plain', (.50, .16, .015), 0); g.tube([(s * .06, -.80, .79), (s * .13, -.83, .78)], .007, 3, 'plain', BLACK, caps=False); g.box((.05, .035, .030), T((s * .15, -.835, .78)), 'plain', (.50, .16, .015), 0)
            c = Bag(); r = (.080, .068)[s < 0]; c.lathe([(r * 1.12, 0), (r * 1.08, .016), (r * .80, .028), (r * .74, .022), (0, .024)] if near else [(r * 1.12, 0), (r, .024), (0, .024)], (0, 0, 0), alu, (.24, .24, .24), 14 if near else 7); [c.box((.011, .011, .012), T((r * .95 * math.cos(k * math.tau / 6), r * .95 * math.sin(k * math.tau / 6), .018)), 'alu', (.45, .45, .45), 0) for k in range(6) if near]; g.put(c, T((s * .132, (-.05, .05)[s < 0], (.38, .37)[s < 0])) @ Rot(s * 90, 'Y'))      # clutch right, alternator left
            g.tube([(s * .10, -.16, .60), (s * .085, -.66, .785)], .013, 4, 'plain', frame)
            if near: g.tube([(s * .13, -.20, .37), (s * .215, -.21, .37)], .012, 4, 'plain', BLACK)
            pipe = [(s * .055, .20, .62), (s * .06, .31, .54), (s * .06, .30, .30), (.03 + s * .045, .16, .205), (.07 + s * .02, -.18, .205)]; g.tube(pipe, .019, 5 if near else 4, alu, (.42, .37, .31), caps=False)
        near and f.tube([(-.115, 0, R), (.115, 0, R)], .015, q, 'plain', DARK); f.arc(0, R, R + .014, 65, 148, .062, colour, gloss, 8 if near else 4)
        for z in (.80, .985): f.box((.25, .075, .032), T((0, leg(z) - .022, z)) @ Rot(22, 'X'), 'plain', (.08, .08, .083), 0)
        if near: slab(f, [(-.23, .91, .100), (-.23, .84, .100), (-.10, .855, .098), (-.10, .885, .098)], .012, BLACK)
        f.loft([(-.27, 1.00, 1.05, .04), (-.20, .985, 1.07, .055), (-.17, .99, 1.04, .045)], BLACK, 'plain', 8 if near else 5, .7)      # lamp ears, instrument
        g.tube([(0, .473, .80), (0, .407, .96)], .036, q, 'plain', frame)
        slab(g, [(.45, .92, .045), (.10, .80, .140), (-.22, .61, .140), (-.27, .44, .140), (-.18, .39, .140), (.44, .81, .045)], .028, frame); slab(g, [(.42, .88, .132), (.45, .79, .160), (.14, .80, .163)], .012, colour, gloss); slab(g, [(.45, .79, .160), (.34, .69, .136), (.14, .80, .163)], .012, colour, gloss)      # frame spars, painted radiator wings, bent along a crease
        if near: g.box((.292, .40, .007), T((0, -.01, .375)), 'alu', (.20, .20, .20), 0)      # parting edge of the engine case
        g.box((.25, .035, .27), T((0, .365, .61)) @ Rot(-6, 'X'), 'plain', (.022, .022, .023), 0); g.box((.17, .24, .20), T((0, -.12, .64)), 'plain', BLACK, 0)      # radiator, air box
        slab(g, [(-.16, .45, .118), (-.16, .37, .118), (-.74, .280, .118), (-.775, .325, .118), (-.50, .405, .118)], .030, (.10, .10, .104)); near and g.tube([(-.13, yr, R), (.13, yr, R)], .016, q, 'plain', STEEL)
        for a, b in ((.440, .385), (.350, .238)) if near else (): slab(g, [(-.14, a, .138), (-.14, a - .018, .138), (yr, b - .018, .138), (yr, b, .138)], .014, (.12, .11, .10), sides=(-1,))      # chain
        g.tube([(0, -.25, .46), (0, -.33, .73)], .032, q, 'plain', (.34, .30, .05) if near else DARK); g.arc(yr, R, R + .022, 40, 118, .080, BLACK, 'plain', 6 if near else 3)
        k = Bag(); k.lathe([(0, 0), (.022, 0), (.050, .06), (.054, .30), (.046, .36), (.026, .36), (.026, .33), (0, .33)] if near else [(0, 0), (.050, .05), (.050, .36), (0, .36)], (0, 0, 0), alu, (.30, .30, .30), 12 if near else 6); g.put(k, T((.172, -.32, .275)) @ Rot(68, 'X')); g.tube([(.08, -.16, .205), (.172, -.34, .283)], .022, q, alu, (.42, .37, .31), caps=False)
        py, pz = B['plate']; g.box((.06, .016, .26), T((0, -.875, .69)) @ Rot(-32, 'X'), 'plain', BLACK, 0); g.quad([(-.105, py, pz - .05), (.105, py, pz - .05), (.105, py - .02, pz + .03), (-.105, py - .02, pz + .03)], (.75, .75, .72), 'numplate', both=True)
        foot = (-.235, -.03, .036) if lean else (-.16, -.03, .012); g.tube([(-.11, -.12, .30), foot], .012, 4, 'plain', DARK); near and g.box((.05, .07, .010), T(foot) @ Rot(lean, 'Y'), 'plain', DARK, 0)
        if near:
            for i in range(4): g.box((.262, .222, .007), tilt @ T((0, 0, -.072 + i * .040)), 'plain', (.15, .15, .155), 0)      # fins
            g.box((.25, .17, .055), tilt @ T((0, 0, .125)), 'alu', (.24, .24, .24), .014); slab(g, [(-.14, .44, .150), (-.17, .34, .150), (-.25, .35, .150), (-.25, .47, .150)], .008, (.40, .40, .39), 'alu')      # valve cover, heel plates
            c = Bag(); c.lathe([(.05, -.004), (.085, -.004), (.085, .004), (.05, .004)], (0, 0, 0), 'plain', (.16, .15, .14), 12); g.put(c, T((-.131, yr, R)) @ Rot(90, 'Y')); g.lathe([(.034, 0), (.032, .008), (0, .009)], (0, .19, 1.008), 'alu', (.45, .45, .45), 12)      # sprocket, filler cap
            for s in (-1, 1): f.box((.045, .055, .10), T((s * .078, -.128, .37)) @ Rot(22, 'X'), 'plain', (.06, .055, .05), 0); f.tube([(s * .16, by + .02, bz), (s * .12, by + .10, .90), (s * .125, -.17, .62), (s * .085, -.13, .41)], .005, 3, 'plain', BLACK, caps=False)
    ty, tz = B['tail']; g.box((.10, .035, .040), T((0, ty, tz)), gloss, (.42, .012, .010), .010 if near else 0)
    g.put(f, steered(steer, (.40, .98), (.80, 0)) @ T((0, yf, 0))); return g


def scooter_done(g, kind, topbox, lean, wear, seed, level):
    if topbox: g.loft([(-1.12, .93, 1.14, .15), (-1.08, .90, 1.20, .20), (-.80, .90, 1.23, .21), (-.72, .91, 1.18, .17)], (.022, .022, .024), 'plain', dict(near=14, mid=8, far=6)[level], .5)
    if lean: o = g; g = Bag(); g.put(o, Rot(-lean, 'Y'))
    return finish(g, f'scooter_{kind}', level, wear, seed)

@piece
def scooter(kind='maxi', colour=(.022, .022, .024), topbox=False, steer=18, lean=0, wear=.35, seed=0, level='near'):
    """Parked, no rider, front wheel turned by `steer` degrees. kind: 'maxi' (big step-through of photo 1025), 'classic' (small, round, steel) or 'moto' (naked motorbike). lean: degrees over on its side stand (moto: use 9)."""
    if kind == 'moto': return scooter_done(moto(colour, steer, lean, level), kind, topbox, lean, wear, seed, level)
    B = BIKES[kind]; g = Bag(); near, far = level == 'near', level == 'far'; n = dict(near=14, mid=8, far=6)[level]; R, w, yf, yr = B['R'], B['w'], B['front'], B['rear']
    role = dict(paint=('gloss' if near else 'plain', colour), black=('plain', (.028, .028, .029)), seat=('plain', (.020, .019, .018)), metal=('plain', (.15, .15, .15)))
    f = Bag()      # f: what turns with the bar, its y counted from the front axle
    head = Bag()      # lamp and its drum or head cover on the small ones: built on the body's measures, turns with the bar
    for i, (r, ax, p, rows) in enumerate(B['lofts']):
        if far and r == 'metal': continue
        if far: rows = [rows[0], rows[len(rows) // 2], rows[-2]] if len(rows) > 3 else rows[::2]
        mt, c = role[r]; o = head if kind != 'maxi' and i == len(B['lofts']) - 1 else g
        if ax == 'nose': nose(o, rows, c, mt)
        else: o.loft(rows, c, mt, n, p, ax, k=2 if near and p > .4 else 1)
    wheel(f, 0, R, R, w, level); wheel(g, yr, R, R, w * 1.05, level)
    by, bz, bx = B['bar']; by -= yf; top = (by + .06, bz - .06); q = dict(near=7, mid=4, far=3)[level]
    if not far:
        f.arc(0, R, R + (.012 if kind == 'maxi' else .025), 40, 150, w * .62, colour, 'gloss' if near else 'plain', 8 if near else 4); g.arc(yr, R, R + .03, 80, 175, w * .62, BLACK, 'plain', 6 if near else 3)
        for s in (-1, 1): f.tube([(s * (w * .5 + .025), 0, R), (s * (w * .5 + .025), top[0] * .55, R + .30)], .017, q, 'plain', DARK)
    handlebar(f, by, bz, bx, level)
    if far: f.tube([(0, by, bz), (0, 0, R)], .03, 3, 'plain', DARK)      # at 3-sided the fork carries bar and wheel
    ly, lz = B['lamp']; lens = ('gloss' if near else 'plain', (.62, .64, .62))
    if kind == 'maxi' and not far:
        rows = B['lofts'][1][3]; X = (.035, .105, .185); pale = ('gloss' if near else 'detail', (.62, .66, .70))
        for s in (-1, 1):
            x = [s * q for q in X][::s]; on_nose(g, rows, [s * q for q in (.022, .105, .20)][::s], (.700, .718, .758)[::s], (.762, .798, .834)[::s], .003, BLACK, 'detail'); on_nose(g, rows, x, (.715, .735, .775)[::s], (.743, .780, .815)[::s], .006, pale[1], pale[0])
            g.box((.008, .46, .022), T((s * .188, .21, .335)), 'plain', (.45, .45, .43), 0)      # pale strip along the foot board
        on_nose(g, rows, (-.10, 0, .10), (.44, .42, .44), (.55, .57, .55), .004, (.006, .006, .007), 'detail')
    elif not far: head.loft([(ly - .03, lz - .075, lz + .075, .075), (ly + .012, lz - .068, lz + .068, .068), (ly + .035, lz - .03, lz + .03, .03)], lens[1], lens[0], 12 if near else 6, 1.)
    if head.k: f.put(head, T((0, -yf, 0)))
    g.put(f, steered(steer, (B['bar'][0], B['bar'][1]), (yf + .04, 0)) @ T((0, yf, 0)))
    if B['screen'] and not far:
        y0, z0, hh = B['screen']; m = 6 if near else 2; X = np.linspace(-1, 1, m + 1); P = [(x_ * (.19 - .05 * t), y0 - .10 * t - .10 * x_ * x_, z0 - .09 + hh * t - (.05 * x_ * x_ if t else 0)) for t in (0, 1) for x_ in X]; N = [(x_, 1.4, .4) for t in (0, 1) for x_ in X]
        g.add(P, N, [(0, 0)] * len(P), (.10, .11, .12), [[i, i + 1, m + 2 + i, m + 1 + i] for i in range(m)], 'screen_glass' if near else 'plain'); g.add(P, -np.array(N), [(0, 0)] * len(P), (.10, .11, .12), [[i, i + 1, m + 2 + i, m + 1 + i] for i in range(m)], 'screen_glass' if near else 'plain')
    ty, tz = B['tail']; g.box((.16, .035, .055), T((0, ty, tz)), 'gloss' if near else 'plain', (.42, .012, .010), .010 if near else 0)
    if not far:
        py, pz = B['plate']; g.quad([(-.105, py, pz - .05), (.105, py, pz - .05), (.105, py - .02, pz + .03), (-.105, py - .02, pz + .03)], (.75, .75, .72), 'numplate', both=True); g.tube([(0, py + .01, pz + .01), (0, yr + .02, R + .30)], .022, 4, 'plain', BLACK)
        e = Bag(); e.lathe([(0, 0), (.035, 0), (.058, .06), (.060, .40), (.040, .47), (0, .47)], (0, 0, 0), 'alu' if near else 'plain', (.10, .10, .10), 10 if near else 6); g.put(e, T((w * .5 + .085, yr + .28, R * .85 + .02)) @ Rot(98, 'X'))      # silencer
        g.box((.10, .50, .16), T((-w * .5 - .035, yr + .20, R + .02)), 'plain', (.06, .06, .062), .02 if near else 0)      # engine and belt case
        g.tube([(-.12, -.08, .30), (-.17 if lean else -.13, -.13, .035 if lean else .012)], .012, 4, 'plain', DARK)
        if not lean: g.tube([(.12, -.08, .30), (.13, -.13, .012)], .012, 4, 'plain', DARK)
        if kind == 'maxi' and near:      # seam between body and floor, foot boards, the grab rail
            for s in (-1, 1): g.box((.05, .40, .012), T((s * .185, .20, .385)), 'plain', BLACK, .004); g.tube(bend([(s * .12, -.52, .83), (s * .165, -.66, .87), (s * .12, -.90, .88), (0, -.94, .88)], 20), .011, 5, 'plain', DARK)
    return scooter_done(g, kind, topbox, lean, wear, seed, level)

PAINTS = [(.020, .020, .022), (.020, .020, .022), (.10, .105, .11), (.50, .50, .48), (.020, .020, .022), (.24, .015, .012), (.020, .045, .12)]
def bike_row(n=6, gap=.80, turn=0, seed=0, level='near'):
    """A row along x, centred, fronts towards +Y turned by `turn` degrees: [(mesh, (x, y, degrees)), ...]. At most five different meshes, whatever the length; no motorbikes."""
    r = random.Random(seed + 77); out = []; v = None
    for i in range(n):
        u = r.choice((0, 0, 1, 2, 3, 4)); v = 0 if u == v else u      # five maxis to one small one, only the black maxi twice running
        kind, c, box_, st = (('maxi', 0, False, 18), ('maxi', 2, False, -14), ('maxi', 0, True, 24), ('classic', 5, False, 20), ('maxi', 3, False, -20))[v]
        out.append((scooter(kind, PAINTS[c], topbox=box_, steer=st, level=level), ((i - (n - 1) / 2) * gap + r.uniform(-.05, .05), r.uniform(-.10, .10), turn + r.uniform(-5, 5))))
    return out

@piece
def bicycle(colour=(.03, .10, .16), stand=True, lean=4, steer=14, wear=.5, seed=0, level='near'):
    """City bicycle locked with a chain. stand: with its steel hoop at x = -0.17; stand=False: the chain reaches round your own post at (-0.17, 0.25)."""
    g, b, f = Bag(), Bag(), Bag(); near, far = level == 'near', level == 'far'; q = dict(near=6, mid=4, far=3)[level]; R = .335; yr, yf = -.50, .55; bb, seat, head, low = (0, -.06, .28), (0, -.20, .80), (0, .36, .84), (0, .41, .68); mt = 'gloss' if near else 'plain'
    def ring(o, y):
        a = np.linspace(0, math.tau, dict(near=25, mid=13, far=13)[level]); C = np.stack([0 * a, y + R * np.cos(a), R + .017 + R * np.sin(a)], 1); o.tube(C, .017, 5 if near else 3, 'plain', BLACK, caps=False)
        if near: o.tube(C * (1, 0, 0) + np.stack([0 * a, y + (R - .022) * np.cos(a), R + .017 + (R - .022) * np.sin(a)], 1), .010, 4, 'alu', (.6, .6, .6), caps=False)
        if not far: o.quad([(0, y - R, .017), (0, y + R, .017), (0, y + R, 2 * R + .017), (0, y - R, 2 * R + .017)], (.55, .55, .55), 'spokes', 'detail_cut'); o.tube([(-.045, y, R + .017), (.045, y, R + .017)], .016, q, 'plain', STEEL)
    ring(b, yr); ring(f, 0); hub = (0, yr, R + .017); up = lambda p: (p[0], p[1] - yf, p[2])
    for p0, p1, r in ((seat, bb, .016), (bb, low, .019), (seat, head, .015), (low, head, .021)): b.tube([p0, p1], r, q, mt, colour, caps=near)
    for s in (-1, 1) if not far else (0,): b.tube([(s * .02, *bb[1:]), (s * .05, *hub[1:])], .010, q, mt, colour, caps=False); b.tube([(s * .02, *seat[1:]), (s * .05, *hub[1:])], .009, q, mt, colour, caps=False); f.tube([(s * .045, 0, R + .017), (s * .045, -.09, .66), (s * .02, *up(low)[1:])], .011, q, mt, colour, caps=False)
    st = up(head); bars = [(-.29, st[1] - .16, 1.02), (-.16, st[1] - .02, 1.03), (0, st[1] + .03, .98), (.16, st[1] - .02, 1.03), (.29, st[1] - .16, 1.02)]; f.tube([st, bars[2]], .013, q, 'plain', STEEL); f.tube(bend(bars, 18) if near else bars if not far else bars[::2], .012, q, 'plain', STEEL)
    b.tube([seat, (0, -.23, .91)], .013, q, 'plain', STEEL); b.loft([(-.36, .90, .97, .07), (-.27, .90, .965, .075), (-.14, .92, .955, .025), (-.08, .92, .95, .015)], (.03, .022, .016), 'plain', 10 if near else 5, .8, k=2 if near else 1)
    if not far:
        c = Bag(); c.lathe([(0, 0), (.085, 0), (.085, .006), (0, .006)], (0, 0, 0), 'plain', STEEL, 16 if near else 8); b.put(c, T((.045, *bb[1:])) @ Rot(90, 'Y'))
        for s in (-1, 1): e = (s * .075, bb[1] + s * .10, bb[2] - s * .13); b.tube([(s * .05, *bb[1:]), e], .009, 4, 'plain', STEEL); b.box((.085, .07, .022), T((e[0] + s * .045, e[1], e[2])), 'plain', BLACK, 0)
        for s in (-1, 1): f.tube([(s * .20, st[1] - .06, 1.028), (s * .295, st[1] - .163, 1.02)], .017, q, 'plain', BLACK)
        [b.tube([(.045, bb[1], bb[2] + d), (.045, yr, R + .017 + d * .5)], .004, 3, 'plain', BLACK, caps=False) for d in (.08, -.08)]
        b.arc(yr, R + .017, R + .03, 60, 190, .022, colour, mt, 8 if near else 4); f.arc(0, R + .017, R + .03, 65, 200, .022, colour, mt, 8 if near else 4)
        b.box((.05, .02, .035), T((0, -.885, .50)), 'plain', (.40, .012, .010), 0); a = np.linspace(0, math.tau, 15 if near else 8)
    b.put(f, steered(steer, head[1:], low[1:]) @ T((0, yf, 0))); g.put(b, Rot(-lean, 'Y'))
    if not far: g.tube(np.stack([-.085 + .125 * np.cos(a), .25 + .06 * np.sin(a), .55 + .035 * np.cos(a * 2)], 1), .011, 4 if near else 3, 'plain', (.05, .04, .10), caps=False); g.box((.05, .035, .07), T((-.085, .30, .50)), 'plain', (.45, .33, .12), .006 if near else 0)
    if stand: P = [(-.17, -.25, 0), (-.17, -.25, .62), (-.17, -.12, .76), (-.17, .12, .76), (-.17, .25, .62), (-.17, .25, 0)]; g.tube(bend(P, 14) if near else P, .024, 8 if near else 4 if not far else 3, 'alu' if near else 'plain', (.62, .62, .61), caps=False)
    return finish(g, 'bicycle', level, wear, seed)

# ---------------------------------------------------------------- deliveries
FRUIT = dict(orange=(.62, .22, .02), lemon=(.62, .48, .05), tomato=(.45, .03, .015), potato=(.33, .22, .11))
def _crate(g, M, kind, colour, fill, level, r):
    w, d, h = (.60, .40, .24) if kind == 'plastic' else (.50, .32, .26); b = Bag(); far = level == 'far'; near = level == 'near'
    if far: b.box((w, d, h), T((0, 0, h / 2)), 'plain', np.array(colour) * .8, 0)
    elif kind == 'plastic':
        for x0, y0, x1, y1 in ((-1, 1, 1, 1), (1, -1, -1, -1), (1, 1, 1, -1), (-1, -1, -1, 1)): b.quad([(x0 * w / 2, y0 * d / 2, 0), (x1 * w / 2, y1 * d / 2, 0), (x1 * w / 2, y1 * d / 2, h), (x0 * w / 2, y0 * d / 2, h)], colour, 'lattice', 'detail_cut')
        b.box((w - .01, d - .01, .012), T((0, 0, .010)), 'plain', np.array(colour) * .7, 0)
        if near: [b.box(s_, T(t_), 'plain', colour, .004) for s_, t_ in (((w + .014, .016, .022), (0, d / 2, h - .011)), ((w + .014, .016, .022), (0, -d / 2, h - .011)), ((.016, d, .022), (w / 2, 0, h - .011)), ((.016, d, .022), (-w / 2, 0, h - .011)))]
    else:
        b.box((w - .02, d - .02, .010), T((0, 0, .012)), 'plain', np.array(colour) * .7, 0)
        for z in (.045, .125, .205) if near else (h / 2,):
            t = .065 if near else h - .02
            for s in (-1, 1): k = r.uniform(.82, 1.1); b.box((w, .010, t), T((0, s * d / 2, z)), 'plain', np.array(colour) * k, 0); b.box((.012, d - .012, t), T((s * w / 2, 0, z)), 'plain', np.array(colour) * r.uniform(.8, 1.1), 0)
        if near: [b.box((.028, .028, h), T((x * (w / 2 - .02), y * (d / 2 - .02), h / 2)), 'plain', np.array(colour) * .85, 0) for x in (-1, 1) for y in (-1, 1)]
    if fill == 'greens':
        if not far: b.box((w - .03, d - .03, h - .05), T((0, 0, (h - .05) / 2 + .015)), 'plain', (.025, .055, .012), 0)      # no empty box under the leaves
        for i in range(8 if near else 4 if not far else 1): x, y, s = (r.uniform(-.16, .16), r.uniform(-.08, .08), .17) if not far else (0, 0, .22); z = h - .02 + r.uniform(0, .05); b.quad([(x - s, y - s * .8, z - .02), (x + s, y - s * .8, z + r.uniform(-.03, .04)), (x + s, y + s * .8, z + r.uniform(-.03, .04)), (x - s, y + s * .8, z)], (.8, .95, .6), 'leaves', 'detail_cut')
    elif fill:
        c = np.array(FRUIT[fill]); b.box((w - .03, d - .03, .02), T((0, 0, h - .055)), 'plain', c * .35, 0) if not far else b.box((w - .06, d - .06, .02), T((0, 0, h + .01)), 'plain', c, 0); nx, ny = (6, 4) if near else (3, 2); s = min(w / nx, d / ny) * .47
        for i in range(nx * ny if not far else 0):
            x, y = ((i % nx + .5) / nx - .5) * (w - .05), ((i // nx + .5) / ny - .5) * (d - .05); e = s * r.uniform(.88, 1.08); turn = Matrix()
            if fill == 'potato': k = min(s, .045); x += (i // nx % 2 - .5) * k + r.uniform(-.5, .5) * k; y += r.uniform(-.5, .5) * k; turn = Rot(r.uniform(-35, 35), 'Z') @ Matrix.Diagonal((1.3 if near else 1.05, .9, .85, 1))
            q = Bag(); q.lathe([(0, -e * .2), (e, 0), (e * .72, e * .7), (0, e)] if near else [(e, -.02), (e * .6, e * .7), (0, e * .8)], (0, 0, 0), 'plain', c * r.uniform(.8, 1.1), 7 if near else 5); b.put(q, T((x, y, h - .05 + r.uniform(0, .025))) @ turn)
    g.put(b, M)
def _sack(g, M, colour, height, level, r):
    """Filled sack with a tied neck"""
    b = Bag(); n = dict(near=14, mid=8, far=5)[level]; H = height; R = H * .30; rows = [(0, .80), (.06, 1.), (.30, 1.06), (.58, 1.0), (.76, .72), (.83, .26), (.88, .24), (1., .52)]; rows = rows if level == 'near' else rows[::2] + rows[-1:] if level == 'mid' else [rows[0], rows[2], rows[4], rows[-1]]; a = np.arange(n + 1) * math.tau / n; p = r.uniform(0, 6); u0, v0, u1, v1 = CELL['burlap']
    rad = lambda t, q: 1 + .07 * np.sin(3 * a + p + 2 * t) * (level != 'far') + (.10 if .7 < t else .02) * np.sin(7 * a + p) * (level == 'near'); V = np.array([[(R * q * k * math.cos(w), R * q * k * .84 * math.sin(w), H * t) for w, k in zip(a, rad(t, q))] for t, q in rows]); V[:, -1] = V[:, 0]
    side, fall = r.uniform(0, 6), r.uniform(0, 6); lean = math.tan(math.radians(r.uniform(10, 40))); off = lambda t: np.array((math.cos(fall), math.sin(fall), 0)) * max(0, t - .70) * H * lean * 1.4      # one flat side, the neck flopped over
    V[..., :2] *= (1 - .20 * np.maximum(0, np.cos(a - side)) ** 2)[None, :, None]; V = V + np.array([off(t) for t, _ in rows])[:, None]; V[:, :, 2] -= np.array([np.linalg.norm(off(t)) * .35 for t, _ in rows])[:, None]
    N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]; uv = [[(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * t) for i in range(n + 1)] for t, _ in rows]; w = n + 1
    b.add(V, N, uv, colour, [[j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i] for j in range(len(rows) - 1) for i in range(n)], 'detail'); b.add(V[-1, :-1] - [0, 0, .02 * H], [(0, 0, 1)] * n, [(u0, v0)] * n, np.array(colour) * .35, [list(range(n))], 'detail')
    if level == 'near': b.lathe([(R * .27, H * .83), (R * .31, H * .845), (R * .27, H * .86)], tuple(off(.845) - [0, 0, np.linalg.norm(off(.845)) * .35]), 'plain', (.10, .08, .05), 8)
    g.put(b, M)
JUTE, PALE_SACK = (.34, .24, .13), (.60, .56, .47)

@piece
def crate(kind='plastic', colour=(.03, .10, .30), fill=None, wear=.5, seed=0, level='near'):
    """kind 'plastic' (0.60 x 0.40 x 0.24, lattice walls) or 'wood' (0.50 x 0.32 x 0.26, slats). fill: None, 'greens', 'orange', 'lemon', 'tomato', 'potato'."""
    g = Bag(); _crate(g, Matrix(), kind, (.42, .29, .16) if kind == 'wood' and colour == (.03, .10, .30) else colour, fill, level, random.Random(seed)); return finish(g, f'crate_{kind}', level, wear, seed)
@piece
def sack(height=.62, colour=JUTE, wear=.4, seed=0, level='near'):
    g = Bag(); _sack(g, Matrix(), colour, height, level, random.Random(seed)); return finish(g, 'sack', level, wear, seed)
@piece
def delivery(variant=0, wear=.5, seed=0, level='near'):
    """What stands at a shop door in the morning, as one mesh, back against a wall at y = 0: 0 stacked plastic crates and a sack, 1 vegetable crates, 2 sacks, 3 empty wooden crates."""
    g = Bag(); r = random.Random(seed + variant * 13); j = lambda x, y, z, t=0: T((x, y, z)) @ Rot(t + r.uniform(-4, 4), 'Z'); B, G_, K, W = (.03, .10, .30), (.03, .16, .07), (.035, .035, .036), (.42, .29, .16); C = lambda M, *a: _crate(g, M, *a, level, r); S = lambda M, *a: _sack(g, M, *a, level, random.Random(f'{seed} {variant} {M.translation.x:.2f}'))      # own dice: the same neck at every level
    if variant == 0: [C(j(-.35, .23, z * .243), 'plastic', c, f) for z, c, f in ((0, B, None), (1, B, None), (2, K, 'orange'))]; C(j(.33, .24, 0), 'plastic', G_, 'greens'); S(j(.80, .23, 0), PALE_SACK, .60)
    elif variant == 1: C(j(-.62, .25, 0), 'wood', W, 'tomato'); C(j(-.05, .24, 0), 'plastic', G_, None); C(j(-.05, .24, .243, 3), 'plastic', G_, 'greens'); C(j(.55, .25, 0), 'wood', W, 'lemon'); C(j(.52, .68, 0, 14), 'plastic', K, 'potato')
    elif variant == 2: S(j(-.42, .22, 0), JUTE, .66); S(j(0, .24, 0, 40), JUTE, .60); S(j(.42, .21, 0, 80), PALE_SACK, .64); S(j(.18, .62, 0, 120), JUTE, .52)
    else: [C(j(-.26, .20, z * .262, z * 5), 'wood', W, None) for z in range(3)]; C(j(.34, .20, 0), 'wood', W, None); C(T((.36, .22, .262 + .16)) @ Rot(8, 'Z') @ Rot(90, 'X') @ T((0, 0, -.13)), 'wood', W, None)
    return finish(g, f'delivery_{variant}', level, wear, seed)

# ---------------------------------------------------------------- on the wall
@piece
def awning(width=3., out=.60, drop=.24, colour=(.030, .12, .06), wear=.4, seed=0, level='near'):
    """Folding-arm shop awning, half rolled (out=0.60; 1.3 is fully out, 0.25 nearly shut). Origin: middle of its box, on the wall. Near is parts/buildings `elements.awning`."""
    g = Bag(); c = np.array(colour)
    if level == 'near': k = _kit(); m = k[0].Mesh(); k[1].awning(m, -width / 2, width / 2, 0, out, drop, val=.20); _from_kit(g, m, dict(cloth=('cloth', c), grey=('plain', (.42, .42, .40))))
    else:
        n = 6 if level == 'mid' else 1; X = np.linspace(-width / 2, width / 2, n + 1); L = [(.12, 0, 1), (out, -drop, 1), (out + .004, -drop - .20, .92)]; V = [[(x, y, z - (.03 * (i % 2) if q < 1 and n > 1 else 0)) for i, x in enumerate(X)] for y, z, q in L]
        for (a, b), e in zip(zip(V, V[1:]), ((0, drop, out - .12), (0, 1, 0))):
            for s in (1, -1): g.add(np.array(a + b) - np.array(e) * .004 * (s < 0), [np.array(e) * s] * (2 * n + 2), [(x, 0) for x in X] + [(x, .4) for x in X], c * (1 if s > 0 else .55), [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'plain')
        g.box((width + .06, .14, .16), T((0, .07, .02)), 'plain', (.42, .42, .40), 0)
        if n > 1: [g.tube([(s * (width / 2 - .3), .1, -.1), (s * (width / 2 - .3), out - .03, -drop - .03)], .02, 3, 'plain', (.42, .42, .40), caps=False) for s in (-1, 1)]
    return finish(g, 'awning', level, wear, seed, wall=True)

@piece
def air_conditioner(width=.80, height=.56, fan=True, colour=(.76, .75, .72), wear=.5, seed=0, level='near'):
    """Outdoor unit on two brackets, 0.42 deep in all. Origin: middle of its foot, on the wall. Near is parts/east `east_parts.aircon`."""
    g = Bag(); c = np.array(colour); w, h, o, d = width, height, .13, .29
    if level == 'near': _from_kit(g, _kit()[2].aircon(w, h, d, fan, tuple(colour), o), dict(matte=('plain', 1.), iron=('plain', STEEL), rubber=('plain', BLACK)))
    else:
        g.box((w, d, h), T((0, o + d / 2, h / 2)), 'plain', c, 0); R = min(.42 * h, .24); m = 10 if level == 'mid' else 6; a = np.arange(m) * math.tau / m
        g.add([(.13 * w + R * math.cos(q), o + d + .012, h / 2 + R * math.sin(q)) for q in a], [(0, 1, 0)] * m, [(.2, .2)] * m, (.05, .05, .05), [list(range(m))], 'plain')
        if level == 'mid': [g.box((.03, o + d, .045), T((s * .34 * w, (o + d) / 2, -.0225)), 'plain', STEEL, 0) for s in (-1, 1)]; g.tube([(-w / 2, o + .1, .12), (-w / 2 - .08, .06, -.10), (-w / 2 - .03, .02, -.42)], .02, 3, 'plain', c * .7, caps=False)
    return finish(g, 'air_conditioner', level, wear, seed, wall=True)

@piece
def cable_bundle(length=4., cables=4, sag=.05, wear=.3, seed=0, level='near'):
    """Loose bundle of black and grey cables held by clips every metre or so. Origin: middle, on the wall; put them end to end."""
    g = Bag(); r = random.Random(seed + 5); far = level == 'far'; m = 5 if level == 'near' else 2; C = [BLACK, BLACK, DARK, (.11, .11, .105)]
    if far: g.box((length, .03, .035), T((0, .017, -sag * .5)), 'plain', DARK, 0); return finish(g, 'cable_bundle', level, wear, seed, wall=True)
    steps = [r.uniform(.6, 1.8) for _ in range(max(1, round(length / 1.15)))]; X = -length / 2 + np.r_[0, np.cumsum(steps)] * length / sum(steps); spans = len(steps); tight = [r.random() < .35 for _ in steps]
    for i in range(cables if level == 'near' else min(2, cables)):
        P = []; dz, dy, s = r.uniform(-.02, .02), .012 + .016 * (i % 3), [r.uniform(.05, .25) * sag if q else r.uniform(.5, 2.0) * sag for q in tight]; thick = .012 if i == 0 else r.uniform(.006, .009)
        for j in range(spans):
            for k in range(m): t = k / m; P.append((X[j] + t * (X[j + 1] - X[j]), dy, dz - s[j] * 4 * t * (1 - t)))
        P.append((length / 2, dy, dz)); g.tube(P, thick if level == 'near' else .013, 3, 'plain', C[i % 4], caps=False)
    [g.box((.022, .052, .062), T((X[j] + .02, .026, 0)), 'plain', STEEL, 0) for j in range(spans)] if level == 'near' else None
    return finish(g, 'cable_bundle', level, wear, seed, wall=True)
@piece
def junction_box(width=.30, height=.40, depth=.13, colour=(.42, .43, .41), pipes=3, wear=.5, seed=0, level='near', drop=None):
    """Grey electricity or telephone box, conduits leaving below. Origin: its centre, on the wall.
    drop: metres the conduits run down from the box (to the pavement), negative: up from it (to the cables). None: they turn into the wall at once."""
    g = Bag(); w, h, d = width, height, depth; c = np.array(colour); g.box((w, d, h), T((0, d / 2, 0)), 'plain', c, .008 if level == 'near' else 0)
    if level != 'far':
        g.box((w - .05, .008, h - .05), T((0, d + .003, 0)), 'plain', c * .93, .002 if level == 'near' else 0)
        sg = -1 if (drop or 0) < 0 else 1; run = .03 if drop is None else abs(drop); z0 = -sg * h / 2
        for i in range(pipes): x = (i - (pipes - 1) / 2) * w / (pipes + .5); g.tube([(x, .016, z0), (x, .016, z0 - sg * run), (x, .012, z0 - sg * (run + .018)), (x, -.004, z0 - sg * (run + .025))], .012, 6 if level == 'near' else 3, 'plain', c * (.55 if i % 2 else .9), caps=False)
        for k in range(int(run)): g.box((pipes * w / (pipes + .5), .006, .022), T((0, .030, z0 - sg * (k + .6))), 'plain', STEEL, 0)
    if level == 'near': g.box((.022, .012, .045), T((-w / 2 + .055, d + .011, 0)), 'plain', BLACK, .003); [g.box((.012, .012, .05), T((w / 2 - .02, d + .004, z)), 'plain', c * .6, 0) for z in (-h * .3, h * .3)]; g.quad([(.06, d + .0082, h * .16), (-.06, d + .0082, h * .16), (-.06, d + .0082, h * .30), (.06, d + .0082, h * .30)], (.55, .42, .04), 'plain')
    return finish(g, 'junction_box', level, wear, seed, wall=True)

WASH = [(.62, .62, .60), (.10, .17, .34), (.62, .60, .55), (.42, .07, .06), (.30, .42, .50), (.05, .055, .08), (.55, .42, .16), (.60, .60, .58)]
@piece
def laundry(width=1.6, out=.38, seed=0, wear=0, level='near'):
    """Washing on two lines between two rods under a window; hangs 0.9 m down. Origin: middle between the rods, on the wall."""
    g = Bag(); r = random.Random(seed + 31); near, far = level == 'near', level == 'far'; W = width / 2; q = np.random.default_rng(seed + 31)
    if not far:
        for s in (-1, 1): g.tube([(s * W, 0, -.03), (s * W, out + .03, 0)], .010, 5 if near else 3, 'plain', STEEL)
        for y in (out * .55, out): g.tube([(x * W, y, -.015 * (1 - x * x)) for x in ((-1, -.5, 0, .5, 1) if near else (-1, 1))], .003, 3, 'plain', (.45, .45, .43), caps=False)
    x = -W + .05; i = seed
    quad = lambda to, ti, bo, bi: lambda U, V: tuple((1 - V) * ((1 - U) * to[k] + U * ti[k]) + V * ((1 - U) * bo[k] + U * bi[k]) for k in (0, 1))
    while x < W - .16:
        kind = ('towel', 'shirt', 'trousers', 'small', 'sheet')[i % 5]; w, h = dict(towel=(.42, .60), shirt=(.56, .62), sheet=(.74, .84), trousers=(.40, .88), small=(.20, .26))[kind]; w = min(w, W - .04 - x); h *= r.uniform(.85, 1.08); c = np.array(r.choice(WASH)); y = out if i % 3 else out * .55; ph = r.uniform(0, 6); i += 1
        # strips: (place(U, V) -> (x / width, z / height), share of the width, strips of the mesh at mid, shade); z = 0 is the line
        pegs = ((.12, 0), (.88, 0))
        if far: strips = [(quad((.04, 0), (.96, 0), (.04, -1), (.96, -1)), .92, 1, 1)]
        elif kind == 'shirt':
            top = lambda U: -.07 * (2 * U - 1) ** 2 - .11 * np.maximum(0, 1 - np.abs(U - .5) / .2); pegs = ((.25, -.07), (.75, -.07))
            strips = [(lambda U, V, top=top: (.22 + .56 * U + .04 * (U - .5) * V, top(U) * (1 - V) - V), .56, 4, 1),
                      (quad((.00, -.36), (.22, -.07), (.10, -.45), (.22, -.32)), .2, 1, .93), (quad((.78, -.07), (1.00, -.36), (.78, -.32), (.90, -.45)), .2, 1, .93)]
        elif kind == 'trousers':
            pegs = ((.14, 0), (.86, 0))
            strips = [(quad((.10, 0), (.90, 0), (.09, -.07), (.91, -.07)), .8, 1, .72), (quad((.09, -.07), (.91, -.07), (.07, -.32), (.93, -.32)), .84, 2, 1),
                      (quad((.07, -.32), (.50, -.32), (.12, -1), (.34, -1)), .42, 1, 1), (quad((.50, -.32), (.93, -.32), (.66, -1), (.88, -1)), .42, 1, 1)]
        else: strips = [(lambda U, V: (U + .05 * V * (.5 - U), -.035 * np.sin(math.pi * np.clip((U - .12) / .76, 0, 1)) * (1 - V) - V), 1., 2, 1)]
        for place, share, mid, shade in strips:
            nu = max(3, round(share * w / .05)) if near else mid if not far else 1
            tall = abs(place(.5, 1)[1] - place(.5, 0)[1]); nv = max(2, round(tall * h / .12)) if near else 1
            U, V_ = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); X, Z = place(U, V_); X, Z = np.broadcast_arrays(X, Z); D = np.clip(-Z, 0, 1); depth = y + 0 * X
            if near:      # folds fanning out from each peg, deeper as the cloth hangs
                for px, pz in pegs:
                    ax, az = (X - px) * w, (pz - Z) * h; depth = depth + .032 * np.sin(9 * np.arctan2(ax, az + .03) + ph) * np.clip(np.hypot(ax, az) / .22, 0, 1) * np.exp(-np.abs(ax) / .22)
                depth = depth + .016 * D * np.sin(X * w * 25 + ph + 2 * D) + .025 * D * math.sin(ph)
            else: depth = depth + .025 * D * math.sin(ph)
            P = np.stack([x + w * X, depth, -.004 + h * Z], -1); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N *= np.where(N[..., 1:2] < 0, -1, 1); m = nu + 1; F = [[a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b] for a in range(nv) for b in range(nu)]
            uv = .27 + .2 * np.stack([X * w, -Z * h], -1) if near else np.full((*X.shape, 2), .1)
            # .27 to .46: inside one square of the tablecloth picture, clear of its ironed folds
            for s in (1, -1): g.add(P - N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9) * .0015 * (s < 0), N * s, uv, c * shade * (1 if s > 0 else .85), F, 'cloth' if near and c.max() < .5 else 'plain')      # white: the tablecloth picture's creases and crumbs look like dirt
        if near: [g.box((.012, .016, .05), T((x + w * px, y, .004 + h * pz)), 'plain', r.choice(((.45, .30, .14), (.05, .20, .45), (.45, .06, .05))), 0) for px, pz in pegs]
        x += w + r.uniform(.02, .08)
    return finish(g, 'laundry', level, wear, seed, wall=True)

@piece
def flower_pot(kind='pot', flowers=(.62, .02, .03), size=1., wear=.5, seed=0, level='near'):
    """kind 'pot' (terracotta, 0.26 high) or 'box' (trough 0.80 long). The trough has no holder: put it on a sill, a rail or the ground, never on a bare wall. flowers: colour, or None for leaves only. Origin at its foot (GROUND)."""
    g = Bag(); r = random.Random(seed + 9); near, far = level == 'near', level == 'far'; box_ = kind == 'box'; H, L = (.18, .40) if box_ else (.26, .0)
    if box_:
        g.box((.80, .19, H), T((0, 0, H / 2)), 'plain', (.33, .13, .065), .008 if near else 0)
        if near: g.box((.82, .21, .03), T((0, 0, H - .012)), 'plain', (.37, .15, .075), .005)
    else: g.lathe([(0, .0), (.095, 0), (.125, .20), (.145, .20), (.150, .26), (.128, .26), (.120, .235), (0, .235)] if near else [(.095, 0), (.145, .26), (0, .24)], (0, 0, 0), 'plain', TERRA, 14 if near else 8 if not far else 5)
    n = (18 if box_ else 9) if near else (6 if box_ else 4) if not far else (2 if box_ else 1)
    def card(x, y, z, s, turn, tilt, col, cell): M = T((x, y, z)) @ Rot(turn, 'Z') @ Rot(tilt, 'X'); g.quad([tuple(M @ Vector(p)) for p in ((-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s))], col, cell, 'detail_cut')
    if far: [card(0, .02 * i, H + .12, .20 if not box_ else .30, 90 * i * (not box_), 0, (.75, .85, .6), 'leaves') for i in range(2)]; flowers and card(0, .03, H + .20, .17 if not box_ else .28, 0, -20, flowers, 'flowers')
    else:
        for i in range(n): x = (i + .5) / n * 2 * L - L if box_ else r.uniform(-.06, .06); y = r.uniform(-.05, .06); k = r.uniform(.6, 1.05); card(x, y, H + r.uniform(.05, .15), r.uniform(.13, .17) * (1 if near else 1.35), r.uniform(0, 360) if not box_ else r.uniform(-60, 60), r.uniform(-55, 25), (k, k * 1.05, k * .8), 'leaves')
        for i in range(n * 2 // 3 if flowers else 0): x = r.uniform(-L, L) if box_ else r.uniform(-.09, .09); k = r.uniform(.75, 1.15); card(x, r.uniform(-.02, .10), H + r.uniform(.17, .27), r.uniform(.09, .12) * (1 if near else 1.4), r.uniform(-50, 50), r.uniform(-60, 0), np.minimum(np.array(flowers) * k, 1), 'flowers')
    if size != 1: g.v = [v * size for v in g.v]
    return finish(g, f'flower_{kind}', level, wear, seed)

# ---------------------------------------------------------------- at the door
W3 = lambda u, v, o: (-u, o, v)      # on the wall: u to the reader's right, v up, o out
@piece
def doorbells(buttons=6, columns=2, brass=True, speaker=True, wear=.4, seed=0, level='near'):
    """Bell plate with name labels and speaker holes, about 0.20 x 0.30. Origin: its centre, on the wall."""
    g = Bag(); rows = math.ceil(buttons / columns); w, h = .02 + .085 * columns, .03 + .040 * rows + .085 * speaker; col = (.50, .36, .13) if brass else (.52, .52, .51); mt = 'alu' if level == 'near' else 'plain'; g.box((w, .012, h), T((0, .006, 0)), mt, col, .003 if level == 'near' else 0)
    if level == 'far': return finish(g, 'doorbells', level, wear, seed, wall=True)
    for i in range(buttons):
        u, v = -w / 2 + .012 + .085 * (i % columns), -h / 2 + .035 + .040 * (i // columns); a, _, b, _ = CELL['label']; _, c, _, d = CELL['label']; k = (b - a) / 4; s = (i + seed) % 4; g.quad([W3(u, v - .012, .0128), W3(u + .050, v - .012, .0128), W3(u + .050, v + .012, .0128), W3(u, v + .012, .0128)], (.70, .68, .60), (a + k * s, c, a + k * (s + 1), d))
        if level == 'near': b_ = Bag(); b_.lathe([(.011, 0), (.011, .004), (.008, .008), (0, .009)], (0, 0, 0), 'plain', (.03, .03, .03), 8); g.put(b_, T(W3(u + .064, v, .012)) @ Rot(-90, 'X'))
    if speaker: v = h / 2 - .045; [g.box((.055, .002, .004), T((0, .0125, v + z)), 'plain', BLACK, 0) for z in ((-.018, -.009, 0, .009, .018) if level == 'near' else (0,))]
    return finish(g, 'doorbells', level, wear, seed, wall=True)
@piece
def letter_boxes(columns=3, rows=2, colour=(.34, .35, .34), wear=.4, seed=0, level='near'):
    """Block of steel letter boxes, each 0.24 x 0.30 x 0.10. Origin: its centre, on the wall."""
    g = Bag(); w, h, d = .24, .30, .10; c = np.array(colour); near = level == 'near'; g.box((columns * w + .02, d, rows * h + .02), T((0, d / 2, 0)), 'plain', c * (1 if level == 'far' else .55), .004 if near else 0); r = random.Random(seed)
    for i in range(columns * rows if level != 'far' else 0):
        u, v = (i % columns - (columns - 1) / 2) * w, (i // columns - (rows - 1) / 2) * h; k = r.uniform(.9, 1.08); Q = lambda a, b, a1, b1, o: [W3(u + a, v + b, o), W3(u + a1, v + b, o), W3(u + a1, v + b1, o), W3(u + a, v + b1, o)]
        g.box((w - .012, .010, h - .012), T(W3(u, v, d + .004)), 'plain', c * k, .003) if near else g.quad(Q(-.112, -.142, .112, .142, d + .008), c * k); g.quad(Q(-.085, .072, .085, .095, d + .0125), BLACK)
        if near: a, e, b, f = CELL['label']; g.quad(Q(-.045, .022, .045, .048, d + .0098), (.72, .70, .64), (a, e, a + (b - a) / 4, f)); g.box((.18, .012, .010), T(W3(u, v + .102, d + .012)), 'plain', c * k * .9, 0); g.box((.014, .004, .014), T(W3(u + .085, v - .03, d + .010)), 'plain', STEEL, 0)
    return finish(g, 'letter_boxes', level, wear, seed, wall=True)
@piece
def letter_slot(brass=True, wear=.4, seed=0, level='near'):
    """Letter flap for a house door, 0.28 x 0.08. Origin: its centre, on the door leaf."""
    g = Bag(); col = np.array((.50, .36, .13) if brass else (.52, .52, .51)); mt = 'alu' if level == 'near' else 'plain'; g.box((.28, .006, .080), T((0, .003, 0)), mt, col, .002 if level == 'near' else 0)
    if level != 'far': g.box((.22, .008, .042), T((0, .008, 0)), mt, col * .85, .003 if level == 'near' else 0)
    return finish(g, 'letter_slot', level, wear, seed, wall=True)
@piece
def name_plate(text='RUA DOS|SAPATEIROS', letter=.065, width=None, style='pale', wear=.3, seed=0, level='near'):
    """Street name plate, `|` starts a new line; also house numbers ('126', letter=.09). style 'pale' (white stone, black letters) or 'dark' (dark stone, cream letters). letter: height of a capital; a given width shrinks the text to fit. Origin: its centre, on the wall."""
    g = Bag(); rows = text.upper().split('|'); bad = {c for r in rows for c in r} - set(GLYPH) - {' '}; assert not bad, f'name_plate: no letter {bad} on the sheet, add it to CHARS in details_tex.py'
    dark = style == 'dark'; col = np.array((.62, .57, .45) if dark else (.66, .64, .59)); em = letter / .66; adv = lambda c: .28 if c == ' ' else GLYPH[c][0] + .03; W = [sum(map(adv, r)) for r in rows]
    if width: em = min(em, (width - .08) / max(W))
    w = width or max(W) * em + .10; rh = 1.2 * em; h = rh * len(rows) + .05; d = .022; dot = GLYPH['.']; blank = (dot[1][0] + .004, (dot[2][dark][0] + dot[2][dark][1]) / 2, dot[1][0] + .006, dot[2][dark][1] - .008); Q = lambda a, b, a1, b1, cell=blank: g.quad([W3(a, b, d), W3(a1, b, d), W3(a1, b1, d), W3(a, b1, d)], col, cell); side = col * (.11 if dark else .8)
    for a, b in (((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1))): p, q = (a[0] * w / 2, a[1] * h / 2), (b[0] * w / 2, b[1] * h / 2); g.quad([W3(*p, 0), W3(*q, 0), W3(*q, d), W3(*p, d)], side) if level != 'far' else None
    Q(-w / 2, -h / 2, w / 2, -h / 2 + .025); Q(-w / 2, h / 2 - .025, w / 2, h / 2)
    for i, (r, k) in enumerate(zip(rows, W)):      # the face is one row of quads beside each other, letters on some, so nothing lies on top of anything
        v = h / 2 - .025 - rh * (i + 1); u = -k * em / 2; Q(-w / 2, v, u, v + rh)
        for c in r:
            a = adv(c) * em
            if c == ' ': Q(u, v, u + a, v + rh)
            else: _, (u0, u1), V = GLYPH[c]; p = .015 / 1.2 * .06; Q(u, v, u + a, v + rh, (u0 - p, V[dark][0], u1 + p, V[dark][1]))
            u += a
        Q(u, v, w / 2, v + rh)
    if level == 'near' and w > .3:
        for a in (-1, 1):
            for b in (-1, 1): e = Bag(); e.lathe([(.010, 0), (.008, .005), (0, .007)], (0, 0, 0), 'plain', DARK, 6); g.put(e, T(W3(a * (w / 2 - .018), b * (h / 2 - .018), d)) @ Rot(-90, 'X'))
    return finish(g, 'name_plate', level, wear, seed, wall=True)

@piece
def drain_cover(kind='round', size=None, wear=.3, seed=0, level='near'):
    """Cast iron, no lettering. 'round' (0.62 across), 'square' (0.60) or 'grate' (0.32 x 0.60, long side along x). Stands 6 mm proud: lay it on the paving. Origin on the ground."""
    g = Bag(); s = size or dict(round=.62, square=.60, grate=.60)[kind]; w, d, h = s / 2, s / 2 * (.53 if kind == 'grate' else 1), .006 if level != 'far' else .010; c = np.array(IRON) * 2.2; u0, v0, u1, v1 = CELL['grate' if kind == 'grate' else 'cover_' + kind]
    if kind == 'round':
        n = dict(near=28, mid=12, far=6)[level]; a = np.arange(n) * math.tau / n; k = .98; g.add(np.stack([w * np.cos(a), w * np.sin(a), 0 * a + h], 1), [(0, 0, 1)] * n, np.stack([(u0 + u1) / 2 + (u1 - u0) / 2 * k * np.cos(a), (v0 + v1) / 2 + (v1 - v0) / 2 * k * np.sin(a)], 1), c, [list(range(n))], 'detail')
        if level == 'near': g.lathe([(w + .006, 0), (w, h)], (0, 0, 0), 'plain', IRON, n)
    else:
        g.quad([(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)], c, (u0, v0, u1, v1))
        if level == 'near': [g.quad([(*p, 0), (*q, 0), (*q, h), (*p, h)], IRON) for p, q in (((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d)))]
    return finish(g, f'drain_{kind}', level, wear, seed, settle=False)

# every piece once, for tests: name -> (call, 'wall' or 'ground')
SET = {'scooter maxi': (lambda **k: scooter('maxi', **k), 'ground'), 'scooter classic': (lambda **k: scooter('classic', PAINTS[5], **k), 'ground'), 'scooter moto': (lambda **k: scooter('moto', PAINTS[6], lean=9, **k), 'ground'), 'bicycle': (bicycle, 'ground'),
       'crate plastic': (crate, 'ground'), 'crate wood': (lambda **k: crate('wood', fill='orange', **k), 'ground'), 'sack': (sack, 'ground'), **{f'delivery {i}': (functools.partial(delivery, i), 'ground') for i in range(4)}, 'flower_pot': (flower_pot, 'ground'), 'flower_pot box': (lambda **k: flower_pot('box', **k), 'ground'),
       **{f'drain_cover {q}': (functools.partial(drain_cover, q), 'ground') for q in ('round', 'square', 'grate')}, 'awning': (awning, 'wall'), 'air_conditioner': (air_conditioner, 'wall'), 'cable_bundle': (cable_bundle, 'wall'), 'junction_box': (junction_box, 'wall'), 'laundry': (laundry, 'wall'),
       'doorbells': (doorbells, 'wall'), 'letter_boxes': (letter_boxes, 'wall'), 'letter_slot': (letter_slot, 'wall'), 'name_plate': (name_plate, 'wall'), 'name_plate dark': (lambda **k: name_plate('RUA ÁUREA', style='dark', **k), 'wall')}
