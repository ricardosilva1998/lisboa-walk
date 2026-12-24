# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with numpy --with scipy --with rtree --with shapely --with trimesh python parts/vehicles/inside/cascais/walk.py    seconds, no page. Is every place of `walk` in inside.json free, on the floor and connected with the others?"""
import json, pathlib, numpy as np, trimesh, shapely
from shapely.geometry import box, MultiPoint
H = pathlib.Path(__file__).parent; J = json.loads((H / 'inside.json').read_text()); T = trimesh.load(H.parents[1] / 'cache/inside/cascais/placed.glb').to_geometry().triangles; FL = np.array(J['floors']); floor = lambda z: FL[np.maximum(np.searchsorted(FL[:, 0], z, 'right') - 1, 0), 1]
def cut(t, r, lo, hi):
    """the part of a triangle between two heights over the floor, seen from above"""
    P = np.c_[t[:, 0], t[:, 2], r]
    for s, l in ((1, lo), (-1, -hi)):
        Q = []
        for A, B in zip(P, np.roll(P, -1, 0)):
            a, b = s * A[2] - l, s * B[2] - l
            if a >= 0: Q.append(A)
            if a * b < 0: Q.append(A + (B - A) * a / (a - b))
        P = np.array(Q)
        if not len(P): return None
    return MultiPoint(P[:, :2]).convex_hull
rel = T[:, :, 1] - np.interp(T[:, :, 2], FL[:, 0] + .25, FL[:, 1]); near = (rel.max(1) > .08) & (rel.min(1) < 1.75); U = shapely.union_all([g.buffer(.001) for g in (cut(t, r, .08, 1.75) for t, r in zip(T[near], rel[near])) if g is not None])
R = [box(*r) for r in J['walk']]; bad = []
for r, g in zip(J['walk'], R):
    d = g.distance(U); print(r, f'{d * 100:.0f} cm free'); bad += [f'{r}: only {d * 100:.0f} cm'] if d < .19 else []
    P = np.array(np.meshgrid(np.linspace(r[0], r[2], 5), np.linspace(r[1], r[3], 9))).reshape(2, -1).T; o = np.c_[P[:, 0], floor(P[:, 1]) + 1, P[:, 1]]; hit = trimesh.Trimesh(*[T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)], process=False).ray.intersects_first(o, np.tile([0, -1., 0], (len(o), 1))); h = [abs(T[i, 0, 1] - (y - 1)) if i >= 0 else 9 for i, y in zip(hit, o[:, 1])]; bad += [f'{r}: no floor in {sum(q > .08 for q in h)} places'] if max(h) > .08 else []
near = trimesh.proximity.ProximityQuery(trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))); E = np.array([[x, floor(z) + 1.62, z] for r in J['walk'] for x in np.linspace(r[0], r[2], 7) for z in np.arange(r[1], r[3] + .01, .1)]); D = near.on_surface(E)[1]; print('eye of who stands: nearest thing', D.min().round(3), 'm at', E[D.argmin()].round(2)); bad += [f'eye only {D.min():.2f} m from something'] if D.min() < .14 else []      # as check/headroom.py
done, todo = {0}, [0]
while todo: i = todo.pop(); new = [k for k in range(len(R)) if k not in done and R[k].intersects(R[i])]; done |= set(new); todo += new
bad += [f'{J["walk"][k]}: not connected' for k in range(len(R)) if k not in done]; print('\n'.join(['BAD'] + bad) if bad else 'walk ok'); raise SystemExit(bool(bad))
