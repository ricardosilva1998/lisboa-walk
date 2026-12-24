# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of the park, for looking only: docs/city/photos.py with our own categories and folder.
lockf -k .slotphotos.lock python3 parts/parque/photos.py check | list parque [2022] | get parque <n>... --to parts/parque/cache/m"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city')); import photos as P
P.HERE = pathlib.Path(__file__).resolve().parent / 'data'
P.AREAS = {'parque': ['Parque Eduardo VII', 'Pavilhão Carlos Lopes', 'Estufa Fria', 'Views from Parque Eduardo VII', 'Jardim Amália Rodrigues']}
def titles():
    """The category of the park itself has another name on Commons: search the titles instead; appends to the same list."""
    import json, re
    f = P.HERE / 'photos/parque.json'; rows = json.loads(f.read_text()); have = {r[0] for r in rows}
    for w in ('intitle:"Eduardo VII" intitle:park', 'intitle:"Eduardo VII" intitle:parque', 'intitle:"Eduardo VII" intitle:miradouro'):
        for q in P.api(action='query', generator='search', gsrsearch=w + ' filetype:bitmap filew:>1599', gsrnamespace=6, gsrlimit=50, prop='imageinfo|coordinates', colimit=500, iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist').get('query', {}).get('pages', {}).values():
            i = (q.get('imageinfo') or [None])[0]
            if not i or q['title'] in have: continue
            m = i.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); g = q.get('coordinates'); have.add(q['title'])
            rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], i['width'], i['height'], *(P.xy(g[0]['lat'], g[0]['lon']) if g else (None, None)), 'title search', i.get('thumburl', '').split('?')[0]])
    f.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n'); print(len(rows), 'rows')
if __name__ == '__main__': a = sys.argv; {'check': P.check, 'titles': titles, 'list': lambda: P.listing(a[2], *([a[3:]] if a[3:] else [('',)]), cap=100), 'get': lambda: P.get(a[2], a[3:])}[a[1]]()
