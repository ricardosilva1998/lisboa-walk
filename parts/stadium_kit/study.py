# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map, laser and photo list round the two stadiums, once -> parts/<place>/data/osm.json, data/laser.npz (2 m grid), photos.json. As parts/restelo/study.py.
uv run -q --with numpy --with rasterio --with pyproj python parts/stadium_kit/study.py map | photos | get <place> <n> ..."""
import json, math, pathlib, re, sys, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'docs/city'), str(ROOT/'far')]
PLACE = dict(luz=((-2400, 5330), ['Category:Estádio da Luz (2003)', 'Category:Estádio da Luz']), alvalade=((-130, 5580), ['Category:Estádio Alvalade XXI', 'Category:Interior of Estádio Alvalade XXI', 'Category:Association football matches at Estádio José Alvalade'])); R = 460
LAT, LON, B = 38.713798, -9.13937, math.radians(341.9)
def xy(la, lo): e, n = (lo - LON)*111320*math.cos(math.radians(LAT)), (la - LAT)*111000; return round(e*math.cos(B) - n*math.sin(B), 2), round(e*math.sin(B) + n*math.cos(B), 2)
def back(x, y): e, n = x*math.cos(B) + y*math.sin(B), -x*math.sin(B) + y*math.cos(B); return LAT + n/111000, LON + e/(111320*math.cos(math.radians(LAT)))
def maps():
    import numpy as np
    from fetch import get
    from height import height
    for name, ((cx, cy), _) in PLACE.items():
        P = ROOT/'parts'/name; raw = P/'cache/osm-raw.json'; (P/'cache').mkdir(parents=True, exist_ok=True); (P/'data').mkdir(exist_ok=True)
        if not raw.exists():
            q = [back(cx + a*R, cy + b*R) for a in (-1, 1) for b in (-1, 1)]; la, lo = zip(*q); box = f'{min(la):.5f},{min(lo):.5f},{max(la):.5f},{max(lo):.5f}'; keys = 'highway|railway|building|building:part|landuse|leisure|natural|man_made|barrier|area:highway|place|amenity|embankment|sport|entrance'
            d = get('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': f'[out:json][timeout:170][bbox:{box}];(way[~"^({keys})$"~"."];rel[type=multipolygon][~"^({keys})$"~"."];node[~"^(natural|entrance|railway|barrier|highway|man_made)$"~"."];);out body;>;out skel qt;'}).encode()); assert json.loads(d)['elements'] and 'remark' not in json.loads(d); raw.write_bytes(d)
        E = json.loads(raw.read_text())['elements']; at = {}; tags = {}; ways = {}; rel = {}
        for e in E:
            if e['type'] == 'node': at[e['id']] = xy(e['lat'], e['lon']); tags.setdefault(e['id'], {}).update(e.get('tags', {}))
            elif e['type'] == 'way': ways.setdefault(e['id'], dict(id=e['id'], tags={}, nodes=e['nodes']))['tags'].update(e.get('tags', {}))
            else: rel[e['id']] = dict(id=e['id'], tags=e.get('tags', {}), members=[(m['type'], m['ref'], m['role']) for m in e['members']])
        out = dict(ways=[dict(id=w['id'], tags=w['tags'], pts=[at[n] for n in w['nodes'] if n in at]) for w in ways.values()], nodes=[dict(id=i, tags=t, at=at[i]) for i, t in tags.items() if t], relations=list(rel.values()))
        (P/'data/osm.json').write_text(json.dumps(out, ensure_ascii=False)); x, y = np.arange(cx - R, cx + R + 1, 2.), np.arange(cy - R, cy + R + 1, 2.); X, Y = np.meshgrid(x, y); g, s = height(X.ravel(), Y.ravel())
        np.savez_compressed(P/'data/laser.npz', x=x, y=y, ground=g.reshape(X.shape).astype('f4'), top=s.reshape(X.shape).astype('f4')); print(name, len(out['ways']), 'ways', len(out['nodes']), 'nodes; missing laser', int(np.isnan(g).sum()), flush=True)
def photos(only=None):
    from photos import api
    info = dict(prop='imageinfo|coordinates', colimit=500, iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
    for name, (_, cats) in PLACE.items():
        if only and name != only: continue
        seen, todo, done = {}, list(cats), set()
        while todo and len(done) < 14:
            c = todo.pop(0); done.add(c); more = {}
            while True:
                r = api(action='query', generator='categorymembers', gcmtitle=c, gcmtype='file', gcmlimit=200, **info, **more)
                for q in r.get('query', {}).get('pages', {}).values():
                    ii = q.get('imageinfo', [None])[0]
                    if not ii or ii['width'] < 800 or q['title'] in seen: continue
                    m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); g = q.get('coordinates'); p = xy(g[0]['lat'], g[0]['lon']) if g else (None, None)
                    seen[q['title']] = [q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *p, c[9:], ii.get('thumburl', '').split('?')[0]]
                if 'continue' not in r: break
                more = r['continue']
            todo += [s['title'] for s in api(action='query', list='categorymembers', cmtitle=c, cmtype='subcat', cmlimit=30)['query']['categorymembers'] if s['title'] not in done]
        (ROOT/'parts'/name/'photos.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in seen.values()) + '\n]\n'); print(name, len(seen), sorted(done), flush=True)
def get_(name, ns):
    from photos import fetch
    P = ROOT/'parts'/name; rows = json.loads((P/'photos.json').read_text()); (P/'cache/photos').mkdir(parents=True, exist_ok=True)
    for n in map(int, ns):
        f = P/f'cache/photos/{n}.jpg'; w = next((s for s in (1280, 960, 500) if s < rows[n][4]), 500)
        if not f.exists(): f.write_bytes(fetch(re.sub(r'/\d+px-', f'/{w}px-', rows[n][9])))
        print(f, rows[n][0][5:80], rows[n][1], flush=True)
if __name__ == '__main__': {'map': maps, 'photos': lambda: photos(*sys.argv[2:]), 'get': lambda: get_(sys.argv[2], sys.argv[3:])}[sys.argv[1]]()
