# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Free photos of this place, for looking only; the tool is docs/city/photos.py.
python3 parts/belem_palace/photos.py list | get <n> [<n>...]      list -> data/photos.json, pictures -> cache/m/"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'docs/city')); import photos as P
P.HERE = HERE / 'data'; (P.HERE / 'photos').mkdir(parents=True, exist_ok=True)
P.AREAS = {'belem': ['Exterior of Palácio Nacional de Belém', 'Jardim Afonso de Albuquerque', 'Praça Afonso de Albuquerque (Lisboa)', 'Exterior of Museu Nacional dos Coches', 'Exterior of Picadeiro Real de Belém', 'Grounds of Palácio Nacional de Belém', 'Buildings of the Palácio Nacional de Belém']}
if sys.argv[1] == 'check': P.check()
elif sys.argv[1] == 'list': P.listing('belem', cap=120)
else: P.get('belem', [*sys.argv[2:], '--to', str(HERE / 'cache/m')])
