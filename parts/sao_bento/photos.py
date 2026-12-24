# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of this place, for looking only; the tool is docs/city/photos.py.  /usr/bin/lockf -k .slotphotos.lock python3 parts/sao_bento/photos.py ...
list      -> data/photos/sao-bento.json
get       -> the rows named in data/picks.txt (numbers, read when the turn comes), at most 40, into cache/m/"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'docs/city')); import photos as P
P.HERE = HERE / 'data'; (P.HERE / 'photos').mkdir(parents=True, exist_ok=True); PICKS = HERE / 'data/picks.txt'
CATS = ['Palácio de São Bento', 'Exterior of Palácio de São Bento', 'Rua de São Bento (Lisbon)', 'Calçada da Estrela (Lisbon)', 'Calçada da Estrela', 'Jardim das Francesinhas', 'Praça de São Bento (Lisbon)', 'Avenida Dom Carlos I (Lisbon)', 'Palacete de São Bento']
if sys.argv[1] == 'list':
    sub = [m['title'][9:] for m in P.api(action='query', list='categorymembers', cmtitle='Category:Palácio de São Bento', cmtype='subcat', cmlimit=100)['query']['categorymembers']]; print('subcategories', sub, flush=True)
    r = P.api(action='query', titles='|'.join('Category:' + c for c in CATS), prop='categoryinfo')['query']['pages'].values()
    n = {p['title'][9:]: p.get('categoryinfo', {}).get('files', 0) + p.get('categoryinfo', {}).get('subcats', 0) for p in r}; print(n, flush=True)
    P.AREAS = {'sao-bento': [c for c in CATS if n.get(c)]}; P.listing('sao-bento', words=('',), cap=100)
else:
    p = PICKS.read_text().split()[:40]; P.get('sao-bento', [*p, '--to', str(HERE / 'cache/m')])
