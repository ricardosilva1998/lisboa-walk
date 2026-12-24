# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A quick look without Blender: small ray-traced picture of GLB files or building files, with textures, sun, shadow and sky light. For finding mistakes, not for judging the final look.
cd parts/restauradores; uv run -q --with numpy --with mapbox_earcut --with shapely --with pillow --with trimesh --with embreex python peek.py <out.jpg> <view or x,y,z:x,y,z:mm> [--w 960] [--samples 6] floor.glb things.glb eden station ...
A name without .glb is a building file with HOUSE. Views come from views*.json."""
import json, math, pathlib, struct, sys, io, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
ARG = sys.argv[1:]; opt = lambda k, d: int(ARG.pop(ARG.index(k) + 1)) if k in ARG and ARG.index(k) + 1 < len(ARG) else d
wide = opt('--w', 960); samples = opt('--samples', 6); ARG = [a for a in ARG if a not in ('--w', '--samples', '--far')]; out, view, names = ARG[0], ARG[1], ARG[2:]
sys.argv = [sys.argv[0]] + (['--far'] if '--far' in sys.argv else [])
import dry                                                   # stand-ins for Blender's modules
from PIL import Image
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
P, N, UV, C, M, MATS = [], [], [], [], [], []                # triangles: corners, normals, uv (v up), tint, material number
def picture(b): i = Image.open(b).convert('RGB'); i.thumbnail((1024, 1024)); return lin(np.asarray(i, np.float32) / 255)
def quat(q): a, b, c, w = q; return np.array([[1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w)], [2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w)], [2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)]])
def glb(f, spots=None):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}; W = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); w = W[a['type']]; r = np.ndarray((a['count'], w), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or t.itemsize * w, t.itemsize)).astype('f8'); return r / np.iinfo(t).max if a.get('normalized') else r
    base = len(MATS)
    for m in J['materials']:
        q = m['pbrMetallicRoughness']; col = np.array(q.get('baseColorFactor', [1, 1, 1, 1])[:3]); im = None
        if 'baseColorTexture' in q: t = J['textures'][q['baseColorTexture']['index']]; s = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = J['bufferViews'][J['images'][s]['bufferView']]; o = v.get('byteOffset', 0); im = picture(io.BytesIO(B[o:o + v['byteLength']]))
        MATS.append((col, im))
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        far_ = nd.get('matrix')
        if far_ and np.hypot(far_[12] - EYE[0], -far_[14] - EYE[1]) > 70 and not nd['name'].startswith('house'): continue      # small pieces only near the camera
        for p in J['meshes'][nd['mesh']]['primitives']:
            a = p['attributes']; I = acc(p['indices']).astype(int).reshape(-1, 3); R = quat(nd.get('rotation', [0, 0, 0, 1])); X = acc(a['POSITION']) * np.array(nd.get('scale', [1, 1, 1])) @ R.T + np.array(nd.get('translation', [0, 0, 0])); K = acc(a['NORMAL']) @ R.T; G = np.array(nd.get('matrix', np.eye(4).ravel())).reshape(4, 4); X, K = X @ G[:3, :3] + G[3, :3], K @ G[:3, :3]; f = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
            put = [(0, 0, 0, 0)] if spots is None else spots.get(nd['name'].split('_')[0], [])
            for px, py, pz, turn in put: w_ = math.radians(turn); Q = np.array([[math.cos(w_), math.sin(w_), 0], [-math.sin(w_), math.cos(w_), 0], [0, 0, 1]]); P.append((f(X) @ Q + [px, py, pz])[I]); N.append((f(K) @ Q)[I]); UV.append((acc(a['TEXCOORD_0']) * [1, -1] + [0, 1])[I] if 'TEXCOORD_0' in a else np.zeros((len(I), 3, 2))); C.append(acc(a['COLOR_0'])[:, :3][I] if 'COLOR_0' in a else np.ones((len(I), 3, 3))); M.append(np.full(len(I), base + p['material']))
def house(name):
    import importlib, work, paint; mod = importlib.import_module(name); H = mod.HOUSE; tex = {}; K = work.K; K.fuse = lambda m, *a: m; K.text = lambda *a, **k: None      # no lettering without Blender
    looks = {}; m = lambda n, **k: looks.setdefault(n, k); [m(n, img=n) for n in ('ashlar', 'dressed', 'carved')]; m('wine', col=(.105, .016, .02)); m('room', col=(1, 1, 1)); m('lamp', col=(.8, .8, .8)); m('pole', col=(.45, .45, .43)); m('roof', col=(.42, .38, .34)); m('glass', col=(.05, .06, .065)); m('far', col=(1, 1, 1)); H.mats and H.mats(m)
    (ax, ay), (bx, by) = H.a, H.b; l = math.hypot(bx - ax, by - ay); d = ((bx - ax) / l, (by - ay) / l); k = l / H.end
    for _, (f, _) in H.pieces.items():
        for _, q in work.shapes_of(f):
            from mesh import Mesh; v = np.array(q.v, float); t = np.array(q.t, float); w = np.stack([d[1] * v[:, 0] + d[0] * k * v[:, 1] + ax - d[1] * H.back, -d[0] * v[:, 0] + d[1] * k * v[:, 1] + ay + d[0] * H.back, v[:, 2]], 1); soft = np.zeros_like(v)
            tri, mat, sm, face = [], [], [], []
            for i, (g, n, s) in enumerate(zip(q.f, q.m, q.s)):
                for a in range(1, len(g) - 1): tri.append((0, a, a + 1)); face.append(i); mat.append(n); sm.append(s)
            tri, face = np.array(tri), np.array(face); idx = np.array([[q.f[i][j] for j in t_] for i, t_ in zip(face, tri)]); X = w[idx]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); [np.add.at(soft, idx[:, j], n) for j in range(3)]; soft /= np.linalg.norm(soft, axis=1, keepdims=True) + 1e-12; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            x = v[idx]; n0 = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); a = np.abs(n0).argmax(1); mat = np.array(mat); size = np.array([paint.SIZE.get(g, 1.) for g in mat]); u = np.where((a == 0)[:, None, None], x[..., [1, 2]], np.where((a == 1)[:, None, None], x[..., [0, 2]], x[..., [1, 0]])) / size[:, None, None]
            for i in range(len(face)):
                if face[i] in q.uv: u[i] = [q.uv[face[i]][j] for j in tri[i]]
            num = np.empty(len(mat), int)
            for g in set(mat):
                if g not in tex:
                    r = looks.get(g, dict(col=(1, 0, 1))); fs = [p_ / f"{r['img']}_c.webp" for p_ in (pathlib.Path(r.get('tex', HERE / 'tex')), HERE / 'tex', HERE.parent / 'buildings/tex')] if r.get('img') else []; fs = [p_ for p_ in fs if p_.exists()]; tex[g] = len(MATS); MATS.append((np.array(r.get('col', (1, 1, 1))), picture(fs[0]) if fs else None)); (r.get('img') and not fs) and print('no picture for', g)
                num[mat == g] = tex[g]
            P.append(X); N.append(np.where(np.array(sm)[:, None, None], soft[idx], n[:, None])); UV.append(u); C.append(t[idx]); M.append(num)
V = {k: v for f in sorted(HERE.glob('views*.json')) for k, v in json.loads(f.read_text()).items()}; pos, look, mm = V[view][:3] if view in V else (lambda a: ([float(q) for q in a[0].split(',')], [float(q) for q in a[1].split(',')], float(a[2]) if len(a) > 2 else 28))(view.split(':')); EYE = pos
for n in names: glb(HERE / n, json.loads((HERE / 'data/things.json').read_text())['spots']) if n == 'stock.glb' else glb(HERE / n if (HERE / n).exists() else n) if n.endswith('.glb') else house(n)
t0 = time.time(); P, N, UV, C, M = (np.concatenate(a) for a in (P, N, UV, C, M)); import trimesh

scene = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), process=False), scale_to_box=False); h = wide * 2 // 3; pos = np.array(pos); f = np.array(look) - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
x, y = np.meshgrid((np.arange(wide) + .5 - wide / 2) / wide * 36 / mm, -(np.arange(h) + .5 - h / 2) / wide * 36 / mm); D = f + r * x[..., None] + u * y[..., None]; D = (D / np.linalg.norm(D, axis=2, keepdims=True)).reshape(-1, 3); O = np.broadcast_to(pos, D.shape); SUN = np.array([-.766, -.025, .643]); SUN /= np.linalg.norm(SUN); sky = lambda d: np.stack([.62 - .2 * d[:, 2], .72 - .2 * d[:, 2], .90 - .15 * d[:, 2]], 1) * .9
img = sky(D); hit = scene.intersects_first(O, D)
for _ in range(6):                                           # faces seen from behind are left out, as in the browser
    i = np.flatnonzero(hit >= 0); n = np.cross(P[hit[i], 1] - P[hit[i], 0], P[hit[i], 2] - P[hit[i], 0]); b = i[(n * D[i]).sum(1) > 0]
    if not len(b): break
    n = np.cross(P[hit[b], 1] - P[hit[b], 0], P[hit[b], 2] - P[hit[b], 0]); t = ((P[hit[b], 0] - O[b]) * n).sum(1) / (n * D[b]).sum(1); O = O.copy(); O[b] += D[b] * (t[:, None] + 1e-3); hit[b] = scene.intersects_first(O[b], D[b])
i = np.flatnonzero(hit >= 0); T = hit[i]; a, e1, e2 = P[T, 0], P[T, 1] - P[T, 0], P[T, 2] - P[T, 0]; n = np.cross(e1, e2); t = ((a - O[i]) * n).sum(1) / (n * D[i]).sum(1); X = O[i] + D[i] * t[:, None]; w = X - a; d11, d12, d22, d1, d2 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1), (w * e1).sum(1), (w * e2).sum(1); q = d11 * d22 - d12 ** 2 + 1e-20; s1, s2 = (d22 * d1 - d12 * d2) / q, (d11 * d2 - d12 * d1) / q; B = np.stack([1 - s1 - s2, s1, s2], 1)[..., None]
nn = (N[T] * B).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; g = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-20); uv = (UV[T] * B).sum(1); col = (C[T] * B).sum(1); dist = np.linalg.norm(X - pos, axis=1)
for k, (c, im) in enumerate(MATS):
    m = M[T] == k
    if not m.any(): continue
    if im is not None:
        hh, ww = im.shape[:2]; U = uv[m]; small = im.reshape(hh // 16, 16, ww // 16, 16, 3).mean((1, 3)) if hh == ww and hh % 16 == 0 else im; k2 = np.clip(dist[m] / 60, 0, 1)[:, None]; s = lambda p: p[((1 - U[:, 1]) % 1 * p.shape[0]).astype(int) % p.shape[0], (U[:, 0] % 1 * p.shape[1]).astype(int) % p.shape[1]]; col[m] *= s(im) * (1 - k2) + s(small) * k2
    col[m] *= c
S = X + g * .004; lit = np.clip(nn @ SUN, 0, 1) * (g @ SUN > 0); m = lit > 0; lit[m] *= ~scene.intersects_any(S[m], np.broadcast_to(SUN, S[m].shape)); rng = np.random.default_rng(1); amb = np.zeros((len(i), 3))
for _ in range(samples): v = rng.normal(size=(len(i), 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); v += nn * 1.001; v /= np.linalg.norm(v, axis=1, keepdims=True); no = scene.intersects_any(S, v); amb += np.where(no[:, None], [.20, .19, .17], sky(v) * (v[:, 2:] > -.05) + [.10, .10, .10]) / samples
full = np.zeros((h * wide, 7)); full[i] = np.c_[amb, nn, dist]; full = full.reshape(h, wide, 7); s0, w0 = np.zeros((h, wide, 3)), np.zeros((h, wide, 1))
for a in range(-3, 4):                                       # calm the grain of the sky light, only between points of one surface
    for b in range(-3, 4): q = np.roll(full, (a, b), (0, 1)); k = ((q[..., 3:6] * full[..., 3:6]).sum(2) > .93) & (np.abs(q[..., 6] - full[..., 6]) < .03 * full[..., 6]); s0 += q[..., :3] * k[..., None]; w0 += k[..., None]
amb = (s0 / np.maximum(w0, 1)).reshape(-1, 3)[i]
img[i] = col * (lit[:, None] * np.array([3.0, 2.75, 2.35]) + amb * 1.35); img = img.reshape(h, wide, 3); img = np.where(img < 0, 0, img) * 1.05; img = img * (2.51 * img + .03) / (img * (2.43 * img + .59) + .14); img = np.clip(img, 0, 1) ** (1 / 2.2); Image.fromarray((img * 255).astype('u1')).save(out, quality=90); print(out, len(P), 'triangles', round(time.time() - t0, 1), 's')
