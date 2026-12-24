# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The houses round the square, read off the photos (numbers in NOTES.md) and the laser -> houses.json, in the form city/build.js front() takes.
python3 parts/figueira/houses.py
a, b: ends of the front, left and right as seen from the street. y in metres from a. Heights above the ground at the house; base: that ground (laser), a house is lifted to it.
Fields beyond city/NOTES.md (patch/city.patch): band = top of the ground floor, crown = stone balustrade on the cornice, tops = [bay] raised attic windows, tiles 4 to 8; clean, blush, line: see dress.js."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; FLOOR = json.loads((HERE / 'data/heights.json').read_text())['floor']
from seam import meet
def ground(x, y): return meet(x, y, laser(x, y))      # as built: raised at Rua da Prata
def laser(x, y):      # laser floor, 2 m grid; the median of the neighbours that have a value (cars and masts are holes)
    i, j = round((x - FLOOR['x0']) / 2), round((y - FLOOR['y0']) / 2); v = sorted(FLOOR['z'][(j + b) * FLOOR['nx'] + i + a] for a in range(-2, 3) for b in range(-2, 3) if FLOOR['z'][(j + b) * FLOOR['nx'] + i + a] is not None); return v[len(v) // 2]
even = lambda n, L, first=None: [round((first or L / n / 2) + i * ((L - 2 * (first or L / n / 2)) / (n - 1)), 2) for i in range(n)]
H = []
def house(id, a, b, bays, floors, eave, roof, shops, **k):
    L = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5; ys = even(bays, L) if isinstance(bays, int) else bays; assert ys[-1] < L - .6, id
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); out = lambda y: (a[0] + u[0] * y + 2.2 * u[1], a[1] + u[1] * y - 2.2 * u[0])      # 2.2 m in front of the wall
    zs = [ground(*out(y)) for y in (1, L / 2, L - 1)]
    # shops: one letter per bay or [bay or metres, width, height, kind, ...]
    S = [[ys[i], *KIND[c]] for i, c in enumerate(shops) if c != '.'] if isinstance(shops, str) else shops
    H.append(dict(dict(id=id, a=a, b=b, bays=ys, floors=floors, eave=eave, roof=roof, shops=S, z=[round(float(ground(*out(min(L - .5, max(.5, L * i / n_))))), 2) for n_ in [max(1, round(L / 5))] for i in range(n_ + 1)], base=round(max(zs), 2), foot=round(max(zs) - min(zs), 2), dorm=[], wear=.3, age='streaks', ground='', head='cut', joinery='green', rail='iron', pipe=0, no=len(H) + 1, n=len(H), plaster='d8cfb8'), **k)); return ys
W, T = 1.9, 2.7      # usual shop opening
KIND = dict(d=[W, T, 'display'], c=[W, T, 'cafe'], C=[W, T, 'cafed'], k=[W, T, 'cakes'], K=[W, T, 'cakesd'], s=[W, T, 'souvenir'], S=[W, T, 'souvenird'], m=[W, T, 'clothes'], M=[W, T, 'clothesd'], g=[W, T, 'gold'], e=[W, T, 'empty'], x=[W, T, 'shutter'], h=[1.35, T, 'house'],
            z=[1.95, 3.3, 'display'], Z=[1.95, 3.3, 'clothes'], y=[1.9, 3.5, 'display'], Y=[1.9, 3.5, 'clothes'], **{str(i): [1.95, 3.3, k] for i, k in enumerate(('cafe', 'cakes', 'souvenir', 'gold', 'empty'), 1)}, t=[1.9, 3.5, 'cafe'])      # over 3 m no open doors (kinds ending in d): their room is lower and the sky shows above it
