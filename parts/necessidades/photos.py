# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of the three river landmarks (arte_antiga, necessidades, congressos), for looking only; the tool is docs/city/photos.py.
python3 parts/necessidades/photos.py list | palace | get <place> <n> [<n>...]     list -> data/photos/<place>.json, pictures -> parts/<place>/cache/m/"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'docs/city')); import photos as P
P.HERE = HERE / 'data'; (P.HERE / 'photos').mkdir(parents=True, exist_ok=True)
P.AREAS = {'necessidades': ['Palácio das Necessidades', 'Largo das Necessidades', 'Tapada das Necessidades'],
           'congressos': ['Centro de Congressos de Lisboa', 'Feira Internacional de Lisboa', 'Praça das Indústrias (Lisbon)'],
           'arte_antiga': ['Exterior of the Museu Nacional de Arte Antiga', 'Chafariz das Janelas Verdes', 'Palácio dos Condes de Óbidos', 'Jardim 9 de Abril']}
def palace():
    """The palace has no category of its own name: search the titles and texts, append to its list, fetch the first 14 small."""
    f = P.HERE / 'photos/necessidades.json'; rows = P.json.loads(f.read_text()); have = {r[0] for r in rows}; new = []
    for word in ('intitle:Necessidades -intitle:Tapada', '"Palácio das Necessidades" -intitle:Tapada', '"Largo das Necessidades"'):
        r = P.api(action='query', generator='search', gsrsearch=f'{word} filetype:bitmap filew:>900', gsrnamespace=6, gsrlimit=50, prop='imageinfo|coordinates', colimit=500, iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
        for q in r.get('query', {}).get('pages', {}).values():
            ii = q['imageinfo'][0]; m = ii.get('extmetadata', {}); v = lambda k: P.re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); g = q.get('coordinates'); c = P.xy(g[0]['lat'], g[0]['lon']) if g else (None, None)
            if q['title'] not in have: have.add(q['title']); new.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *c, word[:14], ii.get('thumburl', '').split('?')[0]])
    rows += new; f.write_text('[\n' + ',\n'.join(P.json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n'); first = len(rows) - len(new)
    for i, r in enumerate(new, first): print(i, r[1], r[6:8], r[0], flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        for a in P.AREAS: P.listing(a, words=('',), cap=100)
    elif sys.argv[1] == 'palace': palace()
    else: P.get(sys.argv[2], [*sys.argv[3:], '--to', str(HERE.parent / sys.argv[2] / 'cache/m')])
