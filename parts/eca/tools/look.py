# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A shape beside its photos, without Blender or queue: zsh parts/eca/tools/look.sh <part> <module:function[,module:function]> <cell> <camera,camera,...> [name]
Cameras are CAMS in the part's model.py, or free: 'x,y,z>x,y,z>half height' (separate with a blank instead of a comma). -> parts/<part>/cache/look/<name>.jpg: photo, shape, photo, shape ... Photos to look at only."""
import importlib, pathlib, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[3]; part, what, h, cams = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; HERE = ROOT / 'parts' / part
sys.path[:0] = [str(HERE), str(ROOT / 'tools')]
import guard, numpy as np
from PIL import Image
import model
t0_ = time.time(); FS = [getattr(importlib.import_module(m), f)(h) for m, f in (q.split(':') for q in what.split(','))]; print('built', round(time.time() - t0_), 's', flush=True); H = 900

class S:      # fast lookups in one field
    def __init__(s, F): s.F, s.D, s.N, s.lo, s.h = F, F.d.ravel(), F.n, F.lo.astype('f4'), F.h; s.a, s.b = F.lo + 1.01 * F.h, F.lo + (F.n - 2.01) * F.h
    def at(s, p):
        g = np.clip((p.astype('f4') - s.lo) / np.float32(s.h), 0, (s.N - 1.001).astype('f4')); i = g.astype('i4'); x, y, z = (g - i).T; SY, SX = int(s.N[2]), int(s.N[1] * s.N[2]); j = i[:, 0] * SX + i[:, 1] * SY + i[:, 2]; e = lambda k: s.D[j + k] * (1 - z) + s.D[j + k + 1] * z
        return (e(0) * (1 - y) + e(SY) * y) * (1 - x) + (e(SX) * (1 - y) + e(SX + SY) * y) * x
    def grad(s, p): e = s.h * 1.5; g = np.stack([s.at(p + e * v) - s.at(p - e * v) for v in np.eye(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    def march(s, o, d, far, m=260):
        d_ = np.where(np.abs(d) < 1e-9, 1e-9, d); q0, q1 = (s.a - o) / d_, (s.b - o) / d_; t = np.maximum(np.minimum(q0, q1).max(1), 0); t1 = np.minimum(np.maximum(q0, q1).min(1), far); hit = np.zeros(len(t), bool); live = t < t1
        for _ in range(m):
            i = np.flatnonzero(live)
            if not len(i): break
            v = s.at(o[i] + d[i] * t[i, None]); q = v < s.h * .1; hit[i[q]] = True; live[i[q]] = False; t[i[~q]] += np.maximum(v[~q] * .75, s.h * .3); live &= t < t1
        return np.where(hit, t, np.inf)
SS = [S(F) for F in FS]; SUN = np.array([-.55, -.60, .75]); SUN /= np.linalg.norm(SUN)
def shade(eye, to, half, W):
    eye, to = np.array(eye, float), np.array(to, float); fw = to - eye; l = np.linalg.norm(fw); fw /= l; rt = np.cross(fw, (0, 0, 1.)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); X, Y = np.meshgrid((np.arange(W) + .5) / H - W / H / 2, .5 - (np.arange(H) + .5) / H)
    d = fw + (rt * X.ravel()[:, None] + up * Y.ravel()[:, None]) * 2 * half / l; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.broadcast_to(eye, d.shape); T = np.stack([s.march(o, d, 99.) for s in SS]); w = T.argmin(0); t = T.min(0); im = np.zeros((H * W, 3)); im[:] = (.16, .26, .46)
    for j, s in enumerate(SS):
        i = np.flatnonzero((w == j) & np.isfinite(t)); P = o[i] + d[i] * t[i, None]; g = s.grad(P); q = P + g * s.h * 2; sh = np.zeros(len(i), bool)
        for r in SS: sh |= np.isfinite(r.march(q, np.broadcast_to(SUN, q.shape), 3., 70))
        ao = np.ones(len(P))
        for r in (.015, .04, .10): ao -= np.clip(r - s.at(np.clip(P + g * r, s.a, s.b)), 0, r) / r * .27
        im[i] = (np.clip(g @ SUN, 0, 1) * ~sh * .62 + (.13 + .05 * g[:, 2]) * np.clip(ao, .1, 1))[:, None]
    return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1').reshape(H, W, 3))
out = []
for c in cams.split() if '>' in cams else cams.split(','):
    if '>' in c: ph, eye, to, half, box = None, *[[float(q) for q in a.replace(',', ' ').split()] for a in c.split('>')[:2]], float(c.split('>')[2]), None
    else: ph, eye, to, half, box = model.CAMS[c]
    W = 640
    if ph:
        p = Image.open(HERE / f'cache/ref/{ph}.jpg').convert('RGB'); p = p.crop([round(a * b) for a, b in zip(box, p.size * 2)]); W = round(p.width * H / p.height); out.append(p.resize((W, H), 3))
    out.append(shade(eye, to, half, W))
R = Image.new('RGB', (sum(i.width for i in out) + 6 * len(out), H)); x = 0
for i in out: R.paste(i, (x, 0)); x += i.width + 6
f = HERE / f'cache/look/{sys.argv[5] if len(sys.argv) > 5 else what.split(":")[-1]}.jpg'; f.parent.mkdir(parents=True, exist_ok=True); R.save(f, quality=88); print(f, R.size, round(time.time() - t0_), 's')
