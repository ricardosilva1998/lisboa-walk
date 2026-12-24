# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick picture of a far.bin through the solved photo cameras, without Blender or a browser: sun, soft sky, shadows. About 10 s.
uv run -q --with numpy --with pillow --with scipy python parts/padrao/measure/look.py <out folder> [--near | --bin=<another far.bin>] [33 1 19 14 | u,v,z:u,v,z:f ...]      (own frame: eye, target, focal length / width)"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import fcntl, json, pathlib, struct, sys
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
sys.path.append(str(HERE.parents[1] / 'statues')); import cap      # ends the run above 1 GB
LOCK = open(HERE.parent / 'cache/.look.lock', 'w'); fcntl.flock(LOCK, fcntl.LOCK_EX)      # never two previews at once
from fit import SIZE, axes
from ground import PICTURE
from shape import CENTRE, TURN, place
PAVING = SKIN = None; SUN = np.array([-.766, -.025, .643])
light = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
BYTES = light(np.arange(256) / 255.)      # textures stay bytes, their light comes out of this table
def laid(p, c):
    k = c[:, 0] < 0; i = ((p[k, :2] - PICTURE[:2]) / PICTURE[2:] * [PAVING.shape[1], PAVING.shape[0]]).astype(int); c = c.copy(); c[k] = BYTES[PAVING[np.clip(PAVING.shape[0] - 1 - i[:, 1], 0, PAVING.shape[0] - 1), np.clip(i[:, 0], 0, PAVING.shape[1] - 1)]]; return c
def read(f):
    b = f.read_bytes(); n, m, first, _ = struct.unpack('<4I', b[:16]); p = np.frombuffer(b, '<f4', n * 3, 16).reshape(-1, 3).astype(float); c = np.frombuffer(b, np.uint8, n * 4, 16 + n * 12).reshape(-1, 4)[:, :3] / 255.; t = np.frombuffer(b, '<u4', m, 16 + n * 16).reshape(-1, 3); p = np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]); c = light(c)[t].mean(1); c[first // 3:] = -1; return p[t], c      # -1: takes its colour from far.webp
def draw(T, px, cam, w, h, step=.7, most=400_000):
    """Which triangle shows in each pixel: its number (-1 = none), the place on it (three shares) and the distance. px = its corners on the picture, about one test point per `step` pixels, `most` points at a time: all at once took 5 to 13 GB."""
    e = np.stack([np.linalg.norm(px[:, (k + 1) % 3] - px[:, k], axis=1) for k in range(3)], 1); k = e.argmax(1); long = e.max(1); d, f = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]; high = np.abs(d[:, 0] * f[:, 1] - d[:, 1] * f[:, 0]) / (long + 1e-9)
    na, nb = (np.clip(np.ceil(x / step), 1, 2500).astype(int) + 1 for x in (long, high)); end = np.cumsum(na * nb); start = end - na * nb; tri = np.full(w * h, -1); spot = np.zeros((w * h, 3), 'f4'); depth = np.full(w * h, np.inf)
    for a in range(0, int(end[-1]) if len(end) else 0, most):
        g = np.arange(a, min(a + most, end[-1])); I = np.searchsorted(end, g, 'right'); o = g - start[I]; s, t = (o % na[I]) / (na[I] - 1), (o // na[I]) / (nb[I] - 1); B = np.zeros((len(I), 3), 'f4'); r = np.arange(len(I)); B[r, k[I]] = (1 - s) * (1 - t); B[r, (k[I] + 1) % 3] = s * (1 - t); B[r, (k[I] + 2) % 3] = t
        q, z = cam(np.einsum('ij,ijk->ik', B, T[I])); i = np.floor(q).astype(int); u = np.nonzero((i[:, 0] >= 0) & (i[:, 0] < w) & (i[:, 1] >= 0) & (i[:, 1] < h) & (z > .1))[0]; f = i[u, 1] * w + i[u, 0]; ok = z[u] <= depth[f]; u, f = u[ok], f[ok]; o = np.argsort(-z[u], kind='stable'); u, f = u[o], f[o]
        won = np.full(w * h, -1); won[f] = u; c = np.nonzero(won >= 0)[0]; u = won[c]; tri[c] = I[u]; spot[c] = B[u]; depth[c] = z[u]
    return tri, spot, depth
def shoot(T, C, eye, rt, up, fw, f, wh, pp=(0, 0)):
    w, h = wh; cam = lambda P: (lambda d: (np.stack([w / 2 + pp[0] * w + f * w * (d @ rt) / np.maximum(d @ fw, .05), h / 2 + pp[1] * w - f * w * (d @ up) / np.maximum(d @ fw, .05)], -1), d @ fw))(P - eye)
    px, z = cam(T); see = (z > (.1 if SKIN is None else .4)).all(1) & (px.min(1) < [w, h]).all(1) & (px.max(1) > 0).all(1); full = np.nonzero(see)[0]; T, C, px = T[see], C[see], px[see]; I, B, z = draw(T, np.clip(px, -w, 2 * w), cam, w, h)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; hit = I >= 0; j = I[hit]; p = np.einsum('ij,ijk->ik', B[hit], T[j]); n = n[j]; c, n = SKIN(full[j], B[hit], z[hit], n) if SKIN else (laid(p, C[j]), n)
    lit = np.clip(n @ SUN, 0, 1) * sunlit(p + n * .12); out = np.ones((h * w, 3)) * [.45, .60, .85]; out[hit] = c * (lit[:, None] * np.array([2.2, 2.0, 1.7]) + (.55 + .35 * n[:, 2:]) * np.array([.62, .72, .9])); out = out / (1 + out * .25); return Image.fromarray((np.clip(np.where(out <= .0031, out * 12.92, 1.055 * np.maximum(out, 1e-6) ** (1 / 2.4) - .055), 0, 1) * 255).astype(np.uint8).reshape(h, w, 3))
def shade(T, res=.12):
    global sunlit
    a = np.cross(SUN, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(a, SUN); A = np.stack([a, b], 1); q = T @ A; lo = q.min((0, 1)); w, h = (np.ceil((q.max((0, 1)) - lo) / res).astype(int) + 1); depth = 1e4 - draw(T, (q - lo) / res, lambda P: ((P @ A - lo) / res, 1e4 - P @ SUN), w, h)[2]
    def sunlit(p): k = np.floor((p @ A - lo) / res).astype(int); ok = ((k >= 0) & (k < [w, h])).all(1); r = np.ones(len(p)); r[ok] = depth[k[ok, 1] * w + k[ok, 0]] < p[ok] @ SUN + .1; return r
def near():
    """The near version out of cache/*.npz with its real textures: triangles and SKIN."""
    global SKIN
    root = HERE.parent; S = {f: np.load(root / f'cache/{f}.npz') for f in ('stand', 'floor')}; walk = json.loads((root / 'walk.json').read_text()); P, U, K, M = [], [], [], []; names = []
    def put(p, uv, c, m): m in names or names.append(m); P.append(p.reshape(-1, 3, 3)); U.append(uv.reshape(-1, 3, 2)); K.append(c.reshape(-1, 3, 3)); M.append(np.full(len(p) // 3, names.index(m)))
    for k in {k.rsplit(':', 1)[0] for k in S['stand'].files}:
        g, m = k.split(':'); p, uv, c = (S['stand'][f'{k}:{x}'] for x in ('p', 'uv', 'c'))
        if g == 'body': put(place(p), uv, c, m); continue
        for x, y, z, a, *w in walk['copies'][g]: q = p * [w[0] if g == 'chain' else 1, 1, 1]; put(np.column_stack([q[:, 0] * np.cos(a) - q[:, 1] * np.sin(a) + x, q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a) + y, q[:, 2] + z]), uv, c, m)
    for m in {k.split(':')[0] for k in S['floor'].files}: put(*(S['floor'][f'{m}:{x}'] for x in ('p', 'uv', 'c')), m)
    for f in root.glob('cache/fig_*.npz'): z = np.load(f); t = z['f'].ravel(); put(place(z['v'][t]), z['v'][t][:, [1, 2]] / 2.4, np.repeat((.45 + .55 * z['ao'][t])[:, None], 3, 1), 'rough')
    P, U, K = (np.concatenate([a.astype('f4') for a in x]) for x in (P, U, K)); M = np.concatenate(M); tex = {}
    for m in names:
        f = root / f'tex/{m}_c.webp'
        if f.exists():
            im = Image.open(f).convert('RGB'); tex[m] = [np.asarray(im.resize((max(1, im.width >> k), max(1, im.height >> k)), Image.BOX) if k else im) for k in range(0, 9)]
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); ua = np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1])); dens = np.sqrt(ua / (area + 1e-12))
    def SKIN(j, b, z, n):
        c = np.einsum('ij,ijk->ik', b, K[j]); uv = np.einsum('ij,ijk->ik', b, U[j])
        for i, m in enumerate(names):
            k = M[j] == i
            if not k.any(): continue
            if m not in tex: c[k] = c[k] if m == 'flat' else .012; continue
            t = tex[m]; lod = np.clip(np.round(np.log2(np.maximum(dens[j[k]] * z[k] / FOCAL * t[0].shape[0], 1))), 0, 8).astype(int); q = uv[k]; v = np.empty((k.sum(), 3))
            for l in np.unique(lod): a = t[l]; r = lod == l; h, w = a.shape[:2]; v[r] = BYTES[a[h - 1 - np.floor(q[r, 1] % 1 * h).astype(int) % h, np.floor(q[r, 0] % 1 * w).astype(int) % w]]
            c[k] *= v
        return c, n
    return P, np.zeros((len(P), 3)), SKIN
