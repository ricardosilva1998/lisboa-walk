# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Architecture of the monument as closed meshes in its own frame (shape.py): [(name, corners, triangles)], faces outwards. No Blender. far.py and build.py share it."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import sys
import numpy as np
sys.dont_write_bytecode = True
from shape import *

def volume(v, t): p = np.asarray(v)[t]; return np.einsum('ij,ij->', p[:, 0], np.cross(p[:, 1], p[:, 2])) / 6
def tidy(v, t):
    """Welds corners, drops empty triangles, turns the whole body outwards."""
    v = np.asarray(v, float); t = np.asarray(t, int); _, first, inv = np.unique((v * 2000).round().astype(np.int64), axis=0, return_index=True, return_inverse=True); v, t = v[first], inv.ravel()[t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return v, (t if volume(v, t) > 0 else t[:, ::-1])
def flip(m, s=-1): v, t = m; return (v * [s, 1, 1], t[:, ::-1] if s < 0 else t)
def grid(p, closed=False):
    """Triangles over an array of points (rows, columns, 3)."""
    n, m = p.shape[:2]; i = np.arange(n * m).reshape(n, m); i = np.hstack([i, i[:, :1]]) if closed else i; a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]; return p.reshape(-1, 3), np.vstack([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
def join(ms):
    V, T, n = [], [], 0
    for v, t in ms: V.append(np.asarray(v, float)); T.append(np.asarray(t, int) + n); n += len(v)
    return np.vstack(V), np.vstack(T)
def hull8(low, high):
    """Body between two four-cornered rings, same order round."""
    p = np.array([*low, *high], float); t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [q for i in range(4) for j in [(i + 1) % 4] for q in ((i, j, 4 + j), (i, 4 + j, 4 + i))]; t = np.array(t); return p, t if volume(p, t) > 0 else t[:, ::-1]
def box(u0, v0, z0, u1, v1, z1): r = lambda z: [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)]; return hull8(r(z0), r(z1))

def sail(n, inner, rows=26, low=-4.4):
    """One half (east) of sail n: a slab with its measured outline, `inner` from the axis to half(n, z) outside."""
    e = np.array(EDGE[n]); top = e[0, 1]; z = np.unique(np.r_[np.linspace(low, top, rows), e[e[:, 1] > low, 1], [h for _, h in HOLLOW if n == 1 and h > low]]); z = z[np.r_[True, np.diff(z) > .02]]
    south = np.interp(z, e[::-1, 1], e[::-1, 0] + 0.); h = np.array(HOLLOW)[::-1]; north = np.where(z > HOLLOW[0][1], e[0, 0], np.interp(z, h[:, 1], h[:, 0])) if n == 1 else np.full(len(z), e[0, 0])
    if n == 1: i = np.searchsorted(z, HOLLOW[0][1]); z, south, north = (np.insert(a, i + 1, b) for a, b in ((z, z[i] + .001), (south, south[i]), (north, e[0, 0])))      # the lip is a sharp edge
    w = half(n, z); ring = np.stack([np.stack([np.full(len(z), inner), south, z], 1), np.stack([w, south, z], 1), np.stack([w, north, z], 1), np.stack([np.full(len(z), inner), north, z], 1)], 1); v, t = grid(ring, closed=True); k = len(v) - 4
    return tidy(v, np.vstack([t, [(0, 1, 2), (0, 2, 3), (k, k + 2, k + 1), (k, k + 3, k + 2)]]))

def edge(v): return np.interp(v, [BOW['top'][1], 0], [BOW['top'][0], BOW['heel'][0]])      # half width of the ramp at its top edge
def prow(low=-7.6):
    """The hull: leaning sides, two front facets with a keel, the ramp on top."""
    T, R, F, K, H = (np.array(BOW[k], float) for k in ('top', 'ridge', 'foot', 'keel', 'heel')); down = lambda a, b: a + (b - a) * (low - a[2]) / (b[2] - a[2])      # reaches below the paving along its own slope
    f, k = down(T, F), down(R, K); g = np.array([H[0], 0, low]); m = lambda p: p * [-1, 1, 1]; n = np.array([0, T[1], T[2]])
    q = [T, f, g, H, R, k, m(T), m(f), m(g), m(H)]; t = [(0, 1, 2), (0, 2, 3), (0, 4, 5), (0, 5, 1), (6, 8, 7), (6, 9, 8), (6, 5, 4), (6, 7, 5), (0, 3, 9), (0, 9, 6), (0, 6, 4), (3, 2, 8), (3, 8, 9), (1, 5, 2), (5, 8, 2), (5, 7, 8)]
    h, e = H[0], RAMP_END; w = (np.array([(h, 0, WALL - .2), (h, 0, H[2]), (h, e, WALL), (h, e, WALL - .2), (-h, 0, WALL - .2), (-h, 0, H[2]), (-h, e, WALL), (-h, e, WALL - .2)]), np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (1, 2, 6), (1, 6, 5), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 4, 7), (0, 7, 3)]))      # end of the ramp on the platform
    return join([tidy(np.array(q), np.array(t)), w])
def platform():
    """Walls, floor, stairs, the two inscription blocks. The floor lies lower than the top of the wall."""
    U, (v0, v1) = PLATFORM['u'], PLATFORM['v']; a, b = BLOCKS; out = []; low = -7.
    for s in (1, -1):
        out += [('wall', *flip(box(b, v1 - .55, low, U, v1, WALL), s)), ('wall', *flip(box(U - .55, v0, low, U, v1 - .55, WALL), s)), ('block', *flip(box(a, v1 - 1.5, low, b, v1 + .12, WALL), s)), ('floor', *flip(box(a, v0, low, U - .55, v1 - .55, TERRACE), s)), ('plinth', *flip(box(half(1, -3.5) - .6, v0 - .3, TERRACE, U - .55, 9.6, WALL - .02), s))]
    n = 11; rise = (SILL - GROUND + .15) / n
    for i in range(n): out.append(('step', *box(-a, 9.2, low, a, v1 + .1 - i * .32 - (1.2 if i >= 8 else 0), GROUND + .15 * 0 + rise * (i + 1) - .15)))
    return out
