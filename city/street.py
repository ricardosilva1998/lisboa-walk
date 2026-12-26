# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Writes the data file of one street: python3 city/street.py  ->  city/data/rua-augusta.json
Every house comes from the map (city/map.py) with the block's usual type; HAND adds what the photos show. A new street needs its axis, its sides and,
where photos show more than the usual type, lines in HAND. Fields are explained in city/NOTES.md."""
import json, random, sys, zlib, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import map as M
AXIS = [[36.7, -100.5], [29.0, -496.0]]; HALF = 6.6
SIDES = [[-174.0, -183.2, 'Rua de Santa Justa'], [-254.8, -263.8, 'Rua da Assunção'], [-335.0, -344.3, 'Rua da Vitória'], [-415.6, -424.8, 'Rua de São Nicolau'], [-496.2, -505.0, 'Rua da Conceição'], [-538.5, -547.3, 'Rua de São Julião'], [-580.8, -594.6, 'Rua do Comércio']]
ax = lambda y: AXIS[0][0] + (AXIS[1][0] - AXIS[0][0]) * (y - AXIS[0][1]) / (AXIS[1][1] - AXIS[0][1])
F1, F2, F3, F4 = 4.55, 9.1, 12.9, 16.15      # floor lines shared by the whole Baixa (docs/square/south.md): sills of floors 1 to 4
# colours by family, sampled by eye from photos 120, 223, 235, 275, 319, 320, 324, 330, 334: mostly white and cream, then yellow, some ochre, pink, grey-green, blue, tiles
FAMILY = dict(white=['f1f0eb', 'ecebe6', 'e9ecec', 'f2eee4'], cream=['e9dfc0', 'e6dcc6', 'e4d8bb', 'dfd8c8'], yellow=['f0dc98', 'ecd48c', 'eedca4'], ochre=['cdb283', 'd8bd8c'], pink=['e2c8bb', 'd9b3a4', 'e6d2c8'], green=['c9d0bd', 'bcc8ba', 'd3d8c6'], blue=['c9d3d8', 'bccbd2'], tiles=['dfe1dc', 'd8dcd2', 'e0ddd0'])
SHARE = dict(white=7, cream=5, yellow=5, ochre=2, pink=3, green=2, blue=2, tiles=3); PATTERN = ['2f4f86', '5c7f8c', '3f6d5a', '4a6a94', 'a0843a']
AGES = ['streaks', 'patches', 'damp', 'soot', 'fresh']
KINDS = ['souvenir', 'clothes', 'cafe', 'gold', 'cakes', 'clothes', 'souvenir']
NAMES = {'souvenir': ['ARTESANATO', 'LEMBRANÇAS', 'CORTIÇA'], 'clothes': ['CAMISARIA', 'MODAS', 'SAPATARIA'], 'cafe': ['RESTAURANTE', 'CERVEJARIA', 'CAFÉ'], 'gold': ['OURIVESARIA', 'JOALHARIA'], 'cakes': ['PASTELARIA', 'GELADOS']}

RIDGE = json.loads((M.OUT.parents[2] / 'docs/city/house-heights.json').read_text())      # laser scan: map id -> x, y, ground, middle, ridge
# real street level every 10 m from y -100 to -660: tools/height.py, median over the middle 6 m. The page uses the straight line through it (0.25 m off at most)
GROUND = [-.54, -.56, -.65, -.74, -.82, -.92, -1.01, -1.04, -1.17, -1.28, -1.36, -1.53, -1.66, -1.78, -1.94, -2.07, -2.14, -2.2, -2.34, -2.41, -2.6, -2.69, -2.82, -2.98, -3.09, -3.12, -3.22, -3.32, -3.44, -3.54, -3.67, -3.81, -3.95, -3.97, -4.1, -4.22, -4.35, -4.47, -4.59, -4.75, -4.88, -4.9, -5.08, -5.14, -5.42, -5.42, -5.55, -5.69, -5.74, -5.79, -5.88, -5.96, -6.12, -6.32, -6.29, -6.45, -6.35]
TYPES = [(3, 'tile', 18.5), (3, 'mansard', 20.3), (4, 'tile', 21.5), (4, 'mansard', 23.3), (5, 'tile', 24.7), (5, 'mansard', 26.4)]      # floors above the shops, roof, ridge they give
def usual(ridge, r):
    """The Baixa's usual front: French windows with balconies, two floors of eared windows, a low top floor, then the roof. The measured ridge picks the type."""
    n, roof, top = min(TYPES, key=lambda t: abs(t[2] - ridge)); e = max(-.3, min(.3, ridge - top + r.uniform(-.1, .1))); fl = [[F1, 'fr', r.choice(['e', 'e', 'c']), r.choice(['turned', 'turned', 'bars'])], [F2 + e, 're'], [F3 + e, r.choice(['lo', 'sg']) if n == 3 else 're']]
    if n > 3: fl.append([F4 + e, 'sg'] if n == 4 else [F4 + e, 'lo', r.choice(['', 'c']), 'bars'])
    if n > 4: fl.append([19.2 + e, 'sg'])
    return dict(floors=fl, eave=round([15.6, 18.6, 21.6][n - 3] + e, 2), roof=roof, dorm=roof == 'mansard' or r.random() < .4)

