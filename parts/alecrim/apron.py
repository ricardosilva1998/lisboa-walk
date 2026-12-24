# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""80 cm of road from our edge into Cais do Sodré, 8 mm under theirs (a flat strip was not enough: at a low angle one looked over it): the two grounds are cut differently and a slit showed the void (review 2, P1). After place.py; again when their ground changes.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/apron.py  -> cache/apron.npz"""
import json, pathlib, sys
import numpy as np
from shapely.geometry import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; CAIS = HERE.parent / 'cais_do_sodre'; sys.path[:0] = [str(CAIS), str(HERE.parents[1] / 'far')]
import tiles
read = lambda p: Polygon(json.loads((p / 'place.json').read_text())['outline']).buffer(0); R, C = read(HERE), read(CAIS)
G = np.load(HERE / 'cache/ground.npz'); T, K = G['T'].astype(float), G['K']; TC = np.load(CAIS / 'cache/ground.npz')['T0'].astype(float)
flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 2e-3; T, K = T[flat], K[flat]; mid = T[:, :, :2].mean(1); Q, kinds, border, high = [], [], 0, 0
for ring in [R.exterior]:
    at = [np.array(ring.interpolate(s).coords[0]) for s in np.arange(0, ring.length, .4)]
    for a, b in zip(at, at[1:] + at[:1]):
        if max(C.distance(Point(a)), C.distance(Point(b))) > .15 or np.hypot(*(b - a)) < .05: continue
        t = (b - a) / np.hypot(*(b - a)); n = np.array([t[1], -t[0]]); inside = [v for v in (n, -n) if C.contains(Point((a + b) / 2 + v * .3))]
        if len(inside) != 1: continue
        border += 1; m = inside[0]; i = np.array([a, b]) - m * .03; zi = tiles.heights(T, i) - .003; k = K[np.argmin(np.hypot(*(mid - i.mean(0)).T))]
        for far in (.25, .5, .8):                                        # 30 cm behind the line their own asphalt and setts meet with an open edge of 4 cm: closed from below too
            o = np.array([a - t * .2, b + t * .2]) + m * far;  # 20 cm longer: no wedge between two strips at a bend
            zo = tiles.heights(TC, o) - .008
            if not np.isfinite(np.r_[zi, zo]).all() or np.abs(zo - zi).max() > .15: high += far == .25; break      # no ground (a house) or a wall
            v = np.c_[np.r_[i, o[::-1]], np.r_[zi, zo[::-1]]]; Q.append(v if np.cross(v[1] - v[0], v[2] - v[0])[2] > 0 else v[::-1]); kinds.append(k); i, zi = o, zo
assert len(Q) > 100, 'the border to Cais do Sodré was not found'
np.savez_compressed(HERE / 'cache/apron.npz', Q=np.array(Q), K=np.array(kinds)); print('border', border, 'pieces of 40 cm, strips', len(Q), ', without ground or against a wall', high)
