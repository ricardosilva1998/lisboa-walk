# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Praça do Município and Rua do Arsenal, for looking only. Numbers = position in docs/city/photos/praca-do-comercio.json (author and licence there).
/usr/bin/lockf -k .slotphotos.lock python3 parts/municipio/photos.py [500|1280|1920] <n>...      pictures go to reference/refs/mun-<n>.jpg (-s = 500 px; not in git)"""
import json, pathlib, sys, time, urllib.request, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[2]; L = json.loads((ROOT / 'docs/city/photos/praca-do-comercio.json').read_text())
size = sys.argv[1]
for n in sys.argv[2:]:
    f = ROOT / f"reference/refs/mun-{n}{'-s' if size == '500' else ''}.jpg"
    if f.exists(): continue
    url = L[int(n)][9].replace('/500px-', f'/{size}px-')
    for i in range(4):
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-photos/1.0'}), timeout=60).read()); break
        except urllib.error.HTTPError as e: print(n, e.code); time.sleep(int(e.headers.get('Retry-After') or 5)) if e.code == 429 else None
        if i == 3: print(n, 'not loaded')
    time.sleep(.6)
