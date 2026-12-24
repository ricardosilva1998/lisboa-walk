# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the Torre de Belém from Wikimedia Commons, for looking only (author and licence are in photos.json).
python3 parts/torre_belem/photos.py list [<category>...] | thumbs <n>... | get <n>...    pictures go to reference/refs/torre_belem-<n>.jpg (-s = small; not in git)"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P
P.CATS['torre_belem'] = ['Torre de Belém', 'Details of Torre de Belém', 'Exterior of Torre de Belém', 'Architectural elements of Torre de Belém', 'Quality images of Torre de Belém', 'Remote views of Torre de Belém', 'Views from Torre de Belém', 'Panoramas of Torre de Belém']
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        P.CATS['torre_belem'] = sys.argv[2:] or P.CATS['torre_belem']      # the list keeps what it has: name only what is missing
        P.listing('torre_belem')
    else: P.get('torre_belem', [int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
