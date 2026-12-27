# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Overhead wires of Rua do Alecrim, which the photos show (geo-098, cais-do-sodre 389, 684) -> data/overhead.json: [[x, y, z], ...] a wire, drawn as thin lines by near.js.
Contact wire 5.6 m over both tracks, a cross wire from house to house every 26 m. uv run -q --with numpy --with pillow --with "shapely>=2.1" python parts/alecrim/overhead.py"""
import json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'kerb/trial')); from floor import floor
A, B, TRACKS = np.array([-519.0, -485.0]), np.array([-425.7, -272.8]), (-2.15, 1.25)      # upper street, tracks in metres left of its middle line
T = np.concatenate([v for k, v in floor('alecrim').items() if 'asphalt' in k or 'sett' in k]); tree = shapely.STRtree(shapely.polygons(T[:, :, :2]))
def z(p):
    i = tree.query(Point(p), predicate='dwithin', distance=.3); assert len(i), p; t = T[i[0]]; return float(np.linalg.solve(np.c_[t[:, :2], np.ones(3)], t[:, 2]) @ [*p, 1])
houses = [(LineString([f['a'], f['b']]), f['top']) for p in ('alecrim', 'chiado', 'sao_carlos') for f in json.loads((HERE.parent / p / 'data/houses.json').read_text())]
long = np.hypot(*(B - A)); d = (B - A) / long; n = np.array([-d[1], d[0]]); at = lambda s, o: A + d * s + n * o; out = []; inside = [s for s in np.arange(0, long, 1.) if len(tree.query(Point(at(s, 0)), predicate='dwithin', distance=.3)) and len(tree.query(Point(at(s, TRACKS[1])), predicate='dwithin', distance=.3))]; end = max(inside) - 1
hold = []
for s in np.arange(6, end, 26):
    ends = []
    for k in (1, -1):
        ray = LineString([at(s, 0), at(s, k * 14)]); hits = [(ray.project(ray.intersection(l)), top) for l, top in houses if ray.intersects(l) and ray.intersection(l).geom_type == 'Point']
        if hits and min(hits)[1] > z(at(s, 0)) + 8: ends.append(k * min(hits)[0])
    if len(ends) == 2: h = z(at(s, 0)); hold.append(s); out.append([[*at(s, ends[0]), h + 7.4], *[[*at(s, o), h + 5.75] for o in sorted(TRACKS, reverse=True)], [*at(s, ends[1]), h + 7.4]])
for o in TRACKS: out.append([[*at(s, o), z(at(s, o)) + 5.6] for s in [inside[0], *hold, end]])
print(hold); assert len(hold) >= 4 and all(4.8 < p[2] - z(p[:2]) < 9 for w in out[-2:] for p in w), 'wires not over the street'
(HERE / 'data/overhead.json').write_text(json.dumps([[[round(float(v), 2) for v in p] for p in w] for w in out], separators=(',', ':'))); print(len(hold), 'cross wires,', len(out), 'wires')
