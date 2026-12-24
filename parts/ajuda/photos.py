# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of this place, for looking only; the tool is docs/city/photos.py.
python3 parts/ajuda/photos.py check | list | get <n> [<n>...]      list -> data/photos/ajuda.json, pictures -> cache/m/"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'docs/city')); import photos as P
P.HERE = HERE / 'data'; (P.HERE / 'photos').mkdir(parents=True, exist_ok=True)
P.AREAS = {'ajuda': ['Palácio Nacional da Ajuda', 'Exterior of Palácio Nacional da Ajuda', 'Museu do Tesouro Real', 'Torre do Galo (Ajuda)', 'Torre do Galo', 'Jardim Botânico da Ajuda', 'Largo da Ajuda', 'Jardim das Damas (Lisboa)']}
if sys.argv[1] == 'check': P.check()
elif sys.argv[1] == 'list': P.listing('ajuda', words=('',), cap=100)
else: P.get('ajuda', [*sys.argv[2:], '--to', str(HERE / 'cache/m')])