WORDS_ = dict(cafe=['CAFÉ', 'PASTELARIA', 'CERVEJARIA'], cakes=['CONFEITARIA', 'PÃO QUENTE', 'DOCES'], souvenir=['ARTESANATO', 'LEMBRANÇAS', 'POSTAIS'], clothes=['MODA', 'SAPATARIA', 'MALHAS'], gold=['OURIVESARIA', 'RELOJOARIA', 'PRATAS'], display=['BAZAR', 'ÓPTICA', 'CHAPELARIA'], empty=[None] * 3, shutter=[None] * 3)      # for the boards
aw = lambda s, out, cloth, sign=None: [*s, sign, 'awning', out, cloth]
def floors4(f1, f2, f3, f4, bal1=None, style='lace', extra=None, kind1='fr', kind3='sg', top='lace'):      # the square's usual front: French windows, tall windows, arched windows, long balcony
    return [[f1, kind1, bal1, style, extra], [f2, 're', None, None, extra], [f3, kind3, None, None, extra], [f4, 're', 'c', top, extra]]
LOW = dict(band=3.05)

# ---------- north row, west to east (photos 20, 61, 62, 92, 93)
A = [2.0, 4.95, 7.85, 10.6]
house('NA', (77.8, 1.9), (90.2, 1.2), A, [[4.2, 're', None, None, None, [A[0], [A[1], 'fr'], *A[2:]]], [8.05, 're'], [11.75, 'sg'], [14.4, 're', 'c', 'lace']], 17.2, 'parapet', 'mhds', band=3.05, crown=1, plaster='e4e6e6', tiles=[5, '2f479c'], strings=[[7.55, 7.75]], corner=[True, False], signs=None, stone='d6cfbf')
B = [1.55, 4.5, 7.45, 10.4, 13.35, 16.3, 19.4]
house('NB', (90.2, 1.2), (111.2, .1), B, [[4.2, 're', None, None, None, [[B[0], 'fr'], B[1], B[2], [B[3], 'fr'], B[4], B[5], [B[6], 'fr']]], [8.05, 're'], [11.75, 'sg'], [14.4, 're', 'c', 'lace']], 17.2, 'parapet', [aw([v, W, T, k], 1.2, c) for v, k, c in zip(B, ('cafe', 'cafed', 'cakes', 'house', 'souvenir', 'gold', 'souvenird'), ('d9cfb4',) * 3 + ('161d33',) * 4)], crown=1, plaster='fff3cc', wear=.05, age='fresh', clean=.5, **LOW)
C = [1.3, 4.25, 7.2, 10.1, 12.95, 15.75, 18.5]
house('NC', (111.2, .1), (131, -1), C, [[4.2, 're', None, None, None, [C[0], C[1], [C[2], 'fr'], C[3], C[4], [C[5], 'fr'], C[6]]], [8.05, 're'], [11.75, 'sg', None, None, 'shut'], [14.4, 're', 'c', 'lace']], 17.05, 'parapet', [[C[0], W, T, 'empty'], [C[1], W, T, 'display'], [C[2], 1.35, T, 'house'], *[aw([v, W, T, k], 1.1, '500f16') for v, k in zip(C[3:], ('souvenir', 'clothesd', 'clothes', 'clothes'))]], crown=1, plaster='f1e6d2', wear=.25, age='streaks', clean=.2, pipe=1, **LOW)
D = [1.34, 4.14, 7.0, 9.83, 12.7, 15.55, 18.38]      # photo 62 laid flat, see front.py
house('ND', (131, -1), (150.6, -2), D, [[4.2, 're', None, None, None, [D[0], [D[1], 'fr'], D[2], D[3], [D[4], 'fr'], D[5], D[6]]], [8.1, 're'], [11.9, 'sg'], [14.5, 're', 'c', 'lace']], 17.3, 'attic', [aw([D[0], W, T, 'cafe'], .9, '161d33'), aw([D[1], W, T, 'cafed'], .9, '161d33'), aw([D[2], W, T, 'cakes'], .9, '161d33'), aw([D[3], W, T, 'souvenird'], .8, 'cfc3a6'), aw([D[4], 2.2, T, 'shutter'], .5, 'cfc3a6'), [D[5], W, T, 'display'], [D[6], W, T, 'display']], plaster='cdccc2', tiles=[7, '6f8f8c'], dorm=list(range(7)), attic_rail=1, pipe=2, wear=.25, **LOW)
E_ = [1.4, 4.45, 7.5, 10.6, 13.7, 16.8, 19.9, 22.9]
house('NE', (150.6, -2), (175, -3.3), E_, [[4.2, 'br', None, None, None, [[E_[0], 'br'], [E_[1], 'brw'], [E_[2], 'brw'], [E_[3], 'br'], [E_[4], 'brw'], [E_[5], 'brw'], [E_[6], 'br'], [E_[7], 'brw']]], [8.05, 're'], [11.75, 'sg'], [14.4, 'brw', 'c', 'lace']], 17.2, 'tile', [aw([E_[0], W, T, 'souvenird'], 1.0, 'cfc3a6'), aw([E_[1], W, T, 'clothes'], 1.0, '500f16'), aw([E_[2], W, T, 'clothesd'], 1.0, '500f16'), [E_[3], 1.35, T, 'house'], aw([E_[4], W, T, 'cafed'], 1.0, '161d33'), aw([E_[5], W, T, 'cafe'], 1.0, '161d33'), [E_[6], W, T, 'gold'], [E_[7], 1.6, T, 'display']], plaster='fff3da', joinery='white', corner=[False, True], wear=.06, age='fresh', clean=.45, **LOW)

