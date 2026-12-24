# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""No paving stands up. Our ground (place.py): no triangle steeper than stairs and taller than a kerb. The pieces along the border (slivers.py): no corner further than 35 cm above or below our nearest ground.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/steep.py  -> ends with 1 when one is found"""
import pathlib, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'cais_do_sodre'), str(HERE.parents[1] / 'far')]
import tiles
KINDS = tiles.INDEX['kinds']; q = np.load(HERE / 'cache/ground.npz'); T, K = q['T'].astype(float), q['K']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); slope = np.hypot(n[:, 0], n[:, 1]) / np.maximum(np.abs(n[:, 2]), 1e-9)
side = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); tall = np.linalg.norm(n, axis=1) / side; bad = (slope > .8) & (tall > .2) & (K != KINDS.index('block')); print('ground', len(T), 'triangles,', bad.sum(), 'stand up'); [print('  ', KINDS[K[i]], 'slope %.1f, %.2f m tall' % (min(slope[i], 999), tall[i]), T[i].round(2).tolist()) for i in np.flatnonzero(bad)[:30]]
flat = np.abs(n[:, 2]) > 2e-3; G, n = T[flat], n[flat]; P = shapely.polygons(G[:, :, :2]); tree = shapely.STRtree(P)
q = np.load(HERE / 'cache/slivers.npz'); S = q['T'].astype(float); v = S.reshape(-1, 3); at = shapely.points(v[:, :2]); j = tree.nearest(at); c = shapely.get_coordinates(shapely.shortest_line(P[j], at))[::2]; off = (v[:, 2] - G[j, 0, 2] + ((c - G[j, 0, :2]) * n[j, :2]).sum(1) / n[j, 2]).reshape(-1, 3)
w = np.flatnonzero(np.abs(off).max(1) > .35); print('slivers', len(S), 'triangles,', len(w), 'off our ground, most %.2f m' % np.abs(off).max()); [print('  ', KINDS[q['K'][i]], off[i].round(2).tolist(), S[i].round(2).tolist()) for i in w[:30]]
sys.exit(bool(bad.sum() + len(w)))
