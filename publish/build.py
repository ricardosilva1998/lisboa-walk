# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Collects what the online preview needs into .public/ and nothing else: python3 publish/build.py, then: cd .public && railway up --detach --no-gitignore --service lisboa-walk
Live at https://lisboa-walk-production.up.railway.app (/: the website, /menu/: the whole walk), Railway project lisboa-walk.
Never copies reference/, notes, scripts or .blend files: only what is named here."""
import functools, concurrent.futures, json, os, pathlib, re, shutil, struct, subprocess, sys, time
if sys.argv[1:2] in (['-h'], ['--help']): sys.exit(__doc__)
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / '.public'; SITE = OUT / 'site'; STAMP = time.strftime('%Y%m%d%H%M')
PARTS = [p for f in ['app/walk.json', 'app/later.json'] if (ROOT / f).exists() for p in json.loads((ROOT / f).read_text())]   # Rossio's accepted parts, and those the walk fetches afterwards; "calcada_square/corner" is parts/calcada_square/corner.glb
CITY = OUT / 'checked/far'      # the simple city as it was last checked: its team rebuilds far/ for minutes at a time. `--city` takes the present one
if set(sys.argv[1:]) - {'--city'}: sys.exit('publish/build.py deletes and rebuilds .public/site; its only option is --city')
if '--city' in sys.argv or not CITY.exists():
    shutil.rmtree(CITY, ignore_errors=True); [shutil.copytree(ROOT / 'far' / d, CITY / d, ignore=shutil.ignore_patterns('.*')) for d in ('tiles', 'data')]; [shutil.copyfile(ROOT / 'far' / f, CITY / f) for f in [g.name for g in (ROOT / 'far').glob('*.js')]]
if SITE.exists(): shutil.rmtree(SITE)
shutil.copytree(CITY, SITE / 'far')
for d in re.findall(r"'/(far-\w+)/'", (SITE / 'far/tiles.js').read_text()): shutil.copytree(ROOT / d, SITE / d, ignore=shutil.ignore_patterns('.*'))      # the small cities tiles.js names (Luz, Alvalade); one that is missing stops the build
def source(part):      # without brand names, when its team exports such a file
    f = ROOT / 'parts' / served(part); g = f.with_name(f.stem + '_public.glb'); return g if g.exists() else f
def served(part): return part + '.glb' if '/' in part else part + '/part.glb'
def bare(src, to):      # no logos online (the car's badges); an empty seat looks better online than the egg shapes that stand in for the column's four stone women
    b = src.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); out = [x for x in j['nodes'] if x.get('name', '').endswith('_standin_stone') or x.get('name', '').startswith('brand_')]
    if not out: return src
    for x in out: x.pop('mesh', None)
    t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); rest = b[20 + n:]; to.write_bytes(b'glTF' + struct.pack('<III', 2, 20 + len(t) + len(rest), len(t)) + b'JSON' + t + rest); return to
def sizes(f):      # how large every mesh stands in the file, by the name of its node
    b = f.read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); out = {}; full = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
    def walk(i, scale, name):
        x = j['nodes'][i]; scale = [a * b for a, b in zip(scale, x.get('scale', [1, 1, 1]))]; name = x.get('name') or name
        for p in j['meshes'][x['mesh']]['primitives'] if 'mesh' in x else []:
            a = j['accessors'][p['attributes']['POSITION']]; k = full[a['componentType']] if a.get('normalized') else 1; old = out.setdefault(name, [0, 0, 0])
            out[name] = [max(o, abs(s) * (h - l) / k) for o, s, h, l in zip(old, scale, a['max'], a['min'])]
        for c in x.get('children', []): walk(c, scale, name)
    for i in j['scenes'][0]['nodes']: walk(i, [1, 1, 1], '')
    return out
def squeeze(job):
    """One part, smaller: pictures at most `size` pixels, then packed geometry. Kept in .public/cache until the part changes."""
    part, size = job; src = source(part); name = part.replace('/', '__'); out = OUT / 'cache' / f'{name}-{size}-{src.stat().st_mtime_ns}-2.glb'      # 2: change it when the steps below change
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        for old in out.parent.glob(f'{name}-{size}-*'): old.unlink()
        a, b = out.with_suffix('.a.glb'), out.with_suffix('.b.glb'); tool = str(ROOT / 'node_modules/.bin/gltf-transform')
        src = bare(src, out.with_suffix('.c.glb'))
        for cmd in ([tool, 'dequantize', src, b], [tool, 'resize', b, a, '--width', size, '--height', size], [tool, 'webp', a, b, '--quality', '80'], [tool, 'meshopt', b, a, '--level', 'medium']): subprocess.run([str(c) for c in cmd], check=True, capture_output=True)
        was, now = sizes(src), sizes(a); wrong = [n for n in was if n in now and any(abs(p - q) > .05 for p, q in zip(was[n], now[n]))]; assert not wrong, f'{part}: packing changed the size of {wrong[:5]}'
        b.unlink(); a.rename(out); out.with_suffix('.c.glb').unlink(missing_ok=True)
    to = SITE / 'parts' / served(part); to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(out, to)
def put(src, dst=None):
    to = SITE / (dst or src); to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(ROOT / src, to)
def edit(path, *pairs):
    f = SITE / path; s = f.read_text()
    for a, b in pairs:
        assert a in s, f'{path}: "{a}" is gone, look at the page again'
        s = s.replace(a, b)
    f.write_text(s)
three = [('/node_modules/three/', '/lib/three/')]   # railway leaves node_modules out
for f in ['build/three.module.js', 'build/three.core.js']: put('node_modules/three/' + f, 'lib/three/' + f)
DRIVE = ['car', 'city', 'dent', 'drive', 'hud', 'input', 'join', 'smear', 'sound']      # the car
JSM = 'examples/jsm/'; CODE = [*CITY.glob('*.js'), *(ROOT / 'menu').glob('*.js'), *(ROOT / 'city').glob('*.js'), *(ROOT / 'app').glob('*.js'), *(ROOT / f'drive/{f}.js' for f in DRIVE)]; todo = {m for f in CODE for m in re.findall(r"three/addons/([\w./-]+\.js)", f.read_text())}; done = set()
while todo - done:
    f = (todo - done).pop(); done.add(f); put('node_modules/three/' + JSM + f, 'lib/three/' + JSM + f)
    for m in re.findall(r"from\s+'(\.[^']+)'", (ROOT / 'node_modules/three' / JSM / f).read_text()): todo.add(str((ROOT / 'x' / f).parent.joinpath(m).resolve().relative_to(ROOT / 'x')))
PLACES = json.loads((ROOT / 'app/places.json').read_text()); PLACE_FILES, LISTED = [], []      # detailed places: near.js and the modules it imports, place.json, the data they read and the parts they load
def data_of(name, text, own=True):      # files a place's code reads besides models, however it writes them: './data/x.json', 'round.bin' after a base, `${base}green.json`, '/parts/<name>/walls.json'
    here = lambda d: next((p for p in (d, 'data/' + d) if (ROOT / f'parts/{name}/{p}').exists()), None)      # data/: load('stones_c.webp') adds the folder itself (Sao Roque)
    return sorted({here(d) or d for d in re.findall(rf"['`](?:\./|/parts/{name}/|\$\{{\w+\}})?(\w[\w./-]*\.(?:json|webp|bin|png|jpg))['`]", text) if here(d) or own and not print(f'{name}: names {d}, which is not there')})      # own: a place's own file has to be there, put() stops the build. A borrowed module (conceicao/street.js) may mean a file of the street that borrows it
def models(name, text):      # what kit.load() names in a place's code: whole ('lift/part.glb'), with a gap (`avenida/${h.file}_far.glb`) or put together ('cristo_rei/' + file). A gap is filled by every model of the folder whose name stands in the code or the data
    words = set(re.findall(r'[\w-]+', text + ' '.join(f.read_text() for f in (ROOT / f'parts/{name}').glob('data/*.json')))); known = lambda v: v.isdigit() or v in words or re.sub('_(far|light|low|public)$', '', v) in words; got = []
    for lit, plus in re.findall(r"(?:load\(|\(kit,)\s*['`]([\w-]+/[^'`]*)['`](\s*\+)?", text):
        folder, rest = lit.split('/', 1); rest = (rest + ('${}' if plus else '')).removesuffix('.glb'); pattern = '([\\w-]+)'.join(map(re.escape, re.split(r'\$\{[^}]*\}', rest)))
        fit = [str(g.relative_to(ROOT / 'parts'))[:-4] for g in sorted((ROOT / 'parts' / folder).rglob('*.glb')) if 'cache' not in g.relative_to(ROOT / 'parts').parts and not g.stem.endswith('_public') and (m := re.fullmatch(pattern, str(g.relative_to(ROOT / 'parts' / folder))[:-4])) and all(map(known, m.groups()))]
        assert fit, f'{name}: no model fits load({lit})'; got += fit
    return got or [str(g.relative_to(ROOT / 'parts'))[:-4] for g in sorted((ROOT / f'parts/{name}').glob('*.glb')) if not g.stem.endswith('_public') and not print(f'{name}: no load() to read, takes {g.name}')]      # a shared helper loads them (Rocha, monte: `${place}/floor.glb`)
for name in PLACES:
    put(f'parts/{name}/place.json'); todo = [f'parts/{name}/near.js']; text = borrowed = ''; seen = set()
    while todo:
        f = todo.pop()
        if f in seen: continue      # by place, not by what the package has: Graca borrows alcantara/stretch.js after Rocha, and its data files were missing
        seen.add(f); t = (ROOT / f).read_text(); own = f.startswith(f'parts/{name}/')
        if own: text += t
        if own: [put(f'parts/{name}/{d}') for d in data_of(name, t)]
        elif f.startswith('parts/') and not (f.endswith('/near.js') and (ROOT / f).with_name('place.json').exists()): lender = f.split('/')[1]; borrowed += t; [put(f'parts/{n}/{d}') for n in (lender, name) for d in data_of(n, t, False)]      # a borrowed module (carved/relief.js) reads its own folder's files; of another place's near.js only functions are borrowed; a kit is no place (stadium_kit)
        [put(d) for d in re.findall(r'''['"`]/(parts/\w+/[\w./-]+\.(?:webp|png|jpg|bin|json))['"`]''', t) if (own or not f.endswith('/near.js')) and (ROOT / d).exists()]      # pictures a module borrows from a third part (stairs.js: the kerb stone of calcada_square); one that is not there stops the check at the end
        [put(d) for m in re.findall(r'''['"`](\.\./[\w./-]+\.(?:webp|png|jpg|bin|json))['"`]''', t) if (own or not f.endswith('/near.js')) and (ROOT / (d := os.path.normpath(pathlib.Path(f).parent / m))).exists()]      # '../stairs/data/mouraria.json'
        if not (SITE / f).exists(): put(f); edit(f, *(three if three[0][0] in (SITE / f).read_text() else []))
        todo += [os.path.normpath(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"(?:from |import\()'((?:\.\.?|/parts)/[^']+\.m?js)'", t)]
    if '/data/${' in text + borrowed: [put(f'parts/{name}/data/{d.name}') for d in (ROOT / f'parts/{name}/data').glob('*.json') if f"'{d.stem}'" in text + borrowed or f"'{d.name}'" in text + borrowed]      # alcantara/stretch.js: json('trees') is data/trees.json of the place that borrows it
    LISTED += [m for m in re.findall(r"'([\w-]+/[\w/-]+)\.glb'", re.sub(r'(?m)(^|\s)//.*', '', text + borrowed)) if (ROOT / f'parts/{m}.glb').exists()]      # whole names in a list (Bairro Alto) or in a borrowed module (arte_antiga/things.js)
    LISTED += [f'{name}/{m}' for m in re.findall(r'`\$\{\w+\}/([\w-]+)\.glb`', borrowed) if (ROOT / f'parts/{name}/{m}.glb').exists()]      # `${folder}/part.glb` in a borrowed module (stadium_kit)
    sheet = json.loads((ROOT / f'parts/{name}/place.json').read_text()); mine = [*dict.fromkeys(sheet.get('files', []) + models(name, text))]; PLACE_FILES += mine; (SITE / f'parts/{name}/place.json').write_text(json.dumps({**sheet, 'early': mine}))      # also what a place lists itself: "files": ["chiado/glb/floor"]. Both, because a list can lack one (Chiado's floor_light). early: fetched while Rossio is still being unpacked (app/town.js)
put('layout.json')
for f in ['clear.exr', 'clouds.webp', 'agx.bin']: put('parts/sky/' + f)
put('parts/river/water.js')      # the Tagus, for far/main.js and the walk
for f in [*(['app/later.json'] if (ROOT / 'app/later.json').exists() else []), 'app/walk.js', 'app/walk.json', 'app/rossio.js', 'app/shrink.js', 'app/files.js', 'app/behind.js', 'app/solid.bin', 'app/walls.json', 'app/shaders.js', 'app/town.js', 'app/around.js', 'app/places.js', 'app/places.json', 'app/game.js', 'app/car.js', 'app/enter.js', 'app/keys.js', 'app/casters.js', 'app/pace.js', 'app/speed.js', 'app/first.js', 'app/first-data.js', 'app/metro.js', *(f'drive/{f}.js' for f in DRIVE), 'city/main.js', 'city/look.js', 'city/build.js', 'city/road.js', 'city/data/rua-da-prata.json', 'city/data/rua-augusta.json']: put(f)
for name in sorted({'bridge'} | {m for f in CODE for m in re.findall(r'/parts/(\w+)/far\.js', f.read_text())}): 
    put(f'parts/{name}/far.js'); f = SITE / f'parts/{name}/far.js'; t = f.read_text(); data = set(re.findall(r'/parts/\w+/[\w-]+\.(?:bin|glb|webp|jpg|png)', t));
    if not data: names = set(re.findall(r"'([\w-]+\.glb)'", t)); data = {f'/parts/{name}/{x}' for x in names}; t = re.sub(r"'([\w-]+\.glb)'", rf"'\1?v={STAMP}'", t)      # names only, after a common folder (comercio)
    if not data: data = {f'/parts/{name}/{g.name}' for g in (ROOT / f'parts/{name}').glob('*.glb') if f"'{g.stem}'" in t}; t = t.replace('${n}.glb', '${n}.glb?v=' + STAMP)      # put together: ['far', 'floor'].map(n => ...) (Panteao)
    for m in [] if data else re.findall(r"from '\.\./(\w+/[\w-]+\.js)'", t): put('parts/' + m); data |= {f'/parts/{name}/{x}' for x in re.findall(r'/parts/\$\{\w+\}/([\w-]+\.glb)', (ROOT / 'parts' / m).read_text())}      # a shared one loads it (stadium_kit/far.js)
    assert data, name; [put(d[1:]) for d in data]; f.write_text(re.sub(r'/parts/\w+/[\w-]+\.(?:bin|glb|webp|jpg|png)', lambda m: f'{m[0]}?v={STAMP}', t).replace(*three[0]))      # monuments seen from afar
EXTRA = sorted({m for f in CODE for m in re.findall(r'''['"`]/(parts/\w+/[\w./-]+\.(?:glb|bin|webp|jpg|png|json))['"`]''', f.read_text()) if m.split('/')[1] != 'sky' and not re.search(r'/far\.(glb|bin)$', m)})   # single files the pages fetch from a part, such as the castle's trees
for f in EXTRA:
    put(f)
    if f.endswith('.glb'): bare(SITE / f, SITE / f)
for d in ['city/shared', 'menu/pictures']:
    for f in (ROOT / d).iterdir():
        if f.is_file() and not f.name.startswith('.'): put(f'{d}/{f.name}')
for f in (ROOT / 'menu/loading').iterdir():      # the loading screen's pictures and lines, not the scripts that draw them
    if f.suffix in ('.webp', '.svg', '.json', '.woff2'): put(f'menu/loading/{f.name}')
for f in ['index.html', 'menu.js', 'loading.js', 'controls.js', 'map.js', 'flight.js', 'music.js', 'sounds.js', 'menu.css', 'map.json', 'relief.webp', 'places.json']: put('menu/' + f)
SONGS = sorted(f.name for f in (ROOT / 'menu/music').glob('*.mp3'))      # the owner's; menu/music.js picks one from the list
for f in SONGS: put('menu/music/' + f)
(SITE / 'menu/music').mkdir(exist_ok=True); (SITE / 'menu/music/list.json').write_text(json.dumps(SONGS))
PLACE_FILES = [p for p in dict.fromkeys(PLACE_FILES + LISTED) if not (SITE / f'parts/{p}.glb').exists()]      # a far.glb that far.js reads stays as it is
for p in PARTS + PLACE_FILES:
    b = source(p).read_bytes()
    assert b[:4] == b'glTF' and struct.unpack('<I', b[8:12])[0] == len(b), f'{p} was being written, try again'
with concurrent.futures.ThreadPoolExecutor(6) as pool: list(pool.map(squeeze, [(p, 1024 if p in ('signs', 'street', 'trees_lamps') else 2048) for p in PARTS]))
for p in PLACE_FILES:      # as built: near.js melts and moves these meshes itself, and packed positions (whole numbers) fall to pieces there (Carmo, 23 December). shortcut: about 1.5 MB more a place after gzip; unpack in app/places.js when that hurts
    to = SITE / f'parts/{p}.glb'; to.parent.mkdir(parents=True, exist_ok=True); f = bare(source(p), to); f == to or shutil.copyfile(f, to)
shutil.copyfile(ROOT / 'publish/touch.js', SITE / 'touch.js')
for f in SITE.glob('*/*.js'):   # parts are kept by the browser for long: a new release needs a new address
    if f.parent.name in ('far', 'city', 'menu', 'app', 'drive') and any(x in (s := f.read_text()) for x in EXTRA): f.write_text(functools.reduce(lambda s, x: s.replace(x, f'{x}?v={STAMP}'), EXTRA, s))
touch = ('</html>', '<script type="module" src="/touch.js"></script>\n</html>')
for f in ['menu/index.html']: edit(f, *three); s = (SITE / f).read_text(); (SITE / f).write_text(s.replace(*touch) if '</html>' in s else s + touch[1].replace('</html>', ''))
edit('app/rossio.js', ("'?v=' + Date.now()", f"'?v={STAMP}'"), ('?v=${Date.now()}', f'?v={STAMP}')); assert 'Date.now()' not in (SITE / 'app/rossio.js').read_text(), 'a file with a new address at every visit is never kept by the browser'
for f in SITE.rglob('*.js'):      # no real names in public, also those a place paints while it runs (Chiado's parasols): the switch ?nobrands is always on
    if 'lib' not in f.relative_to(SITE).parts and "has('nobrands')" in (s := f.read_text()): f.write_text(s := re.sub(r"(?:query|new URLSearchParams\((?:globalThis\.)?location\??\.search\))\.has\('nobrands'\)", 'true', s)); assert "has('nobrands')" not in s, f'{f}: asks for nobrands in a way this script does not know'

edit('city/main.js', ("(keys.has('run') ? 4 : 1.5)", "(keys.has('run') ? 6 : 2)"))
(SITE / 'far/main.js').unlink(missing_ok=True)      # the workshop page of the simple city
(OUT / 'Caddyfile').write_text('{\n\tadmin off\n\tauto_https off\n}\n:{$PORT:8080} {\n\troot * /srv\n\tredir / /menu/\n\tredir /city/ /menu/\n\tredir /far/ /menu/\n\theader X-Robots-Tag "noindex, nofollow"\n\t@parts path /parts/*/*.glb /parts/*/*/*.glb /lib/*\n\t@rest not path /parts/*/*.glb /parts/*/*/*.glb /lib/*\n\theader @parts Cache-Control "public, max-age=86400"\n\theader @rest Cache-Control "public, no-cache"\n\tfile_server {\n\t\tprecompressed gzip\n\t}\n}\n')
(OUT / '.railwayignore').write_text('/cache\n/checked\n/test\n')      # working folders, not part of the site
(OUT / 'Dockerfile').write_text("FROM caddy:2-alpine\nCOPY Caddyfile /etc/caddy/Caddyfile\nCOPY site /srv\nRUN find /srv -type f \\( -name '*.glb' -o -name '*.js' -o -name '*.json' -o -name '*.tile' -o -name '*.house' -o -name '*.css' -o -name '*.exr' -o -name '*.html' \\) -exec gzip -k -6 {} +\n")
for f in SITE.rglob('*.js'):      # every file the code imports or names has to be in the package
    for m in re.findall(r'''(?:from |import\()['"]([./][^'"]+)['"]|['"`](/(?:parts|city|app|far|menu|drive)/[\w./-]+\.\w+)''', f.read_text()):
        m = m[0] or m[1]; to = SITE / m[1:] if m[0] == '/' else f.parent / m
        assert to.exists(), f'{f.relative_to(SITE)} needs {m}, add it above'
subprocess.run(['uv', 'run', '-q', '--with', 'pillow', 'python', '-I', str(ROOT / 'publish/names.py'), str(SITE)], check=True)      # no real names inside pictures either
subprocess.run([sys.executable, str(ROOT / 'publish/landing.py'), str(OUT)], check=True)      # the website at /
subprocess.run([sys.executable, str(ROOT / 'publish/files.py'), str(SITE)], check=True)      # and every file the lists name
files = [f for f in SITE.rglob('*') if f.is_file()]; print(len(files), 'files,', round(sum(f.stat().st_size for f in files) / 1e6), 'MB; kinds:', sorted({f.suffix for f in files}))
