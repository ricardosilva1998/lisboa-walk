# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/houses.json: the plain houses round the square and in Rua do Arsenal, for parts/chiado/rows.js. uv run -q --offline --with numpy --with shapely --with mapbox-earcut python parts/municipio/houses.py
Bays, floors and colours counted in photos 860 and 856 (west and north side), 822 and 827 (long house in the north); Rua do Arsenal and the back streets by rules. Heights: laser."""
import json, math
from floor import HERE, heights
at = heights(); out = []
UP = lambda first='e', rail='lace', n=2, sill=(4.42, 9.65, 14.0): [[sill[0], 'fr', first, rail], [sill[1], 're', None], *([[sill[2], 'sg', None]] if n > 1 else [])]
def house(id, a, b, n, base, top, floors, shops, **k):
    """a, b: left and right end seen from the street; n bays; shops: one kind per bay, or a list to repeat."""
    L = math.dist(a, b); bays = [round((i + .5) * L / n, 2) for i in range(n)]; d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); z = [round(at(a[0] + d[0] * L * i / 8 + d[1] * .8, a[1] + d[1] * L * i / 8 - d[0] * .8), 2) for i in range(9)] if 'z' not in k else k.pop('z')
    s = [[y, 1.25 if q == 'house' else min(2.0, L / n - .8), 3.1, q] for y, q in zip(bays, [shops[i % len(shops)] for i in range(n)])]
    out.append(dict(id=id, a=a, b=b, z=z, base=base, top=top, bays=bays, floors=floors, shops=s, **k))
W = -222.62
white = dict(plaster='ebe8e1', stone='d8d1c3', joinery='white', wear=.15, age='fresh'); cream = dict(plaster='e6dcc2', stone='d9d1c2', joinery='white', wear=.4, age='patches'); pale = dict(plaster='e3ddcc', stone='d6cfbf', joinery='white', wear=.35, age='streaks')
# west side, from the south; the first house turns the corner of Rua do Arsenal
house('w1s', (-242.5, -634.05), (W, -634.05), 6, -6.0, 11.1, UP(), ['display', 'house', 'cafe'], roof='mansard', dorm=[1, 4], corner=[False, True], **white)
house('w1', (W, -634.05), (W, -611.7), 7, -6.0, 11.1, UP(), ['house', 'display', 'display', 'souvenir', 'display', 'cafe', 'display'], roof='mansard', dorm=[1, 3, 5], corner=[True, False], **white)
house('w2', (W, -611.7), (W, -593.5), 6, -6.0, 10.9, UP(), ['shutter', 'house', 'shutter', 'display', 'cafe', 'display'], roof='mansard', dorm=[0, 2, 4], **cream)
house('w3', (W, -593.5), (-222.55, -575.9), 6, -6.0, 13.0, UP(sill=(4.42, 9.65, 14.4)), ['cafe', 'display', 'house', 'cafe', 'display', 'display'], roof='attic', attic_rail=1, dorm='x', corner=[False, False], **pale)
# north side, from the west
house('n1', (-222.55, -575.85), (-207.3, -576.05), 5, -6.0, 13.0, UP(sill=(4.42, 9.65, 14.4)), ['cafe', 'display', 'house', 'display', 'display'], roof='attic', attic_rail=1, dorm='x', **white)
five = [[4.42, 'fr', 'e', 'lace'], [8.75, 're', None], [12.15, 'sg', None], [15.35, 'fr', 'c', 'lace']]
house('n2', (-207.3, -576.05), (-161.62, -577.75), 14, -6.0, 12.75, five, ['display', 'display', 'clothes', 'display', 'house', 'display', 'cafe'], roof='tile', crown=1, corner=[False, True], plaster='f3ecdb', stone='e4ddcf', joinery='white', wear=.1, age='fresh')
house('n2e', (-161.62, -577.75), (-161.5, -554.6), 7, -5.9, 12.75, five, ['display', 'house', 'display', 'shutter'], roof='tile', crown=1, corner=[True, False], plaster='f3ecdb', stone='e4ddcf', joinery='white', wear=.1, age='fresh')
# Rua do Arsenal, north side, going west
three = [[4.4, 'fr', 'e', 'bars'], [8.4, 're', None], [12.0, 'sg', None]]
house('a1', (-260.2, -633.85), (-242.5, -634.05), 6, -6.15, 12.3, [*three, [15.2, 'lo', None]], ['souvenir', 'cafe', 'house', 'display', 'shutter', 'cafe'], roof='tile', plaster='d9c9a4', stone='d3cbbb', joinery='green', wear=.5, age='patches', deep=9)
house('a2', (-277.8, -633.5), (-260.2, -633.85), 6, -6.2, 11.3, three, ['display', 'house', 'cakes', 'shutter', 'display'], roof='tile', dorm=[1, 4], plaster='e6d9b8', stone='d3cbbb', joinery='white', wear=.4, age='streaks', deep=9)
house('a3', (-296.35, -633.3), (-277.8, -633.5), 6, -6.2, 12.1, [*three, [15.0, 'lo', None]], ['cafe', 'clothes', 'house', 'display'], roof='tile', plaster='dfb9a0', stone='d3cbbb', joinery='white', wear=.45, age='soot', deep=9)
for f in out:
    if f.get('dorm') == 'x': f['dorm'] = list(range(len(f['bays'])))
(HERE / 'data/houses.json').write_text('[' + ',\n'.join(json.dumps(f, separators=(',', ':')) for f in out) + ']\n'); print(len(out), 'fronts', [(f['id'], f['z'][0], f['z'][-1]) for f in out])
