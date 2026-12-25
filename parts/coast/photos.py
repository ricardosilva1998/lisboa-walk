# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lists Wikimedia photos of the first kilometre in data/photos.json and fetches numbered ones at screen size into cache/photos (for looking only, never as textures).
python3 parts/coast/photos.py list | python3 parts/coast/photos.py 3 7 12"""
import json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
HERE = pathlib.Path(__file__).parent; J = HERE / 'data/photos.json'; UA = {'User-Agent': 'reference-photo-lister/1.0'}
CATS = ['Praia do Tamariz', 'Estoril train station', 'Estoril', 'Casino Estoril', 'Views of Estoril', 'Beaches of Estoril', 'Avenida Marginal (Cascais)', 'Forte da Cruz (Estoril)', 'Paredão de Cascais', 'Monte Estoril train station', 'Jardim do Casino Estoril']
def get(url):
    for _ in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(int(e.headers.get('retry-after') or 10) + 1, 60))
    raise SystemExit('Commons says no: stop')
def ask(**p): return json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p | {'format': 'json'})))
if sys.argv[1:] == ['list']:
    out = {}
    q = [dict(generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=60) for c in CATS] + [dict(generator='geosearch', ggscoord=f'{la}|{lo}', ggsradius=350, ggslimit=60, ggsnamespace=6) for la, lo in ((38.7033, -9.3987), (38.7040, -9.4035))]
    for p in q:
        r = ask(action='query', prop='imageinfo|coordinates', iiprop='url|size|extmetadata', iiurlwidth=1280, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist', **p)
        n = 0
        for e in r.get('query', {}).get('pages', {}).values():
            if not e['title'].lower().endswith(('.jpg', '.jpeg', '.png')) or 'imageinfo' not in e: continue
            i = e['imageinfo'][0]; m = i.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')); n += 1
            c = (e.get('coordinates') or [{}])[0]
            out[e['title']] = dict(thumb=i.get('thumburl'), w=i['width'], h=i['height'], date=v('DateTimeOriginal')[:10], lic=v('LicenseShortName'), by=v('Artist')[:60], at=[c.get('lat'), c.get('lon')])
        print(p.get('gcmtitle', p.get('ggscoord')), n, flush=True); time.sleep(6)
    J.write_text(json.dumps(out, ensure_ascii=False, indent=0))
    for k, (t, e) in enumerate(out.items()): print(k, t[5:85], e['date'], f"{e['w']}x{e['h']}", e['at'])
else:
    d = list(json.loads(J.read_text()).items()); (HERE / 'cache/photos').mkdir(parents=True, exist_ok=True)
    for k in map(int, sys.argv[1:]):
        p = HERE / f'cache/photos/{k:03}.jpg'
        if not p.exists(): p.write_bytes(get(d[k][1]['thumb'])); time.sleep(2)
        print(k, d[k][0], p.stat().st_size)
