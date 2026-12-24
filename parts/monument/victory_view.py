# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Grey looks at the victories without Blender (seconds): the sculpting field wrapped round the drum, with ledge, fillet and plain bands for context.
  uv run --with numpy --with scipy --with pillow python parts/monument/victory_view.py out.jpg [view ...] [--c 2] [--k 1.] [--only wings,hair,...] [--fig 0]   (--fig: one figure's quarter shown all round, 0 south, 1 east, 2 north, 3 west: quicker, but the neighbours' wings are then wrong)
Views: 237 (the south figure through that photo's camera), 246 (east), near (12 m off, eye height), face, hands, flat (the quarter unrolled, lit from the upper left).
A view name with low in front (low237, lownear, lowface ...) draws the light mesh from cache/victory_lowq.npz instead: bare triangles, no baked normals;
with tex in front (tex237 ...) the light mesh of cache/victory_low.npz with the baked normals and occlusion on it.
Several views are set side by side. --c 1 is the full 2.5 mm grid (slow), 2 the quick one."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import victory_form as K, view

COL = np.array([(8.985, 1.014), (9.602, 1.008), (9.615, 1.060), (9.670, 1.062), (9.68, .962), (11.99, .945), (12.01, .985), (12.085, .990), (12.095, .960), (12.41, .960), (12.418, .982), (12.442, .980), (12.48, .947), (12.6, .912)])      # model.COL round the drum
def ring(z, z0, z1, r): return np.where((z > z0) & (z < z1), r * np.sqrt(np.clip(1 - ((z - (z0 + z1) / 2) / ((z1 - z0) / 2)) ** 2, 0, 1)), 0)
def sampler(fs):
    """fs: the fields of the four quarters (south, east, north, west), or one field for all four."""
    fs = fs if isinstance(fs, (list, tuple)) else [fs] * 4
    def s(P):
        q = K.local(P); z = P[:, 2]; rad = np.hypot(P[:, 0], P[:, 1]); k = np.round(np.arctan2(P[:, 0], -P[:, 1]) / (np.pi / 2)).astype(int) % 4; d = np.empty(len(P))
        for i in range(4):
            m = k == i
            if m.any(): d[m] = fs[i].at(q[m])
        d = np.where((q[:, 2] < K.Z0) | (q[:, 2] > K.Z1), 1., np.maximum(d, K.Y0 - q[:, 1]))
        ctx = rad - np.interp(z, COL[:, 0], COL[:, 1]) - ring(z, 12.10, 12.41, .055) - ring(z, 9.05, 9.58, .05); return np.minimum(d, ctx)
    return s
LO, HI = (-1.3, -1.3, 8.95), (1.3, 1.3, 12.6)
def shot(s, v, k=1.):
    if v == '237': return view.render_photo(s, LO, HI, 237, (787, 1445, 1128, 1856), 2.2 * k, step=.03)
    if v == '246': return view.render_photo(s, LO, HI, 246, (464, 452, 1576, 2050), .62 * k, step=.03, sun=view.unit((.45, -.6, .66)))      # the east figure, north on her left
    if v == 'near': return view.render(s, LO, HI, (-3.2, -12.6, 1.47), (0, 0, 10.75), f=5.2, res=(int(620 * k), int(760 * k)), step=.03)      # 12 m off the foot, eye height 1.7 over the paving
    if v == 'face': return view.render(s, LO, HI, (-1.2, -7.5, 8.2), (0, -1.0, 11.62), f=13., res=(int(640 * k), int(640 * k)), step=.02)
    if v == 'hands': return view.render(s, LO, HI, (-4.5, -6.5, 7.6), (-.75, -.75, 10.55), f=8., res=(int(640 * k), int(640 * k)), step=.02)
    if v == 'side': return view.render(s, LO, HI, (-12.5, -1.5, 1.47), (-.95, .0, 10.85), f=5.5, res=(int(520 * k), int(760 * k)), step=.03)

# ---- the light mesh itself, drawn with a small z-buffer and no shadows: 'low...' = bare triangles of cache/victory_lowq.npz (smooth below 50 degrees),
# 'tex...' = cache/victory_low.npz with the baked normals and occlusion laid on (cache/victory_bake_n.npy, _ao.npy), close to what victory_look.py renders
FROM = HERE / 'cache'      # --from victory_new: the tex views read a trial set in cache/victory_new/
def low_mesh(tex=False):
    if tex: z = np.load(FROM / 'victory_low.npz'); v, f, uv = z['v'].astype(float), z['f'], z['uv']
    else: z = np.load(HERE / 'cache/victory_lowq.npz'); v, f, uv = z['v'].astype(float), z['f'], None
    a = np.linspace(0, 2 * np.pi, 97)[:-1]; ring = np.array([(r * np.sin(t), -r * np.cos(t), zz) for zz, r in COL for t in a]); n = len(a); q = np.array([(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(COL) - 1) for i in range(n)]) + len(v)
    q = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return np.vstack([v, ring]), np.vstack([f, q]), (None if uv is None else np.vstack([uv, np.full((len(q), 3, 2), -1.)]))
def low_shot(v, f, pix, res, sun=view.SUN, sharp=50., uv=None, maps=None):
    """pix(P) -> (column, row, depth) of points; res = (width, height); uv per corner and maps = (normals, occlusion) lay the baked pictures on."""
    W, H = res; c = pix(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); vn = np.zeros_like(v)
    for i in range(3): np.add.at(vn, f[:, i], fn)
    un = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); fu, vn = un(fn), un(vn); cn = np.stack([np.where(((vn[f[:, i]] * fu).sum(1) > np.cos(np.radians(sharp)))[:, None], vn[f[:, i]], fu) for i in range(3)], 1)
    sh = lambda n, ao=1.: .62 * (1.15 * np.clip(n @ sun, 0, 1) + .42 * ao * (.6 + .2 * (1 + n[..., 2]))); t = c[f]; zb = np.full((H, W), np.inf); img = np.full((H, W), .30)
    e1, e2 = t[:, 1, :2] - t[:, 0, :2], t[:, 2, :2] - t[:, 0, :2]; area = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; lo = np.floor(t[..., :2].min(1)).astype(int); hi = np.ceil(t[..., :2].max(1)).astype(int)
    for k in np.flatnonzero((area < 0) & (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < W) & (lo[:, 1] < H) & (t[..., 2].min(1) > 0)):      # the ones that face the eye (rows grow downwards)
        x0, y0 = max(lo[k, 0], 0), max(lo[k, 1], 0); x1, y1 = min(hi[k, 0] + 1, W), min(hi[k, 1] + 1, H); X, Y = np.meshgrid(np.arange(x0, x1) + .5 - t[k, 0, 0], np.arange(y0, y1) + .5 - t[k, 0, 1])
        b = (X * e2[k, 1] - Y * e2[k, 0]) / area[k]; g = (Y * e1[k, 0] - X * e1[k, 1]) / area[k]; a = 1 - b - g; zz = a * t[k, 0, 2] + b * t[k, 1, 2] + g * t[k, 2, 2]; m = (a >= 0) & (b >= 0) & (g >= 0) & (zz < zb[y0:y1, x0:x1])
        if not m.any(): continue
        a, b, g = a[m], b[m], g[m]; n = un(a[:, None] * cn[k, 0] + b[:, None] * cn[k, 1] + g[:, None] * cn[k, 2]); ao = 1.
        if maps is not None and uv[k, 0, 0] >= 0:
            d1, d2 = uv[k, 1] - uv[k, 0], uv[k, 2] - uv[k, 0]; det = d1[0] * d2[1] - d1[1] * d2[0]; p1, p2 = v[f[k, 1]] - v[f[k, 0]], v[f[k, 2]] - v[f[k, 0]]
            if abs(det) > 1e-12:
                T = (p1 * d2[1] - p2 * d1[1]) / det; T = un(T - n * (n @ T)[:, None]); B = np.cross(n, T) * np.sign(det); q = a[:, None] * uv[k, 0] + b[:, None] * uv[k, 1] + g[:, None] * uv[k, 2]; S_ = maps[0].shape[0]
                iu = np.clip((q[:, 0] * S_).astype(int), 0, S_ - 1); iv = np.clip(((1 - q[:, 1]) * S_).astype(int), 0, S_ - 1); nm = maps[0][iv, iu] * 2 - 1; n = un(nm[:, :1] * T + nm[:, 1:2] * B + nm[:, 2:] * n); ao = .2 + .8 * maps[1][iv, iu, 0]
        zb[y0:y1, x0:x1][m] = zz[m]; img[y0:y1, x0:x1][m] = sh(n, ao)
    from PIL import Image
    return Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
