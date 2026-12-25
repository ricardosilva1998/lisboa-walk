# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where small things stand in the north of Lisbon, from OpenStreetMap (ODbL): fetched once into cache/street_things.json, counted per kind.   python3 parts/props/street_things.py"""
import collections, json, pathlib, sys, urllib.parse
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'far'))
from fetch import get
BOX = '38.722,-9.195,38.772,-9.118'       # as parts/roads_plan/fetch.py: Marques and Anjos to beyond the 2a Circular
KEYS = 'amenity highway barrier emergency man_made street_cabinet advertising shop power leisure tourism bin natural railway bus public_transport traffic_calming historic telecom'.split()
f = HERE / 'cache/street_things.json'; f.parent.mkdir(exist_ok=True)
if not f.exists():
    raw = get('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': f'[out:json][timeout:170][bbox:{BOX}];(' + ''.join(f'node[{k}];' for k in KEYS) + 'way[barrier];way[amenity~"^(kiosk|recycling|bicycle_parking|bicycle_rental|shelter|parking)$"];way[highway=cycleway];);out body center;'}).encode())
    d = json.loads(raw); assert d['elements'] and 'remark' not in d, d.get('remark'); f.write_bytes(raw)
E = json.loads(f.read_text())['elements']; c = collections.Counter()
for e in E:
    t = e.get('tags', {})
    for k in KEYS:
        if k in t and not (k == 'shop' and t[k] not in ('kiosk', 'newsagent', 'florist')): c[f'{e["type"][0]} {k}={t[k]}'] += 1
if __name__ == '__main__':
    print(len(E), 'things'); print(' | '.join(f'{n} {k}' for k, n in c.most_common(130)))
    for k in ('support', 'recycling_type', 'crossing', 'shelter', 'capacity', 'species', 'genus', 'lamp_type', 'lamp_mount', 'bicycle_parking', 'material', 'backrest'): print(k, collections.Counter(e['tags'][k] for e in E if k in e.get('tags', {})).most_common(12))
