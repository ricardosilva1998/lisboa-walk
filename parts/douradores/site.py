# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A trial package for our walks: main's base for r34 (r33go as online, city far-2200), Rua dos Douradores, the crossing at Assuncao, and Madalena's working copy: python3 parts/douradores/site.py -> cache/site (a clone, costs no space). Delete it afterwards.
Takes from the working copy: those places and what they import that the package does not have. Shared files it has stay as they are (rows.js, city/, stairs: Chiado is changing them, next.md 23:42), but not parts/ground: cross_assuncao_east needs its new lay-next.js (shade)."""
import json, os, pathlib, re, shutil, subprocess
R = pathlib.Path(__file__).resolve().parents[2]; OLD = R / 'parts/sky/cache/w/r33go/.public/site'; S = R / 'parts/douradores/cache/site'
NEW = ['douradores', 'cross_assuncao_east']      # Fanqueiros, Sao Nicolau and Conceicao are online since r33
if S.exists(): shutil.rmtree(S)
subprocess.run(['cp', '-cR', str(OLD), str(S)], check=True)
MINE = {*NEW, 'baixa_cross'}; keep = lambda f: (OLD / f).exists() and not (f.startswith('parts/') and f.split('/')[1] in MINE)
def take(f):
    if keep(f): return
    t = S / f; t.parent.mkdir(parents=True, exist_ok=True); same = t.exists() and t.read_bytes() == (R / f).read_bytes()
    if not same: shutil.copyfile(R / f, t); new.append(f)
new, seen, todo = [], set(), [f'parts/{n}/near.js' for n in NEW]
while todo:
    f = os.path.normpath(todo.pop())
    if f in seen or keep(f): continue
    seen.add(f); s = (R / f).read_text(); out = s.replace('/node_modules/three/', '/lib/three/'); t = S / f; t.parent.mkdir(parents=True, exist_ok=True)
    if not t.exists() or t.read_text() != out: t.write_text(out); new.append(f)
    todo += [str(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from '((?:\.\.?|/parts|/city|/app)/[^']+\.js)'", s)]
    base = f.split('/')[1] if f.startswith('parts/') else None      # files a module names in its own folder, or in full
    for m in re.findall(r"""['"`](?:\./|\$\{\w+\}/?)?([\w./-]+\.(?:glb|webp|bin|png|jpg|json))['"`]""", s): [take(c) for c in (f'parts/{base}/{m}', m.lstrip('/'), f'parts/{m}') if (R / c).is_file()]
for n in NEW: [take(str(p.relative_to(R))) for p in (R / f'parts/{n}').rglob('*') if p.suffix in ('.json', '.glb', '.bin', '.webp') and not {'cache', 'shots'} & set(p.relative_to(R).parts)]
take('parts/props/douradores.glb')
M = R / 'parts/madalena'; [shutil.copyfile(M / f, S / 'parts/madalena' / f) for f in ('near.js', 'part.glb', 'floor.glb', 'place.json', 'data/houses.json', 'data/walls.json', 'data/posts.json')]
[shutil.copyfile(R / 'parts/fanqueiros/cache/with_douradores' / f, S / 'parts/fanqueiros/data' / f) for f in ('houses.json', 'roofs.json')]      # open towards our lane; the online ones wall up our fronts 96319790_DE and 1400852_DE
p = S / 'app/places.json'; L = json.loads(p.read_text()); p.write_text(json.dumps(L + [n for n in NEW if n not in L])); print(len(new), 'files taken:', *new, sep='\n  ')
