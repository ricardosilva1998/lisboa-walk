# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Looking without browser or Blender: a small z-buffer picture of the GLBs with the project's sun (from the west, 40 degrees). Flat colours, shadows only by facing: for shape, gaps and size, not for looks. Pink = seen from behind; two-sided materials (the opera's carvings) turn pink too, though they are fine.
parts/sao_carlos/run.sh see.py <out.png> x y z  tx ty tz [field of view 60]      (map metres; z above plan zero)"""
import json, struct, sys
import numpy as np, shapely
from field import HERE
KIND = {5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4', 5120: 'i1', 5122: 'i2'}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def load(path):      # -> triangles (n,3,3) in map metres, colours (n,3), names
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; P, C, M = [], [], []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype('<' + KIND[a['componentType']]); k = N[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or t.itemsize*k
        r = np.ndarray((a['count'], k), t, D, o, (s, t.itemsize)).astype(float); return r/np.iinfo(t).max if a.get('normalized') else r
    for node in J['nodes']:
        if 'mesh' not in node: continue
        T = np.array(node['matrix']).reshape(4, 4) if 'matrix' in node else np.eye(4); s, t = np.array(node.get('scale', [1]*3)), np.array(node.get('translation', [0]*3))
        for p in J['meshes'][node['mesh']]['primitives']:
            v = acc(p['attributes']['POSITION'])*s + t; v = v@T[:3, :3] + T[3, :3]; i = acc(p['indices']).ravel().astype(int) if 'indices' in p else np.arange(len(v)); m = J['materials'][p['material']] if 'material' in p else {}; q = m.get('pbrMetallicRoughness', {}); c = np.array(q.get('baseColorFactor', [1]*4)[:3])*(.62 if 'baseColorTexture' in q else 1); w = acc(p['attributes']['COLOR_0'])[:, :3] if 'COLOR_0' in p['attributes'] else np.ones((len(v), 3))
            P.append(v[i].reshape(-1, 3, 3)); C.append(w[i].reshape(-1, 3, 3).mean(1)*c); M += [m.get('name', '')]*(len(i)//3)
    P = np.concatenate(P); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1), np.concatenate(C), np.array(M)
def picture(P, C, eye, to, fov=60, w=1000, h=640):
    eye, to = np.array(eye, float), np.array(to, float); f = to - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); k = w/2/np.tan(np.radians(fov)/2); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    back = ((P[:, 0] - eye)*n).sum(1) > 0; q = P - eye; X, Y, Zz = q@r, q@u, q@f; near = .15; pic = np.zeros((h, w, 3)) + [.35, .55, .9]; dep = np.full((h, w), 0.)      # keeps 1/depth
    sun = np.array([-.766, .1, .64]); sun /= np.linalg.norm(sun); L = .38 + .10*n[:, 2] + .85*np.clip(n@sun, 0, 1); col = C*L[:, None]; col[back] = [1., 0, 1]      # seen from behind = pink: an open back or a wrong side
    side = w/2/k; up = h/2/k; seen = (Zz.max(1) > near) & ((X - side*Zz).min(1) < 0) & ((-X - side*Zz).min(1) < 0) & ((Y - up*Zz).min(1) < 0) & ((-Y - up*Zz).min(1) < 0); front = Zz.min(1) > near; Zs = np.where(Zz > near, Zz, 1.); sx, sy = w/2 + k*X/Zs, h/2 - k*Y/Zs
    small = seen & front & (np.maximum(np.ptp(sx, 1), np.ptp(sy, 1)) < 1.6); s_ = np.flatnonzero(small); px, py, d = sx[s_].mean(1).astype(int), sy[s_].mean(1).astype(int), 1/Zz[s_].mean(1); ok = (px >= 0) & (px < w) & (py >= 0) & (py < h); s_, px, py, d = s_[ok], px[ok], py[ok], d[ok]; o = np.argsort(d); dep[py[o], px[o]] = d[o]; pic[py[o], px[o]] = col[s_[o]]      # smaller than a pixel: one dot, the nearest last
    for t in np.flatnonzero(seen & ~small):
        z = Zz[t]; pts = np.stack([X[t], Y[t], z], 1)
        if z.min() < near:      # cut at the near plane
            out = []
            for a, b in zip(pts, np.roll(pts, -1, 0)):
                if a[2] >= near: out.append(a)
                if (a[2] >= near) != (b[2] >= near): out.append(a + (b - a)*(near - a[2])/(b[2] - a[2]))
            pts = np.array(out)
        s = np.stack([w/2 + k*pts[:, 0]/pts[:, 2], h/2 - k*pts[:, 1]/pts[:, 2], 1/pts[:, 2]], 1); x0, y0 = np.floor(s[:, :2].min(0)); x1, y1 = np.ceil(s[:, :2].max(0)); x0, y0, x1, y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, w - 1)), int(min(y1, h - 1))
        if x1 < x0 or y1 < y0: continue
        for j in range(1, len(s) - 1):
            a, b, c = s[0], s[j], s[j + 1]; A = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
            if abs(A) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); e = ((gx - a[0])*(c[1] - a[1]) - (gy - a[1])*(c[0] - a[0]))/A; g = ((b[0] - a[0])*(gy - a[1]) - (b[1] - a[1])*(gx - a[0]))/A; d = a[2] + e*(b[2] - a[2]) + g*(c[2] - a[2]); m = (e >= 0) & (g >= 0) & (e + g <= 1) & (d > dep[y0:y1 + 1, x0:x1 + 1])
            if m.any(): dep[y0:y1 + 1, x0:x1 + 1][m] = d[m]; pic[y0:y1 + 1, x0:x1 + 1][m] = col[t]
    return (255*np.clip(pic, 0, 1)**(1/2.2)).astype('u1')
def world(files=('floor.glb', 'big.glb', 'cache/rows.glb')):
    P, C, M = map(np.concatenate, zip(*[load(HERE/f) for f in files if (HERE/f).exists()])); k = M != 'sc_floor_steps'; P, C = P[k], C[k]; Q = []
    for g in json.loads((HERE/'data/gone.json').read_text()):      # the plain bodies near.js puts behind the fronts
        p = g['p']; Q += [t for i, a in enumerate(p) if i not in g['front'] for b in [p[(i + 1) % len(p)]] for t in (((*a, g['z']), (*b, g['z']), (*b, g['top'])), ((*a, g['z']), (*b, g['top']), (*a, g['top'])))]; Q += [tuple((*c, g['top']) for c in shapely.orient_polygons(t).exterior.coords[:3]) for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.Polygon(p)))]
    return np.r_[P, np.array(Q)], np.r_[C, np.full((len(Q), 3), .5)]
if __name__ == '__main__':
    from PIL import Image
    v = list(map(float, sys.argv[2:])); Image.fromarray(picture(*world(), v[:3], v[3:6], *v[6:7])).save(sys.argv[1])
