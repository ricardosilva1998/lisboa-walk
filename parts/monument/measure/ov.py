# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Overlay and local camera fit against the monument model (heights above the foot of the marble base).
uv run --with numpy --with scipy --with pillow python ov.py fit 237 [--free f]   fit the camera of a photo to the model outline
uv run ... ov.py show 237 [x0 y0 x1 y1]                                           draw the model outline over the photo
cams.json: photo -> [az, d, h, yaw, pitch, roll, log f, ox, oy, log aspect]  (camfit.cam, z measured from the foot)"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, importlib, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from camfit import cam, proj, PH
import model, geo
REF = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'reference', 'refs') + '/'
CAMS = json.load(open('cams.json'))
SIZE = {}
def size(n):
    if n not in SIZE:
        from PIL import Image
        SIZE[n] = Image.open(REF + n + '.jpg').size
    return dict(W=SIZE[n][0], H=SIZE[n][1])

def mesh(which='everything'):
    P = getattr(model, which)(); v, f = geo.join([(a, b) for _, _, a, b in P])
    e = set()
    for q in f:
        for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; e.add((min(a, b), max(a, b)))
    return v, f, np.array(sorted(e))

def extents(uv, edges, rows):
    """Leftmost and rightmost u of the projected mesh on each image row."""
    a, b = uv[edges[:, 0]], uv[edges[:, 1]]; L = np.full(len(rows), np.nan); R = np.full(len(rows), np.nan)
    lo, hi = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1])
    for i, r in enumerate(rows):
        m = (lo <= r) & (hi >= r) & (hi - lo > 1e-9)
        if m.any():
            t = (r - a[m, 1]) / (b[m, 1] - a[m, 1]); u = a[m, 0] + t * (b[m, 0] - a[m, 0]); L[i], R[i] = u.min(), u.max()
    return L, R

def obs(n):
    """Rows with observed left and right outline: sky outline (automatic) plus hand picks from picks.json. nan = not seen on that side."""
    o = []
    try:
        s = np.load(f'silh_{n}.npy'); s = s[np.isfinite(s[:, 1])]
        if n == '230': s = s[s[:, 0] < 660]
        o.append(s[::max(1, len(s) // 300)])
    except FileNotFoundError: pass
    pk = json.load(open('picks.json')).get(n, [])
    if pk: o.append(np.array([[r, l if l is not None else np.nan, rr if rr is not None else np.nan] for r, l, rr in pk], float))
    return np.vstack(o) if o else np.zeros((0, 3))

def resid(p, n, v, edges, o, w):
    c = cam(p, size(n)); uv = proj(c, v); L, R = extents(uv, edges, o[:, 0])
    e = np.concatenate([L - o[:, 1], R - o[:, 2]]); e = np.where(np.isfinite(e), e, 0.) * np.concatenate([w, w])
    return np.sign(e) * 2 * np.sqrt(2 * (np.sqrt(1 + (e / 2) ** 2) - 1))

if __name__ == '__main__':
    mode, n = sys.argv[1], sys.argv[2]
    v, f, edges = mesh()
    if mode == 'fit':
        from scipy.optimize import least_squares
        free = sys.argv[sys.argv.index('--free') + 1] if '--free' in sys.argv else 'pose'
        p0 = np.array(CAMS[n], float); o = obs(n); w = np.ones(len(o))
        idx = {'pose': [1, 2, 3, 4, 5], 'f': [1, 2, 3, 4, 5, 6], 'az': [0, 1, 2, 3, 4, 5], 'azf': [0, 1, 2, 3, 4, 5, 6], 'corr': [1, 2, 3, 4, 5, 6, 8, 9], 'azcorr': [0, 1, 2, 3, 4, 5, 6, 8, 9], 'corr0': [1, 2, 3, 5, 6, 8, 9], 'poseh': [1, 3, 4, 5], 'fh': [1, 3, 4, 5, 6], 'corrp': [1, 2, 3, 4, 5, 6, 8]}[free]
        xs = np.array([.02, 1, .2, .01, .01, .01, .02, 20, 50, .02])[idx]
        def fn(q): p = p0.copy(); p[idx] = q; return resid(p, n, v, edges, o, w)
        sol = least_squares(fn, p0[idx], x_scale=xs, diff_step=1e-4); p = p0.copy(); p[idx] = sol.x
        e = fn(sol.x); k = len(o); print(n, 'rms %.2f px over %d rows; az %.2f d %.2f h %.2f yaw %.2f pitch %.2f roll %.2f f %.0f oy %.0f asp %.3f' % (
            np.sqrt((e[e != 0] ** 2).mean()), k, np.degrees(p[0]), p[1], p[2], *np.degrees(p[3:6]), np.exp(p[6]), p[8], np.exp(p[9])))
        CAMS[n] = list(p); json.dump(CAMS, open('cams.json', 'w'), indent=0)
    p = np.array(CAMS[n], float); c = cam(p, size(n)); uv = proj(c, v)
    if mode in ('show', 'fit'):
        from PIL import Image, ImageDraw, ImageFilter
        im = Image.open(REF + n + '.jpg').convert('RGB'); m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
        zc = (v - c[0]) @ c[3]
        for q in f:
            if (zc[list(q)] > .5).all(): d.polygon([tuple(uv[i]) for i in q], fill=255)
        edge = Image.eval(Image.blend(m.filter(ImageFilter.MaxFilter(3)), m.filter(ImageFilter.MinFilter(3)), .5), lambda x: 255 if 100 < x < 200 else 0)   # 1 px outline of the mask
        red = Image.new('RGB', im.size, (255, 30, 30)); im.paste(red, mask=edge)
        if '--wire' in sys.argv:      # front faces of the named bodies as lines, to check what the outline hides
            import re; pat = sys.argv[sys.argv.index('--wire') + 1]; dd = ImageDraw.Draw(im)
            for name, _, vv, ff in model.everything():
                if not re.search(pat, name): continue
                pu = proj(c, vv)
                for q in ff:
                    pts = vv[list(q)]; nrm = np.cross(pts[1] - pts[0], pts[2] - pts[0])
                    if nrm @ (c[0] - pts[0]) > 0: dd.line([tuple(pu[i]) for i in q] + [tuple(pu[q[0]])], fill=(0, 255, 255), width=1)
        box = [int(a) for a in sys.argv[3:7]] if len(sys.argv) >= 7 and mode == 'show' else None
        if box is None:
            ys, xs_ = np.nonzero(np.asarray(m)); box = [max(0, xs_.min() - 60), max(0, ys.min() - 40), min(im.width, xs_.max() + 60), min(im.height, ys.max() + 60)]
        im = im.crop(box); k = min(1.0, 1500 / max(im.size)) if len(sys.argv) < 7 else max(1, 1400 // max(im.size))
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); im.save(f'ov_{n}.jpg', quality=88); print('ov_%s.jpg' % n, box, 'zoom', k)
        o = obs(n); L, R = extents(uv, edges, o[:, 0]); e = np.concatenate([L - o[:, 1], R - o[:, 2]]); pxm = np.exp(p[6]) / p[1]
        ok = np.isfinite(e)
        if ok.any(): print('outline difference: median |e| %.2f px = %.1f cm, 90%% below %.1f px = %.1f cm' % (np.median(np.abs(e[ok])), np.median(np.abs(e[ok])) / pxm * 100, np.percentile(np.abs(e[ok]), 90), np.percentile(np.abs(e[ok]), 90) / pxm * 100))
