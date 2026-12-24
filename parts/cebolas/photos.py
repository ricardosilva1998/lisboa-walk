# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos, for looking only. a<n> = position in docs/city/photos/alfama-castle.json, c<n> = in praca-do-comercio.json, r<n> = in riverfront.json (author and licence there).
/usr/bin/lockf -k .slotphotos.lock python3 parts/cebolas/photos.py 500|1280|1920 a1385 c975 ...      pictures go to reference/refs/ceb-<n>.jpg (-s = 500 px; not in git)"""
import json, pathlib, sys, time, urllib.error, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[2]; L = {'a': 'alfama-castle', 'c': 'praca-do-comercio', 'r': 'riverfront'}; L = {k: json.loads((ROOT / f'docs/city/photos/{v}.json').read_text()) for k, v in L.items()}
size = sys.argv[1]
for n in sys.argv[2:]:
    f = ROOT / f"reference/refs/ceb-{n}{'-s' if size == '500' else ''}.jpg"
    if f.exists(): continue
    url = L[n[0]][int(n[1:])][9].replace('/500px-', f'/{size}px-')
    for i in range(4):
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-photos/1.0'}), timeout=60).read()); break
        except urllib.error.HTTPError as e: print(n, e.code); time.sleep(int(e.headers.get('Retry-After') or 5)) if e.code == 429 else None
        if i == 3: print(n, 'not loaded')
    time.sleep(.6)
