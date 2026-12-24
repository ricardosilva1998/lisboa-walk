# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the Convento do Carmo from Wikimedia Commons, for looking only (author and licence are in photos.json).
python3 parts/carmo/photos.py list | thumbs <n>... | get <n>...    pictures go to reference/refs/carmo-<n>.jpg (-s = small; not in git)"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P
P.CATS['carmo'] = ['Igreja do Convento do Carmo (Lisbon)'] + [c + ' Igreja do Convento do Carmo ' + d for c, d in (('Apse of', 'de Lisboa (exterior)'), ('Apse of', 'de Lisboa (interior)'), ('Main portal of', 'de Lisboa'), ('Nave of', '(Lisbon)'), ('Side portal of', '(Lisbon)'), ('Transept of', '(Lisbon)'), ('Apse chapels of', '(Lisbon)'))] + ['South facade of Convento do Carmo de Lisboa', 'West facade of Convento do Carmo de Lisboa']
if __name__ == '__main__':
    if sys.argv[1] == 'list': P.listing('carmo')
    else: P.get('carmo', [int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
