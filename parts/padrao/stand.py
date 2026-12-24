# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything that stands, close up: architecture with courses, stairs, portal, shields, armillary-sphere lamps on their benches, bollards and chains. No Blender.
uv run -q --with numpy --with scipy --with fast-simplification --with shapely --with matplotlib python parts/padrao/stand.py      -> cache/stand.npz: per piece corners (n, 3), triangles, corner UVs, corner tint, material; build.py makes the file for the browser from it.
Measured in photos 1, 19, 33 (solved cameras), forms from 5, 7, 59, 64, 86. Own frame (shape.py)."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import pathlib, sys
import numpy as np
from scipy.interpolate import Akima1DInterpolator
from scipy.spatial import ConvexHull
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(1, str(HERE.parent / 'king_jose'))
import model as M
from paint import noise, ss
from shape import *
COURSE = TOWER['course']; TILE = dict(clad=6 * COURSE, rough=2.4, step=1.6, steel=.5, bronze=.5, glass=1., black=1.)      # metres a picture covers; clad holds six courses
LAMPS = [(24.3, 4.0), (-24.3, 4.0)]; SPLIT = 1.4
PITCH = 2.85; POSTS = {'east': [(38.6, -11.5), (38.6, 6.3), (30.9, 90.5)], 'west': [(-34.2, -9.6), (-34.2, 13.6)]}      # lines of bollards; the west line goes on along the lane without chains (art.WEST)
OUT = []

def fine(p, step=.6):
    """The measured polyline as a smooth curve; ends and corners with more than 50 degrees stay sharp."""
    p = np.asarray(p, float); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); cut = [0, *(1 + np.nonzero((d[1:] * d[:-1]).sum(1) < .64)[0]), len(p) - 1]; out = []
    for a, b in zip(cut[:-1], cut[1:]):
        q = p[a:b + 1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(s[-1] / step) + 1); t = np.linspace(0, s[-1], n); out.append((Akima1DInterpolator(s, q)(t) if len(q) > 3 else np.column_stack([np.interp(t, s, q[:, k]) for k in (0, 1)]))[bool(out):])
    r = np.vstack(out); r[:, 1] = np.minimum.accumulate(r[:, 1] - np.arange(len(r)) * 1e-6); return r
def along(line, vz):
    """Length along a polyline of the points nearest to vz."""
    a, b = line[:-1], line[1:]; d = b - a; L = np.linalg.norm(d, axis=1); s = np.r_[0, np.cumsum(L)[:-1]]; t = np.clip(((vz[:, None] - a) * d).sum(2) / L ** 2, 0, 1); k = np.linalg.norm(a + d * t[..., None] - vz[:, None], axis=2).argmin(1); i = np.arange(len(vz)); return s[k] + t[i, k] * L[k]
def chamfer(u0, v0, z0, u1, v1, z1, c=.012):
    lo, hi = np.array([u0, v0, z0]), np.array([u1, v1, z1]); lo, hi = np.minimum(lo, hi), np.maximum(lo, hi); p = np.array([[(hi if k >> i & 1 else lo)[i] + (0 if i == a else (-c if k >> i & 1 else c)) for i in range(3)] for k in range(8) for a in range(3)]); return hull(p)
def hull(p):
    h = ConvexHull(p); t = h.simplices.copy(); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); k = (n * h.equations[:, :3]).sum(1) < 0; t[k] = t[k][:, ::-1]; return p, t
def tube(path, r, sides=8, closed=False):
    """Round bar along a path; r may change along it."""
    p = np.asarray(path, float); n = len(p); r = np.broadcast_to(r, n); d = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if np.abs(d[:, 2]).max() < .9 else np.array([.3, .95, 0.])
    a = np.cross(d, up); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, d); g = np.linspace(0, 2 * np.pi, sides, endpoint=False); q = p[:, None] + r[:, None, None] * (a[:, None] * np.cos(g)[None, :, None] + b[:, None] * np.sin(g)[None, :, None])
    if closed: q = np.concatenate([q, q[:1]])
    v, t = M.grid(q, closed=True)
    if not closed: v = np.vstack([v, p[0], p[-1]]); k = np.arange(sides); m = len(v); t = np.vstack([t, np.column_stack([np.full(sides, m - 2), np.roll(k, -1), k]), np.column_stack([np.full(sides, m - 1), (n - 1) * sides + k, (n - 1) * sides + np.roll(k, -1)])])
    return v, t
