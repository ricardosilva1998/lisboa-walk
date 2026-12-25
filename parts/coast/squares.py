# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which laser squares (DGT, 1 km, two files each: MDT = ground, MDS = top) the coast needs. Writes data/squares.json.
uv run -q --with numpy --with shapely --with pyproj --with rasterio python parts/coast/squares.py"""
import sys, pathlib; ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'far')]; import guard
import glob, json, re
import numpy as np, rasterio, shapely, shapely.ops
from shapely.ops import unary_union
import height, osm, math

def grid(x, y):   # our metres -> the scan's own grid (as tools/height.py)
    e, n = x * math.cos(height.B) + y * math.sin(height.B), -x * math.sin(height.B) + y * math.cos(height.B)
    return height.TO_GRID.transform(height.LON + e / (111320 * math.cos(math.radians(height.LAT))), height.LAT + n / 111000)
have = {}
for f in glob.glob(f'{height.DIR}/MDT-2m-*.tif'):
    with rasterio.open(f) as d: have[re.search(r'2m-(\d{6})', f)[1]] = d.bounds
b = have['112195']; ox, oy = b.left / 1000 - 112, b.bottom / 1000 - 195
for k, q in have.items(): assert abs(q.left / 1000 - ox - int(k[:3])) < .01 and abs(q.bottom / 1000 - oy - int(k[3:])) < .01, (k, q)   # name = east km, north km
def town(el):   # a municipality from the map: its outer border lines (Overpass, `out geom`) joined to a surface, in the scan's own grid
    lines = [shapely.LineString(np.c_[height.TO_GRID.transform([p['lon'] for p in m['geometry']], [p['lat'] for p in m['geometry']])]) for m in el['members'] if m['type'] == 'way' and m.get('role') != 'inner']
    m = shapely.ops.linemerge(lines) if len(lines) > 1 else lines[0]; rings = list(getattr(m, 'geoms', [m])); assert rings and all(q.is_ring for q in rings), 'border not closed: ' + el['tags']['name']; return unary_union([shapely.Polygon(q) for q in rings])      # Cascais also has 38 rocks in the sea
def squares(g, least=.01, own=False):   # names of the squares a shape touches, with the share of the square it covers
    q = g if own else shapely.transform(g, lambda p: np.c_[grid(p[:, 0], p[:, 1])]); x0, y0, x1, y1 = q.bounds; out = {}
    for i in range(int(x0 / 1000 - ox // 1) - 1, int(x1 / 1000 - ox) + 2):
        for j in range(int(y0 / 1000 - oy) - 1, int(y1 / 1000 - oy) + 2):
            c = shapely.box((i + ox) * 1000, (j + oy) * 1000, (i + 1 + ox) * 1000, (j + 1 + oy) * 1000)
            if (s := q.intersection(c).area / 1e6) > least: out[f'{i}{j}'] = round(s, 2)
    return out
if __name__ == '__main__':
    assert '112195' in squares(shapely.Point(0, 0).buffer(50), 0)
    _, P, W, T, L, A = osm.load('coast')
    road = unary_union([L[i] for i, t in T.items() if t.get('name') == 'Avenida Marginal'])
    shore = unary_union([L[i] for i, t in T.items() if t.get('natural') == 'coastline'])
    line = unary_union([road, shore.intersection(shapely.box(-27200, 4500, -23200, 7500))])   # the Marginal ends in Cascais: from there to Guia the shore
    first = road.intersection(shapely.box(-22350, 5300, -21350, 6500))
    want = {'first km, band 150 m beside the Marginal': first.buffer(150), 'first km, band 400 m (what the eye sees)': first.buffer(400), 'whole strip, band 150 m': line.buffer(150), 'whole strip, band 400 m': line.buffer(400), 'whole strip, 1 km': line.buffer(1000)}
    out = {}
    for name, g in want.items():
        s = squares(g); new = sorted(k for k in s if k not in have)
        out[name] = {k: s[k] for k in new}; print(f'{name}: {len(s)} squares, {len(new)} not here = {2 * len(new)} files, {2 * len(new)} MB\n  ', ' '.join(f'{k}({s[k]})' for k in new))
    (pathlib.Path(__file__).parent / 'data').mkdir(exist_ok=True); (pathlib.Path(__file__).parent / 'data/squares.json').write_text(json.dumps(out, indent=1))
    tops = {re.search(r'2m-(\d{6})', f)[1] for f in glob.glob(f'{height.DIR}/MDS-2m-*.tif')}; assert tops == set(have), sorted(tops ^ set(have))      # both files of every square are here
    f = pathlib.Path(__file__).parent / 'data/borders.json'      # Lisboa, Oeiras, Cascais: relations of OpenStreetMap, fetched 25 December 2026
    towns = {e['tags']['name']: town(e) for e in json.loads(f.read_text())['elements']}; towns['Oeiras and Cascais'] = towns['Oeiras'] | towns['Cascais']
    e, n = height.TO_GRID.transform(-9.1739, 38.67598); e2, _ = height.TO_GRID.transform(-9.1455, 38.6865); towns['south bank to the tolls'] = shapely.box(e - 1000, n - 300, e2, b.bottom - 1500)      # toll plaza (way 326146678), 1 km west of it, Cacilhas in the east, the river in the north
    res = {}
    for name, g in towns.items():
        s = squares(g, 0, own=True); new = {k: s[k] for k in sorted(s) if k not in have}; res[name] = new; print(f'{name}: {g.area / 1e6:.1f} km2, {len(s)} squares, {len(new)} not here = {2 * len(new)} files; {sum(v < .01 for v in new.values())} of them with less than 1 %'); assert abs(sum(s.values()) - g.area / 1e6) < .005 * len(s) + .01
    f.with_name('squares-municipalities.json').write_text(json.dumps(res, indent=1))
