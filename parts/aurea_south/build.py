# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua Áurea from Santa Justa to the lions' bank: one place in four stretches; the crossings between them belong to cross_justa, cross_assuncao, cross_vitoria and nicolau_west, all south of y -465 to conceicao_west. No Blender, half a minute; first houses.py:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/aurea_south/build.py
The way of parts/baixa_cross/build.py, used as it is; ours: the stretches held together by slits 2 cm wide (an outline is one polygon), the key pattern of the pavement, the white lines. Our outline follows the neighbours' place.json: run again after they change."""
import json, pathlib, shutil, sys; import numpy as np, shapely; from shapely.geometry import Polygon, box; from shapely.ops import unary_union
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(R / 'parts/baixa_cross')); import build as X
C, lines, simple = X.C, X.lines, X.simple; simple.X0, simple.X1, simple.Y0, simple.Y1 = -125, 30, -625, -165; KEY = 'aurea_south'
ids = sorted({int(f['id'].split('_')[0]) for f in json.loads((W / 'data/list.json').read_text())} - {96321689})      # Grandella's body is Carmo's, only its lower front is ours
P = dict(name='Rua Áurea', add='addAureaSouth', edge=(-1e3, 1e3), others=['aurea', 'carmo_streets', 'cross_justa', 'cross_vitoria', 'cross_assuncao', 'nicolau_west', 'conceicao_west', 'crucifixo'], houses=ids,
         ground=[(-46, -307, -30.9, -197.9), (-47.8, -396, -33.6, -361), (-49.2, -477.2, -35.4, -447.8)])
one = X.largest
def joined(g):      # our stretches: every piece over 60 m2, from north to south, joined by slits
    G = sorted((q for q in getattr(g, 'geoms', [g]) if q.area > 60), key=lambda q: -q.centroid.y)
    if len(G) < 3: return one(g)
    print('stretches', [[round(v, 1) for v in q.bounds] for q in G]); cut = []
    for a, b in zip(G, G[1:]): x = -40.; y0 = a.intersection(box(x, -1e3, x + .02, 0)).bounds[1]; y1 = b.intersection(box(x, -1e3, x + .02, 0)).bounds[3]; cut.append(box(x, y1 - .3, x + .02, y0 + .3))
    return one(unary_union(G + cut))
X.largest = joined
KERB = dict(W=lambda y: -40.79 + (y + 200) * .019394, E=lambda y: -34.29 + (y + 200) * .019394)      # outer edge of the kerb stones: straight and parallel in the whole street (measured on the simple city's ground)
WIDE = 2.95      # pavement from there to the wall
def up(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < 0; T[n] = T[n][:, ::-1]; return T
def early(S, K):      # the city's own kerb stones, any number of triangles; make() lists them before the first upright one, the stones laid in pairs after it
    n = np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]); flat = np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1); return (K == 'kerb') & flat & (np.arange(len(K)) < np.flatnonzero((K == 'kerb') & ~flat)[0])
def pave(o, S, K):
    """Small white stones with the northern half's key pattern (its picture, 3 m from kerb to wall, 2.4 m along the street), the plain ground elsewhere."""
    out, kind, uv = [], [], []; rest = o; keep = ~np.isin(K, ['cubes', 'kerb']); ok = keep.copy(); k = np.flatnonzero(K == 'kerb'); n = np.cross(S[k, 1] - S[k, 0], S[k, 2] - S[k, 0]); flat = np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1); ok[k[~flat]] = True; own = k[early(S, K)[k]]; ok[own] = shapely.contains_xy(o.buffer(.05), *S[own].mean(1)[:, :2].T); k = np.setdiff1d(k[flat], own); mid = S[k].reshape(-1, 6, 3).mean(1); ok[k] = np.repeat(shapely.contains_xy(o.buffer(.05), mid[:, 0], mid[:, 1]), 2); cubes = S[K == 'cubes']; tag = np.full(len(cubes), 'cubes')      # kerb stones ran on 7 m into the crossings, which have their own
    for side, g in (('W', -1), ('E', 1)):
        f = KERB[side]; strip = Polygon([(f(-190), -190), (f(-190) + g * WIDE, -190), (f(-480) + g * WIDE, -480), (f(-480), -480)]).intersection(o); rest = rest.difference(strip.buffer(1e-4)); T, _ = C.clip(strip, cubes, tag); T = up(C.split(T, np.full(len(T), 'key'))[0])
        out.append(T); kind.append(np.full(len(T), 'key')); uv.append(np.stack([g * (T[:, :, 0] - f(T[:, :, 1])) / 3., T[:, :, 1] / 2.4], -1))
    T = up(C.clip(rest, cubes, tag)[0]); out.append(T); kind.append(np.full(len(T), 'cubes')); uv.append(T[:, :, :2] / C.SIZE['cubes']); return ok, out, kind, uv