def lathe(rz, sides=20): g = np.linspace(0, 2 * np.pi, sides, endpoint=False); rz = np.asarray(rz, float); return M.grid(np.stack([np.stack([r * np.cos(g), r * np.sin(g), np.full(sides, z)], 1) for r, z in rz]), closed=True)

def refine(c, L, S=1.):
    """Splits triangles (n, 3, k) until no edge is longer than L (a length, or a function of its middle; S = weights of u, v, z); neighbours split alike, so no gap opens."""
    for _ in range(12):
        e = np.linalg.norm((c[:, [1, 2, 0], :3] - c[:, :, :3]) * S, axis=2) > (L((c[:, [1, 2, 0], :3] + c[:, :, :3]) / 2) if callable(L) else L); k = e.sum(1)
        if not k.any(): break
        out = [c[k == 0]]; m = (c + c[:, [1, 2, 0]]) / 2
        q, h = c[k == 3], m[k == 3]; out += [np.stack(x, 1) for x in ((q[:, 0], h[:, 0], h[:, 2]), (q[:, 1], h[:, 1], h[:, 0]), (q[:, 2], h[:, 2], h[:, 1]), (h[:, 0], h[:, 1], h[:, 2]))]
        for i in range(3):
            a, b, d = i, (i + 1) % 3, (i + 2) % 3; j = (k == 1) & e[:, a]; q, h = c[j], m[j]; out += [np.stack(x, 1) for x in ((q[:, a], h[:, a], q[:, d]), (h[:, a], q[:, b], q[:, d]))]
            j = (k == 2) & ~e[:, a]; q, h = c[j], m[j]; out += [np.stack(x, 1) for x in ((q[:, d], h[:, d], h[:, b]), (q[:, a], q[:, b], h[:, b]), (q[:, a], h[:, b], h[:, d]))]
        c = np.concatenate(out)
    return c
def boxuv(p, n, tile, zero=0.):
    k = np.abs(n).argmax(1); s = np.sign(n[np.arange(len(n)), k])[:, None]; u = np.where(k[:, None] == 0, p[..., 1] * s, np.where(k[:, None] == 1, -p[..., 0] * s, p[..., 0])); w = np.where(k[:, None] == 2, p[..., 1], p[..., 2] - zero); return np.stack([u, w], -1) / tile
def rain(p, below):
    """Stains that run down, two shares 0 to 1: tongues of uneven length from an edge `below` metres above, and brown that starts under every joint of the courses and dies out before the next."""
    q = np.column_stack([p[:, 0] + p[:, 1], 0 * p[:, 2], 0 * p[:, 2]]); long, thin, where = noise(q, 1.5, 3, 11), noise(q, .42, 2, 12), noise(p, 4., 2, 13); reach = .8 + 2.2 * np.clip(long + .4, 0, 2.2); fall = (TOWER['top'] - p[:, 2] + 1e-4) % COURSE / COURSE
    return ss(-.2, 1.1, thin + .6 * long) * ss(1, 0, below / reach), ss(-.9, 1.3, thin + .7 * where) * (1 - fall)
def weather(p, n, kind, below=None, courses=False):
    """Tint: beige water marks in lying bands, pale washed places, grey under edges and on top; below = height of the edge above each point, from which the rain runs."""
    if kind not in ('clad', 'rough', 'step'): return np.ones((len(p), 3)) * (.9 + .1 * np.clip(noise(p, .3, 3, 5), -1, 1))[:, None]
    big, mid, run = noise(p, 3.2, 4, 1), noise(p, .8, 3, 2), noise(p * [1, 1, .22], .5, 3, 3); flat = noise(p * [1, 1, 2.2], 1.6, 3, 4); t = np.ones((len(p), 3)) * [.90, .885, .865]; mix = lambda t, c, a: t + (np.array(c) - t) * a[:, None]
    t = mix(t, (.76, .655, .52), .70 * ss(.25, 1.6, flat + .35 * mid)); t = mix(t, (1, 1, 1), .75 * ss(.4, 1.6, big)); t = mix(t, (.66, .58, .48), .30 * ss(.9, 2., run) * (np.abs(n[:, 2]) < .5)); t = mix(t, (.52, .50, .45), .45 * ss(.6, .9, n[:, 2]) * ss(-.6, 1.2, mid)); 
    if below is not None: tongue, joint = rain(p, below); side = np.abs(n[:, 2]) < .6; t = mix(t, (.70, .575, .435), .62 * joint * side * courses); t = mix(t, (.47, .42, .36), .62 * tongue * side)
    return np.clip(t * [1.03, .965, .875], 0, 1)      # warm limestone of photo 1
