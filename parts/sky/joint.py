# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The list for parts/sky/batch.sh from the teams' own lists: python3 parts/sky/joint.py <base package> <name> [south|river]      river: only the river front from the Quay to Santa Apolónia, on the engine of the base package. Writes cache/w/batch/<name>.txt, .sums and .places
Takes every line "<first 12 of sha256> [+] <file>" of parts/<place>/r34-files.txt whose file differs from the base package. A file changed after its list was written: the listed version is taken from cache/w/batch/listed/ (every good run stores it there) and named; stops when there is none. TEAMS below is the only thing to change when a place becomes ready."""
import hashlib, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]; W = R / 'parts/sky/cache/w'; base, name = sys.argv[1:3]; SOUTH = 'south' in sys.argv[3:]; RIVER = 'river' in sys.argv[3:]; SITE = W / base / '.public/site'
TEAMS = 'lavra sao_domingos santo_antao mouraria figueira cebolas quay quay_east sul_sueste santa_apolonia terreiro_do_trigo castle ribeira_das_naus sao_roque conceicao restauradores carmo avenida sao_carlos comercio santa_catarina bairro_alto nova_do_almada duque cross_justa cross_vitoria cross_assuncao rocha santos'.split() + SOUTH * ['aurea_south', 'sapateiros_south', 'douradores', 'cross_assuncao_east']
AFTER = [('madalena', 'cebolas'), ('martim_moniz', 'mouraria'), ('crucifixo', 'terreiro_do_trigo'), ('santa_apolonia', 'lavra'), ('lavra', 'sao_roque'), ('sao_roque', 'quay'), ('quay', 'quay_east'), ('quay_east', 'sul_sueste'), ('sul_sueste', 'castle'), ('castle', 'sao_carlos'), ('sao_roque', 'duque'), ('duque', 'cross_justa'), ('cross_justa', 'cross_vitoria'), ('cross_vitoria', 'cross_assuncao'), ('bica', 'santa_catarina'), ('santa_catarina', 'bairro_alto'), ('sao_carlos', 'nova_do_almada'), ('cais_ferry', 'rocha'), ('rocha', 'santos')] + SOUTH * [('sapateiros', 'sapateiros_south'), ('sao_carlos', 'aurea_south'), ('aurea_south', 'douradores'), ('douradores', 'cross_assuncao_east')]      # the order the teams tested
CITY, CITYSUM = 'far/cache/next/far-r34-A', '13ce2ea7350e'; HOUSE = {'parts/chiado/rows.js': 'f8461dc09d20', 'city/build.js': '52e255f9aee4', 'city/look.js': 'b289da7cc39e', 'parts/walls/wear.js': 'fef94361d0cb', 'parts/windows/glass.js': '69323ec46f6b', 'city/shared/pieces.json': '23159f8155f6', 'city/shared/pieces.bin.gz': 'eb1036a0761a'}
WANT = {'parts/madalena/floor.glb': '0bc74a45d66e', 'parts/madalena/part.glb': '3ecca3824e14', 'parts/madalena/data/walls.json': 'ff6f1d6fd74a', 'parts/cais_do_sodre/part_public.glb': None, **HOUSE, f'{CITY}/tiles.js': '608b456d11a0'}      # lists written in words
if RIVER:
    TEAMS = 'cebolas quay quay_east sul_sueste santa_apolonia terreiro_do_trigo'.split(); AFTER = [('madalena', 'cebolas'), ('crucifixo', 'terreiro_do_trigo'), ('santa_apolonia', 'quay'), ('quay', 'quay_east'), ('quay_east', 'sul_sueste')]
    CITY, CITYSUM = 'far/cache/next/far-river', 'ecf17d53484e'; WANT = {**HOUSE, f'{CITY}/tiles.js': '608b456d11a0'}
NOT = {'city/shared/signs.webp': 'the packed one stays (Baixa)', 'parts/cais_do_sodre/part.glb': 'part_public.glb instead', 'parts/santo_antao/outside.glb': 'the one for a package with the Lavra', 'parts/restauradores/floor.glb': 'public one', 'parts/restauradores/floor_light.glb': 'public one'}
MOVED = {}; INSTEAD = {}
if SOUTH:      # the southern streets: Carmo's street files belong to them, and four house lists come only together (their r34-files.txt)
    INSTEAD |= {'parts/aurea_south/data/houses.json': ('parts/aurea_south/data/houses_r34.json', '662632a7e570'), 'parts/crucifixo/data/houses.json': ('parts/aurea_south/cache/crucifixo-houses.json', 'e182d46f6970'), 'parts/sapateiros_south/data/houses.json': ('parts/sapateiros_south/cache/side/sapateiros_south.json', 'e81776a12f16'), 'parts/nicolau_west/data/houses.json': ('parts/sapateiros_south/cache/side/nicolau_west.json', 'fa9626ca908b'), 'parts/fanqueiros/data/houses.json': ('parts/douradores/cache/second/fanqueiros-data-houses.json', '484a0433dc2c'), 'parts/fanqueiros/data/roofs.json': ('parts/douradores/cache/second/fanqueiros-data-roofs.json', '7aa3a9604ef2'), 'parts/nicolau_east/data/houses.json': ('parts/douradores/cache/second/nicolau_east-data-houses.json', '829bdce9b3e6')}
    WANT |= {'parts/carmo_streets/' + f: None for f in 'place.json near.js passage.js openings.js data/houses.json data/bodies.json'.split()}      # sums: r33-files.txt there, checked by hand below
MOVED |= {f: t for t, (f, _) in INSTEAD.items()}; WANT |= {f: s for f, s in INSTEAD.values()}
# MOVED: lines with "-> <place in the package>"
def to(f):      # where it lies in the package
    f = MOVED.get(f, f).replace('parts/sao_domingos/cache/try/lav34/', 'parts/sao_domingos/').replace('parts/santo_antao/cache/r34_lavra/', 'parts/santo_antao/').replace('parts/santa_apolonia/museum_public.glb', 'parts/museu_militar/museum.glb').replace(CITY + '/', 'far/'); return re.sub(r'_public\.glb$', '.glb', f)
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()[:12]
def packed(f):      # the castle gives its models unpacked and tested them packed like this (parts/castle/pkg.sh)
    out = W / f'batch/glb/{sha(R / f)}.glb'; T = str(R / 'node_modules/.bin/gltf-transform')
    if not out.exists():
        out.parent.mkdir(exist_ok=True); a, b = (out.with_suffix(x) for x in ('.a.glb', '.b.glb'))
        for c in ([T, 'dequantize', R / f, b], [T, 'resize', b, a, '--width', 2048, '--height', 2048], [T, 'webp', a, b, '--quality', 80], [T, 'meshopt', b, a, '--level', 'medium']): subprocess.run([str(x) for x in c], check=True, capture_output=True)
        b.unlink(); a.rename(out)
    return str(out.relative_to(R))
for t in TEAMS:
    for l in (R / f'parts/{t}/r34-files.txt').read_text().splitlines():
        l = re.sub(r'^(parts/\S+)  ([0-9a-f]{12})  (?:new|replaces .*)$', r'\2  \1', l)      # Douradores writes it the other way round
        if m := re.match(r'\s*([0-9a-f]{12})[0-9a-f]*\s+(?:\+\s+)?((?:parts|city|app|far)/\S+)(?:\s+-> (\S+))?', l):
            s, f, there = m.groups(); there and MOVED.update({f: there}); assert f in INSTEAD or WANT.get(f) in (None, s), f'{f}: two lists, two sums ({t})'
            if f not in NOT and f not in INSTEAD: WANT[f] = s
bad, lines, sums = [], [], []; c = subprocess.run(['sh', 'far/cache/foldersum.sh', CITY], cwd=R, capture_output=True, text=True).stdout.split()[0]; c != CITYSUM and bad.append(f'{CITY}: {c}')
KEPT = W / 'batch/listed'; KEPT.mkdir(parents=True, exist_ok=True); good = []
for f, s in WANT.items():
    g, kept = f, s and KEPT / (s + pathlib.Path(f).suffix)
    if s and kept.exists() and not ((R / f).exists() and sha(R / f) == s): g = str(kept.relative_to(R)); print('listed version, not the live one:', f, s)
    if not (R / g).exists(): bad.append(f'missing {f}'); continue
    h = sha(R / g); s and h != s and bad.append(f'{f}: {h}, the list says {s}')
    s and good.append((R / g, kept)); old = SITE / to(f)
    if f.endswith('/place.json') and old.exists() and {k: v for k, v in json.loads(old.read_text()).items() if k != 'early'} == json.loads((R / g).read_text()): continue
    if old.exists() and sha(old) == h: continue
    src = packed(g) if f.startswith('parts/castle/') and f.endswith('.glb') else g; lines.append(f'{to(f)} < {src}'); sums.append(f'{sha(R / src)}  {src}')
if bad: sys.exit('NOT AS LISTED:\n' + '\n'.join(bad))
for g, kept in good: kept.exists() or subprocess.run(['cp', '-c', g, kept], check=True)
for f in ('houses.json', 'index.json', 'light.bin'): lines.append(f'far/data/{f} < {CITY}/data/{f}')
for f in [f'app/{n}.js' for n in 'around casters places rossio game pace speed'.split()] + ['city/main.js'] if not RIVER else []:      # the shared walk itself, as it lies in the folder
    if not (SITE / f).exists() or sha(SITE / f) != sha(R / f): lines.append(f'{f} < {f}'); sums.append(f'{sha(R / f)}  {f}')
lines.append(f'far/tiles < {CITY}/tiles'); L = json.loads((SITE / 'app/places.json').read_text())
for a, b in AFTER: b in L or L.insert(L.index(a) + 1, b)
for x, v in (('txt', lines), ('sums', sums), ('places', [','.join(L)])): (W / f'batch/{name}.{x}').write_text('\n'.join(v) + '\n')
print(len(lines), 'lines,', len(L), 'places')
