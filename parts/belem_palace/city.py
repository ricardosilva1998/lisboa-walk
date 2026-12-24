# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The city's own houses (with address) and trees (with species) here -> data/plots.json, data/trees.json; heights from the laser.   ../belem_river/run.sh ../belem_palace/city.py"""
import sys; sys.path.insert(0, 'parts/belem_river')
import collections, json, shapely
from shapely.geometry import Polygon
from osm import ROOT, xy
from shapes import HERE, Z, heights
def read(f): return json.loads((ROOT / f'far/cache/city-{f}-west.json').read_text())
def houses(box):
    out = []
    for h in read('houses'):
        if not h.get('geometry'): continue
        r = [[round(v, 2) for v in xy(la, lo)] for lo, la in h['geometry']['rings'][0]]; p = Polygon(r).buffer(0)
        if p.area > 4 and box.contains(p.centroid): g, t = heights(p, min(1.5, p.area**.5/6)); out.append(dict(id=h['attributes']['COD_SIG'], address=h['attributes']['MORADA'], ring=r, area=round(p.area), foot=g, top=t))
    return out
def trees(box):
    out = []
    for t in read('trees'):
        if not t.get('geometry'): continue
        x, y = xy(t['geometry']['y'], t['geometry']['x'])
        if not box.contains(shapely.Point(x, y)): continue
        i, j = int(round(y + 260)), int(round(x + 5780)); assert i >= 2 and j >= 2      # the grid ends at y -260, x -5780: a negative row would wrap round
        g = float(Z['ground'][i, j]); top = float(Z['top'][max(i-2, 0):i+3, max(j-2, 0):j+3].max()); out.append(dict(x=round(x, 1), y=round(y, 1), z=round(g, 1), h=round(top - g, 1), kind=t['attributes']['ESPECIE_VA'], pap=t['attributes']['PAP'], where=t['attributes']['LOCAL']))
    return out
if __name__ == '__main__':
    B = shapely.box(-5765, -250, -5305, 125); H, T = houses(B), trees(B)
    for n, d in (('plots', H), ('trees', T)): (HERE / f'data/{n}.json').write_text('[\n' + ',\n'.join(json.dumps(v, ensure_ascii=False, separators=(',', ':')) for v in d) + '\n]\n')
    for h in sorted(H, key=lambda h: -h['area']): c = Polygon(h['ring']).centroid; print(h['id'], h['address'], h['area'], 'm2', round(c.x), round(c.y), 'foot', h['foot'], 'top', h['top'])
    print(len(T), 'trees'); [print(n, k, 'height', sorted(t['h'] for t in T if t['kind'] == k)[len([t for t in T if t['kind'] == k])//2]) for k, n in collections.Counter(t['kind'] for t in T).most_common()]
