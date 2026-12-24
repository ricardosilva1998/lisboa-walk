# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What does a pixel show?   $U parts/alfama/ray.py street_cams|cams <camera> x y [x y ...]     (pictures 1280x854): the three nearest surfaces of our ground and shells, near.glb/floor.glb of the place and the castle's part.glb/floor.glb."""
import json, pathlib, struct, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; TY = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4', 5120: 'i1', 5122: 'i2'}
def glb(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC2': 2, 'VEC4': 4}[a['type']]; t = np.dtype('<' + TY[a['componentType']]); s = v.get('byteStride', t.itemsize*k); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        q = np.ndarray((a['count'], k), t, B, o, (s, t.itemsize)).astype(float); return q/np.iinfo(t).max if a.get('normalized') else q
    out = []
    def walk(i, M):
        d = J['nodes'][i]; L = np.eye(4)
        if 'matrix' in d: L = np.array(d['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = d.get('rotation', (0, 0, 0, 1)); L[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*np.array(d.get('scale', (1, 1, 1))); L[:3, 3] = d.get('translation', (0, 0, 0))
        M = M @ L
        for p in J['meshes'][d['mesh']]['primitives'] if 'mesh' in d else ():
            v = acc(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; ix = acc(p['indices']).astype(int).ravel() if 'indices' in p else np.arange(len(v)); out.append((f'{f.parent.name}/{f.stem}:{d.get("name")}', J['materials'][p['material']]['name'] if 'material' in p else '', v[ix].reshape(-1, 3, 3)))
        for c in d.get('children', ()): walk(c, M)
    for r in J['scenes'][0]['nodes']: walk(r, np.eye(4))
    return out
if __name__ == '__main__':
    C = json.loads((HERE / (sys.argv[1] if '/' in sys.argv[1] else f'data/{sys.argv[1]}.json' if sys.argv[1] == 'street_cams' else 'cams.json')).read_text()); C = C.get('cams', C) if isinstance(C, dict) else {c['name']: c for c in C}; cam = C[sys.argv[2]]; pos, look = np.array(cam['pos'], float), np.array(cam['look'], float); print(sys.argv[2], cam)
    M = [m for n in ('alfama/near.glb', 'alfama/street.glb', 'castle/part.glb', 'castle/floor.glb', 'castle/patch.glb') if (HERE.parent / n).exists() for m in glb(HERE.parent / n)]; T = np.concatenate([m[2] for m in M]); own = np.repeat(np.arange(len(M)), [len(m[2]) for m in M])
    f = (look - pos)/np.linalg.norm(look - pos); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); h = 18/cam.get('mm', 28)*854/1280; P = [float(v) for v in sys.argv[3:]]; e1, e2, s = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], pos - T[:, 0]
    for x, y in zip(P[::2], P[1::2]):
        d = f + r*(x/1280*2 - 1)*h*1280/854 + u*(1 - y/854*2)*h; q = np.cross(d, e2); a = (e1*q).sum(1)
        with np.errstate(all='ignore'): b = (s*q).sum(1)/a; w = np.cross(s, e1); c = (w*d).sum(1)/a; t = (e2*w).sum(1)/a
        ok = np.flatnonzero((abs(a) > 1e-12) & (b >= 0) & (c >= 0) & (b + c <= 1) & (t > .05)); ok = ok[np.argsort(t[ok])][:4]; print((x, y), *[f'\n   {np.linalg.norm(d)*t[i]:.2f} m  {M[own[i]][0]}  {M[own[i]][1]}  at {np.round(pos + d*t[i], 2)} faces {np.round(np.cross(e1[i], e2[i])/np.linalg.norm(np.cross(e1[i], e2[i])), 2)}' for i in ok])
