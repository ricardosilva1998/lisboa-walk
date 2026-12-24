# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The churchyard's south wall. The city's ground there, and what we laid again of it, lies up to 3 m above our paving and ends open and ragged: before, one looked in under it.
One straight wall along the edge of our paving (v -33.35), as high as the ground behind it, with a coping; and the small step at the Largo's end.
After skirt.py, once: uv run -q --with numpy --with shapely python parts/carmo/face.py <far folder> <walk.json>      writes `face` into walk.json; near.js draws it; `walls` gets a line on both its sides, and what hung in the air at the archway goes"""
import gzip, json, pathlib, struct, sys
import numpy as np
from shapely import Polygon, box, contains_xy
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; from cams import local as L, world as W
FAR, OUT = map(pathlib.Path, sys.argv[1:3]); w = json.loads(OUT.read_text()); O = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); YARD = box(-167, -190, -104, -172); T = []
for tid, tx, ty, *_ in json.loads((FAR / 'data/index.json').read_text())['tiles']:
    if abs(tx + 135) > 170 or abs(ty + 181) > 150: continue
    raw = gzip.decompress((FAR / f'tiles/{tid}.tile').read_bytes()); h = struct.unpack('<I', raw[:4])[0]; q = json.loads(raw[4:4 + h]); at = 4 + h
    v = np.frombuffer(raw, np.uint16, 4 * q['n'], at).reshape(-1, 4).astype(float); ix = np.frombuffer(raw, np.uint32 if q['n'] > 65535 else np.uint16, q['m'], at + 12 * q['n'])
    T.append((v[:, :3] * (.01, .01, .004) + (tx - 128, ty - 128, -20))[ix].reshape(-1, 3, 3))
def yard():          # the churchyard's paving as it is seen
    b = (HERE / 'part.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; out = []
    def acc(i, k): a = j['accessors'][i]; return np.frombuffer(d, {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'] * k, j['bufferViews'][a['bufferView']]['byteOffset'] + a.get('byteOffset', 0)).reshape(-1, k)
    for m in j['meshes']:
        if m['name'].split('.')[0] in ('carmo_yard', 'carmo_largo'):
            for q in m['primitives']: v = acc(q['attributes']['POSITION'], 3); out.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][acc(q['indices'], 1)[:, 0].astype(int)].reshape(-1, 3, 3).astype(float))
    return np.concatenate(out)
T = np.concatenate(T); mid = T.mean(1); T = T[~contains_xy(O, mid[:, 0], mid[:, 1])]          # the page drops the others
high = np.concatenate([T, np.array(w['patch'], float)]); low = np.concatenate([yard(), np.array(w['square'], float)])          # not walk.json's floor: that also holds the city's ground we hide
def near(t): return t[(t[:, :, 0].min(1) < YARD.bounds[2]) & (t[:, :, 0].max(1) > YARD.bounds[0]) & (t[:, :, 1].min(1) < YARD.bounds[3]) & (t[:, :, 1].max(1) > YARD.bounds[1]) & (t[:, :, 2].max(1) < 34)]
high, low = near(high), near(low); up = np.cross(high[:, 1] - high[:, 0], high[:, 2] - high[:, 0]); high = high[abs(up[:, 2]) > .5 * np.linalg.norm(up, axis=1) + 1e-6]          # without the walls under it
def heights(t, x, y):
    a, e, f = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; d = np.where(abs(d) > 1e-6, d, np.nan)
    u = ((x - a[:, 0]) * f[:, 1] - (y - a[:, 1]) * f[:, 0]) / d; v = (e[:, 0] * (y - a[:, 1]) - e[:, 1] * (x - a[:, 0])) / d; k = (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1.001); return (a[:, 2] + u * e[:, 2] + v * f[:, 2])[k]
V, THICK, STEP = -33.35, .32, .5; us = np.arange(0, 58.61, STEP)
def top(u): z = [q for v in np.arange(-33.45, -35, -.12) for q in heights(high, *W(u, v))]; return max(z) if z else np.nan
def foot(u): z = [q for v in (-33.3, -33, -32.6, -32) for q in heights(low, *W(u, v))]; return min(z) if z else np.nan
raw = np.array([top(u) for u in us]); z0 = np.array([foot(u) for u in us]); x = np.arange(len(us)); raw, z0 = (np.interp(x, x[~np.isnan(a)], a[~np.isnan(a)]) for a in (raw, z0))
z1 = np.array([raw[max(0, i - 2):i + 3].max() for i in x]) + np.where(us < 11.6, .02, .22); z1 = np.maximum(z1, z0 + .45 * (us >= 11.6))          # no coping inside the archway: there one steps from ground to ground
def behind(u): z = [q for k in (.05, .2, .4) for q in heights(high, *W(u, V - THICK - k))]; return min(z) if z else np.nan
gb = np.array([behind(u) for u in us]); gb = np.interp(x, x[~np.isnan(gb)], gb[~np.isnan(gb)]); gb = np.array([gb[max(0, i - 2):i + 3].min() for i in x])          # the ground behind: the wall's back reaches into it
i0 = int(np.searchsorted(us, 11.6)); hi = {i: z1[j:min(j + 9, len(us))].max() for j in range(i0, len(us) - 1, 8) for i in range(j, min(j + 8, len(us) - 1))}          # the top in level pieces of 4 m, not in waves with the ground
face = []
def quad(a, b, c, d): face.extend([[[round(float(k), 3) for k in p] for p in t] for t in ((a, b, c), (a, c, d))])
def P(u, v, z): return (*W(u, v), z)
for i, (a, b, za, zb, fa, fb) in enumerate(zip(us, us[1:], z1, z1[1:], z0, z0[1:])):
    B = V - THICK; za, zb = hi.get(i, za), hi.get(i, zb); old = hi.get(i - 1, z1[i])
    if i and abs(za - old) > .001: lo, up, e = min(za, old), max(za, old), (1 if za > old else -1); q = [P(a, B, lo), P(a, V, lo), P(a, V, up), P(a, B, up)]; quad(*(q[::-1] if e > 0 else q))          # the end of the higher piece
    quad(P(b, V, fb - .15), P(a, V, fa - .15), P(a, V, za), P(b, V, zb)); quad(P(b, V, zb), P(a, V, za), P(a, B, za), P(b, B, zb)); quad(P(a, B, min(za - .3, gb[i] - .15)), P(b, B, min(zb - .3, gb[i + 1] - .15)), P(b, B, zb), P(a, B, za))
quad(P(us[-1], V - THICK, z0[-1] - .15), P(us[-1], V, z0[-1] - .15), P(us[-1], V, hi[len(us) - 2]), P(us[-1], V - THICK, hi[len(us) - 2]))
# the Largo's slope ends open over the yard's paving, up to 80 cm high at the south corner
sq = np.array(w['square'], float); vs = np.arange(-33.6, -28.9, .25)
edge = [max(heights(sq, *W(.2, v)), default=30.15) for v in vs]
for a, b, za, zb in zip(vs, vs[1:], edge, edge[1:]): quad(P(.25, a, 30.0), P(.25, b, 30.0), P(.25, b, zb + .005), P(.25, a, za + .005))
# nobody walks through it (the archway up to u 11.6 is the house's)
ring = [(11.6, V + .02), (us[-1], V + .02), (us[-1], V - THICK - .02), (11.6, V - THICK - .02)]; line = [[round(float(c), 2) for c in (*W(*a), *W(*b))] + [26., 33.6] for a, b in zip(ring, ring[1:] + ring[:1])]; w['walls'] = [q for q in w['walls'] if q[4:] != [26., 33.6]] + line
# the old kerb hung in the air over the lowered end of the Largo, and slivers of paving stuck out of the wall
def hangs(t): u, v = L(*np.mean(t, 0)[:2]); return -33.1 < v < -26 and -8 < u < 3
def cut(t):          # the long pieces end where the paving goes down
    q = [(*(float(c) for c in L(p[0], p[1])), p[2]) for p in t]
    if not (all(-28 < p[1] < -25 for p in q) and min(p[0] for p in q) < -8 < max(p[0] for p in q)): return [] if hangs(t) else [t]
    o = []
    for a, b in zip(q, q[1:] + q[:1]):
        if a[0] <= -8: o.append(a)
        if (a[0] <= -8) != (b[0] <= -8): f = (-8 - a[0]) / (b[0] - a[0]); o.append(tuple(a[k] + f * (b[k] - a[k]) for k in range(3)))
    o = [[round(float(c), 3) for c in P(*p)] for p in o]; return [[o[0], o[k], o[k + 1]] for k in range(1, len(o) - 1)]
n = len(w['kerb']), len(w['paved']); w['kerb'] = [q for t in w['kerb'] for q in cut(t)]
w['paved'] = [t for t in w['paved'] if not (.25 < L(*np.mean(t, 0)[:2])[0] < 58 and -33.55 < L(*np.mean(t, 0)[:2])[1] < -26)]; print('kerb, paved', n, len(w['kerb']), len(w['paved']))
# behind the low half of the wall one looks over it at the city's ground: bare earth, a square of other paving, a ragged rim with holes. One whole paving lies 4 cm over it, up to where the slope falls away
C = .5; gu, gv = np.arange(41.5, 63.1, C), np.r_[V - THICK + .02, np.arange(-34, -48.1, -C)]
def highest(u, v): z = [q for a, b in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3)) for q in heights(high, *W(u + a, v + b))]; return max(z) + .04 if z else np.nan
H = np.array([[highest(u, v) for v in gv] for u in gu])
for _ in range(4):          # holes in the city's ground: from their neighbours
    N = np.pad(H, 1, constant_values=np.nan); n = np.stack([N[:-2, 1:-1], N[2:, 1:-1], N[1:-1, :-2], N[1:-1, 2:]]); k = np.isnan(H) & ~np.isnan(n).all(0); H[k] = np.nanmean(n[:, k], 0)
over = []
for i in range(len(gu) - 1):
    for j in range(len(gv) - 1):
        z = H[i:i + 2, j:j + 2]
        if np.isnan(z).any() or z.min() < 26 or z.max() > 29.6 or np.ptp(z) > .5: continue          # the level platform only: not the cliff at its end; it begins at u 41.5, east of the mound beside the tall wall (paved it looked like spikes)
        a, b, c, d = (P(gu[i], gv[j], H[i, j]), P(gu[i], gv[j + 1], H[i, j + 1]), P(gu[i + 1], gv[j + 1], H[i + 1, j + 1]), P(gu[i + 1], gv[j], H[i + 1, j]))
        over += [[[round(float(k), 2) for k in p] for p in t] for t in ((a, b, c), (a, c, d))]
print('behind', len(over), 'triangles'); w['behind'] = over
w['face'] = face; OUT.write_text(json.dumps(w, separators=(',', ':')) + '\n'); print(len(face), 'triangles; level tops', sorted({round(float(v), 2) for v in hi.values()}), 'wall over the paving', [round(float(v), 1) for v in (z1 - z0)[::8]])
