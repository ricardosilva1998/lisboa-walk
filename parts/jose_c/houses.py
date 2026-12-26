# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts and roofs of the piece -> data/houses.json (parts/chiado/rows.js), data/roofs.json (parts/roofs/roofs.js)
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/jose_c/houses.py      (after ground.py)
Widths, eaves and number of floors: docs/study/test/jose_one.md. Colours, balconies and shops: photos 01 to 05 where they show the house (1-5 and 2-6 Rua das Pretas, 2-2B and 1-5 Rua do Telhal, 80-94), the others by rule in the manner of the street. Trade words only, no real names."""
import json
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import LineString, Point, Polygon
from plan import HERE, PLOT, RING
g = np.load(HERE / 'cache/height.npz'); H, (X0, Y0, ST) = g['H'], g['at']
floor = lambda p: float(nd.map_coordinates(H, [[(p[1] - Y0) / ST], [(p[0] - X0) / ST]], order=1, mode='nearest')[0]) + .11
OUT, USED = [], {}
def front(id, house, a, b, base, band, floors, n, shops, top=None, corner=(False, False), last=.55, z=None, **look):
    """floors: from below (window, balcony, railing, ...); shops: one per bay (kind, width, sign, how, awning depth, colour), None = plain wall"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; free = np.array([t[1], -t[0]]) * .5; top = top or RING[house][1]
    zs = z or [round(floor(a + (b - a) * s + free), 2) for s in np.linspace(.03, .97, 9)]; pitch = (top - base - band - last) / max(1, len(floors)); bays = [round(L * (i + .5) / n, 2) for i in range(n)]; h = min(3., band - .72)
    list_ = [[bays[i], s[1], round(band - .93, 2) if len(s) > 4 else h, s[0], *s[2:]] for i, s in enumerate(shops) if s] if shops else []      # an awning (depth, colour) has its name board above it, which also keeps the kit's hanging sign out of the cloth
    OUT.append({'id': id, 'a': a.round(3).tolist(), 'b': b.round(3).tolist(), 'z': zs, 'base': base, 'top': top, 'corner': list(corner), 'deep': 4, 'band': band, 'bays': bays, 'floors': [[round(band + .12 + i * pitch, 2), *f] for i, f in enumerate(floors)], 'shops': list_, 'head': 'straight', 'wear': 0, 'dorm': [], **look})
    USED.setdefault(house, []).append((id, a, b))