def low_view(v, f, name, k=1., **kw):
    import json
    from PIL import Image
    if name in ('237', '246'):
        sys.path.insert(0, str(HERE / 'measure')); from camfit import cam
        im = Image.open(HERE.parent.parent / 'reference/refs' / f'{name}.jpg'); C, rt, up, fw, fo, cx, cy, fy = cam(np.array(json.loads((HERE / 'measure/cams.json').read_text())[name]), dict(W=im.width, H=im.height)); box, kk = {'237': ((787, 1445, 1128, 1856), 2.2 * k), '246': ((464, 452, 1576, 2050), .62 * k)}[name]
        def pix(P): q = P - C; d = q @ fw; return np.column_stack([(cx + fo * (q @ rt) / d - box[0]) * kk, (cy - fy * (q @ up) / d - box[1]) * kk, d])
        return low_shot(v, f, pix, (int((box[2] - box[0]) * kk), int((box[3] - box[1]) * kk)), view.unit((.45, -.6, .66)) if name == '246' else view.SUN, **kw)
    pos, look, fo, res = {'near': ((-3.2, -12.6, 1.47), (0, 0, 10.75), 5.2, (620, 760)), 'face': ((-1.2, -7.5, 8.2), (0, -1.0, 11.62), 13., (640, 640)), 'hands': ((-4.5, -6.5, 7.6), (-.75, -.75, 10.55), 8., (640, 640)), 'side': ((-12.5, -1.5, 1.47), (-.95, .0, 10.85), 5.5, (520, 760))}[name]
    W, H = int(res[0] * k), int(res[1] * k); pos = np.array(pos); fw = view.unit(np.array(look) - pos); rt = view.unit(np.cross(fw, (0, 0, 1.))); up = np.cross(rt, fw)
    def pix(P): q = P - pos; d = q @ fw; return np.column_stack([W / 2 + fo * W * (q @ rt) / d, H / 2 - fo * W * (q @ up) / d, d])
    return low_shot(v, f, pix, (W, H), **kw)

