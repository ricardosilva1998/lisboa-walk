# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of the Basílica da Estrela, its square and the garden from Wikimedia Commons, to look at and measure only.
/usr/bin/lockf -k .slotphotos.lock python3 parts/estrela/photos.py -> docs/city/photos/estrela.json (rows as in docs/city/photos.py; pictures: docs/city/photos.py get estrela <n> --to parts/estrela/cache/m)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city')); import photos
from riverside_photos import back
STREET = 'calcada' in sys.argv      # with the word calcada: only Calcada da Estrela -> docs/city/photos/estrela-calcada.json
OUT = 'estrela-calcada' if STREET else 'estrela'; names = {}
for x, y, r in ((-1615, 445, 55), (-1540, 375, 55), (-1460, 340, 55)) if STREET else ((-1755, 520, 110), (-1610, 640, 160)):
    la, lo = back(x, y)
    for g in photos.api(action='query', list='geosearch', gscoord=f'{la:.6f}|{lo:.6f}', gsradius=r, gslimit=500, gsnamespace=6)['query']['geosearch']: names[g['title']] = photos.xy(g['lat'], g['lon'])
print('by place', len(names), flush=True)
for c in ('Calçada da Estrela', 'Calçada da Estrela (Lisbon)') if STREET else ('Basílica da Estrela', 'Jardim da Estrela', 'Praça da Estrela (Lisbon)'):
    for word in ('', '2022'):
        q = photos.api(action='query', list='search', srsearch=f'deepcat:"{c}" filetype:bitmap filew:>1500 {word}'.strip(), srnamespace=6, srlimit=300)['query']; print(c, word, q['searchinfo'], flush=True)
        for g in q['search']: names.setdefault(g['title'], (None, None))
rows, T = [], sorted(names)
for i in range(0, len(T), 50):
    for q in photos.api(action='query', titles='|'.join(T[i:i + 50]), prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')['query']['pages'].values():
        ii = q.get('imageinfo', [None])[0]
        if ii and ii['width'] >= 1200 and re.search('jpe?g$', q['title'], re.I): m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *names[q['title']], OUT, ii.get('thumburl', '').split('?')[0]])
(photos.HERE / f'photos/{OUT}.json').write_text('[' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + ']'); print(len(rows))
