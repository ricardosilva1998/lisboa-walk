# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua Augusta and its side streets from OpenStreetMap, in layout.json metres. One request, kept in city/data/osm.json (ODbL).
python3 city/map.py            fetches if missing, prints what lies along the street"""
import json, math, pathlib, urllib.request
OUT = pathlib.Path(__file__).parent / 'data/osm.json'; LAT, LON, B = 38.713798, -9.13937, math.radians(341.9)
MX, MY = 111320 * math.cos(math.radians(LAT)), 110990
def xy(lat, lon): e, n = (lon - LON) * MX, (lat - LAT) * MY; return round(e * math.cos(B) - n * math.sin(B), 1), round(e * math.sin(B) + n * math.cos(B), 1)
def back(x, y): e, n = x * math.cos(B) + y * math.sin(B), -x * math.sin(B) + y * math.cos(B); return LAT + n / MY, LON + e / MX
if __name__ == '__main__':
    if not OUT.exists():
        c = [back(x, y) for x in (-5, 72) for y in (-95, -650)]; la, lo = zip(*c)
        url = f'https://api.openstreetmap.org/api/0.6/map.json?bbox={min(lo):.5f},{min(la):.5f},{max(lo):.5f},{max(la):.5f}'
        OUT.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'street-study/1.0'}), timeout=60).read())
    d = json.loads(OUT.read_text())['elements']; N = {e['id']: e for e in d if e['type'] == 'node'}
    P = {k: xy(e['lat'], e['lon']) for k, e in N.items()}
    print('check: Rossio metro node', P.get(next((k for k, e in N.items() if e.get('tags', {}).get('name') == 'Rossio'), None)))
    for e in d:
        t = {k: v for k, v in e.get('tags', {}).items() if not k.startswith(('source', 'name:', 'wiki', 'old_', 'contact', 'opening', 'check', 'survey'))}
        if e['type'] == 'way' and ('building' in t or 'highway' in t or 'man_made' in t):
            p = [P[n] for n in e['nodes'] if n in P]
            if any(20 < x < 56 and -650 < y < -98 for x, y in p): print('W', e['id'], t, p)
        if e['type'] == 'node' and t and 18 < P[e['id']][0] < 56 and -650 < P[e['id']][1] < -98: print('N', t, P[e['id']])
