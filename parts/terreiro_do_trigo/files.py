# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Files of this place for a package, with sums -> r34-files.txt.   python3 parts/terreiro_do_trigo/files.py [package site]
Ours, and every module, picture and model our modules name that the package lacks or has in another version (+)."""
import hashlib, json, pathlib, re, struct, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; P = 'parts/terreiro_do_trigo'; S = pathlib.Path(sys.argv[1] if sys.argv[1:] else ROOT / 'parts/sky/cache/w/r33go/.public/site')
assert (S / 'app/places.json').exists(), f'no package: {S}'
own = [f'{P}/{f}' for f in ('place.json', 'near.js', 'floor.glb', 'marks_far.glb', 'near.glb', 'data/houses.json', 'data/solid.json')] + ['parts/trees_lamps/trigo_green.glb']
seen, todo, odd = set(), list(own), set()
while todo:
    f = todo.pop()
    if f in seen: continue
    seen.add(f); p = ROOT / f
    if p.suffix == '.js':
        t = re.sub(r'(?m)(?<!:)//.*$', '', p.read_text())
        names = re.findall(r"""(?:from|import)\s*\(?\s*['"](\.[^'"]+)['"]""", t) + re.findall(r"""['"`]([\w./-]+\.(?:webp|png|jpg|glb|json|bin(?:\.gz)?))['"`]""", t)
        odd |= {(f, x) for x in re.findall(r"""['"`]([^'"`\s]*\$\{[^'"`\s]*\.(?:webp|png|jpg|glb|json|bin))""", t)}      # names put together while running: to look at by hand
    elif p.suffix == '.glb':
        b = p.read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); names = [i['uri'] for i in j.get('images', []) + j.get('buffers', []) if 'uri' in i and not i['uri'].startswith('data:')]
    else: continue
    for n in names:
        for q in (ROOT / n.lstrip('/'),) if n[0] == '/' else (p.parent / n,):
            if q.resolve().is_file() and q.resolve().is_relative_to(ROOT): todo.append(str(q.resolve().relative_to(ROOT))); break
        else: odd.add((f, n))
same = lambda f: (S / f).is_file() and (S / f).read_bytes() == (ROOT / f).read_bytes()
def text(f): return (S / f).read_text().replace('/lib/three/', '/node_modules/three/') == (ROOT / f).read_text() if f.endswith('.js') and (S / f).is_file() else same(f)      # a package has three.js in lib/
rows = [(f, '+' if not text(f) else ' ') for f in sorted(seen, key=lambda f: (not f.startswith(P), f))]
(ROOT / P / 'r34-files.txt').write_text(f'# Terreiro do Trigo: sha256, first 12. All together, only with the city far-2200 or far-r34b. + = missing in or other than {S.relative_to(ROOT) if S.is_relative_to(ROOT) else S}. In app/places.json: terreiro_do_trigo before santa_apolonia. Then walls.py and clamp.py. Santa Apolonia must come with its floor with the dip in the same package (for far-2200: floor.glb 9bdfb457d7fa, ground.glb 3fffd72ccd91, their list parts/santa_apolonia/r34-files-2200.txt) and place.json from their list. Needs quay and quay_east in the same package: without them our river edge lies 10 to 22 cm below the simple city. above.glb is not in it. city/shared/signs.webp is the version with real shop names: in public only the one that publish/build.py makes without them\n' + ''.join(f'{hashlib.sha256((ROOT / f).read_bytes()).hexdigest()[:12]} {m} {f}\n' for f, m in rows))
print(len(rows), 'files,', sum(m == '+' for _, m in rows), 'new or other,', round(sum((ROOT / f).stat().st_size for f, m in rows if m == '+') / 1e6, 1), 'MB'); print(*[f'  {m} {f}' for f, m in rows if m == '+'], sep='\n'); print('names to look at:', *sorted(f'{a}: {b}' for a, b in odd), sep='\n  ')
