# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground against the simple city's along the border: python parts/panteao/seam.py (after floor.py; numpy, shapely, scipy, pillow). Prints stretches where they differ by more than 5 cm, and what kind of ground the city has there."""
import sys, numpy as np, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.argv = sys.argv[:1]
import floor as F, shapely
from shapely.ops import nearest_points
import city
T, K, _ = city.tiles(pathlib.Path(F.os.environ.get('CITY', F.ROOT)), 1185, -325, 1305, -225); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2] > .3*np.linalg.norm(n, axis=1); T, K = T[up], K[up]
d = np.load(F.HERE/'cache/floor.npz'); M = np.concatenate([d[k] for k in ('platform', 'grass', 'stair')]).astype(float); m = np.cross(M[:, 1] - M[:, 0], M[:, 2] - M[:, 0]); M = M[m[:, 2] > .3*np.linalg.norm(m, axis=1)]
def at(T, x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); u = ((x-a[:, 0])*(c[:, 1]-a[:, 1])-(y-a[:, 1])*(c[:, 0]-a[:, 0]))/D; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(b[:, 1]-a[:, 1])*(x-a[:, 0]))/D; k = np.where((u > -2e-3) & (v > -2e-3) & (u+v < 1.002))[0]
    return [(float(a[i, 2]+u[i]*(b[i, 2]-a[i, 2])+v[i]*(c[i, 2]-a[i, 2])), int(i)) for i in k]
ring = F.out.exterior; L = ring.length; bad = 0
for s in np.arange(0, L, 1):
    p = ring.interpolate(s); g = at(T, p.x, p.y); q = nearest_points(F.out.buffer(-.02), p)[0]; o = at(M, q.x, q.y); c = max(g) if g else None; h = max(o)[0] if o else None; print(f'{s:5.0f} m  ({p.x:7.1f} {p.y:7.1f})  ours', None if h is None else round(h, 2), ' city', None if c is None else round(c[0], 2), '' if c is None else K[c[1]], ' scan', round(float(F.look(F.G, p.x, p.y)), 2), '' if c is None or h is None or abs(h - c[0]) < .05 else f'  <-- {100*(h - c[0]):+.0f} cm')
H = np.array([max(at(T, *ring.interpolate(s).coords[0]), default=(np.nan,))[0] for s in np.arange(0, L, .25)]); n = 5      # one wrong corner of the city: up and back down within 2.5 m
for k in range(len(H)):
    p = H[k] - np.interp(0, [-n, n], [H[k - n], H[(k + n) % len(H)]])
    if abs(p) > .12 and abs(p) >= max(abs(H[(k + j) % len(H)] - np.interp(j, [-n, n], [H[k - n], H[(k + n) % len(H)]])) for j in range(-3, 4)): q = ring.interpolate(k*.25); print(f'spike in the city: {100*p:+.0f} cm at ({q.x:.1f} {q.y:.1f}), {H[k]:.2f} instead of {H[k] - p:.2f}')
