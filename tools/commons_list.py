# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""List the newest Rossio photos on Wikimedia Commons into reference/index.json (credits included)."""
import json, pathlib, re, time, urllib.error, urllib.parse, urllib.request
UA = {'User-Agent': 'reference-photo-lister/1.0'}
CATS = {"Praça de D. Pedro IV (Lisbon)": 4, "Monument to D. Pedro IV (Lisbon, 1870)": 2, "Café Nicola (Lisbon)": 1, "Teatro Nacional D. Maria II": 1}  # category: pages of 50
OUT = pathlib.Path('reference/index.json')

def get(p):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)
    for _ in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            wait = min(int(e.headers.get('retry-after') or 5) + 1, 30)
            print('rate limited, waiting', wait, flush=True); time.sleep(wait)
    raise SystemExit('commons unavailable')

out = {}
for c, pages in CATS.items():
    cont = {}
    for _ in range(pages):
        r = get(dict(action='query', generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=50, gcmsort='timestamp', gcmdir='desc',
                     prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist', format='json', **cont))
        for p in r.get('query', {}).get('pages', {}).values():
            if not p['title'].lower().endswith(('.jpg', '.jpeg', '.png')): continue
            ii = p.get('imageinfo', [{}])[0]; m = ii.get('extmetadata', {})
            v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', ''))
            e = out.setdefault(p['title'], dict(cats=[], thumb=ii.get('thumburl'), url=ii.get('url'), w=ii.get('width'), h=ii.get('height'), date=v('DateTimeOriginal')[:20], lic=v('LicenseShortName'), by=v('Artist')[:80]))
            e['cats'].append(c)
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print(c, len(out), flush=True)
        if 'continue' not in r: break
        cont = r['continue']