def up(n, roof, bal='', rail='', top='', shut='', eave=None):
    """n floors above the shops at the usual heights: balconies of the first, a long balcony under the eave (top), roller blinds (shut)"""
    fl = [[F1, 'fr', bal, rail], [F2, 're', '', '', shut], [F3, 'lo' if n == 3 else 're', '', '', shut], [F4, 'lo' if top else 'sg', top, 'bars', shut], [19.2, 'lo' if top else 'sg', top, 'bars', shut]][:n]
    if n > 4: fl[3] = [F4, 're', '', '', shut]
    return dict(floors=fl, eave=eave or [15.5, 18.65, 21.6][n - 3], roof=roof)
# ---- what the photos show, first block south of Rossio. Openings: [y of the middle, width, height, kind, sign, sign style, awning]
g = lambda *o: [list(x) for x in o]
raised = lambda name, y, z, k: [[name, y, z, 'flat', round(.09 + .02 * i, 2), k] for i in range(5)]      # letter blocks with a thickness: the same sheet five times
# x of W1a, W1b, W2: one flush wall, as on photo 223; the map has a step of .35 m between W1b and W2 that is not there (corner measured by parts/south)
HAND = {
 'W-102.2': dict(id='W1a', x=[29.66, 29.48], y1=-113.05, plaster='e2dac6', eave=15.6, roof='mansard', dorm=[0, 1, 2], bays=[-104.8, -108.0, -111.2], ground='smooth', floors=[[4.45, 'mz', '', ''], [9.1, 're'], [12.9, 'lo']], joinery='green', strings=[[7.94, 8.16]], wear=.35, age='streaks', signs=[['shop', -107.8, 7.55]],
    shops=g([-104.8, 2.35, 3.35, 'clothes'], [-108.0, 2.35, 3.35, 'clothesd'], [-111.2, 2.35, 3.35, 'clothes'])),
 'W-113.0': dict(id='W1b', x=[29.48, 29.28], y0=-113.05, y1=-124.7, plaster='e2dac6', eave=15.6, roof='mansard', dorm=[0, 1, 2], bays=[-115.2, -118.4, -121.6], floors=[[4.6, 'fr', 'e', 'turned'], [9.1, 're'], [12.9, 'lo']], joinery='green', rail='green', strings=[[7.94, 8.16]], wear=.4, pipe=1,
    shops=g([-115.2, 2.1, 3.3, 'souvenir', 'CASA DAS LEMBRANÇAS', 'stone'], [-118.4, 1.3, 3.3, 'house'], [-121.6, 2.1, 3.3, 'gold', 'OURIVESARIA', 'board'])),
 'W-124.7': dict(id='W2', x=[29.28, 29.6], no=283, plaster='ecd592', bays=[-126.5, -129.6, -132.7, -135.3], floors=[[4.55, 'fr', 'e', 'turned'], [9.05, 're'], [12.85, 'sg']], eave=15.45, roof='tile', dorm=[1, 2], joinery='green', wear=.6, age='patches', pipe=1,
    shops=g([-125.95, 1.35, 3.2, 'house'], [-128.4, 2.2, 3.2, 'cafed', 'CAFÉ', 'board', 1.1, '20304e'], [-131.3, 2.2, 3.2, 'clothes'], [-134.3, 2.2, 3.2, 'clothesd', ' ', 'stone', 0, '', 'londres'])),
 'W-136.8': dict(id='W3', no=271, ground='plaster', plaster='f0ece2', bays=[-138.35, -141.2, -144.1], floors=[[4.6, 'fr', 'c', 'turned'], [9.15, 're'], [12.9, 're', 'c', 'turned'], [16.2, 'sg']], eave=18.75, roof='tile', dorm=[], joinery='green', rail='green', flowers=[0], wear=.22, age='fresh', pipe=0, signs=[['nata', -141.2, 2.93, 'flat', -.13, .84], ['nata_seal', -141.73, .42, 'flat', -.183], ['nata_seal', -144.63, .42, 'flat', -.183], ['nata_hang', -142.65, 3.15, 'hang'], ['nata_ring', -142.65, 2.05, 'hang']],
    shops=g([-138.35, 1.45, 3.3, 'house'], [-141.2, 2.2, 3.3, 'cakesd'], [-144.1, 2.2, 3.3, 'cakes'])),
 'W-145.7': dict(id='W4', no=269, ground='smooth', plaster='dfcc9c', bays=[-147.3, -150.2, -153.2, -156.2, -159.2, -162.2, -165.2, -168.2, -171.4], floors=[[4.75, 're', '', '', 'shut'], [8.95, 're', '', '', 'shut'], [12.3, 're', '', '', 'shut'], [15.6, 'lo', '', '', 'shut']], eave=18.35, roof='tile', dorm=[1, 4, 7], joinery='white', wear=.85, age='damp', pipe=1, wash=[[2, 3], [3, 6]], canopy=[-152.9, -163.9, 3.9, 2.9],
    shops=g([-147.2, 1.9, 3.2, 'cafe', ' ', 'board', 1.2, '7a1f1c', 'shop'], [-150.2, 2.1, 3.2, 'souvenird', 'ARTESANATO', 'stone'], [-158.4, 10.6, 3.25, 'wfabric'], [-169.0, 6.6, 3.2, 'wpanels']), signs=[['tecidos', -155.8, 2.55, 'flat', -.225], ['sedas', -160.75, 2.54, 'flat', -.225], *raised('pimenta', -169.0, 3.79, 1.12), ['pimenta_poster', -173.12, 1.75, 'flat', .09]],
    flank=dict(pipe=1, shops=g([1.2, 1.3, 3.2, 'house'], [3.35, 1.6, 3.2, 'shutter', ' ', 'board', 0, '1f2b27'], [5.55, 1.6, 3.2, 'shutter', ' ', 'board', 0, '1f2b27'], [9.0, 4.2, 3.2, 'wpanels3']), signs=[*raised('pimenta', 9.0, 3.79, .88), ['pimenta_poster', 11.75, 1.75, 'flat', .09]])),      # 334; 206: the jeweller has the corner, closed, with a second front in Rua de Santa Justa
 'E-102.6': dict(id='E1', plaster='cfc2d2', stone='e2dccd', hotel=1, bays=[-105.07, -107.47, -112.4, -114.8, -119.73, -122.13], floors=[[4.62, 'arch', 'low', 'bars', '', [-106.27, [-113.6, 'tri'], -120.93]], [8.75, 'hb', 'w', 'bars'], [12.45, 'fr', 'w', 'bars', '', [-105.07, -107.47, [-113.6, 'tri'], -119.73, -122.13]]], eave=16.6, roof='attic', dorm=[0, 1, 4, 5], joinery='white', rail='iron', strings=[[8.05, 8.27]], wear=.2, ground='granite', head='straight',
    shops=g([-106.27, 4.9, 3.4, 'wcafe', ' ', 'awning', 1.35, '1c2740', 'bastardo'], [-113.6, 4.9, 3.4, 'wcafe', ' ', 'awning', 1.35, '1c2740', 'fishbar'], [-120.93, 4.9, 3.4, 'wcafe', ' ', 'awning', 1.35, '1c2740', 'bastardo'])), 'E-124.6': dict(id='E2', no=282, plaster='c0bac5', stone='e8e1cf', bays=[-126.9, -130.7, -134.5], floors=[[4.6, 'br'], [9.0, 'brw'], [12.7, 'bra'], [16.25, 'bra']], eave=19.2, roof='parapet', dorm=[], joinery='brown', wear=.3, age='soot', pipe=0, ornate=1, head='straight', signs=[['celeste_hang', -124.95, 3.3, 'hang']],
    shops=g([-127.75, 4.7, 3.3, 'wcafe', ' ', 'awning', 1.3, '1f2c4a', 'celeste'], [-133.6, 4.7, 3.3, 'wcafe', ' ', 'awning', 1.3, '1f2c4a', 'godfather'])), 'E-136.8': dict(id='E3', no=272, head='straight', plaster='c3d0d7', bays=[-138.3, -141.2, -144.1], floors=[[4.55, 'fr', 'e', 'turned'], [9.1, 're'], [12.9, 're']], eave=15.6, roof='tile', dorm=[0, 1, 2], joinery='green', wear=.5, age='streaks', pipe=1,
    shops=g([-138.4, 1.8, 3.2, 'cafed', ' ', 'board', 0, '', 'macario'], [-141.2, 2.1, 3.2, 'cafe'], [-144.1, 1.9, 3.2, 'cafe'])),
 'E-145.6': dict(id='E4', ground='plaster', head='straight', plaster='c5cab0', bays=[-147.3, -150.3, -153.3, -156.3], floors=[[4.55, 'fr', 'c', 'bars', 'shut'], [9.1, 're', '', '', 'shut'], [12.9, 'lo', '', '', 'shut']], eave=15.5, roof='tile', dorm=[1, 2], joinery='white', flowers=[0], wear=.75, age='patches', pipe=1, wash=[[2, 2]],
    shops=g([-147.3, 1.9, 3.2, 'souvenird', ' ', 'stone', 1.0, 'd9cfb4', 'ulisseia'], [-150.3, 1.9, 3.2, 'souvenir'], [-153.3, 1.9, 3.2, 'souvenird'], [-156.3, 1.9, 3.2, 'souvenir'])),
 'E-157.8': dict(id='E5', no=254, run=[-158.15, -172.35], plaster='f0ede4', bays=[-159.2, -162.2, -165.2, -168.2, -171.3], floors=[[4.55, 'fr', 'c', 'turned'], [9.1, 're'], [12.9, 're', 'e', 'turned'], [16.15, 'sg']], eave=18.7, roof='mansard', dorm=[0, 1, 2, 3, 4], joinery='green', wear=.35, age='streaks', pipe=0, quoin=1, head='straight', signs=[['vans', -170.95, 3.6, 'flat', .16, .95], ['vans_check', -173.05, 2.0, 'flat', -.34], ['rua_augusta', -173.55, 6.3, 'flat', .10]],      # 318: Vans has the corner
    shops=g([-159.1, 2.0, 3.3, 'cafed', ' ', 'board', 1.2, '96371f', 'chido'], [-162.2, 2.1, 3.3, 'cafe'], [-165.2, 1.4, 3.3, 'house'], [-168.1, 2.0, 3.3, 'display'], [-170.95, 1.9, 3.3, 'clothesd'], [-173.05, .9, 3.2, 'vitrine']),
    flank=dict(deep=13.15, bays=[2.4, 5.6, 8.8, 11.7], floors=[[4.9, 're'], [9.1, 're'], [12.9, 're'], [16.15, 'sg']], signs=[['vans', .95, 2.0, 'flat', -.34, .36], ['vans_check', 2.32, 2.05, 'flat', -.30, .8], ['rua_justa', .55, 6.3, 'flat', .10]], things=[['kiosk', 3.6, 4.1, 0, -1.5708], ['film', 3.572, 3.66, 1.31, -1], ['cabinet', 7.0, 4.0, 0, 1.5708], ['litter', .75, 8.75, 0, 3.1416]],      # 318, 206: what stands in the side street
        shops=g([.95, .9, 3.2, 'vitrine_lamp'], [2.75, 1.9, 3.2, 'display'], [4.95, 1.5, 3.2, 'display'], [7.0, 1.4, 3.2, 'house'], [9.3, 1.9, 3.2, 'cafe', '', 'stone', 1.1, 'd9cfb4'], [11.7, 1.7, 3.2, 'souvenir', '', 'stone', 1.1, 'd9cfb4']))),
 # block 2, first houses, from photo 235 (April 2022); bays counted there, the rest estimated from the width
 # Block 2 to the arch, 2026-12-22. Colours, windows, balconies and roofs from the photos named at each house; floors and eaves from photo and laser scan together; bays from the width.
 'E-183.3': dict(**up(3, 'mansard', 'c', 'bars'), plaster='f1e0a0', bays=[-184.5, -186.8, -189.1], dorm='all', joinery='white', wear=.6, age='patches', ground='', shops=g([-184.6, 1.7, 3.2, 'cafed', 'ADEGA', 'board'], [-187.7, 2.1, 3.2, 'cafe', '', 'stone', 1.2, '20304e'])),      # 235
 'E-190.3': dict(plaster='cdb486', bays=[-191.3, -193.3, -195.3], floors=[[4.55, 'fr', '', '', 'shut'], [9.0, 'fr', 'e', 'bars', 'shut'], [12.7, 'fr', 'e', 'bars', 'shut'], [16.2, 're', 'c', 'bars', 'shut']], joinery='white', wear=.8, age='soot', wash=[[1, 1]], ground='smooth'),      # 235, 253
 'E-196.3': dict(**up(3, 'tile', 'c', 'bars'), plaster='e6d8d2', dorm='all', joinery='white', wear=.4, age='streaks', flowers=[0]),      # 235, 253
 'E-207.8': dict(**up(5, 'tile', 'c', 'bars'), plaster='e8d3cb', joinery='green', wear=.45, age='damp', dorm=[]),      # 235
 'E-222.2': dict(**up(3, 'tile', 'e', 'turned'), plaster='f1f0eb'), 'E-238.9': dict(**up(5, 'mansard', 'c', 'bars', 'c'), plaster='e9e4d8', dorm='all'),
 'W-183.3': dict(no=249, plaster='f0efea', ground='plaster', head='cut', bays=[-184.9, -188.0, -191.1, -194.3], floors=[[4.55, 'fr', 'e', 'turned'], [9.1, 're'], [12.9, 're'], [16.15, 'sg']], roof='mansard', joinery='green', wear=.35, age='fresh', pipe=1, shops=g([-184.9, 2.1, 3.1, 'clothesd', ' ', 'stone', 0, '', 'verde'], [-188.0, 1.5, 3.2, 'house'], [-191.1, 2.1, 3.2, 'clothes'], [-194.2, 2.0, 3.2, 'souvenir'])),
 'W-195.9': dict(plaster='b7aa80', stone='ddd5b8', pilasters='d2c7a4', head='straight', joinery='white', roof='parapet', dorm=[], wear=.25, age='streaks', pipe=0, ground='smooth'),
 'W-213.1': dict(**up(4, 'mansard', 'c', 'bars', 'c'), plaster='ecebe6', joinery='green', dorm='all'),      # 235, 316
 'W-225.9': dict(**up(3, 'tile', 'c', 'bars'), plaster='aebcbd', tiles=[1, '2f4a5c'], joinery='green', ground='smooth', dorm=[1]),      # 316, 313
 'W-237.2': dict(**up(3, 'mansard', 'e', 'turned'), plaster='f1f0eb', joinery='green', ground='plaster', dorm=[1, 2], age='fresh', wear=.3),      # 315, 316
 'W-248.6': dict(**up(4, 'mansard', 'e', 'turned', 'c'), plaster='ede4c4', quoin=1, joinery='green', dorm='all'),      # 313, 321
 'W-263.6': dict(**up(4, 'mansard', 'c', 'bars', 'c', 'shut'), plaster='d3c8b4', tiles=[2, 'a8987e'], joinery='white', dorm='odd', wear=.8, age='soot', ground='', wash=[[2, 4]]),      # 313, 321
 'W-291.0': dict(**up(3, 'tile', 'e', 'bars'), plaster='e0b3a0', joinery='green', dorm=[], wear=.6, age='patches', ground='smooth'),      # 321, 331
 'W-310.8': dict(**up(3, 'tile', 'c', 'bars'), plaster='efece0', joinery='white', dorm=[], wear=.35, age='streaks', ground='plaster', quoin=1, real={1: 'shop', 4: 'shop'}),      # 332
 'E-263.9': dict(**up(4, 'mansard', 'c', 'bars', 'c', 'shut'), plaster='cfd3cd', tiles=[1, '5c7f8c'], joinery='white', dorm='all', quoin=1, wear=.55, age='damp', ground='smooth', head='straight'),      # 120
 'E-288.0': dict(**up(4, 'mansard', 'c', 'bars', 'c', 'shut'), plaster='ebe2cb', joinery='white', dorm='odd', wear=.5, age='streaks'),      # 120
 'E-316.7': dict(**up(4, 'mansard', 'e', 'turned', 'c'), plaster='efe5bd', joinery='green', dorm='all', flowers=[0], wear=.4),      # 239
 'E-328.2': dict(no=158, **up(3, 'tile', 'e', 'turned'), plaster='f0eada', joinery='green', dorm=[], quoin=1, wear=.85, age='patches', shops=g([-331.7, 4.6, 3.25, 'wempty', ' ', 'stone', 0, '', 'shop'])),      # 239
 'W-344.2': dict(**up(3, 'tile', 'c', 'turned'), plaster='f2f1ed', joinery='green', dorm=[], quoin=1, wear=.25, age='fresh', ground='smooth', real={1: 'salsa'}),      # 218, 325
 'W-360.2': dict(**up(3, 'tile', 'c', 'turned'), plaster='e8c583', joinery='white', dorm=[1, 3], flowers=[0], wear=.4, age='streaks', ground='plaster'),      # 217, 275
 'W-374.3': dict(**up(3, 'mansard', 'e', 'turned'), plaster='e6d5a0', joinery='white', dorm=[1], wear=.8, age='soot', shops=g([-378.65, 7.4, 3.3, 'wempty', ' ', 'board', 0, '16171a', 'guimaraes'])),      # 312
 'W-383.0': dict(**up(4, 'tile', 'e', 'turned', 'c'), plaster='ecd592', joinery='green', dorm=[], wear=.55, age='patches', ground='plaster'),      # 312, 320
 'W-391.6': dict(**up(4, 'mansard', 'c', 'turned', 'c'), plaster='c4dcdc', tiles=[3, '5fa3ad'], joinery='white', rail='green', dorm='all', wear=.4, ground=''),      # 320, 217
 'W-400.5': dict(**up(4, 'tile', 'c', 'turned', 'c'), plaster='f1efe8', joinery='green', rail='green', dorm=[], wear=.25, age='fresh', ground='smooth', pipe=0, party=False, signs=[['mystory', -407.6, 11.95]]),      # 311, 320
 'W-408.7': dict(**up(4, 'tile', 'c', 'turned', 'c'), plaster='f1efe8', joinery='green', rail='green', dorm=[], wear=.25, age='streaks', ground='smooth', pipe=0, party=False),
 'E-344.4': dict(arcade=6.7, band=7.2, plaster='ecc979', stone='e6e0d2', joinery='white', bays=[-346.2, -349.5, -352.8, -356.1, -359.4, -362.7, -366.0, -368.6], floors=[[7.75, 'fr', 'c', 'bars'], [11.9, 're'], [15.2, 're', 'c', 'bars', 'shut']], eave=18.6, roof='mansard', dorm='odd', quoin=1, wear=.4, age='streaks', ground='', head='straight', pipe=1,
    shops=g([-346.2, 2.3, 6.7, 'arcade', ' ', 'stone', 0, '', 'shop'], [-349.5, 2.3, 6.7, 'arcade', ' ', 'stone', 0, '', 'shop'], [-352.8, 2.3, 6.7, 'arccafe', 'CERVEJARIA', 'awning', 1.2, '20304e'], [-356.1, 2.3, 6.7, 'arcade', ' ', 'stone', 0, '', 'shop'], [-359.4, 2.3, 6.7, 'arccafe', ' ', 'stone', 0, '', 'paul'], [-362.7, 2.3, 6.7, 'arcade'], [-366.0, 2.3, 6.7, 'arcshow'], [-368.6, 1.3, 3.3, 'house'])),      # 218, 275, 325
 'E-369.9': dict(**up(5, 'tile', 'c', 'bars', 'c'), plaster='c6cfd4', tiles=[1, '4a6a94'], joinery='green', dorm=[], wear=.5, ground=''),      # 275, 217
 'E-381.4': dict(**up(4, 'mansard', 'c', 'turned', 'c'), plaster='ece6d4', joinery='green', rail='green', dorm='all', wear=.35, age='streaks'),      # 312, 217
 'E-395.9': dict(**up(4, 'mansard', 'c', 'turned', 'c'), plaster='ede3c6', joinery='green', rail='green', dorm='all', quoin=1, wear=.4, age='damp'),      # 320, 217
 'W-424.7': dict(**up(4, 'mansard', '', '', 'c'), plaster='eee8d6', joinery='green', dorm='all', quoin=1, wear=.35, age='streaks', ground='smooth'),      # 311, 330
 'W-443.6': dict(**up(3, 'tile', 'e', 'turned'), plaster='e9dcae', joinery='green', dorm='odd', wear=.45, age='streaks', ground='plaster', real={0: 'shop', 1: 'shop', 3: 'shop'}),      # 309, 329
 'W-463.3': dict(**up(3, 'tile', 'e', 'turned'), plaster='e9dcae', joinery='green', dorm='odd', wear=.55, age='damp', ground='plaster'),      # 319, 329
 'W-480.5': dict(**up(4, 'tile', 'e', 'turned', 'c'), plaster='ebe0be', joinery='green', dorm=[], quoin=1, wear=.4, age='streaks', ground='smooth', real={0: 'pullbear', 1: 'pullbear', 2: 'pullbear'}),      # 324
 'E-424.9': dict(**up(4, 'mansard', 'c', 'turned', 'c'), plaster='d3ddd6', tiles=[2, '3f7a68'], joinery='green', rail='green', dorm='all', quoin=1, flowers=[0, 3], wear=.4, ground=''),      # 320, 312, 222
 'E-431.8': dict(floors=[[4.55, 'fr', 'c', 'turned'], [9.1, 're']], eave=12.9, roof='parapet', dorm=[], plaster='efe7d2', joinery='green', wear=.5),      # 222; the scan shows a flat roof at 14.4
 'E-443.9': dict(**up(4, 'tile', 'e', 'turned'), plaster='e8c078', joinery='green', dorm='all', wear=.3, age='streaks', ground='smooth', real={0: 'shop'}),      # 222, 319
 'E-461.2': dict(**up(4, 'tile', 'e', 'turned'), plaster='e8c078', joinery='green', dorm='all', wear=.35, age='fresh', ground='smooth'),      # 324, 222
 'E-476.0': dict(**up(4, 'tile', 'e', 'turned'), plaster='e8c078', joinery='green', dorm='all', wear=.3, age='streaks', ground='smooth'), 'E-484.0': dict(**up(4, 'tile', 'e', 'turned'), plaster='e8c078', joinery='green', dorm='all', quoin=1, wear=.4, age='damp', ground='smooth'),      # 222
 'W-505.2': dict(**up(4, 'attic', 'c', 'bars', 'c'), plaster='ebe5d6', joinery='green', dorm='all', quoin=1, wear=.4, age='streaks', ground='smooth'),      # 324
 'W-518.3': dict(**up(3, 'tile', 'c', 'bars'), plaster='e9e6da', joinery='white', dorm='odd', wear=.4),      # 324
 'E-505.3': dict(**up(3, 'tile', 'e', 'bars'), plaster='eee6cf', dorm='odd'), 'E-517.9': dict(**up(3, 'tile', 'e', 'turned'), plaster='e4cf97'), 'E-531.7': dict(**up(4, 'mansard', 'c', 'bars', 'c'), plaster='edeae0', dorm='all', quoin=1),      # scan; colours from the far end of 324 and 341
 'W-547.3': dict(**up(4, 'mansard', 'c', 'bars', 'c'), plaster='f4f3ee', joinery='green', dorm='all', quoin=1, wear=.15, age='fresh', ground='smooth', pipe=0),      # 341, 050: hotel, freshly restored
 'E-547.5': dict(**up(3, 'mansard', eave=16.2), plaster='d9d3c6', joinery='green', dorm='all', quoin=1, wear=.4, age='streaks', ground='smooth', pipe=0, head='straight'),      # 341, 050: MUDE, stone front
 'W-594.6': dict(**up(3, 'parapet', 'e', 'turned'), plaster='f0ead8', joinery='green', dorm=[], quoin=1, wear=.35, ground='smooth', head='cut'), 'E-594.7': dict(**up(3, 'parapet', 'e', 'turned'), plaster='f0e6c2', joinery='green', dorm=[], quoin=1, wear=.35, ground='smooth', head='cut'),      # 323
 'W-606.7': dict(**up(3, 'parapet', 'e', 'turned'), plaster='dfa63a', joinery='green', dorm=[], wear=.3, ground='smooth', head='cut'), 'E-607.8': dict(**up(3, 'parapet', 'e', 'turned'), plaster='dfa63a', joinery='green', dorm=[], wear=.3, ground='smooth', head='cut'),      # 323: yellow, the wings of Praça do Comércio
}
def houses():
    d = json.loads(M.OUT.read_text())['elements']; N = {e['id']: M.xy(e['lat'], e['lon']) for e in d if e['type'] == 'node'}; out = [('W', -102.2, -113.05, 18.5, [29.75, 29.6]), ('W', -113.05, -124.7, 18.5, [29.6, 29.45])]
    for e in d:
        t = e.get('tags', {})
        if e['type'] != 'way' or 'building' not in t: continue
        for s, k in ((-1, 'W'), (1, 'E')):
            f = sorted({N[n] for n in e['nodes'] if n in N and abs((N[n][0] - ax(N[n][1])) * s - HALF) < .8 and -540 < N[n][1] < -100}, key=lambda p: -p[1])
            if len(f) > 1 and f[0][1] - f[-1][1] > 3 and not (k == 'W' and f[0][1] > -124): out.append((k, f[0][1], f[-1][1], (lambda h: h[4] - h[2])(RIDGE.get(f"w{e['id']}", [0, 0, 0, 0, 18.5])), [f[0][0], f[-1][0]]))
    for k, y0, y1, x0, x1 in (('W', -547.3, -580.7, 21.0, 20.2), ('E', -547.5, -580.9, 34.1, 33.5), ('W', -594.6, -606.7, 17.5, 17.0), ('W', -606.7, -626.3, 17.0, 16.2), ('E', -594.7, -607.8, 36.5, 36.5), ('E', -607.8, -626.5, 36.5, 36.5)): out.append((k, y0, y1, 20.3, [x0, x1]))      # relations on the map, and the wings of Praça do Comércio, where the street is 19.5 m wide
    return sorted(out, key=lambda h: (-h[1], h[0]))
