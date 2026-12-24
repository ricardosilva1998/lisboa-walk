# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One trial copy with Rua Áurea south, Rua dos Sapateiros south and Rua dos Douradores together, for one speed turn (main, 24 December): python3 parts/aurea_south/joint.py parts/sky/cache/w/r33go/.public/site -> parts/aurea_south/cache/joint
Files by the three lists (r34-files.txt), sums compared; three places in full at a time (MOST 3), as Douradores needs it."""
import hashlib, json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]; S = R / 'parts/aurea_south/cache/joint.new'; subprocess.run([sys.executable, str(R / 'parts/aurea_south/pack.py'), sys.argv[1], str(S)], check=True, stdout=subprocess.DEVNULL); bad = []
HOUSES = 'parts/chiado/rows.js city/build.js city/look.js parts/walls/wear.js parts/windows/glass.js city/shared/pieces.json city/shared/pieces.bin.gz parts/figueira/near.js'.split()      # the seven house files of r34; Figueira's goes with them
def put(f, src=None, sum_=None):
    b = (R / (src or f)).read_bytes(); h = hashlib.sha256(b).hexdigest()[:12]
    if sum_ and h != sum_: bad.append(f'{f}: {h}, the list says {sum_}')
    t = S / f; t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(b.replace(b'/node_modules/three/', b'/lib/three/') if f.endswith('.js') else b)
for f in HOUSES: put(f)
SIDE = {'parts/aurea_south/data/houses.json': ('parts/aurea_south/data/houses_r34.json', '662632a7e570'), 'parts/crucifixo/data/houses.json': ('parts/aurea_south/cache/crucifixo-houses.json', 'e182d46f6970'),
        'parts/sapateiros_south/data/houses.json': ('parts/sapateiros_south/cache/side/sapateiros_south.json', 'e81776a12f16'), 'parts/nicolau_west/data/houses.json': ('parts/sapateiros_south/cache/side/nicolau_west.json', 'fa9626ca908b')}      # fronts by the street they face: all four only together
for l in (R / 'parts/sapateiros_south/r34-files.txt').read_text().splitlines():
    if (m := re.match(r'([0-9a-f]{12})  (\S+)', l)) and m[2] not in SIDE: put(m[2], None, m[1])
for f, q in SIDE.items(): put(f, *q)
for l in (R / 'parts/douradores/r34-files.txt').read_text().splitlines():
    if m := re.match(r'(parts/\S+)  ([0-9a-f]{12})', l): put(m[1], m[1].replace('fanqueiros/data', 'fanqueiros/cache/with_douradores') if 'fanqueiros/data' in m[1] else None, m[2])
p = S / 'app/places.json'; L = json.loads(p.read_text()); 'sapateiros_south' in L or L.insert(L.index('sapateiros') + 1, 'sapateiros_south'); L += [n for n in ('douradores', 'cross_assuncao_east') if n not in L]; p.write_text(json.dumps(L))
p = S / 'app/places.js'; s = p.read_text(); assert s.count('MOST = 2,') == 1; p.write_text(s.replace('MOST = 2,', 'MOST = 3,'))
subprocess.run(['uv', 'run', '-q', '--with', 'shapely', '--with', 'numpy', 'python', 'parts/sky/walls.py', str(S)], check=True, cwd=R); subprocess.run([sys.executable, 'parts/sky/clamp.py', str(S)], check=True, cwd=R)
fronts = [(f['id'], n, *sorted(tuple(round(c, 1) for c in q) for q in (f['a'], f['b']))) for n in L if (q := S / 'parts' / n / 'data/houses.json').exists() and isinstance(h := json.loads(q.read_text()), list) for f in h if 'a' in f]; ends = [f[2:] for f in fronts]
bad += [f'two fronts at one place: {f}' for f in fronts if ends.count(f[2:]) > 1] + [f'front missing: {i}' for i in ('w95417323_0', 'w97035280_1', '689733366_S1', '689733366_S2', '689733369_SW', '689733358_SE') if i not in {f[0] for f in fronts}]
J = S.with_name('joint'); old = S.with_name('joint.old'); subprocess.run(['rm', '-rf', str(old)]); J.exists() and J.rename(old); S.rename(J); subprocess.run(['rm', '-rf', str(old)])
print(len(L), 'places', L[-8:]); print('\n'.join(bad) or 'all sums as in the lists'); sys.exit(bool(bad))
