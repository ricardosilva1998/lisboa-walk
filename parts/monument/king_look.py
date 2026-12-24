# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Grey looks at the king without Blender (numpy + pillow), from a saved field: cache/king_body.npz (bare body) or cache/king_form.npz (dressed).
  uv run --with numpy --with pillow python parts/monument/king_look.py views <field.npz> <out.jpg> [names]      free views: front, left, back, right, ground, ...
  uv run --with numpy --with pillow python parts/monument/king_look.py photos <field.npz> <folder outside the project> [numbers]
      for each solved photo: its crop, our grey figure through its camera, and our outline on the photo. Photo pixels never go into the project.
  ... king_look.py stage <field.npz> <sheet.jpg outside the project> [shots]      201, 265, 288, 212, 269 beside our views at the same scale; with `shots` the views alone go to shots/
  ... king_look.py painted <view names> <out.jpg> [clay|facets]      the light mesh with its painted maps, drawn without Blender (for tuning the paint); clay: grey with the baked normals; facets: the bare triangles
  ... king_look.py form <out.npz> [coarse]      dress the body outside Blender (coarse 2 = every second voxel, seconds) and save the field"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / 'measure')); sys.dont_write_bytecode = True
import view, king_form as K
from sdf import Field
ROOT = HERE.parent.parent
# photo: box in photo pixels (x0, y0, x1, y1), zoom, quarter turns to add to the solved camera (the capital looks the same from four sides: see KING.md)
PHOTO = {237: ((840, 190, 1100, 580), 2.6, 0), 288: ((880, 760, 1520, 1960), .8, 1), 236: ((560, 530, 1300, 1200), 1., 0)}
# free views: camera position, look-at, focal length in picture widths, size
C0 = np.array([0, 0, 25.75])
VIEWS = dict(front=((0, -40, 25.75), C0, 15.5, (440, 800)), left=((40, 0, 25.75), C0, 15.5, (440, 800)), back=((0, 40, 25.75), C0, 15.5, (440, 800)), right=((-40, 0, 25.75), C0, 15.5, (440, 800)),
             fl=((28, -28, 25.75), C0, 15.5, (440, 800)), fr=((-28, -28, 25.75), C0, 15.5, (440, 800)),
             ground=((-6, -30, 1.7), C0, 15., (440, 800)), ground_l=((16, -25, 1.7), C0, 15., (440, 800)), ground_b=((8, 29, 1.7), C0, 16.5, (440, 800)),
             head=((-3, -12, 26.3), (0.03, .2, 27.12), 14., (560, 560)), head_r=((-12, -3, 26.6), (0.03, .2, 27.12), 14., (560, 560)), head_l=((10, -8, 26.6), (0.03, .2, 27.12), 14., (560, 560)),
             like201=((-105, -235, 40), C0, 105., (440, 800)), back_up=((2, 14, 27.2), (0.05, .2, 26.3), 5.5, (640, 640)), rleg=((-9, -16, 20.), (-.45, .15, 25.0), 9., (640, 800)), like242=((-1.5, -15, 1.7), (0, 0, 25.9), 11.0, (520, 800)), like265=((-2.5, -38, 1.7), C0, 19.5, (440, 800)), like288=((24.3, -17.6, 1.6), C0, 16.5, (440, 800)), like212=((-34, -7, 1.7), C0, 18., (440, 800)), like269=((3, 30, 1.7), C0, 15., (440, 800)), like215=((3, -38, 1.7), (0, 0, 25.7), 17., (440, 800)), cloak=((9, -14, 14.), (.45, 0, 25.6), 7.5, (640, 800)), chest=((-1, -13, 16.), (0, 0, 26.2), 9., (640, 800)))

def load(path):
    z = np.load(path); f = Field(z['lo'], z['lo'] + (np.array(z['d'].shape) - 1) * float(z['h']), float(z['h'])); f.d = z['d'].astype('f4')
    fh = Field(z['loh'], z['loh'] + (np.array(z['dh'].shape) - 1) * float(z['hh']), float(z['hh'])); fh.d = z['dh'].astype('f4'); return f, fh