def dress(found, hand, number):
    """The houses [side, north end, south end, ridge above the street, [x at both ends]] get their looks: the usual ones by rule, then what `hand` says. number(y): house number at a place along the street"""
    H = []
    for k, y0, y1, lv, x in found:
        r = random.Random(zlib.crc32(f'{k}{y0}'.encode())); h = dict(id=f'{k}{-y0:.0f}', side=k, y=[y0, y1], x=x, joinery=r.choice(['green', 'green', 'green', 'wine', 'white']), ground=r.choice(['', '', 'plaster', 'plaster', 'smooth', 'granite']), head=r.choice(['cut', 'cut', 'straight']), wear=round(r.uniform(.25, .85), 2), pipe=1, **usual(lv, r))
        n = max(1, round((y0 - y1) / 3.05)); p = (y0 - y1) / n; h['bays'] = [round(y0 - (i + .5) * p, 2) for i in range(n)]; h['dorm'] = [i for i in range(n) if i % 2 == n % 2 or n < 4] if h['dorm'] else []; kind = r.choice(KINDS); h['shops'] = []
        for i, b in enumerate(h['bays']):
            if i % 3 == 0: kind = r.choice([q for q in KINDS if q != kind])
            h['shops'].append([b, 1.35, 3.2, 'house'] if i == n - 1 and n > 2 else [b, round(min(2.2, p - .8), 2), 3.2, kind + ('d' if i % 3 == 1 or n < 3 else '')] + ([r.choice(NAMES[kind]), r.choice(['stone', 'board'])] if i % 3 == (1 if n > 1 else 0) else []))
        cloth = r.choice(['20304e', 'd9cfb4', '7a1f1c', '2c4a3a', '8a8478'])
        for q in h['shops']:      # some shops have their awning out
            if q[3] != 'house' and r.random() < .3: q += [''] * (6 - len(q)) + [round(r.uniform(.9, 1.3), 2), cloth]
        o = hand.pop(f'{k}{y0:.1f}', {}) or hand.pop(f'{k}{y0 + .05:.1f}', {}); h.update({a: b for a, b in o.items() if a not in ('y0', 'y1', 'real')}); H.append(h); n = len(h['bays'])
        if type(h['dorm']) is str: h['dorm'] = list(range(0, n, {'all': 1, 'odd': 2}[h['dorm']]))
        for i, name in o.get('real', {}).items(): q = h['shops'][i]; h['shops'][i] = q[:3] + [{'paul': 'cafe', 'shop': 'empty'}.get(name, 'clothes'), ' ', 'stone', 0, '', name]
    for h in H:      # colour and kind of wear: never the same as a neighbour's or a house's opposite
        r = random.Random(zlib.crc32((h['id'] + 'colour').encode())); near = [q for q in H if q is not h and (q['y'][0] >= h['y'][1] - .6 and q['y'][1] <= h['y'][0] + .6)]; fam = lambda q: q.get('family'); left = {k: v for k, v in SHARE.items() if k not in map(fam, near)}
        if 'plaster' not in h: h['family'] = r.choices(list(left), list(left.values()))[0]; h['plaster'] = r.choice(FAMILY[h['family']]); h.update({'tiles': [r.choice([1, 2, 3]), r.choice(PATTERN)], 'ground': r.choice(['', 'smooth'])} if h['family'] == 'tiles' else {})
        h.setdefault('age', r.choice([a for a in AGES if a not in [q.get('age') for q in near]] or AGES))
        if 'family' in h:      # only houses without a photo: washing on a line, folding shutters
            if r.random() < .35: h['wash'] = [[r.randrange(1, len(h['floors'])), r.randrange(len(h['bays']))]]
            if r.random() < .22: h['leaves'] = list(range(1, len(h['floors'])))
    for h in H: h.pop('family', None)
    assert not hand, f'no house on the map for {list(hand)}'
    known = {h['id'] for h in H if 'no' in h}
    for h in H: h.setdefault('no', max(1, round(number(h['y'][0]) / 2) * 2 - (h['side'] == 'W')))      # odd west, even east, falling to the arch: nos. 283, 254, 249 and 158 are known, the others in proportion
    for side in 'EW':      # the known ones do not lie quite on that line: a house in proportion that comes out of order takes the middle between its neighbours
        row = sorted((h for h in H if h['side'] == side), key=lambda h: -h['y'][0])
        for p, h, q in zip(row, row[1:], row[2:]):
            if h['id'] not in known and not p['no'] > h['no'] > q['no']: h['no'] = round((p['no'] + q['no']) / 4) * 2 - (side == 'W')
    for h in H:      # openings must fit between the house's ends and not overlap, or walls come out with holes in the wrong place
        s = sorted([[-q[0] - q[1] / 2, -q[0] + q[1] / 2] for q in h['shops']]); assert s[0][0] > -h['y'][0] + .1 and s[-1][1] < -h['y'][1] - .1 and all(a[1] + .25 < b[0] for a, b in zip(s, s[1:])), (h['id'], s, h['y'])
    return H
