# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The arch for views from the sky, 400 m and more: far.glb with its nine figures, every corner pulled onto a coarse grid, colours in the corners only. No Blender, seconds; same place and floor (height 0) as far.glb:
   /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 parts/arch/above.py [cell in metres]"""
import json, struct, sys, numpy as np
from figs import HERE, glb
KIND = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}; WIDE = dict(SCALAR=1, VEC3=3, VEC4=4)
def read(path):
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
    def get(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert 'extensions' not in v, path; x = np.frombuffer(d, KIND[a['componentType']], a['count'] * WIDE[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
        return x / np.iinfo(x.dtype).max if a.get('normalized') else x
    for node in j['nodes']:
        if 'mesh' in node: p = j['meshes'][node['mesh']]['primitives'][0]; q = get(p['attributes']['POSITION']); yield node['name'], np.c_[q[:, 0], -q[:, 2], q[:, 1]], get(p['attributes']['COLOR_0'])[:, :3], get(p['indices']).astype(int).reshape(-1, 3)
def coarse(v, c, f, cell):
    key = np.floor(v / cell).astype(int); _, first, at = np.unique(key, axis=0, return_index=True, return_inverse=True); at = at.ravel(); n = np.bincount(at)
    mean = lambda x: np.stack([np.bincount(at, x[:, k]) / n for k in range(3)], 1)
    g = at[f]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; _, one = np.unique(np.sort(g, 1), axis=0, return_index=True); return mean(v), mean(c), g[one]
if __name__ == '__main__':
    import model as M
    cell = float(sys.argv[1]) if len(sys.argv) > 1 else 1.4; V, C, F, k = [], [], [], 0
    seats = {'glory': (0, -5.1, 34.38), 'valour': (-2.75, -5.9, 32.33), 'genius': (2.75, -5.9, 32.33), 'river_w': (-12.35, -3.85, 20.95), 'river_e': (12.35, -3.85, 20.95)}      # as SEATS in far.js; the standing men and the wreaths are smaller than a cell
    for _, v, c, f in read(HERE / 'far.glb'): V.append(v); C.append(c); F.append(f + k); k += len(v)
    for name, v, c, f in read(HERE / 'figs_far.glb'):
        if name in seats: V.append(M.world(v + seats[name])); C.append(c); F.append(f + k); k += len(v)
    v, c, f = coarse(np.concatenate(V), np.concatenate(C), np.concatenate(F), cell); p = v[f]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)      # flat faces: every triangle its own three corners
    srgb = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055); print(len(f), 'triangles, height', p[..., 2].max().round(1)); assert len(f) < 3000
    glb(HERE / 'above.glb', [('arch_above', dict(v=p.reshape(-1, 3), n=np.repeat(n, 3, 0) * 127., f=np.arange(len(f) * 3).reshape(-1, 3), col=srgb[f].reshape(-1, 3) * 255))])
