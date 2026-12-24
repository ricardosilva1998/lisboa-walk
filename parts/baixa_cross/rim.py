# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two upright edges on the strip of C.skirt: a low eye looked through the 2 cm between two floors, over the strip and under the next sheet down to the pale base (found by Rua Aurea south, 23 December)."""
import numpy as np, shapely

def rim(o, t, k, only=None):
    """o: outline, t, k: triangles and kinds of the strip -> the same with the edges added; the first len(t) stay as they are. only: edges within 20 cm of this shape (a neighbour's outline); the simple city itself has no slit."""
    T, K = [t], [k]
    for ring, face, top in ((o.boundary, 1, .021), (o.buffer(.06, join_style='mitre').boundary, -1, .017)):      # under our own edge facing out; at the outer rim facing in
        e = np.concatenate([t[:, [i, (i + 1) % 3]] for i in range(3)]); m = np.tile(k, 3); near = lambda p: shapely.distance(ring, shapely.points(p)) < .002
        on = near(e[:, 0, :2]) & near(e[:, 1, :2]) & near(e.mean(1)[:, :2]) & (np.linalg.norm(e[:, 0, :2] - e[:, 1, :2], axis=1) > .004); e, m = e[on], m[on]
        d = e[:, 1, :2] - e[:, 0, :2]; n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]; inside = shapely.contains_xy(o.buffer(.03), *(e.mean(1)[:, :2] + n * .035).T); flip = inside if face > 0 else ~inside; e[flip] = e[flip][:, ::-1]
        if only is not None: e, m = (v[shapely.distance(only, shapely.points(e.mean(1)[:, :2])) < .2] for v in (e, m))
        a, b, lo, hi = e[:, 0], e[:, 1], np.array([0, 0, -.03]), np.array([0, 0, top]); T += [np.stack([a + lo, b + lo, b + hi], 1), np.stack([a + lo, b + hi, a + hi], 1)]; K += [m, m]
        long = np.linalg.norm(a - b, axis=1).sum(); assert only is not None or long > .9 * ring.length, ('open edge', round(long), 'of', round(ring.length))
    return np.concatenate(T), np.concatenate(K)
