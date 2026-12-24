# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos for Largo Trindade Coelho and São Pedro de Alcântara from Wikimedia Commons, for looking only.
/usr/bin/lockf -k .slotphotos.lock python3 parts/sao_roque/photos.py list [category...] | thumbs <n>... | get <n>...    (at most 30 per turn)
All candidates: cache/candidates.json. Pictures: reference/refs/sao_roque/saoroque-<n>.jpg (-s = small; not in git)."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P
HERE = pathlib.Path(__file__).resolve().parent; LIST = HERE / 'cache/candidates.json'; REF = P.REF / 'sao_roque'
CATS = ['Quiosques e monumentos escultóricos no Largo Trindade Coelho', 'Sede da Santa Casa da Misericórdia de Lisboa', 'Instituto dos Vinhos do Douro e do Porto (Lisbon office)', 'Chafariz de São Pedro de Alcântara', 'Azulejo panel in Miradouro de São Pedro de Alcântara', 'Upper station of Elevador da Glória', 'Miradouro de São Pedro de Alcântara', 'Jardim de São Pedro de Alcântara', 'Igreja de São Roque (Lisbon)', 'Exterior of Igreja de São Roque (Lisbon)', 'Largo Trindade Coelho', 'Largo Trindade Coelho (Lisbon)',
        'Palácio Ludovice', 'Palácio Ludovice (Lisbon)', 'Monumento a Eduardo Coelho', 'Monumento a Eduardo Coelho (Lisbon)', 'Rua de São Pedro de Alcântara', 'Rua de São Pedro de Alcântara (Lisbon)', 'Museu de São Roque', 'Calçada da Glória', 'Calçada da Glória (Lisbon)']
def listing(cats):
    old = {} if LIST.exists() else json.loads((P.ROOT / 'docs/city/photos/bairro-alto-bica.json').read_text())
    out = json.loads(LIST.read_text()) if LIST.exists() else {e[0]: dict(date=e[1], lic=e[2], by=e[3], w=e[4], h=e[5], x=e[6], y=e[7], cat=e[8], thumb=e[9]) for e in old}   # index = line in that file, new ones follow
    for c in cats or CATS:
        r = P.api(list='categorymembers', cmtitle='Category:' + c, cmtype='subcat', cmlimit=100); n = 0
        subs = [q['title'][9:] for q in r.get('query', {}).get('categorymembers', [])]; cont = {}
        while True:
            r = P.api(generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=50, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500, iiextmetadatafilter='DateTimeOriginal|LicenseShortName|Artist', **cont)
            for q in r.get('query', {}).get('pages', {}).values():
                t = q['title']; ii = q.get('imageinfo', [{}])[0]; v = lambda k: re.sub('<[^>]+>', '', ii.get('extmetadata', {}).get(k, {}).get('value', ''))
                if t.lower().endswith(('.jpg', '.jpeg', '.png')): n += 1; out.setdefault(t, dict(date=v('DateTimeOriginal')[:20], lic=v('LicenseShortName'), by=v('Artist')[:80], w=ii.get('width'), h=ii.get('height'), x=None, y=None, cat=c, thumb=ii.get('thumburl')))
            if 'continue' not in r: break
            cont = r['continue']
        print(c, n, 'subcategories', subs, flush=True)
    LIST.write_text(json.dumps(out, ensure_ascii=False, indent=0)); print('total', len(out))
def get(ids, want):
    assert len(ids) <= 30, 'at most 30 per turn'
    idx = list(json.loads(LIST.read_text()).values())
    for n in ids:
        e = idx[n]; p = REF / f'saoroque-{n}{"" if want > 500 else "-s"}.jpg'
        if not p.exists(): p.write_bytes(P.fetch(re.sub(r'/\d+px-', f'/{want if e["w"] > want else 1280 if e["w"] > 1280 < want else 500}px-', e['thumb'])))
if __name__ == '__main__':
    if sys.argv[1] == 'list': listing(sys.argv[2:])
    else: get([int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
