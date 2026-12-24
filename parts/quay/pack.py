# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Main's package with both quays and the ferry station in it: python3 parts/quay/pack.py <site folder of the package>  -> parts/quay/cache/site (a clone, costs almost no space; the package itself is never changed). After parts/aurea_south/pack.py.
Files the package has stay as they are; only our three places and what they import and it lacks come from the working copy. Also city/index.html, which no package has: parts/quay/walk.mjs opens that page. Delete the copy afterwards."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]; OLD = pathlib.Path(sys.argv[1]).resolve(); S = R / 'parts/quay/cache/site'; NEW = ['quay', 'quay_east', 'sul_sueste']; new = []
assert (OLD / 'app/places.json').exists() and OLD != S, 'give the site folder of a package'
if S.exists(): shutil.rmtree(S)
subprocess.run(['cp', '-cR', str(OLD), str(S)], check=True)
def take(f):
    if (OLD / f).exists() and f.split('/')[1] not in NEW: return
    b = (R / f).read_bytes(); t = S / f; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(b.replace(b'/node_modules/three/', b'/lib/three/') if t.suffix in ('.js', '.html') else b); new.append(f)
todo = [f'parts/{n}/near.js' for n in NEW]
while todo:
    f = os.path.normpath(todo.pop())
    if f in new or (OLD / f).exists(): continue
    take(f); s = (R / f).read_text(); base = f.split('/')[1]; todo += [str(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from '((?:\.\.?|/parts|/city|/app)/[^']+\.js)'", s)]
    if base not in NEW: continue      # of a lender only its code
    for m in re.findall(r"kit\.load\('([^']+)'", s): take(f"parts/{m if m.endswith('.glb') else m + '.glb'}")
    for m in re.findall(r"'(?:\./|/parts/\w+/)((?:data/)?[\w-]+\.json)'", s): take(f'parts/{base}/{m}')
for n in NEW:
    p = f'parts/{n}/place.json'; new.remove(p) if p in new else None; take(p); [take(f'parts/{m}.glb') for m in json.loads((R / p).read_text()).get('files', []) if f'parts/{m}.glb' not in new]
for n in NEW: p = S / f'parts/{n}/place.json'; d = json.loads(p.read_text()); early = [*dict.fromkeys(d.get('files', []) + [m.removesuffix('.glb') for m in re.findall(r"kit\.load\('([^']+)'", (R / f'parts/{n}/near.js').read_text())])]; p.write_text(json.dumps({**d, 'early': early})); print(n, 'early', *early)      # as publish/build.py writes it: fetched while Rossio is still being unpacked
take('city/index.html'); p = S / 'app/places.json'; L = json.loads(p.read_text()); p.write_text(json.dumps(L + [n for n in NEW if n not in L]))
print(len(new), 'files taken (sha256, 12 characters):'); [print(' ', hashlib.sha256((R / f).read_bytes()).hexdigest()[:12], f) for f in sorted(new)]
for c in (['uv', 'run', '-q', '--with', 'shapely', '--with', 'numpy', 'python', 'parts/sky/walls.py', str(S)], ['python3', 'parts/sky/clamp.py', str(S)], ['python3', 'publish/files.py', str(S)]): r = subprocess.run(c, cwd=R, capture_output=True, text=True); print(c[-2], r.returncode, (r.stdout + r.stderr)[-500:])
