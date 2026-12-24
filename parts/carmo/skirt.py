# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A strip of ground (road beside roads, pavement stones beside paving) under the seam between the Largo and the city's ground: half a metre to both sides of our outline, 1.5 cm below the city's ground, which shifts by some centimetres with every far build.
After place.py: uv run -q --with numpy --with shapely python parts/carmo/skirt.py [far folder]      writes `skirt` and `paved` into data/walk.json"""
import gzip, json, math, pathlib, struct, sys
import numpy as np
from shapely import Polygon, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).parent; FAR = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parents[1] / 'far'); T, K = [], []
for tid, tx, ty, *_ in json.loads((FAR / 'data/index.json').read_text())['tiles']:
    if abs(tx + 190) > 200 or abs(ty + 170) > 200: continue
    raw = gzip.decompress((FAR / f'tiles/{tid}.tile').read_bytes()); h = struct.unpack('<I', raw[:4])[0]; q = json.loads(raw[4:4 + h]); at = 4 + h
    v = np.frombuffer(raw, np.uint16, 4 * q['n'], at).reshape(-1, 4).astype(float); ix = np.frombuffer(raw, np.uint32 if q['n'] > 65535 else np.uint16, q['m'], at + 12 * q['n'])
    T.append((v[:, :3] * (.01, .01, .004) + (tx - 128, ty - 128, -20))[ix].reshape(-1, 3, 3)); K.append(np.frombuffer(raw, np.uint8, q['n'], at + 10 * q['n'])[ix[::3]])
T, K = np.concatenate(T), np.concatenate(K); a, e, f = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; d = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; d = np.where(abs(d) > 1e-6, d, np.nan)
ours = np.array([t for k in ('square', 'patch') for t in json.loads((HERE / 'data/walk.json').read_text())[k]], float); oa, oe, of = ours[:, 0], ours[:, 1] - ours[:, 0], ours[:, 2] - ours[:, 0]; od = oe[:, 0] * of[:, 1] - oe[:, 1] * of[:, 0]; od = np.where(abs(od) > 1e-6, od, np.nan)
def under(a, e, f, d, x, y):
    u = ((x - a[:, 0]) * f[:, 1] - (y - a[:, 1]) * f[:, 0]) / d; w = (e[:, 0] * (y - a[:, 1]) - e[:, 1] * (x - a[:, 0])) / d; return (u >= 0) & (w >= 0) & (u + w <= 1), a[:, 2] + u * e[:, 2] + w * f[:, 2]
def city(x, y, road=False):      # height and kind of the city's ground at a point (0 to 2 road, 15 kerb), None where there is none
    k, z = under(a, e, f, d, x, y); k &= (z < 40) & (K < 3 if road else K != 15); return (float(z[k].max()), bool(K[k][z[k].argmax()] < 3)) if k.any() else None
def low(x, y, z):      # not above our own paving
    k, h = under(oa, oe, of, od, x, y); return min(z, float(h[k].max())) if k.any() else z
P = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); side = box(-230, -230, -162.3, -90); O = P.exterior.intersection(side)
band = O.buffer(.5, join_style='mitre', mitre_limit=2); near = lambda x, y, road: next((z for z in (city(x + a_, y + b_, road) for r in (0, .1, .25, .5, .8) for a_, b_ in ((r, 0), (-r, 0), (0, r), (0, -r), (.7 * r, .7 * r), (-.7 * r, -.7 * r), (.7 * r, -.7 * r), (-.7 * r, .7 * r))) if z is not None), None)
cells, skirt, paved, G = {}, [], [], .25      # the band cut along a grid of 25 cm: follows every bend of the outline
x0, y0, x1, y1 = band.bounds
for x in np.arange(math.floor(x0 / G), math.ceil(x1 / G)) * G:
    for y in np.arange(math.floor(y0 / G), math.ceil(y1 / G)) * G:
        if not band.intersects(c := box(x, y, x + G, y + G)): continue
        q = [(x, y), (x + G, y), (x + G, y + G), (x, y + G)]; z, flat = ([cells[k + (road,)] if k + (road,) in cells else cells.setdefault(k + (road,), near(*k, road)) for k in q] for road in (False, True))
        # beside a road only road heights: a cell with corners on both makes wedges that climb the kerb
        for part, h in ((skirt, flat), (paved, z if None in flat or not any(c and c[1] for c in z) else [None])):
            if None not in h: part += [[[round(float(q[k][0]), 3), round(float(q[k][1]), 3), round(low(*q[k], h[k][0]) - .015, 3)] for k in t] for t in ((0, 1, 2), (0, 2, 3))]
have = unary_union([Polygon([p[:2] for p in t]).buffer(.001) for t in skirt + paved]); bare = [round(float(s), 1) for s in np.arange(0, O.length, .1) if (q := O.interpolate(s)) and not have.contains(q.buffer(.2))]
print('seam without strip:', len(bare), 'of', round(O.length * 10), 'points'); assert len(bare) == 0, bare[:20]
assert len(skirt) > 100, len(skirt)
steep = [t for t in skirt if max(p[2] for p in t) - min(p[2] for p in t) > .09]; print('steep road triangles:', len(steep), steep[:3])
W = HERE / 'data/walk.json'; w = json.loads(W.read_text()); w['skirt'], w['paved'] = skirt, paved; W.write_text(json.dumps(w, separators=(',', ':')) + '\n'); print(len(skirt), 'triangles of road,', len(paved), 'of paving')