# ---------- east row, north to south (photos 226 of 2017, 89 of 2022). The first two stood behind sheets in 2022: shown finished, after 2017
house('E1', (185.1, -12), (185.1, -27.7), 5, floors4(3.4, 8.0, 11.7, 14.45, 'e'), 17.2, 'tile', 'cShgd', plaster='cfc8b0', corner=[True, False], pipe=1, wear=.2, **LOW)
G = even(10, 33.7)
house('E2', (185.1, -27.7), (185.1, -61.4), G, floors4(3.4, 8.0, 11.7, 14.45, 'e'), 17.2, 'tile', [aw([v, W, T, k], 1.2, c) if c else [v, 1.35 if k == 'house' else W, T, k] for v, k, c in zip(G, ('clothes', 'clothesd', 'cafe', 'house', 'souvenird', 'clothes', 'clothesd', 'clothes', 'empty', 'shutter'), ('cfc3a6', 'cfc3a6', 'cfc3a6', None, 'cfc3a6', '7f5a48', '7f5a48', '7f5a48', None, None))], plaster='c9c2a8', wear=.45, age='patches', party=True, **LOW)
house('E3', (185.1, -61.4), (185.1, -81.3), 6, floors4(3.4, 8.0, 11.7, 14.45, 'e', kind3='sg'), 17.2, 'tile', [aw([v, W, T, k], 1.2, c) if c else [v, W, T, k] for v, k, c in zip(even(6, 19.9), ('display', 'gold', 'clothes', 'cakesd', 'clothesd', 'souvenir'), (None, None, 'd9cfb4', 'd8d8d4', None, 'cfc3a6'))], plaster='dccfa4', wear=.4, age='damp', tops=[1, 4], pipe=1, **LOW)
house('E4', (185.1, -81.3), (185.1, -91.3), 3, floors4(3.4, 8.0, 11.7, 14.45, 'e'), 17.2, 'tile', [aw([v, W, T, k], 1.2, 'cfc3a6') for v, k in zip(even(3, 10), ('souvenird', 'cafe', 'display'))], plaster='dccfa4', wear=.4, age='streaks', tops=[0], corner=[False, True], **LOW)
house('E0', (185.9, 17.9), (185.1, -4.4), 7, floors4(3.4, 8.0, 11.7, 14.45, 'e'), 17.2, 'tile', 'chsgdkd', plaster='8fa9c4', wear=.15, age='fresh', dorm=[1, 3, 5], corner=[False, True], **LOW)
house('E5', (185.2, -104.8), (185.1, -118.8), 4, [[4.55, 'fr', 'c', 'bars'], [8.6, 're'], [12.2, 'sg']], 14.9, 'tile', 'yYyy', plaster='d9cbb2', dorm=[1, 2], corner=[True, False], wear=.15, age='fresh')