def ledges(H):
    """What carries the long balconies: a moulded (1) or a plain (2) stone ledge, no big brackets (photos 312, 320, 332). Only here, so that places that borrow dress() keep their own."""
    for h in H: h.setdefault('ledge', 1 + zlib.crc32((h['id'] + 'ledge').encode()) % 2)
    return H
def flank(h, q):
    """The front round the southern corner as a photo shows it, instead of the one build.js makes up. Places are metres from its left end, seen from the side street. deep: length, as in rua-da-prata.json "augusta" where the street behind is built."""
    W = h['side'] == 'W'; x, y = h['x'][1], h['y'][1]; deep = q.pop('deep', 0); l = deep or 12.6; e = -1 if W else 1; near, far = [x, y], [round(x + e * l, 2), round(y - (.0187 * e * l if deep else 0), 2)]; n = round(l / 3.2)
    h.update(church=1, corner=[True, None] if W else [None, True])      # church: build.js leaves the side front out
    s = [[a - w / 2, a + w / 2] for a, w, *_ in q['shops']]; assert s[0][0] > .1 and s[-1][1] < l - .1 and all(a[1] + .25 < b[0] for a, b in zip(s, s[1:])), (h['id'], s)
    return {**{k: v for k, v in h.items() if k not in ('canopy', 'flowers', 'wash', 'church', 'run')}, 'id': h['id'] + 's', 'a': far if W else near, 'b': near if W else far, 'bays': [round((i + .5) * l / n, 2) for i in range(n)], 'dorm': [], 'roof': 'tile', 'pipe': 0, 'corner': [None, True] if W else [True, None], **q}
