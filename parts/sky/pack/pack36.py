# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the trial package of docs/steps/ready.md ("r36a on r35c5"): python3 -I parts/sky/pack/pack36.py <base package> <new package> [more groups of ready.md, such as riverside] [--places=alcantara,...]     (from the project's root)
Takes the files by group name with the sums written there, applies the four shop window patches, does to them what publish/build.py does, adds the new places. Then checks: sums, what each new place needs, imported names, city tiles.
Never overwrites a package. Writes <new>.sums (what differs from the base)."""
import ast, functools, hashlib, json, os, pathlib, re, shutil, struct, subprocess, sys
more = [a for a in sys.argv[3:] if a[0] != '-']; extra = [p for a in sys.argv[3:] if a.startswith('--places=') for p in a[9:].split(',')]
base, new = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); R = pathlib.Path('.').resolve(); assert (R / 'publish/build.py').exists() and not new.exists(), 'run it from the project root, with a new name'
GROUPS = 'castle-cypresses rossio-ball-feet small-objects faults-R-restauradores avenida faults-A-aurea faults-C-comercio metro-door-and-vehicles painted-lines shop-windows-and-simple-shops simple-city-roofs-instead-of-paving city-cut-r36 alfama sao-bento-and-estrela monte-and-graca sao-vicente'.split() + more
PLACES = 'alfama alfama_core sao_bento estrela monte graca sao_vicente'.split() + extra
AFTER = {'parts/baixa_cross/cross.js': 'c82ab6d2cc66', 'parts/aurea_south/street.js': '1b81376092d8', 'parts/chiado/rows.js': '85f0d7bd7eb6', 'city/look.js': '6e74bd62c9d1', 'city/main.js': '9a24de819fd8', 'parts/chiado/near.js': '8dd0c06489b1'}      # collision 11
sha = lambda f: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest(); run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)
def borrow(file, names, scope):      # only the functions: both scripts do their work as soon as they are imported
    t = ast.parse((R / file).read_text()); t.body = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name in names or isinstance(n, ast.Assign) and n.targets[0].id in names]; assert len(t.body) == len(names); exec(compile(t, file, 'exec'), scope); return scope
READY = borrow('docs/steps/ready.py', ['PAIR', 'read'], {'re': re, 'ROOT': R}); text = (R / 'docs/steps/ready.md').read_text(); rows = sorted(READY['read'](text), key=lambda r: more.index(r[0]) + 1 if r[0] in more else 0); lost = set(GROUPS) - {r[0] for r in rows}; assert not lost, f'not in ready.md: {lost}'
arrow = dict(re.findall(r'^[0-9a-f]{12} (\S+) -> (\S+)$', text, re.M)); job = {}
for name, folder, s, f in rows:
    if name not in GROUPS: continue
    src = R / folder / f; dst = 'far/' + f if f.startswith('tiles/') or name == 'city-cut-r36' else arrow.get(f, f); assert sha(src).startswith(s), f'{src}: not the sum in ready.md'
    if dst in job and job[dst][1] != s: assert name in more, f'{dst}: wanted in two states'; print('newer:', dst, job[dst][1], '->', s, name)      # groups named in the command go over the others, in that order
    job[dst] = src, s
    if f.endswith('.glb') and not f.endswith('_public.glb'): assert not src.with_name(src.stem + '_public.glb').exists(), f'{f}: its team has a _public one'
OUT = R / 'parts/sky/cache/pack36'; OUT.mkdir(exist_ok=True); run('cp', '-cR', base, new); S = new.resolve() / '.public/site'; B = base.resolve() / '.public/site'; same = lambda a, b: a.exists() and b.exists() and sha(a) == sha(b)
BUILD = {k: borrow('publish/build.py', ['bare', 'sizes', 'served', 'source', 'squeeze', 'data_of', 'models'], {**globals(), 'ROOT': root, 'OUT': OUT, 'SITE': S}) for k, root in (('site', S), ('project', R), ('base', B))}
packed = lambda f: f.exists() and b'EXT_meshopt_compression' in f.read_bytes()[:3_000_000]
for dst, (src, s) in job.items():
    to = S / dst; to.parent.mkdir(parents=True, exist_ok=True)
    if dst.endswith('.glb') and packed(B / dst) and not packed(src): assert src == R / dst; print('packs', dst); BUILD['project']['squeeze']((dst[6:-4], 2048))
    else: shutil.copyfile(src, to)
for p in ('show', 'show.places', 'show.augusta', 'far_shops'): run(sys.executable, '-I', R / 'parts/roofs/patches/apply.py', R / f'parts/windows/{p}.json', S, stdout=subprocess.DEVNULL)
for f, s in AFTER.items(): assert sha(S / f).startswith(s), f'{f}: {sha(S / f)[:12]} after the patches, not {s}'
p = S / 'app/places.json'; names = json.loads(p.read_text()); names += [n for n in PLACES if n not in names]; p.write_text(json.dumps(names))
diff = lambda: [f.relative_to(S) for f in sorted(S.rglob('*')) if f.is_file() and not same(f, B / f.relative_to(S))]
clamped = [l.split()[0] for l in subprocess.run([sys.executable, R / 'parts/sky/clamp.py', S], check=True, capture_output=True, text=True).stdout.splitlines()]; print('clamp.py:', clamped); run(sys.executable, R / 'parts/sky/clamp.py', S, '--check')
r = run('uv', 'run', '-q', '--with', 'shapely', '--with', 'numpy', 'python', R / 'parts/sky/walls.py', S, capture_output=True, text=True); print('walls.py:', re.sub(r' outlines,.*', ' outlines', r.stdout, flags=re.S))
# what publish/build.py does to the text
STAMP = re.search(r'\?v=\d{12}', (B / 'app/rossio.js').read_text())[0]; NOBRANDS = r"(?:query|new URLSearchParams\((?:globalThis\.)?location\??\.search\))\.has\('nobrands'\)"
for f in diff():
    if f.suffix != '.js': continue
    t = (S / f).read_text(); n = re.sub(NOBRANDS, 'true', t.replace('/node_modules/three/', '/lib/three/'))
    if f.parts[0] in ('far', 'city', 'menu', 'app', 'drive'): n = re.sub(r'''(['"`]/parts/(?!sky/)\w+/[\w./-]+\.glb)(?=['"`])''', lambda m: m[1] + STAMP, n)
    if f.name == 'far.js' and f.parts[0] == 'parts':      # monuments seen from afar
        if not re.search(r'/parts/\w+/[\w-]+\.(?:bin|glb|webp|jpg|png)', n): n = re.sub(r"'([\w-]+\.glb)'", rf"'\1{STAMP}'", n)
        else: n = re.sub(r'(/parts/\w+/[\w-]+\.(?:bin|glb|webp|jpg|png))(?!\?)', lambda m: m[1] + STAMP, n)
    n == t or (S / f).write_text(n); assert "has('nobrands')" not in n and 'Date.now()}' not in n and '/node_modules/' not in n, f
    run('node', '--input-type=module', '--check', stdin=open(S / f))
def models(g, name, text):      # places that load through a shared helper (monte: `${place}/floor.glb`) name nothing build.py can find: then every model of the folder
    try: return g['models'](name, text)
    except AssertionError: print('models by folder:', name); return sorted(f'{name}/{f.stem}' for f in (g['ROOT'] / 'parts' / name).glob('*.glb'))
def needs(k, name):      # all files of a place, as publish/build.py collects them, and its models
    g = BUILD[k]; root = g['ROOT']; out = {f'parts/{name}/place.json'}; todo = [f'parts/{name}/near.js']; seen = set(); text = ''
    while todo:
        f = todo.pop()
        if f in seen or f[:4] == 'lib/': continue
        seen.add(f); out.add(f)
        if not (root / f).exists(): continue
        t = re.sub(r'\?v=\d{12}', '', (root / f).read_text()); own = f.startswith(f'parts/{name}/')
        if own: text += t
        if own or f.startswith('parts/') and not f.endswith('/near.js'): d = f.split('/')[1]; out |= {f'parts/{d}/{x}' for x in g['data_of'](d, t)}
        out |= {d for d in re.findall(r'''['"`]/(parts/\w+/[\w./-]+\.(?:webp|png|jpg|bin))['"`]''', t) if not f.endswith('/near.js')}
        todo += [os.path.normpath(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from '((?:\.\.?|/parts)/[^']+\.js)'", t)]
    sheet = json.loads((root / f'parts/{name}/place.json').read_text()); mine = [*dict.fromkeys(sheet.get('files', []) + models(g, name, text))]; return out | {f'parts/{g["served"](m)}' for m in mine}, mine, sheet
bad = []; sheets = set(); changed = {str(f) for f in diff()}
for name in names:
    if name not in PLACES and not any(f.startswith(f'parts/{name}/') for f in changed): continue      # untouched places keep what they have
    have, mine, sheet = needs('site', name); fresh = 'early' not in sheet; old = set() if fresh else set(needs('base', name)[1]); mine = mine if fresh else [*dict.fromkeys(sheet.get('early', []) + [m for m in mine if m not in old])]; bad += [f'{name}: {f} is missing' for f in have if not (S / f).exists()]
    if name in PLACES:      # the project has everything: does the package?
        bad += [f'{name}: {f} is in the project, not in the package' for f in needs('project', name)[0] - have]
        for f in sorted(have):      # shared modules the team saw in another state than the package has
            if f.endswith('.js') and (R / f).exists() and (S / f).exists() and re.sub(NOBRANDS, 'true', (R / f).read_text().replace('/node_modules/three/', '/lib/three/')) != (S / f).read_text(): print('OTHER STATE than the project:', name, f)
    if sheet.get('early') != mine:
        print('early:', name, len(mine), 'files' if 'early' not in sheet else set(sheet['early']) ^ set(mine))
        sheets.add(f'parts/{name}/place.json'); (S / f'parts/{name}/place.json').write_text(json.dumps({**sheet, 'early': mine}))
for f in map(str, diff()):      # every imported name has to be exported there: the browser only says so when the place loads
    if not f.endswith('.js'): continue
    t = (S / f).read_text()
    for what, m in re.findall(r"import\s*\{([^}]*)\}\s*from\s*['\"]((?:\.\.?|/parts|/app|/city|/far|/menu|/drive)/[^'\"]+)['\"]", t):
        g = S / m.split('?')[0][1:] if m[0] == '/' else (S / f).parent / m.split('?')[0]
        if not g.exists(): bad.append(f'{f} imports {m}, not there'); continue
        u = g.read_text(); listed = {x.split(' as ')[-1].strip() for b in re.findall(r'export\s*\{([^}]*)\}', u) for x in b.split(',')}
        bad += [f'{f}: {m} does not export {n}' for n in (x.split(' as ')[0].strip() for x in what.split(',')) if n and n not in listed and not re.search(rf'export\s+(?:async\s+)?(?:const|let|var|class|function\*?)\s+{re.escape(n)}\b', u) and not re.search(rf'export\s+(?:const|let)\s[^\n]*?[,{{]\s*{re.escape(n)}\b', u)]
for f in diff():
    if f.suffix == '.glb': b = (S / f).read_bytes(); assert b[:4] == b'glTF' and struct.unpack('<I', b[8:12])[0] == len(b), f; bad += [f'{f}: holds logos'] if b'"name":"brand_' in b else []
want = {f for f in job if f.startswith('far/tiles/')}; bad += [f'{f}: the city has no such tile' for f in want if not (B / f).exists()]
assert not [*S.rglob('*.orig'), *S.rglob('*.rej'), *S.rglob('.DS_Store')]
run('uv', 'run', '-q', '--with', 'pillow', 'python', '-I', R / 'publish/names.py', S); run(sys.executable, R / 'publish/files.py', S)      # no real names in pictures; every file the lists name is there
files = diff(); others = {str(f) for f in files} - set(job) - set(AFTER) - {'app/places.json', 'app/walls.json', *clamped} - sheets; bad += [f'{f}: changed, but nobody asked for it' for f in others]; bad += [f'{f}: listed, but as in the base' for f in job if same(S / f, B / f)]; pathlib.Path(f'{new}.sums').write_text(''.join(f'{sha(S / f)}  {f}\n' for f in files)); size = lambda r: round(sum(f.stat().st_size for f in r.rglob('*') if f.is_file()) / 1e6)
print(new.name, '=', base.name, '+', len(files), 'files;', size(B), '->', size(S), 'MB;', len(names), 'places'); print('\n'.join(map('BAD {}'.format, bad)) or 'nothing missing'); sys.exit(bool(bad))