def add(name, body, kind, uv=None, L=SPLIT, zero=None, tone=1., edge=None, S=1.):
    v, t = np.asarray(body[0], float), np.asarray(body[1], int); c = v[t]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); a = np.linalg.norm(n, axis=1); keep = a > 1e-9; c, n = c[keep], n[keep] / a[keep, None]
    q = uv(c, n) if uv else boxuv(c, n, TILE[kind], TOWER['top'] if zero is None else zero); c = np.concatenate([c, q, np.repeat(n[:, None], 3, 1)], 2); lie = np.abs(c[:, 0, 7]) > .9; c = np.concatenate([c[lie], refine(c[~lie], L, S)]) if name == 'tower' else refine(c, L, S) if L else c; f = c.reshape(-1, 8); OUT.append((name, kind, f[:, :3], f[:, 3:5], weather(f[:, :3], f[:, 5:], kind, None if edge is None else np.maximum(edge(f[:, :3]) - f[:, 2], 0), name == 'tower') * tone))

def tower():
    """Courses with open joints between them; narrow windows in some joints; the portal at the foot."""
    U, (v0, v1), top = TOWER['u'], TOWER['v'], TOWER['top']; z = top; door = -1.38; g = .011
    while z > -4.6:
        lo = max(z - COURSE, -5.); low = lo < door
        for a, b, w in (((z, lo, v1),) if not low else ((z, door, v1), (door, lo, 8.2)) if z > door else ((z, lo, 8.2),)):
            if a - b > .05: add('tower', M.box(-U, v0, b + (g if b == lo else 0), U, w, a - (g if a == z and z < top else 0)), 'clad', L=.62, edge=lambda p: np.full(len(p), top), S=(1, 1, 0))      # corners close together only sideways, on the faces one sees: the stains need them
        z = lo
    add('tower core', M.box(-U + .035, v0 + .035, -5, U - .035, 8.1, top - .1), 'black', L=0); add('tower core', M.box(-U + .035, 8, door + .1, U - .035, v1 - .035, top - .1), 'black', L=0)
    slits = [(k, 5.17, 6.39) for k in (5, 6, 8, 9, 12, 13, 15, 16, 17, 19, 20, 21)] + [(5, 2.85, 4.07), (5, -.30, .92)] + [(k, 7.95, 9.2) for k in (28, 32, 36, 37, 39, 41)]      # photos 33 and 1; the lower ones in the hollow of the sails
    for k, a, b in slits:
        z = top - k * COURSE
        for s in (1, -1): add('window', M.flip(M.box(U - .3, a, z - .055, U + .003, b, z + .055), s), 'black', L=0)
def portal():
    add('lintel', chamfer(-1.13, 9.0, -1.42, 1.13, 9.62, -1.12), 'rough', tone=.86); add('back', M.box(-1.14, 8.15, SILL, 1.14, 8.21, -1.38), 'rough', tone=.62)
    a = np.linspace(0, np.pi, 17); arch = np.vstack([[(-.56, SILL), (.56, SILL)], np.column_stack([.56 * np.cos(a), -2.45 + .56 * np.sin(a)])]); n = len(arch); p = np.column_stack([arch[:, 0], np.full(n, 8.215), arch[:, 1]]); add('arch', (p, [(0, i + 1, i) for i in range(1, n - 1)]), 'black', L=0)
    for s in (1, -1):
        add('glass', M.flip(M.box(.58, 9.12, SILL + .02, 1.10, 9.13, -1.46), s), 'glass', L=0)
        for q in ((.55, SILL, .59, -1.42), (1.09, SILL, 1.135, -1.42), (.55, -1.50, 1.13, -1.45), (.55, -2.38, 1.13, -2.35)): add('frame', M.flip(M.box(q[0], 9.09, q[1], q[2], 9.16, q[3]), s), 'steel', L=0, tone=1.6)
