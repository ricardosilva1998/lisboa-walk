# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The second way of second-way.md as a trial copy, for the case that r34 keeps TWO places in full: python3 parts/douradores/second.py -> cache/site34two (clone of cache/site34) and cache/second/ (the files the owners would take). Nobody's folder is touched.
1. a crossing without houses keeps its finished ground and offers no full(): it takes no seat (West: parts/baixa_cross/cross.js)
2. the front 96319790_NT goes from Fanqueiros to nicolau_east; its roof stays with Fanqueiros, so bare"""
import json, pathlib, shutil, subprocess
H = pathlib.Path(__file__).parent / 'cache'; A, B, OUT = H / 'site34', H / 'site34two', H / 'second'
assert not B.exists(), f'{B} is there already'
subprocess.run(['cp', '-cR', str(A), str(B)], check=True); OUT.mkdir(exist_ok=True)
def swap(f, a, b): p = B / f; s = p.read_text(); assert s.count(a) == 1, (f, a, s.count(a)); p.write_text(s.replace(a, b))
swap('app/places.js', 'MOST = 3', 'MOST = 2')
swap('parts/baixa_cross/cross.js', '  return {\n    ground, walls:', '  const seat = rows || also || LISTS[place] || !paved, place_ = {\n    ground, walls:')
swap('parts/baixa_cross/cross.js', 'dispose() { gone = true; this.light();', 'dispose() { gone = true; place_.light?.();')
swap('parts/baixa_cross/cross.js', 'kit.drop(far); },\n  };\n};', 'kit.drop(far); },\n  };\n  if (!seat) { delete place_.full; delete place_.light; }      // nothing more to show from near: the seat goes to a street with houses\n  return place_;\n};')
F, N = (B / f'parts/{n}/data/houses.json' for n in ('fanqueiros', 'nicolau_east')); f, n = (json.loads(p.read_text()) for p in (F, N))
front = [h for h in f if h['id'] == '96319790_NT']; assert len(front) == 1 and not any(h['id'] == '96319790_NT' for h in n)
F.write_text(json.dumps([h for h in f if h['id'] != '96319790_NT'], ensure_ascii=False, separators=(',', ':'))); N.write_text(json.dumps(n + [{**front[0], 'bare': True}], ensure_ascii=False, separators=(',', ':')))
for p in ('parts/baixa_cross/cross.js', 'parts/fanqueiros/data/houses.json', 'parts/nicolau_east/data/houses.json'): shutil.copy2(B / p, OUT / p.replace('/', '-'))
print('site34two:', len(f), '->', len(f) - 1, 'fronts at Fanqueiros,', len(n), '->', len(n) + 1, 'at nicolau_east')
