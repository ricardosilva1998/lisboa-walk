# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The grass ditch along the platform of the Estádio da Luz -> data/corner-luz.json (small.py puts it into the small city's hide.json, build.py reads "calm").
The scan shows it 170 m long, 6 to 8 m wide and up to 3 m deep; the level verge of the slip road filled it piece by piece and the rest stood there as a pit with stone sides (26 December). Here the scan itself, a little smoother so that it stays a bank and no wall, running out over 12 m at both ends.
uv run -q --with numpy --with scipy --with pyproj --with "shapely>=2.1" python far/ditch.py"""

import json, os, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd

HERE = pathlib.Path(__file__).resolve().parent
S = HERE / "cache/small/luz/far"
sys.path[:0] = [str(S), str(S / "../city")]
os.chdir(S)
from osm import load
from ground import sample

L = load()[4]
scan = np.load("cache/ground.npz")["z"]
O = shapely.LineString(json.loads((HERE.parent / "parts/luz/place.json").read_text())["outline"])
A, B = (O.project(shapely.Point(p)) for p in ((-2521, 5320), (-2434, 5192)))  # both ends, seen in the scan
soft = nd.gaussian_filter(scan, 1.3)
axis = []
for s in np.linspace(A, B, 58):  # the lowest point of the scan within 12 m outside the platform, every 3 m
    p, q = (np.array(O.interpolate(s + d).coords[0]) for d in (-1, 1))
    o = np.array([(q - p)[1], -(q - p)[0]]) / np.hypot(*(q - p))
    o = -o if shapely.Polygon(O.coords).contains(shapely.Point((p + q) / 2 + o)) else o
    line = (p + q) / 2 + o * np.arange(1, 12.1, 0.5)[:, None]
    axis.append(line[np.argmin(sample(soft, *line.T))])
axis = shapely.LineString(np.column_stack([nd.gaussian_filter1d(nd.median_filter(c, 5, mode="nearest"), 1.5, mode="nearest") for c in np.array(axis).T]))
slip = L[23780269].buffer(6.5)  # the slip road keeps its own level
area = max(shapely.get_parts(axis.buffer(6.5).difference(slip).difference(shapely.Polygon(O.coords).buffer(0.3))), key=lambda g: g.area).simplify(0.2)
x0, y0, x1, y1 = area.bounds
X, Y = np.meshgrid(np.arange(x0 - 1, x1 + 1.5, 1.0), np.arange(y0 - 1, y1 + 1.5, 1.0))
P = np.column_stack([X.ravel(), Y.ravel()])
P = P[shapely.dwithin(area, shapely.points(P), 1.5)]
along = shapely.line_locate_point(axis, shapely.points(P))
z = sample(soft, *P.T)
top = sample(nd.maximum_filter(soft, 15), *P.T)  # the ground on both sides
t = np.clip(np.minimum(along, axis.length - along) / 12, 0, 1)
z = np.minimum(top, z) * t + (1 - t) * np.minimum(top, 77.0)
# north of it a grass bank 3 m high between the slip road and the car park; the scan's ground has a gap in it (its highest points stand at 77), of which a stone pyramid was left. Closed from bank to bank: foot, crest, crest, foot from south to north
rows = [(5346, (-2527, 74.1), (-2520, 76.4), (-2517.5, 75.8), (-2513.5, 75.0)), (5352, (-2527, 73.9), (-2521, 76.5), (-2518.5, 76.3), (-2514, 73.8)), (5368, (-2526.5, 73.3), (-2521, 76.5), (-2518.5, 76.3), (-2514, 73.7)), (5374, (-2526.5, 73.0), (-2520.5, 76.2), (-2516, 75.9), (-2513, 74.1))]
bank = [(x, y, h) for y, *r in rows for x, h in r]
ring = [bank[k][:2] for k in (0, 1, 2, 3, 7, 11, 15, 14, 13, 12, 8, 4)]
ditch = {"fine": True, "outline": np.round(area.exterior.coords[:-1], 3).tolist(), "points": np.round(np.column_stack([P, z]), 3).tolist()}
(HERE / "data/corner-luz.json").write_text(json.dumps({"calm": [ditch, {"fine": True, "late": True, "outline": ring, "points": bank}], "edges": []}))
from scipy.interpolate import LinearNDInterpolator

g = LinearNDInterpolator(P, z)(X, Y)
print(f"ditch {axis.length:.0f} m long, {area.area:.0f} m2, up to {(top - z).max():.1f} m deep, steepest {np.nanmax(np.hypot(*np.gradient(g))):.2f} (build.py makes a wall of ground over 0.8)")