STAIRS = dict(low=-6.05, landing=-4.5, first=18.45, tread=.33, inner=11.9)
def steps():
    """[(v of the edge, z of the tread)], from below."""
    s = STAIRS; a, b = 10, 5; r, q = (s['landing'] - s['low']) / a, (SILL - s['landing']) / b; return [(s['first'] - i * s['tread'], s['low'] + r * (i + 1)) for i in range(a)] + [(s['inner'] - i * s['tread'], s['landing'] + q * (i + 1)) for i in range(b)]
def riser(c, n):
    """The step picture: treads take its lower half (polished), risers the upper half (upright tooling)."""
    top = n[:, 2] > .5; m = np.where(top[:, None], np.clip(c[..., 1] - c[..., 1].min(1, keepdims=True), 0, .75), .82 + np.clip(c[..., 2] - c[..., 2].min(1, keepdims=True), 0, .7)); return np.stack([c[..., 0] + c[:, :1, 1] * 3.7, m], -1) / TILE['step']
def platform():
    U, (v0, v1) = PLATFORM['u'], PLATFORM['v']; a, b = BLOCKS; low = -7.2; cuts = [WALL, WALL - .27, WALL - 1.12, WALL - 1.97, low]
    for s in (1, -1):
        for i, (t, o) in enumerate(zip(cuts[:-1], cuts[1:])):
            t = t - (.012 if i else 0); o = o + .012; pro = .015 if i == 0 else 0
            for q in ((b, v1 - .55, U + pro, v1 + pro), (U - .55, v0, U + pro, v1 - .54)): add('wall', M.flip(chamfer(q[0], q[1], o, q[2], q[3], t), s), 'rough')
        add('wall', M.flip(M.box(b, v1 - .5, low, U - .03, v1 - .03, WALL - .1), s), 'rough', L=0, tone=.34); add('wall', M.flip(M.box(U - .5, v0, low, U - .03, v1 - .4, WALL - .1), s), 'rough', L=0, tone=.34)      # stone in shade behind the joints, not a hole
        for q in ((a, v1 - 1.5, WALL - 1.62, b, v1 + .12, WALL - .33), (a, v1 - 1.5, low, b, v1 + .12, WALL - 1.624), (a + .05, v1 - 1.45, WALL - .33, b - .05, v1 + .06, WALL)): add('block', M.flip(chamfer(*q), s), 'rough')
        add('floor', M.flip(chamfer(a, v0, low, U - .5, v1 - .5, TERRACE), s), 'rough', tone=.93)
    prev = None; e = steps()
    for i, (v, z) in enumerate(e): add('step', chamfer(-a - .02, (v1 - 9.5) if i > 9 else 11.0, z - .5, a + .02, v, z, .006), 'step', riser, 1.2)
    add('sill', chamfer(-1.14, 8.2, SILL - .3, 1.14, e[-1][0] - .2, SILL - .002), 'step', riser, 1.2)
def sails():
    M.EDGE = {k: [tuple(p) for p in fine(e)] for k, e in EDGE.items()}; M.HOLLOW = [tuple(p) for p in fine(HOLLOW)]; edges = {k: np.array(e) for k, e in M.EDGE.items()}; hol = np.array(M.HOLLOW)
    for n, inner in ((1, 1.14), (2, 1.1), (3, 0.)):
        def uv(c, m, n=n, s=1):
            q = boxuv(c, m, TILE['clad'], TOWER['top']); k = np.abs(m[:, 0]) < .6; mid = c.mean(1)
            for line, on in ((edges[n], k & (mid[:, 1] < edges[n][0, 0] - .1)), (hol, k & (n == 1) & (mid[:, 1] > 5.2) & (mid[:, 2] < HOLLOW[0][1] + .1))):
                if on.any(): p = c[on]; q[on] = np.stack([p[..., 0] + .37 * n, TOWER['top'] - along(line, p[..., 1:].reshape(-1, 2)).reshape(-1, 3)], -1) / TILE['clad']
            return q
        near = lambda m, n=n: np.where(np.min([np.hypot(m[..., 1] - v, m[..., 2] - z) for v, z in edges[n - 1][::3]], axis=0) < 1.3, .55, 2.2) if n > 1 else 2.2      # fine where the next sail throws its corner shade
        over = lambda p, e=edges[n][np.argsort(edges[n][:, 0])]: np.interp(p[..., 1], *e.T)      # height of the sail's edge
        for s in (1, -1): add(f'sail{n}', M.flip(M.sail(n, inner, rows=10), s), 'clad', uv, lambda m, near=near, over=over: np.minimum(near(m) if callable(near) else near, np.where((over(m) - m[..., 2] < 3) & (over(m) - m[..., 2] > -.2), .55, 9)), edge=over)
    for f in M.fins():
        for s in (1, -1): add('fin', M.flip(f, s), 'clad')
    add('prow', M.prow(), 'clad', L=.8, edge=lambda p: M.deck(p[:, 1])); add('sword', M.cross_sword(), 'rough', L=2.)

