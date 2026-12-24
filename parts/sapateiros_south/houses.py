# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our houses on Rua dos Sapateiros south of Santa Justa, every street front of each, by the rules of city/baixa.py -> data/list.json   (facts from photos: data/hand.json)
uv run -q --with numpy --with rasterio --with pyproj python parts/sapateiros_south/houses.py
Corner houses at Santa Justa and Vitória are west's, those at São Nicolau and Conceição conceicao's; the bank 689733366 stands in parts/aurea_south with its front here."""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'city')); sys.dont_write_bytecode = True; import baixa
OURS = {97475344, 97475341, 97475350, 97475324, 97475308, 97475342, 97035313, 97035309, 97035293, 97035281, 431591533, 431591541, 431591534, 431591540, 689733361, 689733353,      # east, north to south
        97475332, 97475380, 97475378, 97475354, 97035247, 97035220, 902179509, 902179510, 332164341, 523390373, 523390375, 523390377}      # west
if __name__ == '__main__':
    F = [f for f in baixa.pick(json.loads((R / 'docs/city/baixa-fronts.json').read_text()), ['Rua dos Sapateiros', 'Rua da Assunção']) if f['house'] in OURS]; assert {f['house'] for f in F} == OURS
    F = baixa.rule(F); p = H / 'data/hand.json'; hand = json.loads(p.read_text()) if p.exists() else {}; assert set(hand) <= {f['id'] for f in F} | {str(f['house']) for f in F}, 'hand.json names no such front'
    for f in F: f.update(hand.get(str(f['house']), {})); f.update(hand.get(f['id'], {}))
    for f in F:      # the rule gives a whole house one trade: six cake shops in a row. Two bays keep it, the others get the small trades of this street
        seen = 0
        for i, q in enumerate(f['shops']):
            if q[3] in ('cakes', 'cafe', 'cafed'):
                seen += 1
                if seen > 2: q[3:] = [('display', 'shutter', 'empty', 'clothes', 'shutter')[(f['house'] + i) % 5]]
    for f in F:
        for q in f['shops']:
            if len(q) > 7 and q[7] == 'd9cfb4': q[7] = 'b8a67e'      # the pale cloth burnt out to white
    (H / 'data/list.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
    for f in F: print(f['id'], f['a'], f['b'], f['plaster'], 'z', f['z'][0], f['z'][-1], 'base', f['base'], len(f['bays']), len(f['floors']), f['roof'], [s[3] for s in f['shops']], f.get('tiles', ''))
