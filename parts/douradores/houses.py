# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Houses of Rua dos Douradores with both fronts of its corner houses, what is left of Prata's corner houses behind city/'s side fronts, and the church's back, by the rules of city/baixa.py:
uv run -q --with numpy --with rasterio --with pyproj python parts/douradores/houses.py  ->  data/list.json   (facts from photos: data/hand.json, by house or by front)"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'city')); sys.dont_write_bytecode = True; import baixa
NORTH = {97475296, 97475376, 97475310, 100546821, 100546805, 100546808, 100546768, 100546790, 97475304, 97475314, 97475384, 100546733, 100546788, 100546763}
MID = {689734951, 689734950, 689734946, 97476164, 100546751, 100546819, 100546730, 100546741, 1400852, 906283998}
SOUTH = {97476153, 97476166, 96319790, 96319781, 96319684, 96319662}
PRATA = {'97475383_JN': 'PE154', '100546744_JS': 'PE184', '100546797_AN': 'PE241', '689734952_AS': 'PE265', '689734945_VN': 'PE312'}      # corner houses of Prata: city/ has the first 12.6 m of these fronts, ours go on from there in the same make
fronts = json.loads((R / 'docs/city/baixa-fronts.json').read_text()); D = fronts['Rua dos Douradores']
D['E'].append({'id': 1400852, 'from': [144.2, -395.4], 'to': [145.0, -345.2], 'ridge': 22.0, 'name': None})      # block round São Nicolau's square, missing in the list (photos 502, 795); its front in Rua da Vitória is Fanqueiros' (nicolau3_VS)
D['E'] += [{'id': 1400852, 'from': [144.2, -395.4], 'to': [144.63, -368.5], 'ridge': 22.0, 'name': None}]; D['E'][-2]['from'] = [144.63, -368.5]      # in two steps, it falls 1.3 m
q = next(q for q in D['W'] if q['id'] == 97476164); q.update({'from': [137.7, -400.7], 'to': [138.1, -362.4]})      # the church's side wing behind the low stone corner of city/road.js church()
city = {h['id']: h for h in json.loads((R / 'city/data/rua-da-prata.json').read_text())['houses']}
F = [f for f in baixa.pick(fronts, ['Rua dos Douradores', 'Rua de Santa Justa:112..165', 'Rua da Assunção:112..165', 'Rua da Vitória:110..160']) if f['house'] in NORTH | MID | SOUTH or f['id'] in PRATA]
next(f for f in F if f['house'] == 1400852 and f['a'][1] < -368).update(id='1400852_DE2')
assert {f['house'] for f in F} == NORTH | MID | SOUTH | {int(k.split('_')[0]) for k in PRATA}
for f in F:
    if f['id'] not in PRATA: continue
    h = city[PRATA[f['id']]]; end = h['y'][1] if f['side'] == 'N' else h['y'][0]; x = round(h['x'][f['side'] == 'N'] + 12.6, 2); p, q = sorted((f['a'], f['b'])); s = [x, round(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]), 2)]; assert 0 < q[0] - x < 6 and abs(s[1] - end) < .6, (f['id'], s, q, end)
    f['a' if f['a'] == p else 'b'] = s; f['span'] = (x, q[0])
F = [f for f in F if abs(f['span'][1] - f['span'][0]) > 1]; F = baixa.rule(F)
for f in F:
    if f['id'] in PRATA: h = city[PRATA[f['id']]]; f.update({k: h[k] for k in ('plaster', 'joinery', 'floors', 'eave', 'wear', 'age', 'ground') if k in h}); f['floors'] = [q[:4] for q in f['floors']]; f.pop('tiles', None); h.get('tiles') and f.update(tiles=h['tiles']); f['roof'] = 'tile'
    elif f.get('age') != 'fresh': f['wear'] = round(.62 + .35 * f['wear'], 2)      # a poor lane (photos 501, 504): .75 to .9 where nothing was restored, as walls advised; Prata's corners stay as on Prata
p = H / 'data/hand.json'; hand = json.loads(p.read_text()) if p.exists() else {}; assert set(hand) <= {f['id'] for f in F} | {str(f['house']) for f in F}, 'hand.json names no such front'
for f in F:
    for k in (str(f['house']), f['id']): f.update(hand.get(k, {}))      # first what holds for the whole house
ends = lambda i: next(f for f in F if f['id'] == i)      # houses whose other front is Fanqueiros': the corner is open, base and eave as there
a, b, c = ends('1400852_DE'), ends('1400852_DE2'), ends('96319790_DE'); a['corner'] = [True, True]; c['corner'] = [True, False]; a['base'], c['base'] = .04, -1.59; d = round(a['base'] - b['base'], 2)
b['floors'] = [b['floors'][0], *([z + d, *r] for z, *r in b['floors'][1:])]; b['eave'] = round(b['eave'] + d, 2)      # one line of eaves over the whole block
for n, s in enumerate(s for f in F for s in f['shops'] if s[3] == 'display' and len(s) > 4 and s[4] in ('PASTELARIA', 'CAFÉ', 'CERVEJARIA', 'RESTAURANTE')): s[4] = ('PAPELARIA', 'FERRAGENS', 'CANDEEIROS')[n % 3]      # city/baixa.py turns some food shops into plain windows and leaves the sign
(H / 'data/list.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
for f in F: print(f['id'], f['a'], f['b'], 'ridge', f['ridge'], f['plaster'], f.get('tiles', ''), f['z'][0], f['z'][-1], 'base', f['base'], f['corner'], len(f['bays']), [''.join(map(str, q[1:3])) for q in f['floors']], f.get('eave'), f['roof'], [s[3] for s in f['shops']])