def piers(lamps, H):
    """a lamp hangs on the wall between two window columns, never in front of a window"""
    out = []
    for side, y in lamps:
        h = min((h for h in H if h['side'] == side), key=lambda h: max(h['y'][1] - y, y - h['y'][0])); b = h['bays']; out.append([side, round(min([(p + q) / 2 for p, q in zip(b, b[1:])] or [h['y'][0] - .5], key=lambda v: abs(v - y)), 2)])
    return out
# The pavement before the side fronts, 9 heights from the left end to the right, measured in the walk (26 December 2026, city.town.under .35 m before the wall). Level fronts are left out. Measure again when the ground there changes
CLIMB = {"E1n": [-0.012, 0.028, 0.067, 0.1, 0.119, 0.113, 0.115, 0.115, 0.115], "E595n": [0.218, 0.152, 0.083, 0.019, 0, 0, 0, 0, 0], "W595n": [0, 0, 0, 0, 0, 0.021, 0.073, 0.125, 0.166]}
def main():
    H = ledges(dress(houses(), HAND, lambda y: 283 + .58 * (y + 124.7)))
    lanes = [flank(h, h.pop('flank')) for h in H if 'flank' in h]; lamps = [[('W', 'E')[i % 2], round(-109.9 - 12.9 * i, 1)] for i in range(39)]; lamps = piers([l for l in lamps if not any(b - 1 < l[1] < a + 1 for a, b, _ in SIDES)], H)
    slope = .0119      # metres down per metre south. The straight line through GROUND gives .0111; .0119 meets the floor of Praça do Comércio at the big arch
    D = dict(name='Rua Augusta', source='OpenStreetMap contributors, ODbL; heights: Direção-Geral do Território, CC BY 4.0; photos listed in docs/city/rua-augusta.md', ground=dict(from_y=-100, step=-10, z=GROUND), slope=slope, axis=AXIS, half=HALF, sides=SIDES, houses=H, lanes=lanes, lamps=lamps, laid=['271', -138.35], terraces=[[-105.5, -135.5, 'navy'], [-139.5, -150.0, 'pale'], [-155.5, -166.5, 'pale'], [-189.0, -212.0, 'navy'], [-268.0, -286.0, 'navy'], [-348.0, -362.0, 'pale'], [-397.0, -412.0, 'navy'], [-433.0, -447.0, 'pale'], [-509.0, -528.0, 'pale']], bands=[-103.4, -138.0, -172.3] + [round(v, 1) for (a, b, _), (end, _, _) in zip(SIDES, SIDES[1:] + [[-624, 0, '']]) for v in (b - 1.8, b - 36.0, b - 70.0) if v > end + 1.5], arch=[26.3, -634.0], climb=CLIMB)
    p = pathlib.Path(__file__).parent / 'data/rua-augusta.json'; p.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('{"id"', '\n{"id"')); print(p, len(H), 'houses', round(p.stat().st_size / 1e3, 1), 'kB')
if __name__ == '__main__': main()
