# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the four monuments from Wikimedia Commons, for looking only (licence and author are in the list).
python3 parts/lift/photos.py list <part> | thumbs <part> <n>... | get <part> <n>...    list in parts/<part>/photos.json, pictures in reference/refs/<part>-<n>.jpg (-s = small; not in git)"""
import concurrent.futures as cf, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[2]; REF = ROOT / 'reference/refs'; UA = {'User-Agent': 'reference-photo-lister/1.0'}
CATS = {'lift': ['Elevador de Santa Justa', 'Exterior of Elevador de Santa Justa', 'Interior of Elevador de Santa Justa', 'Elevador de Santa Justa walkway', 'Views from Elevador de Santa Justa', 'Elevador de Santa Justa in art'],
    'arch': ['Arco Triunfal da Rua Augusta', 'Arco Triunfal da Rua Augusta from Praça do Comércio', 'Arco Triunfal da Rua Augusta from Rua Augusta', 'Details of Arco Triunfal da Rua Augusta', 'Clock in Arco Triunfal da Rua Augusta', 'Ceiling of Arco Triunfal da Rua Augusta', 'Remote views of Arco Triunfal da Rua Augusta'],
    'carmo': ['Convento do Carmo de Lisboa', 'Igreja do Convento do Carmo (Lisbon)', 'Apse of Igreja do Convento do Carmo de Lisboa (exterior)', 'Views of Convento do Carmo from Rossio', 'Views of Convento do Carmo from the East (Lisbon)', 'South facade of Convento do Carmo de Lisboa', 'East facade of Convento do Carmo de Lisboa', 'West facade of Convento do Carmo de Lisboa', 'Views of Convento do Carmo (Lisbon)'],
    'castle': ['Castelo de São Jorge', 'Walls of Castelo de São Jorge', 'Views of Castelo de São Jorge', 'Views of Castelo de São Jorge from Martim Moniz']}
def fetch(url):
    for _ in range(6):
        try: r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read(); time.sleep(1); return r
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(int(e.headers.get("retry-after") or 5) + 1, 60))
    raise SystemExit('commons unavailable, try later')
api = lambda **p: json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', **p))))
def listing(part):
    f = ROOT / 'parts' / part / 'photos.json'; f.parent.mkdir(exist_ok=True); out = json.loads(f.read_text()) if f.exists() else {}
    for c in CATS[part]:
        sub = [q['title'][9:] for q in api(list='categorymembers', cmtitle='Category:' + c, cmtype='subcat', cmlimit=100).get('query', {}).get('categorymembers', [])]; cont, n = {}, 0
        while True:
            r = api(generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=50, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist', **cont)
            for q in r.get('query', {}).get('pages', {}).values():
                t = q['title']; ii = q.get('imageinfo', [{}])[0]; m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', ''))
                if t.lower().endswith(('.jpg', '.jpeg', '.png')): n += 1; out.setdefault(t, dict(thumb=ii.get('thumburl'), w=ii.get('width'), h=ii.get('height'), date=v('DateTimeOriginal')[:20], lic=v('LicenseShortName'), by=v('Artist')[:80]))
            if 'continue' not in r: break
            cont = r['continue']
        f.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(c, n, 'total', len(out), 'subcategories', sub, flush=True)
def get(part, ids, want):
    idx = list(json.loads((ROOT / 'parts' / part / 'photos.json').read_text()).items())
    def one(n):
        e = idx[n][1]; p = REF / f'{part}-{n:03d}{"" if want > 500 else "-s"}.jpg'
        if not p.exists(): p.write_bytes(fetch(re.sub(r'/\d+px-', f'/{want if e["w"] > want else 1280 if e["w"] > 1280 < want else 500}px-', e['thumb'])))
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, ids))      # three at a time is what Wikimedia allows
if __name__ == '__main__':
    if sys.argv[1] == 'list': listing(sys.argv[2])
    else: get(sys.argv[2], [int(a) for a in sys.argv[3:]], 1920 if sys.argv[1] == 'get' else 500)
