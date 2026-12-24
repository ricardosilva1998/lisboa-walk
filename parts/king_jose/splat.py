# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shape or painted colour of the pieces through a photo's camera, beside the photo, in seconds and without Blender. Stays under 2 GB: draws 200,000 triangles at a time.
python splat.py <folder of photos> <out.jpg> <photo> <x0,y0,x1,y1> <height> <piece> ...   photos and cameras: measure/cams.json; PART=<folder> before the command: pieces and cameras of another part
piece: king.rider@.012 (sculpts it now, cell in metres), front (light mesh from cache/), front+ (painted colour from cache/ and paint.py). A cell under .010 m needs over 2 GB: start it with tools/slot.py."""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PART = pathlib.Path(os.environ.get('PART', HERE)).resolve(); sys.path[:0] = [str(PART), str(PART / 'measure'), str(HERE), str(HERE.parent.parent / 'tools')]; sys.dont_write_bytecode = True
import guard
import importlib, numpy as np, cam
from PIL import Image
refs, out, ph = sys.argv[1], sys.argv[2], int(sys.argv[3]); box = tuple(map(int, sys.argv[4].split(','))); H = int(sys.argv[5]); S = H / (box[3] - box[1]); W = round(S * (box[2] - box[0]))
eye = np.array(cam.CAMS[ph][:3]); rt, up, fw = cam.axes(cam.CAMS[ph]); lamp = up * .75 - rt * .6 - fw * .45; lamp /= np.linalg.norm(lamp); depth = np.full(H * W, 1e9, 'f4'); im = np.full((H * W, 3), (.16, .26, .46), 'f4')

def dots(p, c):
    """Nearest coloured point of every pixel."""
    x = np.floor((cam.pix(ph, p) - box[:2]) * S).astype(int); k = (x >= 0).all(1) & (x[:, 0] < W) & (x[:, 1] < H); i = x[k, 1] * W + x[k, 0]; d = ((p[k] - eye) @ fw).astype('f4'); o = np.argsort(-d); i, d, c = i[o], d[o], c[k][o]; b = d < depth[i]; im[i[b]] = c[b]; depth[i[b]] = d[b]
def shape(v, f):
    f = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]) if not isinstance(f, np.ndarray) else np.concatenate([f[:, :3], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f; v = np.asarray(v, 'f4'); vn = np.zeros_like(v); g = np.random.default_rng(0); part = range(0, len(f), 200000)
    for a in part: q = f[a:a + 200000]; n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); [np.add.at(vn, q[:, j], n) for j in range(3)]
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
    for a in part:
        q = f[a:a + 200000]; t = v[q]; px = ((cam.pix(ph, t.reshape(-1, 3)) - box[:2]) * S).reshape(-1, 3, 2); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = (((t[:, 0] - eye) * n).sum(1) < 0) & (px.max(1) > 0).all(1) & (px.min(1) < (W, H)).all(1); t, q, px = t[k], q[k], px[k]
        d1, d2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]; m = np.clip(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) * 2, 1, 40000).astype(int); ends = np.cumsum(m); s = 0      # at most 3 million points at a time
        while s < len(m):
            e = max(s + 1, int(np.searchsorted(ends, (ends[s - 1] if s else 0) + 3000000))); i = np.repeat(np.arange(s, e), m[s:e]); u, w = g.random((2, len(i)), 'f4'); z = u + w > 1; u[z], w[z] = 1 - u[z], 1 - w[z]; c = np.stack([1 - u - w, u, w], 1)[..., None]; nn = (vn[q[i]] * c).sum(1); dots((t[i] * c).sum(1), np.repeat((np.clip(nn @ lamp, 0, 1) * .62 + .06 + .05 * nn[:, 2])[:, None], 3, 1)); s = e
def paint(name):
    import paint as P
    s = P.Sheet(name); c = s.each((lambda q: P.pedestal_at(q)[:1]) if name == 'pedestal' else (lambda q: P.figure_at(name, q)[:1]))[0]; c = c * P.shade(s)[:, None]; sun = np.array([-.766, -.025, .643])
    for a in range(0, len(s.p), 400000):
        p, n = s.p[a:a + 400000], s.n[a:a + 400000]; k = ((eye - p) * n).sum(1) > 0; p, n = p[k], n[k]; q = c[a:a + 400000][k] * (.35 + .17 * n[:, 2:] + 1.05 * np.clip(n @ sun, 0, 1)[:, None])
        for i in (0, 1):
            for j in (0, 1): dots(p + (rt * i + up * j) * .004, q)
for a in sys.argv[6:]:
    name, _, h = a.partition('@')
    if name.endswith('+'): paint(name[:-1])
    elif '.' in name:
        mod, fn = name.split('.'); mod = importlib.import_module(mod)
        for v, f in ([(v, f) for _, _, v, f in mod.bodies(fn, True)] if mod.__name__ == 'figures' else [getattr(mod, fn)(*([float(h)] if h else [])).mesh()]): shape(v, f)
    else: z = np.load(PART / f'cache/{name}.npz'); shape(z['v'], z['f'])
a = (np.where(im <= .0031308, im * 12.92, 1.055 * np.clip(im, 0, 1) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype('u1').reshape(H, W, 3); o = Image.new('RGB', (2 * W, H)); o.paste(Image.open(next(pathlib.Path(refs).glob(f'*-{ph}.jpg'))).convert('RGB').crop(box).resize((W, H), 3)); o.paste(Image.fromarray(a), (W, 0)); o.save(out, quality=88); print(out, round(guard.taken(), 2), 'GB')
