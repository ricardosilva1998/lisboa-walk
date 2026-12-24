# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floors the neighbours really load, as triangles in our metres -> cache/neigh.npz (maat, ccb: far.glb; padrao: height grid of walk.json).   ./run.sh neigh.py"""
import sys; sys.path[:0] = ['tools']; import guard
import json, struct
import numpy as np, shapely
from study import HERE, ROOT, outlines
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def glb(path):
    """[(node name, material name, triangles)] of an unpacked GLB."""
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); B = memoryview(b)[28 + n:]; out = []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; d = np.dtype(CT[a['componentType']]); c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or d.itemsize*c
        r = np.ndarray((a['count'], c), d, B, o, (s, d.itemsize)).astype(float); return r/np.iinfo(d).max if a.get('normalized') else r
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); M[:3, :3] = R*np.array(n.get('scale', (1, 1, 1))); M[:3, 3] = n.get('translation', (0, 0, 0)); return M
    def go(i, P):
        n = J['nodes'][i]; M = P @ mat(n)
        for p in J['meshes'][n['mesh']]['primitives'] if 'mesh' in n else ():
            v = acc(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; k = acc(p['indices']).astype(int).ravel() if 'indices' in p else np.arange(len(v)); t = v[k].reshape(-1, 3, 3); out.append((n.get('name', ''), J['materials'][p['material']]['name'] if 'material' in p else '', np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1)))
        for c in n.get('children', ()): go(c, M)
    for r in J['scenes'][0]['nodes']: go(r, np.eye(4))
    return out
def field(T):
    """Highest upward triangle at points: f(x, y) -> z or nan."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = n[:, 2] > .3*np.linalg.norm(n, axis=1); T, n = T[ok], n[ok]; tree = shapely.STRtree(shapely.polygons(T[:, :, :2]))
    def f(x, y, top=1e9): z = [T[i][0, 2] - (n[i][0]*(x - T[i][0, 0]) + n[i][1]*(y - T[i][0, 1]))/n[i][2] for i in tree.query(shapely.Point(x, y), 'intersects')]; return max([q for q in z if q <= top], default=np.nan)
    return f
if __name__ == '__main__':
    S = {}
    for k in ('maat', 'ccb'):
        l = glb(ROOT / f'parts/{k}/far.glb'); print(k, [(a, b, len(t)) for a, b, t in l]); t = np.concatenate([t for a, b, t in l if k == 'ccb' or a == 'maat_ground']); S[k] = t.astype('f4')
    np.savez_compressed(HERE / 'cache/neigh.npz', **S)
    f = field(S['maat'].astype(float)); a, b = np.array([-5338., -301.]), np.array([-5381.5, -437.]); C = np.load(HERE / 'cache/city.npz'); c = field(C['T'].astype(float))
    print('along MAAT (0.4 m inside theirs, their z, city z just outside, laser)')
    from study import at, scan; g = scan()
    for t in np.linspace(0, 1, 29): p = a + (b - a)*t; print(np.round(p, 1), round(float(f(p[0] + .5, p[1] - .15, -5)), 2), round(float(c(p[0] - .6, p[1] + .2, -5)), 2), round(float(at(g, *p)), 2))
    print('along MAAT north'); a, b = np.array([-5338., -301.]), np.array([-4943., -426.])
    for t in np.linspace(0, 1, 27): p = a + (b - a)*t; print(np.round(p, 1), round(float(f(p[0] - .3, p[1] - .6, -5)), 2), round(float(c(p[0] + .3, p[1] + .6, -5)), 2))