def shield(which):
    """West or east side: a plate with a raised panel, ten castles, four lilies pointing outwards and five small shields that point to the middle, each with five balls. As a height field, then simplified."""
    (v0, v1), (z0, z1) = which; W, H = v1 - v0, z1 - z0; h = .026; nx, nz = int(W / h) + 1, int(H / h) + 1; x, z = np.meshgrid(np.linspace(-.5, .5, nx) * W, np.linspace(-.5, .5, nz) * H); d = np.zeros_like(x)
    def put(cond, depth): d[cond] = np.maximum(d[cond], depth) if np.isscalar(depth) else np.maximum(d[cond], depth[cond])
    c = W / 5; k = H / 5; put((np.abs(x) < 1.5 * c - .06) & (np.abs(z) < 1.5 * k - .06), .10)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if max(abs(i), abs(j)) < 2: continue
            X, Z = (x - i * c) / c, (z - j * k) / k
            if i and j or (abs(i), abs(j)) in ((1, 2), (2, 1)):
                b = (np.abs(X) < .40 + .04 * np.clip(-Z * 4, 0, 1)) & (Z > -.42) & (Z < .06); door = (np.abs(X) < .13) & (Z < -.24) | (np.hypot(X, (Z + .24)) < .13); put(b & ~door, .19); put((np.abs(X) < .42) & (np.abs(Z - .09) < .035), .23)
                for q, w, t in ((-.28, .115, .33), (0, .11, .43), (.28, .115, .33)): put((np.abs(X - q) < w) & (Z > .1) & (Z < t), .19 + .03 * (q == 0))
            else:
                a, b = (X * np.sign(j), Z * np.sign(j)) if i == 0 else (-Z * np.sign(i), X * np.sign(i))      # b points outwards
                put((np.abs(a) < .13 * np.clip(1 - ((b - .16) / .34) ** 2, 0, 1) ** .7) & (b > -.45), .19 + .06 * (1 - np.abs(a) / .13).clip(0)); put((np.abs(a) < .055 + .10 * np.clip(-b - .1, 0, 1)) & (b < 0) & (b > -.46), .18)
                for s in (1, -1): r = np.hypot((s * a - .24) / .19, (b + .02) / .25); put((r < 1.05) & (r > .52) & ~((s * a > .24) & (b < -.02) & (b > -.16)), .19); put(np.hypot(s * a - .40, b + .06) < .075, .2)
                put((np.abs(a) < .36) & (np.abs(b + .20) < .045), .20)
    for i, j in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
        X, Z = x - i * 1.12 * c, z - j * 1.08 * k; a, b = (X, Z) if (i, j) == (0, 0) else (-X * j, Z * j) if i == 0 else (Z * i, X * i); a, b = a / (.36 * c), b / (.42 * k)      # b away from the middle: the flat side
        put((np.abs(a) < np.where(b > -.1, 1, np.sqrt(np.clip(1 - ((-.1 - b) / .9) ** 2, 0, 1)))) & (b < 1), .22)
        for p, q in ((0, .12), (.5, .60), (-.5, .60), (.45, -.35), (-.45, -.35)): r = np.hypot(a - p, (b - q) * .95) / .17; put(r < 1, .22 + .06 * np.sqrt(np.clip(1 - r ** 2, 0, 1)))
    import fast_simplification
    v, t = M.grid(np.stack([1.62 + d, x + (v0 + v1) / 2, z + (z0 + z1) / 2], 2)); v, t = fast_simplification.simplify(v.astype('f4'), t.astype('i4'), target_count=9000, agg=4); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]).sum(0); return (v, t if n[0] > 0 else t[:, ::-1]), M.box(1.0, v0, z0, 1.622, v1, z1)