FR, FC, FL, RE, SA = ('fr', 'e', 'bars'), ('fr', 'c', 'bars'), ('fr', 'low', 'bars'), ('re', None, 'bars'), ('sg', None, 'bars')
DOOR, SHUT = ('house', 1.15), ('shutter', 1.9)
R = {k: r for k, (r, _) in RING.items()}
# ---------- west side, seen from the street: left = south
front('jc_w47', 'w47', (-102.3, 603.4), (-106.0, 613.7), 11.95, 3.6, [FR, FR, RE, RE], 4, [('display', 1.9, 'RETROSARIA', 'board'), DOOR, SHUT, SHUT], ground='plaster', plaster='d9b36c', joinery='brown', age='streaks', ac=1)
front('jc_w53', 'w53', (-106.0, 613.7), (-111.2, 625.9), 11.5, 3.9, [FC, FR, FR, RE], 5, [('gold', 1.8, 'ANTIGUIDADES', 'board'), SHUT, DOOR, ('display', 1.9, 'MOLDURAS', 'stone'), ('empty', 1.8)], ground='granite', plaster='e2dccb', tiles=[2, '9fb6d6'], joinery='green', age='fresh', ac=1)
front('jc_w61', 'w61', (-111.2, 625.9), (-112.9, 629.9), 11.15, 3.7, [FR, FR, FR, RE], 2, [DOOR, ('display', 1.6, 'ALFAIATE', 'stone')], ground='plaster', plaster='c98a6c', joinery='white', age='patches')
front('jc_w67', 'w67', (-112.9, 629.9), (-115.6, 636.3), 10.9, 3.6, [FR, FR, RE], 3, [('house', 1.6), DOOR, ('cafe', 1.7, 'TASCA', 'board')], ground='plaster', plaster='e4dcc6', joinery='green', age='soot', flowers=[0, 1])
front('jc_w73', 'w73', (-115.6, 636.3), (-117.6, 641.0), 10.75, 3.3, [FR, RE], 2, [('souvenir', 1.7, 'MERCEARIA', 'board', .9, '2f5a44'), DOOR], ground='plaster', plaster='a9c0bd', joinery='white', age='streaks', flowers=[0])
yellow = dict(plaster='e8d490', joinery='white', stone='d6cdb8')      # photo 04: long balconies round the corner, white glazed doors
front('jc_p1a', 'p1', (-117.6, 641.0), (-119.8, 646.1), 10.55, 3.7, [FR, FC, FR], 2, [SHUT, ('cafe', 1.7, 'CAFÉ', 'board')], ground='plaster', corner=(False, True), age='streaks', **yellow)
front('jc_p1b', 'p1', (-119.8, 646.1), (-129.3, 642.8), 10.55, 3.7, [FR, FC, FR], 3, [('cafe', 1.8, 'PASTELARIA', 'board', 1., '7a2f2a'), DOOR, SHUT], ground='plaster', corner=(True, False), age='streaks', ac=1, **yellow)
ochre = dict(plaster='dcbd68', joinery='green', stone='d2c8b0', age='streaks')      # photo 03: dark green frames, long dark balcony over the shops, air conditioners
front('jc_p2b', 'p2', (-131.8, 650.9), (-121.2, 654.6), 10.5, 3.9, [FC, RE, RE], 4, [('display', 1.7, 'FARMÁCIA', 'board'), DOOR, ('display', 1.7, 'TALHO', 'board', .9, 'c9c3b2'), SHUT], corner=(False, True), ac=2, **ochre)
front('jc_p2a', 'p2', (-121.2, 654.6), (-126.0, 669.9), 10.5, 3.9, [FC, RE, RE], 5, [SHUT, SHUT, DOOR, ('clothes', 1.9, 'FARDAS', 'board'), ('display', 1.9, 'FERRAGENS', 'board')], corner=(True, False), ac=2, **ochre)
front('jc_w93', 'w93', (-126.0, 669.9), (-129.1, 679.9), 10.65, 3.8, [FR, FR, FR, RE], 4, [('cafe', 1.8, 'RESTAURANTE', 'board', 1., '8c2f26'), DOOR, ('cafe', 1.8, 'CERVEJARIA', 'board'), SHUT], plaster='ded8ca', tiles=[3, '8fa9c4'], joinery='green', age='fresh')
front('jc_w99', 'w99', (-129.1, 679.9), (-132.9, 692.4), 10.6, 3.6, [FR, RE], 5, [SHUT, ('display', 1.8, 'PAPELARIA', 'board'), DOOR, SHUT, ('display', 1.8, 'TIPOGRAFIA', 'stone')], ground='plaster', plaster='dba68c', joinery='wine', age='patches', ac=1)
# ---------- east side: left = north
front('jc_e34', 'e34', (-106.0, 627.5), (-97.8, 610.3), 11.75, 4.0, [FC, FR, FR], 6, [('display', 1.9, 'ALFARRABISTA', 'board'), ('house', 1.4), ('house', 1.5), ('gold', 1.9, 'RELOJOARIA', 'stone'), ('display', 1.9, 'ILUMINAÇÃO', 'board'), SHUT], top=26.4, plaster='d9bfa0', joinery='green', ground='granite', stone='d8d0bd', age='fresh', ac=1)
beige = dict(plaster='d9cbb2', joinery='white', stone='e0d8c6', age='streaks')      # photos 01, 03, 04: corner house, pale corner stones, last floor set back behind a railing
front('jc_t2a', 't2', (-111.6, 646.5), (-109.3, 638.4), 10.85, 3.9, [FR, FR, FR], 3, [SHUT, DOOR, ('cafe', 1.6, 'RESTAURANTE', 'board')], top=24.9, corner=(True, False), ac=1, **beige)
front('jc_t2b', 't2', (-99.7, 653.5), (-111.6, 646.5), 10.85, 3.9, [FR, FR, FR], 4, [('house', 1.3), SHUT, ('display', 1.9, 'BARBEARIA', 'board'), ('display', 1.7, 'BARBEARIA', 'board')], top=24.9, corner=(False, True), **beige)
pale = dict(plaster='e6d9ab', joinery='green', stone='d5ccb7', age='soot')      # photo 04: the row up Rua do Telhal starts with this pale yellow house, tiled attic with dormers
front('jc_t1b', 't1', (-114.0, 656.4), (-97.7, 666.2), 10.8, 3.6, [FR, RE], 6, [DOOR, ('display', 1.7, 'CHAVES', 'board'), SHUT, None, SHUT, DOOR], top=20.4, ground='plaster', corner=(True, False), flowers=[0], **pale)
front('jc_t1a', 't1', (-115.5, 661.9), (-114.0, 656.4), 10.8, 3.6, [FR, RE], 2, [('display', 1.7, 'TABACARIA', 'board', .8, '27503f'), ('house', 1.2)], top=20.4, ground='plaster', corner=(False, True), **pale)
front('jc_e64', 'e64', (-116.7, 666.1), (-115.5, 661.9), 10.65, 3.5, [FR, FR, RE], 2, [DOOR, ('cafe', 1.7, 'PETISCOS', 'board')], plaster='e0dacb', tiles=[1, '7d92b8'], joinery='green', ground='plaster', age='fresh')
front('jc_e68', 'e68', (-118.2, 671.4), (-116.7, 666.1), 10.6, 3.6, [FR, FR], 3, [DOOR, ('display', 1.3, 'RENDAS', 'board'), ('shutter', 1.4)], ground='plaster', plaster='c9b697', joinery='green', age='soot', flowers=[0, 1])
front('jc_e74', 'e74', (-119.4, 675.5), (-118.2, 671.4), 10.55, 3.5, [FR, RE], 2, [('empty', 1.6), DOOR], ground='plaster', plaster='e2cf9c', joinery='brown', age='streaks')
front('jc_e80', 'e80', (-121.5, 682.9), (-119.4, 675.5), 10.55, 3.6, [FC, FR], 3, [('display', 1.8, 'ESTOFADOR', 'board'), DOOR, SHUT], ground='plaster', plaster='cfa596', joinery='wine', age='streaks', ac=1)
front('jc_e86', 'e86', (-125.0, 695.3), (-121.5, 682.9), 10.55, 3.5, [FC, RE], 5, [('cafe', 1.8, 'RESTAURANTE', 'board'), DOOR, ('house', 1.5), ('display', 1.8, 'VELHARIAS', 'board'), SHUT], ground='plaster', plaster='e6e3da', joinery='brown', stone='b9b3a4', age='streaks')
# the last floor of 2-2B, 1.7 m behind the front: a front whose own ground floor stands hidden inside the house
body = Polygon(R['t2']); inner = body.buffer(-1.7, join_style='mitre'); ring2 = [tuple(p) for p in inner.exterior.coords[:-1]]; corner_ = min(ring2, key=lambda p: np.hypot(p[0] + 111.6, p[1] - 646.5)); i = ring2.index(corner_)
ring2 = ring2 if inner.exterior.is_ccw else ring2[::-1]; i = ring2.index(corner_); south, east = ring2[(i + 1) % len(ring2)], ring2[i - 1]
front('jc_t2s', 't2s', corner_, south, 21.55, 3.3, [('fr', None, 'bars')], 2, None, top=28.0, corner=(True, False), z=21.55, last=.3, ground='plaster', **beige)
front('jc_t2t', 't2s', east, corner_, 21.55, 3.3, [('fr', None, 'bars')], 3, None, top=28.0, corner=(False, True), z=21.55, last=.3, ground='plaster', **beige)
# ---------- roofs: every side an eave (front), party wall or back
CLAY = 'b4775a a2624a b98468 9a5d48 a87258 ad6a4c'.split(); EXTRA = dict(e34=dict(mansard=[2.9, 1.1], pitch=.3), t1=dict(mansard=[2.1, 1.0], pitch=.35), p1=dict(pitch=.4), w99=dict(pitch=.22), w67=dict(pitch=.45), e86=dict(pitch=.42), e80=dict(pitch=.35), w53=dict(pitch=.28), w93=dict(pitch=.35))
DORM = dict(e34=[('jc_e34', (2.2, 6.1, 9.6, 13., 16.8))], t1=[('jc_t1b', (3., 7.5, 12.)), ('jc_t1a', (2.9,))]); roofs = []
rings = {**{k: r for k, r in R.items()}, 't2s': ring2}
for n, (k, r) in enumerate(rings.items()):
    z = OUT[[o['id'] for o in OUT].index(USED[k][0][0])]['top']; sides, dorm = '', []
    for j, p in enumerate(r):
        q = r[(j + 1) % len(r)]; m = Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); f = next((f for f in USED[k] if LineString(f[1:]).buffer(.25).contains(LineString([p, q]))), None); next_ = [o for o in R if o != k and Polygon(R[o]).buffer(.3).contains(m)]
        sides += ('w' if k == 't2' else 'e') if f else 'p' if next_ and k != 't2s' else 'b'
        if f:
            for name, at in DORM.get(k, []):
                if name == f[0]: dorm += [dict(side=j, at=a, kind='gable', w=1.3, h=1.9, window=[.8, 1.25]) for a in at]
    face = next(o for o in OUT if o['id'] == USED[k][0][0]); roofs.append(dict(id='jc_' + k, fronts=[f[0] for f in USED[k]], ring=[[round(float(v), 2) for v in p] for p in r], sides=sides, z=z, pitch=.4, foot=21.6 if k == 't2s' else round(min(floor(p) for p in r) - .6, 2), colour=CLAY[n % 6], wall=face['plaster'], **({'dorm': dorm} if dorm else {})) | EXTRA.get(k, {}) | (dict(pitch=.02, parapet=.12) if k == 't2' else {}))
json.dump(OUT, open(HERE / 'data/houses.json', 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(roofs, open(HERE / 'data/roofs.json', 'w'), separators=(',', ':'))
print(len(OUT), 'fronts', len(roofs), 'roofs'); [print(r['id'], r['sides'], r['z']) for r in roofs]
