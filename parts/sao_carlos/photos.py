# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of the opera house and its neighbours from Commons' own categories -> data/photos.json (rows as in docs/city/photos.py). Looking only.
/usr/bin/lockf -k .slotphotos.lock python3 parts/sao_carlos/photos.py            list
/usr/bin/lockf -k .slotphotos.lock python3 parts/sao_carlos/photos.py 3 17 40    get these (1280 px) into cache/m/
--lists: only the plain category lists, they answer while the search is too busy"""
import json, math, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]/'docs/city'))
from photos import api, fetch, xy
CATS = ['Teatro Nacional de São Carlos', 'Largo de São Carlos', 'Largo de São Carlos (Lisbon)', 'São Luiz Teatro Municipal', 'Teatro São Luiz', 'Teatro Municipal São Luiz', 'Teatro São Luiz (Lisbon)', 'Museu do Chiado', 'Museu Nacional de Arte Contemporânea do Chiado',
        'Convento de São Francisco da Cidade', 'Convento de São Francisco (Lisbon)', 'Faculdade de Belas Artes da Universidade de Lisboa', 'Largo da Academia Nacional de Belas-Artes', 'Largo da Academia Nacional de Belas Artes', 'Largo da Academia Nacional de Belas Artes (Lisbon)',
        'Rua Serpa Pinto (Lisbon)', 'Rua António Maria Cardoso', 'Rua António Maria Cardoso (Lisbon)', 'Largo do Picadeiro', 'Largo do Picadeiro (Lisbon)', 'Rua Vítor Cordon', 'Rua Vítor Cordon (Lisbon)', 'Rua Victor Cordon (Lisbon)', 'Rua Capelo (Lisbon)', 'Rua Ivens (Lisbon)', 'Rua dos Duques de Bragança (Lisbon)', 'Calçada de São Francisco', 'Calçada de São Francisco (Lisbon)', 'Rua Paiva de Andrada', 'Travessa dos Teatros', 'Palácio Iglésias']
SKIP = re.compile(r'performance|people|exhibition|collection|interior|directors|singers|paintings|sculptures|alumni|faculty|posters|audio', re.I)
F = HERE/'data/photos.json'
if len(sys.argv) > 1 and sys.argv[1] != '--lists':
    rows = json.loads(F.read_text()); (HERE/'cache/m').mkdir(parents=True, exist_ok=True)
    for n in map(int, sys.argv[1:]):
        r = rows[n]; f = HERE/f'cache/m/{n}.jpg'; w = next((s for s in (1280, 960, 500) if s < r[4]), 500)
        if not f.exists(): f.write_bytes(fetch(re.sub(r'/\d+px-', f'/{w}px-', r[9])))
        print(f.name, r[0], r[1], r[2], r[3], flush=True)
    raise SystemExit
def add(pages, root):
    for q in pages:
        ii = q.get('imageinfo', [None])[0]
        if not ii or ii['width'] < 900 or q['title'] in rows or not q['title'].lower().endswith(('jpg', 'jpeg', 'png', 'tif')): continue
        m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip(); p = q.get('coordinates', [None])[0]
        rows[q['title']] = [q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *(xy(p['lat'], p['lon']) if p else (None, None)), root, ii.get('thumburl', '').split('?')[0]]
    F.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows.values()) + '\n]\n')
INFO = dict(prop='imageinfo|coordinates', colimit=500, iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')
ask = lambda **k: api(action='query', **k).get('query', {})
rows, B = ({r[0]: r for r in json.loads(F.read_text())} if F.exists() else {}), math.radians(341.9)      # known rows keep their numbers
for x, y, r in () if '--lists' in sys.argv else ((-345, -375, 75), (-405, -420, 90), (-330, -490, 80), (-235, -510, 80)):      # by place: everything taken in these circles
    e, n = x*math.cos(B) + y*math.sin(B), -x*math.sin(B) + y*math.cos(B)
    add(ask(generator='geosearch', ggscoord=f'{38.713798 + n/111000}|{-9.13937 + e/(111320*math.cos(math.radians(38.713798)))}', ggsradius=r, ggsnamespace=6, ggslimit=300, **INFO).get('pages', {}).values(), 'place'); print('place', x, y, len(rows), flush=True)
cats = [q['title'] for q in ask(titles='|'.join('Category:' + c for c in CATS)).get('pages', {}).values() if 'missing' not in q]
for w in () if '--lists' in sys.argv else ('São Carlos Lisboa teatro', 'Museu do Chiado', 'Teatro São Luiz Lisboa'): cats += [q['title'] for q in ask(list='search', srsearch=w, srnamespace=14, srlimit=12)['search'] if not SKIP.search(q['title'])]
cats = list(dict.fromkeys(cats)); print(cats, flush=True)
for c in cats[:22]: add(ask(generator='categorymembers', gcmtitle=c, gcmtype='file', gcmlimit=200, **INFO).get('pages', {}).values(), c[9:]); print(c, len(rows), flush=True)
for i, r in enumerate(rows.values()): print(i, r[1][:10], r[6], r[7], r[8][:26], '|', r[0][5:95])
