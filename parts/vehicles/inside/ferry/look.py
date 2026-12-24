# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick pictures of an inside.glb without browser and Blender: our own light, the walk's film curve. Close to the page, not the same; faces seen from behind are MAGENTA.
    uv run -q --with numpy --with pillow --with trimesh --with embreex python parts/vehicles/inside/ferry/look.py <vehicle> <folder> [name,name] [fine]      views: shots.json, as in view.mjs"""
import io, json, math, pathlib, struct, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT / 'tools')); import guard
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector; import trimesh
def read(path):
    """-> corners, triangles, normals, uv, corner colours, material number per triangle, materials with pictures; everything in the frame of the file"""
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: 'f4', 5120: 'i1', 5121: 'u1', 5123: 'u2', 5125: 'u4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def acc(i):
        a = J['accessors'][i]; w = J['bufferViews'][a['bufferView']]; t, k = np.dtype(T[a['componentType']]), K[a['type']]; o = w.get('byteOffset', 0) + a.get('byteOffset', 0); st = w.get('byteStride') or t.itemsize * k; v = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o, count=st * (a['count'] - 1) + t.itemsize * k), (a['count'], t.itemsize * k), (st, 1)).copy().view(t).reshape(a['count'], k); return v / {'i1': 127., 'u1': 255., 'u2': 65535.}[t.str[1:]] if a.get('normalized') else v
    img = lambda t: np.asarray(Image.open(io.BytesIO(B[(w := J['bufferViews'][J['images'][J['textures'][t['index']].get('source', J['textures'][t['index']].get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]['bufferView']])['byteOffset']:][:w['byteLength']])).convert('RGBA'), np.float32) / 255
    M = []
    for m in J['materials']:
        p = m['pbrMetallicRoughness']; c = img(p['baseColorTexture']) if 'baseColorTexture' in p else None
        if c is not None: c[..., :3] **= 2.2
        M.append(dict(name=m['name'], c=c, f=np.array(p.get('baseColorFactor', [1, 1, 1, 1])), orm=img(p['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in p else None, n=img(m['normalTexture']) if 'normalTexture' in m else None, s=m.get('normalTexture', {}).get('scale', 1), r=p.get('roughnessFactor', 1), blend=m.get('alphaMode') == 'BLEND'))
    out, k = [[] for _ in range(6)], 0
    def walk(i, W):
        nonlocal k; nd = J['nodes'][i]; m = np.eye(4)
        if 'rotation' in nd: x, y, z, w = nd['rotation']; m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        if 'translation' in nd: m[:3, 3] = nd['translation']
        W = W @ m
        for p in J['meshes'][nd['mesh']]['primitives'] if 'mesh' in nd else ():
            a = p['attributes']; v = acc(a['POSITION']) @ W[:3, :3].T + W[:3, 3]; c = len(v); col = np.repeat(acc(a['TEXCOORD_1'])[:, :1], 3, 1) if 'TEXCOORD_1' in a else np.ones((c, 3)); f = acc(p['indices']).reshape(-1, 3).astype(int)
            for o, q in zip(out, (v, f + k, acc(a['NORMAL'])[:, :3] @ W[:3, :3].T, acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((c, 2)), col, np.full(len(f), p['material']))): o.append(q)
            k += c
        for q in nd.get('children', ()): walk(q, W)
    for i in J['scenes'][0]['nodes']: walk(i, np.eye(4))
    return (*map(np.concatenate, out), M)
SKY_LIGHT = 1.0
def sky(d): z = np.clip(d[:, 1:2], 0, 1); return SKY_LIGHT * (np.array([.62, .74, .90]) * (1 - z ** .5) + np.array([.14, .28, .62]) * z ** .5)
WAVES = [(6.1, .3, 0), (4.3, .9, 2), (2.9, -.4, 4), (2.1, .6, 1), (1.4, 1.2, 5), (1.1, -.1, 3), (.7, .8, 2.2), (.53, -.7, .4), (.37, .35, 1.9), (.24, 1.4, 3.3)]
def outside(o, d):
    c = sky(d); a = np.arctan2(d[:, 0], -d[:, 2]); hill = .032 + .014 * np.sin(a * 5 + 1) + .007 * np.sin(a * 13) + .002 * np.sin(a * 60); h = d[:, 1] < hill; c[h] = [.23, .29, .33]; w = d[:, 1] < -.002
    if w.any():
        t = (o[w, 1] + .35) / -d[w, 1]; x, y = o[w, 0] + t * d[w, 0], o[w, 2] + t * d[w, 2]; k = np.minimum(1, 25 / t); n = np.c_[0 * x, 0 * x + 1, 0 * x]
        for j, (wl, an, ph) in enumerate(WAVES): q = 2 * np.pi / wl * (x * np.cos(an) + y * np.sin(an)) + ph + .8 * np.sin(x * .13 * (j + 2) + y * .09); q = .055 * np.minimum(1, 12 * wl / t) * np.cos(q); n[:, 0] += q * np.cos(an); n[:, 2] += q * np.sin(an)
        n /= np.linalg.norm(n, axis=1)[:, None]; r = d[w] - 2 * (d[w] * n).sum(1)[:, None] * n; r[:, 1] = np.abs(r[:, 1]); f = .02 + .98 * (1 - np.clip(-(d[w] * n).sum(1), 0, 1)) ** 5; c[w] = f[:, None] * sky(r) + np.array([.035, .060, .055])
    return c
def tap(P, u, wrap=False):
    h, w = P.shape[:2]; x, y = np.clip(u[:, 0] * w - .5, 0, w - 1.001), np.clip(u[:, 1] * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (P[j, i] * (1 - a) + P[j, i + 1] * a) * (1 - b) + (P[j + 1, i] * (1 - a) + P[j + 1, i + 1] * a) * b
class Look:
    def __init__(s, *files, course=205):
        V, k, s.M = [[] for _ in range(6)], 0, []
        for p in files:
            v, f, n, u, c, m, M = read(p)
            for o, q in zip(V, (v, f + k, n, u, c, m + len(s.M))): o.append(q)
            k += len(v); s.M += M
        s.v, s.f, s.n, s.u, s.c, s.m = map(np.concatenate, V); s.R = RayMeshIntersector(trimesh.Trimesh(s.v, s.f, process=False)); s.e1, s.e2 = s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]; s.g = np.cross(s.e1, s.e2); s.g /= np.maximum(np.linalg.norm(s.g, axis=1, keepdims=True), 1e-15); a, b = s.u[s.f[:, 1]] - s.u[s.f[:, 0]], s.u[s.f[:, 2]] - s.u[s.f[:, 0]]; det = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]; ok = np.abs(det) > 1e-14; det = np.where(ok, det, 1); s.T = (s.e1 * b[:, 1:] - s.e2 * a[:, 1:]) / det[:, None]; s.B = (s.e2 * a[:, :1] - s.e1 * b[:, :1]) / det[:, None]
        for q in (s.T, s.B): q[~ok] = 0; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
        t = np.array(json.load(open(ROOT / 'layout.json'))['sun']['to_sun_xyz']); a = math.radians(course); t = np.array([t[0], t[2], -t[1]]); s.sun = np.array([t[0] * math.cos(a) + t[2] * math.sin(a), t[1], -t[0] * math.sin(a) + t[2] * math.cos(a)]); s.sun /= np.linalg.norm(s.sun); s.lut = np.frombuffer((ROOT / 'parts/sky/agx.bin').read_bytes(), '<f2').reshape(48, 48, 48, 4).astype(np.float32); s.blend, s.lampy = np.array([m['blend'] for m in s.M]), np.array([m['name'].startswith('lamp') for m in s.M])
    def shine(s, o, d, deep=0):
        col, left, idx, o = np.zeros((len(o), 3)), np.ones(len(o)), np.arange(len(o)), o.copy()
        for hop in range(8):
            if not len(idx): break
            t = s.R.intersects_first(o[idx], d[idx]); q = t < 0; col[idx[q]] += left[idx[q], None] * outside(o[idx[q]], d[idx[q]]); idx, t = idx[~q], t[~q]
            if not len(idx): break
            A, g, di = s.v[s.f[t, 0]], s.g[t], d[idx]; dn = (di * g).sum(1); p = o[idx] + (((A - o[idx]) * g).sum(1) / np.where(np.abs(dn) < 1e-12, 1e-12, dn))[:, None] * di; e0, e1, r = s.e1[t], s.e2[t], p - A; a, b, c, x, y = [(i * j).sum(1) for i, j in ((e0, e0), (e0, e1), (e1, e1), (r, e0), (r, e1))]; den = np.maximum(a * c - b * b, 1e-18); w1, w2 = (c * x - b * y) / den, (a * y - b * x) / den; w = np.c_[1 - w1 - w2, w1, w2][..., None]
            N = (s.n[s.f[t]] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); u = (s.u[s.f[t]] * w).sum(1); share = np.clip((s.c[s.f[t]] * w).sum(1), 0, 1); mt = s.m[t]; base, al, rough, metal = np.zeros((len(t), 3)), np.ones(len(t)), np.full(len(t), .4), np.zeros(len(t))
            for k in np.unique(mt):
                M, z = s.M[k], mt == k; q = tap(M['c'], u[z]) if M['c'] is not None else np.ones((z.sum(), 4)); base[z] = q[:, :3] * M['f'][:3]; al[z] = q[:, 3] * M['f'][3] if M['blend'] else 1; rough[z] = M['r']
                if M['orm'] is not None: q = tap(M['orm'], u[z]); rough[z], metal[z] = q[:, 1], q[:, 2]
                if M['n'] is not None: q = (tap(M['n'], u[z])[:, :3] * 2 - 1) * M['s']; N[z] += s.T[t[z]] * q[:, :1] - s.B[t[z]] * q[:, 1:2] * -1
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); gl = s.blend[mt]; back = (dn > 1e-5) & ~gl; N = np.where((gl & (dn > 0))[:, None], -N, N)
            lit = np.clip(N @ s.sun, 0, 1) * ~gl; y = lit > .001
            if y.any() and deep < 2:
                po, live = p[y] + g[y] * 3e-3, np.arange(y.sum()); hid = np.zeros(len(live), bool)
                for _ in range(4):
                    z = s.R.intersects_first(po[live], np.tile(s.sun, (len(live), 1))); ob = z >= 0; tr = ob & s.blend[s.m[z]]; hid[live[ob & ~tr]] = True; live, z = live[tr], z[tr]
                    if not len(live): break
                    po[live] += s.sun * (((s.v[s.f[z, 0]] - po[live]) * s.g[z]).sum(1) / (s.g[z] @ s.sun) + 2e-3)[:, None]
                lit[y] *= ~hid
            amb = np.array([.31, .29, .26]) * (.5 - .5 * N[:, 1:2]) + np.array([.36, .46, .62]) * (.5 + .5 * N[:, 1:2]); E = 1.34 * lit[:, None] * np.array([1, .95, .87]) * 1 + amb * share
            rf = di - 2 * (di * N).sum(1)[:, None] * N; F = .04 + .96 * (1 - np.clip(-(di * N).sum(1), 0, 1)) ** 5; spec = np.zeros_like(base) + sky(np.abs(rf)) * share * .7
            if deep == 0 and hop < 2:
                j = (rough < .55) & ~back
                if j.any(): z = np.random.default_rng(hop); rr = rf[j] + z.normal(size=(j.sum(), 3)) * rough[j, None] ** 2 * .45; rr /= np.linalg.norm(rr, axis=1, keepdims=True); real = np.minimum(s.shine(p[j] + N[j] * 4e-3, rr, 1), .9); spec[j] = real * PAGE_REFLECTS + spec[j] * (1 - PAGE_REFLECTS)
            f0 = (F * (1 - .8 * rough))[:, None] * (1 - metal[:, None]) + base * metal[:, None]; C = base * (1 - metal[:, None]) * E + f0 * spec; C[s.lampy[mt]] = [1.25, 1.2, 1.08]; C[back] = (4, 0, 4) if not deep else 0; col[idx] += left[idx, None] * np.where(gl[:, None], f0 * spec + base * al[:, None] * amb, C); left[idx] *= np.where(gl, 1 - al, 0); o[idx] = p + di * 1.5e-3; idx = idx[gl]
        return col
    def shot(s, eye, look, fov, W=1280, H=800, S=1, ev=.35):
        eye = np.array(eye, float)
        if len(look) == 3: fw = np.array(look, float) - eye
        else: a, b = math.radians(look[0]), math.radians(look[1]); fw = np.array([-math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b)])
        fw /= np.linalg.norm(fw); r = np.cross(fw, (0, 1, 0)); r /= np.linalg.norm(r); up = np.cross(r, fw); x, y = np.meshgrid((np.arange(W * S) + .5) / W / S * 2 - 1, 1 - (np.arange(H * S) + .5) / H / S * 2); k = math.tan(math.radians(fov / 2)); D = fw + x.reshape(-1, 1) * k * W / H * r + y.reshape(-1, 1) * k * up; D /= np.linalg.norm(D, axis=1, keepdims=True)
        I = np.concatenate([s.shine(np.tile(eye, (len(q), 1)), q) for q in np.array_split(D, max(1, len(D) // 150000))]).reshape(H, S, W, S, 3).mean((1, 3)) if S > 1 else np.concatenate([s.shine(np.tile(eye, (len(q), 1)), q) for q in np.array_split(D, max(1, len(D) // 150000))]).reshape(H, W, 3)
        mg = ((I[..., 0] > 2) & (I[..., 1] < .3) & (I[..., 2] > 2)).mean(); g = np.clip((np.log2(np.maximum(I * 2 ** ev, 2.5e-4)) + 12) / 18, 0, 1) * 47; i = np.minimum(g.astype(int), 46); t = g - i; out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): out = out + s.lut[i[..., 2] + c, i[..., 1] + b, i[..., 0] + a, :3] * ((t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2]))[..., None]
        return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('u1')), mg
PAGE_REFLECTS = 0      # as the page: it mirrors only the sky map, dimmed. Above 0 this mirrors the room itself with one ray a point, which made the white dots of the first pictures
if __name__ == '__main__':
    of, out = sys.argv[1], pathlib.Path(sys.argv[2]); only = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] not in ('-', 'fine') else None; out.mkdir(parents=True, exist_ok=True); H = HERE.parent / of; L = Look(H / 'inside.glb'); seats = json.load(open(H / 'inside.json'))['seats']
    for n, (eye, look, *more) in json.load(open(H / 'shots.json')).items():
        if only and not any(n.startswith(k) for k in only): continue
        q = seats[eye] if isinstance(eye, int) else None; im, mg = L.shot(q['eye'] if q else eye, look or [q['turn'], 4], more[0] if more else 60, S=2 if 'fine' in sys.argv else 1); im.save(out / f'{n}.jpg', quality=90); print(n, 'from behind', round(mg * 100, 3), '%', flush=True)
