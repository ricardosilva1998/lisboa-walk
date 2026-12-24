# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of Saldanha from Wikimedia Commons, for looking only: docs/city/photos.py with our own categories, and what was taken along the axis.
/usr/bin/lockf -k .slotphotos.lock python3 parts/saldanha/photos.py list | get <n>... --to reference/refs/saldanha [--w 1280]      list: docs/city/photos/saldanha.json, about 2 minutes (10 questions a minute are allowed)"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'docs/city'))
import photos
photos.AREAS = {'saldanha': ['Praça Duque de Saldanha (Lisbon)', 'Avenida Fontes Pereira de Melo', 'Avenida da República (Lisbon)', 'Atrium Saldanha', 'Saldanha Residence', 'FPM41', 'Avenidas Novas', 'Pastelaria Versailles', 'Maternidade Alfredo da Costa', 'Praça de Touros do Campo Pequeno']}
SPOTS = [(38.73325, -9.14520, 250), (38.73050, -9.14790, 250), (38.73720, -9.14560, 300), (38.74080, -9.14640, 300)]      # the square, Fontes, República twice

def near():
    f = photos.HERE / 'photos/saldanha.json'; rows = json.loads(f.read_text()); have = {r[0] for r in rows}; spots = {}
    for la, lo, r in SPOTS:
        for g in photos.api(action='query', list='geosearch', gscoord=f'{la}|{lo}', gsradius=r, gslimit=500, gsnamespace=6)['query']['geosearch']: spots[g['title']] = photos.xy(g['lat'], g['lon'])
    new = sorted(set(spots) - have); print(len(spots), 'taken along the axis,', len(new), 'new', flush=True)
    for i in range(0, len(new), 50):
        for q in photos.api(action='query', titles='|'.join(new[i:i + 50]), prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist')['query']['pages'].values():
            ii = q.get('imageinfo', [None])[0]
            if not ii or ii['width'] < 1000: continue
            m = ii.get('extmetadata', {}); v = lambda k: re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')).strip()
            rows.append([q['title'], v('DateTimeOriginal')[:16], v('LicenseShortName'), v('Artist')[:60], ii['width'], ii['height'], *spots[q['title']], 'taken near', ii.get('thumburl', '').split('?')[0]])
    f.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n'); print(len(rows), 'in the list')
if __name__ == '__main__':
    if sys.argv[1] == 'list': photos.listing('saldanha', ('',), 100); near()
    else: photos.get('saldanha', sys.argv[2:])
