# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the docks from Wikimedia Commons, for looking and measuring only (author and licence in photos.json). Uses parts/lift/photos.py.
python3 parts/docas/photos.py find "<search words>" ... | thumbs <n>... | get <n>...    pictures in reference/refs/docas-<n>.jpg (-s = small; not in git)"""
import json, pathlib, re, sys, time
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'lift'))
import photos as P
def patient(url, one=P.fetch):                                  # several sessions share the limit of Wikimedia: wait, one request at a time
    for _ in range(12):
        try: return one(url)
        except SystemExit: print('limited, waiting', flush=True); time.sleep(20)
    raise SystemExit('commons unavailable, try later')
P.fetch = patient
if sys.argv[1] == 'find':
    f = HERE/'photos.json'; out = json.loads(f.read_text()) if f.exists() else {}
    for q in sys.argv[2:]:
        r = P.api(generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=50, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
        for p in r.get('query', {}).get('pages', {}).values():
            ii = p['imageinfo'][0]; m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', ''))
            if p['title'].lower().endswith(('.jpg', '.jpeg')): out.setdefault(p['title'], dict(thumb=ii.get('thumburl'), w=ii.get('width'), h=ii.get('height'), date=v('DateTimeOriginal')[:20], lic=v('LicenseShortName'), by=v('Artist').strip()[:80]))
        f.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(q, len(out), flush=True)
else:
    for n in map(int, sys.argv[2:]): P.get('docas', [n], 1920 if sys.argv[1] == 'get' else 500); print(n, flush=True)
