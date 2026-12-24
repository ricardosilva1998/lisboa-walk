# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Rua Augusta from Wikimedia Commons, for looking only. Same rules as docs/square/more_photos.py.
list | thumbs | get <n>...      list in city/data/photos.json, pictures in reference/refs/aug-<n>.jpg (not in git)"""
import json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / 'city/data/photos.json'; REF = ROOT / 'reference/refs'; UA = {'User-Agent': 'reference-photo-lister/1.0'}
CATS = ['Rua Augusta (Lisbon)', 'Rua de Santa Justa (Lisbon)']      # the other likely names are empty
def fetch(url):
    for _ in range(6):
        try: r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read(); time.sleep(1); return r
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(int(e.headers.get('retry-after') or 5) + 1, 30))
    raise SystemExit('commons unavailable, try later')
api = lambda **p: json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', **p))))
def listing():
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for c in CATS:
        sub = [q['title'] for q in api(list='categorymembers', cmtitle='Category:' + c, cmtype='subcat', cmlimit=100).get('query', {}).get('categorymembers', [])]; cont, n = {}, 0
        while True:
            r = api(generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=50, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist', **cont)
            for q in r.get('query', {}).get('pages', {}).values():
                t = q['title']; ii = q.get('imageinfo', [{}])[0]; m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', ''))
                if t.lower().endswith(('.jpg', '.jpeg', '.png')): n += 1; out.setdefault(t, dict(thumb=ii.get('thumburl'), w=ii.get('width'), h=ii.get('height'), date=v('DateTimeOriginal')[:20], lic=v('LicenseShortName'), by=v('Artist')[:80]))
            if 'continue' not in r: break
            cont = r['continue']
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(c, n, 'total', len(out), 'subcategories', sub, flush=True)
def get(ids, want):
    idx = list(json.loads(OUT.read_text()).items())
    for n in ids:
        e = idx[n][1]; p = REF / f'aug-{n:03d}{"" if want > 500 else "-s"}.jpg'
        if not p.exists(): p.write_bytes(fetch(re.sub(r'/\d+px-', f'/{want if e["w"] > want else 500}px-', e['thumb'])))
if sys.argv[1] == 'list': listing()
else: get([int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
