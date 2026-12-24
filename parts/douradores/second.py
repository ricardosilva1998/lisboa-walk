# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
raise SystemExit('out of date: writes the south version, see second-way.md; the valid copy is cache/site34rule')
"""The second way of second-way.md, for r34 with TWO places in full (decided 24 December, 10:55): python3 parts/douradores/second.py
-> cache/second/ (the three files, for the packer and their owners) and cache/site34two (sky's r34p, two places, with them). Nobody's folder is touched.
1. cross_assuncao_east has no houses and its finished ground from the start: it offers no full(), so it takes no seat (West)
2. the front 96319790_NT goes from Fanqueiros to our own south piece; its roof stays with Fanqueiros, so bare. Not to nicolau_east: Fanqueiros and Douradores keep both seats until x 141 when one turns in from Rua dos Fanqueiros (cache/seats.mjs)"""
import json, pathlib, shutil, subprocess
R = pathlib.Path(__file__).resolve().parents[2]; H = R / 'parts/douradores/cache'; A, B, OUT = R / 'parts/sky/cache/w/r34p/.public/site', H / 'site34two', H / 'second'
assert not B.exists(), f'{B} is there already'
OUT.mkdir(exist_ok=True); [p.unlink() for p in OUT.iterdir()]; subprocess.run(['cp', '-cR', str(A), str(B)], check=True)
web = lambda s: s.replace('/node_modules/three/', '/lib/three/')
p = B / 'app/places.js'; s = p.read_text(); assert s.count('MOST = 3') == 1; p.write_text(s.replace('MOST = 3', 'MOST = 2'))
(B / 'parts/baixa_cross/cross.js').write_text(web((R / 'parts/baixa_cross/cross.js').read_text()))
s = (R / 'parts/cross_assuncao_east/near.js').read_text(); assert 'no full()' in s; new = {'parts/cross_assuncao_east/near.js': s}      # live since 24 December, written by West's build.py
assert json.loads((R / 'parts/cross_assuncao_east/data/houses.json').read_text()) == []
f, n = json.loads((R / 'parts/fanqueiros/cache/with_douradores/houses.json').read_text()), json.loads((R / 'parts/douradores/cache/before_front/south-houses.json').read_text())
front = [h for h in f if h['id'] == '96319790_NT']; assert len(front) == 1 and not any(h['id'] == '96319790_NT' for h in n)
ns = next(h for h in f if h['id'] == '96319790_NS'); assert ns['shops'][-1][:2] == [16.13, 2.08]; ns['shops'][-1][1] = 1.7623946924232838      # rows.js narrows the last shop because of 96319790_NT round the corner; without that front in the list its room would reach behind the shutter there (Conceicao, 24 December)
dump = lambda l: json.dumps(l, ensure_ascii=False, separators=(',', ':'))
new['parts/fanqueiros/data/houses.json'] = dump([h for h in f if h['id'] != '96319790_NT']); new['parts/douradores/south/data/houses.json'] = dump(n + [{**front[0], 'bare': True}])
for q, t in new.items(): (OUT / q.replace('parts/', '').replace('/', '-')).write_text(t); (B / q).write_text(web(t))
print('site34two:', len(f), '->', len(f) - 1, 'fronts at Fanqueiros,', len(n), '->', len(n) + 1, 'in douradores/south')
