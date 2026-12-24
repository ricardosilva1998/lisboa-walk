# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's OpenStreetMap files in our metres (x east, y towards the theatre): W ways, N nodes, T tags of nodes, R relations."""
import glob, json, pathlib
from math import cos, radians, sin
ROOT = pathlib.Path(__file__).resolve().parents[2]; B = radians(341.9); N, W, R, T = {}, {}, {}, {}
def xy(la, lo): e, n = (lo + 9.13937) * 111320 * cos(radians(38.713798)), (la - 38.713798) * 111000; return e * cos(B) - n * sin(B), e * sin(B) + n * cos(B)
for f in [str(ROOT / 'far/cache/riverside.json')] + sorted(glob.glob(str(ROOT / 'far/cache/osm-*.json'))):
    for e in json.load(open(f))['elements']:
        if e['type'] == 'node':
            if 'lat' in e: N[e['id']] = xy(e['lat'], e['lon'])
            if e.get('tags'): T[e['id']] = e['tags']
        elif e['type'] == 'way': W.setdefault(e['id'], e)
        else: R.setdefault(e['id'], e)
def line(i): return [N[n] for n in W[i]['nodes'] if n in N]
