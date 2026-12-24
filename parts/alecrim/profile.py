# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights along the streets' middles: map line, laser and the simple city's own ground. uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/alecrim/profile.py"""
import pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'far'), str(ROOT / 'tools')]
from height import height
X = np.load(ROOT / 'far/cache/mesh.npz')['X'].astype(float); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2]; X = X[np.abs(n) > 1e-3]
S = {'alecrim': [(-543, -526), (-506, -440), (-474, -363), (-443, -290), (-437, -272)], 'flores': [(-590, -530), (-560, -486), (-530, -430), (-497, -350), (-481, -310), (-466, -270)], 'sao paulo': [(-590, -540), (-640, -498), (-700, -444), (-740, -400), (-775, -375), (-800, -360)], 'west side square': [(-645, -520), (-690, -470), (-720, -420)]}
for k, l in S.items():
    L = LineString(l); p = np.array([L.interpolate(s).coords[0] for s in np.arange(0, L.length, 10)]); g, s = height(*p.T)
    t = shapely.STRtree(shapely.polygons(X[:, :, :2])); print(k)
    for q, a, b in zip(p, g, s):
        c = [round(float(np.linalg.solve(np.c_[X[i][:, :2], np.ones(3)], X[i][:, 2]) @ [*q, 1]), 2) for i in t.query(shapely.Point(q), predicate='within')]; print('  %6.0f %6.0f laser %6.2f top %6.2f simple %s' % (*q, a, b, c))