# ---------- south row, east to west (photos 88, 38, 106, 37, 242, 91)
house('S1', (174.7, -104.7), (161.6, -104.5), 5, [[4.6, 'fr', 'e', 'turned'], [8.5, 're'], [11.8, 'lo'], [14.4, 'lo']], 16.9, 'attic', [aw([v, 1.9, 3.5, k], .9, '141b30') for v, k in zip(even(5, 13.1), ('display', 'clothes', 'clothes', 'display', 'clothes'))], plaster='e6e8ea', tiles=[4, '3f5f9a'], joinery='white', rail='brown', dorm=[0, 1, 2, 3, 4], corner=[True, False], wear=.08, age='fresh', party=False)
house('S2', (161.6, -104.5), (148.5, -104.2), 4, [[4.6, 'fr', 'e', 'turned'], [8.5, 're'], [11.8, 'lo'], [14.4, 'lo']], 16.9, 'attic', [aw([v, 1.9, 3.5, k], .9, '141b30') for v, k in zip(even(4, 13.1), ('house', 'cafe', 'cafe', 'display'))], plaster='e6e8ea', tiles=[4, '3f5f9a'], joinery='white', rail='brown', dorm=[0, 1, 2, 3], corner=[False, True], wear=.08, age='fresh', party=False)
house('S3', (142.5, -104.1), (128.4, -103.9), [2.3, 5.5, 8.7, 11.8], [[4.55, 'fr', 'e', 'lace'], [9.2, 're'], [12.9, 'sg'], [15.6, 're', 'c', 'lace'], [18.3, 're', 'e', 'lace']], 21.0, 'tile', [aw([v, 2.3, 3.0, k], .7, '241c18') for v, k in zip((2.3, 5.5, 8.7, 11.8), ('display', 'empty', 'display', 'cafe'))], plaster='a9b07c', stone='f4f2ea', blush=['252,244,188', 6], rail='green', strings=[[8.05, 8.25]], corner=[True, False], wear=.05, age='fresh')
house('S4', (128.4, -103.9), (115.5, -103.7), [1.5, 4.75, 7.95, 11.1], [[4.5, 'fr', 'e', 'lace'], [8.2, 're'], [11.7, 'sg'], [14.35, 're', 'c', 'lace'], [17.35, 'lo', None, None, None, [1.5, 11.1]], [17.35, 'lo', 'e', 'lace', None, [4.75, 7.95]]], 19.9, 'tile', [aw([v, 2.3, 3.0, k], .7, '241c18') for v, k in zip((1.5, 4.75, 7.95, 11.1), ('cafe', 'cafe', 'cafe', 'display'))], plaster='a9b07c', stone='f4f2ea', blush=['252,244,188', 6], rail='green', strings=[[7.35, 7.55]], corner=[False, True], wear=.05, age='fresh')
P_ = even(8, 25.8, 1.75)
house('S5', (102.3, -103.5), (76.5, -103.1), P_, [[3.45, 'fr', 'e', 'bars'], [8.05, 're'], [11.7, 'sg'], [14.45, 're', 'c', 'turned']], 17.2, 'attic', [[P_[0], W, T, 'clothes'], [P_[1], W, T, 'clothes'], [P_[2], W, T, 'souvenir'], [P_[3], 1.5, T, 'house'], *[aw([v, W, T, k], .8, '500f16') for v, k in zip(P_[4:], ('cakes', 'cakesd', 'cakes', 'cakes'))]], attic_rail=1, plaster='dcdde0', stone='d8d5cc', rail='green', corner=[True, True], wear=.35, age='patches', wash=None, clean=.25, **LOW)