def sampler(f, fh, dome=True):
    lo, hi = fh.lo + 3 * fh.h, fh.lo + (fh.n - 4) * fh.h; g = K.DOME
    def s(P):
        d = f.at(P); m = ((P > lo) & (P < hi)).all(1)
        if m.any(): d[m] = fh.at(P[m])
        if dome:
            r = np.hypot(P[:, 0], P[:, 1]); z = P[:, 2]
            d = np.minimum(d, np.maximum(np.linalg.norm(P - g['c'], axis=1) - g['r'], z - g['top']))
            d = np.minimum(d, np.maximum(r - .85, np.maximum(z - 23.30, 22.95 - z)))
        return d
    return s

def cast(s, pos, D, shape, sun=None): return view.cast(s, K.LO - (.2, .2, 1.2), K.HI + (.2, .2, .05), pos, D, shape, step=.05, eps=.003, **({} if sun is None else dict(sun=view.unit(sun))))

def free(s, name):
    pos, look, f, res = VIEWS[name]; pos = np.asarray(pos, float); W, H = res; fw = view.unit(np.asarray(look, float) - pos); rt = view.unit(np.cross(fw, (0, 0, 1.))); up = np.cross(rt, fw)
    u, v = np.meshgrid((np.arange(W) + .5) / W - .5, (H / 2 - np.arange(H) - .5) / W); return cast(s, pos, fw * f + u.reshape(-1, 1) * rt + v.reshape(-1, 1) * up, (H, W), None if fw @ view.SUN < .2 else -fw + rt * .7 + (0, 0, .8))      # seen from the shaded side: light from over the viewer's right shoulder, to read the forms

def photo_cam(n, flip):
    from camfit import cam
    from PIL import Image
    p = np.array(json.loads((HERE / 'measure' / 'cams.json').read_text())[str(n)])
    p[0] += flip * np.pi / 2
    im = Image.open(ROOT / 'reference' / 'refs' / f'{n:03d}.jpg'); return im, cam(p, dict(W=im.width, H=im.height))

def photo(s, n):
    """(photo crop, our grey figure, outline on the photo) at the same size."""
    from PIL import Image, ImageFilter, ImageChops
    box, k, flip = PHOTO[n]; im, (C, rt, up, fw, f, cx, cy, fy) = photo_cam(n, flip); x0, y0, x1, y1 = box; W, H = int((x1 - x0) * k), int((y1 - y0) * k)
    u, v = np.meshgrid(x0 + (np.arange(W) + .5) / k, y0 + (np.arange(H) + .5) / k); g = cast(s, C, fw + ((u.reshape(-1, 1) - cx) / f) * rt - ((v.reshape(-1, 1) - cy) / fy) * up, (H, W))
    crop = im.crop(box).resize((W, H), Image.LANCZOS); m = Image.fromarray((np.abs(np.asarray(g).astype(int) - 147) > 1).astype(np.uint8) * 255); edge = ImageChops.difference(m.filter(ImageFilter.MaxFilter(3)), m.filter(ImageFilter.MinFilter(3)))
    over = crop.copy(); over.paste((255, 40, 40), mask=edge); return crop, g.convert('RGB'), over

def sheet(ims, path, q=88):
    from PIL import Image
    h = max(i.height for i in ims); w = sum(i.width for i in ims) + 6 * (len(ims) - 1); out = Image.new('RGB', (w, h), (255, 255, 255)); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width + 6
    out.save(path, quality=q); print('wrote', path, out.size)

