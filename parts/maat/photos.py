# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the MAAT and the Tejo power station from Wikimedia Commons, for looking only (author and licence are in photos.json).
python3 parts/maat/photos.py list | thumbs <n>... | get <n>...    pictures go to reference/refs/maat-<n>.jpg (-s = small; not in git)"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P
P.CATS['maat'] = ['Exterior of Museu de Arte, Arquitetura e Tecnologia', 'MAAT footbridge', 'Quality images of Museu de Arte, Arquitetura e Tecnologia', 'Exterior of Museu da Electricidade']
if __name__ == '__main__':
    if sys.argv[1] == 'list': P.listing('maat')
    else: P.get('maat', [int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
