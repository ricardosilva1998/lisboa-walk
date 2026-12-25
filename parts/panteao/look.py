# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The finished glb files with pictures, sun and shadow, without Blender or browser (own small depth buffer), some 10 s a view:
uv run -q --with numpy --with pillow python parts/panteao/look.py out.png b [--far] [--width 1000]          one camera of view.py, or x,y,z,lookx,looky,lookz,mm in project metres; --in parts/sao_vicente: another place with part, far and floor.glb"""
import io, json, math, pathlib, re, struct, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(sys.argv[sys.argv.index('--in') + 1] if '--in' in sys.argv else __file__).resolve(); HERE = HERE if HERE.is_dir() else HERE.parent; CAM = eval(re.search(r'^CAM = (dict\(.*\))$', (HERE / 'view.py').read_text(), re.M)[1]); LIN = lambda c: (np.asarray(c, float) / 255) ** 2.2
def load(f):
    b = f.read_bytes(); n, = struct.unpack('<I', b[12:16]); J = json.loads(b[20:20 + n]); B = b[28 + n:]; view = lambda i: (J['bufferViews'][i], B[J['bufferViews'][i].get('byteOffset', 0):][:J['bufferViews'][i]['byteLength']])
    def acc(i):
        a = J['accessors'][i]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; t = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2', 5122: '<i2', 5121: 'u1', 5120: 'i1'}[a['componentType']]); v, d = view(a['bufferView']); w = k*t.itemsize; s = v.get('byteStride', w); o = a.get('byteOffset', 0)
        x = np.frombuffer(d, 'u1')[o:]; x = np.lib.stride_tricks.as_strided(x, (a['count'], w), (s, 1)).copy().view(t).astype(float); return x/np.iinfo(t).max if a.get('normalized') else x
    pics = [np.asarray(Image.open(io.BytesIO(view(q['bufferView'])[1])).convert('RGB')) for q in J.get('images', [])]
    for m in J['meshes']:
        for p in m['primitives']:
            a = p['attributes']; i = acc(p['indices'])[:, 0].astype(int); P = acc(a['POSITION']); P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]; N = acc(a['NORMAL']); N = np.c_[N[:, 0], -N[:, 2], N[:, 1]]; M = J['materials'][p['material']]['pbrMetallicRoughness']; t = M.get('baseColorTexture'); tex = LIN(pics[J['textures'][t['index']].get('source', J['textures'][t['index']].get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]) if t else None
            yield P[i].reshape(-1, 3, 3), N[i].reshape(-1, 3, 3), (acc(a['COLOR_0'])[i][:, :3] if 'COLOR_0' in a else np.ones((len(i), 3))).reshape(-1, 3, 3), acc(a['TEXCOORD_0'])[i].reshape(-1, 3, 2) if 'TEXCOORD_0' in a else np.zeros((len(i) // 3, 3, 2)), tex
def raster(X, Y, W, w, h):
    """Nearest triangle per pixel and its weights; W = 1/depth (perspective) or height towards the sun: larger is nearer."""
    Z = np.full((h, w), -1e9); I = np.full((h, w), -1); K = np.zeros((h, w, 3)); D = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    x0, x1, y0, y1 = [np.clip(a, 0, b).astype(int) for a, b in ((np.ceil(X.min(1) - .5), w), (np.floor(X.max(1) - .5) + 1, w), (np.ceil(Y.min(1) - .5), h), (np.floor(Y.max(1) - .5) + 1, h))]
    for t in np.flatnonzero((x1 > x0) & (y1 > y0) & (abs(D) > 1e-9)):
        a, b, c, d = x0[t], x1[t], y0[t], y1[t]; px = np.arange(a, b) + .5 - X[t, 0]; py = (np.arange(c, d) + .5 - Y[t, 0])[:, None]; u = (px * (Y[t, 2] - Y[t, 0]) - py * (X[t, 2] - X[t, 0])) / D[t]; v = (py * (X[t, 1] - X[t, 0]) - px * (Y[t, 1] - Y[t, 0])) / D[t]; q = 1 - u - v; z = q * W[t, 0] + u * W[t, 1] + v * W[t, 2]; ok = (u >= 0) & (v >= 0) & (q >= 0) & (z > Z[c:d, a:b])
        if ok.any(): Z[c:d, a:b][ok] = z[ok]; I[c:d, a:b][ok] = t; K[c:d, a:b][ok] = np.stack([q, u, v], -1)[ok]
    return Z, I, K
def main():
    parts = [q for n in ('far' if '--far' in sys.argv else 'part', 'floor') for q in load(HERE / f'{n}.glb')]; P, N, C, U = (np.concatenate([p[i] for p in parts]) for i in range(4)); own = np.repeat(np.arange(len(parts)), [len(p[0]) for p in parts]); cx, cy = P.mean((0, 1))[:2]; low = np.percentile(P[..., 2], 1) - 1.5; wide = np.ptp(P[..., :2], axis=(0, 1)).max() + 10; G = np.array([(cx - 160, cy - 160, low), (cx + 160, cy - 160, low), (cx + 160, cy + 160, low), (cx - 160, cy + 160, low)])
    P = np.concatenate([P, G[[[0, 1, 2], [0, 2, 3]]]]); N = np.concatenate([N, np.tile([0, 0, 1.], (2, 3, 1))]); C = np.concatenate([C, np.full((2, 3, 3), .2)]); U = np.concatenate([U, np.zeros((2, 3, 2))]); own = np.r_[own, -1, -1]; W = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 1000; H = W * 2 // 3
    a = math.radians(222); sun = np.array([math.cos(a) * math.cos(.6), math.sin(a) * math.cos(.6), math.sin(.6)]); sx = np.cross((0, 0, 1), sun); sx /= np.linalg.norm(sx); sy = np.cross(sun, sx); mid = P[:-2].mean((0, 1)); n = 1800; s = n / wide; to = lambda p: ((p - mid) @ sx * s + n / 2, (p - mid) @ sy * s + n / 2, p @ sun); shade, _, _ = raster(*to(P[:-2]), n, n)
    k = sys.argv[2]
    if k in CAM: (g, d, z), look, mm = CAM[k]; g = math.radians(g + 13); eye = np.array([1252.9 + d * math.cos(g), -272.2 + d * math.sin(g), z]); at = np.array([1252.9, -272.2, look])
    else: v = [float(c) for c in k.split(',')]; eye, at, mm = np.array(v[:3]), np.array(v[3:6]), v[6]
    f = at - eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); F = W * mm / 36; q = P - eye; z = q @ f; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); see = (z.min(1) > .3) & ((fn * q[:, 0]).sum(1) < 0); keep = np.flatnonzero(see); zz = z[keep]
    Z, I, K = raster(W / 2 + F * (q[keep] @ r) / zz, H / 2 - F * (q[keep] @ u) / zz, 1 / zz, W, H); hit = I >= 0; t = keep[I[hit]]; w = K[hit] / z[t]; w /= w.sum(1)[:, None]; mix = lambda A: (A[t] * w[..., None]).sum(1); p, m, c, uv = mix(P), mix(N), mix(C), mix(U); m /= np.linalg.norm(m, axis=1)[:, None]; o = own[t]
    for i, part in enumerate(parts):
        if part[4] is not None:
            e = o == i; T = part[4]; b = max(1, int(np.median(z[t[e]]) / F * T.shape[0] / 6)) if e.any() else 1; T = T[:T.shape[0] // b * b, :T.shape[1] // b * b].reshape(T.shape[0] // b, b, T.shape[1] // b, b, 3).mean((1, 3)) if b > 1 else T; g = uv[e] % 1; c[e] *= T[(g[:, 1] * T.shape[0]).astype(int) % T.shape[0], (g[:, 0] * T.shape[1]).astype(int) % T.shape[1]]
    X, Y, d = to(p + m * .06); lit = np.zeros(len(p))
    for dx, dy in ((0, 0), (.7, .3), (-.4, .6)): i, j = np.clip((X + dx).astype(int), 0, n - 1), np.clip((Y + dy).astype(int), 0, n - 1); lit += (shade[j, i] < d + .12) / 3
    light = 2.9 * lit[:, None] * np.clip(m @ sun, 0, 1)[:, None] * np.array([1, .90, .76]) + (.62 + .28 * m[:, 2:]) * np.array([.62, .76, 1.]) + .16 * np.clip(-m[:, 2:] + .4, 0, 1); im = np.zeros((H, W, 3)); im[:] = (.16, .30, .60); im[hit] = np.clip(c * light, 0, None) * .62; im = 1 - np.exp(-1.35 * im); Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(sys.argv[1])
if __name__ == '__main__': main()
