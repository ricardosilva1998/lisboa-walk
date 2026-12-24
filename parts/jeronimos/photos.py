# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the Mosteiro dos Jerónimos from Wikimedia Commons, for looking only (author and licence are in photos.json).
python3 parts/jeronimos/photos.py list [<category>...] | thumbs <n>... | get <n>...    pictures go to reference/refs/jeronimos-<n>.jpg (-s = small; not in git)"""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools'); import guard
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P, random, time, urllib.error, urllib.request
def fetch(url):
    """Many sessions share one allowance at Wikimedia: wait as long as it asks, and keep waiting."""
    for _ in range(40):
        try: r = urllib.request.urlopen(urllib.request.Request(url, headers=P.UA), timeout=40).read(); time.sleep(6); return r
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('retry-after') or 30) + random.uniform(1, 8))
    raise SystemExit('commons unavailable, try later')
P.fetch = fetch
P.CATS['jeronimos'] = ['Exterior of Mosteiro dos Jerónimos', 'Former dormitory of Mosteiro dos Jerónimos', 'Igreja de Santa Maria de Belém', 'Quality images of Mosteiro dos Jerónimos', 'Largo dos Jerónimos', 'Panoramas of Mosteiro dos Jerónimos']
if __name__ == '__main__':
    if sys.argv[1] == 'list': P.CATS['jeronimos'] = sys.argv[2:] or P.CATS['jeronimos']; P.listing('jeronimos')
    else: P.get('jeronimos', [int(a) for a in sys.argv[2:]], 1920 if sys.argv[1] == 'get' else 500)