def tower(): t = TOWER; return box(-t['u'], t['v'][0], -5, t['u'], t['v'][1], t['top'])
def cross_sword():
    """Raised on the north face: a cross whose lower arm is the blade of a sword. Outline (u, z), 25 cm deep."""
    y = TOWER['v'][1]; H = [(.60, -.2), (.42, -.75), (.15, -1.03), (0, -1.06)]; right = [(0, 31.46), (.18, 30.9), (.45, 29.6), (.55, 28.6), (.56, 23.0), (3.5, 23.0), (3.62, 22.45), (3.5, 21.9), (.62, 21.9), (.58, 20)] + H
    v, t = [], []
    def slab(pts, d0, d1): p = np.array(pts); n = len(p); c = np.array([[*p.mean(0)]]); a = np.vstack([p, c]); q = np.vstack([np.column_stack([a[:, 0], np.full(n + 1, d, float), a[:, 1]]) for d in (d0, d1)]); f = [(i, (i + 1) % n, n) for i in range(n)]; f = [(a_, c_, b_) for a_, b_, c_ in f] + [(a_ + n + 1, b_ + n + 1, c_ + n + 1) for a_, b_, c_ in f] + [w for i in range(n) for j in [(i + 1) % n] for w in ((i, j, j + n + 1), (i, j + n + 1, i + n + 1))]; return tidy(q, f)
    blade = [(.58, 21.9), (.62, 12), (.62, 1.5), *H[:-1], (0, -1.06), *[(-a, b) for a, b in H[:-1]][::-1], (-.62, 1.5), (-.62, 12), (-.58, 21.9)]; stem = [(.56, 23), (.50, 28.2), (.40, 29.8), (.18, 30.9), (0, 31.46), (-.18, 30.9), (-.40, 29.8), (-.50, 28.2), (-.56, 23)]
    arms = [(3.3, 22.98), (3.6, 22.45), (3.3, 21.92), (-3.3, 21.92), (-3.6, 22.45), (-3.3, 22.98)]; guard = [(.85, 21.75), (.85, 21.25), (-.85, 21.25), (-.85, 21.75)]
    return join([slab(blade, y - .1, y + .22), slab(stem, y - .1, y + .22), slab(arms, y - .1, y + .28), slab(guard, y - .1, y + .42)])
def shield(which, rough=True):
    """East side. Slab with a frame of castles and fleurs-de-lis round five small shields; rough = boxes only."""
    (v0, v1), (z0, z1) = which; out = [box(1.0, v0, z0, 1.82, v1, z1)]; f = .155 * (v1 - v0); g = f * .82; n = 6
    for i in range(n):
        for j in range(n):
            if 0 < i < n - 1 and 0 < j < n - 1: continue
            a = v0 + (v1 - v0) * (i + .5) / n; b = z0 + (z1 - z0) * (j + .5) / n; out += [box(1.8, a - g / 2, b - g / 2, 2.0, a + g / 2, b + g * .12, ), box(1.8, a - g * .32, b + g * .1, 2.0, a + g * .32, b + g / 2)]
    c, d = (v0 + v1) / 2, (z0 + z1) / 2; h = (v1 - v0) * .23
    for a, b in ((0, 0), (h, 0), (-h, 0), (0, h), (0, -h)): out.append(box(1.8, c + a - .33, d + b - .36, 2.02, c + a + .33, d + b + .36))
    return join(out)
def fins(side_rows=2):
    """The two flat blades that rise out of the foot of sail 1 on each side."""
    out = []
    for (v0, z0), (v1, z1), wide, lift in (((6.0, 9.2), (10.9, -4.3), 1.5, .34), ((3.9, 9.2), (8.6, -4.3), 1.6, .30)):
        k = np.linspace(0, 1, 9); z = z0 + (z1 - z0) * k; a = v0 + (v1 - v0) * k; w = half(1, z); ring = np.stack([np.stack([w - .2, a - wide * k ** .5, z], 1), np.stack([w + .01, a - wide * k ** .5, z], 1), np.stack([w + .01 + lift * k, a, z], 1), np.stack([w - .2, a, z], 1)], 1); v, t = grid(ring, closed=True); m = len(v) - 4; out.append(tidy(v, np.vstack([t, [(0, 1, 2), (0, 2, 3), (m, m + 2, m + 1), (m, m + 3, m + 2)]])))
    return out
def bodies():
    out = [('tower', *tower()), ('sword', *cross_sword()), ('prow', *prow())] + platform()
    for s in (1, -1):
        out += [(f'sail{n}', *flip(sail(n, i), s)) for n, i in ((1, 1.14), (2, 1.1), (3, 0.))] + [('shield', *flip(shield(q), s)) for q in (UPPER, LOWER)] + [('fin', *flip(f, s)) for f in fins()]
    return out
if __name__ == '__main__':
    for n, v, t in bodies():
        e = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1); c = np.unique(e, axis=0, return_counts=True)[1]; assert volume(v, t) > 0 and (c % 2 == 0).all(), (n, volume(v, t), np.bincount(c)); print(f'{n:8s} {len(t):5d} triangles {volume(v, t):8.1f} m3', v.min(0).round(1), v.max(0).round(1))
