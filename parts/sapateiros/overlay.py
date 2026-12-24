# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lay the model over a photo in seconds, without Blender (idea: parts/south/overlay.py): a stand-in for bpy, a small z-buffer, the edges in cyan. The street is level here, as the photos were solved (street.PHOTO).
uv run -q --with numpy --with scipy --with pillow python parts/sapateiros/overlay.py <photo> <out folder outside the project> [--units C,A,W1] [--crop x0,y0,x1,y1] [--wide 1800]   -> <photo>-edges.jpg, <photo>-model.png
--points: only the numbers, distance in pixels and metres between measured points of 1016 and 1025 and the same points of the model."""
import argparse, json, math, pathlib, sys, types
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
class Any:
    def __getattr__(s, k): return Any()
    def __call__(s, *a, **k): return Any()
class Mat:
    def __init__(s, m): s.m = np.array(m, float)
    def __matmul__(s, o): return Mat(s.m @ o.m)
    @staticmethod
    def Translation(t): m = np.eye(4); m[:3, 3] = t; return Mat(m)
    @staticmethod
    def Rotation(a, n, ax): m = np.eye(4); m[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; return Mat(m)
    @staticmethod
    def Diagonal(d): return Mat(np.diag(d))
    @property
    def translation(s): return types.SimpleNamespace(**dict(zip('xyz', s.m[:3, 3])))
def fake(name, **k): m = types.ModuleType(name); m.__getattr__ = lambda a: Any(); m.__path__ = []; vars(m).update(k); sys.modules[name] = m
fake('bpy'); fake('mathutils', Matrix=Mat); fake('mathutils.bvhtree', BVHTree=None)
import cameras as C, street as S; S.PHOTO = True
import base
sys.modules['kit'].lettering = lambda m, s, y, z, size, o, mat, *a, **k: base.box(m, o, o + .02, -.5, .5, 0, 1, mat)
REFS = HERE.parents[1] / 'reference/refs'; CAMS = {**json.loads((HERE / 'cache/solved.json').read_text())['cameras'], **json.loads((HERE / 'cache/front.json').read_text())['cams']}
def photo(n):
    f = next(f for f in (REFS / f'{n}_3840.jpg', REFS / f'{n}.jpg') if f.exists()); return Image.open(f).convert('RGB')
def world(units):
    """[(unit, frame, dz)] -> vertices, triangles, colours"""
    V, F, K = [], [], []; n = 0
    for u, fr, dz in units:
        m = u.flat(); v = (np.c_[np.array(m.v, float), np.ones(len(m.v))] @ base.FRAME[fr].m.T)[:, :3] + (0, 0, dz)
        for f, c in zip(m.f, m.m): F += [(n + f[0], n + f[i], n + f[i + 1]) for i in range(1, len(f) - 1)]; K += [base.COL[c]] * (len(f) - 2)
        V.append(v); n += len(v)
    return np.vstack(V), np.array(F), np.array(K)
def draw(n, units, wide, crop=None):
    ph = photo(n); wh = ph.size; c = CAMS[str(n)]; box = crop or (0, 0, *wh); box = (max(box[0], 0), max(box[1], 0), min(box[2], wh[0]), min(box[3], wh[1])); s = wide / (box[2] - box[0]); high = round((box[3] - box[1]) * s); assert 0 < wide * high < 9e6, ('picture too large', wide, high); V, F, K = world(units); fw = np.array([math.sin(c[3]) * math.cos(c[4]), math.cos(c[3]) * math.cos(c[4]), math.sin(c[4])]); d = (V - c[:3]) @ fw
    ok = (d[F] > .3).all(1); F, K = F[ok], K[ok]; U = (C.proj(c, np.where(d[:, None] > .1, V, np.array(c[:3]) + fw), wh) - box[:2]) * s
    nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); L = np.linalg.norm(nn, axis=1) + 1e-12; nn /= L[:, None]; away = ((V[F[:, 0]] - c[:3]) * nn).sum(1) > 0; col = K ** .5 * (.45 + .55 * np.abs(nn @ np.array([.35, -.45, .82])))[:, None]; col[away] = (1, 0, 1)
    Z = np.full((high, wide), 1e9); I = np.full((high, wide), -1)
    P = U[F]; lo = np.maximum(np.floor(P.min(1)), 0).astype(int); hi = np.minimum(np.ceil(P.max(1)), (wide - 1, high - 1)).astype(int); W = 1 / d[F]; area = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0])
    for i in np.where((hi >= lo).all(1) & (np.abs(area) > 1e-3))[0]:
        x0, y0 = lo[i]; x1, y1 = hi[i]; X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); a, b, e = P[i]
        u = ((b[0] - X) * (e[1] - Y) - (b[1] - Y) * (e[0] - X)) / area[i]; v = ((e[0] - X) * (a[1] - Y) - (e[1] - Y) * (a[0] - X)) / area[i]; w = 1 - u - v; q = (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9)
        if q.any(): z = 1 / np.maximum(u * W[i, 0] + v * W[i, 1] + w * W[i, 2], 1e-9); T = np.s_[y0:y1 + 1, x0:x1 + 1]; q &= z < Z[T] - 1e-4; Z[T][q] = z[q]; I[T][q] = i
    img = np.vstack([col, [(.75, .85, .95)]])[I]; nm = np.vstack([nn, [(0, 0, 0)]])[I]; e = np.zeros(I.shape, bool); inv = 1 / Z
    for ax in (0, 1):
        cut = lambda a, b: tuple(slice(a, b) if i == ax else slice(None) for i in (0, 1)); e[cut(0, -1)] |= (np.abs(np.diff(nm, axis=ax)).sum(-1) > .5) | (np.abs(np.diff(img, axis=ax)).sum(-1) > .35); e[cut(0, -2)] |= np.abs(np.diff(inv, 2, axis=ax)) / inv[cut(1, -1)] > .004
    o = np.asarray(ph.resize((wide, high), 3, box=box)).copy(); o[e] = (0, 255, 255); return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), Image.fromarray(o)
def units(which):
    import cinema, arch_south
    if set(which) - {"C", "A"}: import rows, ground
    U = {}
    if 'C' in which: U['C'] = (cinema.cinema(), 'W', S.lift(*S.HOUSES['W1']['y']))
    if 'A' in which: U['A'] = (arch_south.arch(), 'A', 0)
    for k, h in S.HOUSES.items():
        if k in which: U[k] = (rows.house(k), h['side'], S.lift(*h['y']))
    if 'G' in which: U['G'] = (ground.ground(), 'G', 0)
    if 'L' in which: U['L'] = (ground.lanterns(), 'G', 0)
    return U
def errors():
    """Every point measured in 1016 and 1025 against the same point of the model, from the numbers in street.py."""
    A = S.ARCH; H = S.HOUSES; sl, s2 = A['slab'], A['slab2']; L = {f'{s}{i + 1}': l for s in 'EW' for i, l in enumerate([l for l in S.LAMPS if l[0] == s])}; P0 = C.V(json.loads((HERE / 'cache/solved.json').read_text())['measures'])
    v = C.V({**P0, **dict(yr=S.Y0, W0=S.WX, E0=S.EX, Es=S.DE, Ws=S.DW, yL=A['field'][0], yR=A['field'][1], jL=A['jamb'][0], jR=A['jamb'][1], pL=A['portal'][0], pR=A['portal'][1], zc=A['crown'], zi0=A['impost'][0], zi1=A['impost'][1], ze=15.09, zy=14.62, w0=A['win'][0], w1=A['win'][1], zw=A['win'][3], e0=A['ears'][0], e1=A['ears'][1], u0=A['upper'][0], u1=A['upper'][1], zu=A['upper'][3], v0=A['upears'][0], v1=A['upears'][1], st=sl[3], sb=sl[2], s0=sl[0], s1=sl[1], ds=sl[4], rl=sl[3] + A['rail'], tt=s2[3], tb=s2[2], t0=s2[0], t1=s2[1], du=s2[4], ru=s2[3] + A['rail'], g=S.FLAT[-2][1], f0=S.PASS['front'][0], f1=S.PASS['front'][1], fc=S.PASS['front'][3])})
    for k, n in (('E1', 'E1'), ('E2', 'E2'), ('L1', 'W1'), ('L2', 'W2')): s, y, r, z = L[n]; v[k + 'x'], v[k + 'y'], v[k + 'z'] = (S.ex(y) - r if s == 'E' else S.wx(y) + r), y, z + .27
    v.update(jE1=H['E1']['y'][1], jE2=H['E2']['y'][1], jW1=H['W1']['y'][1], jW2=H['W2']['y'][1]); P = C.points(v); side = lambda s, y: ((S.wx if s == 'W' else S.ex)(y), y, None)
    P.update({f'E{100 + i}': side('E', y) for i, y in enumerate(H['E2']['bays'])}); P.update({f'E{110 + i}': side('E', y) for i, y in enumerate(H['E3']['bays'] + H['E4']['bays'])}); P.update({f'W{i + 1}': side('W', y) for i, y in enumerate(H['W2']['bays'])})
    for n in (1016, 1025):
        c = CAMS[str(n)]; wh = C.D[n][0]; R = []
        for k, a, b in C.D[n][4]:
            if k in ('urn', 'king', 'road', 'corner', 'E3', 'L3', 'f0', 'f1', 'fc', *(('jL', 'jR', 'crown', 'gl') if n == 1025 else ())): continue          # not ours, or not measured well enough; the study has the arch 0.6 m nearer to 1025 (y -111.9), our seam is fixed at -112.5
            X = P[k]; d = math.hypot(X[0] - c[0], X[1] - c[1])
            if X[2] is None: q = C.proj(c, [(*X[:2], 0.), (*X[:2], 15.)], wh); e = [q[0][0] + (b - q[0][1]) / (q[1][1] - q[0][1]) * (q[1][0] - q[0][0]) - a]
            else: q = C.proj(c, X, wh); e = [q[i] - w for i, w in enumerate((a, b)) if w is not None]
            R += [(k, float(x), float(x) * d / c[6]) for x in e]
        px = np.array([r[1] for r in R]); m = np.array([r[2] for r in R]); print(n, len(R), 'values; mean', round(float(np.abs(px).mean()), 1), 'px, worst', round(float(np.abs(px).max()), 1), 'px; across the view mean', round(float(np.abs(m).mean()), 3), 'm, worst', round(float(np.abs(m).max()), 3), 'm'); print('   over 6 px:', [(k, round(x, 1), round(y, 2)) for k, x, y in R if abs(x) > 6])
if __name__ == '__main__':
    if '--points' in sys.argv: sys.exit(errors())
    a = argparse.ArgumentParser(); a.add_argument('photo'); a.add_argument('out', type=pathlib.Path); a.add_argument('--units', default='C,A,W1,W2,W3,W4,E1,E2,E3,E4,G,L'); a.add_argument('--crop'); a.add_argument('--wide', type=int, default=1800); o = a.parse_args()
    assert HERE.parents[1] not in o.out.resolve().parents, 'photos stay out of the project: give a scratch folder'
    w = o.units.split(','); U = {'C': None}
    if w == ['C']: import cinema; U = {'C': (cinema.cinema(), 'W', 0)}
    else: U = units(w)
    print({k: base.kit.tally([u[0]]) for k, u in U.items()}, 'together', base.kit.tally([u[0] for u in U.values()])); r, e = draw(o.photo, U.values(), o.wide, o.crop and tuple(map(float, o.crop.split(',')))); r.save(o.out / f'{o.photo}-model.png'); e.save(o.out / f'{o.photo}-edges.jpg', quality=92)
