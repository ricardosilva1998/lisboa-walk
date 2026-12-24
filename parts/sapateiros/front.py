# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The eight houses and their two sides to Santa Justa as fronts of parts/chiado/rows.js, for the light version in near.js: python3 parts/sapateiros/front.py. Measures from street.py, no Blender."""
import json, pathlib, sys
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H))
import street as S
TONE = dict(tired='c0ad87', ragged='cfc8bb', tiles='aebcc6', cream='d8c9a6')
DOOR = dict(shutter='7f8a86', door='4b3020', housedoor='4b3020', rounddoor='4b3020', blind='2f4a38', recess='3d3a35')      # the rest are shop windows
def floors(h, side=False):
    out = []
    for i, (z0, z1, kind) in enumerate(h['floors']):
        tall = z1 - z0 > 2.35 and not side; rail = tall and (('c', 'bars') if kind == 'french' and z0 in h.get('long', ()) else ('e', 'bars'))
        out.append([z0 if tall else z1 - (2.1 if z1 - z0 > 1.9 else 1.75), 'fr' if tall else 're' if z1 - z0 > 1.9 else 'sg', *(rail or ())])
    return out
fronts, plates = [], []
for k, h in S.HOUSES.items():
    w, (y0, y1), x = h['side'] == 'W', h['y'], S.wx if h['side'] == 'W' else S.ex; base = S.lift(y0, y1); n, s = [x(y0), y0], [x(y1), y1]; a, b = (s, n) if w else (n, s)
    along = lambda y: abs(y - a[1]); eave = h['top']; band = h.get('course', 3.45)
    f = dict(id=f'sapa_{k}', z=[S.pave(a[1]), S.pave((y0 + y1) / 2), S.pave(b[1])], base=base, band=band, eave=eave, plaster=TONE[h['look']], roof='tile', bare=True, deep=abs(S.DEEP[h['side']] - x((y0 + y1) / 2)))
    shops = S.SHOPS[k] if k != 'W1' else S.SHOPS[k] + [(y, 1.6, 2.9, 'shop') for y in h['bays'][1:]]
    fronts.append(dict(f, a=a, b=b, bays=sorted(along(y) for y in h['bays']), floors=floors(h), shops=sorted([along(y), wd, min(z, band - .3), 'house' if DOOR.get(t) else 'display'] for y, wd, z, t in shops)))
    plates += [[*a, *b, along(y), wd, S.pave(y) + .02, base + min(z, band - .3), DOOR.get(t, '')] for y, wd, z, t in shops]
    if y1 > -173: continue
    far = [S.DEEP[h['side']], y1]; a, b = (far, s) if w else (s, far); L = abs(a[0] - b[0]); bays = [L * (i + .5) / 4 for i in range(4)]; z = S.pave(y1)      # the corner house's side: four bays, doors on the street
    fronts.append(dict(f, id=f'sapa_{k}s', a=a, b=b, z=[z] * 3, deep=9, bays=bays, floors=floors(h, True), shops=[[t, 1.1, 2.85, 'house'] for t in bays])); plates += [[*a, *b, t, 1.1, z + .02, base + 2.85, DOOR['door']] for t in bays]
r = lambda v: round(v, 2) if isinstance(v, float) else [r(q) for q in v] if isinstance(v, (list, tuple)) else {k: r(q) for k, q in v.items()} if isinstance(v, dict) else v
assert len(fronts) == 10 and all(0 < q[0] < f['bays'][-1] + 3 for f in fronts for q in f['shops'])
(H / 'front.json').write_text(json.dumps(r(dict(fronts=fronts, plates=plates)))); print(len(fronts), 'fronts,', len(plates), 'openings')
