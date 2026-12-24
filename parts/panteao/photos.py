# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos round the Panteão from Wikimedia Commons, to look at and measure only. python3 parts/panteao/photos.py -> docs/city/photos/panteao.json (rows as in docs/city/photos.py; pictures: get below)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city')); import photos
from riverside_photos import back
names = {}
for x, y, r in ((1250, -272, 170), (1180, -180, 120)):
    la, lo = back(x, y)
    for g in photos.api(action='query', list='geosearch', gscoord=f'{la:.6f}|{lo:.6f}', gsradius=r, gslimit=500, gsnamespace=6)['query']['geosearch']: names[g['title']] = photos.xy(g['lat'], g['lon'])
seen, todo = set(), []                                          # the categories of two photos we already know, and one level below
for q in photos.api(action='query', titles='File:Igreja de Santa Engrácia lisbon.jpg|File:Lissabon - Santa Luzia - Panteao Nacional - 1.jpg|File:Igreja de Santa Engracia.jpg', prop='categories', clshow='!hidden', cllimit=100)['query']['pages'].values(): todo += [(c['title'], 1) for c in q.get('categories', []) if re.search('Engr|Pante', c['title'])]
while todo:
    c, more = todo.pop()
    if c in seen or len(seen) > 14: continue
    seen.add(c)
    for g in photos.api(action='query', list='categorymembers', cmtitle=c, cmtype='file|subcat', cmlimit=500)['query']['categorymembers']:
        if g['ns'] == 6: names.setdefault(g['title'], (None, None))
        elif more and not re.search('nterior|omb', g['title']): todo.append((g['title'], more - 1))
    print(c, len(names), flush=True)
rows, T = [], sorted(names)
for i in range(0, len(T), 50):
    for q in photos.api(action='query', titles='|'.join(T[i:i + 50]), prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')['query']['pages'].values():
        ii = q.get('imageinfo', [None])[0]
        if ii and ii['width'] >= 1200 and re.search('jpe?g$', q['title'], re.I): m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *names[q['title']], 'panteao', ii.get('thumburl', '').split('?')[0]])
(photos.HERE / 'photos/panteao.json').write_text('[' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + ']'); print(len(rows))
