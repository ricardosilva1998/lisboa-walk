# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rough picture of the pieces in seconds, without browser or queue: flat colours, sun from the south-west, no pictures on the surfaces. For checking shapes only; colours are judged in the walk (look.mjs).
./run.sh quick.py <out folder> [view,view] [--parts rocha,alcantara,junqueira]"""
import json, pathlib, struct, sys
import numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parent.parent; TY = {5120: 'i1', 5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def load(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(TY[a['componentType']]); k = N[a['type']]; s = v.get('byteStride', t.itemsize*k); r = np.frombuffer(B, 'u1', a['count']*s, v['byteOffset']).reshape(a['count'], s); return np.frombuffer(r[:, :t.itemsize*k].tobytes(), t).reshape(-1, k).astype(float)
    for o in J['nodes']:
        q = J['meshes'][o['mesh']]['primitives'][0]; a = q['attributes']; i = acc(q['indices']).astype(int).ravel(); p = acc(a['POSITION'])[i].reshape(-1, 3, 3); p = np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1); c = (acc(a['COLOR_0'])[i]/255).reshape(-1, 3, 4)[..., :3].mean(1); name = J['materials'][q['material']]['name']
        x = o.get('extensions', {}).get('EXT_mesh_gpu_instancing')
        if x: x = x['attributes']; t, r, s = acc(x['TRANSLATION']), acc(x['ROTATION']), acc(x['SCALE'])[:, 0]; h = 2*np.arctan2(r[:, 1], r[:, 3]); p = np.concatenate([np.stack([p[..., 0]*np.cos(k) - p[..., 1]*np.sin(k), p[..., 0]*np.sin(k) + p[..., 1]*np.cos(k), p[..., 2]], -1)*z + [m[0], -m[2], m[1]] for m, k, z in zip(t, h, s)]); c = np.tile(c, (len(t), 1))
        yield name, p, c
def picture(M, pos, look, mm, w=900, h=600):
    pos, look = np.array(pos, float), np.array(look, float); f = look - pos; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); k = mm/36*w; Z = np.full((h, w), 1e9); I = np.zeros((h, w, 3)); I[:] = [.45, .6, .8]; sun = np.array([-.45, -.6, .66])
    y, x = np.mgrid[:h, :w]; d = f + r*((x - w/2)/k)[..., None] - u*((y - h/2)/k)[..., None]; t = (-10 - pos[2])/np.where(d[..., 2] < -1e-6, d[..., 2], np.nan); wet = t > 0; Z[wet] = t[wet]; I[wet] = [.08, .14, .17]
    for name, T, C in M:
        if name == 'riv_floor_hidden': continue
        base = dict(riv_floor_asphalt=.25, riv_floor_grass=.35, riv_floor_track=.3, riv_floor_gravel=.6, riv_floor_bank=.5).get(name, 1.); q = T - pos; q = np.stack([q @ r, q @ u, q @ f], -1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); n = n/np.maximum(l, 1e-9)[:, None]
        ok = (l > 1e-9) & (((T[:, 0] - pos)*n).sum(1) < 0) | (name == 'riv_fence'); ok &= q[..., 2].max(1) > .3
        for a, c, m in zip(q[ok], C[ok]*base, n[ok]):
            poly = []          # cut at 0.3 m before the eye
            for i in range(3):
                s, e = a[i], a[(i + 1) % 3]
                if s[2] > .3: poly.append(s)
                if (s[2] > .3) != (e[2] > .3): poly.append(s + (e - s)*(.3 - s[2])/(e[2] - s[2]))
            g = np.array(poly); X, Y, W = w/2 + g[:, 0]/g[:, 2]*k, h/2 - g[:, 1]/g[:, 2]*k, 1/g[:, 2]; x0, x1, y0, y1 = max(0, int(X.min())), min(w, int(X.max()) + 2), max(0, int(Y.min())), min(h, int(Y.max()) + 2)
            if x0 >= x1 or y0 >= y1: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); shade = c*(.35 + .75*max(0, m @ sun)) + .02
            for i in range(1, len(g) - 1):
                D = (Y[i] - Y[i + 1])*(X[0] - X[i + 1]) + (X[i + 1] - X[i])*(Y[0] - Y[i + 1])
                if abs(D) < 1e-6: continue
                A = ((Y[i] - Y[i + 1])*(gx - X[i + 1]) + (X[i + 1] - X[i])*(gy - Y[i + 1]))/D; B = ((Y[i + 1] - Y[0])*(gx - X[i + 1]) + (X[0] - X[i + 1])*(gy - Y[i + 1]))/D; z = 1/np.maximum(A*W[0] + B*W[i] + (1 - A - B)*W[i + 1], 1e-9); s = (A >= 0) & (B >= 0) & (A + B <= 1) & (z < Z[y0:y1, x0:x1] - .001)
                if name == 'riv_fence': I[y0:y1, x0:x1][s] = I[y0:y1, x0:x1][s]*.7 + .06
                else: Z[y0:y1, x0:x1][s] = z[s]; I[y0:y1, x0:x1][s] = shade
    return Image.fromarray((np.clip(I, 0, 1)**(1/2.2)*255).astype('u1'))
if __name__ == '__main__':
    a = sys.argv[1:]; parts = a[a.index('--parts') + 1].split(',') if '--parts' in a else ['rocha', 'alcantara', 'junqueira']; V = json.loads((P/'alcantara/views.json').read_text()); names = [n for n in V if len(a) < 2 or a[1].startswith('--') or any(n.startswith(k) for k in a[1].split(','))]
    M = [m for p in parts for f in ('floor', 'part') if (P/p/f'{f}.glb').exists() for m in load(P/p/f'{f}.glb')]; M.sort(key=lambda m: m[0] == 'riv_fence'); out = pathlib.Path(a[0]); out.mkdir(parents=True, exist_ok=True); S = Image.new('RGB', (1800, 600*((len(names) + 1)//2)))
    for i, n in enumerate(names): im = picture(M, V[n]['pos'], V[n]['look'], V[n].get('mm', 24)); im.save(out/f'{n}.jpg'); S.paste(im, (i % 2*900, i//2*600))
    S.save(out/'sheet.jpg')
