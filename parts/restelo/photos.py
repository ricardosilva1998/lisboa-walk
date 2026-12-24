# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of the Estadio do Restelo from Wikimedia Commons, for looking only -> photos.json (rows as in docs/city/photos.py).
/usr/bin/lockf -k .slotphotos.lock python3 parts/restelo/photos.py list | get <n> [<n>...] | both (list, then the first 40)      pictures go to cache/photos/ (not in git)"""
import json, pathlib, re, sys
P = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(P.parents[1]/'docs/city'))
from photos import api, fetch, xy
from riverside_photos import back
F = P/'photos.json'
def rows():
    seen = {}
    def add(q, why):
        ii = q.get('imageinfo', [None])[0]
        if not ii or ii['width'] < 800 or q['title'] in seen: return
        m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip()
        g = q.get('coordinates'); p = xy(g[0]['lat'], g[0]['lon']) if g else (None, None)
        seen[q['title']] = [q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *p, why, ii.get('thumburl', '').split('?')[0]]
    info = dict(prop='imageinfo|coordinates', colimit=500, iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
    save = lambda: F.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in seen.values()) + '\n]\n')
    todo, done = ['Category:Estádio do Restelo'], set()      # categories, not search: search was "too busy" on 23 December
    while todo and len(done) < 6:
        c = todo.pop(0); done.add(c); q = api(action='query', generator='categorymembers', gcmtitle=c, gcmtype='file', gcmlimit=200, **info).get('query', {}).get('pages', {}).values()
        for r in q: add(r, c[9:])
        todo += [s['title'] for s in api(action='query', list='categorymembers', cmtitle=c, cmtype='subcat', cmlimit=20)['query']['categorymembers'] if s['title'] not in done]; save()
    for x, y, r in ((-6047, 665, 330), (-5960, 420, 250)):
        la, lo = back(x, y)
        try: q = api(action='query', generator='geosearch', ggscoord=f'{la:.6f}|{lo:.6f}', ggsradius=r, ggslimit=50, ggsnamespace=6, **info).get('query', {}).get('pages', {}).values()
        except SystemExit as e: print('near', x, y, 'not asked:', e); break
        for k in q: add(k, f'near {x},{y}')
    save()
if __name__ == '__main__':
    if sys.argv[1] in ('list', 'both'): rows()
    R = json.loads(F.read_text())
    if sys.argv[1] in ('list', 'both'):
        for i, r in enumerate(R): print(i, r[0][5:80], r[1], r[2], r[4:8], r[8][:22], flush=True)
    if sys.argv[1] != 'list':
        (P/'cache/photos').mkdir(parents=True, exist_ok=True)
        for n in (range(min(40, len(R))) if sys.argv[1] == 'both' else map(int, sys.argv[2:])):
            f = P/f'cache/photos/{n}.jpg'; w = next((s for s in (1280, 960, 500) if s < R[n][4]), 500)
            if not f.exists(): f.write_bytes(fetch(re.sub(r'/\d+px-', f'/{w}px-', R[n][9])))
            print(f.name, R[n][0][5:80], R[n][1], flush=True)