# ---------- west row (photos 20, 37, 38, 91, 287): one house of 27 windows, 85 m, renovated by 2023; in 2022 it stood behind sheets. Three pieces, because one dirt picture must not stretch over 85 m
for i in range(3):
    q = lambda t: (round(69.2 + 1.8 * t, 3), round(-90.5 + 85.1 * t, 3)); house(f'W{i + 1}', q(i / 3), q((i + 1) / 3), 9, [[5.6, 're'], [9.25, 're'], [13.2, 'lo']], 15.8, 'mansard', ('z14Z2z3Z5', '3Z1zh4Z2z', 'Z51342Zzz')[i], plaster='f3f3f2', stone='dcd7ce', tiles=[8, 'c4c6c9'], line=1, clean=.4, dorm=[j for j in range(9) if (9 * i + j) % 2], corner=[i == 0, i == 2], party=False, wear=.03, age='fresh', head='cut')

# ---------- the end of the Rossio block on Rua Dom Antão de Almada (photos 90, 93): parts/east builds its front on Rua do Amparo and leaves a plain wall here; same window rows as there (ROWS in east_houses.py)
F = even(5, 14.3)
house('N0', (71.1, 1.8), (71.4, 16.1), F, [[5.3, 're', None, None, None, [F[0], [F[1], 'fr'], F[2], [F[3], 'fr'], F[4]]], [9.08, 're'], [12.94, 'sg']], 15.7, 'mansard', [aw([v, W, 3.1, k], 1.3, 'd9cfb4') for v, k in zip(F, ('cafe', 'cafed', 'cakes', 'cafe', 'souvenir'))], plaster='c9c1b2', dorm=[1, 2, 3], corner=[True, False], pipe=1, wear=.15, age='fresh')

# ---------- the walls round the corners, into the side streets: same make, plain
RET = [('NA', 'l', (78.7, 19.6), (77.8, 1.9)), ('NE', 'r', (175, -3.3), (175.1, 13.9)), ('E1', 'l', (205.3, -12.9), (185.1, -12)), ('E4', 'r', (185.1, -91.3), (202.4, -91.6)), ('E0', 'r', (185.1, -4.4), (206.8, -5.6)), ('E5', 'l', (200.3, -105.1), (185.2, -104.8)),
       ('S1', 'l', (174.5, -128.1), (174.7, -104.7)), ('S2', 'r', (148.5, -104.2), (148.1, -132)), ('S3', 'l', (142.2, -123.1), (142.5, -104.1)), ('S4', 'r', (115.5, -103.7), (115.3, -116.8)), ('S5', 'l', (101.9, -122.1), (102.3, -103.5)), ('S5', 'r', (76.5, -103.1), (76.1, -122.4))]
SIDE = {('S5', 'l'): 'dhsdcdd', ('NE', 'r'): 'dscCdd'}
for id, e, a, b in RET:
    m = next(h for h in H if h['id'] == id); L = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5; n = max(3, round(L / 2.95)); big = m['shops'][0][2] > 3
    kinds = SIDE.get((id, e)) or ''.join('yhytyy'[i % 6] if big else 'dhScds'[i % 6] for i in range(n)); kinds = (kinds * 3)[:n]; kinds = kinds[:-1] + ('y' if big else 'd') if e == 'l' else ('y' if big else 'd') + kinds[1:]
    house(id + e, a, b, n, [f[:5] for f in m['floors'] if not (len(f) > 5 and f[2] == 'e')], m['eave'], m['roof'], kinds, **{k: m[k] for k in ('plaster', 'stone', 'tiles', 'joinery', 'rail', 'band', 'crown', 'attic_rail', 'strings', 'quoin', 'party', 'age', 'clean', 'blush') if k in m}, corner=[e == 'r' or id == 'NA', e == 'l' or id == 'NE'], dorm=list(range(1, n - 1)) if m['roof'] == 'attic' and id != 'S5' else [], wear=min(1, m['wear'] + .1), lane=True)
    H[-1].update(base=m['base'], foot=round(H[-1]['foot'] + abs(m['base'] - H[-1]['base']), 2))      # one house, one level. NA and NE have a back front too: a corner at both ends, or the end wall closes its windows
