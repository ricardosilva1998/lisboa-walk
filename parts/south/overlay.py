# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Check the model against a photo in seconds, without Blender: the build code runs with a stand-in for bpy, a small z-buffer finds the edges and draws them over the photo.
uv run --with numpy --with pillow python parts/south/overlay.py <photo> <out folder> [--units A,S2] [--crop x0,y0,x1,y1] [--wide 1800]   -> <photo>-edges.jpg and <photo>-model.png. Pictures go to a scratch folder, never into the project."""
import argparse, contextlib, io, math, pathlib, sys, types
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
    @property
    def translation(s): return types.SimpleNamespace(**dict(zip('xyz', s.m[:3, 3])))
def fake(name, **k): m = types.ModuleType(name); m.__getattr__ = lambda a: Any(); m.__path__ = []; vars(m).update(k); sys.modules[name] = m
fake('bpy'); fake('mathutils', Matrix=Mat); fake('mathutils.bvhtree', BVHTree=None)
import cameras as C, kit, arch, houses, hotel
kit.lettering = lambda m, s, y, z, size, o, mat, *a, **k: kit.box(m, o, o + .02, -.5, .5, 0, 1, mat)      # letters() stretches it to the size of the real word
def clip(mesh, z):
    out = kit.Mesh()
    for f in mesh.f:
        P = [mesh.v[i] for i in f]; Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            if a[2] >= z: Q.append(a)
            if (a[2] >= z) != (b[2] >= z): t = (z - a[2]) / (b[2] - a[2]); Q.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
        if len(Q) > 2: out.add(Q, [list(range(len(Q)))], mesh.m[0])
    return out
arch.clipped = clip                                             # the real one needs bmesh
# cameras solved in this round: 1020 on S2, S3 and the arch (3.2 px rms); 1193 on S2 to S4 with lens distortion and shifted centre, last two numbers (2.2 px rms)
EXTRA = {1020: ((3840, 2880), [.628279813, -75.3953687, 2.36355171, -.00460879962, .179835745, -.00555509486, 25.6289059, 0, 0]),
         1193: ((3840, 1817), [32.7885668, -60.7451638, 1.96548153, -1.12113252, .155451527, .00390483923, 27.5318202, -.0354258107, 83.5564604]),
         # the hotel's three photos solved together (4 px rms), shifted centre: up and down, then sideways; 1151 is a crop
         1139: ((1920, 1502), [16.5194, -70.6718, 1.8595, 0.698727, 0.152731, -0.007412, 58.6440, 0, 106.88, 8.17]),
         1140: ((3840, 2880), [23.0098, -89.4398, 1.6246, 0.838539, 0.402573, -0.048736, 31.3464, 0, -35.96, 63.78]),
         1151: ((1920, 3144), [12.5984, -54.6026, 1.7095, 0.638387, 0.140724, -0.001982, 97.4427, 0, 22.87, -87.23])}
def camera(n):
    if n in EXTRA: wh, q = EXTRA[n]; q = np.array(q)
    else:
        with contextlib.redirect_stdout(io.StringIO()): q, wh = C.solve(n)
        q = np.r_[q, 0, 0]
    def proj(P): c = np.array(wh) / 2; p = C.proj(q[:7], P, wh) - c; f = q[6] * max(wh) / 36; return p * (1 + q[7] * (p ** 2).sum(1, keepdims=True) / f ** 2) + c + (q[9] if len(q) > 9 else 0, q[8])
    return q, wh, proj
GREY = dict(plaster=.62, stone=.55, field=.35, clay=.28, white=.8, green=.08, iron=.1, lead=.22, pane=.12, floor=.3, dark=.12, far=.47, lilac=.45, black=.08)
def draw(n, meshes, wide, box=None):
    q, wh, proj = camera(n); box = box or (0, 0, *wh); s = wide / (box[2] - box[0]); high = round((box[3] - box[1]) * s); Z = np.full((high, wide), 1e9); I = np.full((high, wide), -1); N, col = [], []
    h, p = q[3], q[4]; fw = np.array([math.sin(h) * math.cos(p), -math.cos(h) * math.cos(p), math.sin(p)]); sun = np.array([.26, .77, .58])
    for m in meshes:
        v = (np.c_[np.array(m.v, float), np.ones(len(m.v))] @ kit.FRONT.m.T)[:, :3]; d = (v - q[:3]) @ fw; u = (proj(np.where(d[:, None] > .5, v, q[:3] + fw)) - box[:2]) * s
        for f, mat in zip(m.f, m.m):
            if mat == 'shopglass' or d[f].min() < .5: continue
            a = v[f[0]]; nn = sum(np.cross(v[f[i]] - a, v[f[i + 1]] - a) for i in range(1, len(f) - 1)); l = np.linalg.norm(nn)
            if l < 1e-12: continue
            P = u[f]; x0, y0 = np.maximum(np.floor(P.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int), (wide - 1, high - 1))
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); inside = np.zeros(X.shape, bool)
            for A, B in zip(P, np.roll(P, -1, 0)):              # even-odd rule, so faces need not be convex
                if A[1] != B[1]: inside ^= ((A[1] > Y) != (B[1] > Y)) & (X < (B[0] - A[0]) * (Y - A[1]) / (B[1] - A[1]) + A[0])
            if not inside.any(): continue
            c = np.linalg.lstsq(np.c_[P, np.ones(len(P))], 1 / d[f], rcond=None)[0]; z = 1 / np.maximum(c[0] * X + c[1] * Y + c[2], 1e-6); S = np.s_[y0:y1 + 1, x0:x1 + 1]; w = inside & (z < Z[S] - 1e-4); Z[S][w] = z[w]; I[S][w] = len(N)
            N.append(nn / l); away = nn @ (a - q[:3]) > 0; col.append((1, 0, 1) if away else (GREY.get(mat, .5) * (.35 + .65 * max(0, nn @ sun / l)),) * 3)     # magenta: the back of a face shows
    img = np.array(col + [(.55, .7, .95)])[I]; nm = np.array(N + [(0, 0, 0)])[I]; e = np.zeros(I.shape, bool); inv = 1 / Z
    for ax in (0, 1):
        cut = lambda a, b: tuple(slice(a, b) if i == ax else slice(None) for i in (0, 1)); e[cut(0, -1)] |= (np.abs(np.diff(nm, axis=ax)).sum(-1) > .25) | (np.abs(np.diff(img, axis=ax)).sum(-1) > .12); e[cut(0, -2)] |= np.abs(np.diff(inv, 2, axis=ax)) / inv[cut(1, -1)] > .0025
    f = next(f for f in (C.REFS / f'{n}_3840.jpg', C.REFS / f'{n:03d}.jpg') if f.exists()); ph = Image.open(f).convert('RGB'); k = ph.width / wh[0]; o = np.asarray(ph.resize((wide, high), 3, box=tuple(b * k for b in box))).copy(); o[e] = (0, 255, 255)
    return Image.fromarray((np.clip(img, 0, 1) ** .6 * 255).astype(np.uint8)), Image.fromarray(o)
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('photo', type=int); a.add_argument('out', type=pathlib.Path); a.add_argument('--units', default='W,S4,S3,A,S2,S1,H,L'); a.add_argument('--crop'); a.add_argument('--wide', type=int, default=1800); o = a.parse_args()
    assert HERE.parents[1] not in o.out.resolve().parents, 'photos stay out of the project: give a scratch folder'
    U = {k: hotel.hotel() if k == 'H' else houses.aurea() if k == 'R' else houses.house(k) for k in o.units.split(',') if k != 'A'}; M = [u.flat() for u in U.values()] + (list(arch.build_arch().values()) if 'A' in o.units.split(',') else []); kit.np.seterr(all='ignore'); print({k: kit.tally([u]) for k, u in U.items()}, 'S1 to S4 stored, drawn', kit.tally([u for k, u in U.items() if k[0] == 'S']))
    r, e = draw(o.photo, M, o.wide, o.crop and tuple(map(float, o.crop.split(',')))); r.save(o.out / f'{o.photo}-model.png'); e.save(o.out / f'{o.photo}-edges.jpg', quality=92)
