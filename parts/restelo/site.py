# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees (kind, height) and houses (foot, roof) inside our outline, from the city's lists in far/cache and the laser -> data/site.json.
uv run -q --with numpy --with shapely python parts/restelo/site.py"""
import collections, json, math, pathlib
import numpy as np
from shapely.geometry import Point, Polygon
P = pathlib.Path(__file__).resolve().parent; C = P.parents[1]/'far/cache'; L = np.load(P/'data/laser.npz'); G, S, LX, LY = L['ground'], L['top'], L['x'], L['y']
B = math.radians(341.9)      # as in tools/height.py
def xy(lon, lat):
    e, n = (lon + 9.13937)*111320*math.cos(math.radians(38.713798)), (lat - 38.713798)*111000
    return round(e*math.cos(B) - n*math.sin(B), 1), round(e*math.sin(B) + n*math.cos(B), 1)
area = Polygon(json.loads((P/'place.json').read_text())['outline']); X, Y = np.meshgrid(LX, LY)
trees = []
for t in json.loads((C/'city-trees-west.json').read_text()):
    if not t.get('geometry'): continue
    p = xy(t['geometry']['x'], t['geometry']['y'])
    if area.contains(Point(p)):
        j, i = int(round((p[1]-LY[0])/2)), int(round((p[0]-LX[0])/2)); w = np.s_[j-1:j+2, i-1:i+2]
        trees.append({'x': p[0], 'y': p[1], 'z': round(float(G[j, i]), 1), 'h': round(float((S - G)[w].max()), 1), 'kind': t['attributes']['ESPECIE_VA'], 'place': t['attributes']['MORADA']})
O = json.loads((P/'data/osm.json').read_text()); houses = []
for w in O['ways']:
    if 'building' not in w['tags'] or len(w['pts']) < 4: continue
    q = Polygon(w['pts']).buffer(0)
    if not area.contains(q.centroid) or w['id'] in (1272872175, 1460362550, 1460362551, 1460362552): continue      # built in 2024, we show 2022
    i, j = np.where((LX > q.bounds[0]-3) & (LX < q.bounds[2]+3))[0], np.where((LY > q.bounds[1]-3) & (LY < q.bounds[3]+3))[0]
    m = np.array([[q.contains(Point(LX[a], LY[b])) for a in i] for b in j]); s, g = S[np.ix_(j, i)], G[np.ix_(j, i)]
    if m.any(): houses.append({'id': w['id'], 'centre': [round(q.centroid.x, 1), round(q.centroid.y, 1)], 'm2': round(q.area), 'foot': [round(float(g[m].min()), 1), round(float(g[m].max()), 1)], 'roof': round(float(np.median(s[m])), 1), 'ridge': round(float(np.percentile(s[m], 95)), 1), 'pts': w['pts'], 'tags': w['tags']})
(P/'data/site.json').write_text(json.dumps({'trees': trees, 'houses': houses}, ensure_ascii=False, indent=0))
if __name__ == '__main__':
    for k in sorted({(t['kind'], t['place']) for t in trees}, key=str): v = [t['h'] for t in trees if (t['kind'], t['place']) == k]; print(len(v), k, 'height', min(v), np.median(v), max(v))
    for h in houses: print(h['id'], h['centre'], h['m2'], 'foot', h['foot'], 'roof', h['roof'], 'ridge', h['ridge'], h['tags'].get('building:levels', ''))
