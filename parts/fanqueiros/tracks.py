# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tram tracks and zebra crossings of the map (OpenStreetMap, far/cache/osm-*.json) in our street -> data/tracks.json.   uv run -q --with numpy --with shapely python parts/fanqueiros/tracks.py"""
import json, pathlib, sys
from shapely.geometry import LineString, box
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'far')); sys.dont_write_bytecode = True
from osm import xy
zone, tram, zebra, N, W = box(150, -665, 205, -100), {}, {}, {}, {}
for f in sorted((R / 'far/cache').glob('osm-*.json')):
    E = json.loads(f.read_text())['elements']; N.update({e['id']: e for e in E if e['type'] == 'node' and 'lat' in e}); W.update({e['id']: e for e in E if e['type'] == 'way'})
P = lambda w: LineString([[float(v) for v in xy(N[i]['lat'], N[i]['lon'])] for i in w['nodes'] if i in N])
lines = lambda g: [[[round(x, 2), round(y, 2)] for x, y in l.coords] for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and l.length > .5]
for i, w in W.items():
    t = w.get('tags', {}); kind = tram if t.get('railway') == 'tram' else zebra if t.get('footway') == 'crossing' else None
    if kind is not None and len(w['nodes']) > 1: q = lines(P(w).intersection(zone)); q and kind.update({i: q})
(H / 'data/tracks.json').write_text(json.dumps(dict(tram=[l for q in tram.values() for l in q], zebra=[l for q in zebra.values() for l in q])) + '\n')
for k, d in (('tram', tram), ('zebra', zebra)):
    for i, q in d.items(): print(k, i, [(l[0], l[len(l) // 2], l[-1], len(l)) for l in q])