if __name__ == '__main__':
    PAVING = np.asarray(Image.open(HERE.parent / 'far.webp')); far = '--near' not in sys.argv; bins = [a[6:] for a in sys.argv if a.startswith('--bin=')]; sys.argv = [a for a in sys.argv if a != '--near' and a[:6] != '--bin=']; T, C, SKIN = (*read(pathlib.Path(bins[0]) if bins else HERE.parent / 'far.bin'), None) if far else near()
    shade(T if far else T[(T[:, :, 2].max(1) > -5.7) | (np.ptp(T[:, :, 2], axis=1) > .05)], .12); out = pathlib.Path(sys.argv[1]); cams = json.loads((HERE / 'cams.json').read_text()); c, s = np.cos(TURN), np.sin(TURN); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for a in sys.argv[2:] or ['33', '1', '19', '14']:
        if a in cams: k = cams[a]; wh = np.array(SIZE[int(a)]) // 2; eye, ax, f, pp = np.array(k[:3]), axes(*k[3:6]), np.exp(k[6]), k[7:9]; name = a
        else: e, t, f = a.split(':'); eye, t = (np.array([float(v) for v in x.split(',')]) for x in (e, t)); d = t - eye; ax = axes(np.arctan2(d[1], d[0]), np.arctan2(d[2], np.hypot(d[0], d[1])), 0); f = float(f); pp = (0, 0); wh = (1200, 800); name = 'eye' + e.replace(',', '_')
        FOCAL = f * wh[0]; shoot(T, C, place(eye), *(R @ np.array(ax).T).T, f, wh, pp).save(out / f"{'look' if far else 'near'}-{name}.png")
