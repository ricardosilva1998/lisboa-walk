# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs of Rua Áurea by hand: python3 parts/roofs/data/aurea.py -> aurea.json. Outlines: the map; heights: the laser; dormers: the photos from the lift (parts/aurea/cache/photos-e)."""
import json, pathlib
W = lambda y, o=0: -42.3 + .0187 * (y + 123.6) - o      # west wall, o metres behind it
E = lambda y, o=0: -29.5 + .0187 * (y + 123.6) + o
west = lambda y0, y1, o, back, side: dict(ring=[[W(y0, o), y0], [W(y1, o), y1], *back], sides=side)
RED, OLD, SHEET, GREEN = 'b0705a', '9c6a58', 'dcdad2', '41503f'
hip = lambda side, at, **k: dict(side=side, at=at, kind='hip', w=3.5, colour=SHEET, **k)
R = [
 dict(id='H1', z=19.6, pitch=.58, colour=RED, wall='d8d2c4', drop=[.55, 19.6], **west(-136.1, -123.6, .1, [[-51.42, -123.48], [-58.61, -123.34], [-62.33, -134.34]], 'eppbp'), dorm=[hip(0, 6.1, h=2.0)]),
 dict(id='H2', z=19.1, pitch=.5, colour=OLD, wall='d8d2c4', drop=[.5, 19.1], **west(-145.21, -136.1, 1., [[-62.33, -134.34], [-65.54, -143.85]], 'epbp'), dorm=[dict(side=0, at=a, kind='gable', w=1.7, h=1.45, colour=SHEET, window=[.95, 1.05]) for a in (1.5, 4.58, 7.66)]),
 dict(id='H3', z=14.85, pitch=.75, colour=RED, wall='d8d2c4', drop=[.1, 14.87], **west(-159.95, -145.21, .55, [[-55.27, -144.48], [-56.01, -159.61]], 'bpbp'), dorm=[hip(0, 3., h=3.7, back=.15, rise=.55, window=[1.15, 2.35]), hip(0, 11.6, h=3.7, back=.15, rise=.55, window=[1.15, 2.35])], light=[[-47.6, -152.7, .9, 1.4]]),
 dict(id='H4', z=19.0, pitch=.4, parapet=.55, colour=OLD, wall='e2dfd6', drop=[.0, 19.02], ring=[[W(-171.6, 1.), -171.6], [W(-159.95, 1.), -159.95], [-56.01, -159.61], [-56.08, -162.04], [-57.68, -162], [-57.86, -171.55]], sides='wpppbw', chimney=[], light=[[-46.4, -164.2, .8, 1.2]], lantern=[[-51.6, -167.2, 4., 4., 0, 1.3]]),
 dict(id='E1', z=17.35, pitch=.66, colour=RED, wall='d8d2c4', drop=[.6, 17.36], ring=[[E(-123.6), -123.6], [E(-143.2), -143.2], [-18.62, -142.91], [-18.23, -124.17]], sides='epbp', dorm=[dict(hip(0, 5.5, h=2.45, back=.1, rise=.5, window=[1.1, 2.0]), w=3.7), dict(hip(0, 15., h=2.45, back=.1, rise=.5, window=[1.1, 2.0]), w=3.7), dict(side=0, at=10.4, kind='shed', back=1.7)]),
 dict(id='E2', z=17.75, pitch=.58, colour=OLD, wall='d8d2c4', drop=[-.02, 17.7], ring=[[E(-143.2, .35), -143.2], [E(-164.0, .35), -164.0], [-19.05, -163.65], [-18.62, -142.91]], sides='bpbp', dorm=[dict(side=0, at=-143.2 - y, kind='gable', w=1.75, h=1.95, colour=GREEN, back=.5) for y in (-144.75, -147.8, -150.9, -153.95, -157., -159.95, -162.75)]),
 dict(id='E3', z=19.2, pitch=.45, top=2.4, colour=RED, wall='d8d2c4', drop=[-.25, 19.35], parapet=.2, ring=[[E(-164.0, .3), -164.0], [E(-172.6, .3), -172.6], [-17.45, -172.9], [-17.78, -163.62]], sides='bbpp', dorm=[dict(side=0, at=2.1, kind='hip', w=1.7, h=1.7, colour='8d9292'), dict(side=1, at=6.2, kind='hip', w=1.7, h=1.7, colour='8d9292')]),
]
here = pathlib.Path(__file__).parent; (here / 'aurea.json').write_text(json.dumps([{**r, 'ring': [[round(c, 3) for c in p] for p in r['ring']]} for r in R], indent=0))
