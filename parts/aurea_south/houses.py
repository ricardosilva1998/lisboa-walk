# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our houses on Rua Áurea south of Santa Justa, every street front of each, by the rules of city/baixa.py -> data/list.json   (facts from photos: data/hand.json)
uv run -q --with numpy --with rasterio --with pyproj python parts/aurea_south/houses.py      The corner houses at Santa Justa and Vitória are west's, those at São Nicolau, Conceição and São Julião conceicao's."""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'city')); sys.dont_write_bytecode = True; import baixa
OURS = {97475321, 97475375, 97475299, 97475297, 95417301, 902179511, 902179512, 97035319, 97035229, 523390372, 523390374, 523390376, 689733366,      # east, north to south
        96321668, 96321689, 97035231, 97032422, 97032424, 97035310}      # west
STREETS = ['Rua Áurea', 'Rua da Assunção', 'Rua dos Sapateiros']
F = [f for f in baixa.pick(json.loads((R / 'docs/city/baixa-fronts.json').read_text()), STREETS) if f['house'] in OURS]; assert {f['house'] for f in F} == OURS
F = baixa.rule(F); p = H / 'data/hand.json'; hand = json.loads(p.read_text()) if p.exists() else {}; assert set(hand) <= {f['id'] for f in F} | {str(f['house']) for f in F}, 'hand.json names no such front'
for f in F: f.update(hand.get(str(f['house']), {})); f.update(hand.get(f['id'], {}))      # first what holds for the whole house
NEXT = ('gold', 'clothes', 'shutter', 'display', 'clothesd', 'empty')      # the rule gives a house one trade, six gold shops in a row: a shop keeps three bays, two in the lanes, the next ones take turns, plain and without a sign
for f in F:
    most = 3 if f['id'].endswith(('_ÁE', '_ÁW')) else 2; n, k, was = 0, f['house'], None
    for q in f['shops']:
        if q[3] == 'house': n, was = 0, None; continue
        if len(q) > 4 or was is None: n, now = 0, q[3]      # its own sign: a new shop
        elif n >= most: k += 1; k += NEXT[k % 6] == now; n, now = 0, NEXT[k % 6]
        if f['id'] == '689733366_SW' and now != 'cakes': now = ('shutter', 'empty')[k % 2]      # back of a bank: one shop, then blinds
        q[3] = now; n += 1; was = now
    run = [q[3] for q in f['shops']]; assert not any(len(set(run[i:i + most + 1])) == 1 and run[i] != 'house' for i in range(len(run) - most)), (f['id'], run)
(H / 'data/list.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
for f in F: print(f['id'], f['a'], f['b'], f['plaster'], 'z', f['z'][0], f['z'][-1], 'base', f['base'], len(f['bays']), f['floors'], f['roof'], [s[3] for s in f['shops']], f.get('tiles', ''))
