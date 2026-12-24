# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos round São Vicente de Fora from Wikimedia Commons, to look at and measure only. python3 parts/sao_vicente/photos.py -> docs/city/photos/sao-vicente.json (rows as in docs/city/photos.py; pictures: get below)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city')); import photos
from riverside_photos import back
names = {}
for x, y, r in ((1000, -205, 110), (925, -205, 60)):
    la, lo = back(x, y)
    for g in photos.api(action='query', list='geosearch', gscoord=f'{la:.6f}|{lo:.6f}', gsradius=r, gslimit=500, gsnamespace=6)['query']['geosearch']: names[g['title']] = photos.xy(g['lat'], g['lon'])
for c in ('Igreja de São Vicente de Fora', 'Mosteiro de São Vicente de Fora', 'Largo de São Vicente (Lisbon)'):
    for word in ('', '2022'):
        q = photos.api(action='query', list='search', srsearch=f'deepcat:"{c}" filetype:bitmap filew:>1500 {word}'.strip(), srnamespace=6, srlimit=300)['query']; print(c, word, q['searchinfo'], flush=True)
        for g in q['search']: names.setdefault(g['title'], (None, None))
rows, T = [], sorted(names)
for i in range(0, len(T), 50):
    for q in photos.api(action='query', titles='|'.join(T[i:i + 50]), prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')['query']['pages'].values():
        ii = q.get('imageinfo', [None])[0]
        if ii and ii['width'] >= 1200 and re.search('jpe?g$', q['title'], re.I): m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *names[q['title']], 'sao-vicente', ii.get('thumburl', '').split('?')[0]])
(photos.HERE / 'photos/sao-vicente.json').write_text('[' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + ']'); print(len(rows))