def lamp():
    """Dark steel armillary sphere on four flared legs (photos 5, 7, 59), foot at 0, 0, 0: top of the bench."""
    q = []; R, zc = 1.27, 4.05
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2; d, s = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); up = np.array([0, 0, 1.])
        line = [(1.30, 0, .30), (1.18, .13, .24), (.95, .16, .24), (.44, 1.22, .30), (.33, 2.35, .28), (.38, 2.62, .28), (.80, 2.84, .16)]      # distance from the middle, height, depth of the plate
        for w, a0, a1 in ((.13, 0, .025), (.13, -.025, 0), (.014, 0, 0)):      # outer and inner flange, the web between them
            ring = [[d * (r - (dep if a0 < 0 else 0) - lo) + up * z + s * w * e for e, lo in ((-1, a0), (1, a0), (1, a1 if w > .1 else dep), (-1, a1 if w > .1 else dep))] for r, z, dep in line]; v, t = M.grid(np.array(ring), closed=True); n = len(v); q.append(M.tidy(v, np.vstack([t, [(0, 1, 2), (0, 2, 3), (n - 4, n - 2, n - 3), (n - 4, n - 1, n - 2)]])))
        foot = np.array([d * r + s * w + up * z for r in (.98, 1.42) for w in (-.15, .15) for z in (0, .10 if r > 1 else .2)]); q.append(hull(foot))
    q.append(lathe([(.001, 2.58), (.20, 2.60), (.16, 2.85), (.66, 3.02), (.68, 3.05), (.66, 3.06), (.001, 3.0)], 32)); q.append(lathe([(.001, zc + 1.02), (.60, zc + 1.03), (.63, zc + 1.05), (.60, zc + 1.075), (.33, zc + 1.13), (.001, zc + 1.15)], 32)); g = np.linspace(0, 2 * np.pi, 48, endpoint=False); circ = lambda r, z: np.column_stack([r * np.cos(g), r * np.sin(g), np.full(48, z)])
    for h in (-.98, -.52, -.05, .05, .50, .98): r = np.sqrt(R ** 2 - h ** 2) if abs(h) < 1.2 else 1; q.append(tube(circ(r, zc + h), .022, 6, True))
    for k in range(4): a = k * np.pi / 4; c = np.column_stack([R * np.cos(g) * np.cos(a), R * np.cos(g) * np.sin(a), zc + R * np.sin(g)]); q.append(tube(c, .018, 6, True))
    q.append(tube([(0, 0, 2.6), (0, 0, 4.2), (0, 0, 5.4), (0, 0, 6.35)], [.05, .045, .03, .008], 8)); tilt = np.radians(17); T = lambda p: np.column_stack([p[:, 0] * np.cos(tilt) - p[:, 2] * np.sin(tilt), p[:, 1], p[:, 0] * np.sin(tilt) + p[:, 2] * np.cos(tilt)]) + [0, 0, zc]
    n, rows, hb = 108, 5, .43; dz = hb / rows; da = 2 * np.pi / n; sq = np.array([(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]) * .5; o = np.arctan2(sq[:, 1], sq[:, 0]); hole = np.stack([np.cos(o), np.sin(o)], 1) * .37; v, t = [], []      # plate with five rows of holes, every second row shifted
    for i in range(n):
        for j in range(rows):
            m = len(v) * 16; both = np.vstack([sq, hole]); a = (i + both[:, 0] + .5 * (j % 2)) * da; z = (j + .5 + both[:, 1]) * dz - hb / 2; v.append(np.column_stack([1.30 * np.cos(a), 1.30 * np.sin(a), z])); t += [w for e in range(8) for f in [(e + 1) % 8] for w in ((m + e, m + f, m + 8 + f), (m + e, m + 8 + f, m + 8 + e))]
    band = (T(np.vstack(v)), np.array(t)); band = (band[0], np.vstack([band[1]])); q.append((band[0], band[1])); q.append((np.vstack([band[0]]) * [1, 1, 1] - np.r_[0, 0, 0], band[1][:, ::-1])); q += [tube(T(circ(1.30, s * hb / 2)), .024, 6, True) for s in (1, -1)]
    for a, z in ((.6, -.33), (2.2, -.28), (3.9, -.36), (5.4, -.25), (1.4, .33), (3.1, .27), (4.9, .36)):      # floodlights on the pole
        d = np.array([np.cos(a), np.sin(a), 0]); c = d * .46 + [0, 0, zc + z]; e = np.array([-d[1], d[0], 0]); q.append(hull(np.array([c + d * x * .20 + e * y * (.23 if x > 0 else .17) + [0, 0, w * (.18 if x > 0 else .13)] for x in (-1, 1) for y in (-1, 1) for w in (-1, 1)]))); q.append(tube([(0, 0, zc + z - .05), c - d * .2], .02, 6))
    return M.join(q)
def bench():
    """Five metres square, four seats cut into its sides; z 0 = its top."""
    h, S, n, d = .85, 2.52, 1.26, .52; q = [chamfer(-S + d, -S + d, -1.6, S - d, S - d, 0)]
    for a in range(4):
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]; rot = lambda b: (np.column_stack([b[0][:, 0] * c - b[0][:, 1] * s, b[0][:, 0] * s + b[0][:, 1] * c, b[0][:, 2]]), b[1]); q += [rot(chamfer(-S, -S, -1.6, -n, -S + d + .01, 0)), rot(chamfer(-n + .003, -S + .003, -1.6, n - .003, -S + d + .01, -.47)), rot(chamfer(n, -S, -1.6, S - d - .003, -S + d + .01, 0))]
    return M.join(q)
