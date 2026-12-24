# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Download the chosen reference photos at up to 1920 px (for looking only, never as textures)."""
import concurrent.futures as cf, json, pathlib, re, sys, time, urllib.error, urllib.request
idx = list(json.loads(pathlib.Path('reference/index.json').read_text()).items())
def dl(i):
    t, e = idx[i]; p = pathlib.Path(f'reference/refs/{i:03d}.jpg')
    url = re.sub(r'/\d+px-', '/1920px-' if e['w'] > 1920 else '/1280px-', e['thumb'])  # listed sizes only: originals get rate limited
    for _ in range(4):
        if p.exists(): return True
        try: p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-photo-lister/1.0'}), timeout=25).read())
        except urllib.error.HTTPError as x: time.sleep(min(int(x.headers.get('retry-after') or 3) + 1, 12))
        except Exception: time.sleep(1)
    return p.exists()
ids = [int(x) for x in sys.argv[1:]]
with cf.ThreadPoolExecutor(3) as ex: ok = list(ex.map(dl, ids))
print(sum(ok), 'of', len(ids), 'missing', [i for i, k in zip(ids, ok) if not k])
