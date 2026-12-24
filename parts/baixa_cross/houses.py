# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The corner houses baixa handed over (docs/city/baixa-grid.md, 13), each with both fronts, by the rules of city/baixa.py:
uv run -q --with numpy --with rasterio --with pyproj python parts/baixa_cross/houses.py  ->  data/houses.json   (facts from photos: data/hand.json)"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'city')); sys.dont_write_bytecode = True; import baixa
OURS = {96321722, 97475358, 97475333, 97475336, 97035262, 97035263, 332164340, 97035306, 97032430, 523390370, 523390371, 431591517, 97035328}
F = [f for f in baixa.pick(json.loads((R / 'docs/city/baixa-fronts.json').read_text()), ['Rua Áurea', 'Rua dos Sapateiros', 'Rua de Santa Justa', 'Rua da Vitória']) if f['house'] in OURS]
assert {f['house'] for f in F} == OURS and len(F) == 25
f = next(f for f in F if f['id'] == '97035306_VN'); (x0, y0), (x1, y1) = f['a'], f['b']; f['b'] = [13.2, round(y0 + (y1 - y0) * (13.2 - x0) / (x1 - x0), 2)]; f['span'] = (x0, 13.2)      # the rest stands in city/
F = baixa.rule(F); p = H / 'data/hand.json'; hand = json.loads(p.read_text()) if p.exists() else {}; assert set(hand) <= {f['id'] for f in F}
for f in F: f.update(hand.get(f['id'], {}))
(H / 'data/houses.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
for f in F: print(f['id'], f['plaster'], f['z'][0], f['z'][-1], f['corner'], len(f['bays']), [s[3] for s in f['shops']], f.get('tiles', ''))
