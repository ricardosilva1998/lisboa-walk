# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cuts our piece out of the map once, so that every later script is small: data/map.json (lines and areas in our metres, trees of the city's list).
uv run -q --python 3.13 --with shapely --with numpy --with scipy --with rasterio --with pyproj python parts/estrela/export.py"""
import sys; sys.path[:0] = ['tools', 'far']
import guard, json, pathlib, shapely, osm
HERE = pathlib.Path(__file__).resolve().parent; BOX = shapely.box(-1920, 270, -1380, 800); R = lambda c: [[round(x, 2), round(y, 2)] for x, y in c]
nodes, P, _, T, L, A = osm.load('osm'); drop = lambda t: {k: v for k, v in t.items() if not k.startswith(('addr', 'opening', 'phone', 'website', 'contact', 'wikidata', 'wikipedia', 'source'))}
out = {'lines': {str(i): {'tags': drop(T[i]), 'xy': R(g.coords)} for i, g in L.items() if i in T and g.intersects(BOX) and i != 1111908508},
       'areas': {k: {'tags': drop(t), 'rings': [[R(p.exterior.coords)] + [R(h.coords) for h in p.interiors] for p in shapely.get_parts(g) if p.geom_type == 'Polygon']} for k, (t, g) in A.items() if g.intersects(BOX) and g.area < 80000},
       'nodes': [[round(P[i][0], 1), round(P[i][1], 1), drop(n['tags'])] for i, n in nodes.items() if n.get('tags') and shapely.contains_xy(BOX, *P[i])]}
for name in ('trees', 'green', 'houses'):
    q = osm.city(name); out['city-' + name] = []
    for e in q:
        g = e['geometry']
        if not g: continue
        c = [[g['x'], g['y']]] if 'x' in g else sum(g.get('rings') or g.get('paths') or [], [])
        if not c: continue
        x, y = osm.xy([p[1] for p in c], [p[0] for p in c])
        if shapely.contains_xy(BOX, x, y).any(): out['city-' + name].append([e.get('attributes'), R(zip(x, y))])
(HERE / 'data/map.json').write_text(json.dumps(out, ensure_ascii=False)); print({k: len(v) for k, v in out.items()})
for n in ('trees', 'green', 'houses'): print(n, out['city-' + n][:2])
