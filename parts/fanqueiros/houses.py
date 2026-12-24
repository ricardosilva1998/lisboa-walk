# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House list of the street: the rule of city/baixa.py (docs/city/baixa-grid.md, 13), our own pavement heights, the church block and the south fronts the list lacks, and on top what photos show (LOOK) -> data/houses.json
uv run -q --with numpy --with rasterio --with pyproj python parts/fanqueiros/houses.py      (12 s; --all: with the front that stands in parts/nicolau_east, only for the roofs)   then: node parts/chiado/rows.check.mjs parts/fanqueiros/data/houses.json"""
import json, math, pathlib, random, subprocess, sys, zlib
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'city')]; sys.dont_write_bytecode = True
import baixa, lay
WISH = ['Rua dos Fanqueiros', 'Rua de Santa Justa:158..200', 'Rua da Assunção:158..175', 'Rua da Vitória:157..175', 'Rua de São Nicolau:155..175', 'Rua da Conceição:155..199', 'Rua de São Julião:154..193', 'Rua do Comércio:153..193']
NOT = {'96313102_FE', '97475302_FW', '97476165_NN', '96319790_NS'}      # two stand in Figueira's rows E5 and S1, the third is the cross street's, the fourth cuts its corner off (MORE has both walls)
def own(id, house, side, a, b, ridge): k = 1 if side in 'EW' else 0; return dict(id=id, house=house, st='Rua dos Fanqueiros', side=side, k=k, span=tuple(sorted((a[k], b[k]))), a=list(a), b=list(b), ridge=ridge, name=None)
MORE = [own('nicolau0_FW', 'nicolau', 'W', (172.41, -361), (172.55, -345.6), 21.5), own('nicolau_VS', 'nicolau', 'S', (172.55, -345.6), (158.5, -345.4), 21.5), own('nicolau3_VS', 'nicolau3', 'S', (158.5, -345.4), (145.0, -345.2), 21.0), own('nicolau1_FW', 'nicolau1', 'W', (172.26, -378), (172.41, -361), 21.0), own('96319790_NS', 96319790, 'S', (171.7, -438.2), (158.3, -426.8), 23.01), own('96319790_NT', 96319790, 'S', (158.3, -426.8), (143.8, -426.6), 23.01), own('nicolau2_FW', 'nicolau2', 'W', (172.11, -394.4), (172.26, -378), 21.5),
        own('96315906_AN', 96315906, 'N', (180.1, -646.5), (213.24, -656.32), 24.7), own('96315902_AN', 96315902, 'N', (153.7, -639.9), (168.6, -640.3), 21.9), own('96315906_ME', 96315906, 'W', (213.24, -656.32), (213.4, -638.52), 24.7)]      # south fronts: laser heights in front of them
arches = lambda n, L, kind, sign=None: [[round((i + .5) * L / n, 2), 2.0, 3.3, kind, *([sign] if sign and i == 0 else [])] for i in range(n)]
LIFT = dict(plaster='dde2e4', tiles=[2, '7f9cc4'], ground='', joinery='white', wear=.3, age='fresh', roof='tile', dorm=[], eave=18.6, bays=[round((i + .5) * 14.9 / 5, 2) for i in range(5)], floors=[[4.55, 'fr', 'e', 'bars'], [8.6, 're'], [12.2, 'sg'], [15.5, 'fr', 'c', 'bars']], ac=0, wash=[], shops=arches(5, 14.9, 'empty'))
LOOK = {      # photos in cache/photos (list.json: author, licence); the number is the photo's
    '96313081': LIFT,                                                                                    # 19: castle lift, pale blue tiles, five arches
    '96319707': dict(plaster='c9a878', tiles=[1, 'b98a4e'], joinery='white', wear=.6, age='patches'),      # 13, 24: ochre patterned tiles
    '96313080': dict(plaster='d9a58c', tiles=[5, 'a7b9bd'], joinery='wine', roof='tile', eave=25.12, floors=[[4.55, 'fr', 'c', 'bars'], [10.12, 'fr', 'e', 'bars'], [14.29, 're'], [17.4, 'fr', 'e', 'bars'], [21.58, 'sg']]),      # one house with w96313080_0 of parts/madalena round the corner: its look, eaves (28.16, laser roof 28.0 to 29.9) and rows of windows
    '96319709': dict(plaster='dfc27a', tiles=None, wear=.55),                                              # 24: yellow
    '96313011': dict(plaster='c7a27a', tiles=None, wear=.7, age='streaks'),                                # 13: ochre brown
    '96315906': dict(plaster='e6dfcc', tiles=None, head='cut', joinery='green', wear=.4, roof='tile'),                 # 04, 17, 22: long cream block with barred arches
    '96315902': dict(plaster='b99468', tiles=None, joinery='white', wear=.5),                              # 17: brown ochre
    '96315921': dict(plaster='ece2ae', tiles=None, wear=.3),                                               # 17: pale yellow
    '96315944': dict(plaster='dcc078', tiles=None, roof='mansard', wear=.6, age='patches'),                # 09: ochre corner of São Julião, dormers over a continuous balcony
    '96313075': dict(plaster='efe8c8', tiles=None, wear=.25, age='fresh')}                                 # 15: pale yellow department store
OPEN = dict(clothes=['ATOALHADOS', 'CORTINADOS', 'MODAS', 'TECIDOS', 'MALHAS', 'CAMISARIA', 'RETROSARIA'], souvenir=['UTILIDADES', 'PAPELARIA', 'ARTESANATO', 'BAZAR', 'VINHOS'], cafe=['CAFÉ', 'CERVEJARIA', 'PETISCOS'], cakes=['PASTELARIA', 'PADARIA'], gold=['OURIVESARIA', 'RELOJOARIA'], shutter=[None], empty=[None])
WEIGHT = dict(clothes=5, souvenir=4, cafe=3, gold=2, cakes=2.5, shutter=.8, empty=.25); last = []
CLOTH = ['c9bd9c', 'd9cfb4', '7a1f1c', '2c4a3a', '20304e', '4a1f1c']
used = []
GOODS = {'VINHOS': 'UTILIDADES', 'CORTINADOS': 'MODAS', 'ATOALHADOS': 'MALHAS'}      # the windows show books and plates or dressed dummies: no bottles, curtains or tablecloths
def trade(f):
    """Open shops, one over two to four neighbouring bays, half of them with awnings (photos 17, 24, 26, 28). Never the trade of the last two shops again; one bay of each shop has the open door, and now and then one is shut. The two dressed dummies of `display` only in one bay of a shop"""
    r = random.Random(zlib.crc32(('shop' + f['id']).encode())); out = []; left = 0
    for s in f['shops']:
        if s[3] == 'house': out.append(s); left = 0; continue
        if not left:
            left = n = r.randint(2, 4); door = r.randrange(n); kind = r.choices(*zip(*((k, w) for k, w in WEIGHT.items() if k not in last[-2:])))[0]; last.append(kind); name = r.choice([q for q in OPEN[kind] if q not in used[-3:]] or [None]); name and used.append(name); cloth = r.choice(CLOTH) if kind not in ('shutter', 'empty') and r.random() < .55 else None; deep = round(r.uniform(.9, 1.15), 2)
        here = kind if kind in ('shutter', 'empty') else 'shutter' if r.random() < .05 else kind + 'd' if left == n - door else 'display' if kind == 'clothes' and left == n - (door + 1) % n else kind
        q = [*s[:3], here]; q += [name, 'awning', deep, cloth] if cloth else [name, r.choice(['board', 'stone'])] if name else []; out.append(q); left -= 1; name = None if r.random() < .8 else name
    for q in out:      # after the draw, or every later shop changes: one word per shop, and one that fits what the windows show
        if len(q) > 4: q[4] = GOODS.get(q[4], q[4])
    for p, q in reversed(list(zip(out, out[1:]))):
        if len(p) > 4 and len(q) > 4 and q[4] and p[4] == q[4]: q[4:] = [None, *q[5:]] if q[5] == 'awning' else []
    return out
F = [f for f in baixa.pick(json.loads((R / 'docs/city/baixa-fronts.json').read_text()), WISH) if f['id'] not in NOT] + MORE
for f in F:
    if f['id'] == '97476149_NN': f['a'] = [166.59, -409.74]; f['span'] = (166.59, f['span'][1])      # cuts the corner off like 96319790 across the street, in one line with the next house; on the straight line behind it 14 m2 of the house stood open
F = baixa.rule(F)
by = {f['id']: f for f in F}
for f in F:
    n = len(f['z']); at = lambda i, f=f, n=n: [f['a'][k] + (f['b'][k] - f['a'][k]) * i / (n - 1) for k in (0, 1)]
    if f['id'] == '96315906_ME': f['z'], f['lift'] = [round(-6.46 + .18 * i / (n - 1), 2) for i in range(n)], 0      # Rua da Madalena's ground: from our corner to the foot of their w96315913_0
    elif f['id'] != '96315902_AN': old = max(f['z']); f['z'] = [round(lay.pave(*at(i)), 2) for i in range(n)]; f['lift'] = max(f['z']) - old      # the doors stand on our own floor
for house in {f['house'] for f in F}:      # one level line per house, moved with the floor of its front on our street
    g = [f for f in F if f['house'] == house]; d = next((f['lift'] for f in g if f['id'].endswith(('_FE', '_FW'))), 0)
    for f in g: f['base'] = round(f['base'] + d, 2)
by['96313080_FE']['corner'] = [False, True]      # goes on round the corner up the stairs of Santa Justa, in parts/madalena's list (w96313080_0): no side wall between the two
a, b = by['96313078_FE'], by['96313078_JS']; a['base'] = b['base'] = round(max(a['z']) + .2, 2); b['pipe'] = 1      # beside the stairs of Santa Justa: the ground climbs 3 m, no doors there, only what the steps leave free of the windows
for f in F:
    f.update({k: v for k, v in LOOK.get(str(f['house']), {}).items() if k not in ('floors', 'bays', 'shops') or f['id'].endswith(('_FE', '_FW'))})
    if f.get('tiles') is None: f.pop('tiles', None)
    if f['house'] not in (96315906, 96313081) and f['shops']: f['shops'] = trade(f)
    if f['id'] == '96313078_JS': f['shops'] = [[13.32, 1.7, 3.2, 'display'], [10.36, 1.7, 3.2, 'display'], [7.4, 1.5, 3.2, 'shutter'], [4.44, 1.5, 3.2, 'shutter']]      # beside the climbing steps: the feet of these windows stand in the steps
    if f['house'] == 96315906: f['shops'] = [[s[0], 1.9, 3.3, *(['cafe', *(['CERVEJARIA'] if i == 6 else [None]), 'awning', 1.05, 'd9cfb4'] if f['id'].endswith('_FE') and i in (6, 7, 8) else ['shutter'])] if s[3] != 'house' or i and f['shops'][i - 1][3] == 'house' else s for i, s in enumerate(f['shops'])]      # 04, 17, 22: openings with cut corners, dark behind iron bars (the bars: wires.py), three with cream awnings
for i in ('nicolau3_VS', '96319790_NT'): by[i]['corner'] = [(by[i].get('corner') or [False])[0], True]      # Rua dos Douradores' fronts go on round these corners; only right while its places stand in the walk
flat = json.loads(subprocess.run(['node', H / 'flat.mjs'], input=json.dumps([{k: v for k, v in f.items() if k in ('id', 'a', 'b', 'z', 'base', 'eave', 'bays', 'shops', 'corner', 'deep', 'floors')} for f in F]), capture_output=True, text=True, check=True).stdout)
for n, (i, k) in enumerate(flat):      # near corners there is no room behind the glass: two of three such bays are shut instead of showing the dummies once more
    if n % 3: q = next(f for f in F if f['id'] == i)['shops'][k]; q[3] = 'shutter'; del q[4:]
for s, new in zip(by['96313080_FE']['shops'], (['souvenir', 'UTILIDADES', 'board'], ['souvenird'], ['house'], ['gold', 'OURIVESARIA', 'board'], ['goldd'], ['shutter'])): s[3:] = new      # the last bay is shut: the shop of w96313080_0 round the corner (parts/madalena) reaches behind it
by['96315906_ME'].update(base=by['96315906_FE']['base'], eave=by['96315906_FE']['eave']); by['96315906_AN']['corner'] = [True, True]; by['96315906_ME']['corner'] = [True, False]
for i in ('nicolau1_FW', 'nicolau2_FW', 'nicolau3_VS'): by[i]['eave'] = round(19.89 - by[i]['base'], 2)      # one block under one roof (data/roofs.json): one level eave, that of nicolau0_FW; else the roof floats up to 1.6 m over the walls
if '--all' not in sys.argv:      # 96319790_NT stands in parts/nicolau_east since version 11, in full there with two places. Out only here, after every draw and check; its roof is ours, so parts/roofs/make.py still needs it (--all, see build.sh)
    assert (q := by['96319790_NS']['shops'][-1])[:2] == [16.13, 2.08], q; q[1] = 1.7623946924232838      # the width rows.js gives this shop while the front round the corner is in the list; wider, its room reaches behind the shutter there
    F = [f for f in F if f['id'] != '96319790_NT']
(H / 'data').mkdir(exist_ok=True); (H / 'data/houses.json').write_text('[\n' + ',\n'.join(json.dumps({k: v for k, v in f.items() if k not in ('house', 'st', 'side', 'k', 'span', 'ridge', 'name', 'lift') and v not in ([False, False], []) or k == 'shops'}, ensure_ascii=False) for f in F) + '\n]\n')
print(len(F), 'fronts,', round(sum(math.dist(f['a'], f['b']) for f in F)), 'm; tiled', sum('tiles' in f for f in F), '; without balconies', sum(not any(len(q) > 2 and q[2] for q in f['floors']) for f in F))
