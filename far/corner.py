# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground at Alvalade's north east corner, where Rua Professor Moniz Pereira goes in under the forecourt -> data/corner-alvalade.json (small.py puts it into the small city's hide.json, build.py reads "calm" and "edges").
The street as the scan sees it, one straight wall along the forecourt and one across the passage, level pavement behind both.
uv run -q --with numpy --with scipy --with pyproj --with "shapely>=2.1" python far/corner.py"""

import json, os, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd

HERE = pathlib.Path(__file__).resolve().parent
S = HERE / "cache/small/alvalade/far"
sys.path[:0] = [str(S), str(S / "../city")]
os.chdir(S)
from osm import load
from ground import sample

L = load()[4]
top, ground = np.load("cache/top.npy"), np.load("cache/ground.npz")["z"]
seam = np.array(json.loads((S / "../parts/alvalade/seam.json").read_text()), float)
edge = lambda p: float(seam[np.argmin(np.hypot(*(seam[:, :2] - p).T)), 2]) - 0.12  # the forecourt's height along its border, without the kerb that is added later
road = []
for i in (142957178, 115232189, 336198362):
    p = shapely.get_coordinates(shapely.segmentize(L[i], 1))
    p = p[(p[:, 1] < 5712) & (p[:, 1] > 5665)]  # nearer to the passage the scan sees the forecourt above
    if not len(p):
        continue
    z = nd.gaussian_filter1d(nd.median_filter(sample(top, *p.T), 9, mode="nearest"), 3, mode="nearest")
    road += [[*q, h] for q, h in zip(p.tolist(), z)]
road = np.array(road)


def street(p):  # level from wall to wall: the height of the roads at the same place along them
    d = np.hypot(*(road[:, :2] - p).T)
    d = np.where(d <= np.sort(d)[7], 1 / np.maximum(d, 0.5) ** 3, 0)
    return float((d * road[:, 2]).sum() / d.sum())


C0, N0 = (-23.55, 5659.32), (-33.2, 5687.45)  # the forecourt's border: has one height only, so the wall stands 0.7 m in front of it
C, M, N, E = (-22.875, 5659.5), (-27.6875, 5673.5625), (-32.5, 5687.625), (-1.5, 5663.0)  # corner, middle and north end of the wall along the forecourt, east end of the one across the passage. On sixteenths of a metre, as build.py rounds, and no more points than bends: flat faces
F, G = (4.5, 5664.3125), (9.0, 5665.3125)  # where it runs out in the building site
R = [C, E, F, G, (3, 5671), (-7, 5672), (-11, 5682), (-10.5, 5690), (-6, 5696), (-8, 5703), (-30.7, 5703), (-31.0, 5690), N]
south = [(C, edge(C)), (C0, edge(C0)), ((-16.2, 5650.9), edge((-16.2, 5650.9))), ((-9.6, 5643.3), edge((-9.6, 5643.3))), ((-2, 5642), 72.6), ((4, 5645), 72.1), ((9, 5648), 70.6), (G, 69.9), (F, 71.4), (E, 72.7), ((3, 5655), 71.9), ((-4, 5652), 72.65)]
n = np.array([0.946, 0.324])  # away from the forecourt
west = [C, N, tuple(np.array(N) - n * 5.7), tuple(np.array(C) - n * 5.7)]
grid = [(x, y) for x in np.arange(-36, 12, 1.5) for y in np.arange(5656, 5706, 1.5)]
calm = [
    {"outline": R, "points": [[*p, round(street(p), 3)] for p in grid + R]},
    {"outline": [q for q, _ in south[:10]], "points": [[*q, h] for q, h in south], "paved": [C, C0, (-16.2, 5650.9), (-9.6, 5643.3), (-2, 5642), (4, 5645), (6.3, 5647), E]},
    {"outline": west, "points": [[*q, edge(q)] for q in west], "paved": west},
]
# south east corner (26 December): between the ramp up to the forecourt and the end of Rua Professor Moniz Pereira, which really goes in under it at 69.5, a trench 4 m deep was left in the grass where the border's height had been carried only half way. Our stadium has no passage there, so: an even bank from the border (its heights) to the street, tied to the good ground on both sides
trench = [(-55, 5460.4, 73.8), (-48.5, 5464.5, 73.75), (-45.5, 5461, 72.75), (-46.5, 5457, 71.8), (-47.5, 5452.5, 70.45), (-48.5, 5449.5, 69.75), (-50.5, 5448.5, 70.1), (-53, 5448.5, 70.8), (-54, 5450.5, 71.6), (-54, 5452, 72.4), (-54, 5454, 72.95), (-54, 5457, 73.45)]
calm.append({"fine": True, "late": True, "outline": [q[:2] for q in trench], "points": trench})
walls = [
    {"line": [N, M, C], "top": [edge(q) for q in (N, M, C)], "foot": [street(q) for q in (N, M, C)], "high": "r"},
    {"line": [C, E, F, G], "top": [edge(C), 72.7, 71.4, 69.9], "foot": [street(C), street(E), 69.7, 69.7], "high": "r"},
]
(HERE / "data/corner-alvalade.json").write_text(json.dumps({"calm": calm, "edges": walls}))
print("street", [(round(q[1]), round(street(q), 2)) for q in ((-29, 5700), (-29, 5690), (-27, 5680), (-22, 5670), (-15, 5662))])
for q in walls:
    print("wall top - foot", np.round(np.subtract(q["top"], q["foot"]), 1).tolist())
