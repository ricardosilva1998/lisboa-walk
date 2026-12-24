# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A folder of links to walk on: a trial package (its `site` folder) with the test tools beside it. What the package has is used as it is; only files it lacks come from the repo.
python3 parts/santa_apolonia/root.py <package>      -> cache/root/"""
import json, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; ME = ROOT / 'parts/santa_apolonia'; NAME = 'santa_apolonia'
NEEDS = [NAME, 'museu_militar', 'cebolas', 'props', 'vehicles', 'chiado', 'walls', 'ground', 'roofs', 'windows']      # folders near.js takes files from
SKIP = {'cache', 'shots', '__pycache__', 'photos', 'refs'}
def link(to, at): at.symlink_to(to.resolve())
def merge(first, second, out):      # first wins; a folder that only one of them has becomes one link
    out.mkdir(); a = {f.name: f for f in first.iterdir()} if first.is_dir() else {}; b = {f.name: f for f in second.iterdir() if f.name not in SKIP} if second.is_dir() else {}; lent = 0
    for n in a.keys() | b.keys():
        if n in a and n in b and a[n].is_dir(): lent += merge(a[n], b[n], out / n)
        elif n in a: link(a[n], out / n)
        else: link(b[n], out / n); lent += 1
    return lent
def make(site, out):
    if out.exists(): shutil.rmtree(out)      # links only, what they point to stays
    out.mkdir(parents=True); names = [n for n in json.loads((site / 'app/places.json').read_text()) if n != NAME]
    for f in site.iterdir():
        if f.name not in ('app', 'far', 'parts', 'tools'): link(f, out / f.name)
    if not (site / 'city/index.html').exists():      # a packed site has no test page; without it the page never gets ready and says nothing (zone.mjs, 24 December)
        (out / 'city').unlink(); (out / 'city').mkdir(); [link(f, out / 'city' / f.name) for f in (site / 'city').iterdir()]
        (out / 'city/index.html').write_text((ROOT / 'city/index.html').read_text().replace('/node_modules/three/', '/lib/three/'))
    link(ROOT / 'tools', out / 'tools'); (out / 'far').mkdir(); (out / 'app').mkdir(); (out / 'parts').mkdir()
    for f in (site / 'far').iterdir():
        if f.name != 'cache': link(f, out / 'far' / f.name)
    link(ROOT / 'far/cache', out / 'far/cache')      # ways.json for the check of the streets
    for f in (site / 'app').iterdir():
        if f.name != 'places.json': link(f, out / 'app' / f.name)
    (out / 'app/places.json').write_text(json.dumps(names + [NAME]))
    needs = [] if (site / 'parts' / NAME / 'near.js').exists() else NEEDS      # we are in the package: lend nothing, so that a missing file shows
    for f in (site / 'parts').iterdir():
        if f.name not in needs: link(f, out / 'parts' / f.name)
    return names, {n: merge(site / 'parts' / n, ROOT / 'parts' / n, out / 'parts' / n) for n in needs}
if __name__ == '__main__':
    site = pathlib.Path(sys.argv[1]).resolve(); site = next(s for s in (site, site / 'site', site / '.public/site') if (s / 'app/places.json').exists())
    names, _ = make(site, ME / 'cache/root'); own = site / 'parts' / NAME / 'near.js'
    print(site, len(names), 'places beside us;', 'we are IN the package' + ('' if own.read_text() == (ME / 'near.js').read_text() else ', but its near.js is not the one in the repo') if own.exists() else 'we are NOT in the package: our files come from the repo')
    print('city', __import__('hashlib').sha1((site / 'far/data/index.json').read_bytes()).hexdigest()[:8])
