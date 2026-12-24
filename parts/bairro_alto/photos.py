# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the lanes, for looking only (list: docs/city/photos/bairro-alto-bica.json, author and licence there).
/usr/bin/lockf -k .slotphotos.lock python3 parts/bairro_alto/photos.py 2 3 4      -> reference/refs/bairro/<nr>.jpg (not in git)"""
import json, pathlib, re, sys, time, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[2]; L = json.loads((ROOT / 'docs/city/photos/bairro-alto-bica.json').read_text()); assert len(sys.argv) <= 31, 'at most 30 a turn'
for n in map(int, sys.argv[1:]):
    p = ROOT / f'reference/refs/bairro/{n}.jpg'; url = re.sub(r'/\d+px-', '/1280px-', L[n][9]); assert url.startswith('https://') and 'wikimedia.org/' in url
    if p.exists(): continue
    try: p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-photo-lister/1.0'}), timeout=25).read()); print(n, L[n][0][5:60], L[n][2], L[n][3])
    except Exception as e: print(n, 'failed', e)
    time.sleep(1)