if __name__ == '__main__':
    from PIL import Image
    a = sys.argv[1:]; opt = {a[i][2:]: a[i + 1] for i in range(len(a)) if a[i].startswith('--')}; pos = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1].startswith('--'))]
    FROM = HERE / 'cache' / opt['from'] if 'from' in opt else FROM; c = int(opt.get('c', 2)); k = float(opt.get('k', 1.)); names = pos[1:] or ['237']; ims = []
    if any(not n.startswith(('low', 'tex')) for n in names): fs = [K.form(K.Body(HERE / 'cache/victory_body.npz', c), only=opt.get('only'), k=i, log=lambda *a: None)[0] for i in ([int(opt['fig'])] if 'fig' in opt else range(4))]; s = sampler(fs if len(fs) == 4 else fs[0])
    if any(n.startswith('low') for n in names): lv, lf, _ = low_mesh()
    if any(n.startswith('tex') for n in names): tv, tf, tuv = low_mesh(True); maps = [np.load(FROM / f'victory_bake_{w}.npy').astype('f4') for w in ('n', 'ao')]
    for n in names: ims.append(low_view(lv, lf, n[3:], k) if n.startswith('low') else low_view(tv, tf, n[3:], k, uv=tuv, maps=maps) if n.startswith('tex') else shot(s, n, k))
    w = sum(i.width for i in ims) + 6 * (len(ims) - 1); out = Image.new('L', (w, max(i.height for i in ims)), 255); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width + 6
    out.save(pos[0], quality=90); print('saved', pos[0], out.size)
