# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our three zones in a copy of a trial package, for the walk and for tools/waysout.mjs:   python3 parts/alcantara/pack.py <package>/.public/site     -> parts/alcantara/cache/pkg/site, and .../pkg/without
--city far/cache/next/far-2350: that simple city instead of the package's, in both copies. --also santos,maat,belem_river: neighbours too, all their files outside cache/ (only for the walk over the border, no release does it like this).
Copies by APFS clone (no bytes), never changes the package. Own files are overwritten; a shared file is only added when it is missing. One that differs is named: with --shared it is taken from the folder too.
Then, as sky says: walls.py and clamp.py on the copy. Collecting files: the rules of publish/build.py, which cannot be imported (it deletes .public/site)."""
import json, os, pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; OURS = os.environ.get('ONLY', 'alcantara,rocha,junqueira').split(','); FROM = pathlib.Path(sys.argv[1]).resolve(); OUT = ROOT / 'parts/alcantara/cache' / os.environ.get('PKG', 'pkg'); SITE = OUT / 'site'
opt = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else ''; ALSO = [n for n in opt('--also').split(',') if n]
assert (FROM / 'app/places.json').exists(), f'no package in {FROM}'
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True); subprocess.run(['cp', '-Rc', str(FROM), str(SITE)], check=True)
if c := opt('--city'):
    for d in ('tiles', 'data'): shutil.rmtree(SITE / 'far' / d); subprocess.run(['cp', '-Rc', str(ROOT / c / d), str(SITE / 'far' / d)], check=True)
text = lambda f: f.read_text().replace('/node_modules/three/', '/lib/three/'); plain = lambda s: re.sub(r'\?v=\d+', '', s); added, differ = [], []
def put(f):
    a, b, own = ROOT / f, SITE / f, f.split('/')[1] in OURS + ALSO; code = a.suffix == '.js'; assert a.exists(), f'{f} is not there'
    if a.suffix == '.glb' and (p := a.with_name(a.stem + '_public.glb')).exists(): a = p
    if b.exists() and not own:
        if code and plain(b.read_text()) == plain(text(a)) or not code and b.read_bytes() == a.read_bytes(): return
        if a.suffix == '.glb': return          # packed smaller by the release, not comparable
        differ.append(f)
        if '--shared' not in sys.argv: return
    b.parent.mkdir(parents=True, exist_ok=True); b.write_text(text(a)) if code else shutil.copyfile(a, b); added.append(f)
seen, todo = set(), [f'parts/{n}/near.js' for n in OURS + ALSO]
while todo:
    f = todo.pop()
    if f in seen: continue
    seen.add(f); put(f); t = (ROOT / f).read_text(); n = f.split('/')[1]; names = OURS if f == 'parts/alcantara/stretch.js' else [n]
    for d in set(re.findall(r"['`](?:\./|/parts/\w+/|\$\{\w+\})?(\w[\w./-]*\.(?:json|webp|bin|png|jpg))['`]", t)): [put(f'parts/{m}/{d}') for m in names if (ROOT / f'parts/{m}/{d}').exists()]
    todo += [os.path.normpath(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from ['\"]((?:\.\.?|/parts)/[^'\"]+\.js)['\"]", t)]
for n in ALSO:
    for f in (ROOT / 'parts' / n).rglob('*'):
        if f.suffix in ('.json', '.glb', '.webp', '.bin', '.png', '.jpg') and not {'cache', 'shots', 'tex', 'reference'} & set(f.relative_to(ROOT / 'parts' / n).parts) and not f.stem.endswith('_public'): put(str(f.relative_to(ROOT)))
    for m in sorted({m for j in seen for m in re.findall(r"load\('([\w/-]+\.glb)'\)", (ROOT / j).read_text())} | {m + '.glb' for m in json.loads((ROOT / f'parts/{n}/place.json').read_text()).get('files', [])}): (ROOT / 'parts' / m).exists() and put(f'parts/{m}')
for n in OURS:
    sheet = json.loads((ROOT / f'parts/{n}/place.json').read_text()); [put(f'parts/{m}.glb') for m in sheet['files']]; [put(f'parts/{n}/{d}') for d in ('data/walk.json', 'data/trees.json', 'data/order_spots.json') if (ROOT / f'parts/{n}/{d}').exists()]
    (SITE / f'parts/{n}/place.json').write_text(json.dumps({**sheet, 'early': sheet['files']}, ensure_ascii=False))
p = SITE / 'app/places.json'; now = json.loads(p.read_text()); p.write_text(json.dumps(now + [n for n in OURS + ALSO if n not in now]))
(SITE / 'city/index.html').write_text((ROOT / 'city/index.html').read_text().replace('/node_modules/three/', '/lib/three/'))          # the plain test page, for look.mjs --root; not part of a release
subprocess.run(['cp', '-Rc', str(FROM), str(OUT / 'without')], check=True)
if c:
    shutil.rmtree(OUT / 'without/far'); subprocess.run(['cp', '-Rc', str(SITE / 'far'), str(OUT / 'without/far')], check=True)
shutil.copyfile(SITE / 'city/index.html', OUT / 'without/city/index.html')          # the package as it is: pauses without our places
(OUT / 'from').write_text(str(FROM)); print(len(added), 'files put in:', ', '.join(added)); print('SHARED FILES THAT DIFFER:', ', '.join(differ) or 'none')
