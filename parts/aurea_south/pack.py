# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A trial package with our street in it: python3 parts/aurea_south/pack.py <site folder of the package> [new folder, default parts/aurea_south/cache/site]. The package itself is never changed; the copy is a clone and costs almost no space. After parts/douradores/site.py.
From the working copy come: our street, the neighbours it borders on (NEW), Carmo's cut at Grandella (CARMO) and what these import that the package lacks. Shared files the package has stay as they are (rows.js, city/, stairs/, windows/, walls/), but not ground/ (shade, unbroken white bars), baixa_cross/ and conceicao/ (code of NEW), roofs.js (the package's own does not know `by` in our roof lists)."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]; OLD = pathlib.Path(sys.argv[1]).resolve(); S = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else R / 'parts/aurea_south/cache/site').resolve()
NEW = ['aurea_south', 'cross_justa', 'cross_assuncao', 'cross_vitoria', 'nicolau_west', 'conceicao_west']; CARMO = [f'parts/carmo_streets/{f}' for f in ('place.json', 'near.js', 'passage.js', 'openings.js', 'data/houses.json', 'data/bodies.json')] + ['parts/carmo/place.json', 'parts/carmo/data/walk.json']
assert (OLD / 'app/places.json').exists() and OLD not in (S, *S.parents) and S not in (OLD, *OLD.parents) and 'cache' in S.parts, 'give the package and a folder in a cache/'
if S.exists(): shutil.rmtree(S)
S.parent.mkdir(parents=True, exist_ok=True); subprocess.run(['cp', '-cR', str(OLD), str(S)], check=True)
MINE = {*NEW, 'baixa_cross', 'conceicao', 'ground'}; keep = lambda f: (OLD / f).exists() and f != 'parts/roofs/roofs.js' and f not in CARMO and not (f.startswith('parts/') and f.split('/')[1] in MINE)
new, seen = [], set(); three = lambda f: (R / f).read_text().replace('/node_modules/three/', '/lib/three/').encode() if f.endswith('.js') else (R / f).read_bytes()      # the package has three.js in lib/
def take(f):
    if f in new or keep(f): return
    t = S / f; t.parent.mkdir(parents=True, exist_ok=True); b = three(f)
    if not t.exists() or t.read_bytes() != b: t.write_bytes(b); new.append(f)
todo = [f'parts/{n}/near.js' for n in NEW] + [f for f in CARMO if f.endswith('.js')]
while todo:
    f = os.path.normpath(todo.pop())
    if f in seen or keep(f): continue
    seen.add(f); take(f); s = (R / f).read_text(); base = f.split('/')[1]; todo += [str(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from '((?:\.\.?|/parts|/city|/app)/[^']+\.js)'", s)]
    for m in re.findall(r"""['"`](?:\./|\$\{\w+\}/?)?([\w./-]+\.(?:glb|webp|bin|png|jpg|json))['"`]""", s): [take(c) for c in (f'parts/{base}/{m}', m.lstrip('/'), f'parts/{m}') if (R / c).is_file()]      # files a module names in its own folder, or in full
for n in NEW:
    [take(str(p.relative_to(R))) for p in sorted((R / f'parts/{n}').rglob('*')) if p.suffix in ('.json', '.glb', '.bin', '.webp') and not {'cache', 'shots', 'tex'} & set(p.relative_to(R).parts)]
    [take(f'parts/{m}.glb') for m in json.loads((R / f'parts/{n}/place.json').read_text()).get('files', [])]
[take(f) for f in [*CARMO, 'parts/roofs/roofs.js']]
p = S / 'app/places.json'; L = json.loads(p.read_text()); p.write_text(json.dumps(L + [n for n in NEW if n not in L]))
print(len(new), 'files taken (sha256, 12 characters):'); [print(' ', hashlib.sha256((R / f).read_bytes()).hexdigest()[:12], f) for f in sorted(new)]
subprocess.run(['uv', 'run', '-q', '--with', 'shapely', '--with', 'numpy', 'python', 'parts/sky/walls.py', str(S)], check=True, cwd=R)      # nobody walks into the houses our places replace
subprocess.run([sys.executable, 'parts/sky/clamp.py', str(S)], check=True, cwd=R)      # sky's last step of every package
