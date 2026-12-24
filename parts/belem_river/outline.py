# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our outline against the neighbours' real ones -> data/outline.json, place.json.     ./run.sh outline.py
North: on the pavement 1.5 m behind the north kerb of Avenida da Índia (read from the city's asphalt); east: the line (-4943, -426) to (-4925.77, -372.09) of parts/junqueira; west: exactly on the lines of CCB and Padrão;
MAAT: its west edge, and its own kerb line ROAD(u) along the avenue (asked 23 December, parts/maat/quay.py); south: foot of the bank, 9 m outside the map's coastline."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from osm import line
from study import HERE, outlines
COAST = [p for p in line(437777688) if -5998 < p[0] < -5376]
NORTH = [(-6012.0, -197.3), (-5737, -221.4), (-5704, -224.0), (-5671, -227.3), (-5550, -236.9), (-5528, -239.1), (-5495, -243.6), (-5440, -253.5), (-5385, -265.2), (-5143, -322.9), (-5099, -332.9), (-5000, -351.5), (-4960, -356.6), (-4943, -358.9), (-4922.1, -360.7)]      # ends on the line of parts/junqueira
A = math.radians(17.6)
MAAT_SEAM = [[-5377.2, -423.7], [-5375.2, -423.7], [-5375.2, -422.4], [-5376.2, -422.4], [-5344.7, -323.2], [-5345.3, -323.0]]      # their floor begins up to 11 cm east of the common line: ours, which lies below it, counts there too (tools/waysout.mjs, 23 December); wide at the corner, where theirs is open (patch in floors.py)
def maat(u, v): return (-5250 + u*math.cos(A) + v*math.sin(A), -400 - u*math.sin(A) + v*math.cos(A))
ROAD = [(-114, 44.6), (-90, 47.6), (-50, 52), (-35, 53.8), (4, 58.2), (38, 61), (84, 65.5), (111, 68), (300, 68)]      # east of u 111 plainly v 68
# crest of the bank from the laser (parts/belem_river/study.py): 5 m inland of the coastline, the slab head and the ferry quay stand out of it
DOCK = [(-5987, -349), (-5976, -349), (-5925, -354), (-5917, -260), (-5989, -254), (-5989, -261), (-6018, -251), (-6040, -251)]      # river session's BASINS line, ours from the mouth round to Padrão's wall
def ours():
    P = outlines(); m = [maat(*q) for q in ROAD]; m[-1] = (-4943, -426)
    far = [(-5381.5, -438), (-5465, -431), (-5465, -438), (-5480, -437), (-5480, -430), (-5594, -418.5), (-5594, -427), (-5609, -426), (-5609, -417), (-5668, -412), (-5987, -384), (-5999, -378), (-6006, -366), (-6006, -356)]
    g = Polygon(NORTH + m[::-1] + [maat(-114, -73.5)] + far + [(-6026, -356), (-6040, -260), (-6040, -232.29), (-6012, -234.6)]); g = shapely.make_valid(g).difference(shapely.union_all([P['padrao'], P['ccb']]).buffer(.002, join_style='mitre')); return max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
BRIDGE = LineString([(-5512, -170.7), (-5521.8, -234.2), (-5525, -254)])      # the footbridge goes on north over the pavement to the coach museum; its strip and the round stair are ours
PONTOON = [(-5541.5, -419.5), (-5534.5, -420.5), (-5536.2, -434.4), (-5518.8, -436.0), (-5519.1, -445.4), (-5539.6, -444.2), (-5559.8, -442.5), (-5559.2, -432.8), (-5543.1, -433.8)]      # ferry pier, map way 155477766
def snap(g):
    """Along whole triangles of the simple city, except on the neighbours' lines: the page takes away those with their middle inside, so a straight edge leaves holes (as in parts/santos/outline.py)."""
    from importlib import util
    s = util.spec_from_file_location('city_tiles', HERE.parent / 'cais_do_sodre/tiles.py'); t = util.module_from_spec(s); s.loader.exec_module(t); X = t.read(g.buffer(60).bounds)[0]; q = shapely.polygons(X[:, :, :2]); k = shapely.area(q) > 1e-3; X, q = X[k], q[k]; c = X.mean(1); m = shapely.contains_xy(g, c[:, 0], c[:, 1])
    P = outlines(); u = shapely.union_all([P[k] for k in ('maat', 'ccb', 'padrao')]); land = shapely.union_all(q, grid_size=.01); mine = shapely.union_all(q[m], grid_size=.01); keep = g.difference(land.buffer(.02)).union(g.intersection(u.buffer(1.5)))      # beside a built neighbour the exact line stays
    g = mine.union(keep).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').difference(u.buffer(.002, join_style='mitre')); g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); return Polygon(g.exterior)
def strays():
    """The simple city's ground that MAAT's outline leaves over its river bank and jetties: hidden too."""
    from importlib import util
    s = util.spec_from_file_location('city_tiles', HERE.parent / 'cais_do_sodre/tiles.py'); t = util.module_from_spec(s); s.loader.exec_module(t); M = outlines()['maat']; south = Polygon([(-5377.2, -422.9), (-4982, -548), (-4990, -580), (-5386, -455)]); X = t.read(south.bounds)[0]; q = shapely.polygons(X[:, :, :2]); c = X.mean(1)
    k = shapely.contains_xy(south, c[:, 0], c[:, 1]) & ~shapely.contains_xy(M, c[:, 0], c[:, 1]) & (shapely.area(q) > 1e-3); h = shapely.union_all(q[k], grid_size=.01).buffer(.05, join_style='mitre'); return [[[round(a, 2) for a in p] for p in g.exterior.coords[:-1]] for g in getattr(h, 'geoms', [h]) if g.area > .5]
if __name__ == '__main__':
    strip = [BRIDGE.buffer(2.2, cap_style='flat'), Point(-5521.2, -230.7).buffer(6, 4)]; g = snap(ours().union(BRIDGE.buffer(3.2, cap_style='flat')).union(strip[1])); ring = [[round(a, 2) for a in q] for q in g.exterior.coords[:-1]]; assert Polygon(ring).is_valid and not g.interiors; (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/outline.json').write_text(json.dumps(ring))
    (HERE / 'place.json').write_text(json.dumps(dict(name='Belém riverside', add='addBelemRiver', outline=ring, floors=[[list(p) for p in PONTOON]] + [[[round(a, 2) for a in p] for p in s.exterior.coords[:-1]] for s in strip] + [MAAT_SEAM], hide=strays(), files=['belem_river/floor', 'belem_river/marks_far', 'belem_river/near', 'belem_river/things', 'boats/boats'])) + '\n'); P = outlines()
    print('area', round(g.area), 'm2,', len(ring), 'corners; overlap', {k: round(g.intersection(q).area) for k, q in P.items()}, 'gap to CCB', round(g.distance(P['ccb']), 3), 'Padrão', round(g.distance(P['padrao']), 3), 'maat corners', [tuple(round(v, 1) for v in maat(*q)) for q in ((-114, 44.6), (111, 68), (-114, -73.5))])
