# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What each house of Chiado looks like: data/fronts.json + the facts below -> data/houses.json, the list parts/chiado/rows.js builds. python3 parts/chiado/houses.py
Facts from photos 4, 131, 216, 250, 253, 252, 245, 272, 333, 808, 811, 812, 817, 339 (NOTES.md): colours compared house by house on 23 December. What no photo shows is left to rows.js, which deals out ordinary Lisbon houses."""
import json, math, pathlib
import fronts
HERE = pathlib.Path(__file__).resolve().parent
SKIP = set('96322156 96322177 96359446 96322185 96529098 96529083 96529059 96529055 1225126325 96592853 96592799 96592774 96322610 96322577 96494599 96494592 96321709 96322598 1067675160 96494557 1376350440 97306135 97360901 242825342 96494568'.split())      # churches (own models) and houses further off, which stay with the simple city
WHITE, CREAM, YELLOW, OCHRE = 'f7f5ef', 'f0e4c6', 'f2dd99', 'edd28c'      # the shared house tool takes about a third of the light off (dirt, old plaster): these are lighter than the photos
H = {      # upper: floors above the ground floor
    '96529118': dict(plaster=YELLOW, roof='mansard', upper=4, joinery='white', quoin=1, rail='green', dorms=1), '96529121': dict(plaster=WHITE, upper=5, rail='green', age='fresh'), '96529086': dict(plaster='efe6d2', upper=5, rail='green'), '96529054': dict(plaster='dbe3ea', upper=5, rail='green'), '96529075': dict(plaster='f0d9a2', upper=4), '96529095': dict(rail='green', plaster='f4efe2', upper=4), '96529056': dict(rail='green', plaster='f2dcc6', upper=4), '96321728': dict(rail='green', plaster='f0dcc4', upper=5),
    '96494632': dict(plaster=WHITE, upper=5, joinery='white', age='streaks'), '96494625': dict(plaster=WHITE, upper=4, joinery='white'),
    '96494514': dict(plaster='e6ebf6', tiles=[2, '3c5aa8'], upper=4, roof='parapet', joinery='white', ground='smooth'), '96494534': dict(plaster='e9eadd', upper=4), '96494569': dict(plaster='e6cfa4', upper=5), '96321718': dict(rail='green', plaster='e4e8d6', upper=5), '96321711': dict(rail='green', plaster='f5f2ea', upper=5), '96321703': dict(rail='green', plaster='efd3b8', upper=5), '96321700': dict(plaster='e8ebdc', upper=5),
    '96494567': dict(plaster='f2d488', upper=5, joinery='white', dorms=1), '96494556': dict(plaster='e3e1da', upper=5, joinery='iron', roof='mansard', dorms=1), '1376350441': dict(plaster='dfab9c', upper=5), '96494610': dict(plaster='eccf9c', upper=5),
    'r22059996': dict(plaster=WHITE, upper=6, joinery='white', dorms=1, age='fresh'), 'r1390100': dict(plaster='efe6cc', upper=4, joinery='white'),
    '96322612': dict(plaster=WHITE, upper=4, joinery='white'), '96322630': dict(plaster='f3e6cc', upper=5), '96322604': dict(plaster='e9d9cf', upper=4),
    '96322636': dict(plaster=OCHRE, roof='attic', upper=4, joinery='white', dorms=1, age='fresh', wear=.1), '96592871': dict(plaster=WHITE, upper=5, dorms=1), '96592788': dict(plaster='e6e4de', upper=5), '96592764': dict(plaster='f8f1dd', upper=5, roof='mansard', dorms=1, balustrade=True, joinery='white', age='fresh'),
    '97306154': dict(plaster='f4e2a2', upper=4, dorms=1), '97306151': dict(plaster='dfe4ec', tiles=[1, '7d92b8'], upper=4, dorms=1), '97306169': dict(plaster='dde4f0', tiles=[3, '6d86b8'], upper=4), '238135528': dict(plaster='d3dee8', upper=5), '96592783': dict(plaster='efe2c2', upper=3),
}
# floors from the photos, bottom to top: window (fr = down to the floor, re and sg = sash) and balcony (c = along the front, e = one each, - = none). A front's own id wins over its house
LOOK = {
    '96529118': 'frc frc re- sg-', '96529118_1': 'fre fre re- sg-', '96529118_2': 'fre fre re- sg-', '96529121': 'frc frc re- re- sg-', '96529086': 'frc re- frc re- rec', '96529054': 'frc re- frc re- sg-',      # 250, 253
    '96494514_0': 'frc re- frc frc', '96494514_1': 're- sg- sg- frc', '96494556': 'frc fre re- sg-', 'r1390100_0': 'sg- fre fre re-', 'r1390100_1': 'sg- fre fre re-', '96494567': 'frc re- re- re- sg-',      # 333, 253, 250, 245
    '96322636': 'fre fre fre', '96494556_3': 'frc re- frc sg-', '96592871': 'fre fre re- frc', '96592764': 'frc fre fre frc', '96494632': 'fre fre re- re- sg-', '97306154': 'fre fre sg- frc', '97306151': 'fre fre sg- frc', '97306169': 'fre fre sg- frc',      # 812, 811, 808
}
OWN = {'96494556_0': dict(deep=2.7), '97306151_3': dict(deep=1), '96494514_0': dict(tiles=[2, '9fb0dc'], plaster='eff1f7'), '96494556': dict(plaster='efdcbc', rail='iron', stone='e9e5da', age='fresh', wear=.1), '96322636': dict(drop=2.9), '96592764': dict(pitch=3.9), 'r1390100_0': dict(plaster=WHITE, open=[.62, 4.78, 33.6]), 'r1390100_1': dict(plaster=WHITE)}      # drop: the laser's eave is the top of a steep black mansard. 97306151_3 looks into a yard: 11 m deep, its side wall stood across Rua das Gáveas (27 December)
WARE = ('display', 'cafe', 'gold', 'clothes', 'souvenir', 'cakes')
def glazing(L, n, w, h=3.5): return [[round((i + .5) * L / n, 2), w, h, WARE[(i + int(L)) % 6]] for i in range(n)]      # never two alike side by side (253)      # wide dark shop windows between white stone piers (photos 253, 812)
OWN.update({'96494556_0': {**OWN['96494556_0'], 'shops': glazing(3.1, 1, 2.3)}, '96494556_1': dict(shops=glazing(2.8, 1, 2.0)), '96592764_1': dict(shops=glazing(35.6, 10, 2.7, 3.3))})
# the corner house has a ground floor 5.6 m high (253, 250): green wooden shop windows, a green board, and above it a glazed mezzanine, which near.js mezzanine() sets over each group of windows
GREEN, BLACK = '17382b', '16171a'
def pairs(L, n, w, words): return [[round((i + .5) * L / n + s * (w / 2 + .04), 2), w, 3.0, ('display', 'clothes', 'clothesd', 'display')[(2 * i + (s > 0)) % 4], words[i] if s < 0 else ' ', 'board', 0, GREEN] for i in range(n) for s in (-1, 1)]
OWN['96494556']['band'] = 5.6; OWN.update({'96494556_3': dict(shops=pairs(10.6, 2, 2.0, ['MODAS', 'MALHAS'])), '96494556_5': dict(shops=pairs(16.6, 3, 1.85, ['CAMISARIA', 'MODAS', 'SEDAS']))})
# ground floors of Rua Garrett ([middle, width, height, kind, sign, how, awning, cloth] for rows.js): wide shops across two bays, boards, awnings; trades instead of names; the order of the shops is invented. Photos: 250 and 253 the yellow house, 333 the long white one, 131 awnings on the pink house, 216 the black shop
def bay(L, n): return lambda i: round((i + .5) * L / n, 2)
def shop(L, n, *what):      # one entry a bay from the left end: 'house', or (kind, sign, board colour, awning colour); two bays with the same board colour side by side and sign ' ' read as one shop
    B, out, i = bay(L, n), [], 0; w = round(min(2.4, L / n - .7), 2)
    for q in what:
        if q == 'house': out.append([B(i), 1.3, 3.2, 'house']); i += 1; continue
        kind, sign, board, cloth = (*q, None, None)[:4]; h = 2.9 if cloth and board else 3.2      # board above an awning: it must fit under the balcony
        out.append([B(i), w, h, kind, *([sign] if sign else []), *(['board' if board else 'stone', 1.25 if cloth else 0, cloth or board] if board or cloth else [])]); i += 1
    assert i == n, (n, i); return dict(shops=out)
NAVY, WINE, SAND, BROWN = '1b2742', '4a1414', 'cfc4a6', '2e2019'
OWN['96529118_0'] = shop(20.7, 7, ('gold', 'PERFUMARIA', GREEN), ('goldd', ' ', GREEN), 'house', ('clothesd', 'TECIDOS', GREEN), ('display', ' ', GREEN), ('cafe', 'CAFÉ', BLACK, '1d2420'), ('cakes', 'CONFEITARIA'))
OWN['96529086_0'] = shop(12.4, 4, ('clothesd', 'RETROSARIA', WINE), ('display', ' ', WINE), 'house', ('souvenir', 'BORDADOS'))
OWN['96529121_0'] = shop(24.6, 8, 'house', ('clothes', 'MODAS', BLACK), ('display', ' ', BLACK), ('gold', 'JOALHARIA'), ('souvenird', 'ARTESANATO', NAVY), ('souvenir', ' ', NAVY), ('cakes', 'PASTELARIA', GREEN, SAND), ('display', 'LUVARIA'))
OWN['96529054_0'] = shop(19.3, 6, ('display', 'MALHAS', WINE), ('clothesd', ' ', WINE), 'house', ('cafed', 'CAFETARIA', BLACK, '2f4a3c'), ('display', 'PELES', BLACK), ('clothes', ' ', BLACK))
OWN['96529075_0'] = shop(20.5, 7, ('souvenir', 'AZULEJOS'), 'house', ('clothes', 'ALFAIATARIA', NAVY), ('display', ' ', NAVY), ('cakesd', 'DOCES', BLACK, '5a2420'), ('gold', 'OURIVESARIA', GREEN), ('goldd', ' ', GREEN))
OWN['96529095_0'] = shop(22.9, 7, ('clothesd', 'CAMISARIA', BLACK), ('display', ' ', BLACK), ('cafe', 'CAFÉ', GREEN, SAND), 'house', ('display', 'NOVIDADES', WINE), ('souvenird', ' ', WINE), ('gold', 'FILIGRANA'))
OWN['96529056_0'] = shop(13.9, 4, ('clothes', 'SEDAS', BLACK, BROWN), ('display', ' ', BLACK, BROWN), 'house', ('cakes', 'CHOCOLATES', BLACK, BROWN))
OWN['96494567_2'] = shop(10.5, 3, ('clothesd', 'MODAS', BLACK), ('display', 'NOVIDADES', BLACK), ('clothes', 'CHAPELARIA', BLACK))
OWN['96494625_0'] = shop(11.5, 4, ('display', 'CAMISARIA', BLACK, SAND), ('display', ' ', BLACK, SAND), 'house', ('display', 'LUVAS'))      # the terrace house (250)
OWN['96494534_0'] = shop(24.4, 8, ('souvenir', 'LIVROS', WINE), ('souvenird', ' ', WINE), 'house', ('cafe', 'CAFETARIA', GREEN, '2f4a3c'), ('display', 'ATELIER', BLACK), ('clothesd', ' ', BLACK), ('gold', 'JOIAS'), ('clothes', 'MODAS'))      # beside the blue tiles: the bookshop with its dark red front (252)
OWN['96494569_1'] = shop(22.8, 7, ('clothes', 'MODAS', BLACK), ('display', ' ', BLACK), 'house', ('souvenir', 'ARTESANATO'), ('cakes', 'PADARIA', NAVY, SAND), ('display', 'SEDAS', GREEN), ('clothesd', ' ', GREEN))
OWN['96321718_1'] = shop(11.5, 4, ('gold', 'OURO'), 'house', ('display', 'CHAPELARIA', WINE), ('clothes', ' ', WINE))
OWN['96321711_0'] = shop(10.5, 3, ('display', 'CAMISARIA', BLACK, BROWN), ('clothesd', ' ', BLACK, BROWN), 'house')
OWN['96321703_0'] = shop(19.3, 6, ('clothes', 'MODAS', NAVY), ('display', ' ', NAVY), ('cafed', 'SNACK BAR'), 'house', ('gold', 'PERFUMARIA', BLACK), ('goldd', ' ', BLACK))
WIN = dict(fr=2.75, re=2.1, sg=1.75); STYLE = {'96322636': 'bars', '96494632': 'bars', '96592764': 'bars', '96592871': 'bars', 'r1390100': 'lace'}
def floors(f, look):
    band = f.get('band', 4.12); eave = f['top'] - f['base']; q = look.split(); step = (eave - band - .75) / len(q); out = []
    for k, w in enumerate(q):
        kind, bal = w[:2], w[2].replace('-', ''); up = .28 if kind == 'fr' or bal else .85 if kind == 're' else .7
        if kind == 'fr' and step < 3.2: kind = 're'      # low storeys: a door of 2.1 m on its balcony
        z = round(band + up + k * step, 2); assert z + WIN[kind] < eave - .3, (f['id'], k, step); out.append([z, kind, bal or None, STYLE.get(f['id'].split('_')[0], 'lace')])
    return out
STONES = [('d8d2c4', 'fresh', .15), ('ccc7ba', 'streaks', .28), ('d6d6d2', 'patches', .15), ('d3c4a1', 'streaks', .25), ('bfbcb4', 'soot', .28), ('d8d1c2', 'patches', .22)]      # cleaned, yellow-brown, cool grey, cream, sooty, common lioz
def main():
    out = []
    for f in fronts.main():
        if f['house'] in SKIP or f['id'] in ('96321703_1', '96321700_1') or f['L'] < 2: continue      # two backs in a courtyard
        h = {**H.get(f['house'], {}), **OWN.get(f['house'], {}), **OWN.get(f['id'], {})}; h = {k: v for k, v in h.items() if v is not None}; L = math.dist(f['a'], f['b']); n = max(1, round(L / h.get('pitch', 3.1))); drop = h.pop('drop', 0)
        if h.pop('dorms', 0) and L > 6: h['dorm'] = list(range(0, n, 2 if n > 5 else 1))
        out.append(dict(id=f['id'], a=f['a'], b=f['b'], z=f['z'], top=round(f['eave'][3] + .2 - drop, 2), **h))
    i = next(i for i, f in enumerate(out) if f['id'] == '96494556_1'); r = out[i]      # the 1.65 m return beside the metro, too short for fronts.py: without it you see two bare end walls
    out.insert(i + 1, {**r, 'id': '96494556_2', 'a': r['b'], 'b': out[i + 1]['a'], 'z': [r['z'][-1], out[i + 1]['z'][0]], 'shops': [], 'floors': [], 'deep': 2.7})
    for f in out:      # a right-angled corner of one house: mouldings and roof run round it
        for g in out:
            if f is not g and f['id'].split('_')[0] == g['id'].split('_')[0] and f['b'] == g['a']:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a * d - b * c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    # stone and dirt of the ground floors: no two houses within 45 m alike while there is a choice (main session: all doors in one brown-grey)
    mid = {}; [mid.setdefault(f['id'].split('_')[0], []).append(((f['a'][0] + f['b'][0]) / 2, (f['a'][1] + f['b'][1]) / 2)) for f in out]; made = {}
    for k in sorted(mid, key=lambda k: mid[k][0]):
        near = sorted((min(math.dist(p, q) for p in mid[k] for q in mid[o]), o) for o in made); taken = [made[o] for d, o in near if d < 45][:len(STONES) - 1]; made[k] = min((i for i in range(len(STONES)) if i not in taken), key=lambda i: (list(made.values()).count(i), i))
    for f in out:      # white and pale blue fronts are clean, with dark frames (photos 249, 250)
        if f.get('plaster') in (WHITE, 'dbe3ea', 'e6e4de', 'e6ebf6', 'd3dee8', 'dde4f0') and f['id'][:8] not in ('96592764',): f.update(age='fresh', wear=.08, joinery='green' if int(f['id'].split('_')[0].lstrip('r')) % 2 else 'iron')
    for f in out: stone, age, wear = STONES[made[f['id'].split('_')[0]]]; f.setdefault('stone', stone); f.setdefault('age', age); f.setdefault('wear', wear)
    for i, f in enumerate(out):      # Rua Garrett's walls are cream, not grey (250, 245)
        if f['a'][0] > -320 and f.get('plaster') in ('e4e8d6', 'e8ebdc', 'f5f2ea', 'e3e1da', None): f['plaster'] = ('f8e8c0', 'f9eed2', 'f4e0b4')[int(f['id'].split('_')[0].lstrip('r')) % 3]
    base = {}
    for f in out: base.setdefault(f['id'].split('_')[0], []).extend(f['z'])      # one house has its first floor at one height all round, unless the hill is too steep for that
    for f in out:
        z = base[f['id'].split('_')[0]]
        if max(z) - min(z) < 2.4: f['base'] = round(max((max(z) + min(z)) / 2, max(z) - 1.22), 2)
        look = LOOK.get(f['id']) or LOOK.get(f['id'].split('_')[0])
        if look: f.setdefault('base', round(max((max(f['z']) + min(f['z'])) / 2, max(f['z']) - 1.22), 2)); f['floors'] = floors(f, look); f['upper'] = len(f['floors'])
    for f in out:
        f.pop('rail', None)      # black lattice down the whole street (245, 250)
        if f['id'] in ('96494556_0', '96494556_1', '96494556_2'): f.update(floors=[], shops=[], open=[-2, 20, 99])      # near.js corner(): the stone tower stands here
    (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main(); print(len(o), 'fronts of', len({f['id'].split('_')[0] for f in o}), 'houses,', sum('corner' in f for f in o), 'round a corner; without facts:', sorted({f['id'].split('_')[0] for f in o} - set(H)))
