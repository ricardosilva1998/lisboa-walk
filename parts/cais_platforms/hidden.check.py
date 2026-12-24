# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the simple city that disappears round the station (whole triangles, by their middles) and that no place draws again: there one sees the river through the ground. After a new city build or a new outline.
uv run -q --with "numpy<2.3" --with shapely --with scipy --with pyproj --with rasterio python -W ignore parts/cais_platforms/hidden.check.py [more places that are loaded]"""
import json, pathlib, sys, numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(ROOT / 'cais_do_sodre')); import tiles
from glbfloor import tris
PLACES = ['cais_do_sodre', 'cais_platforms', 'cais_ferry', *sys.argv[1:]]; B = (-1030, -680, -700, -540)
def gaps():
    """-> [(polygon, kind, triangles that cover it)]"""
    J = {p: json.loads((ROOT / p / 'place.json').read_text()) for p in PLACES}; T, K, *_ = tiles.read(B); T = T.astype(float); m = T.mean(1)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = np.abs(n[:, 2]) > 1e-3; gone = np.zeros(len(T), bool)
    for j in J.values():
        for q in [j['outline'], *j.get('hide', [])]: gone |= shapely.contains_xy(shapely.make_valid(Polygon(q)), m[:, 0], m[:, 1])
    P = shapely.polygons(T[:, :, :2]); ours = [Polygon(j['outline']).buffer(0) for j in J.values()]; draw = []
    for p in PLACES:      # what the light version draws near the ground: it is there before the full one
        for f in ('far', 'floor') if p != 'cais_platforms' else ('far',):
            if (ROOT / p / f'{f}.glb').exists(): X = np.concatenate([t for _, t in tris(str(ROOT / p / f'{f}.glb'), lambda m: True)]); c = X.mean(1); X = X[(c[:, 0] > B[0] - 9) & (c[:, 0] < B[2] + 9) & (c[:, 1] > B[1] - 9) & (c[:, 1] < B[3] + 9) & (X[..., 2].max(1) < -5.4)]; draw += [q for q in shapely.polygons(X[:, :, :2].astype(float)) if q.area > 1e-6]
    there = unary_union([*draw, *P[flat & ~gone]]).buffer(.02); lost = unary_union(list(P[flat & gone])).difference(there).difference(unary_union(ours).buffer(.02)).buffer(-.02).buffer(.02); out = [g for g in getattr(lost, 'geoms', [lost]) if g.area > .05 and shapely.box(B[0] + 12, B[1] + 12, B[2] - 12, B[3] - 12).contains(g)]
    return out, T[flat & gone], K[flat & gone]
if __name__ == '__main__':
    g, *_ = gaps(); print('open patches', len(g), 'm2', round(sum(q.area for q in g), 1))
    for q in sorted(g, key=lambda q: -q.area)[:20]: print(round(q.area, 2), [round(v, 1) for v in q.bounds])
