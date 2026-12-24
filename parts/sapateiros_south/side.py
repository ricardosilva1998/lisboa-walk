# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two fronts of the corner houses that face our street, from the list of parts/nicolau_west (Conceição's yes, 24 December; the same two corners of conceicao_west stay there: from Rua da Conceição our street is the third, ask again if app/places.js gets MOST = 3). A front belongs to the street it faces: only the two nearest places are in full, and here Rua Áurea south is always the second, so these stood with flat dark ground floors beside the pavement (r34, as parts/aurea_south/fronts.py).
python3 parts/sapateiros_south/side.py: side.json (once, kept) -> added to data/houses.json; the neighbours' lists without them -> cache/side/<place>.json. Only together. Body, roof and ground stay theirs. Last step of run.sh, after bank.py."""
import hashlib, json, pathlib
W = pathlib.Path(__file__).resolve().parent; TAKE = {'nicolau_west': ('689733369_SW', '689733358_SE')}; ids = {i for t in TAKE.values() for i in t}
S = W / 'side.json'; lists = {n: json.loads((W.parent / n / 'data/houses.json').read_text()) for n in TAKE}; dump = lambda F: '[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False) for f in F) + '\n]\n'
if not S.exists(): S.write_text(dump([{**f, 'bare': True} for n, L in lists.items() for f in L if f['id'] in TAKE[n]]))
side = json.loads(S.read_text()); assert {f['id'] for f in side} == ids, 'a front is missing in side.json'
p = W / 'data/houses.json'; F = [f for f in json.loads(p.read_text()) if f['id'] not in ids] + side; p.write_text(dump(F)); print('side:', len(F), 'fronts in all')
(W / 'cache/side').mkdir(parents=True, exist_ok=True)
for n, L in lists.items(): q = W / f'cache/side/{n}.json'; q.write_text(dump([f for f in L if f['id'] not in ids])); print(n, len(L), '->', len(json.loads(q.read_text())), hashlib.sha256(q.read_bytes()).hexdigest()[:12])
