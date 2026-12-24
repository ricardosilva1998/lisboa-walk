# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Things on the promenade: tree frames, slatted benches, bollard row, rusty light masts; and where the trees stand -> trees().     Self-check: ./run.sh things.py"""
import math
import numpy as np
from quay import PATH, Line, beam, box, edge, Model
WOOD, IRON = (.30, .27, .24), (.045, .045, .05)
def frame(m, c, u, v, r):      # four posts and two cross bars round a young tree
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = np.array(WOOD)*r.uniform(.75, 1.2); p = c + u*.42*i + v*.42*j; beam(m, 'timber', p - (0, 0, .1), p + (r.normal(0, .02), r.normal(0, .02), 2.35), .045, k, 6)
    for i in (-1, 1): a = c + u*.42*i + (0, 0, 2.28); beam(m, 'timber', a - v*.5, a + v*.5, .04, WOOD, 4)
def bench(m, c, u, v, r):      # sits looking along v
    for o, z in [(.02 + .1*i, .44 - .012*math.sin(i*.8)) for i in range(5)]: box(m, 'timber', c + v*(o - .1), u, v, .85, .036, z, z + .028, np.array(WOOD)*r.uniform(.8, 1.15))
    for z in (.56, .67, .78): box(m, 'timber', c - v*(.14 + (z - .5)*.35), u, v, .85, .014, z, z + .08, np.array(WOOD)*r.uniform(.8, 1.15))
    for e in (-.62, .62):
        q = c + u*e
        for a, b in (((.32, 0), (.24, .43)), ((-.24, 0), (-.08, .43)), ((-.12, .42), (.34, .42)), ((-.1, .42), (-.25, .86))): beam(m, 'plain', q + v*a[0] + (0, 0, a[1]), q + v*b[0] + (0, 0, b[1]), .022, IRON, 5)
def post(m, c): beam(m, 'plain', c - (0, 0, .05), c + (0, 0, .9), .055, IRON, 8); box(m, 'plain', c, (1, 0, 0), (0, 1, 0), .035, .035, .89, .92, IRON)
def mast(m, c, u, v, h=15.):
    """Rusty lattice mast with a small platform and floodlights."""
    k = (.62, .5, .45); W = lambda z: .42 - .2*z/h; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; at = lambda q, z: c + u*q[0]*W(z) + v*q[1]*W(z) + (0, 0, z); box(m, 'earth', c, u, v, .6, .6, -.2, .25, (.5, .5, .5)); Z = np.linspace(.2, h, 17)
    for q, w in zip(C, C[1:] + C[:1]):
        beam(m, 'rust', at(q, .2), at(q, h), .04, k)
        for i, (a, b) in enumerate(zip(Z, Z[1:])): beam(m, 'rust', at((q, w)[i % 2], a), at((w, q)[i % 2], b), .022, k); beam(m, 'rust', at(q, b), at(w, b), .02, k)
    t = c + (0, 0, h); box(m, 'rust', t, u, v, .75, .75, 0, .05, k)
    for q, w in zip(C, C[1:] + C[:1]):
        f = lambda q, z: t + u*q[0]*.72 + v*q[1]*.72 + (0, 0, z); beam(m, 'rust', f(q, 0), f(q, 1.05), .02, k)
        for z in (.55, 1.05): beam(m, 'rust', f(q, z), f(w, z), .016, k)
    for e in (-1, 0, 1): box(m, 'plain', t + u*e*.45 - v*.85 + (0, 0, 1.), u, v, .17, .1, 0, .34, (.10, .10, .10))
def rows(L, s0, s1, seed=4):
    """Trees of the promenade: (s, o, framed)."""
    r = np.random.default_rng(seed); return [(s + r.normal(0, .3), o + r.normal(0, .15), r.random() < .75) for i, o in enumerate((PATH[1] + 2.4, PATH[1] + 8.3)) for s in np.arange(s0 + 2 + 3.5*i, s1, 7.)]
def furnish(m, L, s0, s1, seed=4, masts=True):
    """Frames, benches, bollards, masts; returns the trees as (x, y, z, height, turn)."""
    r = np.random.default_rng(seed); out = []
    for s, o, framed in rows(L, s0, s1, seed):
        c, (u, v) = L(s, o), L.way(s); out.append((*c, r.uniform(4., 5.8) if framed else r.uniform(5., 7.), r.uniform(0, math.tau)))
        if framed: frame(m, c, u, v, r)
    for i, s in enumerate(np.arange(s0 + 5.5, s1 - 1, 7)):
        if i % 3 != 2: u, v = L.way(s); bench(m, L(s, PATH[1] + 5.2), u, -v if i % 2 else v, r)
    for s in np.arange(s0 + .8, s1, 1.9): post(m, L(s, 18.4))
    if masts: [mast(m, L(s, 19.6), *L.way(s)) for s in np.arange(s0 + 22, s1, 60)]
    return out
if __name__ == '__main__': L = edge(); m = Model(); t = furnish(m, L, 100, 150); assert len(t) == 14 and m.count() < 25000 and all(np.hypot(*(np.array(a[:2]) - b[:2])) > 3 for i, a in enumerate(t) for b in t[:i]); print('things fine', m.count(), 'triangles on 50 m')
