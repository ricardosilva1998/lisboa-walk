# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which baked normals of sheet `low` or `high` are thrown away (empty, `tex` fills them), per carved piece; shield faces apart, by height.
python3 tools/slot.py blender -b --factory-startup -P parts/monument/measure/lost_pixels.py -- <low.blend> <bake_x_normal.npy> [object=carving]"""
import sys, pathlib, bpy, numpy as np
H = pathlib.Path(__file__).resolve().parent.parent; A = sys.argv[sys.argv.index('--') + 1:]; ob = A[2] if len(A) > 2 else 'carving'
with bpy.data.libraries.load(str(H / A[0])) as (s, d): d.objects = ['monument_' + ob]
me = d.objects[0].data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 3); uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 3, 2)
a = np.load(H / A[1]).astype('f4'); n = len(a); z = a[::-1, :, 2]; mid = v[f].mean(1) - [0, 0, .23]
R = np.load(H / 'cache/low_relief.npz'); keys, names = [], []
for k in R.files:
    if k.endswith('|v'): t = np.array(R[k[:-1] + 'f'].tolist()) if R[k[:-1] + 'f'].dtype == object else R[k[:-1] + 'f']; keys.append(R[k][t[:, :3]].mean(1)); names += [k.split('|')[1]] * len(t)
from mathutils.kdtree import KDTree
K = np.vstack(keys); kd = KDTree(len(K)); [kd.insert(p, i) for i, p in enumerate(K)]; kd.balance(); who = []
for m in mid: _, i, r = kd.find(m); who.append(names[i] if r < .002 else 'strips')
cnt = {}
def add(k, zz): e = cnt.setdefault(k, np.zeros(4)); e += [zz.size, (zz < -.5).sum(), ((zz >= -.5) & (zz < .56)).sum(), ((zz >= -.5) & (zz < .7)).sum()]
P = uv * n - .5; nr = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12
for i in range(len(f)):
    p = P[i]; lo = np.maximum(np.floor(p.min(0)).astype(int), 0); hi = np.minimum(np.ceil(p.max(0)).astype(int) + 1, n); X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); e = lambda a, b: (b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0]); s = e(p[0], p[1]), e(p[1], p[2]), e(p[2], p[0]); m = (s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0) | (s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0)
    if not m.any(): continue
    q = z[lo[1]:hi[1], lo[0]:hi[0]][m]; w = who[i].split('_')[0]; add(w, q)
    if w == 'arms' and np.abs(nr[i, :2]).max() > .999:
        d = np.abs(mid[i, :2]).max(); ar = np.linalg.norm(np.cross(v[f[i, 1]] - v[f[i, 0]], v[f[i, 2]] - v[f[i, 0]])) / 2
        if ar > .0006 and 2.88 < mid[i, 2] < 3.36: add('  shield/disc face ' + ('upper' if mid[i, 2] > 3.125 else 'lower') + ' half', q)
print(A[0], n, 'px'); [print('LOST', k, int(c[0]), 'px, empty %.2f %%, points back %.2f %%, steep(<.7) %.2f %%' % tuple(100 * c[1:] / c[0])) for k, c in sorted(cnt.items())]
