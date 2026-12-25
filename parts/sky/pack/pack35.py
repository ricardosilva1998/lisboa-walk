# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts one step on a package and makes a new one: python3 -I parts/sky/pack/pack35.py metro|car <base package> <new package>     (from the project's root)
metro: parts/metro_trial/<PATCH>/metro.patch, app/metro.js, the station's and the trains' files, one name in app/places.json.
car: drive/cache/final (16 files; near.js and run.js stay those of the base, which are merged already), app/game.js and app/places.js only as the car's own lines.
Never overwrites a package. Prints what differs from the base and writes <new>.sums."""
import hashlib, json, pathlib, re, shutil, subprocess, sys
step, base, new = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); R = pathlib.Path('.').resolve(); assert (R / 'publish/build.py').exists() and not new.exists(), 'run it from the project root, with a new name'
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)
run('cp', '-cR', base, new); S = new / '.public/site'; same = lambda a, b: a.exists() and b.exists() and sha(a) == sha(b)
def patch(text): run('patch', '-p1', '--no-backup-if-mismatch', '-F0', '-d', S, input=text.encode())
if step == 'metro':
    M = R / 'parts/metro_trial/next-r35a'; patch((M / 'metro.patch').read_text()); shutil.copyfile(M / 'app/metro.js', S / 'app/metro.js')
    for f in ('app/game.js', 'app/town.js', 'menu/menu.js', 'menu/controls.js'): assert same(S / f, M / f), f'{f}: not what the metro session made'
    for d in ('metro', 'metro_rossio', 'vehicles/metro'): shutil.copytree(R / 'parts' / d, S / 'parts' / d, ignore=shutil.ignore_patterns('*.md', '*.jpg', '*.patch', '*.check.mjs', 'near_metro_rossio.js'))
    p = S / 'app/places.json'; names = json.loads(p.read_text()); assert isinstance(names, list) and 'metro_rossio' not in names; p.write_text(json.dumps(names + ['metro_rossio']))
elif step == 'car':
    C = R / 'drive/cache/final/site'; was = R / 'parts/sky/cache/w/r34x7/.public/site'      # what the car's two merged app files were made on
    for f in ('app/game.js', 'app/places.js'):      # line by line: metro changes the line beside the car's, so a patch with context does not fit
        a, b, t = (was / f).read_text().split('\n'), (C / f).read_text().split('\n'), (S / f).read_text().split('\n'); assert len(a) == len(b), f
        for x, y in zip(a, b):
            if x != y: assert t.count(x) == 1, f'{f}: a line of the car has changed'; t[t.index(x)] = y
        (S / f).write_text('\n'.join(t))
    for line in (C.parent / 'SUMS.txt').read_text().splitlines():
        want, f = line.split(maxsplit=1); assert sha(C / f).startswith(want), f'{f}: not the sum the car session gave'
        if f not in ('app/game.js', 'app/places.js', 'parts/vehicles/near.js', 'parts/vehicles/run.js'): shutil.copyfile(C / f, S / f)
else: sys.exit(__doc__)
assert not [*S.rglob('*.orig'), *S.rglob('*.rej')]; B = base / '.public/site'; files = [f.relative_to(S) for f in sorted(S.rglob('*')) if f.is_file()]; diff = [f for f in files if not same(S / f, B / f)]
NAMED = r'''(['"`]/parts/\w+/[\w./-]+\.glb)(['"`])'''; STAMP = re.search(r'\?v=\d{12}', (B / 'app/rossio.js').read_text())[0]
for f in diff:      # as publish/build.py: browsers keep a .glb for a day, ready.sh only renews numbers that are there
    if f.suffix == '.js' and f.parts[0] in ('far', 'city', 'menu', 'app', 'drive'): t = (S / f).read_text(); n = re.sub(NAMED, lambda m: m[1] + STAMP + m[2], t); n == t or (S / f).write_text(n)
for f in diff:
    if f.suffix == '.js': t = (S / f).read_text(); assert '/node_modules/three' not in t and "has('nobrands')" not in t and 'Date.now()}' not in t, f'{f}: publish/build.py would change it'; run('node', '--input-type=module', '--check', stdin=open(S / f))
    if f.suffix == '.glb': b = (S / f).read_bytes(); assert b[:4] == b'glTF' and b'"name":"brand_' not in b, f'{f}: holds logos'
pathlib.Path(f'{new}.sums').write_text(''.join(f'{sha(S / f)}  {f}\n' for f in diff)); print(new.name, '=', base.name, '+', step); [print(' ', sha(S / f)[:12], 'new    ' if not (B / f).exists() else 'changed', f) for f in diff]
