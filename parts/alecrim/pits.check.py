# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pits in our ground: hollows out of which water could not run, deeper than 10 cm. The step tests only see sharp edges, and a pit of 38 cm before Bica's station passed them all (24 December).
uv run -q --with numpy --with "shapely>=2.1" python parts/alecrim/pits.check.py [ground.npz]"""
import heapq, json, pathlib, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; STEP = .25; BAD = .1
def grid(T, box):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T = T[np.abs(n) > 1e-4]; x0, y0, x1, y1 = box; nx, ny = int((x1 - x0) / STEP) + 1, int((y1 - y0) / STEP) + 1; H = np.full((ny, nx), np.nan)
    for a, b, c in T:      # each triangle marks its own grid points; the highest counts
        i0, i1 = int(np.ceil((min(a[0], b[0], c[0]) - x0) / STEP)), int((max(a[0], b[0], c[0]) - x0) / STEP); j0, j1 = int(np.ceil((min(a[1], b[1], c[1]) - y0) / STEP)), int((max(a[1], b[1], c[1]) - y0) / STEP)
        if i1 < i0 or j1 < j0: continue
        X, Y = np.meshgrid(x0 + np.arange(i0, i1 + 1) * STEP, y0 + np.arange(j0, j1 + 1) * STEP); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        q = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6); Z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); part = H[j0:j1 + 1, i0:i1 + 1]; part[q] = np.fmax(part[q], Z[q])
    return H
def fill(H, out):
    """Water level: from the open edge inwards, never lower than the way it came."""
    W = np.full(H.shape, np.inf); h = [(H[j, i], j, i) for j, i in zip(*(out & np.isfinite(H)).nonzero())]; heapq.heapify(h)
    for z, j, i in h: W[j, i] = z
    while h:
        z, j, i = heapq.heappop(h)
        if z > W[j, i]: continue
        for b, a in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
            if 0 <= b < H.shape[0] and 0 <= a < H.shape[1] and np.isfinite(H[b, a]) and (w := max(z, H[b, a])) < W[b, a]: W[b, a] = w; heapq.heappush(h, (w, b, a))
    return W
def pits(T, line, box):
    H = grid(T, box); j, i = np.indices(H.shape); P = shapely.points(box[0] + i * STEP, box[1] + j * STEP); W = fill(H, shapely.dwithin(line, P, .4)); D = np.where(np.isfinite(W), W - H, 0); D = np.nan_to_num(D); cut = np.isinf(W) & np.isfinite(H); found = []
    for g in shapely.get_parts(shapely.union_all(shapely.buffer(P[D > BAD], STEP * .75))):
        q = shapely.contains_xy(g, box[0] + i * STEP, box[1] + j * STEP) & (D > BAD); k = np.unravel_index(np.argmax(np.where(q, D, 0)), D.shape); found.append((float(D[k]), float(box[0] + k[1] * STEP), float(box[1] + k[0] * STEP), int(q.sum()) * STEP ** 2))
    return sorted(found, reverse=True), int(cut.sum()) * STEP ** 2
if __name__ == '__main__':
    q = np.array([(x, y) for x in range(9) for y in range(9)], float); f = lambda z: np.array([[[*p, z(*p)] for p in t] for x in range(8) for y in range(8) for t in (((x, y), (x + 1, y), (x + 1, y + 1)), ((x, y), (x + 1, y + 1), (x, y + 1)))], float); sq = shapely.box(0, 0, 8, 8).exterior
    assert not pits(f(lambda x, y: .1 * x), sq, (0, 0, 8, 8))[0] and abs(pits(f(lambda x, y: -.4 if (x, y) == (4, 4) else 0.), sq, (0, 0, 8, 8))[0][0][0] - .4) < 1e-6      # a slope is no pit, a hollow is
    L = shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline']).buffer(0); T = np.load(sys.argv[1] if len(sys.argv) > 1 else HERE / 'cache/ground.npz', allow_pickle=True)['T'].astype(float); r, shut = pits(T, L.exterior, L.bounds)
    print(len(r), 'pits over 10 cm;', round(shut), 'm2 of ground closed in on all sides, not judged')
    for d, x, y, a in r: print(f'  {d:.2f} m deep at {x:.1f} {y:.1f}, {a:.1f} m2')
