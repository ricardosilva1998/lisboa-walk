# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures without Blender or browser, from quick.py of parts/terreiro_do_trigo: colours with the painted light, no sun shadows. For shapes and sizes, never for judging the look.
uv run -q --with numpy --with shapely --with pillow python parts/santo_antao/look.py [camera ...] -> cache/q-<camera>.jpg. Cameras: views.json, name: [eye, look, mm], true heights"""
import json, struct, sys, time
import numpy as np
from PIL import Image
from base import HERE
def load(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); o = 28 + n; CT = {5120: 'i1', 5121: 'u1', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); out = []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; return np.frombuffer(b, t, a['count'] * k, o + v.get('byteOffset', 0)).reshape(a['count'], k).astype(float)
    for m in J['meshes']:
        if m.get('name', '').startswith('shut'): continue
        q = m['primitives'][0]; M = J['materials'][q['material']]; v = acc(q['attributes']['POSITION']); c = acc(q['attributes']['COLOR_0'])[:, :3] / 255; i = acc(q['indices']).astype(int).reshape(-1, 3); e = 'emissiveFactor' in M; out.append((np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)[i], c[i], np.full(len(i), 2 if e else 1 if M.get('doubleSided') else 0), np.full(len(i), M.get('alphaMode') == 'BLEND')))
    return [np.concatenate(q) for q in zip(*out)]
def shot(e, t, mm, T, C, K, G, W=960, H=640, inside=True):
    e, t = np.array(e, float), np.array(t, float); f = (t - e) / np.linalg.norm(t - e); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); s = mm / 36 * W; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; back = ((T[:, 0] - e) * n).sum(1) > 0; V = np.stack([(T - e) @ r, (T - e) @ u, (T - e) @ f], -1); near = .1
    lit = np.where(K == 2, 1.6, (.32 + .68 * (n[:, 2] + 1) / 2) * 1.05 + (0 if inside else 1.3 * np.clip(n @ np.array((-.766, -.025, .643)), 0, 1))); im = np.ones((H, W, 3)) * (.45, .62, .85); Z = np.zeros((H, W)); see = (~back | (K == 1)) & (V[..., 2].max(1) > near) & ~G
    for i in np.flatnonzero(see):
        p = np.c_[V[i], C[i] * lit[i]]
        if p[:, 2].min() < near:
            q = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if p[a, 2] >= near: q.append(p[a])
                if (p[a, 2] >= near) != (p[b, 2] >= near): q.append(p[a] + (p[b] - p[a]) * (near - p[a, 2]) / (p[b, 2] - p[a, 2]))
            polys = [np.array((q[0], q[j], q[j + 1])) for j in range(1, len(q) - 1)]
        else: polys = [p]
        for p in polys:
            w = 1 / p[:, 2]; x, y = W / 2 + s * p[:, 0] * w, H / 2 - s * p[:, 1] * w; x0, x1, y0, y1 = max(0, int(x.min())), min(W, int(x.max()) + 2), max(0, int(y.min())), min(H, int(y.max()) + 2); A = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if x0 >= x1 or y0 >= y1 or abs(A) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a = ((x[1] - X) * (y[2] - Y) - (x[2] - X) * (y[1] - Y)) / A; b = ((x[2] - X) * (y[0] - Y) - (x[0] - X) * (y[2] - Y)) / A; c = 1 - a - b; z = a * w[0] + b * w[1] + c * w[2]; k = (a >= 0) & (b >= 0) & (c >= 0) & (z > Z[y0:y1, x0:x1])
            if k.any(): Z[y0:y1, x0:x1][k] = z[k]; q = (a[..., None] * w[0] * p[0, 3:] + b[..., None] * w[1] * p[1, 3:] + c[..., None] * w[2] * p[2, 3:]) / z[..., None]; im[y0:y1, x0:x1][k] = q[k]
    return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1'))
if __name__ == '__main__':
    V = json.loads((HERE / 'views.json').read_text()); L = {n: load(HERE / f'{n}.glb') for n in ('inside', 'outside', 'passage') if (HERE / f'{n}.glb').exists()}
    for n in sys.argv[1:] or V: t = time.time(); e, l, mm, *what = V[n]; what = what or ['inside']; D = [np.concatenate(q) for q in zip(*[L[w] for w in what if w in L])]; shot(e, l, mm, *D, inside=what == ['inside']).save(HERE / f'cache/q-{n}.jpg', quality=88); print(n, f'{time.time() - t:.1f} s')
