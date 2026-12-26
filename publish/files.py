# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does every file that the walk will ask for exist? Before a release, on the package: python3 publish/files.py [site folder]
After it, on the server: python3 publish/files.py [site folder] https://lisboa-walk-production.up.railway.app
Nobody lands before a place is complete (23 December 2026), so one missing file would keep visitors out for good.
shortcut: reads names from lists (.json) only; names that code puts together show up as errors in publish/check.mjs."""
import concurrent.futures, json, os, pathlib, re, sys, urllib.request
NAME = re.compile(r'^[\w./-]+\.(?:webp|svg|glb|bin|json|js|exr|gz|woff2|png|jpg)$')

LOADS = re.compile(r'''^\s*(?:import|export|\})[^'"()\n]*['"](\.{0,2}/[^'"]+\.js)['"]''', re.M)

def names(x):
    if isinstance(x, str): yield from [x] if NAME.match(x) else []
    elif isinstance(x, (dict, list)):
        for v in x.values() if isinstance(x, dict) else x: yield from names(v)

def model(p): return f'parts/{p}.glb' if '/' in p else f'parts/{p}/part.glb'

def missing(site):
    read = lambda f: json.loads((site / f).read_text()); want = {}
    for f in site.rglob('*.json'):
        d = json.loads(f.read_text()); notes = {site / 'parts/figueira/ground.json': 'instances', **{site / d / 'data/hide.json': 'edges' for d in ('far', 'far-luz', 'far-alvalade')}}.get(f); d = {k: v for k, v in d.items() if k != notes} if notes else d      # these name where a piece came from; the pieces themselves are in things.glb (parts/figueira/things.mjs), the edges of the city and of the small cities are cut in by their build
        for n in names(d): want[n[1:] if n[0] == '/' else str((f.parent / n).relative_to(site))] = f
    for f in ('app/walk.json', 'app/later.json'): want.update({model(p): f for p in read(f)})
    for p in read('app/places.json'):
        f = f'parts/{p}/place.json'; want[f] = 'app/places.json'
        if (site / f).exists(): want.update({model(q): f for k in ('files', 'early') for q in read(f).get(k, [])}); want[f'parts/{p}/near.js'] = f
    for f in site.rglob('*.js'):      # one module missing and the whole place does not open (walls/riverside.js, 23 December)
        for n in LOADS.findall(f.read_text()): want.setdefault(n[1:] if n[0] == '/' else os.path.normpath((f.parent / n).relative_to(site)), f.relative_to(site))
    looks = site / 'parts/walls/places.js'      # a place that asks for a wall look this file lacks does not open at all, and only the console says so (Santo Antão's church_white, 24 December)
    known = set(re.findall(r'^  (\w+): \{', looks.read_text().split('export const PLACES')[0], re.M)) if looks.exists() else set()
    unknown = [f'wall look {n} (named in {f.relative_to(site)}, not in parts/walls/places.js)' for f in site.glob('parts/*/*.js') for n in set(re.findall(r"\blook: '(\w+)'", f.read_text())) if n not in known]
    want.update({f'far/tiles/{t[0]}.tile': 'far/data/index.json' for t in read('far/data/index.json')['tiles']})
    return unknown + [f'{n} (named in {f})' for n, f in sorted(want.items()) if not (site / n).is_file() or not (site / n).stat().st_size], len(want)

def answers(site, url):
    def ask(f):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'{url}/{f.relative_to(site)}', method='HEAD', headers={'Accept-Encoding': 'identity'}), timeout=30) as r:
                n = r.headers.get('content-length'); return None if r.status == 200 and n in (None, str(f.stat().st_size)) else f'{f.relative_to(site)}: {r.status}, {n} bytes instead of {f.stat().st_size}'
        except Exception as e: return f'{f.relative_to(site)}: {e}'
    files = [f for f in site.rglob('*') if f.is_file()]
    with concurrent.futures.ThreadPoolExecutor(16) as pool: return [x for x in pool.map(ask, files) if x], len(files)

if __name__ == '__main__':
    site = pathlib.Path(next((a for a in sys.argv[1:] if '://' not in a), pathlib.Path(__file__).resolve().parent.parent / '.public/site')); url = next((a.rstrip('/') for a in sys.argv[1:] if '://' in a), None)
    bad, n = answers(site, url) if url else missing(site)
    print(n, 'files asked for,', len(bad), 'missing or wrong'); print('\n'.join(bad[:40])); sys.exit(bool(bad))