# ---------- backs of the north row on the lane behind it (corners from the map, no photo): the front rows are only 11 m deep, the houses 15 to 18 m
for id, a, b in (('NE', (175.1, 13.9), (152.5, 15.2)), ('ND', (152.5, 15.2), (134.3, 16.3)), ('NC', (134.3, 16.3), (112.6, 17.6)), ('NB', (112.6, 17.6), (91.0, 18.8)), ('NA', (91.0, 18.8), (78.7, 19.6))):
    m = next(h for h in H if h['id'] == id); L = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5; n = round(L / 2.95)
    house(id + 'b', a, b, n, [[4.2, 're'], [8.05, 're'], [11.75, 're'], [14.4, 're']], 17.2, 'tile', ('hexdxhee' * 2)[:n], **{k: m[k] for k in ('plaster', 'stone', 'joinery', 'rail', 'band') if k in m}, corner=[id == 'NE', id == 'NA'], wear=.5, age='damp', lane=True); H[-1].update(base=m['base'], foot=round(H[-1]['foot'] + abs(m['base'] - H[-1]['base']), 2))
# ---------- side of the lilac house on Rua dos Correeiros (photo 37). Front on Rua da Betesga, cornice (from z 13.68) and roof: parts/south, whose numbers these are; dress.js cuts our own roof off
V_ = [round(18.8 - 2.95 * k, 2) for k in range(5, -1, -1)]
house('L', (69.13, -125.25), (69.5, -103.25), V_, [[4.46, 're'], [8.29, 're'], [11.86, 're']], 14.06, 'tile', [[V_[0], W, T, 'empty'], [V_[1], W, T, 'souvenir'], [V_[2], 1.35, T, 'house'], [V_[3], W, T, 'gold'], aw([V_[4], 2.1, T, 'cafe'], 1.5, '161d33'), aw([V_[5], 2.1, T, 'cafe'], 1.5, '161d33')], plaster='8f7d95', stone='dcd9d0', line=0, corner=[False, False], party=False, wear=.12, age='fresh', lane=True, **LOW); H[-1].update(base=-.46, foot=.24)
# ---------- awnings are never all alike (photos 62, 92, 226): one shop, one cloth, one depth and height; now and then only a name board. The dark row S3, S4 is one shop and stays even
import random
for h in H:
    if h['id'] in ('ND', 'S3', 'S4') or h.get('lane'): continue
    R, last, now = random.Random(h['id']), None, None
    for i, q in enumerate(h['shops']):
        if len(q) < 8 or q[5] != 'awning': last = None; continue
        if q[7] != last: last, now = q[7], (R.choice((-.45, -.25, 0, .15, .4)), R.choice((0, 0, .12, .22)), R.random())      # depth, how much lower, bare or not
        q[6] = round(max(.55, min(1.6, q[6] + now[0] + R.uniform(-.06, .06))), 2); q[2] = round(q[2] - now[1], 2); q[1] = round(q[1] + R.choice((-.1, 0, 0, .15)), 2)
        if q[3] != 'house' and (now[2] < .3 and i % 2 or R.random() < .12): q[5:] = ['board']; q[4] = q[4] or WORDS_[q[3].rstrip('d') if q[3] != 'display' else 'display'][i % 3]
# ---------- what people add (photos 37, 92, 226): roller blinds, plants, names over the shops; no real names. life.js draws cloths, banners, heads, dish, pots and what stands at the shop doors
WORDS = dict(cafe=['CAFÉ', 'PASTELARIA', 'RESTAURANTE', 'CERVEJARIA'], cakes=['CONFEITARIA', 'PÃO QUENTE', 'DOCES REGIONAIS'], souvenir=['ARTESANATO', 'LEMBRANÇAS', 'POSTAIS'], clothes=['MODA', 'VESTUÁRIO', 'SAPATARIA', 'MALHAS', 'CAMISARIA'], gold=['OURIVESARIA', 'RELOJOARIA'], display=['BAZAR', 'ÓPTICA', 'PAPELARIA', 'CHAPELARIA'])
PAINT = ['23382f', '4a1a1c', '1d2a44', '2a211c', '5b4a2c']
said = {}
for h in H:
    if h.get('lane') or h['id'] == 'ND': continue
    for i, q in enumerate(h['shops']):
        k = q[3].rstrip('d') if q[3] not in ('display',) else 'display'
        if k not in WORDS or len(q) > 4 and q[4] or i % 3 == 2: continue
        said[k] = said.get(k, -1) + 1; name = WORDS[k][said[k] % len(WORDS[k])]
        if len(q) > 6: q[4] = None if q[7][0] in 'cd' else name      # on the cloth; the letters are pale, on cream cloth nobody could read them
        elif h.get('band'): q[2:] = [2.42, q[3], name, 'board', 0, PAINT[(i + h['n']) % 5]]      # low ground floor: the board fits between opening and band
        elif not h['id'].startswith('W') or i % 3 == 0: q[4:] = [name, 'stone']
