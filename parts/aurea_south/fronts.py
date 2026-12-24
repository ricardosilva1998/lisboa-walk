# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Whose front is it? A front belongs to the street it faces: that street is always in full there, a third place is not (main, 24 December: the ground floor of 95417323 was flat grey beside the pavement).
python3 parts/aurea_south/fronts.py: data/houses.json without the bank's back (Sapateiros south has it) and with Rua do Crucifixo's two fronts on Rua Áurea -> data/houses_r34.json; Crucifixo's list without them -> cache/crucifixo-houses.json. Only together."""
import hashlib, json, pathlib
W = pathlib.Path(__file__).resolve().parent; TAKE = ('w95417323_0', 'w97035280_1'); dump = lambda p, L: (p.write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':'))), print(hashlib.sha256(p.read_bytes()).hexdigest()[:12], len(L), p.name))
C = json.loads((W.parent / 'crucifixo/data/houses.json').read_text()); mine = [f for f in C if f['id'] in TAKE]; assert len(mine) == 2, 'already taken out there?'
dump(W / 'data/houses_r34.json', [f for f in json.loads((W / 'data/houses.json').read_text()) if f['id'] != '689733366_SW'] + [{**f, 'bare': True} for f in mine])      # bare: body and roof stay with Crucifixo
dump(W / 'cache/crucifixo-houses.json', [f for f in C if f['id'] not in TAKE])