# stage sheets: view name, photo (number, or thumb number as 't269'), crop box in its pixels, rows of the wreath's top and of the soles in its pixels
STAGE = [('like201', '201', (960, 778, 1574, 2074), 866, 1996), ('like265', '265', (422, 256, 1382, 1997), 355, 1860), ('like288', '288', (806, 720, 1574, 1958), 804, 1794), ('like212', '212', (435, 598, 870, 1341), 678, 1266), ('ground_b', None, None, 0, 1)]      # no photo shows his back: 269 is a front view against the light, 212 a side view
def stage(s, out, shots=None):
    """Photo and grey view side by side at the same scale (wreath top and soles on the same rows), to a folder outside the project; with shots, the views alone go to shots/ as king-0N-grey-*.jpg."""
    from PIL import Image
    cells = []
    for i, (nm, n, box, y0, y1) in enumerate(STAGE):
        g = free(s, nm).convert('RGB'); pos, look, f, (W, H) = VIEWS[nm]; pos = np.asarray(pos, float); fw = view.unit(np.asarray(look, float) - pos); rt = view.unit(np.cross(fw, (0, 0, 1.))); up = np.cross(rt, fw)
        row = lambda P: H / 2 - W * f * ((np.asarray(P) - pos) @ up) / ((np.asarray(P) - pos) @ fw); r0, r1 = row((.08, .0, K.Z_TOP)), row((.0, -.05, K.Z_SOLE))
        if n is None: cells.append(g)
        else:
            im = Image.open(ROOT / 'reference' / 'refs' / f'{int(n):03d}.jpg'); k = (r1 - r0) / (y1 - y0); c = im.crop(box); c = c.resize((max(int(c.width * k), 1), max(int(c.height * k), 1)), Image.LANCZOS)
            cell = Image.new('RGB', (c.width + W + 4, H), (255, 255, 255)); cell.paste(c, (0, int(round(r0 - (y0 - box[1]) * k)))); cell.paste(g, (c.width + 4, 0)); cells.append(cell)
        if shots: g.resize((int(W * 1280 / max(W, H)), int(H * 1280 / max(W, H))), Image.LANCZOS).save(HERE / 'shots' / f'king-0{i + 1}-grey-{nm}.jpg', quality=90)
    sheet(cells, out)

