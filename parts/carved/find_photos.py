# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free Wikimedia photos of church fronts, for looking only; pictures go to cache/m/ (not in git).
python3 parts/carved/find_photos.py cats | find <name>     -> data/photos-<name>.json and a numbered list
python3 parts/carved/find_photos.py get <name> <n> [<n>..] -> cache/m/<name>-<n>.jpg, 1280 px wide"""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'docs/city')); from photos import api, fetch          # shared by all sessions: one question at a time, within Wikimedia's limit
WORDS = {'juliao': ['"Igreja de São Julião" Lisboa', 'São Julião church Lisbon', '"Museu do Dinheiro" Lisboa', '"Banco de Portugal" "São Julião"', '"Money Museum" Lisbon', '"Largo de São Julião" Lisboa'],
         'madalena': ['"Igreja da Madalena" Lisboa', '"Igreja de Santa Maria Madalena" Lisboa', '"Largo da Madalena" Lisboa', '"Madalena church" Lisbon', '"Igreja da Madalena" Lisbon']}
CATS = {'juliao': ['Igreja de São Julião (Lisbon)', 'Igreja de São Julião, Lisbon', 'Igreja de São Julião (Lisboa)', 'Igreja de São Julião', 'Museu do Dinheiro (Lisbon)', 'Museu do Dinheiro', 'Museu do Dinheiro (Banco de Portugal)', 'Largo de São Julião (Lisbon)', 'Banco de Portugal (Lisbon)', 'Praça do Município (Lisbon)'],
        'madalena': ['Igreja da Madalena (Lisbon)', 'Igreja da Madalena, Lisbon', 'Igreja da Madalena (Lisboa)', 'Igreja de Santa Maria Madalena (Lisbon)', 'Igreja da Madalena', 'Largo da Madalena (Lisbon)', 'Rua da Madalena', 'Rua da Madalena (Lisbon)']}
def cats(name):
    """Every file of the categories, without the search engine (it was overloaded on 23 December)."""
    rows = {}
    for c in CATS[name]:
        r = api(action='query', generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=200, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1280, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist'); q = r.get('query', {}).get('pages', {}); print('#', c, len(q), flush=True)
        for p in q.values(): add(rows, p)
    save(name, rows)
def add(rows, p):
    i = p.get('imageinfo', [None])[0]
    if i: m = i.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip()[:50]; rows.setdefault(p['title'], [p['title'], v('DateTimeOriginal')[:10], v('LicenseShortName'), v('Artist'), i['width'], i['height'], i.get('thumburl') or i['url']])
def save(name, rows):
    (HERE / 'data').mkdir(exist_ok=True); L = list(rows.values()); (HERE / f'data/photos-{name}.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in L) + '\n]\n'); [print(i, r[1], f'{r[4]}x{r[5]}', r[0][5:125]) for i, r in enumerate(L)]
def find(name):
    rows = {}
    for w in WORDS[name]:
        r = api(action='query', generator='search', gsrsearch=w + ' filetype:bitmap', gsrnamespace=6, gsrlimit=40, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1280, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
        for p in r.get('query', {}).get('pages', {}).values(): add(rows, p)
    save(name, rows)
def get(name, *ns):
    L = json.loads((HERE / f'data/photos-{name}.json').read_text()); out = HERE / 'cache/m'; out.mkdir(parents=True, exist_ok=True)
    for n in ns: f = out / f'{name}-{n}.jpg'; f.write_bytes(fetch(L[int(n)][6])); print(f, f.stat().st_size, L[int(n)][:4])
if __name__ == '__main__': dict(find=find, cats=cats, get=get)[sys.argv[1]](*sys.argv[2:])
