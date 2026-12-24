# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the castle from Wikimedia Commons, for looking only. Numbers are the rows of docs/city/photos/alfama-castle.json (title, date, licence, author); sky-<n> is a row of skyline.json.
python3 parts/castle/photos.py thumbs|get <n>...      -> parts/castle/cache/photos/<n>[-s].jpg (not in git)"""
import concurrent.futures as cf, json, pathlib, re, sys, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE/'cache/photos'; OUT.mkdir(parents=True, exist_ok=True)
LIST = {k: json.loads((HERE.parents[1]/f'docs/city/photos/{f}.json').read_text()) for k, f in (('', 'alfama-castle'), ('sky-', 'skyline'))}
def one(name, big):
    k, n = ('sky-', int(name[4:])) if name.startswith('sky-') else ('', int(name)); e = LIST[k][n]; p = OUT/f'{name}{"" if big else "-s"}.jpg'
    url = re.sub(r'/\d+px-', '/1920px-' if e[4] > 1920 else '/1280px-', e[9]) if big else e[9]
    for _ in range(5):
        if p.exists(): return
        try: p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-photo-lister/1.0'}), timeout=25).read())
        except urllib.error.HTTPError as x: time.sleep(min(int(x.headers.get('retry-after') or 3) + 1, 15))
        except OSError: time.sleep(1)
    print('missing', name)
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(lambda n: one(n, sys.argv[1] == 'get'), sys.argv[2:]))   # three at a time is what Wikimedia allows
    print(len(list(OUT.glob('*.jpg'))), 'pictures')