def painted(names, out, mode='paint', half=True):
    """The light mesh with its painted maps through free views, drawn here with a small z-buffer (no Blender): sun and sky as tools/render.py roughly, no cast shadows.
    Good for tuning king_tex.py in seconds; the judging pictures come from king_shot.py."""
    from PIL import Image
    C = HERE / 'cache'; z = np.load(C / 'king.npz') if (C / 'king.npz').exists() else np.load(C / 'king_low.npz'); V_, T, UV = z['v'].astype(float), z['f'], z['uv'].astype(float); m = np.load(C / 'king_masks.npz'); st = 2 if half else 1
    R0 = m['g'].shape[0]; col = (np.asarray(Image.open(HERE / 'tex' / 'king.webp').convert('RGB'), 'f4') / 255) ** 2.2 if mode == 'paint' else np.full((R0, R0, 3), .45, 'f4'); orm = np.asarray(Image.open(HERE / 'tex' / 'king_orm.webp').convert('RGB'), 'f4') / 255 if mode == 'paint' else np.full((R0 // 2, R0 // 2, 3), .85, 'f4')
    fn = np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; nrm = m['g'][::st, ::st].astype('f4') * 2 - 1; ao = m['o'][::st, ::st, 0].astype('f4'); c_ = max(col.shape[0] // nrm.shape[0], 1); col = col[::c_, ::c_]      # also after king_tex.py half
    ims = []
    for nm in names:
        pos, look, f, (W, H) = VIEWS[nm]; pos = np.asarray(pos, float); fw = view.unit(np.asarray(look, float) - pos); rt = view.unit(np.cross(fw, (0, 0, 1.))); up = np.cross(rt, fw); S = 2; W2, H2 = W * S, H * S
        q = V_ - pos; zc = q @ fw; px = W2 / 2 + W2 * f * (q @ rt) / zc; py = H2 / 2 - W2 * f * (q @ up) / zc; zb = np.full((H2, W2), np.inf); tid = np.full((H2, W2), -1); bc = np.zeros((H2, W2, 2), 'f4')
        P = np.stack([px, py], 1)[T]; Z = zc[T]; x0 = np.floor(P[..., 0].min(1)).astype(int).clip(0, W2 - 1); x1 = np.ceil(P[..., 0].max(1)).astype(int).clip(0, W2 - 1); y0 = np.floor(P[..., 1].min(1)).astype(int).clip(0, H2 - 1); y1 = np.ceil(P[..., 1].max(1)).astype(int).clip(0, H2 - 1)
        for i in range(len(T)):
            a, b, c = P[i]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-9 or x1[i] < x0[i] or y1[i] < y0[i]: continue
            X, Y = np.meshgrid(np.arange(x0[i], x1[i] + 1) + .5 - a[0], np.arange(y0[i], y1[i] + 1) + .5 - a[1]); u = (X * (c[1] - a[1]) - Y * (c[0] - a[0])) / d; v = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / d
            k = (u >= 0) & (v >= 0) & (u + v <= 1); zz = Z[i, 0] + u * (Z[i, 1] - Z[i, 0]) + v * (Z[i, 2] - Z[i, 0]); sl = (slice(y0[i], y1[i] + 1), slice(x0[i], x1[i] + 1)); k &= zz < zb[sl]
            zb[sl][k] = zz[k]; tid[sl][k] = i; bc[sl][k] = np.stack([u[k], v[k]], -1)
        hit = tid >= 0; t = tid[hit]; u, v = bc[hit].T; uv = UV[t, 0] * (1 - u - v)[:, None] + UV[t, 1] * u[:, None] + UV[t, 2] * v[:, None]; R = col.shape[0]; tx = np.clip((uv[:, 0] * R).astype(int), 0, R - 1); ty = np.clip(((1 - uv[:, 1]) * R).astype(int), 0, R - 1)
        n = fn[t] if mode == 'facets' else nrm[ty, tx]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6); a_ = ao[ty, tx]; ro = orm[np.clip(ty * orm.shape[0] // R, 0, orm.shape[0] - 1), np.clip(tx * orm.shape[0] // R, 0, orm.shape[0] - 1)]
        sun = view.SUN; lam = np.clip(n @ sun, 0, 1) * np.clip(a_ * 1.6 - .25, 0, 1); hv = view.unit(sun - fw); spec = np.clip(n @ hv, 0, 1) ** (2 / np.maximum(ro[:, 1], .2) ** 2) * (1 - ro[:, 1]) * .5 * (lam > 0)
        lit = col[ty, tx] * (3.0 * lam[:, None] * np.array([1, .96, .9]) + .75 * (a_ * (.6 + .4 * n[:, 2]))[:, None] * np.array([.8, .9, 1.05])) + spec[:, None] * (.3 + .7 * col[ty, tx] / (col[ty, tx].max(1, keepdims=True) + 1e-3))
        img = np.tile(np.array([.36, .52, .80], 'f4'), (H2, W2, 1)); img[hit] = lit; img = np.clip(img * .62, 0, 1) ** (1 / 2.2); img = img.reshape(H, S, W, S, 3).mean((1, 3)); ims.append(Image.fromarray((img * 255).astype(np.uint8)))
    sheet(ims, out)

if __name__ == '__main__':
    what, path, out = sys.argv[1:4]; rest = sys.argv[4:]
    if what == 'painted': painted(path.split(','), out, *rest[:1]); sys.exit()
    if what == 'form':
        B = K.Body(HERE / 'cache' / 'king_body.npz', int(out) if out.isdigit() else int((rest or [1])[0])); f, fh = K.form(B); np.savez_compressed(path, d=f.d.astype('f2'), lo=f.lo, h=f.h, dh=fh.d.astype('f2'), loh=fh.lo, hh=fh.h); print('wrote', path); sys.exit()
    s = sampler(*load(path))
    if what == 'views': sheet([free(s, n) for n in (rest[0].split(',') if rest else ('front', 'left', 'back', 'right'))], out)
    if what == 'stage': assert ROOT not in pathlib.Path(out).resolve().parents, 'photo pixels stay outside the project'; stage(s, out, bool(rest))
    if what == 'photos':
        assert ROOT not in pathlib.Path(out).resolve().parents, 'photo pixels stay outside the project'
        for n in (map(int, rest[0].split(',')) if rest else PHOTO): sheet(list(photo(s, n)), f'{out}/king_vs_{n}.jpg')
    if what == 'beside':      # free views beside hand-cut crops of photos that have no solved camera: name:photo:x0:y0:x1:y1 (shares of the photo)
        from PIL import Image
        assert ROOT not in pathlib.Path(out).resolve().parents, 'photo pixels stay outside the project'
        for a in rest:
            nm, n, *b = a.split(':'); g = free(s, nm).convert('RGB'); im = Image.open(ROOT / 'reference' / 'refs' / f'{int(n):03d}.jpg'); w, h = im.size; x0, y0, x1, y1 = map(float, b)
            c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))); c = c.resize((int(c.width * g.height / c.height), g.height), Image.LANCZOS); sheet([c, g], f'{out}/king_beside_{n}.jpg')