def paint(S, add):
    street = lines.Height(S); mid = lambda y: (KERB['W'](y) + KERB['E'](y)) / 2
    def bar(x0, x1, y0, y1, m='white'): a, b = (x0 + x1) / 2, (x1 - x0) / 2; h = (y1 - y0) / 2 * .019394; P, s = lines.even([(a - h, y0), (a + h, y1)], .8); add(*(lambda t, u: (t, m, u))(*lines.ribbon(P, s, -b, b, street, lines.LIFT)))
    ends = [(-198, -253.5), (-262.6, -307), (-361.3, -395.8)]; free = lambda y: not any(abs(y - e) < 6.5 for q in ends for e in q)      # there lie ground's zebra crossings (parts/ground/aurea.js), which bring the middle line of these three stretches too
    for y in np.arange(-450, -474, -6): bar(mid(y - 1) - .06, mid(y - 1) + .06, y, y - 2)      # dashes between the two lanes (photos 248, 261), as in the northern half
    for side, g in (('W', 1), ('E', -1)):
        for y in (y for y in np.arange(-198.5, -476, -1) if free(y - .5)): x = KERB[side](y - .5) + g * .22; bar(x - .05, x + .05, y, y - 1.01, 'yellow')      # no stopping: along both kerbs (photo 261)
def again():      # the two .glb once more, with our pavement
    C.H = W; src = (R / 'parts/baixa_cross/glb.py').read_text().replace('crucifixo_', KEY + '_').replace("'groove', 'white'):", "'groove', 'white', 'yellow'):").replace("if k == 'step':", "if k == 'key': uv = U[m]\n        if k == 'step':").replace("'asphalt', 'sett', 'cubes', 'face', 'step')", "'asphalt', 'sett', 'cubes', 'key', 'face', 'step')").replace('import bankhouse; bankhouse.level(far, 2)', 'pass'); assert "uv = U[m]\n" in src and "'key', 'face'" in src and 'bankhouse' not in src      # Rua do Crucifixo's own bank would come into our floor.glb
    g = dict(__name__='glb', __file__=str(R / 'parts/baixa_cross/glb.py')); exec(compile(src, 'glb.py', 'exec'), g); g['M'].update(key=('calcada_key', str(W / 'tex/key'), .86, (1, 1)), yellow=('asphalt_yellow', None, .8, None)); g['FLAT'].update(key=(.27, .26, .235), yellow=(.50, .33, .06)); g['main']()
