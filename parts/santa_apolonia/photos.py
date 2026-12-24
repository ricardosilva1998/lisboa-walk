# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of Santa Apolónia from Wikimedia Commons, to look at and measure only (as docs/city/photos.py; 10 questions a minute, one job at a time for all sessions).
/usr/bin/lockf -k .slotphotos.lock python3 parts/santa_apolonia/photos.py list | get <n>... --to reference/refs/santa_apolonia [--w 1280]      list -> docs/city/photos/santa-apolonia.json"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city')); import photos
from riverside_photos import back
SPOTS = ((1340, -490, 200), (1130, -540, 130), (1560, -400, 200))      # station front and square, Museu Militar, the long side of the station
CATS = ('Estação de Santa Apolónia', 'Santa Apolónia train station', 'Museu Militar (Lisbon)', 'Museu Militar de Lisboa', 'Lisboa Santa Apolónia railway station')
def listing():
    names = {}
    for x, y, r in SPOTS:
        la, lo = back(x, y)
        for g in photos.api(action='query', list='geosearch', gscoord=f'{la:.6f}|{lo:.6f}', gsradius=r, gslimit=500, gsnamespace=6)['query']['geosearch']: names[g['title']] = photos.xy(g['lat'], g['lon'])
    for c in CATS:
        q = photos.api(action='query', list='search', srsearch=f'deepcat:"{c}" filetype:bitmap filew:>1500', srnamespace=6, srlimit=200)['query']; print(c, q['searchinfo'], flush=True)
        for g in q['search']: names.setdefault(g['title'], (None, None))
    rows, T = [], sorted(t for t in names if re.search('jpe?g$', t, re.I)); print(len(names), 'names', flush=True)
    for i in range(0, len(T), 50):
        for q in photos.api(action='query', titles='|'.join(T[i:i + 50]), prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')['query']['pages'].values():
            ii = q.get('imageinfo', [None])[0]
            if not ii or ii['width'] < 1200: continue
            m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip()
            rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *names[q['title']], 'santa-apolonia', ii.get('thumburl', '').split('?')[0]])
    (photos.HERE / 'photos/santa-apolonia.json').write_text('[' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + ']\n'); print(len(rows), 'photos')
if __name__ == '__main__': listing() if sys.argv[1] == 'list' else photos.get('santa-apolonia', sys.argv[2:])
