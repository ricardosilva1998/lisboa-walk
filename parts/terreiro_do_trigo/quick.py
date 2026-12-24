# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick look without Blender or browser: flat colours, sun, no shadows. For finding shape mistakes only, never for judging the look.   ./run.sh quick.py [camera ...] [--light]   -> cache/q-<camera>.png"""
import json, struct, sys
import numpy as np
from PIL import Image
from study import HERE
LIGHT = '--light' in sys.argv; ABOVE = '--above' in sys.argv; CAMS = json.loads((HERE / 'cams.json').read_text()); names = [a for a in sys.argv[1:] if a[0] != '-'] or list(CAMS); W = 900
MEAN = {}
def load(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); o = 28 + n; CT = {5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); out = []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; st = v.get('byteStride', t.itemsize*k); s = o + v.get('byteOffset', 0) + a.get('byteOffset', 0); raw = np.frombuffer(b, 'u1', st*(a['count'] - 1) + t.itemsize*k, s); r = np.lib.stride_tricks.as_strided(raw, (a['count'], t.itemsize*k), (st, 1)).copy().view(t).reshape(a['count'], k).astype(float); return r/(65535 if t.itemsize == 2 else 255) if a.get('normalized') and t.kind == 'u' else r
    def mean(M):
        q = M['pbrMetallicRoughness'].get('baseColorTexture')
        if not q: return 1
        import io; f = J['images'][J['textures'][q['index']]['extensions']['EXT_texture_webp']['source']]; v = J['bufferViews'][f['bufferView']]; im = np.asarray(Image.open(io.BytesIO(b[o + v['byteOffset']:o + v['byteOffset'] + v['byteLength']])).convert('RGBA').resize((64, 64)), float)/255; w = im[..., 3:]; return (im[..., :3]**2.2*w).sum((0, 1))/w.sum()
    for N in J['nodes']:
        if 'mesh' not in N: continue
        if '_far_' in N.get('name', ''): continue
        X = np.array(N['matrix']).reshape(4, 4).T if 'matrix' in N else np.eye(4); inst = N.get('extensions', {}).get('EXT_mesh_gpu_instancing', {}).get('attributes')
        for q in J['meshes'][N['mesh']]['primitives']:
            key = (str(p), q['material']); M = J['materials'][q['material']]
            if key not in MEAN: MEAN[key] = np.array(M['pbrMetallicRoughness'].get('baseColorFactor', [1]*4)[:3])*mean(M)
            v = acc(q['attributes']['POSITION'])@X[:3, :3].T + X[:3, 3]; c = acc(q['attributes']['COLOR_0'])[:, :3] if 'COLOR_0' in q['attributes'] else np.ones((len(v), 3)); i = acc(q['indices']).astype(int).reshape(-1, 3); 
            if N.get('name') == 'bougain': v = v - [.58, 0, 1.28]      # as in near.js
            if inst:
                t, r, s = (acc(inst[k]) for k in ('TRANSLATION', 'ROTATION', 'SCALE')); w = 2*np.cross(r[:, None, :3], v[None]*s[:, None]); v = v[None]*s[:, None] + r[:, None, 3:]*w + np.cross(r[:, None, :3], w) + t[:, None]; c = np.tile(c, (len(t), 1)); i = np.concatenate([i + k*v.shape[1] for k in range(len(t))]); v = v.reshape(-1, 3)
            out.append((np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)[i], c[i].mean(1)*MEAN[key], np.full(len(i), M.get('doubleSided', False))))
    return out
def shot(name, T, C, D):
    k = CAMS[name]; e, t = np.array(k['pos'], float), np.array(k['look'], float); f = (t - e)/np.linalg.norm(t - e); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); H = round(W*k.get('ratio', .667)); s = k.get('mm', 28)/36*max(W, H); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; n = n/L[:, None]; back = np.einsum('ij,ij->i', n, T[:, 0] - e) > 0; V = np.stack([(T - e)@r, (T - e)@u, (T - e)@f], -1); near = .15
    im = np.ones((H, W, 3))*(.35, .55, .85); Z = np.zeros((H, W)); sun = np.array((-.62, -.45, .64)); lit = np.clip(n@sun, 0, 1)*1.5 + .42 + .12*n[:, 2]
    for i in np.flatnonzero((~back | D) & (V[..., 2].max(1) > near)):
        p = V[i]
        if p[:, 2].min() < near:      # cut at the near plane
            q = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if p[a, 2] >= near: q.append(p[a])
                if (p[a, 2] >= near) != (p[b, 2] >= near): w = (near - p[a, 2])/(p[b, 2] - p[a, 2]); q.append(p[a] + (p[b] - p[a])*w)
            polys = [(q[0], q[j], q[j + 1]) for j in range(1, len(q) - 1)]
        else: polys = [p]
        for p in polys:
            p = np.array(p); x, y, w = W/2 + s*p[:, 0]/p[:, 2], H/2 - s*p[:, 1]/p[:, 2], 1/p[:, 2]; x0, x1, y0, y1 = max(0, int(x.min())), min(W, int(x.max()) + 2), max(0, int(y.min())), min(H, int(y.max()) + 2)
            if x0 >= x1 or y0 >= y1: continue
            A = (x[1] - x[0])*(y[2] - y[0]) - (x[2] - x[0])*(y[1] - y[0])
            if abs(A) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a = ((x[1] - X)*(y[2] - Y) - (x[2] - X)*(y[1] - Y))/A; b = ((x[2] - X)*(y[0] - Y) - (x[0] - X)*(y[2] - Y))/A; c = 1 - a - b; z = a*w[0] + b*w[1] + c*w[2]; g = (a >= 0) & (b >= 0) & (c >= 0) & (z > Z[y0:y1, x0:x1]); Z[y0:y1, x0:x1][g] = z[g]; im[y0:y1, x0:x1][g] = C[i]*(lit[i] if not back[i] else .5)
    Image.fromarray((np.clip(im, 0, 1)**(1/2.2)*255).astype('u1')).save(HERE / f'cache/q-{name}.png'); print(name)
A = [q for f in (['above.glb'] if ABOVE else (['floor.glb', 'marks_far.glb'] if LIGHT else ['near.glb', '../trees_lamps/trigo_green.glb']) + ['cache/rows.glb']) for q in load(HERE / f)]; d = np.load(HERE / 'cache/context.npz'); T, C, D = (np.concatenate([q[i] for q in A] + [e]) for i, e in enumerate((d['T'].astype(float), d['C'].astype(float), np.zeros(len(d['T']), bool)))); print(len(T), 'triangles')
for k in names: shot(k, T, C, D)