if __name__ == '__main__':
    F, G, rows = C.feet(), simple.ground(), json.loads((W / 'data/list.json').read_text())
    o, foot, S, K = X.make(KEY, P, F, G, [f for f in rows if not f['id'].startswith('96321689')])
    Z = np.load(W / 'cache/floors.npz'); T, M, U = Z['T'].astype(float), Z['M'].astype('U8'), Z['uv'].astype(float); q = np.argsort(early(T, M), kind='stable'); ok, *new = pave(o, T, M); T, M, U, ok = T[q], M[q], U[q], ok[q];      # pairs first: glb.py gives every two triangles one stone's picture
    keep = ok & ~np.isin(M, ['cubes'])
    def add(t, m, u): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < 0; t[n], u[n] = t[n][:, ::-1], u[n][:, ::-1]; i = shapely.contains_xy(o.buffer(.02), *t.mean(1)[:, :2].T); new[0].append(t[i]); new[1].append(np.full(i.sum(), m)); new[2].append(u[i])
    paint(S, add); T, M, U = np.concatenate([T[keep], *new[0]]), np.concatenate([M[keep], *new[1]]), np.concatenate([U[keep], *new[2]])
    slit = o.difference(o.buffer(-.02).buffer(.021, join_style='mitre')).intersection(box(-40.1, -1e3, -39.9, 0)); in_ = shapely.intersects_xy(slit.buffer(.002), *T.mean(1)[:, :2].T); wide = np.ptp(T[:, :, 0], axis=1) < .03; T, M, U = (v[~(in_ & wide)] for v in (T, M, U)); print('left out in the slits:', int((in_ & wide).sum()), 'triangles')      # there the crossings' own floor lies; two in one plane flicker
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up_ = np.abs(n[:, 2]) <= .3 * np.linalg.norm(n, axis=1) + 1e-9; on = lambda ring: (shapely.distance(ring, shapely.points(T.reshape(-1, 3)[:, :2])).reshape(-1, 3) < .002).all(1); left = ~up_ & ~shapely.contains_xy(o.buffer(.001), *T.mean(1)[:, :2].T) & np.isin(M, ['asphalt', 'sett', 'cubes']) | up_ & (on(o.boundary) | on(o.buffer(.06, join_style='mitre').boundary)); T, M, U = (v[~left] for v in (T, M, U))      # what pave() leaves of make()'s strip under the edge and its upright edges (baixa_cross/rim.py); ours follow, without the slits
    t, k = C.skirt(o, G); k = np.where(k == 'sett', 'asphalt', k); far = ~shapely.intersects_xy(slit.buffer(.08), *t.mean(1)[:, :2].T); t, k = t[far], k[far]; strip = o.buffer(.06, join_style='mitre').difference(o).difference(slit.buffer(.09)); area = (np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2).sum(); print('strip under the edge', len(t), 'triangles,', round(area, 1), 'of', round(strip.area, 1), 'm2'); assert area > .9 * strip.area
    for q in P['others']:
        n = one(Polygon(json.loads((R / f'parts/{q}/place.json').read_text())['outline']).buffer(-.05)); m = shapely.contains_xy(n, *T.mean(1)[:, :2].T); assert not m.any(), (q, int(m.sum()), 'of our floor triangles lie on theirs', T[m].mean(1)[:4].round(2).tolist())
    # Upright edges: a low eye looks through the 2 cm between two floors and over the strip, under the next floor's sheet, down to the pale base (seen 23 December as a white line across the road). One closes our own sheet, one the neighbour's from below
    up_t, up_m = [], []
    for ring, face, top in ((o.boundary, 1, .021), (o.buffer(.06, join_style='mitre').boundary, -1, .017)):
        e = np.concatenate([t[:, [i, (i + 1) % 3]] for i in range(3)]); m = np.tile(k, 3); on = (shapely.distance(ring, shapely.points(e.reshape(-1, 3)[:, :2])).reshape(-1, 2) < .002).all(1) & (np.linalg.norm(e[:, 0, :2] - e[:, 1, :2], axis=1) > .004) & (shapely.distance(ring, shapely.points(e.mean(1)[:, :2])) < .002); e, m = e[on], m[on]
        d = e[:, 1, :2] - e[:, 0, :2]; n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]; inside = shapely.contains_xy(o.buffer(.03), *(e.mean(1)[:, :2] + n * .035).T); flip = inside if face > 0 else ~inside; e[flip] = e[flip][:, ::-1]
        a, b = e[:, 0], e[:, 1]; lo, hi = np.array([0, 0, -.03]), np.array([0, 0, top]); up_t += [np.stack([a + lo, b + lo, b + hi], 1), np.stack([a + lo, b + hi, a + hi], 1)]; up_m += [m, m]; print('upright edge', round(np.linalg.norm(a - b, axis=1).sum()), 'of', round(ring.length), 'm')
    t, k = np.concatenate([t, *up_t]), np.concatenate([k, *up_m]); T, M, U = np.concatenate([T, t]), np.concatenate([M, k]), np.concatenate([U, np.where((np.arange(len(t)) < len(t) - sum(map(len, up_t)))[:, None, None], t[:, :, :2], np.stack([t[:, :, 0] + t[:, :, 1], t[:, :, 2]], -1))])
    np.savez_compressed(W / 'cache/floors.npz', T=T.astype('f4'), M=M, uv=U.astype('f4'))
    (W / 'tex').mkdir(exist_ok=True); [shutil.copy(R / f'parts/aurea/tex/calcada_{a}.webp', W / f'tex/key_{b}.webp') for a, b in ('cb', 'nn')]; again()
    d = json.loads((W / 'place.json').read_text()); d['files'] = ['ground/paint']; (W / 'place.json').write_text(json.dumps(d) + '\n')      # the zebra crossings; without it they are missing online
    (W / 'near.js').write_text("// made by parts/aurea_south/build.py\nexport { addAureaSouth } from './street.js';\n")
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = o.bounds; s = 6; im = Image.new('RGB', (int((x1 - x0 + 4) * s), int((y1 - y0 + 4) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda p: [((x - x0 + 2) * s, (y1 + 2 - y) * s) for x, y, *_ in p]; Z = np.load(W / 'cache/floors.npz'); col = dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0', white='#fff', key='#b0a080', yellow='#e0b020')
    for t, m in zip(Z['T'], Z['M']): d.polygon(q(t), fill=col.get(m, '#c04030'))
    [d.polygon(q(one(g).exterior.coords), fill='#ead0a8', outline='#604020') for g in foot.values() if not g.is_empty]; d.line(q(o.exterior.coords), fill='red', width=2); im.save(W / 'cache/plan.png'); print({k: int((Z['M'] == k).sum()) for k in np.unique(Z['M'])}, im.size)