def bollard(): return lathe([(.001, 0), (.125, 0), (.125, .05), (.105, .09), (.085, .30), (.072, .52), (.085, .54), (.085, .60), (.066, .63), (.06, .74), (.078, .76), (.078, .80), (.05, .82), (.062, .85), (.078, .89), (.078, .93), (.055, .975), (.001, .99)], 18)
def chain():
    """One span along x, sagging 22 cm: links of 6 mm iron."""
    s = np.linspace(.08, PITCH - .08, 200); z = .80 - .30 * (1 - ((s - PITCH / 2) / (PITCH / 2 - .08)) ** 2); L = np.r_[0, np.cumsum(np.hypot(np.diff(s), np.diff(z)))]; n = int(L[-1] / .052); q = []; g = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    for i in range(n): t = (i + .5) / n * L[-1]; x, y = np.interp(t, L, s), np.interp(t, L, z); x1, y1 = np.interp(t + .02, L, s), np.interp(t + .02, L, z); d = np.array([x1 - x, 0, y1 - y]); d /= np.linalg.norm(d); e = np.array([0, 1., 0]) if i % 2 else np.array([-d[2], 0, d[0]]); q.append(tube(np.array([x, 0, y]) + np.outer(np.cos(g) * .036, d) + np.outer(np.sin(g) * .019, e), .0066, 3, True))
    return M.join(q)
