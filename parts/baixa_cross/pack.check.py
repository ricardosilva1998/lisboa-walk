# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does the packer (publish/build.py) find every file our places need? Runs its own rules for one place, writes nothing: python3 parts/baixa_cross/pack.check.py [place ...]      exit 1 if one is missing
--list "<headline>": also writes parts/<place>/r34-files.txt, every file that is new or other than in the online package r33go, and says where another team lists another version"""
import hashlib, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; src = (ROOT / 'publish/build.py').read_text(); g = {'ROOT': ROOT, 're': re, 'json': json, 'pathlib': pathlib, 'os': os}
exec(src[src.index('def data_of('):src.index('for name in PLACES:')], g); bad = 0
HEAD = sys.argv.pop(sys.argv.index('--list') + 1) if '--list' in sys.argv else None; HEAD and sys.argv.remove('--list'); BASE = ROOT / 'parts/sky/cache/w/r33go/.public/site'; raw = lambda p: p.read_bytes().replace(b'/node_modules/three/', b'/lib/three/') if p.suffix == '.js' else p.read_bytes(); short = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]
for name in sys.argv[1:] or ['cross_justa', 'cross_vitoria', 'cross_assuncao', 'cross_assuncao_east', 'duque']:
    got, todo, text = {f'parts/{name}/place.json'}, [f'parts/{name}/near.js'], ''
    while todo:      # as the loop over PLACES there
        f = todo.pop(); t = (ROOT / f).read_text(); own = f.startswith(f'parts/{name}/')
        if f in got: continue
        got.add(f); n = f.split('/')[1]
        if own: text += t
        if own or f.startswith('parts/') and not f.endswith('/near.js'): got |= {f'parts/{n}/{d}' for d in g['data_of'](n, t)}
        todo += [os.path.normpath(pathlib.Path(f).parent / m) if m[0] == '.' else m[1:] for m in re.findall(r"from '((?:\.\.?|/parts)/[^']+\.js)'", t)]
    try: got |= {f'parts/{m}.glb' for m in json.loads((ROOT / f'parts/{name}/place.json').read_text()).get('files') or []} | {f'parts/{m}.glb' for m in g['models'](name, text)}
    except AssertionError as e: print('PACKER STOPS', e); bad = 1
    need = {f'parts/{name}/{d}' for d in ('floor.glb', 'part.glb', 'data/houses.json', 'data/roofs.json', 'data/walls.json', 'data/things.json', 'data/stairs.json') if (ROOT / f'parts/{name}/{d}').exists()}
    miss = sorted(need - got); bad |= bool(miss); print(name, len(got), 'files;', 'MISSING ' + ' '.join(miss) if miss else 'nothing missing')
    if HEAD:
        new = sorted(f for f in got if (ROOT / f).exists() and not ((BASE / f).exists() and raw(BASE / f) == raw(ROOT / f))); out = ROOT / f'parts/{name}/r34-files.txt'
        out.write_text(f'# {name} for r34: sha256 (first 12) and file. {HEAD}\n' + ''.join(f'{short(ROOT / f)}  {f}\n' for f in new)); print(f'   {len(new)} listed')
        for o in sorted(ROOT.glob('parts/*/r34-files.txt')):
            if o != out: [print(f'   {o.parent.name} lists {a} {f}, here {short(ROOT / f)}') for a, f in re.findall(r'^([0-9a-f]{12})\s+(\S+)', o.read_text(), re.M) if f in new and a != short(ROOT / f)]
sys.exit(bad)
