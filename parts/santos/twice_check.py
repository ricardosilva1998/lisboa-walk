# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Simple houses the page keeps (their middle is in no place) though one of our buildings stands in them: they stick through its walls.     ./run.sh twice_check.py"""
import sys, json
import shapely, floors, outline, numpy as np
from shapely.geometry import Polygon
from importlib import util
def twice(gone):      # gone: outlines whose simple houses the page takes away -> [(id, middle, m2 inside ours, m2 of all)]
    s = util.spec_from_file_location('city_tiles', outline.P / 'cais_do_sodre/tiles.py'); t = util.module_from_spec(s); s.loader.exec_module(t); b = floors.OUT.buffer(60).bounds; M = t.read(b)[2]
    M = {i: m[0] for i, m in M.items() if not any(g.contains(shapely.Point(m[0])) for g in gone)}; ours = shapely.union_all(list(floors.HOUSE.values())); r = []
    for i, T in t.houses(set(M), b).items():
        q = shapely.polygons(T[:, :, :2]); f = shapely.union_all(q[shapely.area(q) > .01], grid_size=.01); a = f.intersection(ours).area
        if a > 1: r.append((i, M[i], round(a, 1), round(f.area, 1)))
    return r
if __name__ == '__main__':
    gone = []
    for k in ('santos', 'cais_do_sodre', 'cais_platforms', 'cais_ferry', 'rocha'): d = json.loads((outline.P / k / 'place.json').read_text()); gone += [Polygon(h).buffer(0) for h in [d['outline'], *d.get('hide', [])]]
    r = twice(gone); print(*r, sep='\n'); print('twice:', len(r)); sys.exit(len(r) > 0)