def posts():
    """[(u, v, turn, chain?)] of all bollards."""
    out = []
    for line in POSTS.values():
        p = np.array(line, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        for a, b, i in zip(s[:-1], s[1:], range(9)):
            n = max(1, round((b - a) / PITCH)); d = p[i + 1] - p[i]
            for k in range(n): q = p[i] + d * k / n; out.append((*q, np.arctan2(d[1], d[0]), (b - a) / n / PITCH))
        out.append((*p[-1], 0., 0.))
    return out

def raised(shape, u, z, depth=.016, right=-1):
    """A flat shape (x to the right as seen from the north) as raised metal on the front of the inscription blocks."""
    import shapely
    from floor import triangles
    shape = shape.simplify(.0007); y = PLATFORM['v'][1] + .12; at = lambda p, d: np.column_stack([u + right * p[:, 0], np.full(len(p), y + d), z + p[:, 1]]); t = triangles(shape); v = [at(t.reshape(-1, 2), depth)]; f = [np.arange(len(t) * 3).reshape(-1, 3)[:, ::-1] if right > 0 else np.arange(len(t) * 3).reshape(-1, 3)]; k = len(t) * 3
    for g in shapely.get_parts(shape):
        for r in (g.exterior, *g.interiors): p = np.asarray(r.coords); n = len(p); v += [at(p, depth), at(p, -.01)]; i = np.arange(n - 1); q = np.vstack([np.column_stack([k + i, k + n + i, k + i + 1]), np.column_stack([k + i + 1, k + n + i, k + n + i + 1])]); f.append(q if shapely.is_ccw(r) == (right < 0) else q[:, ::-1]); k += 2 * n
    return np.vstack(v), np.vstack(f)
def bronze():
    from chart import text
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    put = lambda g, u, z: add('bronze', raised(g, u, z), 'bronze', L=0)
    for t, h, z in (('NO V CENTENÁRIO', .057, -4.09), ('DO INFANTE D. HENRIQVE', .057, -4.24), ('1460 - 1960', .055, -4.39)): put(text(t, h, thin=.0022), -1.81, z)
    for t, h, z in (('AO INFANTE D. HENRIQVE E AOS', .052, -4.09), ('PORTVGVESES QVE DESCOBRIRAM', .052, -4.23), ('OS CAMINHOS DO MAR', .052, -4.37)): put(text(t, h, thin=.002, space=.12), 1.81, z)
    a = np.radians(np.linspace(12, 168, 15)); leaf = lambda r, b, s: Polygon([(r * np.sin(b) + s * (x * np.cos(b + w) + y * np.sin(b + w)), -r * np.cos(b) + (x * np.sin(b + w) - y * np.cos(b + w))) for w in (0,) for x, y in ((-.028, -.02), (0, -.032), (.036, 0), (0, .032), (-.028, .02))])
    put(unary_union([leaf(.165, b, s) for b in a for s in (1,)] + [Polygon([(-x, y) for x, y in leaf(.165, b, 1).exterior.coords]) for b in a] + [LineString([(0, -.165), (x, -.235)]).buffer(.011) for x in (-.085, .085)]), -1.81, -4.94)
    arc = np.radians(np.linspace(-62, 62, 13)); hook = np.column_stack([.19 * np.sin(arc), .01 - .19 * np.cos(arc)]); put(unary_union([LineString([(0, .19), (0, -.18)]).buffer(.013), LineString([(-.085, .13), (.085, .13)]).buffer(.012), LineString(hook).buffer(.014), Point(0, .225).buffer(.034).difference(Point(0, .225).buffer(.018))] + [Polygon([(s * .125, -.085), (s * .205, -.115), (s * .185, -.02)]) for s in (1, -1)]), 1.81, -4.95)

def main():
    tower(); portal(); platform(); sails(); bronze()
    for w in (UPPER, LOWER):
        face, plate = shield(w)
        for s in (1, -1): add('shield', M.flip(face, s), 'rough', L=0); add('shield', M.flip(plate, s), 'rough', L=2.)
    add('bench', bench(), 'rough', L=.8, zero=0.); add('lamp', lamp(), 'steel', L=0, zero=0.); add('bollard', bollard(), 'steel', L=0, zero=0., tone=.5); add('chain', chain(), 'steel', L=0, zero=0., tone=.45)
    (HERE / 'cache').mkdir(exist_ok=True); z = {}; group = {}
    for n, k, p, uv, tint in OUT: group.setdefault((n if n in ('bench', 'lamp', 'bollard', 'chain') else 'body', k), []).append((p, uv, tint))
    for (n, k), parts in group.items(): p, uv, tint = (np.concatenate(x) for x in zip(*parts)); assert np.isfinite(p).all() and np.isfinite(uv).all(); z[f'{n}:{k}:p'], z[f'{n}:{k}:uv'], z[f'{n}:{k}:c'] = p.astype('f4'), uv.astype('f4'), tint.astype('f4'); print(f'{n:8s}{k:7s}{len(p) // 3:7d} triangles', np.round(p.min(0), 2), np.round(p.max(0), 2))
    np.savez_compressed(HERE / 'cache/stand.npz', **z); from collections import Counter; print(len(posts()), 'bollards', Counter({n: 0 for n, *_ in OUT} | {n: sum(len(o[2]) // 3 for o in OUT if o[0] == n) for n in {o[0] for o in OUT}}))
if __name__ == '__main__': main()
