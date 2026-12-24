# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The water's edge from the Praça do Comércio to Santa Apolónia as lines for everybody -> edge.json: `edge` (top of the wall, from the map) and `border` (3 m inland: up to here the river session builds, behind it the neighbour), each point [x, y, z of the paving, laser].
uv run -q --with shapely --with rasterio --with pyproj --with numpy python parts/river/quay/edge.py      (map data: far/cache/, not in git)"""
import glob, json, pathlib, sys
from math import cos, radians, sin
from shapely.geometry import LineString, Point
from shapely.ops import linemerge, substring
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(ROOT / 'tools')]
from height import height
B = radians(341.9)
def xy(la, lo): e, n = (lo + 9.13937) * 111320 * cos(radians(38.713798)), (la - 38.713798) * 111000; return e * cos(B) - n * sin(B), e * sin(B) + n * cos(B)
N, W, river = {}, {}, None
for f in glob.glob(str(ROOT / 'far/cache/osm-*.json')) + [str(ROOT / 'far/cache/riverside.json')]:
    for e in json.load(open(f))['elements']:
        if e['type'] == 'node' and 'lat' in e: N[e['id']] = xy(e['lat'], e['lon'])
        elif e['type'] == 'way': W[e['id']] = e['nodes']
        elif e['id'] == 22661194: river = e
L = [LineString([N[n] for n in W[m['ref']] if n in N]) for m in river['members'] if m['ref'] in W and sum(n in N for n in W[m['ref']]) > 1]
M = linemerge(L); shore = min(getattr(M, 'geoms', [M]), key=lambda g: g.distance(Point(106, -825)) + g.distance(Point(1638, -389)))
if shore.project(Point(106, -825)) > shore.project(Point(1638, -389)): shore = LineString(shore.coords[::-1])
def withz(g, back):      # height of the paving: laser, `back` metres inland of the line
    b = g.offset_curve(back); q = [b.interpolate(b.project(Point(p))) for p in g.coords]; g_, top = height([p.x for p in q], [p.y for p in q]); z = [t if g < -8.5 and -7.6 < t < -6 else g for g, t in zip(g_, top)]      # the ground model leaves the moles out
    return [[round(x, 2), round(y, 2), round(float(h), 2)] for (x, y), h in zip(g.coords, z)]
# corners, west to east: the wall of the square, the mole's root, its inner side, the dock's inner corner in the east, the quay's corner, its end, Santa Apolonia
STOPS = [('ferry_station', (106.1, -825.3)), ('mole_west', (347.9, -920.6)), ('dock', (371.3, -899.7)), ('mole_east', (647.2, -851.8)), ('cruise', (686.7, -899.3)), ('santa_apolonia', (1638.1, -388.4)), (None, (2400, 56))]
out = {}
for (name, a), (_, b) in zip(STOPS, STOPS[1:]):
    s, t = shore.project(Point(a)), shore.project(Point(b)); assert t > s, name
    g = substring(shore, s, t).simplify(.3); c = g.offset_curve(3).simplify(.3); assert c.geom_type == 'LineString', name
    out[name] = dict(edge=withz(g, 2), border=withz(c, .5)); print(name, f'{g.length:.0f} m', len(g.coords), 'points, z', min(p[2] for p in out[name]['edge']), 'to', max(p[2] for p in out[name]['edge']), g.coords[0], g.coords[-1])
(HERE / 'edge.json').write_text(json.dumps(out).replace('"edge"', '\n "edge"').replace('"border"', '\n "border"').replace('}, "', '},\n"') + '\n')
