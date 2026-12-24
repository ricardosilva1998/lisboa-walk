# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our houses in Rua da Conceição, Rua de São Nicolau, Rua de São Julião and Rua do Comércio, both fronts of each, by the rules of city/baixa.py:
uv run -q --with numpy --with rasterio --with pyproj python parts/conceicao/houses.py  ->  data/list.json   (facts from photos: data/hand.json)"""
import json, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'city')); sys.dont_write_bytecode = True; import baixa
OURS = {689733363, 689733365, 689733352, 97035333, 97035249, 97035303, 1396208, 97476163, 96319736, 96319770, 96319712, 96319665, 96319782,
        97032409, 102305385, 431591515, 97035252, 689733368, 689733369, 689733358, 97476160, 97476165, 97476158,
        97035225, 97035290, 97035269, 97035314, 97035315, 97779153, 19291170, 96319795, 96319794, 96319751, 96315945, 96315912,
        1396217, 96315942, 96315922, 96315924, 1449964596,
        97035245, 97035219, 97035239, 96319674,
        96313040, 96313041, 96313036, 96313061, 96315897, 96315903, 96315954}      # last line: Rua do Comércio's south side (planning, 23 December), for the version after tonight's
LEFT, RIGHT = {'97035303_CS': 9.9, '689733352_CN': 10.1, '97035315_JN': 9.3, '96313040_CS': 4.9}, {'97476163_CN': 120.5, '96319770_CS': 120.3, '97476160_NN': 122.1, '97476158_NS': 121.9, '96313041_CS': 49.1}      # city/ has the rest: a front ends (starts) at this x
fronts = {**json.loads((R / 'docs/city/baixa-fronts.json').read_text()), 'Rua da Prata': {'W': [], 'E': []}}
for st, side, i, a, b, ridge in (      # the big blocks, missing in the list because the map has them as relations; outlines: parts/crucifixo/place.py feet()
    ('Rua da Conceição', 'S', 1396208, (-113.3, -503.3), (-49.7, -504.2), 24.0), ('Rua Áurea', 'W', 1396208, (-50.3, -537.1), (-49.7, -504.2), 24.0), ('Rua de São Julião', 'N', 1396208, (-113.8, -536.1), (-50.3, -537.1), 24.0),      # bank block (photo 607)
    ('Rua de São Julião', 'S', 97779153, (-104.4, -545.5), (-50.5, -546.1), 23.3),
    ('Rua de São Julião', 'S', 19291170, (-38.2, -546.55), (8.4, -547.25), 24.4), ('Rua Áurea', 'E', 19291170, (-39.0, -579.8), (-38.2, -546.55), 24.4),
    ('Rua do Comércio', 'N', 19291170, (-39.0, -579.8), (7.6, -580.5), 24.4), ('Rua do Comércio', 'N', 1396217, (46.1, -581.0), (93.4, -581.9), 24.4),      # MUDE is 1396217; city/ has both corners at Rua Augusta
    ('Rua de São Julião', 'S', 1396217, (46.7, -547.65), (94.0, -548.5), 24.4), ('Rua da Prata', 'E', 96315945, (106.5, -572.9), (106.9, -548.7), 22.2),
    ('Rua da Prata', 'W', 1396217, (93.4, -581.9), (94.0, -549.0), 24.4), ('Rua da Prata', 'E', 96315942, (106.35, -582.1), (106.5, -572.9), 24.7),
    ('Rua da Prata', 'W', 96313061, (91.9, -609.0), (92.1, -595.9), 22.5), ('Rua da Prata', 'E', 96315897, (106.7, -618.3), (107.4, -596.1), 25.1)): fronts[st][side].append({'id': i, 'from': list(a), 'to': list(b), 'ridge': ridge, 'name': None})
q = next(q for q in fronts['Rua de São Nicolau']['N'] if q['id'] == 97476165); fronts['Rua de São Nicolau']['N'].append({**q, 'from': [158.5, -417.6]}); q['to'] = [158.5, -417.6]      # its cut corner towards the church (map)
F = [f for f in baixa.pick(fronts, ['Rua Áurea', 'Rua dos Sapateiros', 'Rua dos Douradores', 'Rua da Conceição', 'Rua de São Nicolau', 'Rua de São Julião', 'Rua do Comércio', 'Rua da Prata']) if f['house'] in OURS]; assert {f['house'] for f in F} == OURS
for f in F:
    for at, cut in ((LEFT, True), (RIGHT, False)):
        if f['id'] not in at: continue
        x = at[f['id']]; p, q = sorted((f['a'], f['b'])); s = [x, round(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]), 2)]
        f['a' if (f['a'] == q) == cut else 'b'] = s; f['span'] = (p[0], x) if cut else (x, q[0])
[f.update(id=f['id'] + '2') for f in F if f['house'] == 97476165 and f['a'] == [158.5, -417.6]]
F = baixa.rule(F); p = H / 'data/hand.json'; hand = json.loads(p.read_text()) if p.exists() else {}; assert set(hand) <= {f['id'] for f in F} | {str(f['house']) for f in F}, 'hand.json names no such front'
for f in F: f.update(hand.get(str(f['house']), {})); f.update(hand.get(f['id'], {}))      # first what holds for the whole house
# no two neighbours alike (baixa-grid.md, 10.5): photographed houses keep their colour, the others give way to the houses beside them and, less strictly, opposite
KNOWN = {1396208, 97035333, 97035249, 97035303, 689733363, 689733352, 97476163, 96319736, 97035225, 97779153, 1396217, 19291170, 96319770, 97035239, 96319674, 96313040, 96313041}
for f in F:
    if f['house'] in KNOWN and not any('tiles' in hand.get(k, {}) for k in (str(f['house']), f['id'])): f.pop('tiles', 0)      # tiles by chance only where no photo says otherwise (the museum is plain, 1090)
COATS = 'e8c078 c3d0d7 e0b3a0 e2dac6 c5cab0 ecd592 aebcbd d9b3a4 dfcc9c cfc2d2 f1efe8 ecc979 cfd3cd e9dcae c5ba9a e8d3cb'.split()
CITY = [dict(house=0, st=st, side=s, a=[x, y], b=[z, y], plaster=c) for st, s, x, z, y, c in (('Rua da Conceição', 'N', 10.1, 22.7, -495.9, 'ebe0be'), ('Rua da Conceição', 'S', 22.5, 9.9, -504.9, 'ebe5d6'), ('Rua de São Julião', 'N', 9.3, 21.9, -538.2, 'e9e6da'), ('Rua de São Julião', 'N', 34.9, 47.5, -538.7, 'edeae0'), ('Rua do Comércio', 'S', 4.9, 17.5, -594.6, 'f0ead8'), ('Rua do Comércio', 'S', 36.5, 49.1, -594.7, 'f0e6c2'))]
def lab(c):
    r = [(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4)]; r = [v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4 for v in r]; f = [v ** (1 / 3) if v > .008856 else 7.787 * v + 16 / 116 for v in ((.4124 * r[0] + .3576 * r[1] + .1805 * r[2]) / .9505, .2126 * r[0] + .7152 * r[1] + .0722 * r[2], (.0193 * r[0] + .1192 * r[1] + .9505 * r[2]) / 1.089)]; return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])
def room(f, coat, coats):      # how far this coat is from the neighbours', in steps of what one just needs: 11 beside, 6 opposite
    k, w = (1 if f['side'] in 'EW' else 0), []
    for g in F + CITY:
        if g['st'] != f['st'] or g['house'] == f['house']: continue
        (p, q), (r, s) = sorted((f['a'][k], f['b'][k])), sorted((g['a'][k], g['b'][k])); gap = max(r - q, p - s); need = 11 if g['side'] == f['side'] and gap < 1.5 else 6 if g['side'] != f['side'] and gap < -4 else 0
        if need and (c := coats.get(g['house'], g['plaster'])): w.append(math.dist(lab(coat), lab(c)) / need)
    return min(w, default=9)
coats = {f['house']: f['plaster'] for f in F}
for turn in range(3):
    for i in sorted(set(coats) - KNOWN - {f['house'] for f in F if f.get('tiles')}):
        mine = [f for f in F if f['house'] == i]; fit = lambda c: min(room(f, c, coats) for f in mine)
        if fit(coats[i]) < 1: order = COATS[i % len(COATS):] + COATS[:i % len(COATS)]; coats[i] = next((c for c in order if fit(c) >= 1.2), max(order, key=fit))
for f in F: f['plaster'] = coats[f['house']]
print('too alike:', sorted({(f['house'], round(room(f, f['plaster'], coats), 2)) for f in F if room(f, f['plaster'], coats) < 1}))
for f in F: f['shops'] = [[*s[:3], *([f['openings']] if isinstance(f['openings'], str) else f['openings'])] if 'openings' in f and s[3] != 'house' else s for s in f['shops']]; f.pop('openings', 0)      # banks and the museum: every opening the same kind, no shops
for f in F: w, h = f.pop('slim', (9, 0)); f['shops'] = [[s[0], min(s[1], w), max(s[2], h), *s[3:]] if s[3] != 'house' else s for s in f['shops']]      # tall narrow stone openings (photos 675, 633)
# A shop's room is 1.45 m to each side at 2.2 m width. At a corner with openings on both streets it must end behind the other one's glass (.26 m) or door (.36 m), or its back wall and a dark panel stand in front of them
for f in F:
    L = math.dist(f['a'], f['b'])
    for e in 'ab':
        for g in F:
            if g is f or math.dist(f[e], g['ba'['ab'.index(e)]]) > .3: continue
            away = lambda h, end, s: s[0] if end == 'a' else math.dist(h['a'], h['b']) - s[0]
            other = [s for s in g['shops'] if away(g, 'ba'['ab'.index(e)], s) < 2]
            if other: f['shops'] = [[s[0], round(min(s[1], (away(f, e, s) - (.40 if other[0][3] == 'house' else .30)) / .66), 2), *s[2:]] if away(f, e, s) < 2 and s[3] not in ('house', 'shutter') else s for s in f['shops']]
(H / 'data/list.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name') and v not in ([False, False], [])}, ensure_ascii=False) for f in F) + '\n]\n')
for f in F: print(f['id'], f['a'], f['b'], f['plaster'], f['z'][0], f['z'][-1], 'base', f['base'], f['corner'], len(f['bays']), f['floors'], f.get('eave'), f['roof'], [s[3] for s in f['shops']], f.get('tiles', ''))
