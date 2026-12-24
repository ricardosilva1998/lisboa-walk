# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can you walk everywhere? Flood fill over the floor with a body of .3 m radius between walls, houses and posts, kerbs up to .3 m; every way out must hang together. ~5 s.
uv run -q --with numpy --with shapely --with scipy --with pillow python ways.py [--draw]"""
import json, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import LineString, Point, Polygon, unary_union
HERE = pathlib.Path(__file__).resolve().parent; read = lambda n: json.loads((HERE / 'data' / n).read_text()); S = .25
OUT = dict(rossio_west=(-46, 107), rossio_station=(-61, 97), theatre_back=(0, 134), sao_domingos=(29.5, 132), avenida_west=(-195, 403), avenida_garden_w=(-171, 403), avenida_middle=(-161, 403), avenida_garden_e=(-140, 403), avenida_east=(-117, 403), obelisk_island=(-125, 245), station_doors=(-84, 105))
if __name__ == '__main__':
    F, T, H, A = read('floor.json'), read('things.json'), read('houses.json'), read('map.json')['areas']; O = Polygon(F['outline']); x0, y0, x1, y1 = O.bounds; x, y = np.meshgrid(np.arange(x0, x1, S), np.arange(y0, y1, S)); d = np.load(HERE / 'cache/height.npz'); z = [nd.map_coordinates(a, [(x - d['corner'][0]) / d['corner'][2], (y - d['corner'][1]) / d['corner'][2]], order=1, mode='nearest') for a in d['z']]; z = np.where(shapely.contains_xy(Polygon(d['upper']), x, y), z[1], z[0]); stair = Polygon(d['stair'])
    from place_json import BUILT
    solid = [LineString([w[:2], w[2:4]]).buffer(.3) for w in T['walls']] + [Point(p[:2]).buffer(p[2] + .3) for p in T['posts']] + [LineString([h['a'], h['b']]).buffer(.3) for h in H] + [Polygon(A[i]['ring']).buffer(.25) for i in BUILT if A[i]['tags'].get('building') not in (None, 'roof')]
    # shortcut: the holes of the stairs are closed here; walking down them is tested in the browser
    hole = [LineString(o['line']).buffer(o['half'] + .3, cap_style='flat') for o in F['open'].values()]; free = shapely.contains_xy(O, x, y) & ~shapely.contains_xy(unary_union(solid + hole), x, y); gy, gx = np.gradient(z, S); steep = np.hypot(gx, gy); free &= (steep < .6) | shapely.contains_xy(stair.buffer(.6), x, y); steep[shapely.contains_xy(stair.buffer(.6), x, y)] = 0
    lab, n = nd.label(free); size = np.bincount(lab.ravel()); size[0] = 0; main = size.argmax(); at = lambda p: lab[int(round((p[1] - y0) / S)), int(round((p[0] - x0) / S))]
    # every open edge of the outline (no house on it) that a person fits through must touch the main area
    ring = O.exterior; E = np.array([ring.interpolate(s).coords[0] for s in np.arange(0, ring.length, .5)]); block = unary_union(solid); openings = []; run = []
    grown = nd.binary_dilation(lab == main, iterations=5); ok = lambda p: grown[min(int((p[1] - y0) / S), lab.shape[0] - 1), min(int((p[0] - x0) / S), lab.shape[1] - 1)]
    for p in [*E, None]:
        if p is not None and block.distance(Point(p)) > .1 and not any(Polygon(A[k]['ring']).buffer(.4).contains(Point(p)) for k in A if 'building' in A[k]['tags'] and A[k]['tags']['building'] != 'roof'): run.append(p); continue
        if len(run) > 4: openings.append((np.mean(run, 0).round(1).tolist(), len(run) / 2, bool(np.mean([ok(q) for q in run]) > .3)))
        run = []
    q, m = nd.label(nd.binary_dilation((steep > .22) & (lab == main), iterations=4)); print('steeper than 22 %:', [([round(float(v)) for v in (x[q == i].mean(), y[q == i].mean())], round(float(steep[(q == i) & (lab == main)].max()), 2), round(int(((q == i) & (steep > .22) & (lab == main)).sum()) / 16, 1)) for i in range(1, m + 1)])
    bad = [k for k, p in OUT.items() if at(p) != main]; print('walkable', round(size[main] / 16), 'm2; steepest used', round(float(steep[lab == main].max()), 2), 'at', (x.ravel()[(steep * (lab == main)).argmax()].round(1), y.ravel()[(steep * (lab == main)).argmax()].round(1)))
    for o in openings: print('way out' if o[2] else 'CLOSED ', *o[:2])
    print('separate pieces over 20 m2:', [(round(size[i] / 16), [round(float(v), 0) for v in (x[lab == i].mean(), y[lab == i].mean())]) for i in np.argsort(-size)[1:8] if size[i] > 320])
    if '--draw' in sys.argv:
        from PIL import Image
        c = np.zeros((*lab.shape, 3), 'u1') + 40; c[lab > 0] = (200, 60, 60); c[lab == main] = (120, 200, 120); Image.fromarray(c[::-1]).save(HERE / 'cache/ways.png')
    assert not bad, bad