def shut(h, *floors):
    for k in floors: h['floors'][k] = [*h['floors'][k], *[None] * (4 - len(h['floors'][k]))] if len(h['floors'][k]) < 5 else h['floors'][k]; h['floors'][k][4:5] = ['shut']
CREAM, WINE = 'd8cdae', '7a1826'      # signs of a house with a low ground floor (band): heights above it count from 4.12, so 1.07 more
DRESS = dict(NB=dict(shut=[1], pots=[[3, 2.6], [3, 8.8]]), NC=dict(pots=[[3, 5.6], [3, 6.4], [3, 15]], heads=[[0, i, WINE] for i in (3, 4, 5, 6)]), NE=dict(shut=[2], flowers=[3]), E0=dict(shut=[1], pots=[[3, 4], [3, 15]]),
    E1=dict(shut=[1], pots=[[3, 3.1], [3, 11.7]], dish=[[2, 1]]), E2=dict(shut=[2], pots=[[3, 2], [3, 9.4], [3, 10.2], [3, 21], [3, 30.6]], dish=[[2, 4], [1, 7]], banners=[[0, 1, '2d5d93'], [0, 3, '2d5d93']], signs=[['saldos', G[i], 6.25, 'flat', -.13, .9] for i in (0, 2, 4)]),
    E3=dict(shut=[1, 2], pots=[[3, 6.5], [3, 14.1]], dish=[[2, 3]]), E4=dict(shut=[2], pots=[[3, 5]]), E5=dict(shut=[1]), S2=dict(shut=[2]),
    S5=dict(shut=[2], cloths=[[0, i, CREAM] for i in range(4)], banners=[[0, i, c] for i, c in enumerate(('1f4f7d', '6d3f86', '2f7a4a', '2f7a4a'))] + [[0, i, WINE] for i in (4, 5, 6, 7)], heads=[[0, i, WINE] for i in (4, 5, 6, 7)]),
    S5l=dict(cloths=[[0, i, 'b9a783'] for i in range(6)], banners=[[0, i, c] for i, c in enumerate(('c9a227', '1f4f7d', '2f7a4a', 'c9a227', '2f7a4a', '1f4f7d'))]))
for h in H:
    k = dict(DRESS.get(h['id'], {})); shut(h, *k.pop('shut', [])); h.update(k)
    for f in ('cloths', 'banners', 'heads', 'dish'): assert all(q[1] < len(h['bays']) and q[0] < len(h['floors']) for q in h.get(f, [])), (h['id'], f)
# the long top balcony is a thin slab under dark iron (photos 61, 93), not a row of white brackets
for h in H:
    h['ledge'] = 2
    for f in h['floors'][1:]:
        if len(f) > 3 and f[2] == 'c': f[3] = 'bars'
if __name__ == '__main__':
    [json.dump(H, open(HERE / p, 'w'), separators=(',', ':'), ensure_ascii=False) for p in ('houses.json', 'data/houses.json')]      # the second is where the house tool looks
    for h in H: print(h['id'], h['a'], h['b'], len(h['bays']), 'bays', 'ground', h['base'], 'falls', h['foot'], 'eave at', round(h['base'] + h['eave'], 2))
