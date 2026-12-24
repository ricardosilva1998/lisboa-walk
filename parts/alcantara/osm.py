# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""OpenStreetMap of the riverside in our metres (x east, y towards the theatre), cut to the strip of the three places alcantara, rocha, junqueira and kept in cache/strip.json: W ways (tags, pts), T nodes with tags.   Delete the cache to read the sources again."""
import glob, json, pathlib
from math import cos, radians, sin
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; B = radians(341.9); C = HERE / 'cache/strip.json'; BOX = (-5250, -950, -1450, -80)
def xy(la, lo): e, n = (lo + 9.13937) * 111320 * cos(radians(38.713798)), (la - 38.713798) * 111000; return e * cos(B) - n * sin(B), e * sin(B) + n * cos(B)
def read():
    N, W, T, R = {}, {}, {}, {}
    for f in sorted(glob.glob(str(ROOT / 'far/cache/osm-*.json'))) + [str(ROOT / 'far/cache/riverside.json')]:
        for e in json.load(open(f))['elements']:
            if e['type'] == 'node':
                if 'lat' in e: N[e['id']] = xy(e['lat'], e['lon'])
                if e.get('tags') and 'lat' in e: T[e['id']] = dict(tags=e['tags'], p=N[e['id']])
            elif e['type'] == 'way':
                if 'geometry' in e: e['pts'] = [xy(g['lat'], g['lon']) for g in e['geometry']]
                if e['id'] not in W or len(e.get('tags', {})) > len(W[e['id']].get('tags', {})): W[e['id']] = e
            elif e.get('tags'): R[e['id']] = dict(tags=e['tags'], members=[(m['ref'], m.get('role', '')) for m in e.get('members', []) if m['type'] == 'way'])
    inside = lambda p: BOX[0] < p[0] < BOX[2] and BOX[1] < p[1] < BOX[3]; w = {}
    for i, e in W.items():
        p = e.get('pts') or [N[n] for n in e.get('nodes', []) if n in N]
        if len(p) > 1 and any(map(inside, p)): w[i] = dict(tags=e.get('tags', {}), pts=[[round(a, 2) for a in q] for q in p])
    r = {i: e for i, e in R.items() if any(m in w for m, _ in e['members'])}
    return dict(W=w, T={i: e for i, e in T.items() if inside(e['p'])}, R=r)
if not C.exists(): C.write_text(json.dumps(read()))
_ = json.loads(C.read_text()); W, T, R = ({int(k): v for k, v in _[n].items()} for n in 'WTR')
